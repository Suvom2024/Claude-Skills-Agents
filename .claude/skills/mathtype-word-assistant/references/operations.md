# Incremental operation schema

Read this file when creating an operations JSON payload for `mtword.ps1 edit`.

## Container and identifiers

Use either one operation object or an object with an `operations` array. Prefer the array so one user request becomes one Word session.

Formula and reference IDs must start with a letter and contain at most 28 ASCII letters, digits, or underscores. Existing formulas receive IDs such as `eq_0001` during inventory.

```json
{
  "operations": []
}
```

## Replace a formula

Replacement preserves inline/display/numbered layout. It cannot change layout.

```json
{
  "operation": "replace",
  "id": "eq_0001",
  "tex": "E=mc^2"
}
```

## Insert a formula

Valid layouts are `inline`, `display`, `right-numbered`, and `left-numbered`. `prefix` and `suffix` are valid only for inline formulas.

```json
{
  "operation": "insert",
  "id": "eq_force",
  "tex": "F=ma",
  "layout": "inline",
  "location": {
    "type": "formula",
    "id": "eq_0001",
    "position": "after"
  },
  "prefix": ", where ",
  "suffix": "."
}
```

```json
{
  "operation": "insert",
  "id": "eq_loss",
  "tex": "\\mathcal{L}=\\frac{1}{n}\\sum_{i=1}^{n}(y_i-\\hat{y}_i)^2",
  "layout": "right-numbered",
  "location": {
    "type": "formula",
    "id": "eq_0002",
    "position": "after"
  }
}
```

## Locations

Use one of these location objects:

```json
{ "type": "document_start" }
```

```json
{ "type": "document_end" }
```

```json
{ "type": "formula", "id": "eq_0001", "position": "before" }
```

```json
{ "type": "paragraph", "index": 5, "position": "after" }
```

```json
{ "type": "text", "value": "anchor text", "occurrence": 1, "position": "after" }
```

Positions accept `before`/`start` and `after`/`end`. Paragraph and text indexes are one-based.

## Delete a formula

Deletion is rejected when native references still target the formula. Cascade only when the user also asked to remove those references.

```json
{
  "operation": "delete",
  "id": "eq_0003",
  "delete_references": true
}
```

## Create a native reference

The target must be `right-numbered` or `left-numbered`. The result is MathType's native jumpable `GOTOBUTTON + REF` reference.

```json
{
  "operation": "reference",
  "id": "ref_loss",
  "target_id": "eq_loss",
  "location": {
    "type": "document_end",
    "position": "before"
  },
  "prefix": "See equation ",
  "suffix": "."
}
```

## Delete a reference

```json
{
  "operation": "delete_reference",
  "id": "ref_loss"
}
```

## Rename a stable formula ID

This changes only the automation ID, not the visible equation or native number.

```json
{
  "operation": "rename_id",
  "id": "eq_0002",
  "new_id": "eq_energy"
}
```

## Batch example

Order operations so later operations may refer to IDs created earlier in the same array.

```json
{
  "operations": [
    {
      "operation": "replace",
      "id": "eq_0001",
      "tex": "E=mc^2"
    },
    {
      "operation": "insert",
      "id": "eq_loss",
      "tex": "\\mathcal{L}=\\frac{1}{n}\\sum_{i=1}^{n}(y_i-\\hat{y}_i)^2",
      "layout": "right-numbered",
      "location": { "type": "formula", "id": "eq_0001", "position": "after" }
    },
    {
      "operation": "reference",
      "id": "ref_loss",
      "target_id": "eq_loss",
      "location": { "type": "document_end" },
      "prefix": "See equation ",
      "suffix": "."
    }
  ]
}
```
