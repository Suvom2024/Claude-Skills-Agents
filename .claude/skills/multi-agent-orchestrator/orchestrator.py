import os
import sys
import json
import csv
import argparse
from anthropic import Anthropic

client = Anthropic()


def run_demand_agent(demand_data: list) -> dict:
    """Run demand exception analysis on SKU data."""
    prompt = f"""You are a Demand Planning Agent for Maple Manufacturing Ltd.

Analyze this demand data and return a JSON object with this exact structure:
{{
  "exceptions": [
    {{
      "sku": "SKU001",
      "actual": 450,
      "forecast": 380,
      "mape": 18.4,
      "bias": "UNDER",
      "classification": "WATCH"
    }}
  ],
  "summary": "Brief summary of demand health"
}}

Classification rules:
- CRITICAL: MAPE > 30% OR 3+ consecutive misses
- WATCH: MAPE 20-30%
- STABLE: MAPE < 20%

Bias: OVER = forecasting too high, UNDER = forecasting too low

Demand data:
{json.dumps(demand_data, indent=2)}

Return ONLY valid JSON, no other text."""

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}]
    )

    result_text = response.content[0].text.strip()
    if result_text.startswith("```"):
        result_text = result_text.split("```")[1]
        if result_text.startswith("json"):
            result_text = result_text[4:]

    return json.loads(result_text)


def run_supplier_agent(supplier_data: list, critical_skus: list) -> dict:
    """Run supplier risk scoring for critical/watch SKUs only."""
    relevant = [s for s in supplier_data if s.get("sku") in critical_skus]

    if not relevant:
        return {"suppliers": [], "summary": "No supplier risks to assess"}

    prompt = f"""You are a Supplier Risk Assessment Agent for Maple Manufacturing Ltd.

Score each supplier and return a JSON object with this exact structure:
{{
  "suppliers": [
    {{
      "supplier": "Supplier A",
      "sku": "SKU001",
      "scores": {{
        "otif": 6,
        "quality": 7,
        "financial": 7,
        "geography": 5,
        "capacity": 7,
        "tenure": 8
      }},
      "total_score": 6.7,
      "risk_level": "MEDIUM",
      "top_risk_factor": "Geography - Mexico operations"
    }}
  ],
  "summary": "Brief supplier risk summary"
}}

Scoring: 1=Very High Risk, 10=Very Low Risk
Risk levels: HIGH (1-4), MEDIUM (5-7), LOW (8-10)

Supplier data:
{json.dumps(relevant, indent=2)}

Return ONLY valid JSON, no other text."""

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}]
    )

    result_text = response.content[0].text.strip()
    if result_text.startswith("```"):
        result_text = result_text.split("```")[1]
        if result_text.startswith("json"):
            result_text = result_text[4:]

    return json.loads(result_text)


def run_inventory_agent(inventory_data_dir: str) -> dict:
    """Run inventory analysis using the inventory_agent module or inline logic.

    Attempts to import and run the inventory_agent.py script. If not available,
    falls back to Claude API-based inventory analysis.
    """
    # Try to use the inventory_agent.py module directly
    try:
        sys.path.insert(0, inventory_data_dir)
        import inventory_agent as inv

        master, reference = inv.load_and_merge(data_dir=inventory_data_dir)
        master = inv.classify_abc(master)
        master = inv.classify_xyz(master)
        master = inv.detect_dead_stock(master)
        master = inv.calculate_safety_stock(master)
        discrepancies = inv.validate_against_reference(master, reference)

        # Build summary from computed data
        abc_counts = master["ABC_Class"].value_counts().to_dict()
        xyz_counts = master["XYZ_Class"].value_counts().to_dict()
        dead_count = int((master["Stock_Flag"] == "DEAD_STOCK").sum())
        slow_count = int((master["Stock_Flag"] == "SLOW_MOVING").sum())
        over_count = int((master["Stock_Status"] == "OVERSTOCKED").sum())
        under_count = int((master["Stock_Status"] == "UNDERSTOCKED").sum())
        adequate_count = int((master["Stock_Status"] == "ADEQUATE").sum())
        net_wc = float(master["WC_Impact_CAD"].sum())

        dead_stock_value = float(
            master.loc[master["Stock_Flag"] == "DEAD_STOCK", "Dead_Stock_Value_CAD"].sum()
        ) if "Dead_Stock_Value_CAD" in master.columns else 0.0

        # Top overstocked items
        overstocked = master[master["Stock_Status"] == "OVERSTOCKED"].nlargest(5, "WC_Impact_CAD")
        top_overstocked = []
        for _, row in overstocked.iterrows():
            top_overstocked.append({
                "sku": row["SKU_ID"],
                "on_hand": int(row["On_Hand_Units"]),
                "safety_stock": int(row["Safety_Stock"]),
                "wc_impact_cad": round(float(row["WC_Impact_CAD"]), 2),
                "abc_xyz": row.get("ABC_XYZ_Segment", ""),
            })

        # Top understocked items
        understocked = master[master["Stock_Status"] == "UNDERSTOCKED"].nsmallest(5, "WC_Impact_CAD")
        top_understocked = []
        for _, row in understocked.iterrows():
            top_understocked.append({
                "sku": row["SKU_ID"],
                "on_hand": int(row["On_Hand_Units"]),
                "safety_stock": int(row["Safety_Stock"]),
                "wc_impact_cad": round(float(row["WC_Impact_CAD"]), 2),
                "abc_xyz": row.get("ABC_XYZ_Segment", ""),
            })

        # SKU-level detail for integration with demand/supplier
        sku_inventory = []
        for _, row in master.iterrows():
            sku_inventory.append({
                "sku": row["SKU_ID"],
                "abc_class": row["ABC_Class"],
                "xyz_class": row["XYZ_Class"],
                "abc_xyz_segment": row.get("ABC_XYZ_Segment", ""),
                "on_hand": int(row["On_Hand_Units"]),
                "safety_stock": int(row["Safety_Stock"]),
                "stock_status": row["Stock_Status"],
                "stock_flag": row["Stock_Flag"],
                "wc_impact_cad": round(float(row["WC_Impact_CAD"]), 2),
            })

        return {
            "abc_counts": abc_counts,
            "xyz_counts": xyz_counts,
            "dead_stock_count": dead_count,
            "slow_moving_count": slow_count,
            "dead_stock_value_cad": round(dead_stock_value, 2),
            "overstocked_count": over_count,
            "understocked_count": under_count,
            "adequate_count": adequate_count,
            "net_wc_impact_cad": round(net_wc, 2),
            "top_overstocked": top_overstocked,
            "top_understocked": top_understocked,
            "sku_inventory": sku_inventory,
            "discrepancy_count": len(discrepancies),
            "summary": (
                f"{len(master)} SKUs analyzed. "
                f"ABC: A={abc_counts.get('A',0)}, B={abc_counts.get('B',0)}, C={abc_counts.get('C',0)}. "
                f"Dead stock: {dead_count} (${dead_stock_value:,.0f} CAD). "
                f"Overstocked: {over_count}, Understocked: {under_count}. "
                f"Net WC impact: ${net_wc:,.0f} CAD."
            ),
        }
    except Exception as e:
        print(f"   Warning: Could not run inventory_agent module ({e}). Using API fallback.")
        return _run_inventory_agent_api(inventory_data_dir)


def _run_inventory_agent_api(inventory_data_dir: str) -> dict:
    """Fallback: use Claude API to analyze inventory CSV data."""
    try:
        import pandas as pd
        inv_path = os.path.join(inventory_data_dir, "maple_inventory_snapshot.csv")
        if not os.path.exists(inv_path):
            return {"sku_inventory": [], "summary": "No inventory data found"}

        inv_df = pd.read_csv(inv_path)
        inv_sample = inv_df.head(20).to_dict(orient="records")
    except Exception:
        return {"sku_inventory": [], "summary": "Could not load inventory data"}

    prompt = f"""You are an Inventory Analyst Agent for Maple Manufacturing Ltd.

Analyze this inventory snapshot and return a JSON object with this exact structure:
{{
  "sku_inventory": [
    {{
      "sku": "SKU-001",
      "on_hand": 500,
      "unit_cost_cad": 12.50,
      "stock_flag": "NORMAL",
      "stock_status": "ADEQUATE",
      "abc_class": "A",
      "xyz_class": "X"
    }}
  ],
  "dead_stock_count": 2,
  "slow_moving_count": 3,
  "overstocked_count": 5,
  "understocked_count": 4,
  "adequate_count": 11,
  "net_wc_impact_cad": 25000.00,
  "summary": "Brief inventory health summary"
}}

Stock flags: DEAD_STOCK (no movement >90 days + low forecast + on-hand > 0), SLOW_MOVING (45-90 days), NORMAL
Stock status: OVERSTOCKED (on-hand > 2x safety stock), UNDERSTOCKED (on-hand < 0.8x safety stock), ADEQUATE
ABC: A=top 80% sales value, B=next 15%, C=bottom 5%
XYZ: X=CoV<0.5, Y=0.5-1.0, Z=>1.0

Inventory data (sample):
{json.dumps(inv_sample, indent=2)}

Return ONLY valid JSON, no other text."""

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=3000,
        messages=[{"role": "user", "content": prompt}]
    )

    result_text = response.content[0].text.strip()
    if result_text.startswith("```"):
        result_text = result_text.split("```")[1]
        if result_text.startswith("json"):
            result_text = result_text[4:]

    return json.loads(result_text)


def synthesize_report(demand_result: dict, supplier_result: dict, inventory_result: dict = None) -> str:
    """Combine demand, supplier, and inventory results into integrated report."""

    inventory_section = ""
    if inventory_result and inventory_result.get("sku_inventory"):
        inventory_section = f"""
INVENTORY ANALYSIS RESULTS:
{json.dumps(inventory_result, indent=2)}
"""

    inventory_report_sections = ""
    if inventory_result and inventory_result.get("sku_inventory"):
        inventory_report_sections = """
## Section 4: Inventory Health Summary
| Metric | Value |
(ABC distribution, XYZ distribution, dead stock count & value, overstocked/understocked counts, net WC impact)

## Section 5: Working Capital Impact
| SKU | On Hand | Safety Stock | Stock Status | WC Impact (CAD) |
(Top 5 overstocked and top 5 understocked items)
"""

    prompt = f"""You are the Supply Chain Orchestrator for Maple Manufacturing Ltd.

Given these results from the Demand Agent, Supplier Agent, and Inventory Agent, produce a formatted report.

DEMAND ANALYSIS RESULTS:
{json.dumps(demand_result, indent=2)}

SUPPLIER RISK RESULTS:
{json.dumps(supplier_result, indent=2)}
{inventory_section}

Produce a report with these sections:

## Section 1: Executive Summary
- Overall supply chain health (GREEN/AMBER/RED)
- Count of P1/P2/P3/P4 items
- Top 3 risks requiring immediate attention
- Recommended focus for this week's S&OP
{"- Inventory health overview (dead stock value, net WC impact, stock status distribution)" if inventory_result and inventory_result.get("sku_inventory") else ""}

## Section 2: Demand Exception Table
| SKU | Actual | Forecast | MAPE% | Bias | Classification |
(fill with data)

## Section 3: Supplier Risk Scorecard
| Supplier | SKU | Risk Score | Risk Level | Top Risk Factor |
(fill with data, or "No critical suppliers to assess" if none)
{inventory_report_sections}
## Section {"6" if inventory_result and inventory_result.get("sku_inventory") else "4"}: Integrated Action Plan
Priority matrix (enhanced with inventory signals):
- P1 URGENT: CRITICAL demand + HIGH supplier risk{" + UNDERSTOCKED inventory" if inventory_result and inventory_result.get("sku_inventory") else ""}
- P2 HIGH: CRITICAL demand + MEDIUM supplier risk{" OR DEAD_STOCK with high value" if inventory_result and inventory_result.get("sku_inventory") else ""}
- P3 MEDIUM: WATCH demand + HIGH supplier risk{" OR significant OVERSTOCKED items" if inventory_result and inventory_result.get("sku_inventory") else ""}
- P4 LOW: STABLE demand + any{" + ADEQUATE inventory" if inventory_result and inventory_result.get("sku_inventory") else ""}

| Priority | SKU | Supplier | Issue | {"Stock Status | " if inventory_result and inventory_result.get("sku_inventory") else ""}Recommended Action | Owner | Due |
(fill with data — cross-reference demand classification, supplier risk, {"and inventory status " if inventory_result and inventory_result.get("sku_inventory") else ""}to assign priority)

## Section {"7" if inventory_result and inventory_result.get("sku_inventory") else "5"}: S&OP Talking Points
3-5 bullet points for Monday S&OP meeting{" — include inventory health and working capital insights" if inventory_result and inventory_result.get("sku_inventory") else ""}"""

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4000,
        messages=[{"role": "user", "content": prompt}]
    )

    return response.content[0].text


def run_orchestrator(demand_data: list, supplier_data: list, inventory_data_dir: str = None) -> str:
    """Main orchestrator function."""
    print("\n--- Step 1: Running Demand Agent...")
    demand_result = run_demand_agent(demand_data)

    critical_skus = [
        e["sku"] for e in demand_result.get("exceptions", [])
        if e["classification"] in ["CRITICAL", "WATCH"]
    ]
    print(f"   Found {len(critical_skus)} CRITICAL/WATCH SKUs: {critical_skus}")

    print("\n--- Step 2: Running Supplier Agent...")
    supplier_result = run_supplier_agent(supplier_data, critical_skus)
    print(f"   Assessed {len(supplier_result.get('suppliers', []))} suppliers")

    inventory_result = None
    if inventory_data_dir and os.path.isdir(inventory_data_dir):
        print("\n--- Step 3: Running Inventory Agent...")
        inventory_result = run_inventory_agent(inventory_data_dir)
        summary = inventory_result.get("summary", "")
        print(f"   {summary}")
    else:
        print("\n--- Step 3: Inventory Agent (skipped — no inventory data directory provided)")

    print("\n--- Step 4: Synthesizing Integrated Report...")
    report = synthesize_report(demand_result, supplier_result, inventory_result)

    return report


def load_csv_data(filepath: str) -> list:
    """Load data from CSV file."""
    data = []
    with open(filepath, newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            data.append(row)
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Multi-Agent Supply Chain Orchestrator — demand, supplier, and inventory analysis"
    )
    parser.add_argument(
        "--inventory-data-dir",
        default=None,
        help="Directory containing Maple Manufacturing inventory CSV files for inventory analysis. "
             "If not provided, inventory analysis is skipped.",
    )
    args = parser.parse_args()

    # Sample data for testing
    demand_data = [
        {"sku": "SKU001", "actual": 450, "forecast": 380},
        {"sku": "SKU002", "actual": 120, "forecast": 145},
        {"sku": "SKU003", "actual": 890, "forecast": 620},
        {"sku": "SKU004", "actual": 200, "forecast": 195},
    ]

    supplier_data = [
        {"sku": "SKU001", "supplier": "Supplier A", "otif": 0.78, "tenure_years": 3, "country": "Mexico"},
        {"sku": "SKU003", "supplier": "Supplier B", "otif": 0.91, "tenure_years": 1, "country": "China"},
    ]

    report = run_orchestrator(demand_data, supplier_data, inventory_data_dir=args.inventory_data_dir)
    print("\n" + "="*60)
    print("INTEGRATED SUPPLY CHAIN REPORT")
    print("="*60)
    print(report)
