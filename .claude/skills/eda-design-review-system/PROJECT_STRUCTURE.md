# 项目目录结构说明

## 目标
将“代码 / 文档 / 运行时产物 / 历史遗留”分层，保持目录清晰、可维护。

## 当前结构
- scripts/: 核心业务代码
- docs/: 项目文档与方法说明
- runtime/: 运行时目录（缓存、临时切分、报告输出）
- archive/: 历史遗留与旧产物归档
- prompt_repository/: 模块提示词资产库
- assets/: 示例输入
- templates/: 模板文件

## 归档策略
- 旧测试脚本与不再维护文件 -> archive/legacy/
- 旧运行产物（旧输出/旧缓存/旧临时）-> archive/runtime_legacy/

## 运行目录约定
- 日志: runtime/logs/
- 报告输出: runtime/eda_review_output/
- 数据手册缓存: runtime/datasheet_cache/
- 临时模块网表: runtime/temp/module_netlists/

## 维护建议
1. 新增运行时目录统一放到 runtime/
2. 已废弃文件不要删除，先放 archive/
3. 对外文档统一放 docs/
