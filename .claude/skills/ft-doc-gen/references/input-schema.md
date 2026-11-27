# 输入数据结构

所有生成器接受同一份 UTF-8 JSON。字段名固定使用英文，内容可以使用中文或其他语言。

## 最小示例

```json
{
  "document_no": "FT-2026-001",
  "date": "2026-07-14",
  "currency": "USD",
  "seller": {
    "name": "Example Export Co., Ltd.",
    "address": "No. 1 Export Road, Ningbo, China",
    "contact": "Alice Chen",
    "email": "sales@example.com"
  },
  "buyer": {
    "name": "Example Buyer GmbH",
    "address": "Musterstrasse 1, Hamburg, Germany",
    "contact": "Max Mustermann",
    "email": "buying@example.de"
  },
  "items": [
    {
      "sku": "SKU-001",
      "description": "Stainless steel bottle",
      "specification": "750 ml, black",
      "unit": "pcs",
      "quantity": 1000,
      "unit_price": 5.25,
      "packages": 20,
      "net_weight_kg": 310,
      "gross_weight_kg": 335,
      "dimensions_cm": "60 x 40 x 45",
      "cbm": 2.16
    }
  ],
  "trade": {
    "incoterm": "FOB",
    "place": "Ningbo",
    "payment": "T/T 30% deposit, 70% before shipment",
    "lead_time": "30 days after deposit"
  }
}
```

## 通用字段

- 必填：`document_no`、`currency`、`seller.name`、`seller.address`、`buyer.name`、`buyer.address`、非空 `items`。
- 除装箱单外，每个商品必须有 `description`、`quantity`、`unit_price`。
- 可选费用：`discount`、`freight`、`insurance`；均使用文档币种。
- 可选信息：`po_no`、`valid_until`、`notes`、`country_of_origin`。
- 银行资料放在 `seller.bank`，支持 `beneficiary`、`bank_name`、`account_no`、`swift`、`address`。仅在用户明确提供并确认后写入。

## 商业发票附加字段

商业发票还必须提供：

```json
{
  "shipping": {
    "port_of_loading": "Ningbo, China",
    "port_of_discharge": "Hamburg, Germany",
    "vessel_voyage": "EVER GIVEN / 0123W",
    "bl_no": "NGBHAM123456",
    "shipped_on": "2026-08-20",
    "marks": "EXAMPLE / HAMBURG / C/NO. 1-20"
  }
}
```

## 装箱单明细

默认从 `items` 生成装箱明细。需要逐箱或逐托盘记录时，额外提供 `packing` 数组；字段与商品相同，并可增加 `carton_no` 或 `pallet_no`。

## 合同附加字段

可选：`contract_place`、`documents`、`inspection`、`dispute_resolution`。装运约定可放在 `shipping.latest_shipment`、`shipping.partial_shipment`、`shipping.transshipment`。
