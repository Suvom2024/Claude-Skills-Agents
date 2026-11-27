# Toonflow 创作工作流示例

## 示例项目: 古风爱情故事《烟雨桥头》

---

## Phase 0: 需求确认

**项目信息**:
- 原始内容: 原创古风爱情短篇小说
- 目标格式: 漫剧（10集 × 1分钟）
- 风格定位: 古风、唯美、水墨风格
- AI工具: Midjourney（图像）+ 即梦（视频）

---

## Phase 1: 剧本转化

### 故事大纲

```
第一集: 烟雨相遇
├── 场景: 江南小镇，春雨绵绵
├── 情节: 男主在桥头避雨，女主撑伞经过
└── 情感: 初见心动

第二集: 琴音传情
├── 场景: 茶楼内
├── 情节: 男主弹琴，女主被琴声吸引
└── 情感: 暗生情愫

...（后续集数省略）
```

### 第一集详细剧本

```markdown
## 第一集: 烟雨相遇

**时长**: 60秒
**场景数**: 5

### 场景 01: 雨景开场
**地点**: 江南水乡小镇
**时间**: 春日午后，细雨绵绵
**氛围**: 诗意、朦胧

**画面描述**:
烟雨笼罩的江南小镇，青石板路湿漉漉的，
白墙黛瓦若隐若现，远处的拱桥朦胧在雨雾中。

**旁白**: "那年春雨，我在这桥头遇见了她..."

---

### 场景 02: 男主出场
**地点**: 桥头避雨处
**时间**: 连续

**画面描述**:
白衣书生站在桥头的廊下避雨，
望着雨中的景色，神情有些忧郁。

**动作**: 轻叹一声，整理被风吹动的衣袖

---

### 场景 03: 女主出场
**地点**: 桥头石板路
**时间**: 连续

**画面描述**:
青衣女子撑着油纸伞从雨中走来，
步态优雅，裙摆在风中轻轻飘动。

**动作**: 脚步放缓，抬头看向避雨的男主

---

### 场景 04: 目光相遇
**地点**: 桥头
**时间**: 连续
**情绪**: 心动、时间静止

**画面描述**:
两人目光相遇的瞬间，
雨声仿佛都消失了，
周围的一切都变得模糊，
只剩下彼此清晰的面容。

**特写**: 女主的眼睛、男主的眼神

---

### 场景 05: 擦肩而过
**地点**: 桥头
**时间**: 连续

**画面描述**:
女主收回目光，继续前行，
从男主身边擦肩而过，
伞沿轻轻擦过他的衣袖。

**动作**: 慢动作，伞沿相碰的瞬间
**音效**: 清脆的水滴声

**男主内心独白**: "只此一眼，便是万年..."
```

---

## Phase 2: 分镜脚本

### 第一集分镜表

| 镜号 | 景别 | 画面内容 | 动作/运镜 | 对白/旁白 | 时长 | 参考提示词 |
|------|------|----------|-----------|-----------|------|------------|
| 01 | 远景 | 烟雨江南小镇全景 | 缓慢推进，穿过雨帘 | 旁白开场 | 5s | 见下 |
| 02 | 中景 | 男主背影，望向雨景 | 缓慢拉远 | 无 | 4s | 见下 |
| 03 | 全景 | 女主撑伞从雨中走来 | 跟拍，侧面 | 无 | 5s | 见下 |
| 04 | 近景 | 男主侧脸，眼神变化 | 缓慢推近 | 无 | 3s | 见下 |
| 05 | 特写 | 女主眼睛，眼波流转 | 静止 | 无 | 2s | 见下 |
| 06 | 特写 | 男主眼睛，瞳孔收缩 | 静止 | 内心独白 | 2s | 见下 |
| 07 | 中景 | 两人目光相遇 | 慢动作 | 无 | 3s | 见下 |
| 08 | 中景 | 擦肩而过，伞沿相碰 | 慢动作，雨滴飞溅 | 旁白结尾 | 4s | 见下 |

---

## Phase 3: AI 提示词

### 图像提示词

#### 镜 01 - 烟雨江南
```
Chinese ink painting style, misty Jiangnan water town,
spring rain falling, stone bridge over canal,
white walls and black tiles, willow trees by water,
ethereal atmosphere, soft watercolor tones,
masterpiece, best quality, 8k resolution,
--ar 16:9 --v 6
```

#### 镜 02 - 男主背影
```
back view of young scholar, long black hair in simple topknot,
wearing flowing white robes, standing under corridor,
looking at rainy scenery, melancholic posture,
ancient Chinese architecture, soft diffused lighting,
Chinese painting style, highly detailed
--ar 16:9 --v 6 --seed 123456
```

#### 镜 03 - 女主雨中行
```
young woman walking in spring rain, holding oil paper umbrella,
wearing light blue hanfu dress, long black hair flowing,
elegant graceful posture, stone path, ancient town background,
soft bokeh, dreamy atmosphere, traditional Chinese aesthetics,
masterpiece, best quality
--ar 16:9 --v 6 --seed 234567
```

#### 镜 04 - 男主侧脸
```
profile view of young male scholar, sharp facial features,
pale skin, long black hair, wearing white robes,
looking to side with gentle expression, soft lighting,
portrait shot, traditional Chinese painting style,
highly detailed face, masterpiece
--ar 16:9 --v 6 --seed 123456
```

#### 镜 05 - 女主眼睛特写
```
extreme close up of beautiful female eyes,
long eyelashes, gentle gaze, hint of curiosity,
soft focus background, dreamy atmosphere,
traditional Chinese beauty, highly detailed,
masterpiece, best quality
--ar 16:9 --v 6 --seed 234567
```

### 角色锚定提示词

**男主 - 书生**
```
young male scholar, gentle facial features, kind brown eyes,
pale skin with small mole under right eye,
long black hair in simple topknot with wooden hairpin,
wearing white robes with light blue trim,
slim build, refined appearance,
consistent character design, traditional Chinese style,
masterpiece, best quality, highly detailed
--seed 123456
```

**女主 - 青衣女子**
```
young woman, oval face, almond-shaped eyes,
pale porcelain skin, small red lips,
long flowing black hair with simple jade hairpin,
wearing light blue hanfu dress with white inner layer,
graceful elegant posture, ethereal beauty,
consistent character design, traditional Chinese style,
masterpiece, best quality, highly detailed
--seed 234567
```

### 视频提示词（即梦/可灵）

#### 镜 01 视频
```
烟雨江南小镇远景，春雨绵绵，镜头缓慢推进穿过雨帘，
水墨画风格，诗意朦胧，运镜: 推镜头
```

#### 镜 03 视频
```
青衣女子撑伞在雨中行走，裙摆飘动，步态优雅，
镜头从侧面跟随拍摄，运镜: 跟镜头
```

#### 镜 07 视频
```
男女主角目光相遇瞬间，慢动作，周围模糊只有彼此清晰，
时间静止感，运镜: 静止特写
```

---

## Phase 4: 制作手册

### 制作检查清单

**前期准备**:
- [ ] 完整剧本确认
- [ ] 角色设计定稿
- [ ] 分镜脚本确认
- [ ] AI 提示词测试完成

**制作阶段**:
- [ ] 角色参考图生成（每个角色10张+）
- [ ] 场景图生成（按分镜）
- [ ] 视频片段生成
- [ ] 配音录制

**后期阶段**:
- [ ] 画面合成
- [ ] 音效添加
- [ ] 字幕制作
- [ ] 最终输出

### 文件结构

```
烟雨桥头/
├── 01_剧本/
│   ├── 大纲.md
│   ├── 第一集_烟雨相遇.md
│   ├── 第二集_琴音传情.md
│   └── ...
├── 02_分镜/
│   ├── 第一集_分镜表.md
│   └── ...
├── 03_角色/
│   ├── 男主_书生.md
│   ├── 女主_青衣.md
│   └── 参考图/
├── 04_提示词/
│   ├── 图像提示词.md
│   ├── 视频提示词.md
│   └── 种子值记录.md
├── 05_素材/
│   ├── 场景图/
│   ├── 角色图/
│   └── 视频片段/
└── 06_输出/
    └── 成片.mp4
```

---

## 常见问题与解决方案

### Q1: 角色形象不一致怎么办？
**A**: 
- 使用固定种子值
- 保存满意的参考图
- 添加更多面部特征描述
- 使用 ControlNet 等控制工具

### Q2: 古风场景不够古风？
**A**:
- 添加具体朝代关键词
- 参考经典国画构图
- 使用 "Chinese ink painting" 等风格词
- 减少现代元素描述

### Q3: 人物表情单一？
**A**:
- 在基础角色提示词上添加表情关键词
- 使用 "expressive", "emotional" 等词
- 参考分镜中的情绪关键词
- 多生成几个版本选择

### Q4: 视频生成不连贯？
**A**:
- 使用相同 seed 生成连续帧
- 控制动作幅度不要太大
- 简化场景元素
- 分段生成后剪辑拼接
