# 角色锚定与一致性指南

## 角色设计流程

### 第一步：基础信息定义

```yaml
角色名称: 
性别: [男/女/其他]
年龄: [具体年龄或年龄段]
身高: [cm]
体型: [瘦弱/标准/健壮/肥胖]
肤色: [肤色描述]
```

### 第二步：面部特征定义

**男性面部特征选项**:
- 脸型: 瓜子脸/国字脸/圆脸/长脸
- 眉型: 剑眉/平眉/弯眉
- 眼睛: 丹凤眼/桃花眼/杏眼/细长眼
- 鼻子: 高挺/扁平/鹰钩
- 嘴唇: 薄唇/厚唇/微笑唇
- 特殊标记: 痣/疤痕/酒窝

**女性面部特征选项**:
- 脸型: 鹅蛋脸/瓜子脸/圆脸/方脸
- 眉型: 柳叶眉/平眉/挑眉
- 眼睛: 杏眼/桃花眼/丹凤眼/小鹿眼
- 鼻子: 小巧/高挺/圆润
- 嘴唇: 樱桃小嘴/丰满唇/薄唇
- 特殊标记: 泪痣/酒窝/梨涡

### 第三步：发型发色定义

**古风发型**:
- 男性: 束发/披发/半束发/发冠
- 女性: 高髻/低髻/双髻/披发/编发

**现代发型**:
- 短发/中长发/长发
- 直发/卷发/波浪发
- 刘海类型: 齐刘海/斜刘海/中分/无刘海

**发色选项**:
- 自然色: 黑色/深棕/栗色
- 时尚色: 亚麻/金棕/酒红
- 特殊色: 银白/淡金/渐变

### 第四步：服装风格定义

**古风服装**:
```
朝代风格: 汉/唐/宋/明/魏晋/仙侠
主色调: [颜色1] + [颜色2]
服装类型: 襦裙/深衣/袍服/劲装
面料质感: 丝绸/棉布/纱/锦缎
配饰: 腰带/玉佩/发簪/手镯/披风
```

**现代服装**:
```
风格定位: 职场/休闲/街头/优雅/运动
主色调: [颜色搭配]
服装单品: [具体衣物描述]
配饰: 手表/项链/耳环/包包/眼镜
鞋子: [鞋型描述]
```

## 角色锚定提示词模板

### 模板结构

```
[角色类型], [面部特征], [发型发色], 
[服装描述], [标志性元素], [风格参考], [质量参数]
```

### 古风男性角色示例

**剑客**
```
young male swordsman, sharp facial features, determined expression,
long black hair tied in high ponytail with white ribbon,
pale skin with small mole under left eye,
wearing flowing white robes with blue trim and silver embroidery,
jade pendant necklace, ancient Chinese style clothing,
holding a sword with ornate hilt, confident stance,
masterpiece, best quality, highly detailed
```

**书生**
```
young scholar, gentle facial features, kind expression,
long black hair in simple topknot with wooden hairpin,
wearing light grey scholarly robes with wide sleeves,
carrying a scroll case, bookish atmosphere,
soft lighting, traditional Chinese painting style
```

### 古风女性角色示例

**仙子**
```
young female immortal, ethereal beauty, serene expression,
long flowing black hair with flower ornaments,
pale porcelain skin, delicate features,
wearing flowing hanfu dress in gradient pink and white,
layered sheer fabrics, jade accessories,
standing amidst clouds and lotus flowers,
dreamy atmosphere, soft ethereal lighting
```

**侠女**
```
young female warrior, fierce determined expression,
long black hair in high ponytail with red ribbon,
sharp intelligent eyes, confident smile,
wearing practical red and black warrior outfit,
leather belt with sword, arm guards,
dynamic action pose, wind blowing hair
```

### 现代角色示例

**职场男性**
```
professional young man, clean shaven, sharp jawline,
short styled black hair, confident expression,
wearing tailored navy blue suit, white shirt, tie,
expensive wristwatch, polished shoes,
modern office background, professional lighting,
business portrait style
```

**都市女性**
```
fashionable young woman, natural makeup, warm smile,
shoulder-length hair with light brown highlights,
wearing trendy oversized blazer, white top, jeans,
minimalist jewelry, stylish handbag,
city street background, golden hour lighting,
casual chic style
```

## 一致性保持策略

### 1. 固定核心描述

**必须固定的元素** (每次提示词都包含):
- 面部特征关键词
- 发型发色描述
- 标志性标记位置

**可变化的元素** (根据场景调整):
- 服装颜色深浅
- 表情变化
- 姿势动作
- 背景环境

### 2. 种子值使用

**Midjourney**:
```
--seed 123456  # 使用固定种子值
```

**Stable Diffusion**:
```
Seed: 123456
```

**建议**: 为每个角色记录 3-5 个稳定的种子值备用

### 3. 参考图像链

**生成流程**:
1. 先生成一张满意的角色基础形象
2. 使用该图像作为后续生成的参考图
3. 逐步添加场景和动作变化

### 4. 负面提示词策略

**防止角色变异的负面词**:
```
different face, changed appearance, altered features,
inconsistent hair, wrong hair color, different outfit,
mutated anatomy, extra limbs, missing features
```

## 多角度一致性

### 正面视角
```
front view, facing camera, portrait shot
```

### 侧面视角
```
profile view, side view, facing left/right
```

### 3/4 视角
```
three-quarter view, 45 degree angle
```

### 背面视角
```
back view, from behind, rear view
```

## 表情变化控制

在保持角色一致性的前提下变化表情:

```
# 基础角色 + 表情关键词
[基础角色描述], [表情关键词]
```

| 表情 | 关键词 |
|------|--------|
| 开心 | smiling, joyful expression, happy |
| 悲伤 | tearful, sad expression, melancholic |
| 愤怒 | angry, furious expression, enraged |
| 惊讶 | surprised, shocked expression |
| 平静 | calm, neutral expression, serene |
| 严肃 | serious, stern expression |

## 服装变化控制

### 同一角色的不同服装

**保持不变的描述**:
```
[角色基础面部特征], [发型发色], [标志性标记]
```

**变化的服装描述**:
```
wearing [不同服装描述]
```

### 示例：同一角色不同时期

**少年时期**:
```
young teenage [角色名], innocent expression,
simple clothing, [其他少年特征]
```

**成年时期**:
```
mature adult [角色名], confident expression,
elaborate clothing, [其他成年特征]
```

## 角色关系设计

### 主要角色类型

**主角 (Protagonist)**:
- 最详细的描述
- 最多画面出现
- 最稳定的锚定

**配角 (Supporting)**:
- 相对简单的描述
- 突出与主角的差异
- 保持一定一致性

**反派 (Antagonist)**:
- 与主角形成对比
- 独特的视觉特征
- 可能的变化/进化

### 角色视觉对比

**颜色对比**:
- 主角: 暖色调 (红/橙/金)
- 反派: 冷色调 (蓝/紫/黑)

**风格对比**:
- 主角: 柔和线条
- 反派: 锐利线条

## 角色卡片模板

```markdown
# 角色卡片: [角色名]

## 基础信息
- 姓名: 
- 性别: 
- 年龄: 
- 身份/职业: 

## 外貌特征
- 身高: 
- 体型: 
- 肤色: 
- 脸型: 
- 眼睛: 
- 鼻子: 
- 嘴唇: 
- 特殊标记: 

## 发型
- 发色: 
- 发型: 
- 长度: 
- 标志性发型元素: 

## 服装设定
- 主要风格: 
- 主色调: 
- 标志性服装: 
- 配饰: 

## 性格关键词
- 
- 
- 

## 完整锚定提示词
```
[完整提示词]
```

## 备选种子值
- Seed 1: 
- Seed 2: 
- Seed 3: 

## 参考图像
- [存储位置]
```

## 实用检查清单

生成角色时确认:
- [ ] 面部特征描述清晰
- [ ] 发型发色具体明确
- [ ] 服装风格一致
- [ ] 标志性元素突出
- [ ] 记录了种子值
- [ ] 保存了参考图
- [ ] 测试了多角度
- [ ] 验证了表情变化
