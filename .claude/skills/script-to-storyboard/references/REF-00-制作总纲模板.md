# REF-00 制作总纲模板
> Script-to-Storyboard Skill · 启动问卷 & 视觉基准文档规范
> 版本：v1.0 | 2026-05-12

---

## 一、用途说明

本文档定义 Skill 启动时的**交互问卷**流程，以及由问卷答案自动生成的**视觉基准文档（Visual Baseline Document，VBD）**的结构规范。

VBD 是整个工作流的锚点，后续所有 Phase 均须引用其中的参数，确保风格统一、技术规格一致。

---

## 二、启动问卷（Skill 交互脚本）

Skill 启动后，按以下顺序向用户提问。每个问题标注：是否必填、默认值。

### Q1. 画面风格 ⭐必填
```
请描述本项目的整体视觉风格。例如：
- 写实电影感（如《流浪地球》质感）
- 写实人像（真实演员感）
- 概念艺术风（如暗黑史诗）
- 日系动画风
- 欧美漫画风
- 其他（请描述）

如有风格参考图，请提供。
```

### Q2. 目标媒介与画幅 ⭐必填
```
请选择目标媒介和画幅：
① 竖屏短视频 9:16（抖音/快手/Reels）
② 横屏宽幅 16:9（YouTube/B站）
③ 电影宽幅 2.39:1（变形宽银幕）
④ 电影标准 1.85:1
⑤ 正方形 1:1
⑥ 其他（请说明）
```

### Q3. 色调与光线倾向 ⭐必填
```
请描述整体色调偏向：
- 冷暖倾向（暖调/冷调/中性）
- 对比度（高对比/低对比/柔和）
- 光线风格（自然光/打光感/剧场光/黑暗低调）
- 饱和度（鲜艳/褪色胶片感/克制自然）
```

### Q4. 生图目标模型 ⭐必填
```
请选择主要使用的生图平台/模型：
① Midjourney
② Stable Diffusion（请注明底模）
③ Flux
④ DALL-E 3
⑤ 即梦/通义万相/其他中文平台
⑥ 混用（请说明主力模型）
```

### Q5. 图生视频目标模型 ⭐必填
```
请选择主要使用的图生视频模型：
① Kling（可灵）
② Runway Gen-3/4
③ Pika
④ Sora
⑤ 即梦视频
⑥ 混用（请说明主力模型）
```

### Q6. Prompt 语言 | 默认：英文
```
生图 prompt 和视频 prompt 使用什么语言？
① 英文（推荐，兼容性最好）
② 中文
③ 中英混合
```

### Q7. 镜头时长偏好 | 默认：3-5秒
```
单个镜头的默认时长范围是？
例如：2-4秒 / 3-6秒 / 按情节灵活设定
```

### Q8. 特殊约束（可选）
```
是否有需要贯穿全片的特殊视觉约束？例如：
- 特定禁忌（不能出现某类元素）
- IP 合规要求
- 平台审核约束
- 其他定制要求
```

---

## 三、视觉基准文档（VBD）结构规范

问卷完成后，Skill 自动生成 VBD，格式如下：

```yaml
# Visual Baseline Document
# 生成时间: [timestamp]
# 项目名称: [从剧本标题提取]

project:
  title: ""
  created_at: ""

visual_style:
  description: ""          # Q1 答案
  reference_images: []     # 用户提供的参考图路径（可选）
  style_keywords: []       # 从 Q1 提取的关键词（供 prompt 引用）

format:
  aspect_ratio: ""         # Q2，如 "9:16" / "2.39:1"
  medium: ""               # 如 "short_video" / "film"

color_tone:
  warmth: ""               # 暖调/冷调/中性
  contrast: ""             # 高/低/柔和
  lighting_style: ""
  saturation: ""
  tone_keywords: []        # 供 prompt 引用的色调词

technical:
  image_model: ""          # Q4
  video_model: ""          # Q5
  prompt_language: "en"    # Q6
  default_shot_duration: "3-5s"  # Q7

constraints:
  global_prohibitions: []  # Q8，全局禁忌词
  platform_rules: []
  custom_notes: ""
```

---

## 四、VBD 在各 Phase 中的引用规则

| Phase | 必须引用的 VBD 字段 |
|-------|-------------------|
| Phase 1 镜头列表 | `format.aspect_ratio`（影响景别判断） |
| Phase 2 故事板 | `visual_style.style_keywords`、`color_tone.lighting_style` |
| Phase 3 视觉设定 | `visual_style`（全部）、`technical.image_model` |
| Phase 4 生图 prompt | `visual_style.style_keywords`、`color_tone.tone_keywords`、`format.aspect_ratio`、`technical.image_model`、`constraints.global_prohibitions` |
| Phase 5 视频 prompt | `technical.video_model`、`technical.default_shot_duration`、`constraints.global_prohibitions` |

---

## 五、约束传递机制

VBD 中的 `constraints.global_prohibitions` 字段是**全局禁忌词表**，对所有 prompt 生成环节强制生效。

执行规则：
- Phase 4/5 生成的每一条 prompt，结尾必须追加 negative prompt 或排除指令
- QA I/II 检查时，禁忌词合规性是必检项

---

> 本文档由 Script-to-Storyboard Skill 在 Phase 0 问卷结束后自动填充并输出。
