# EDA 设计审查系统 - Leader 架构文档

## 新架构概述

### 从固定模块到动态模块

**旧系统**：硬编码 8 个固定模块（power、mcu_bus、rf 等）
- 限制：所有项目都被切分成相同的模块，导致空模块和重要模块遗漏
- 问题：电源板项目也要生成 RF 模块，智能音箱项目却无法表示振动马达驱动

**新系统（Leader 架构）**：动态定义模块
- Leader LLM 阅读完整网表，识别项目功能（如"ESP32 智能音箱，支持 Wi-Fi、蓝牙、I2S 音频、按键、LED"）
- 根据项目功能动态定义模块（如 power_supply、wifi_bt、i2s_audio、button_led）
- 模块数量由项目决定，可 2~20+ 个
- 每个子 Agent 负责一个动态定义的模块，而非固定的"通用模块"

### 架构流程（7 个步骤）

```
┌─────────────────────────────────────────────────────────────┐
│ 步骤1：加载网表 & 数据手册                                    │
└────────────────┬────────────────────────────────────────────┘
                 │
┌────────────────▼────────────────────────────────────────────┐
│ 步骤2：Leader 识别项目功能（LLM）                            │
│ 输入：完整网表 + 已有模块库                                   │
│ 输出：项目功能描述（如"ESP32 智能音箱"）                      │
└────────────────┬────────────────────────────────────────────┘
                 │
┌────────────────▼────────────────────────────────────────────┐
│ 步骤3：Leader 动态定义模块（LLM）                            │
│ 输入：项目功能 + 完整网表 + 已有模块库参考                    │
│ 输出：动态模块列表（JSON，每个含name/description/comp/net） │
└────────────────┬────────────────────────────────────────────┘
                 │
┌────────────────▼────────────────────────────────────────────┐
│ 步骤4：调度器准备任务                                         │
│ - 为每个模块生成临时切片（只含该模块的元件和网络）           │
│ - 构建任务队列                                               │
└────────────────┬────────────────────────────────────────────┘
                 │
┌────────────────▼────────────────────────────────────────────┐
│ 步骤5-6：子 Agent 并发执行（asyncio + Semaphore）           │
│ - 调度器启动 N 个子 Agent（默认最多 3 个并发）              │
│ - 每个子 Agent 审查单个模块                                  │
│ - 可调用数据手册工具、生成问题列表                           │
│ - 收集所有子 Agent 结果                                      │
└────────────────┬────────────────────────────────────────────┘
                 │
┌────────────────▼────────────────────────────────────────────┐
│ 步骤7：Leader 汇总报告（LLM）                               │
│ 输入：原始网表 + 模块定义 + 所有子 Agent 结果               │
│ 输出：综合审查报告                                           │
│ - 项目功能概述                                               │
│ - 模块划分说明                                               │
│ - 主要问题汇总（按严重级别）                                 │
│ - 跨模块问题分析                                             │
│ - 改进建议                                                   │
└─────────────────────────────────────────────────────────────┘
```

### 核心模块

| 模块 | 职责 |
|---|---|
| `leader_llm_analyzer.py` | Leader LLM 分析器（识别功能、定义模块、汇总报告） |
| `leader_scheduler.py` | 调度器（生成切片、维护任务队列、并发控制、监控） |
| `leader_workflow.py` | 工作流编排（组织 7 个步骤） |
| `module_agent_analyzer.py` | 子 Agent 分析器（单模块深度审查） |
| `prompt_repository.py` | 提示词仓库（提供已有模块名称给 Leader 参考） |
| `agent_toolkit.py` | 工具库（子 Agent 可用的工具集） |

## 配置说明

### leader_llm 配置

```json
{
  "leader_llm": {
    "enabled": true,
    "base_url": "https://api.openai.com/v1",
    "model": "gpt-4-turbo",
    "api_key_env": "OPENAI_API_KEY",
    "api_key": "",
    "temperature": 0.1,
    "timeout_seconds": 300,
    "request_timeout_seconds": 120,
    "max_retries": 2,
    "retry_backoff_seconds": 1.5,
    "max_concurrent_subagents": 3
  }
}
```

**关键说明**：
- `model`：需要大上下文模型（128K+），如 `gpt-4-turbo`、`claude-opus`、`glm-4-turbo-128k`
- `timeout_seconds`：Leader 单次请求超时（推荐 300 秒以上）
- `max_concurrent_subagents`：同时运行的子 Agent 数量（默认 3）

### module_analysis 配置

```json
{
  "module_analysis": {
    "enabled": true,
    "base_url": "https://api.openai.com/v1",
    "model": "gpt-4-mini",
    "api_key_env": "OPENAI_API_KEY",
    "api_key": "",
    "temperature": 0.1,
    "timeout_seconds": 120,
    "request_timeout_seconds": 60,
    "max_retries": 2,
    "retry_backoff_seconds": 1.5,
    "max_tool_rounds": 4
  }
}
```

**关键说明**：
- `model`：子 Agent 模型（可与 Leader 相同或不同，推荐选择成本较低的模型）
- `timeout_seconds`：子 Agent 单次请求超时

### workflow 配置

```json
{
  "workflow": {
    "review_mode": "leader",
    "max_llm_concurrency": 4,
    "timeout_seconds": 60
  }
}
```

**关键说明**：
- `review_mode`："leader"（新的动态模块架构）或 "fixed"（兼容旧的 8 模块）

## 工作流程详解

### 步骤 1-2：Leader 识别功能

```
输入网表 JSON（800+ 行）
    ↓
Leader LLM 分析：
  - 识别主 SOC / MCU（如 ESP32-S3）
  - 分析外设（RF、I2S、SPI 等）
  - 理解供电架构
    ↓
输出：自然语言项目描述
"这是一个基于 ESP32-S3 的便携式音频设备，
 支持 Wi-Fi、蓝牙 5.0、I2S 音频输出、
 USB 供电、按键输入、LED 指示"
```

### 步骤 3：Leader 动态定义模块

```
输入：项目描述 + 完整网表 + 已有模块库参考
  [已有模块库参考供 Leader 避免重复]
    ↓
Leader LLM 生成 JSON：
{
  "modules": [
    {
      "name": "power_supply",
      "description": "USB 5V 转 3.3V / 1.8V 的 DC-DC 转换",
      "components": ["U2", "C1", "C2", "L1", "D1"],
      "nets": ["5V_IN", "3V3", "1V8", "GND"]
    },
    {
      "name": "wifi_bt_rf",
      "description": "ESP32-S3 的射频前端匹配网络",
      "components": ["U1", "L2", "C5", "R1", "ANT1"],
      "nets": ["RF_OUT", "ANT", "GND"]
    },
    ...
  ]
}
```

### 步骤 4-6：调度与子 Agent 执行

```
调度器处理每个模块：
  1. 生成临时切片
     ├─ power_supply_slice.json（仅含该模块的元件和网络）
     ├─ wifi_bt_rf_slice.json
     └─ ...
  
  2. 构建任务队列（task_1, task_2, task_3, ...）
  
  3. 并发启动子 Agent（最多 3 个同时运行）
     并发度控制：asyncio.Semaphore(3)
     
  4. 每个子 Agent 执行：
     - 读取对应的切片 JSON
     - 获取或创建提示词
     - 调用 LLM 进行深度审查
     - 可调用数据手册工具
     - 返回问题列表 + 知识增量
     
  5. 知识沉淀：
     - 子 Agent 的审查经验保存到提示词仓库
     - 下次遇到相同模块时复用这些经验
```

### 步骤 7：Leader 汇总报告

```
Leader 再次被调用（高上下文），输入：
  - 原始完整网表
  - 动态模块定义（JSON）
  - 所有子 Agent 的审查结果
    ↓
Leader LLM 分析：
  - 检查模块间的协作风险（如电源不足、地线设计）
  - 从技术角度重新审视整个设计
  - 综合排序所有问题
    ↓
输出最终报告：
  - 项目功能概述
  - 模块划分表格
  - 按严重级别排序的问题
  - 跨模块风险分析
  - 改进建议
```

## 与旧系统的对比

| 方面 | 旧系统（固定 8 模块） | 新系统（Leader 动态） |
|---|---|---|
| 模块个数 | 固定 8 个 | 由 Leader 决定（2~20+） |
| 模块定义方式 | 硬编码 + 规则切分或固定 LLM 提示词 | Leader 根据项目功能动态定义 |
| 适应性 | 不同项目用相同模块（可能不适合） | 每个项目定制模块划分 |
| 调度 | 固定 8 个 Agent，都会启动 | 根据 Leader 定义的模块数启动 N 个子 Agent |
| 报告 | 拼接各模块问题 | Leader 再次分析整体风险并汇总 |

## 容错与降级

### Leader 调用失败
- **重试机制**：最多重试 2 次，指数退避
- **超时**：300 秒超时后报错（需 128K+ 上下文模型）
- **格式错误**：如果 JSON 解析失败，程序会记录错误并继续

### 子 Agent 失败
- **单模块失败不影响其他**：若子 Agent 超时或异常，标记该模块为"审查不完整"，继续后续模块
- **失败重试**：可配置 `max_retries` 和 `retry_backoff_seconds`
- **降级**：若多次失败，跳过该模块，在报告中注明

### 网表切片失败
- **切片异常**：捕获异常，记录错误，程序继续（不中断）
- **覆盖不完全**：允许部分元件/网络未被覆盖（这是正常的多归属设计）

## 性能与优化

### 上下文优化
- **网表截断**：传给 Leader 时只传前 8000 字符（防止超大网表溢出），完整网表仍用于验证
- **已有模块库参考**：向 Leader 传递已沉淀的模块名称列表，避免名称重复（如 POWER / Power / power 被认为不同）

### 并发控制
- **调度并发度**：`leader_llm.max_concurrent_subagents`（默认 3）
- **LLM 总并发**：`workflow.max_llm_concurrency`（默认 4，包含 Leader 自己）
- **Semaphore 限流**：通过 asyncio.Semaphore 严格控制

### 超时控制
- **Leader 超时**：`leader_llm.request_timeout_seconds`（默认 120 秒）
- **子 Agent 超时**：`module_analysis.request_timeout_seconds`（默认 60 秒）
- **单模块审查总超时**：`workflow.timeout_seconds * 2`（容余）

## 推荐部署策略

### 小项目（网表 < 500 行）
```json
{
  "leader_llm": {
    "model": "gpt-4-mini",
    "timeout_seconds": 60,
    "max_concurrent_subagents": 2
  },
  "module_analysis": {
    "model": "gpt-4-mini"
  }
}
```

### 中等项目（网表 500-2000 行）
```json
{
  "leader_llm": {
    "model": "gpt-4-turbo",
    "timeout_seconds": 180,
    "max_concurrent_subagents": 3
  },
  "module_analysis": {
    "model": "gpt-4-mini"
  }
}
```

### 大型项目（网表 > 2000 行）
```json
{
  "leader_llm": {
    "model": "gpt-4-turbo",
    "timeout_seconds": 300,
    "max_concurrent_subagents": 4
  },
  "module_analysis": {
    "model": "gpt-4-turbo"
  }
}
```

## 下一步改进方向

1. **动态模型选择**：根据模块类型选择不同子 Agent 模型（如电源模块用更擅长模拟的模型）
2. **断点续传**：支持中断后重新从某个模块继续
3. **增量分析**：当网表发生小改动时，仅重新分析受影响模块
4. **可视化工作流**：在 CLI 面板中显示 Leader 的识别过程、模块划分、子 Agent 进度
5. **模块预训练**：预先为常见项目类型（如智能家居、电机驱动、电源管理）准备最佳模块划分
