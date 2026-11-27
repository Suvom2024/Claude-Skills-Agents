# REF-04 Prompt 工程规范
> Script-to-Storyboard Skill · Phase 4（生图 prompt）& Phase 5（视频 prompt）
> 版本：v1.0 | 2026-05-12

---

## 一、Phase 4/5 任务定义

**Phase 4**
- 输入：故事板（Phase 2）+ 视觉设定文档 VID（Phase 3）+ 视觉基准文档 VBD（Phase 0）
- 输出：分镜生图 prompt 清单

**Phase 5**
- 输入：分镜生图 prompt 清单（Phase 4）+ 故事板（Phase 2）
- 输出：完整 prompt 清单（生图 prompt + 图生视频 prompt）

---

## 二、生图 Prompt 结构模板

### 2.1 标准结构（7层）

每一条生图 prompt 按以下顺序构建：

```
[1. 主体描述] + [2. 角色锚点引用] + [3. 场景锚点引用] + 
[4. 镜头参数] + [5. 画面氛围] + [6. 风格基准] + [7. 技术质量]
```

**详细说明**：

| 层级 | 内容 | 来源 |
|------|------|------|
| 1. 主体描述 | 人物动作、位置、表情（本镜头具体内容） | 故事板 `action_desc` + `dialogue` |
| 2. 角色锚点 | 引用 VID 中角色的 `visual_keywords` | REF-03 CHAR 字段 |
| 3. 场景锚点 | 引用 VID 中场景的 `visual_keywords` | REF-03 LOC 字段 |
| 4. 镜头参数 | 景别 + 镜头角度 + 构图 | 故事板 `shot_size` + `angle` |
| 5. 画面氛围 | 情绪基调 + 色调 | 故事板 `emotion` + VBD `color_tone` |
| 6. 风格基准 | 整体美术风格 | VBD `visual_style.style_keywords` |
| 7. 技术质量 | 画幅 + 质量参数 + 负向提示词 | VBD `format` + `constraints` |

### 2.2 生图 Prompt 示例

```
// S003 李明转身特写

[主体] A 32-year-old Chinese male turning to face camera, sharp angry expression,
tense jaw, sharp dark eyes with suppressed fury, slight frown

[角色] CHAR-001: short neat black hair, angular jaw, lean build, worn gray button-up shirt

[场景] LOC-001: modern apartment living room, evening warm backlight from window,
slightly cluttered background, warm interior lamp light

[镜头] close-up (CU), eye-level angle, subject centered with slight off-center bias,
shallow depth of field, background softly bokeh

[氛围] tense confrontational mood, high contrast, warm-to-cool color tension

[风格] cinematic photorealistic, [style keywords from VBD]

[技术] 2:3 vertical / 16:9 horizontal [from VBD aspect ratio],
8K detail, film grain subtle, sharp eyes, real skin texture
negative: cartoon, anime, extra characters, text watermarks, deformed hands
```

### 2.3 锚点引用写法

Phase 4 的每条 prompt 必须标注所引用的锚点 ID：

```markdown
<!-- 引用: CHAR-001-LiMing, LOC-001-LiMingHome -->
[prompt 内容]
```

---

## 三、图生视频 Prompt 结构模板

### 3.1 标准结构（6层）

```
[1. 起始画面状态] + [2. 主体运动] + [3. 镜头运动] + 
[4. 时长与节奏] + [5. 台词/音效指令] + [6. 技术约束]
```

**详细说明**：

| 层级 | 内容 | 来源 |
|------|------|------|
| 1. 起始画面状态 | 与生图 prompt 一致的场景状态描述（锚定起始帧） | Phase 4 生图 prompt 简化版 |
| 2. 主体运动 | 人物/主体的动作轨迹（必须描述，不只是镜头运动） | 故事板 `action_desc` |
| 3. 镜头运动 | 运镜类型和方向 | 故事板 `camera_move` |
| 4. 时长与节奏 | 明确视频时长（秒），运动节奏（slow/steady/fast） | 故事板 `duration` + VBD 默认值 |
| 5. 台词/音效 | 口型/台词提示 + 环境音效 | 故事板 `dialogue` + `sfx` |
| 6. 技术约束 | 模型适配指令 + 禁忌（无配乐、无闪烁等） | VBD `technical.video_model` |

### 3.2 视频 Prompt 示例（Kling 格式）

```
// S003 视频 prompt（Kling）

起始帧：Man standing in warmly lit living room, turning to face camera,
close-up framing, sharp emotional expression

主体运动：Subject turns head from profile to full-face facing camera,
jaw tightens, eyes narrow with controlled anger, slight forward lean of head

镜头运动：Static camera, no movement, shallow DOF maintained

时长：3 seconds, steady pace

口型/台词：Subject speaks: "你到底想怎样？" — lip sync at 1.5s mark, brief line

音效：low ambient interior room tone, no music

禁忌：no camera shake, no flash cuts, no background character movement,
no music or score, no subtitle overlays
```

### 3.3 各视频模型 Prompt 适配规则

| 模型 | Prompt 风格 | 注意事项 |
|------|------------|---------|
| Kling（可灵）| 中文/英文均可，描述型 | 支持"镜头语言"、"运镜模式"描述，时长参数直接填写 |
| Runway Gen-3/4 | 英文，电影术语导向 | 使用标准电影运镜词（dolly in/out, tracking, crane），时长有上限 |
| Pika | 英文，简洁 | Prompt 不宜过长，聚焦主要动作和运镜 |
| Sora | 英文，叙事型 | 可以写较长的场景叙事描述，支持复杂镜头设计 |
| 即梦视频 | 中文，描述型 | 用自然语言描述即可，支持中文运镜词 |

---

## 四、完整 Prompt 清单输出格式

Phase 5 完成后输出格式：

```markdown
# 完整 Prompt 清单
## 项目：[项目名称]

---

### S001 | SC01 李明家·客厅 | 远景 | 4s

**景别**：WS | **运镜**：Static | **转场**：Cut

**剧情描述**：李明从沙发站起走向窗边，王芳坐着未动，开场建立空间关系

**台词**：— | **音效**：室内环境音

---

**生图 prompt**：
<!-- 引用: LOC-001-LiMingHome, CHAR-001-LiMing, CHAR-002-WangFang -->
```
[prompt 内容]
```

**图生视频 prompt**：
```
[prompt 内容]
```

---

### S002 | ...
```

---

## 五、Prompt 质量标准

### 5.1 生图 Prompt 检查项

| 检查项 | 标准 |
|-------|------|
| 角色完整性 | 场景内所有出场角色均在 prompt 中有描述 |
| 锚点引用 | 已标注所有引用的 CHAR/LOC/PROP ID |
| 镜头参数 | 景别、角度均已包含 |
| 风格一致性 | style_keywords 来自 VBD，全片一致 |
| 禁忌词 | 已追加 negative prompt，包含 VBD 全局禁忌 |
| 画幅适配 | 已指定正确的宽高比 |

### 5.2 视频 Prompt 检查项

| 检查项 | 标准 |
|-------|------|
| 主体运动 | 已描述人物/主体的具体动作（非仅镜头运动） |
| 镜头运动 | 与故事板 `camera_move` 一致 |
| 时长 | 已明确指定秒数 |
| 台词处理 | 有台词的镜头已包含口型/台词时机提示 |
| 配乐禁忌 | **每条视频 prompt 均必须包含 "no music/score" 指令** |
| 音效 | 已包含或明确排除音效描述 |
| 模型适配 | Prompt 格式符合目标视频模型语法 |

---

## 六、常用 Prompt 元素词库

### 画面质量词（适用于生图）
```
8K detail, photorealistic, cinematic quality, film grain subtle, sharp focus,
real skin texture, shallow depth of field, professional photography lighting
```

### 镜头感词
```
shot on [camera model], anamorphic lens flare, bokeh background,
cinematic color grade, film negative scan quality
```

### 禁忌词（基础版，可扩展）
```
no text, no watermarks, no logos, no subtitles, no UI overlay,
no cartoon, no anime, no extra limbs, no deformed fingers, no face distortion,
no extra characters, no duplicate subjects
```

### 视频禁忌词（每条必加）
```
no music, no background score, no camera shake (unless specified),
no subtitle overlay, no flash cuts, no freeze frames
```

---

> 本规范需结合 VBD（REF-00）和 VID（REF-03）动态填入项目特定参数。
> Phase 4/5 输出结果将接受 REF-05 QA II 的检查。
