# Leader 记忆系统使用指南

## 概述

Leader 是一个"有自我意识"的 LLM Agent，不仅能够执行任务，还能够：
- 📝 **自我记录**：记录执行的每一步操作
- 🧠 **上下文感知**：知道自己在做什么、已经做过什么
- 📊 **系统状态监控**：实时掌握所有子Agent执行状态
- 🔧 **工具感知**：知道自己能调用什么API
- 🎯 **决策可追溯**：每个决策都有记录和理由

## 记忆系统架构

### LeaderMemory 类

```python
from leader_memory import LeaderMemory

memory = LeaderMemory(output_dir="./runtime/eda_review_output")
```

**职责**：
1. 维护执行历史（所有操作时间戳记录）
2. 记录系统状态快照（模块数、Agent数、错误数）
3. 追踪API调用统计
4. 记录所有错误和警告
5. 生成可视化的执行日志和记忆文件

### 核心方法

| 方法 | 用途 |
|---|---|
| `update_project_function()` | 记录识别的项目功能 |
| `update_modules_defined()` | 记录定义的模块及决策理由 |
| `record_agent_dispatch()` | 记录子Agent调度事件 |
| `record_agent_result()` | 记录子Agent完成结果 |
| `record_api_call()` | 记录API调用（成功/失败） |
| `add_error()` | 记录错误信息 |
| `get_context_snapshot()` | 获取系统状态快照（供prompt使用） |
| `get_execution_summary()` | 生成执行摘要（文本格式） |
| `generate_memory_md()` | 生成memory.md（Markdown格式） |
| `to_prompt_context()` | 转换为LLM prompt上下文 |

## memory.md 文件结构

```markdown
# Leader 执行记忆与决策日志

**生成时间**: 2024-01-15 14:30:00

---

## 🎯 系统状态快照

| 指标 | 数值 |
|---|---|
| start_time | 2024-01-15 14:00:00 |
| total_modules_defined | 8 |
| total_agents_created | 8 |
| completed_agents | 7 |
| failed_agents | 1 |
| total_problems_found | 23 |

## 📊 API 调用统计

| API | 调用次数 |
|---|---|
| llm_requests | 15 |
| llm_tokens_used | 45230 |
| tool_calls | 42 |
| datasheet_queries | 18 |

## 🔧 Leader 可用工具

### llm_interfaces
- `identify_function`: 分析网表推断项目功能
- `define_modules`: 根据功能动态定义模块
- `generate_report`: 汇总所有子Agent结果生成最终报告

### scheduler_apis
- `execute_module`: 启动子Agent执行单个模块审查
- `get_module_status`: 获取子Agent执行状态
- `collect_results`: 收集子Agent审查结果

### datasheet_tools
- `search_datasheet`: 按关键词搜索数据手册
- `get_datasheet_fulltext`: 读取整份数据手册
- `list_datasheets`: 列出可用数据手册

### monitoring_apis
- `check_agent_health`: 检查Agent健康状态
- `restart_stuck_agent`: 重启卡死的Agent
- `get_monitor_report`: 获取监控报告

## 📝 执行历史（最近20步）

- **14:00:05** [identify_project_function] 基于ESP32-S3的智能音箱...
- **14:00:12** [define_dynamic_modules] 定义了 8 个模块
- **14:00:15** [dispatch_agent] agent_power_001 → power_supply
- **14:01:30** [agent_completed] agent_power_001 (completed) - 发现问题 3
- ...

## 💡 模块定义决策

| 模块名 | 描述 | 元件数 | 网络数 |
|---|---|---|---|
| power_supply | 5V USB输入转3.3V和1.8V | 12 | 8 |
| audio_out | I2S音频输出到功放 | 8 | 6 |
| ...|...|...|...|

## ⚠️ 错误记录

### [PDF_PARSE_ERROR] 数据手册页面提取失败
> STM32H7参考手册第340页无可提取文本，可能是扫描版或图像
_时间: 2024-01-15 14:25:00_

## 📌 Leader 职责清单

✅ **已完成**:
- 分析网表识别项目功能
- 根据功能动态定义模块
- 调度子Agent执行审查
- 收集所有子Agent结果
- 生成综合审查报告

⏳ **监控中**:
- 子Agent执行状态（7/8完成）
- 系统错误与告警（1个待处理）
- 资源使用情况（Token: 45230/50000）

🔄 **后续行动**:
- 重试失败的RF模块Agent
- 汇总所有模块结果
- 识别跨模块风险
- 最终报告生成与优化
```

## 在 Leader 中注入记忆上下文

### 方式1：自动（推荐）

在 LeaderDrivenReviewWorkflow 中自动集成：

```python
workflow = LeaderDrivenReviewWorkflow(config, output_dir="./runtime/eda_review_output")
# workflow.memory 自动被初始化并传给analyzer
result = await workflow.run_full_review(netlist_data, datasheet_files)
```

### 方式2：手动

```python
from leader_memory import LeaderMemory
from leader_llm_analyzer import LeaderLLMAnalyzer

memory = LeaderMemory(output_dir="./output")
analyzer = LeaderLLMAnalyzer(config.get("leader_llm", {}), memory=memory)

# analyzer 的 _build_contextual_prompt() 会自动注入memory上下文
```

### 方式3：获取上下文进行自定义处理

```python
memory = LeaderMemory()

# 获取系统状态快照
snap = memory.get_context_snapshot()
print(snap['system_state'])  # {'total_modules_defined': 8, ...}

# 获取Prompt上下文（可进一步定制）
prompt_ctx = memory.to_prompt_context()
custom_system_prompt = "你的基础prompt" + prompt_ctx
```

## 执行流程与记忆更新

```
┌─────────────────────────────────────┐
│ LeaderDrivenReviewWorkflow.run()     │
└──────────┬──────────────────────────┘
           │
      ┌────▼────────────────────────────┐
      │ Step 1: 索引数据手册                │
      │ 记忆: add_error() [如果失败]        │
      └────┬─────────────────────────────┘
           │
      ┌────▼────────────────────────────┐
      │ Step 2: Leader识别功能              │
      │ 记忆: update_project_function()    │
      │ 记忆: record_api_call()            │
      └────┬─────────────────────────────┘
           │
      ┌────▼────────────────────────────┐
      │ Step 3: Leader定义模块              │
      │ 记忆: update_modules_defined()     │
      │ 记忆: record_api_call()            │
      └────┬─────────────────────────────┘
           │
      ┌────▼────────────────────────────────────────┐
      │ Step 4-6: 调度器执行子Agent            │
      │ 记忆: record_agent_dispatch()       │
      │ 记忆: record_agent_result()         │
      │ 记忆: record_api_call()             │
      └────┬─────────────────────────────────────────┘
           │
      ┌────▼────────────────────────────┐
      │ Step 7: Leader生成报告              │
      │ 记忆: record_api_call()            │
      │ 记忆: generate_memory_md()         │
      └────┬─────────────────────────────┘
           │
      ┌────▼────────────────────────────┐
      │ 输出: memory.md + 报告文件          │
      └────────────────────────────────┘
```

## 使用场景

### 场景1：调试Leader决策

问题：\"为什么Leader把模块A和B分开了？\"

查看 `memory.md` 中的**模块定义决策**部分，可看到每个模块的定义理由。

### 场景2：审计执行历史

问题：\"子Agent什么时候失败的，失败原因是什么？\"

查看 `memory.md` 中的**执行历史**和**错误记录**部分。

### 场景3：性能分析

问题：\"整个审查过程消耗了多少Token？哪个Agent最慢？\"

查看 `memory.md` 中的**API调用统计**和**系统状态快照**部分。

### 场景4：断点续传

问题：\"如果中途中断，能否继续之前的工作？\"

虽然当前版本未实现完整的断点续传，但`memory.md`提供了足够的信息让用户：
- 了解已完成的工作
- 看到失败的地方
- 手动决定是否重新开始或修改配置后重试

## 配置参数

在 `config.json` 中配置：

```json
{
  \"leader_workflow\": {
    \"memory_enabled\": true,
    \"memory_output_dir\": \"./runtime/eda_review_output\",
    \"memory_update_frequency\": \"per_step\",
    \"memory_retention_days\": 30
  }
}
```

## 最佳实践

1. **每个重要决策都记录理由**
   ```python
   memory.update_modules_defined(
       modules, 
       reasoning=\"根据项目功能和元件位置分布动态定义\"
   )
   ```

2. **及时记录错误和恢复步骤**
   ```python
   memory.add_error(
       \"PDF_PARSE_FAILED\",
       \"STM32手册第340页无文本\",
       \"已跳过该页，继续处理其他页\"
   )
   ```

3. **定期查看memory.md进行系统审计**
   ```bash
   cat runtime/eda_review_output/memory.md
   ```

4. **将memory.md与报告一起提交，形成完整的决策审计链**
   ```
   ├── review_report.md     (最终审查结果)
   ├── review_report.html   (可视化报告)
   └── memory.md            (决策过程追踪) ✨
   ```

## 故障排查

### memory.md 未生成

检查 `output_dir` 是否可写：
```bash
ls -la ./runtime/eda_review_output/
```

### memory 上下文过长导致超过Token限制

减少`memory_retention_days`，只保留最近的执行记录。

### Leader 忘记了之前的决策

确保 `memory` 对象在整个 `run_full_review()` 过程中持久存在，未被重新创建。

## 总结

**Leader记忆系统的真正意义**：
- ✅ 让黑盒子变透明（知道为什么这样决策）
- ✅ 完整的执行审计（每一步都可追溯）
- ✅ 自我感知能力（Agent知道自己在做什么）
- ✅ 系统监控视窗（实时掌握所有子Agent状态）
- ✅ 后续学习基础（记录可沉淀为持续优化的知识）
