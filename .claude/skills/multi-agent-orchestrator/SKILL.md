---
name: multi-agent-orchestrator
description: >
  Use this skill when a supply chain query requires demand planning analysis, supplier risk
  assessment, AND/OR inventory optimization together. Triggers on "full analysis", "demand and supplier",
  "end-to-end review", "S&OP exception report with vendor scoring", "integrated supply chain report",
  "full supply chain analysis", "inventory optimization", "ABC-XYZ with demand", "complete S&OP review",
  or when the user wants a combined demand + supplier risk + inventory health view for S&OP meetings.
  This orchestrator coordinates the demand agent, supplier agent, and inventory agent into a single
  integrated report.
---

# Multi-Agent Supply Chain Orchestrator

This skill coordinates the Demand Exception Analyzer, Supplier Risk Assessment, and Inventory Analyst into a single integrated workflow, producing a unified report for S&OP meetings.

## Prerequisites

- `ANTHROPIC_API_KEY` environment variable must be set
- Python 3.10+ with the following packages installed

```bash
pip install anthropic pandas openpyxl --break-system-packages
```

## How It Works

The orchestrator runs four sequential steps:

### Step 1 — Demand Agent
- Analyzes SKU-level demand data
- Calculates MAPE per SKU
- Flags exceptions over 20% error
- Classifies each SKU as CRITICAL / WATCH / STABLE

### Step 2 — Supplier Agent
For CRITICAL and WATCH SKUs only:
- Scores supplier risk 1-10 across: OTIF, quality, financial stability, geography, capacity, tenure
- Classifies each supplier: LOW / MEDIUM / HIGH risk

### Step 3 — Inventory Agent
For all SKUs with inventory data:
- Classifies SKUs by ABC-XYZ methodology (sales value + demand variability)
- Detects dead stock (no sales >90 days, low forecast, on-hand >0) and slow-moving items
- Calculates safety stock levels: SS = 1.65 x StdDev x sqrt(Lead_Time_Days)
- Flags stock status: OVERSTOCKED / UNDERSTOCKED / ADEQUATE
- Computes working capital impact per SKU

### Step 4 — Synthesize Integrated Report
Combines demand exceptions, supplier risk, and inventory health into a priority matrix:
- P1 URGENT: CRITICAL demand + HIGH supplier risk + UNDERSTOCKED inventory
- P2 HIGH: CRITICAL demand + MEDIUM/HIGH supplier risk OR DEAD_STOCK with high value
- P3 MEDIUM: WATCH demand + HIGH supplier risk OR significant OVERSTOCKED items
- P4 LOW: STABLE demand + LOW supplier risk + ADEQUATE inventory

## How to Run

### Option A: With user-provided data

If the user provides demand, supplier, and inventory CSVs:

```bash
cp ${CLAUDE_PLUGIN_ROOT}/skills/multi-agent-orchestrator/orchestrator.py ./
python orchestrator.py
```

Before running, modify the `__main__` block to load the user's CSV files using `load_csv_data()`.

For inventory analysis, the user needs the 6 standard Maple Manufacturing CSV files (see inventory-analyst-skill for details). If inventory CSVs are available, pass `--inventory-data-dir` pointing to the directory containing them.

### Option B: With sample data (demo)

The script includes built-in sample data for demonstration. Copy and run directly:

```bash
cp ${CLAUDE_PLUGIN_ROOT}/skills/multi-agent-orchestrator/orchestrator.py ./
cp ${CLAUDE_PLUGIN_ROOT}/skills/multi-agent-orchestrator/sample_data.csv ./
python orchestrator.py
```

### Option C: With inventory data from the inventory-analyst-skill

To include full inventory analysis using bundled sample data:

```bash
cp ${CLAUDE_PLUGIN_ROOT}/skills/multi-agent-orchestrator/orchestrator.py ./
cp ${CLAUDE_PLUGIN_ROOT}/skills/multi-agent-orchestrator/sample_data.csv ./
cp ${CLAUDE_PLUGIN_ROOT}/skills/inventory-analyst-skill/scripts/inventory_agent.py ./
cp ${CLAUDE_PLUGIN_ROOT}/skills/inventory-analyst-skill/assets/*.csv ./
python orchestrator.py --inventory-data-dir .
```

## Output

The orchestrator produces a formatted report with 7 sections:

1. **Executive Summary** — Overall supply chain health (GREEN/AMBER/RED), P1-P4 counts, top 3 risks, S&OP focus areas
2. **Demand Exception Table** — SKU-level forecast accuracy, bias, and classification
3. **Supplier Risk Scorecard** — Per-supplier scores across risk dimensions
4. **Inventory Health Summary** — ABC-XYZ distribution, dead stock count and value, overstocked/understocked counts
5. **Working Capital Impact** — Net WC impact, top overstocked items, capital recovery opportunities
6. **Integrated Action Plan** — Priority matrix combining demand, supplier, and inventory signals with recommended actions, owners, and due dates
7. **S&OP Talking Points** — 3-5 bullet points ready for the Monday S&OP meeting

Copy the report output to the user's workspace folder and present the executive summary in chat.
