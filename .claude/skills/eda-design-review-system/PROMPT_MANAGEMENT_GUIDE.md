# Prompt 管理系统使用指南

## 🎯 概述

所有 LLM 提示词现在集中管理在单个 JSON 文件中（`prompts_config.json`），方便用户随时查看、编辑和优化。

## 📁 文件位置

```
项目根目录/
├── prompts_config.json          ← 所有prompt配置（直接编辑）
├── scripts/
│   └── prompt_config_manager.py ← Python管理工具（自动加载）
```

## 📝 prompts_config.json 结构

```json
{
  "prompts": {
    "prompt_key_1": {
      "description": "说明",
      "system_prompt": "系统提示词",
      "user_prompt": "用户提示词"
    },
    "prompt_key_2": {...}
  },
  "module_focus_points": {
    "module_name": ["检查项1", "检查项2"]
  },
  "module_metadata": {
    "module_name": {
      "chinese_name": "中文名称",
      "description": "模块描述"
    }
  }
}
```

## 🔧 现有的 Prompt

| Prompt键名 | 用途 |
|---|---|
| `llm_module_slicer` | 网表模块切分 - LLM识别和分割功能模块 |
| `module_agent_analyzer` | 子Agent模块分析 - 对单个模块进行工程化审查 |
| `module_prompt_template` | 模块提示词模板 - 生成每个模块的提示词 |
| `leader_identify_function` | Leader识别功能 - Leader分析网表推断项目功能 |
| `leader_define_modules` | Leader定义模块 - Leader动态定义审查模块 |
| `leader_generate_report` | Leader生成报告 - Leader综合所有结果生成报告 |

## ✏️ 编辑 Prompt

### 方式1：直接编辑 JSON 文件（推荐）

1. 用文本编辑器打开 `prompts_config.json`
2. 找到要编辑的 prompt（如 `module_agent_analyzer`）
3. 修改 `system_prompt` 或 `user_prompt` 字段
4. 保存文件

### 示例：修改子Agent分析的system_prompt

**原文**：
```json
"system_prompt": "你是硬件EDA审查子Agent。只分析当前模块网表，不要讨论其他模块。输出必须是严格JSON。"
```

**修改为**：
```json
"system_prompt": "你是硬件电路设计资深审查专家。严格遵循以下原则：1) 只分析当前模块网表；2) 基于工程实践和数据手册；3) 输出必须是严格JSON格式。"
```

### 方式2：Python 代码编辑

```python
from prompt_config_manager import get_prompt_manager

# 获取管理器
manager = get_prompt_manager("./prompts_config.json")

# 更新某个prompt
manager.update_prompt(
    "module_agent_analyzer",
    system="新的系统提示词",
    user="新的用户提示词"
)

# 保存到文件
manager.save_to_file()
```

## 📌 占位符说明

Prompt中的占位符会在运行时自动替换。常用占位符：

| 占位符 | 说明 |
|---|---|
| `{{module_name}}` | 模块名称（如 `power`） |
| `{{chinese_name}}` | 模块中文名称（如 `电源模块`） |
| `{{module_description}}` | 模块功能描述 |
| `{{focus_points}}` | 重点检查项（自动从module_focus_points读取） |
| `{{netlist_data}}` | 完整网表JSON |
| `{{module_netlist}}` | 单个模块的网表JSON |
| `{{datasheet_names}}` | 可用数据手册列表 |
| `{{knowledge}}` | 历史经验库 |
| `{{reference_context}}` | 历史模块库参考 |
| `{{results_summary}}` | 子Agent审查结果摘要 |

## 🎯 常见编辑场景

### 场景1：修改某个模块的重点检查项

编辑 `module_focus_points` 部分：

```json
"module_focus_points": {
  "power": [
    "检查电源网络是否存在短路或异常直连",
    "评估电源芯片规格是否满足负载电流与输入范围",
    "检查关键器件耐压与实际电压是否匹配",
    "新增检查项：检查功率分配"  ← 新增
  ]
}
```

### 场景2：添加新的功能模块

1. 在 `module_metadata` 中添加：
```json
"module_metadata": {
  "custom_module": {
    "chinese_name": "自定义模块",
    "description": "这是一个用户自定义的模块"
  }
}
```

2. 在 `module_focus_points` 中添加检查项：
```json
"module_focus_points": {
  "custom_module": [
    "检查项1",
    "检查项2"
  ]
}
```

### 场景3：修改Leader识别功能的提示词

找到 `leader_identify_function` 部分，修改 `system_prompt` 或 `user_prompt`：

```json
"leader_identify_function": {
  "description": "Leader识别功能",
  "system_prompt": "你是EDA架构分析专家...",  ← 修改
  "user_prompt": "请分析网表并识别项目功能..."  ← 修改
}
```

### 场景4：添加完整的自定义Prompt

在 `prompts` 字段中添加：

```json
"prompts": {
  "my_custom_prompt": {
    "description": "我的自定义提示词",
    "system_prompt": "你是一个...",
    "user_prompt": "请..."
  }
}
```

## 🔍 查看和验证

### 使用Python工具查看配置

```bash
python scripts/prompt_config_manager.py
```

会输出：
```
============================================================
Prompt管理系统配置摘要
============================================================
可用Prompt数: 6
已定义模块数: 8

可用Prompt列表:
  - llm_module_slicer: 网表模块切分
  - module_agent_analyzer: 子Agent模块分析
  - ...

已定义模块列表:
  - power (电源模块): 负责供电输入、稳压、去耦与电源完整性
  - ...
```

### 验证JSON格式

```bash
# 如果JSON有错误，运行时会显示
python -m json.tool prompts_config.json
```

## 💡 最佳实践

### 1. 备份原始配置

修改前建议备份：
```bash
cp prompts_config.json prompts_config.json.backup
```

### 2. 增量改进Prompt

不要一次性大改，而是小步骤迭代：
- 修改 → 测试 → 观察效果 → 再改进

### 3. 添加自定义经验到知识库

在 `prompt_repository/modules/` 下的JSON文件中的 `knowledge_bank` 字段中添加新经验：

```json
{
  "module": "power",
  "knowledge_bank": [
    {
      "date": "2024-01-15",
      "text": "某品牌电源芯片在低温下容易发生...",
      "severity": "high"
    }
  ]
}
```

### 4. 定期评估效果

定期查看 `runtime/logs/eda_review.log` 中的分析效果，根据实际改进prompt。

## 🚀 在代码中使用

各个Python文件已更新为从 `prompts_config.json` 加载prompt：

### llm_module_slicer.py
```python
from prompt_config_manager import get_prompt_manager

manager = get_prompt_manager()
system, user = manager.get_formatted_prompts(
    "llm_module_slicer",
    reference_context=...,
    netlist_data=...
)
```

### module_agent_analyzer.py
```python
system, user = manager.get_formatted_prompts(
    "module_agent_analyzer",
    module_name=...,
    chinese_name=...,
    module_description=...,
    # 其他参数
)
```

## ⚠️ 注意事项

1. **JSON格式** - 确保JSON格式正确（可用在线工具验证）
2. **占位符拼写** - 占位符名称要精确匹配，否则不会被替换
3. **编码格式** - 保存时使用 UTF-8 编码（包含中文）
4. **备份版本** - 重大改动前备份，方便回滚

## 📞 故障排查

### 问题1：修改后prompt没有生效

**解决**：
- 确认JSON格式正确
- 重新启动程序（配置在启动时加载）
- 检查占位符拼写是否正确

### 问题2：JSON格式错误

**解决**：
- 用 VS Code 或在线JSON工具验证
- 检查是否有未闭合的引号或括号
- 确保中文字符编码正确

### 问题3：Prompt未能替换占位符

**解决**：
- 检查占位符是否写成 `{{key}}` 格式
- 确认代码中传递了对应的参数
- 查看日志文件了解替换过程

## 📚 完整示例

修改 `module_agent_analyzer` 的提示词流程：

1. **打开配置文件**
   ```bash
   notepad prompts_config.json
   ```

2. **找到要修改的部分**
   ```json
   "module_agent_analyzer": {
     "description": "子Agent模块分析 - 对切分后的单个模块进行工程化审查",
     "system_prompt": "你是硬件EDA审查子Agent。...",
     "user_prompt": "模块名: {{module_name}}..."
   }
   ```

3. **修改system_prompt**
   ```json
   "system_prompt": "你是资深硬件工程师，具有15年电路设计经验。基于工程实践和数据手册进行分析。输出必须是严格JSON。"
   ```

4. **保存文件**（Ctrl+S）

5. **重新运行程序测试效果**

---

**总结**：所有prompt现在单独放在 `prompts_config.json`，方便用户随时查看和优化。修改后直接保存，重启程序即生效！

