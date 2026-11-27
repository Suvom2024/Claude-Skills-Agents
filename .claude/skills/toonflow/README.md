# Toonflow - AI 短剧漫剧创作技能

基于 [Toonflow](https://github.com/HBAI-Ltd/Toonflow-app) 项目工作流设计的 OpenClaw Skill，用于 AI 短剧/漫剧的全流程创作。

## 功能概述

- **小说转剧本**: 将小说自动转化为短剧/漫剧剧本
- **分镜脚本生成**: 生成详细的分镜脚本和运镜建议
- **AI 提示词工程**: 提供图像/视频生成的专业提示词
- **角色一致性**: 角色锚定方案，保持多画面形象一致

## 适用场景

- 📖 小说漫剧改编
- 🎬 短剧剧本创作
- 🎨 故事可视化
- 📱 内容营销视频
- 🎓 教育/培训动画

## 使用方法

当需要创作短剧/漫剧时，直接描述您的需求：

```
"帮我把这个小说改编成漫剧"
"生成一个古风短剧的分镜脚本"
"设计一个角色并生成 AI 提示词"
"写一个 3 分钟短剧的剧本"
```

## 技能结构

```
toonflow/
├── SKILL.md                    # 技能主文件
└── references/
    ├── storyboard.md           # 分镜脚本模板与参考
    ├── prompts.md              # AI 提示词参考库
    ├── character.md            # 角色锚定与一致性指南
    └── workflow-example.md     # 完整工作流示例
```

## 创作流程

1. **Phase 0**: 需求确认（内容类型、风格、格式）
2. **Phase 1**: 内容解析与剧本转化
3. **Phase 2**: 分镜脚本生成
4. **Phase 3**: AI 提示词生成
5. **Phase 4**: 制作手册输出

## 支持的 AI 工具

**图像生成**:
- Midjourney
- Stable Diffusion
- DALL-E

**视频生成**:
- Runway Gen-2
- Pika
- Kling / 可灵
- 即梦

## 参考资源

- 原始项目: https://github.com/HBAI-Ltd/Toonflow-app
- 项目官网: https://toonflow.net

## 许可证

本 Skill 参考 Toonflow 项目设计，遵循原项目 Apache 2.0 许可证。
