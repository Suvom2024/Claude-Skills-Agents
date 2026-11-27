---
name: inventory-analyst
description: >
  Use this skill whenever an inventory analyst or supply chain planner needs to classify
  SKUs by ABC-XYZ methodology, identify dead or slow-moving stock, calculate safety stock
  levels, or quantify working capital impact. Trigger on any mention of "ABC classification",
  "XYZ classification", "ABC-XYZ matrix", "dead stock", "slow-moving inventory",
  "safety stock", "reorder point", "working capital impact", "inventory optimization",
  "overstocked", "understocked", "inventory analyst", "stock status", or when the user
  uploads CSV files with columns like SKU_ID, On_Hand_Units, Unit_Cost_CAD, and Actual_Units.
  Also trigger when asked to generate an inventory health report or S&OP inventory review.
  Works with Maple Manufacturing's standard CSV data format.
---

# AI Inventory Analyst — Maple Manufacturing Ltd

This skill runs a Python-based inventory analysis agent that reads multiple CSV data files and produces a comprehensive Excel workbook with ABC-XYZ classification, dead stock detection, safety stock recommendations, and working capital impact analysis.

## What It Does

Given 6 CSV input files, the agent:

1. **Loads and merges data** — Aggregates demand history (mean, std dev, annual units), forecasts (last 3 months), and derives lead times from PO-to-supplier linkage
2. **ABC Classification** — Sorts SKUs by Annual_Sales_Value (units x cost), assigns A (top 80%), B (next 15%), C (bottom 5%)
3. **XYZ Classification** — Computes CoV (StdDev / Mean), assigns X (CoV < 0.5), Y (0.5-1.0), Z (> 1.0)
4. **Dead stock detection** — Flags DEAD_STOCK (no sales > 90 days, forecast < 10, on-hand > 0) and SLOW_MOVING (45-90 days)
5. **Safety stock calculation** — SS = 1.65 x StdDev x sqrt(Lead_Time_Days), flags OVERSTOCKED / UNDERSTOCKED / ADEQUATE
6. **Validates against reference** — Compares computed ABC/XYZ against reference file, logs discrepancies
7. **Generates Excel report** — 5-sheet workbook with color-coded formatting

## Expected Input Files

The following 6 CSV files must be present in the data directory:

| File | Required Columns |
|------|-----------------|
| `maple_inventory_snapshot.csv` | SKU_ID, SKU_Name, Product_Line, On_Hand_Units, Unit_Cost_CAD, Last_Movement_Date |
| `maple_demand_history_50sku.csv` | SKU_ID, Year, Month, Actual_Units |
| `maple_demand_vs_forecast_50sku.csv` | SKU_ID, Year, Month, Final_Forecast |
| `maple_abc_xyz_reference.csv` | SKU_ID, ABC_Class, XYZ_Class |
| `maple_supplier_performance.csv` | Supplier_ID, Avg_Lead_Time_Wks |
| `maple_open_po_register.csv` | SKU_ID, Supplier_ID, PO_Date |

Sample data files are bundled at `assets/` within this skill directory. If the user needs sample data or wants to understand the format, provide these files.

## How to Run

### Step 1: Locate or request the input data

If the user hasn't provided CSV files, ask them to upload or point to a directory containing the 6 required files. If they want to see the expected format, share the sample files from `assets/`.

### Step 2: Copy script and data to working directory

Copy `scripts/inventory_agent.py` from this skill directory and the user's CSV files into the working directory:

```bash
cp ${CLAUDE_PLUGIN_ROOT}/skills/inventory-analyst/scripts/inventory_agent.py ./
```

If using bundled sample data:

```bash
cp ${CLAUDE_PLUGIN_ROOT}/skills/inventory-analyst/assets/*.csv ./
```

### Step 3: Install dependencies

```bash
pip install pandas openpyxl
```

### Step 4: Execute the agent

```bash
python inventory_agent.py --data-dir . --output-dir ./output
```

Optional flags:
- `--data-dir` — Directory containing CSV files (default: current directory)
- `--output-dir` — Where to save the Excel report (default: ./output)
- `--default-lead-time` — Fallback lead time in days when no supplier match (default: 30)

The script will:
- Print progress messages and classification counts to console
- Print any ABC/XYZ discrepancies vs the reference file
- Generate `maple_inventory_analysis_<date>.xlsx` in the output directory

### Step 5: Deliver results to the user

1. Present the console summary in the chat (ABC/XYZ counts, dead stock count, safety stock status, net working capital impact)
2. Link the Excel workbook for detailed analysis
3. Highlight key findings: top overstocked items, any dead stock, and the net working capital impact figure

## Output Excel Workbook

The generated workbook contains 5 sheets:

| Sheet | Contents |
|-------|----------|
| **ABC-XYZ Matrix** | 3x3 summary grid (SKU count + value per cell) + full SKU listing with class, segment, sales value, CoV |
| **Dead Stock** | DEAD_STOCK and SLOW_MOVING SKUs with value, days since last sale, forecast. Summary totals at bottom |
| **Safety Stock** | All SKUs with computed SS, on-hand, stock status (color-coded: red=UNDERSTOCKED, orange=OVERSTOCKED, green=ADEQUATE), WC impact |
| **Working Capital** | Sorted by WC impact descending with running cumulative total — shows capital recovery opportunity |
| **Validation** | ABC/XYZ discrepancies vs reference file, or "no discrepancies" message |

## Key Formulas

Use these definitions when the user asks questions about the methodology:

- **Annual_Sales_Value** = Annual_Sales_Units x Unit_Cost_CAD
- **ABC Class**: A = top 80% cumulative sales value, B = next 15%, C = bottom 5%
- **CoV (Coefficient of Variation)** = Demand_StdDev / Mean_Monthly_Demand
- **XYZ Class**: X = CoV < 0.5 (stable), Y = 0.5-1.0 (variable), Z = > 1.0 (erratic)
- **Safety Stock** = 1.65 x Demand_StdDev x sqrt(Lead_Time_Days) — service level ~95%
- **OVERSTOCKED**: On_Hand > 2 x Safety_Stock
- **UNDERSTOCKED**: On_Hand < 0.8 x Safety_Stock
- **WC_Impact_CAD** = (On_Hand - Safety_Stock) x Unit_Cost_CAD — positive = excess capital tied up

## Interpreting Results for Stakeholders

When presenting findings, frame them in supply chain impact terms:

- High proportion of C-class SKUs with excess stock = working capital trapped in low-value items
- AX segment = high-value, stable demand — automate replenishment, minimize safety stock
- AZ segment = high-value, erratic demand — needs close planner attention, collaborative forecasting
- Dead stock = write-off candidates or liquidation opportunities
- Negative net WC impact = overall understocking risk — potential stockouts and lost sales
- Positive net WC impact = excess capital that could be freed for other investments

## Recommended Follow-Up Actions

| Pattern | Recommended Action |
|---------|-------------------|
| Dead stock > $50K CAD | Initiate write-off review or liquidation plan with finance |
| > 30% SKUs understocked | Review safety stock parameters; check supplier lead time reliability |
| > 30% SKUs overstocked | Reduce order quantities; review forecast bias for these items |
| AZ/BZ items overstocked | Switch to make-to-order or reduce safety stock buffers |
| Large WC impact on few SKUs | Focus Pareto — top 5 overstocked items for quick wins |
| XYZ discrepancies vs reference | Review whether computation window (all months vs last 12) is appropriate |
