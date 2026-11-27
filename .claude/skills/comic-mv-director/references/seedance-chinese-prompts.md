# Seedance 2.0 中文运镜 Prompt 规范

> 国内火山方舟 Seedance 平台对**英文亚文化术语**和**强暴力词汇**比 OpenAI 更敏感。本文档提供「**中文 Seedance prompt 模板**」+ 风险词替换表。

---

## 一、为什么 Seedance 必须用中文

### 1. 平台原生中文优先
火山方舟（字节）的内容审核流是**中文为母语训练**，英文检测覆盖率低、误报率高。

### 2. 英文亚文化术语高危
英文亚文化流派词容易被识别为「关联具体艺术家/IP」从而触发版权检测：
- `acid kawaii` / `Y2K sticker bomb` / `lowbrow pop art`
- `hyperpop` / `chiptune` / `vaporwave`
- `cyberpunk neon` / `synthwave aesthetic`
- `lofi hip hop` （部分关联 Lofi Girl IP）

### 3. 强情绪/暴力英文动词强敏感
- `EXPLODES` / `SHATTERS` / `hurl` / `slam`
- `anger / crying / laughing` 三种强情绪表达
- `scream / shout / yell`

---

## 二、中文 Seedance Prompt 标准模板

```
氛围：[情绪关键词]，[画风技术描述]，[节奏]。

运动：
0–Xs：[起手动作 + 主体描述]
X–Ys：[发展]
Y–Zs：[节奏变化]
Z–末：[收尾动作]

收尾画面：[静态画面定格 + 元素描述]

镜头语言：[运镜词]，[节奏说明]，**[画风提示]每帧保留**。
```

### 必备 4 段
1. **氛围**（设定基调，1-2 句）
2. **运动**（按秒分配，4 段最佳）
3. **收尾画面**（end frame 描述）
4. **镜头语言**（运镜 + 风格 reminder）

---

## 三、风险词中文替换表

### 视觉/动作风险词

| 英文（高危） | 中文（推荐） |
|---|---|
| EXPLODES / explode | 绽放 / 迸发 / 散开 |
| SHATTERS / shatter | 裂开 / 碎裂 |
| hurl / throw | 抛 / 投 |
| slam / smash | 拍击 / 撞击 |
| collapse | 坍塌 / 倒下 |
| crash | 撞 / 摔 |
| crash through | 穿过 / 突破 |

### 情绪风险词

| 英文（高危） | 中文（推荐） |
|---|---|
| anger / angry | 凝重 / 紧绷 |
| crying / weep | 眼角湿润 / 泪光 |
| laughing loudly | 露出微笑 / 轻笑 |
| screaming | 呐喊 / 大声 |
| terrified | 屏住呼吸 / 神情凝固 |

### 流派/风格词

| 英文（高危） | 中文（推荐） |
|---|---|
| acid kawaii | 粗黑描边卡通风格 + 糖果色 |
| Y2K sticker bomb | 装饰元素散布拼贴感 |
| lowbrow pop art | 平涂色块流行艺术风格 |
| hyperpop | 高密度快节奏卡通 |
| cyberpunk neon | 霓虹未来感 |
| vaporwave | 复古蒸汽波美学 |
| lofi hip hop | 复古慢节奏拼贴感 |

---

## 四、案例：从英文转中文

### ❌ 原英文（被拦版本）

```plaintext
Mood: maximum candy-rush euphoria, acid kawaii sticker-bomb chaos,
thick-outline cartoon aesthetic throughout, NO realistic rendering,
saturated flat colors only.

Motion:
0–3s: rocket bicycle blasts past a lollipop planet, camera tracks
       sideways, sticker stars flying past lens.
3–6s: zoom to girl's face — red eyes literally ignite into pink
       flames, grin breaking through blank expression.
6–10s: rocket cuts through cotton-candy nebula, sparkles trailing,
       black cat raises glowing pink eyeball overhead.
10–13s: low angle upward as rocket silhouettes against rainbow swirl
       — the iconic hero frame.

Camera: snappy, energetic, slightly bouncy — not smooth cinematic,
more like a music-video edit pacing.
```

### ✅ 改后中文（通过版本）

```plaintext
氛围：糖果色狂欢的视觉巅峰，画面满屏装饰元素（星星/心形/亮点），粗黑描边卡通风格，平涂色块，最高饱和度。

运动：
0–3s：火箭单车冲过一颗棒棒糖星球，镜头横移跟拍，贴纸状的星星从镜头前飞过。
3–6s：拉近到少女脸部——红色眼睛里燃起粉色卡通火焰，空白表情第一次绽出大笑。
6–10s：火箭穿过棉花糖星云，亮点尾迹延伸，黑猫高举嘴里的粉色圆球。
10–13s：低角度仰拍——火箭剪影逆光于巨大彩虹漩涡，画面满屏装饰元素。

收尾画面：火箭剪影逆光于粉紫色星云背景，心形和星形装饰元素铺满画面。

镜头语言：节奏感强、活泼、略带跳跃感——非平滑电影感，更像音乐 MV 剪辑节奏。**粗黑描边必须每一帧保留**，无写实运动模糊，画面像贴纸动画。
```

---

## 五、6 个项目实战 Seedance 中文 prompt 摘录

### 1. Ride v2 · 水彩动漫风 · S5 闭眼睁眼

```plaintext
氛围：身体极限挣扎到突破，音乐 Drop 的瞬间，BPM 128-135 全能量。

运动：
0–3s：少女吃力骑车爬坡，色彩在水彩与灰调之间闪烁，表情紧绷。
3–5s：到达坡顶，停下，大口喘气，画面几乎全灰。
5–8s：闭眼瞬间，sketchy 彩色声波涟漪从耳朵向外扩散（黄色鸟鸣、蓝色风、橙色城市嗡鸣）。
8–10s：温柔特写，闭眼，波纹扩散。
10–11s：眼睛突然睁开，光从睁开的眼里向外溢出。
11–13s：HERO 全景揭示——整个城市在全饱和色彩中展现，Drop 落下卡点，衣服上颜料痕迹第一次清晰。

收尾画面：低角度看少女睁眼，整个城市全彩色铺展，金色光斑铺满画面。

镜头语言：紧贴挣扎，亲密特写闭眼，然后**爆开**到广角全景。这是全片最重要的镜头转换。**水彩 + 黑白线稿 → 全彩** 的过渡每帧保留。
```

### 2. Hymn · 复古科幻 · S6 苏醒

```plaintext
氛围：机甲苏醒的视觉高潮，温暖红光在冷调画面中扩散，复古科幻插画风格，节奏由静推到高潮。

运动：
0–3s：心脏装置稳定发出暖红光，照亮机甲胸口区域如锻造炉，深古铜色金属反光强烈。
3–6s：机甲的单只独眼镜片黯淡片刻，然后缓慢地红光在圆形镜片内绽放。
6–9s：一阵低沉的嗡鸣从机甲传出。附近树上的鸟群惊飞。
9–12s：机甲表面的苔藓和藤蔓颤动滑落，露出底下洁净的氧化古铜色装甲板。
12–13s：机甲巨大的圆形头部缓缓低下，看向脚边小小的少年身影。

收尾画面：广角——少年仍站在岩石上仰头敬畏地看着已苏醒的机甲，两者都沐浴在温暖红光与亮白光柱中。

镜头语言：节奏由静推到高潮，温暖红光逐步扩散到冷调画面，**赛璐璐+写实混合质感每帧保留**。**音乐 Drop 卡点：机甲完全苏醒的瞬间**。
```

### 3. Last Match · Anime Noir · S12 抉择 + 离开

```plaintext
氛围：救赎的瞬间，赛璐璐 noir 风格的释然。

运动：
0–3s：中景——侦探的手缓缓伸出，轻轻推回壮汉手中的盒，没有暴力，是平静的拒绝。
3–5s：特写——壮汉的手关上盒子，沉默接受。
5–8s：远景——黑色轿车开走，红色尾灯渐渐消失在雨幕深处。
8–11s：中景——侦探独自一人，划亮今晚的最后一根火柴，火光温暖照亮他半张脸。
11–14s：远景——侦探背对镜头走入雨夜，烟雾从他肩上飘起，标题「LAST MATCH」浮现。

收尾画面：侦探剪影走入街道深处 + 标题浮现 + 雨声渐弱。

镜头语言：缓慢救赎感，**赛璐璐风格 + 最后一根火柴的暖光 + 标题的复古字体每帧保留**。画面在标题处停留 2 秒做海报镜头。
```

---

## 六、Seedance 接入要点

### 整图喂参考
- 每个 storyboard 整图作为 image-to-video 参考输入
- 让 Seedance 理解时间序列（panel 1 → panel 9）

### 首尾帧锁定（复杂镜头建议）
- **关键转折镜头**（如 S5 闭眼睁眼、S6 苏醒、S12 标题）建议**额外上传首格 + 末格作首尾帧**
- 这样起止状态精确锁定，中间过程模型自由发挥

### 角色一致性
- 所有镜头共用**同一组角色锚图**作为 reference image
- 每个 Seedance prompt 里重复**角色描述短语**

### BPM 节奏对应
- 在 prompt 里写明本镜头的音乐节奏（如「BPM 130 全能量」「BPM 60 沉静」）
- 让 Seedance 的运动节奏与音乐 BPM 匹配

---

## 变更记录

- 2026-05-24（v1.1）：初版，基于 Ride v2 / Hymn / Last Match / Blueprint 等项目的中文 Seedance prompt 沉淀
