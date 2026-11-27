# REF-03 视觉设计系统
> Script-to-Storyboard Skill · Phase 3：视觉设定 prompt 生成
> 版本：v1.0 | 2026-05-12

---

## 一、Phase 3 任务定义

**输入**：Phase 1 输出的角色/场景/道具清单 + Phase 0 的视觉基准文档（VBD）

**核心任务**：基于风格方向和剧本内容，为所有主要人物、场景、道具生成视觉设定 prompt，建立全片的视觉锚点体系。

**输出**：视觉设定 prompt 文档（Visual Identity Document，VID），包含：
- 角色设定转面卡 prompt（CHAR）
- 场景概念图 prompt（LOC）
- 重要道具设定 prompt（PROP）

**与 Phase 2 并行执行**，两者共同依赖 Phase 1 输出。

---

## 二、锚点 ID 命名规范

每个视觉元素必须有唯一锚点 ID，贯穿 Phase 4/5 的所有 prompt。

| 类型 | 格式 | 示例 |
|------|------|------|
| 角色 | `CHAR-XXX-名称拼音` | `CHAR-001-LiMing` |
| 场景 | `LOC-XXX-场景简称` | `LOC-001-LiMingHome` |
| 道具 | `PROP-XXX-道具名称` | `PROP-001-BrokenCup` |

---

## 三、角色设定转面卡 Prompt 规范

### 3.1 转面卡结构要求（强制）

所有角色设定图必须输出为**3:2 横版转面卡（Turnaround Sheet / Model Sheet）**，版式规范如下：

**版式布局**（单张合成图）：

```
左侧（约60%宽度）：两张大图上下排列
  ① 全身正视站姿（中性站姿，手臂自然下垂）
  ② 全身90°侧视站姿（中性站姿）

右侧（约40%宽度）：2×3 网格六张头部小图
  ①头部正面（neutral）
  ②头部背面（back of head，用于发型与头型一致性）
  ③头部左45°（neutral）
  ④头部右45°（neutral）
  ⑤表情特写：开心/愉悦（happy，笑但克制不夸张）
  ⑥表情特写：生气/愤怒（angry，眉眼紧张但不夸张变形）
```

### 3.2 通用技术要求（强制追加到所有角色 prompt）

```
// 背景与质感
ultra clean pure white background, soft subtle shadow under feet only, no backdrop elements
studio-quality photorealistic rendering, cinematic portrait quality, 8K detail resolution
real skin microdetail (visible pores and fine lines, no airbrushing, no plastic skin), sharp focused eyes

// 画面约束
NO readable text anywhere in image (no FRONT/SIDE/BACK labels, no captions, no logos, no UI overlays, no watermarks)
NO cartoon or anime style, NO extra characters, NO morphed fingers or extra limbs or face distortion
ALL SIX small portraits must show the SAME face with SAME hairline

// 一致性
uniform lighting and color across all sub-frames, consistent exposure in all panels
face identity anchor: jawline contour, cheekbones, chin shape, eye shape, brow shape, nose bridge/wings, lip thickness and corner shape, age impression must be strictly identical across all panels
hairline and hairstyle must be consistent; the reference photo face is the sole identity anchor
```

### 3.3 角色 Prompt 模板

```yaml
# CHAR-001-LiMing
char_id: CHAR-001-LiMing
char_name: 李明
first_appearance: S001

# 身份描述（从剧本提取）
identity_description: |
  [年龄]岁[性别][种族/民族]，[职业/身份]，气质[描述]

# 外形关键词（用于 Phase 4 引用）
visual_keywords:
  face: ""      # 脸型、五官特征关键词
  hair: ""      # 发型、发色
  build: ""     # 体型、身高印象
  style: ""     # 服装风格（结合剧本）
  expression: ""  # 标志性表情气质

# 转面卡 prompt（英文，适配 image_model）
turnaround_prompt: |
  [character description]
  
  3:2 horizontal character turnaround sheet (model sheet), ultra clean pure white background,
  soft subtle shadow under feet only.
  
  Layout: single composite image with clean grid, unified lighting and color.
  Left side (~60% width): two large panels stacked vertically:
  TOP - full body front view, neutral standing pose, arms relaxed at sides;
  BOTTOM - full body 90-degree side view, neutral standing pose.
  Right side (~40% width): 2×3 grid of six head portraits:
  (1) head front view neutral; (2) head back view showing hairstyle;
  (3) head left 45° neutral; (4) head right 45° neutral;
  (5) close-up happy expression (genuine smile, not exaggerated);
  (6) close-up angry expression (tense brow and eyes, not distorted).
  
  Quality: studio photorealistic, cinematic portrait quality, 8K detail,
  real skin texture (pores and fine lines visible), sharp focused eyes, film grain subtle.
  
  STRICT CONSTRAINTS:
  - Face identity must be strictly consistent across all panels (jawline, cheekbones, chin, eye shape, brow shape, nose, lip shape)
  - All six small portraits must show the exact same face with the same hairline
  - NO readable text anywhere (no FRONT/SIDE/BACK labels, no captions, no watermarks)
  - NO cartoon/anime style; NO extra characters; NO finger deformities; NO face drift
  - Uniform exposure and color across all sub-frames
```

### 3.4 角色 Prompt 中的身份描述写法示例

```
A 32-year-old Chinese male, lean build, approximately 178cm tall,
short neat black hair with slight wave, defined angular jaw, sharp dark eyes,
wearing a slightly worn gray button-up shirt and dark slacks,
carrying an air of quiet tension and suppressed emotion.
```

---

## 四、场景概念图 Prompt 规范

### 4.1 场景图结构要求

场景设定图需体现**多角度视图**，确保场景空间逻辑一致。

**版式布局**（根据场景复杂度选择）：

**简单场景（单主要空间）**：
```
横版 16:9，单张全景概念图
展示最具代表性的角度，体现空间氛围
```

**复杂场景（需要多角度）**：
```
2×2 网格版式：
① 主要入射角度（观众最常见的拍摄角度）
② 反向角度（背对主角度）
③ 关键道具/细节特写
④ 全景鸟瞰或宽景（建立空间布局感）
```

### 4.2 场景 Prompt 模板

```yaml
# LOC-001-LiMingHome
loc_id: LOC-001-LiMingHome
loc_name: 李明家·客厅
first_appearance: S001

# 空间描述
location_description: |
  [空间类型]，[时代/年代]，[面积/风格]，[采光/氛围]

# 视觉关键词（用于 Phase 4 引用）
visual_keywords:
  architecture: ""    # 建筑/室内风格
  lighting: ""        # 光线来源和质感
  color_palette: ""   # 主色调
  mood: ""            # 整体氛围
  key_elements: []    # 标志性视觉元素

# 概念图 prompt（英文）
concept_prompt: |
  [scene description]
  
  [style reference from VBD]
  
  Cinematic production design concept art, [aspect ratio from VBD],
  [lighting description], [color palette description],
  photorealistic, detailed environment, no characters present,
  film location scout quality, [mood keywords]
```

### 4.3 场景一致性约束

- 同一场景在多个镜头中出现时，所有生图 prompt 必须引用相同的 `loc_id` 和 `visual_keywords`
- 场景的光线方向需在 Phase 4 中保持一致（除非剧情有时间/天气变化）
- 场景背景细节（如窗外景色、墙上装饰）需在首次定义后冻结，不得随意变化

---

## 五、道具设定 Prompt 规范

### 5.1 道具图结构要求

道具设定图需体现**360°多角度**，确保形态一致性。

**版式布局**：
```
横版 16:9 或 3:2，多角度拼图：
① 正面视图
② 背面视图（或底部）
③ 左侧45°
④ 右侧45°
⑤ 关键细节特写（磨损/纹理/铭文等）
可选：使用状态对比图（完好/损坏/特殊状态）
```

### 5.2 道具 Prompt 模板

```yaml
# PROP-001-BrokenCup
prop_id: PROP-001-BrokenCup
prop_name: 破碎的杯子
related_shots: [S003, S007]

# 道具描述
prop_description: |
  [材质]，[尺寸/形状]，[年代/风格]，[磨损/特殊标记]，[叙事意义]

# 视觉关键词（用于 Phase 4 引用）
visual_keywords:
  material: ""
  color: ""
  condition: ""     # 完好/破损/污迹等状态
  distinctive: ""   # 标志性特征

# 设定图 prompt（英文）
prop_prompt: |
  [prop description] product design reference sheet,
  white background, multiple angles:
  front view, back view, left 45°, right 45°, detail close-up,
  product photography quality, [material texture] detail,
  [lighting style from VBD], no text labels, 8K detail
```

---

## 六、视觉设定文档（VID）整体输出格式

Phase 3 输出为一份完整的 Markdown + YAML 混合文档：

```
# 视觉设定文档（VID）
## 项目：[项目名称]
## 生成时间：[timestamp]

---

## CHARACTERS（角色设定）

### CHAR-001-LiMing
[YAML 块]

### CHAR-002-WangFang
[YAML 块]

---

## LOCATIONS（场景设定）

### LOC-001-LiMingHome
[YAML 块]

---

## PROPS（道具设定）

### PROP-001-BrokenCup
[YAML 块]

---

## 视觉一致性约束摘要

| 约束类型 | 内容 |
|---------|------|
| 全局风格 | [来自 VBD] |
| 全局禁忌词 | [来自 VBD] |
| 色调基准 | [来自 VBD] |
```

---

## 七、质量自检清单（Phase 3 完成前）

- [ ] Phase 1 角色清单中的所有角色均已生成 CHAR 条目
- [ ] Phase 1 场景清单中的所有场景均已生成 LOC 条目
- [ ] Phase 1 道具清单中的所有重要道具均已生成 PROP 条目
- [ ] 所有 visual_keywords 字段已填写（供 Phase 4 引用）
- [ ] 所有 prompt 均已追加通用技术要求和全局禁忌词（来自 VBD）
- [ ] 场景之间的光线/色调方向与 VBD 一致
- [ ] 锚点 ID 编号连续，命名规范

---

> 本文档生成的设定 prompt 将被 Phase 4 的生图 prompt 直接引用。
> 确保本文档在 Phase 4 开始前已完成 QA I 审查。
