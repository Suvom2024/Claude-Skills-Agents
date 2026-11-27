"""
inventory_agent.py
------------------
Maple Manufacturing Ltd — AI Inventory Analyst

Classifies SKUs by ABC-XYZ, detects dead/slow-moving stock, calculates safety
stock levels, and generates a formatted Excel workbook with working capital impact.

Input  : 6 CSV files in --data-dir (inventory, demand history, forecasts,
         ABC-XYZ reference, open POs, supplier performance)
Output : maple_inventory_analysis_<date>.xlsx in --output-dir

Usage:
    python inventory_agent.py --data-dir ./data --output-dir ./output
"""

import argparse
import math
import os
import warnings
from datetime import date

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils.dataframe import dataframe_to_rows


# ---------------------------------------------------------------------------
# Data Loading & Aggregation
# ---------------------------------------------------------------------------

def aggregate_demand(demand_df: pd.DataFrame) -> pd.DataFrame:
    """Compute Mean_Monthly_Demand, Demand_StdDev, Annual_Sales_Units per SKU."""
    demand_df = demand_df.copy()
    demand_df["Period_Key"] = demand_df["Year"] * 100 + demand_df["Month"]

    periods = sorted(demand_df["Period_Key"].unique())
    last_12_periods = periods[-12:] if len(periods) >= 12 else periods

    stats = demand_df.groupby("SKU_ID")["Actual_Units"].agg(
        Mean_Monthly_Demand="mean",
        Demand_StdDev="std",
    ).reset_index()
    stats["Demand_StdDev"] = stats["Demand_StdDev"].fillna(0.0)

    annual = (
        demand_df[demand_df["Period_Key"].isin(last_12_periods)]
        .groupby("SKU_ID")["Actual_Units"]
        .sum()
        .reset_index()
        .rename(columns={"Actual_Units": "Annual_Sales_Units"})
    )
    return stats.merge(annual, on="SKU_ID", how="left")


def aggregate_forecast(forecast_df: pd.DataFrame) -> pd.DataFrame:
    """Sum Final_Forecast for the last 3 available months per SKU."""
    forecast_df = forecast_df.copy()
    forecast_df["Period_Key"] = forecast_df["Year"] * 100 + forecast_df["Month"]

    def last_3_sum(group):
        sorted_group = group.sort_values("Period_Key")
        return sorted_group["Final_Forecast"].tail(3).sum()

    result = (
        forecast_df.groupby("SKU_ID")
        .apply(last_3_sum, include_groups=False)
        .reset_index()
        .rename(columns={0: "Forecast_Next_90_Days"})
    )
    return result


def derive_lead_times(open_pos, suppliers, default_lead_time=30.0, sku_ids=None):
    """Derive Lead_Time_Days per SKU from open POs -> supplier lead time."""
    if open_pos.empty or suppliers.empty:
        if sku_ids is None:
            sku_ids = []
        return pd.DataFrame({
            "SKU_ID": sku_ids,
            "Lead_Time_Days": [default_lead_time] * len(sku_ids),
        })

    open_pos = open_pos.copy()
    open_pos["PO_Date"] = pd.to_datetime(open_pos["PO_Date"])
    latest_po = (
        open_pos.sort_values("PO_Date")
        .groupby("SKU_ID")
        .last()
        .reset_index()[["SKU_ID", "Supplier_ID"]]
    )

    merged = latest_po.merge(
        suppliers[["Supplier_ID", "Avg_Lead_Time_Wks"]],
        on="Supplier_ID",
        how="left",
    )
    merged["Lead_Time_Days"] = merged["Avg_Lead_Time_Wks"] * 7
    merged["Lead_Time_Days"] = merged["Lead_Time_Days"].fillna(default_lead_time)
    result = merged[["SKU_ID", "Lead_Time_Days"]]

    if sku_ids is not None:
        missing = set(sku_ids) - set(result["SKU_ID"])
        if missing:
            defaults = pd.DataFrame({
                "SKU_ID": list(missing),
                "Lead_Time_Days": [default_lead_time] * len(missing),
            })
            result = pd.concat([result, defaults], ignore_index=True)
    return result


def load_and_merge(data_dir, default_lead_time=30.0, analysis_date=None):
    """Load all CSVs, aggregate, join, and return (master_df, reference_df)."""
    if analysis_date is None:
        analysis_date = date.today()

    inventory = pd.read_csv(os.path.join(data_dir, "maple_inventory_snapshot.csv"))
    demand = pd.read_csv(os.path.join(data_dir, "maple_demand_history_50sku.csv"))
    forecast = pd.read_csv(os.path.join(data_dir, "maple_demand_vs_forecast_50sku.csv"))
    reference = pd.read_csv(os.path.join(data_dir, "maple_abc_xyz_reference.csv"))
    open_pos = pd.read_csv(os.path.join(data_dir, "maple_open_po_register.csv"))
    suppliers = pd.read_csv(os.path.join(data_dir, "maple_supplier_performance.csv"))

    demand_agg = aggregate_demand(demand)
    forecast_agg = aggregate_forecast(forecast)

    sku_ids = inventory["SKU_ID"].tolist()
    lead_times = derive_lead_times(open_pos, suppliers, default_lead_time, sku_ids)

    master = inventory.merge(demand_agg, on="SKU_ID", how="left")
    master = master.merge(forecast_agg, on="SKU_ID", how="left")
    master = master.merge(lead_times, on="SKU_ID", how="left")
    master["Lead_Time_Days"] = master["Lead_Time_Days"].fillna(default_lead_time)

    master["Last_Movement_Date"] = pd.to_datetime(master["Last_Movement_Date"])
    master["Days_Since_Last_Sale"] = (
        pd.Timestamp(analysis_date) - master["Last_Movement_Date"]
    ).dt.days

    for col in ["Mean_Monthly_Demand", "Demand_StdDev", "Annual_Sales_Units", "Forecast_Next_90_Days"]:
        nulls = master[col].isna().sum()
        if nulls > 0:
            warnings.warn(f"{nulls} SKUs missing {col} after merge")

    return master, reference


# ---------------------------------------------------------------------------
# ABC Classification
# ---------------------------------------------------------------------------

def classify_abc(df):
    """Classify SKUs into ABC categories based on cumulative Annual_Sales_Value."""
    result = df.copy()
    result["Annual_Sales_Value"] = result["Annual_Sales_Units"] * result["Unit_Cost_CAD"]
    result = result.sort_values("Annual_Sales_Value", ascending=False).reset_index(drop=True)

    total_value = result["Annual_Sales_Value"].sum()
    result["Cumulative_Pct"] = (result["Annual_Sales_Value"].cumsum() / total_value) * 100

    prev_cum_pct = result["Cumulative_Pct"].shift(1, fill_value=0.0)

    def assign_class(prev_pct):
        if prev_pct < 80:
            return "A"
        elif prev_pct < 95:
            return "B"
        else:
            return "C"

    result["ABC_Class"] = prev_cum_pct.apply(assign_class)
    return result


# ---------------------------------------------------------------------------
# XYZ Classification
# ---------------------------------------------------------------------------

def classify_xyz(df):
    """Classify SKUs into XYZ categories based on Coefficient of Variation."""
    result = df.copy()
    result["CoV"] = result.apply(
        lambda row: (
            row["Demand_StdDev"] / row["Mean_Monthly_Demand"]
            if row["Mean_Monthly_Demand"] > 0
            else float("inf")
        ),
        axis=1,
    )

    def assign_class(cov):
        if cov < 0.5:
            return "X"
        elif cov <= 1.0:
            return "Y"
        else:
            return "Z"

    result["XYZ_Class"] = result["CoV"].apply(assign_class)
    if "ABC_Class" in result.columns:
        result["ABC_XYZ_Segment"] = result["ABC_Class"] + result["XYZ_Class"]
    return result


# ---------------------------------------------------------------------------
# Dead & Slow-Moving Stock
# ---------------------------------------------------------------------------

def detect_dead_stock(df):
    """Detect dead and slow-moving stock."""
    result = df.copy()
    result["Dead_Stock_Value_CAD"] = result["On_Hand_Units"] * result["Unit_Cost_CAD"]

    def assign_flag(row):
        days = row["Days_Since_Last_Sale"]
        forecast = row["Forecast_Next_90_Days"]
        on_hand = row["On_Hand_Units"]
        if days > 90 and forecast < 10 and on_hand > 0:
            return "DEAD_STOCK"
        elif 45 <= days <= 90:
            return "SLOW_MOVING"
        else:
            return "NORMAL"

    result["Stock_Flag"] = result.apply(assign_flag, axis=1)
    return result


# ---------------------------------------------------------------------------
# Safety Stock & Working Capital
# ---------------------------------------------------------------------------

def calculate_safety_stock(df):
    """Calculate safety stock, stock status, and working capital impact."""
    result = df.copy()
    result["Safety_Stock"] = result.apply(
        lambda row: round(1.65 * row["Demand_StdDev"] * math.sqrt(row["Lead_Time_Days"])),
        axis=1,
    )

    def assign_status(row):
        ss = row["Safety_Stock"]
        on_hand = row["On_Hand_Units"]
        if on_hand > 2 * ss:
            return "OVERSTOCKED"
        elif on_hand < 0.8 * ss:
            return "UNDERSTOCKED"
        else:
            return "ADEQUATE"

    result["Stock_Status"] = result.apply(assign_status, axis=1)
    result["WC_Impact_CAD"] = (result["On_Hand_Units"] - result["Safety_Stock"]) * result["Unit_Cost_CAD"]
    return result


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

def validate_against_reference(master_df, reference_df):
    """Compare computed ABC/XYZ classes against reference file."""
    ref = reference_df[["SKU_ID", "ABC_Class", "XYZ_Class"]].rename(
        columns={"ABC_Class": "Ref_ABC", "XYZ_Class": "Ref_XYZ"}
    )
    merged = master_df[["SKU_ID", "ABC_Class", "XYZ_Class"]].merge(ref, on="SKU_ID", how="inner")

    abc_mismatch = merged["ABC_Class"] != merged["Ref_ABC"]
    xyz_mismatch = merged["XYZ_Class"] != merged["Ref_XYZ"]
    discrepancies = merged[abc_mismatch | xyz_mismatch].copy()

    if not discrepancies.empty:
        for _, row in discrepancies.iterrows():
            if row["ABC_Class"] != row["Ref_ABC"]:
                print(f"  ABC discrepancy: {row['SKU_ID']} computed={row['ABC_Class']}, reference={row['Ref_ABC']}")
            if row["XYZ_Class"] != row["Ref_XYZ"]:
                print(f"  XYZ discrepancy: {row['SKU_ID']} computed={row['XYZ_Class']}, reference={row['Ref_XYZ']}")

    return discrepancies


# ---------------------------------------------------------------------------
# Excel Report Writer
# ---------------------------------------------------------------------------

RED_FILL = PatternFill(start_color="FF9999", end_color="FF9999", fill_type="solid")
ORANGE_FILL = PatternFill(start_color="FFD699", end_color="FFD699", fill_type="solid")
GREEN_FILL = PatternFill(start_color="99CC99", end_color="99CC99", fill_type="solid")
BOLD_FONT = Font(bold=True)
CAD_FORMAT = '#,##0.00'


def _write_header_row(ws, row_num):
    for cell in ws[row_num]:
        cell.font = BOLD_FONT


def _format_cad_columns(ws, cad_col_indices):
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        for idx in cad_col_indices:
            cell = row[idx - 1]
            if isinstance(cell.value, (int, float)):
                cell.number_format = CAD_FORMAT


def _auto_column_widths(ws):
    for col in ws.columns:
        max_length = 0
        col_letter = col[0].column_letter
        for cell in col:
            if cell.value is not None:
                max_length = max(max_length, len(str(cell.value)))
        ws.column_dimensions[col_letter].width = min(max_length + 2, 40)


def write_abc_xyz_sheet(wb, master_df):
    ws = wb.create_sheet("ABC-XYZ Matrix")
    ws.append(["ABC-XYZ Summary Matrix"])
    ws["A1"].font = Font(bold=True, size=14)
    ws.append([])

    ws.append(["", "X", "Y", "Z"])
    _write_header_row(ws, 3)

    for abc in ["A", "B", "C"]:
        row = [abc]
        for xyz in ["X", "Y", "Z"]:
            mask = (master_df["ABC_Class"] == abc) & (master_df["XYZ_Class"] == xyz)
            count = mask.sum()
            value = master_df.loc[mask, "Annual_Sales_Value"].sum()
            row.append(f"{count} SKUs / ${value:,.0f}")
        ws.append(row)

    ws.append([])
    ws.append([])
    ws.append(["Full SKU Listing"])
    ws[f"A{ws.max_row}"].font = Font(bold=True, size=12)

    cols = ["SKU_ID", "SKU_Name", "Product_Line", "ABC_Class", "XYZ_Class",
            "ABC_XYZ_Segment", "Annual_Sales_Value", "CoV"]
    listing = master_df[cols].copy()
    for r_idx, row in enumerate(dataframe_to_rows(listing, index=False, header=True), 1):
        ws.append(row)
        if r_idx == 1:
            _write_header_row(ws, ws.max_row)
    _auto_column_widths(ws)


def write_dead_stock_sheet(wb, master_df):
    ws = wb.create_sheet("Dead Stock")
    flagged = master_df[master_df["Stock_Flag"].isin(["DEAD_STOCK", "SLOW_MOVING"])].copy()
    cols = ["SKU_ID", "SKU_Name", "Product_Line", "On_Hand_Units", "Unit_Cost_CAD",
            "Dead_Stock_Value_CAD", "Days_Since_Last_Sale", "Forecast_Next_90_Days", "Stock_Flag"]

    if flagged.empty:
        ws.append(["No dead or slow-moving stock detected."])
        return

    report = flagged[cols].sort_values("Dead_Stock_Value_CAD", ascending=False)
    for r_idx, row in enumerate(dataframe_to_rows(report, index=False, header=True), 1):
        ws.append(row)
        if r_idx == 1:
            _write_header_row(ws, ws.max_row)

    ws.append([])
    total_dead = flagged.loc[flagged["Stock_Flag"] == "DEAD_STOCK", "Dead_Stock_Value_CAD"].sum()
    total_slow = flagged.loc[flagged["Stock_Flag"] == "SLOW_MOVING", "Dead_Stock_Value_CAD"].sum()
    ws.append(["Total Dead Stock Value (CAD):", "", "", "", "", total_dead])
    ws.append(["Total Slow-Moving Value (CAD):", "", "", "", "", total_slow])
    for cell in ws[ws.max_row - 1]:
        cell.font = BOLD_FONT
    for cell in ws[ws.max_row]:
        cell.font = BOLD_FONT
    _format_cad_columns(ws, [5, 6])
    _auto_column_widths(ws)


def write_safety_stock_sheet(wb, master_df):
    ws = wb.create_sheet("Safety Stock")
    cols = ["SKU_ID", "SKU_Name", "Product_Line", "ABC_XYZ_Segment", "On_Hand_Units",
            "Safety_Stock", "Lead_Time_Days", "Stock_Status", "WC_Impact_CAD"]
    report = master_df[cols].sort_values("SKU_ID")

    for r_idx, row in enumerate(dataframe_to_rows(report, index=False, header=True), 1):
        ws.append(row)
        if r_idx == 1:
            _write_header_row(ws, ws.max_row)

    status_col = 8
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        cell = row[status_col - 1]
        if cell.value == "UNDERSTOCKED":
            cell.fill = RED_FILL
        elif cell.value == "OVERSTOCKED":
            cell.fill = ORANGE_FILL
        elif cell.value == "ADEQUATE":
            cell.fill = GREEN_FILL

    ws.append([])
    overstocked_val = master_df.loc[master_df["Stock_Status"] == "OVERSTOCKED", "WC_Impact_CAD"].sum()
    understocked_val = master_df.loc[master_df["Stock_Status"] == "UNDERSTOCKED", "WC_Impact_CAD"].sum()
    net_wc = master_df["WC_Impact_CAD"].sum()
    ws.append(["Total Overstocked WC Impact (CAD):", "", "", "", "", "", "", "", overstocked_val])
    ws.append(["Total Understocked WC Impact (CAD):", "", "", "", "", "", "", "", understocked_val])
    ws.append(["Net Working Capital Impact (CAD):", "", "", "", "", "", "", "", net_wc])
    for i in range(3):
        for cell in ws[ws.max_row - i]:
            cell.font = BOLD_FONT
    _format_cad_columns(ws, [9])
    _auto_column_widths(ws)


def write_working_capital_sheet(wb, master_df):
    ws = wb.create_sheet("Working Capital")
    cols = ["SKU_ID", "SKU_Name", "Product_Line", "ABC_XYZ_Segment", "On_Hand_Units",
            "Safety_Stock", "Unit_Cost_CAD", "WC_Impact_CAD"]
    report = master_df[cols].sort_values("WC_Impact_CAD", ascending=False).copy()
    report["Cumulative_WC_CAD"] = report["WC_Impact_CAD"].cumsum()

    for r_idx, row in enumerate(dataframe_to_rows(report, index=False, header=True), 1):
        ws.append(row)
        if r_idx == 1:
            _write_header_row(ws, ws.max_row)
    _format_cad_columns(ws, [7, 8, 9])
    _auto_column_widths(ws)


def write_validation_sheet(wb, discrepancies):
    ws = wb.create_sheet("Validation")
    if discrepancies.empty:
        ws.append(["No discrepancies found between computed and reference classifications."])
        return

    for r_idx, row in enumerate(dataframe_to_rows(discrepancies, index=False, header=True), 1):
        ws.append(row)
        if r_idx == 1:
            _write_header_row(ws, ws.max_row)
    _auto_column_widths(ws)


def generate_report(master_df, discrepancies, output_dir, analysis_date=None):
    """Generate the full Excel workbook with all 5 sheets."""
    if analysis_date is None:
        analysis_date = date.today()

    os.makedirs(output_dir, exist_ok=True)
    wb = Workbook()
    wb.remove(wb.active)

    write_abc_xyz_sheet(wb, master_df)
    write_dead_stock_sheet(wb, master_df)
    write_safety_stock_sheet(wb, master_df)
    write_working_capital_sheet(wb, master_df)
    write_validation_sheet(wb, discrepancies)

    filename = f"maple_inventory_analysis_{analysis_date.isoformat()}.xlsx"
    filepath = os.path.join(output_dir, filename)
    wb.save(filepath)
    return filepath


# ---------------------------------------------------------------------------
# Main Entry Point
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Maple Manufacturing Inventory Analyst — ABC-XYZ classification, "
        "dead stock detection, safety stock recommendations."
    )
    parser.add_argument(
        "--data-dir", default=".",
        help="Directory containing the CSV files (default: current directory)",
    )
    parser.add_argument(
        "--output-dir", default="./output",
        help="Directory for the output Excel file (default: ./output)",
    )
    parser.add_argument(
        "--default-lead-time", type=float, default=30.0,
        help="Fallback lead time in days when no supplier match (default: 30)",
    )
    args = parser.parse_args()

    print("=" * 60)
    print("  Maple Manufacturing Ltd — Inventory Analysis")
    print("=" * 60)

    print("\n[1/5] Loading and merging data...")
    master, reference = load_and_merge(
        data_dir=args.data_dir,
        default_lead_time=args.default_lead_time,
    )
    print(f"  Loaded {len(master)} SKUs")

    print("\n[2/5] Running ABC classification...")
    master = classify_abc(master)
    abc_counts = master["ABC_Class"].value_counts().sort_index()
    for cls, count in abc_counts.items():
        print(f"  {cls}: {count} SKUs")

    print("\n[3/5] Running XYZ classification...")
    master = classify_xyz(master)
    xyz_counts = master["XYZ_Class"].value_counts().sort_index()
    for cls, count in xyz_counts.items():
        print(f"  {cls}: {count} SKUs")

    print("\n[4/5] Detecting dead and slow-moving stock...")
    master = detect_dead_stock(master)
    dead_count = (master["Stock_Flag"] == "DEAD_STOCK").sum()
    slow_count = (master["Stock_Flag"] == "SLOW_MOVING").sum()
    print(f"  Dead stock: {dead_count} SKUs")
    print(f"  Slow-moving: {slow_count} SKUs")

    print("\n[5/5] Calculating safety stock and working capital impact...")
    master = calculate_safety_stock(master)
    over_count = (master["Stock_Status"] == "OVERSTOCKED").sum()
    under_count = (master["Stock_Status"] == "UNDERSTOCKED").sum()
    net_wc = master["WC_Impact_CAD"].sum()
    print(f"  Overstocked: {over_count} SKUs")
    print(f"  Understocked: {under_count} SKUs")
    print(f"  Net working capital impact: ${net_wc:,.2f} CAD")

    print("\nValidating against reference file...")
    discrepancies = validate_against_reference(master, reference)
    if discrepancies.empty:
        print("  No discrepancies found.")
    else:
        print(f"  {len(discrepancies)} discrepancies found (see Validation sheet).")

    print("\nGenerating Excel report...")
    filepath = generate_report(master, discrepancies, args.output_dir)
    print(f"  Report saved to: {filepath}")
    print("\nDone.")


if __name__ == "__main__":
    main()
