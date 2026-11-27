# 新 toolkit skill 保存位置

已保存的新 MATLAB Agentic Toolkit 风格 skill 位于：

```text
C:\Users\ffggf\Desktop\老张skill\_external\matlab-agentic-toolkit\skills-catalog\power-electronics-simulation\matlab-power-electronics-sim
```

全局调用入口位于：

```text
C:\Users\ffggf\.agents\skills\matlab-power-electronics-sim
```

当前统一 skill 入口位于：

```text
C:\Users\ffggf\Desktop\老张skill\skill
```

完整旧经验入口位于：

```text
C:\Users\ffggf\Desktop\老张skill\_external\matlab-agentic-toolkit\skills-catalog\power-electronics-simulation\matlab-power-electronics-sim\reference\legacy-corpus-index.md
```

这里已经包含旧主 skill 原文、模型分册、高级模型说明、研究报告、电子负载案例、模型资产和旧 MATLAB 脚本。

如果需要全局发现当前 skill，可链接到：

```text
C:\Users\ffggf\.agents\skills\skill
```

## 模型资产位置（重构后）

```text
基础模型（按拓扑分类）: C:\Users\ffggf\Desktop\老张skill\models\
高级模型（10个）:        C:\Users\ffggf\Desktop\老张skill\advanced_models\
竞赛设计:               C:\Users\ffggf\Desktop\老张skill\contest-designs\
电子负载案例:            C:\Users\ffggf\Desktop\老张skill\DC_Electronic_Load\
LLC 谐振:              C:\Users\ffggf\Desktop\老张skill\LLC_Resonant\
LLC V2:                C:\Users\ffggf\Desktop\老张skill\LLC_V2\
SOC 估算:              C:\Users\ffggf\Desktop\老张skill\SOC_Estimation\
```

## 调用关系

```text
skill/
  -> 指向/承接 matlab-power-electronics-sim (新 toolkit)
  -> 模型资产在 models/ 和各子目录
  -> 通过 MATLAB MCP Core Server 调用 MATLAB/Simulink
```

## MCP 工具职责

| 工具 | 用途 |
|---|---|
| `detect_matlab_toolboxes` | 检测 MATLAB 版本和工具箱 |
| `evaluate_matlab_code` | 执行短 MATLAB 探针和小段诊断 |
| `run_matlab_file` | 运行完整 `.m` 建模、修改、仿真脚本 |
| `check_matlab_code` | 对生成脚本做 Code Analyzer 静态检查 |

不要把 skill 理解为仿真引擎。skill 是经验和流程，MCP server 才是 MATLAB 执行通道。
