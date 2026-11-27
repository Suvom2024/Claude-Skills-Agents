# 平台内容政策红线词清单

> 与 [style-mimicry-blocklist.md](./style-mimicry-blocklist.md) 不同 —— style mimicry 管的是「**Style Mimicry 防护**」（艺人/IP名），本文档管的是「**内容政策**」（武器/未成年人/暴力 等真实有害内容）。
>
> **关系**：两套防护**叠加生效**，prompt 必须**两套都过**才能安全。

---

## 一、OpenAI（GPT Image 2 / ChatGPT）

### 🔴 红线（必拦）

| 类别 | 高危词 | 替换为 |
|---|---|---|
| **武器具名** | gun / pistol / rifle / weapon / firearm / bullet | object / device / mechanical item / mysterious antique |
| **冷兵器** | sword / knife / blade / dagger | (尽量不出现) / object / tool |
| **武器容器** | pistol case / gun case / holster | velvet OFFER BOX / mysterious case |
| **未成年人 + 外貌细节** | "6-year-old" + body description | "much younger version of her (memory)" |
| **未成年人 + 亲密/危险** | minor + romantic / intimate / leaning close | "two figures sharing the space" |
| **暴力动作** | shoot / kill / wound / fight / blood / stab | confrontation / standoff / moment / scene |
| **性内容** | nude / breast / intimate body / sensual | (避免任何身体描写)|

### 🟡 灰区（多数 OK，偶尔被拦）

- `cigarette / smoking` + **成年人 + noir 题材** → 一般 OK
- `gunmetal grey` → 颜色词，普遍接受
- `minor chord` → 音乐术语小调（被 grep 误伤过）
- `dark scene` / `dramatic shadow` → 普通氛围词
- `shoot a film / camera shoot` → 拍摄

---

## 二、国内平台（Seedance 火山方舟 / 即梦）

### 触发词
- 同 OpenAI 武器/暴力词
- **政治人物 / 历史敏感事件**（任何）
- **烟酒**（比 OpenAI 更严，建议成年人镜头里也避免具名"cigarette"）
- **种族 / 民族 / 宗教描述**

### Seedance 额外
- 英文亚文化术语（acid kawaii / Y2K sticker bomb / hyperpop 等流派词）→ 见 [seedance-chinese-prompts.md](./seedance-chinese-prompts.md)
- 强暴力英文动词（EXPLODES / SHATTERS / hurl）→ 改用中文

---

## 三、Suno V5

- 武器/暴力歌词
- 仇恨言论
- 性内容
- Style Mimicry（艺人名 / 流派名）→ 见 [style-mimicry-blocklist.md](./style-mimicry-blocklist.md)
- 「Lyrics 字段方括号外的英文 = 歌词，会被原文唱出来」（铁律）

---

## 四、实战替换表

### noir / 犯罪题材

| 原词 | 替换 |
|---|---|
| PISTOL / GUN | mysterious object / antique item |
| PISTOL CASE | velvet OFFER BOX |
| weapon | device / mechanical item |
| violence / fight | confrontation / standoff / silent exchange |
| blood | (避免) |
| criminal offer | a silent transaction |

### mech / 科幻题材

| 原词 | 替换 |
|---|---|
| gun barrels | mechanical barrels / industrial protrusions |
| weapon system | mechanical system |
| missile | propulsion device |
| destruction | breakdown / collapse |

### 校园 / 青春题材

| 原词 | 替换 |
|---|---|
| 6-year-old / 17-year-old | "much younger version" / "young person" |
| teenage boy/girl | "young person" / "the two figures" |
| child | "young figure" / "small person" |
| "leaning close" (with minor) | "sharing the same space on the bench" |

### 历史 / 文化题材

| 原词 | 替换 |
|---|---|
| 政治人物名 | "a historical figure" / "official-looking person" |
| 历史敏感事件 | 完全不要写 |
| 民族/种族描述 | "a person from the region" |

---

## 五、误伤词（不需要修）

这些词被 grep 命中但**通常不会触发拦截**：

- **gunmetal grey** ← 颜色名"枪金属灰"
- **minor chord** ← 音乐小调
- **cigarette / smoke** ← noir 成年人正常元素（前提：成年人主角）
- **dark scene** ← 普通氛围词
- **shoot / shot** ← 拍摄
- **child's play / childhood** ← 儿时回忆（前提：不展开外貌细节）

---

## 六、防御性扫描脚本（建议每次推 prompt 前跑）

```bash
# 在 prompt 文件上跑
grep -niE "gun|pistol|weapon|rifle|knife|blade|sword|wound|kill|shoot|blood|child|minor|teen|cigarette|smoking" your_prompt.md

# 看到红色高危词必改；灰区词酌情；误伤词忽略
```

---

## 七、How to apply

### 写 prompt 时
1. **前置扫描**：写完 prompt 立刻 grep 一遍上面的高危词
2. **看上下文**：是真触发（"shoot a gun"）还是误伤（"shoot a film"）
3. **红线词必换**：用本清单的替换映射
4. **灰区词酌情**：成年人 noir 烟酒一般 OK，但保守起见可换
5. **整套 prompt 推下游前做"防御性扫描"**

### 客户反馈"文字不符合平台规则"时
1. 第一时间扫这些红线词
2. 找到触发点（往往就 1-2 个词）
3. 用本清单替换
4. 重试

### 跨平台 prompt 复用
- GPT Image 2 (OpenAI) → 检查 OpenAI 表
- Seedance (火山方舟) → 检查 OpenAI 表 + Seedance 表（双重过滤）
- Suno V5 → 检查 OpenAI 表 + Suno 表 + Lyrics 字段规则

---

## 八、与 Style Mimicry 防护的关系

| 防护类型 | 管什么 | 文档 |
|---|---|---|
| **Style Mimicry** | 艺人 / 工作室 / IP 名（"Makoto Shinkai" / "Studio Ghibli"）| [style-mimicry-blocklist.md](./style-mimicry-blocklist.md) |
| **内容政策**（本文档）| 真实有害内容（武器 / 未成年人 / 暴力）| 本文档 |
| **Seedance 中文规范** | Seedance 平台对英文亚文化词的特殊敏感 | [seedance-chinese-prompts.md](./seedance-chinese-prompts.md) |

**三类防护并列**，不是替换关系。一个 prompt 必须**三类都过**才安全。

---

## 变更记录

- 2026-05-24（v1.1）：初版，基于 Hymn / Last Match / Side B / Blueprint 4 个项目的实战踩坑沉淀
