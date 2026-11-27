---
name: ft-doc-gen
description: 一键生成外贸业务文档。覆盖报价单 Quotation（XLSX）、形式发票 PI（DOCX）、商业发票 CI（DOCX）、销售合同 Sales Contract（DOCX）、装箱单 Packing List（XLSX）。输入产品、买卖双方、数量、价格和贸易条款，输出可编辑的 DOCX/XLSX 文件，并校验必填字段、币种和合计。当用户要求生成报价单、PI、CI、销售合同、packing list、商业发票或外贸单据时使用。
---

# ft-doc-gen

从少量输入生成 5 种标准外贸单据。输出是真正的 `.docx` 和 `.xlsx` 文件,用户在 Word / Excel / WPS 里能直接打开编辑。

## 何时触发

需要生成以下任一文档时:

- **Quotation Sheet**(报价单) —— 通常是第一份,RFQ 响应
- **Proforma Invoice (PI)** —— 形式发票,装船前的正式文件,L/C 申请用
- **Commercial Invoice (CI)** —— 商业发票,**装船后**给买家清关用
- **Sales Contract**(销售合同) —— 有约束力协议,双方签字
- **Packing List**(装箱单) —— 装船后,跟发票 line-by-line 对应

不要触发：国内增值税专用发票或普通发票（属于财税开票系统，不在本 Skill 范围内）。

## 5 种文档的区别(容易混)

| 文档 | 时机 | 法律效力 | 用途 |
|------|------|----------|------|
| Quotation | 报价阶段 | 无 | 询价响应,多档量价 |
| PI | 装船前 | 半正式 | L/C 申请 / 买方进口许可 |
| **CI** | **装船后** | **正式** | **清关 + 外汇结算** |
| Contract | 装船前 | 正式(双方签字) | 约束力合同 |
| Packing List | 装船后 | 配套 | 海关清关 + 物流分拨 |

**新手最常犯的错**:把 PI 当 CI 用 —— PI 是装船前的"形式",不能拿去清关;CI 才是清关凭据。

## 5 种文档的版面

### Quotation Sheet(报价单)—— XLSX

- 公司抬头、QUOTATION 标题、报价单号、日期、有效期
- 客户块(公司、联系人、地址、国家)
- 商品表:SKU / 描述 / 规格 / 单位 / 数量三档(阶梯价) / 各档单价 / 金额
- 小计、折扣、总计
- 贸易条款(Incoterm / 港口 / 币种 / 付款)
- 有效期、交期、备注
- 签字栏

### Proforma Invoice(形式发票 PI)—— DOCX

- 公司信息、PROFORMA INVOICE 标题、PI 号、日期
- 买方块
- 卖方块
- 商品表(比 Quotation 简单,通常单数量)
- 贸易条款块(Incoterm、港口、付款)
- 银行信息(用于 T/T)
- 有效期、签字

### Commercial Invoice(商业发票 CI)—— DOCX ⭐

> **本版本新增**

- 卖方块:公司全名、地址、联系人、电话、传真、税号 / 营业执照号
- 买方块:同 PI
- 通知方(Notify Party,有时是银行或货运代理)
- **Invoice 编号、日期**
- 装运信息:
  - 起运港(Port of Loading)
  - 目的港(Port of Discharge)
  - **船名航次**(Vessel & Voyage No.)
  - **提单号**(B/L No.)
  - **装船日期**(Shipped on)
  - 贸易条款(Incoterms 2020,带指定地点)
- 商品表(SKU / 描述 / 规格 / 数量 / 净重 / 毛重 / 单价 / 金额)
  - 货描必须跟提单 / 装箱单 / 报关单一致
- **汇总**:Total Packages、Total Net Weight、Total Gross Weight、Total CBM、Total Amount
- 货币 + 大小写金额(USD 50,000.00 (Say US Dollars Fifty Thousand Only))
- 签字 + 公司盖章

CI 是**清关的核心文件**。任何字段错了都会被海关退回。

### Sales Contract(销售合同)—— DOCX

- Title: "SALES CONTRACT"
- 合同号、日期、签订地点
- 双方当事人(买方 / 卖方完整法律信息)
- Article 1: 标的(产品描述)
- Article 2: 数量、单价、总金额
- Article 3: 原产地、运输标志
- Article 4: 贸易条款(Incoterms 2020)
- Article 5: 付款(T/T、L/C、D/P、D/A —— 各有专门条款)
- Article 6: 装运(最晚日、分批、转运)
- Article 7: 单据(发票、装箱单、B/L、原产地证等)
- Article 8: 检验
- Article 9: 不可抗力
- Article 10: 争议解决
- Article 11: 其他
- 双方签字

### Packing List(装箱单)—— XLSX

- 公司信息、PACKING LIST 标题、PL 号、日期、关联发票号
- 收货人、发货人
- 每箱 / 每托盘行:箱号、内装物、每箱数量、总数量、净重、毛重、尺寸(L×W×H)、CBM
- 合计
- 唛头
- 签字

## 工作流

### Step 1 —— 收集输入

先读取 [`references/input-schema.md`](references/input-schema.md)，按其中的数据结构整理输入。

必填:
- 你(公司)信息
- 客户信息
- 商品清单(SKU、描述、数量、单价)
- 贸易条款(Incoterm、港口、付款方式、币种)

选填:
- PO 号、RFQ 引用、特殊条款、样品 / 快递政策

任一必填缺失就问,**不要瞎编**。

### Step 2 —— 选模板 + 跑脚本

```powershell
# 报价单(XLSX)
python scripts/gen_quotation.py --output quotation-2026-001.xlsx --input order.json

# 形式发票 PI(DOCX)
python scripts/gen_pi.py --output pi-2026-001.docx --input order.json

# 商业发票 CI(DOCX) - 本版新增
python scripts/gen_invoice.py --output ci-2026-001.docx --input shipped-order.json

# 销售合同(DOCX)
python scripts/gen_contract.py --output contract-2026-001.docx --input order.json

# 装箱单(XLSX)
python scripts/gen_packing_list.py --output pl-2026-001.xlsx --input packing.json
```

少量字段也可以用 `--data '{...}'` 直接传入 JSON。默认不覆盖已有文件；确认需要替换时才加 `--force`。

### Step 3 —— 填字段 + 保存

每个脚本:
1. 读输入（命令行 `--data` JSON 或 `--input` UTF-8 JSON 文件）
2. 填字段
3. 渲染 `.xlsx` / `.docx`
4. 写入 `--output` 指定的路径

### Step 4 —— 校验

- 输出文件存在且非空
- 关键字段(客户名、合计、币种)跟用户输入一致
- 用同库再读一次,确认 Office / WPS 能正常打开

校验失败:报告问题,提示人工修复。

## Incoterms 2020 速查

| 术语 | 卖方承担 | 风险转移点 |
|------|----------|------------|
| **EXW**(Ex Works) | 工厂交货 | 卖方工厂 |
| **FCA**(Free Carrier) | 运到承运人 | 承运人提货 |
| **FOB**(Free On Board) | 运到港 + 装船 | 货物上船 |
| **CFR**(Cost and Freight) | FOB + 运费到目的港 | 上船(同 FOB!) |
| **CIF**(Cost, Insurance, Freight) | CFR + 保险 | 上船 |
| **DAP**(Delivered At Place) | 运到指定目的地(不卸货) | 目的地,准备卸货 |
| **DDP**(Delivered Duty Paid) | DAP + 进口关税 | 目的地,已清关 |

常见混淆:CFR 和 CIF 风险转移点一样(都是上船),差别在谁付保险费。

## 付款方式速查

| 术语 | 含义 |
|------|------|
| **T/T 30/70** | 30% 定金,70% 装船前 T/T |
| **T/T in advance** | 100% 装船前(最保护卖方) |
| **L/C at sight** | 即期信用证 |
| **L/C 30/60 days** | 30/60 天远期信用证(风险高) |
| **D/P at sight** | 付款交单,银行作 escrow |
| **D/A 30/60** | 承兑交单,买方签 30/60 天承兑 |
| **O/A** | 赊账,买方收货后付款(最有利于买方) |

新买方默认 T/T 30/70 或 L/C at sight。

## 质量规则

1. **永远不编造银行信息**。让用户确认银行账号再写入 PI / CI。
2. **文档匹配交易阶段**。RFQ 用 Quotation,装船前用 PI,装船后用 CI。
3. **用 Incoterms 2020**(最新版本)。除非用户明确要 2010。
4. **合同大写小写金额双写**。例: "USD 50,000.00 (Say US Dollars Fifty Thousand Only)"。减少争议。
5. **单文档单币种**。不要 USD 和 CNY 混着写。
6. **CI 的船名航次要跟提单一致**。不一致 = 海关退单。

## 常见坑

- 给非海运误用 FOB(FOB 必须海运;空运 / 陆运用 FCA)
- 混合付款方式("T/T 30/70 或 L/C" —— 选一个)
- HS 编码缺 / 错(海关要)
- 银行信息过期
- Quotation 没写有效期(买家 6 个月后还引用)
- Quotation / PI / Contract 客户信息不一致
- Sales Contract 没签字栏
- Packing List 跟 Invoice 不 line-by-line 对应
- **CI 没写船名航次** —— 海关清关第一步就卡
- **CI 合计金额大小写不一致** —— 银行拒收

## 依赖

```bash
pip install python-docx openpyxl
```
