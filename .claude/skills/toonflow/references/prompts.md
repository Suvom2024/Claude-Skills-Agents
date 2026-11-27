# AI 提示词参考库

## 图像生成提示词

### 基础结构

```
[主体描述], [场景环境], [光照条件], 
[艺术风格], [质量参数], [负面提示词]
```

### 风格关键词

#### 古风/国风
```
Chinese ink painting style, ancient Chinese architecture,
traditional hanfu clothing, misty mountains, ethereal atmosphere,
flowing silk, lotus pond, willow tree, poetic scene
```

#### 现代/都市
```
Modern cityscape, neon lights, skyscraper, bustling street,
fashionable outfit, contemporary interior, urban nightlife,
cinematic lighting, shallow depth of field
```

#### 玄幻/奇幻
```
Fantasy world, magical effects, floating islands, mythical creatures,
epic scale, dramatic sky, glowing particles, ancient ruins,
unreal engine 5, octane render
```

#### 科幻/未来
```
Sci-fi city, cyberpunk aesthetic, holographic displays, flying vehicles,
neon noir, futuristic architecture, advanced technology,
blade runner style, matrix aesthetic
```

### 质量参数

**通用质量词**:
```
masterpiece, best quality, highly detailed, 8k resolution,
sharp focus, professional lighting, award winning, trending on artstation
```

**负面提示词**:
```
low quality, blurry, distorted, deformed, ugly, duplicate,
bad anatomy, extra limbs, missing fingers, watermark, signature
```

### 光照关键词

| 光照类型 | 关键词 |
|----------|--------|
| 自然光 | natural lighting, sunlight, golden hour |
| 柔光 | soft lighting, diffused light, overcast |
| 硬光 | hard lighting, direct sunlight, harsh shadows |
| 轮廓光 | rim lighting, backlit, silhouette |
| 氛围光 | atmospheric lighting, volumetric fog, god rays |
| 霓虹光 | neon lighting, cyberpunk glow, colored lights |

### 景别关键词

| 景别 | 英文描述 |
|------|----------|
| 远景 | wide shot, establishing shot, landscape view |
| 全景 | full shot, long shot |
| 中景 | medium shot, waist up |
| 近景 | close up, chest up |
| 特写 | extreme close up, detailed shot |

## 视频生成提示词

### 基础结构

```
[画面内容], [镜头运动], [动作描述], 
[光照氛围], [风格参考], [技术参数]
```

### 镜头运动关键词

| 运动类型 | 关键词 |
|----------|--------|
| 推 | push in, zoom in, dolly in |
| 拉 | pull out, zoom out, dolly out |
| 摇 | pan left/right, tilt up/down |
| 移 | tracking shot, dolly movement |
| 跟 | follow shot, handheld camera |
| 升 | crane up, aerial shot rising |
| 降 | crane down, aerial shot descending |

### 动作描述关键词

**人物动作**:
```
walking gracefully, running fast, standing still, sitting down,
looking around, turning head, waving hand, bowing slightly
```

**环境动态**:
```
wind blowing, leaves falling, water flowing, clouds moving,
sun setting, rain falling, snow falling, smoke rising
```

**特效动作**:
```
magical particles swirling, energy beam shooting, explosion happening,
teleportation effect, transformation sequence
```

### 视频质量参数

**正向**:
```
smooth motion, high frame rate, cinematic quality,
professional cinematography, stable camera work
```

**负面**:
```
jittery motion, shaky camera, blurry motion, inconsistent lighting
```

## 角色锚定提示词

### 角色描述结构

```
[性别/年龄], [发型/发色], [面部特征], 
[服装描述], [标志性元素], [风格参考]
```

### 古风角色示例

**男性角色 - 剑客**
```
young man, long black hair tied in topknot, sharp facial features,
flowing white robes with blue trim, jade pendant, ancient Chinese style,
confident expression, holding sword, detailed fabric texture
```

**女性角色 - 仙子**
```
young woman, long flowing black hair, delicate facial features,
pale skin, ethereal hanfu dress in light pink and white,
jade hairpin, lotus flower accessory, graceful posture,
dreamy expression, soft lighting
```

### 现代角色示例

**男性角色 - 职场精英**
```
young professional man, short styled hair, clean shaven,
sharp jawline, wearing tailored suit, wristwatch, confident stance,
modern office background, professional lighting
```

**女性角色 - 时尚女孩**
```
young fashionable woman, shoulder-length hair with highlights,
expressive eyes, stylish casual outfit, trendy accessories,
natural makeup, urban street background, golden hour lighting
```

### 一致性保持技巧

1. **固定特征优先**: 先描述最独特的特征
2. **颜色具体化**: 使用具体的颜色名称
3. **参考图像**: 使用 seed 值或参考图
4. **负面约束**: 排除可能的变异元素

## 场景提示词模板

### 古风场景

**宫殿内景**
```
ancient Chinese palace interior, ornate wooden architecture,
red pillars and golden decorations, silk curtains, incense burner,
soft warm lighting through windows, traditional furniture,
highly detailed, masterpiece
```

**山水外景**
```
traditional Chinese landscape, misty mountains in background,
flowing river, ancient pine trees, small pavilion, 
ink wash painting style, atmospheric perspective,
serene and peaceful mood
```

### 现代场景

**办公室**
```
modern office interior, glass windows with city view,
minimalist furniture, computer monitors, desk with documents,
fluorescent lighting, professional atmosphere, clean and organized
```

**咖啡厅**
```
cozy coffee shop interior, warm ambient lighting,
wooden tables and chairs, coffee cups, window with street view,
soft bokeh background, relaxed atmosphere, afternoon light
```

### 玄幻场景

**仙境**
```
ethereal fairyland, floating islands in clouds,
ancient celestial palace, rainbow bridge, mystical flowers,
glowing mist, magical energy particles, divine atmosphere,
heavenly lighting, surreal beauty
```

**魔界**
```
dark demonic realm, lava flows, obsidian structures,
red glowing sky, twisted trees, ancient ruins,
atmospheric fog, ominous lighting, dangerous atmosphere
```

## 情绪氛围提示词

| 情绪 | 关键词 |
|------|--------|
| 浪漫 | romantic, dreamy, soft focus, warm colors |
| 悲伤 | melancholic, tearful, muted colors, rain |
| 紧张 | tense, dramatic lighting, high contrast |
| 恐怖 | horror, dark shadows, unsettling atmosphere |
| 欢乐 | joyful, bright colors, sunny, energetic |
| 神秘 | mysterious, foggy, dim lighting, shadows |

## 工具特定提示词

### Midjourney 参数
```
--ar 16:9      # 宽屏比例
--ar 9:16      # 竖屏比例
--v 6          # 版本 6
--s 750        # 风格化程度
--q 2          # 质量
--seed 12345   # 种子值
```

### Stable Diffusion 参数
```
Steps: 30
CFG Scale: 7
Sampler: DPM++ 2M Karras
Size: 512x768
```

### 即梦/可灵提示词技巧
- 使用中文描述细节
- 明确指定镜头运动
- 控制动作复杂度
- 分步骤生成复杂场景
