# 旧模型经验包摘要

旧经验包来源（已归档到 _external toolkit，原目录已清理）：

```text
原始位置（已删除）: power-electronics-sim/SKILL.md, power-electronics-sim/models/
当前模型位置:       C:\Users\ffggf\Desktop\老张skill\models\（按拓扑分类）
高级模型:          C:\Users\ffggf\Desktop\老张skill\advanced_models\
研究文档:          C:\Users\ffggf\Desktop\老张skill\research\
电子负载:          C:\Users\ffggf\Desktop\老张skill\DC_Electronic_Load\
```

## 已合并经验

- 36 个基础 `.slx` 模型：Buck、PFC、REC、DC-AC、三相整流、CSR、TNPC、MPPT、Vienna、ANPC、I-NPC、CHB、UPS、SOC、LLC 等。
- 10 个高级模型：Totem-Pole GaN PFC、MMC-HVDC、PMSM FOC、VSG、CLLLC、FCS-MPC、LADRC、TPS-DAB、三相交错 Boost PFC、STATCOM。
- 42 个研究方向：先进 DC-DC、SiC/GaN 高频、微电网/EV/储能、先进控制、新能源并网。
- 关键工程经验：Simscape 物理端口连接、`powerlib` 模块路径、`Linear Transformer` 参数、Goto/From 分层布线、正交路由、仿真发散、数据类型冲突、控制极性、PMSM 角度校准。

## 关键使用原则

- 先跑环境检测，再建模。
- 复杂操作写 `.m` 脚本并用 MCP 运行。
- 旧 `powerlib/*` 路径适合 R2025b 及以前；R2026a+ 要注意迁移风险。
- 每个模型必须用数值指标验证，不只看波形窗口。
- 修改原始 `.slx` 前优先另存派生版本。

## 完整遗产语料位置

为了避免摘要遗漏，完整旧经验已经嵌入完整 skill：

```text
C:\Users\ffggf\Desktop\老张skill\_external\matlab-agentic-toolkit\skills-catalog\power-electronics-simulation\matlab-power-electronics-sim\reference\legacy-corpus-index.md
```

覆盖内容：

- `reference\legacy-corpus\power-electronics-sim-SKILL.md`：旧主 skill 原文。
- `reference\legacy-corpus\base-models\`：10 份基础模型分册原文。
- `reference\legacy-corpus\advanced-models\`：10 个高级模型 README + 对比报告。
- `reference\legacy-corpus\research\`：6 份研究报告原文。
- `reference\legacy-corpus\applications\DC_Electronic_Load_README.md`：电子负载案例报告。
- `assets\model-corpus\`：68 个 `.slx`、1 个 `.slxc`、3 个 `.mat` 模型/结果资产。
- `scripts\legacy\LLC_Resonant\`：旧 LLC 生成脚本和说明脚本。
