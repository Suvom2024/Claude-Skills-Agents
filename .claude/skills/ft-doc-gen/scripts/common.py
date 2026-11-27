#!/usr/bin/env python3
"""Shared data loading, validation, and rendering for ft-doc-gen."""

from __future__ import annotations

import argparse
import json
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Iterable


DOC_EXTENSIONS = {
    "quotation": ".xlsx",
    "pi": ".docx",
    "invoice": ".docx",
    "contract": ".docx",
    "packing-list": ".xlsx",
}


class InputError(ValueError):
    """Raised when business data is incomplete or internally inconsistent."""


def parser_for(kind: str, description: str) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=description)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--input", help="UTF-8 JSON input file")
    source.add_argument("--data", help="inline JSON object")
    parser.add_argument("--output", required=True, help=f"output {DOC_EXTENSIONS[kind]} path")
    parser.add_argument("--force", action="store_true", help="overwrite an existing output file")
    return parser


def load_input(args: argparse.Namespace, kind: str) -> tuple[dict[str, Any], Path]:
    try:
        if args.input:
            raw = Path(args.input).read_text(encoding="utf-8-sig")
        else:
            raw = args.data
        data = json.loads(raw)
    except (OSError, json.JSONDecodeError) as exc:
        raise InputError(f"cannot read JSON input: {exc}") from exc
    if not isinstance(data, dict):
        raise InputError("input JSON must be an object")

    output = Path(args.output).expanduser().resolve()
    expected = DOC_EXTENSIONS[kind]
    if output.suffix.lower() != expected:
        raise InputError(f"{kind} output must end with {expected}")
    if output.exists() and not args.force:
        raise InputError(f"output exists; pass --force to replace it: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    validate(data, kind)
    return data, output


def text(value: Any, default: str = "") -> str:
    if value is None:
        return default
    return str(value).strip()


def decimal(value: Any, field: str) -> Decimal:
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise InputError(f"{field} must be numeric, got {value!r}") from exc


def require(mapping: dict[str, Any], key: str, label: str) -> Any:
    value = mapping.get(key)
    if value is None or text(value) == "":
        raise InputError(f"missing required field: {label}")
    return value


def validate(data: dict[str, Any], kind: str) -> None:
    seller = data.get("seller")
    buyer = data.get("buyer")
    items = data.get("items")
    if not isinstance(seller, dict):
        raise InputError("seller must be an object")
    if not isinstance(buyer, dict):
        raise InputError("buyer must be an object")
    require(seller, "name", "seller.name")
    require(seller, "address", "seller.address")
    require(buyer, "name", "buyer.name")
    require(buyer, "address", "buyer.address")
    if not isinstance(items, list) or not items:
        raise InputError("items must be a non-empty array")
    for index, item in enumerate(items, 1):
        if not isinstance(item, dict):
            raise InputError(f"items[{index}] must be an object")
        require(item, "description", f"items[{index}].description")
        quantity = decimal(require(item, "quantity", f"items[{index}].quantity"), f"items[{index}].quantity")
        if quantity <= 0:
            raise InputError(f"items[{index}].quantity must be greater than zero")
        if kind != "packing-list":
            unit_price = decimal(require(item, "unit_price", f"items[{index}].unit_price"), f"items[{index}].unit_price")
            if unit_price < 0:
                raise InputError(f"items[{index}].unit_price cannot be negative")
    require(data, "currency", "currency")
    require(data, "document_no", "document_no")

    trade = data.get("trade", {})
    if not isinstance(trade, dict):
        raise InputError("trade must be an object")
    if kind in {"quotation", "pi", "invoice", "contract"}:
        require(trade, "incoterm", "trade.incoterm")
        require(trade, "payment", "trade.payment")
    if kind == "invoice":
        shipping = data.get("shipping", {})
        if not isinstance(shipping, dict):
            raise InputError("shipping must be an object")
        for key in ("port_of_loading", "port_of_discharge", "vessel_voyage", "bl_no", "shipped_on"):
            require(shipping, key, f"shipping.{key}")


def entity_lines(entity: dict[str, Any]) -> list[str]:
    fields = ["name", "address", "contact", "phone", "email", "tax_id"]
    labels = {"contact": "Contact", "phone": "Tel", "email": "Email", "tax_id": "Tax ID"}
    lines: list[str] = []
    for key in fields:
        value = text(entity.get(key))
        if not value:
            continue
        lines.append(value if key in {"name", "address"} else f"{labels[key]}: {value}")
    return lines


def item_amount(item: dict[str, Any]) -> Decimal:
    return decimal(item["quantity"], "quantity") * decimal(item.get("unit_price", 0), "unit_price")


def totals(data: dict[str, Any]) -> dict[str, Decimal]:
    subtotal = sum((item_amount(item) for item in data["items"]), Decimal("0"))
    discount = decimal(data.get("discount", 0), "discount")
    freight = decimal(data.get("freight", 0), "freight")
    insurance = decimal(data.get("insurance", 0), "insurance")
    total = subtotal - discount + freight + insurance
    if total < 0:
        raise InputError("total amount cannot be negative")
    return {
        "subtotal": subtotal,
        "discount": discount,
        "freight": freight,
        "insurance": insurance,
        "total": total,
    }


_ONES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
_TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]


def _under_thousand(number: int) -> str:
    parts: list[str] = []
    if number >= 100:
        parts.extend([_ONES[number // 100], "hundred"])
        number %= 100
    if number >= 20:
        parts.append(_TENS[number // 10] + (f"-{_ONES[number % 10]}" if number % 10 else ""))
    elif number:
        parts.append(_ONES[number])
    return " ".join(parts)


def number_words(number: int) -> str:
    if number == 0:
        return "zero"
    if number < 0:
        return "minus " + number_words(-number)
    parts: list[str] = []
    for scale, label in ((10**12, "trillion"), (10**9, "billion"), (10**6, "million"), (1000, "thousand")):
        if number >= scale:
            parts.extend([_under_thousand(number // scale), label])
            number %= scale
    if number:
        parts.append(_under_thousand(number))
    return " ".join(parts)


def amount_in_words(amount: Decimal, currency: str) -> str:
    rounded = amount.quantize(Decimal("0.01"))
    whole = int(rounded)
    cents = int((rounded - whole) * 100)
    currency_name = {
        "USD": "US Dollars",
        "EUR": "Euros",
        "GBP": "Pounds Sterling",
        "CNY": "Chinese Yuan",
        "RMB": "Chinese Yuan",
        "AUD": "Australian Dollars",
        "CAD": "Canadian Dollars",
    }.get(currency.upper(), currency.upper())
    phrase = f"{currency_name} {number_words(whole).title()}"
    if cents:
        phrase += f" And {number_words(cents).title()} Cents"
    return phrase + " Only"


def fmt_money(value: Decimal) -> str:
    return f"{value:,.2f}"


def display_date(data: dict[str, Any]) -> str:
    return text(data.get("date"), date.today().isoformat())


def _set_cell_text(cell: Any, value: Any, bold: bool = False) -> None:
    cell.text = text(value)
    for paragraph in cell.paragraphs:
        for run in paragraph.runs:
            run.bold = bold
            run.font.name = "Arial"
            run.font.size = _docx_pt(9)


def _docx_pt(value: int) -> Any:
    from docx.shared import Pt

    return Pt(value)


def _setup_doc() -> Any:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Mm

    doc = Document()
    section = doc.sections[0]
    section.top_margin = Mm(15)
    section.bottom_margin = Mm(15)
    section.left_margin = Mm(18)
    section.right_margin = Mm(18)
    style = doc.styles["Normal"]
    style.font.name = "Arial"
    style.font.size = _docx_pt(9)
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return doc, title


def _add_entity_table(doc: Any, seller: dict[str, Any], buyer: dict[str, Any]) -> None:
    table = doc.add_table(rows=2, cols=2)
    table.style = "Table Grid"
    _set_cell_text(table.cell(0, 0), "SELLER", True)
    _set_cell_text(table.cell(0, 1), "BUYER", True)
    _set_cell_text(table.cell(1, 0), "\n".join(entity_lines(seller)))
    _set_cell_text(table.cell(1, 1), "\n".join(entity_lines(buyer)))


def _add_key_value_table(doc: Any, rows: Iterable[tuple[str, Any]], columns: int = 2) -> None:
    values = [(label, text(value)) for label, value in rows if text(value)]
    if not values:
        return
    pair_count = max(1, columns)
    table = doc.add_table(rows=(len(values) + pair_count - 1) // pair_count, cols=pair_count * 2)
    table.style = "Table Grid"
    for index, (label, value) in enumerate(values):
        row = index // pair_count
        col = (index % pair_count) * 2
        _set_cell_text(table.cell(row, col), label, True)
        _set_cell_text(table.cell(row, col + 1), value)


def _add_items_table(doc: Any, data: dict[str, Any], include_weights: bool = False) -> None:
    headers = ["#", "SKU", "Description", "Specification", "Unit", "Qty"]
    if include_weights:
        headers.extend(["N.W. kg", "G.W. kg"])
    headers.extend(["Unit Price", "Amount"])
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    for col, header in enumerate(headers):
        _set_cell_text(table.cell(0, col), header, True)
    for index, item in enumerate(data["items"], 1):
        row = table.add_row().cells
        values: list[Any] = [index, item.get("sku", ""), item["description"], item.get("specification", ""), item.get("unit", "pcs"), item["quantity"]]
        if include_weights:
            values.extend([item.get("net_weight_kg", ""), item.get("gross_weight_kg", "")])
        values.extend([fmt_money(decimal(item["unit_price"], "unit_price")), fmt_money(item_amount(item))])
        for col, value in enumerate(values):
            _set_cell_text(row[col], value)


def _add_totals(doc: Any, data: dict[str, Any]) -> None:
    values = totals(data)
    currency = text(data["currency"]).upper()
    rows = [("Subtotal", f"{currency} {fmt_money(values['subtotal'])}")]
    if values["discount"]:
        rows.append(("Discount", f"-{currency} {fmt_money(values['discount'])}"))
    if values["freight"]:
        rows.append(("Freight", f"{currency} {fmt_money(values['freight'])}"))
    if values["insurance"]:
        rows.append(("Insurance", f"{currency} {fmt_money(values['insurance'])}"))
    rows.extend([
        ("TOTAL", f"{currency} {fmt_money(values['total'])}"),
        ("Amount in words", amount_in_words(values["total"], currency)),
    ])
    _add_key_value_table(doc, rows, columns=1)


def _add_signatures(doc: Any, seller_label: str = "For the Seller", buyer_label: str = "For the Buyer") -> None:
    doc.add_paragraph()
    table = doc.add_table(rows=2, cols=2)
    _set_cell_text(table.cell(0, 0), seller_label, True)
    _set_cell_text(table.cell(0, 1), buyer_label, True)
    _set_cell_text(table.cell(1, 0), "Authorized signature / company stamp:\n\n____________________________")
    _set_cell_text(table.cell(1, 1), "Authorized signature / company stamp:\n\n____________________________")


def create_invoice_doc(kind: str, data: dict[str, Any], output: Path) -> None:
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    labels = {"pi": "PROFORMA INVOICE", "invoice": "COMMERCIAL INVOICE"}
    doc, title = _setup_doc()
    run = title.add_run(labels[kind])
    run.bold = True
    run.font.name = "Arial"
    run.font.size = _docx_pt(18)

    _add_key_value_table(doc, [("Document No.", data["document_no"]), ("Date", display_date(data)), ("Currency", data["currency"]), ("PO No.", data.get("po_no"))])
    _add_entity_table(doc, data["seller"], data["buyer"])

    if kind == "invoice":
        shipping = data.get("shipping", {})
        _add_key_value_table(doc, [
            ("Port of Loading", shipping.get("port_of_loading")),
            ("Port of Discharge", shipping.get("port_of_discharge")),
            ("Vessel & Voyage", shipping.get("vessel_voyage")),
            ("B/L No.", shipping.get("bl_no")),
            ("Shipped on", shipping.get("shipped_on")),
            ("Notify Party", data.get("notify_party", {}).get("name") if isinstance(data.get("notify_party"), dict) else data.get("notify_party")),
        ])

    _add_items_table(doc, data, include_weights=(kind == "invoice"))
    _add_totals(doc, data)
    trade = data.get("trade", {})
    _add_key_value_table(doc, [
        ("Incoterm", f"{trade.get('incoterm', '')} {trade.get('place', '')}".strip()),
        ("Payment", trade.get("payment")),
        ("Lead time", trade.get("lead_time")),
        ("Validity", data.get("valid_until")),
        ("Notes", data.get("notes")),
    ], columns=1)
    if kind == "pi" and isinstance(data["seller"].get("bank"), dict):
        bank = data["seller"]["bank"]
        _add_key_value_table(doc, [
            ("Beneficiary", bank.get("beneficiary")),
            ("Bank", bank.get("bank_name")),
            ("Account", bank.get("account_no")),
            ("SWIFT", bank.get("swift")),
            ("Bank address", bank.get("address")),
        ], columns=1)
    _add_signatures(doc, "For the Seller", "Accepted by the Buyer")
    doc.save(output)


def create_contract(data: dict[str, Any], output: Path) -> None:
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    doc, title = _setup_doc()
    run = title.add_run("SALES CONTRACT")
    run.bold = True
    run.font.name = "Arial"
    run.font.size = _docx_pt(18)
    _add_key_value_table(doc, [("Contract No.", data["document_no"]), ("Date", display_date(data)), ("Place", data.get("contract_place"))])
    _add_entity_table(doc, data["seller"], data["buyer"])
    trade = data.get("trade", {})
    shipping = data.get("shipping", {})
    values = totals(data)
    currency = text(data["currency"]).upper()

    articles = [
        ("1. GOODS", "The Seller agrees to sell and the Buyer agrees to purchase the goods listed below."),
        ("2. PRICE AND CONTRACT VALUE", f"Total contract value: {currency} {fmt_money(values['total'])} ({amount_in_words(values['total'], currency)})."),
        ("3. ORIGIN AND MARKS", f"Country of origin: {text(data.get('country_of_origin'), 'China')}. Shipping marks: {text(shipping.get('marks'), 'N/M')}."),
        ("4. DELIVERY TERM", f"{text(trade.get('incoterm'))} {text(trade.get('place'))}, Incoterms 2020."),
        ("5. PAYMENT", text(trade.get("payment"))),
        ("6. SHIPMENT", f"Latest shipment: {text(shipping.get('latest_shipment'), text(trade.get('lead_time'), 'As agreed'))}. Partial shipment: {text(shipping.get('partial_shipment'), 'Allowed')}. Transshipment: {text(shipping.get('transshipment'), 'Allowed')}."),
        ("7. DOCUMENTS", text(data.get("documents"), "Commercial invoice, packing list, transport document, and certificate of origin where required.")),
        ("8. INSPECTION", text(data.get("inspection"), "Final inspection shall be performed before shipment. Claims must include supporting evidence.")),
        ("9. FORCE MAJEURE", "Neither party is liable for delay caused by events beyond reasonable control, provided prompt written notice and reasonable mitigation."),
        ("10. DISPUTE RESOLUTION", text(data.get("dispute_resolution"), "Disputes shall first be resolved by friendly negotiation; failing that, they shall be submitted to the agreed arbitration institution.")),
        ("11. MISCELLANEOUS", text(data.get("notes"), "This contract becomes effective when signed by authorized representatives of both parties.")),
    ]
    for heading, body in articles:
        paragraph = doc.add_paragraph()
        run = paragraph.add_run(heading)
        run.bold = True
        run.font.size = _docx_pt(10)
        body_p = doc.add_paragraph(body)
        body_p.paragraph_format.space_after = _docx_pt(4)
        if heading.startswith("1."):
            _add_items_table(doc, data)
    _add_signatures(doc)
    doc.save(output)


def _xlsx_header(ws: Any, title: str, data: dict[str, Any], last_col: int) -> int:
    from openpyxl.styles import Alignment, Font, PatternFill

    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=last_col)
    cell = ws.cell(1, 1, title)
    cell.font = Font(name="Arial", size=18, bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor="1F4E78")
    cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 28
    ws.cell(2, 1, "Document No.").font = Font(bold=True)
    ws.cell(2, 2, data["document_no"])
    ws.cell(2, last_col - 1, "Date").font = Font(bold=True)
    ws.cell(2, last_col, display_date(data))
    ws.cell(3, 1, "Seller").font = Font(bold=True)
    ws.cell(3, 2, " | ".join(entity_lines(data["seller"])))
    ws.merge_cells(start_row=3, start_column=2, end_row=3, end_column=last_col)
    ws.cell(4, 1, "Buyer").font = Font(bold=True)
    ws.cell(4, 2, " | ".join(entity_lines(data["buyer"])))
    ws.merge_cells(start_row=4, start_column=2, end_row=4, end_column=last_col)
    return 6


def _style_xlsx_table(ws: Any, header_row: int, end_row: int, end_col: int) -> None:
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

    thin = Side(style="thin", color="A6A6A6")
    for cell in ws[header_row]:
        if cell.column <= end_col:
            cell.font = Font(name="Arial", bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="4472C4")
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    for row in ws.iter_rows(min_row=header_row, max_row=end_row, min_col=1, max_col=end_col):
        for cell in row:
            cell.border = Border(left=thin, right=thin, top=thin, bottom=thin)
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.font = cell.font.copy(name="Arial", size=9)


def create_quotation(data: dict[str, Any], output: Path) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Font

    wb = Workbook()
    ws = wb.active
    ws.title = "Quotation"
    row = _xlsx_header(ws, "QUOTATION", data, 9)
    headers = ["#", "SKU", "Description", "Specification", "Unit", "Quantity", "Unit Price", "Currency", "Amount"]
    for col, value in enumerate(headers, 1):
        ws.cell(row, col, value)
    for index, item in enumerate(data["items"], 1):
        current = row + index
        values = [index, item.get("sku", ""), item["description"], item.get("specification", ""), item.get("unit", "pcs"), float(decimal(item["quantity"], "quantity")), float(decimal(item["unit_price"], "unit_price")), text(data["currency"]).upper(), float(item_amount(item))]
        for col, value in enumerate(values, 1):
            ws.cell(current, col, value)
        ws.cell(current, 7).number_format = "#,##0.00"
        ws.cell(current, 9).number_format = "#,##0.00"
    total_row = row + len(data["items"]) + 1
    ws.cell(total_row, 8, "TOTAL").font = Font(bold=True)
    ws.cell(total_row, 9, float(totals(data)["total"]))
    ws.cell(total_row, 9).number_format = "#,##0.00"
    trade = data.get("trade", {})
    details = [
        ("Incoterm", f"{trade.get('incoterm', '')} {trade.get('place', '')}".strip()),
        ("Payment", trade.get("payment")),
        ("Lead time", trade.get("lead_time")),
        ("Valid until", data.get("valid_until")),
        ("Notes", data.get("notes")),
    ]
    cursor = total_row + 2
    for label, value in details:
        if text(value):
            ws.cell(cursor, 1, label).font = Font(bold=True)
            ws.cell(cursor, 2, text(value))
            ws.merge_cells(start_row=cursor, start_column=2, end_row=cursor, end_column=9)
            cursor += 1
    _style_xlsx_table(ws, row, total_row, 9)
    widths = [6, 16, 34, 24, 10, 12, 14, 10, 16]
    for index, width in enumerate(widths, 1):
        ws.column_dimensions[chr(64 + index)].width = width
    ws.freeze_panes = f"A{row + 1}"
    wb.save(output)


def create_packing_list(data: dict[str, Any], output: Path) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Font

    wb = Workbook()
    ws = wb.active
    ws.title = "Packing List"
    row = _xlsx_header(ws, "PACKING LIST", data, 11)
    headers = ["#", "Carton / Pallet", "SKU", "Description", "Qty", "Unit", "Packages", "N.W. kg", "G.W. kg", "Dimensions cm", "CBM"]
    for col, value in enumerate(headers, 1):
        ws.cell(row, col, value)
    source_rows = data.get("packing") if isinstance(data.get("packing"), list) and data["packing"] else data["items"]
    total_qty = Decimal("0")
    total_packages = Decimal("0")
    total_nw = Decimal("0")
    total_gw = Decimal("0")
    total_cbm = Decimal("0")
    for index, item in enumerate(source_rows, 1):
        qty = decimal(item.get("quantity", 0), "quantity")
        packages = decimal(item.get("packages", 0), "packages")
        nw = decimal(item.get("net_weight_kg", 0), "net_weight_kg")
        gw = decimal(item.get("gross_weight_kg", 0), "gross_weight_kg")
        cbm = decimal(item.get("cbm", 0), "cbm")
        total_qty += qty
        total_packages += packages
        total_nw += nw
        total_gw += gw
        total_cbm += cbm
        values = [index, item.get("carton_no", item.get("pallet_no", "")), item.get("sku", ""), item["description"], float(qty), item.get("unit", "pcs"), float(packages), float(nw), float(gw), item.get("dimensions_cm", ""), float(cbm)]
        for col, value in enumerate(values, 1):
            ws.cell(row + index, col, value)
    total_row = row + len(source_rows) + 1
    ws.cell(total_row, 4, "TOTAL").font = Font(bold=True)
    for col, value in ((5, total_qty), (7, total_packages), (8, total_nw), (9, total_gw), (11, total_cbm)):
        ws.cell(total_row, col, float(value))
        ws.cell(total_row, col).number_format = "#,##0.000"
    shipping = data.get("shipping", {})
    cursor = total_row + 2
    for label, value in (("Related Invoice", data.get("invoice_no")), ("Shipping Marks", shipping.get("marks")), ("Notes", data.get("notes"))):
        if text(value):
            ws.cell(cursor, 1, label).font = Font(bold=True)
            ws.cell(cursor, 2, text(value))
            ws.merge_cells(start_row=cursor, start_column=2, end_row=cursor, end_column=11)
            cursor += 1
    _style_xlsx_table(ws, row, total_row, 11)
    widths = [6, 18, 16, 34, 10, 9, 10, 12, 12, 20, 12]
    for index, width in enumerate(widths, 1):
        ws.column_dimensions[chr(64 + index)].width = width
    ws.freeze_panes = f"A{row + 1}"
    wb.save(output)


def run(kind: str, description: str) -> int:
    parser = parser_for(kind, description)
    args = parser.parse_args()
    try:
        data, output = load_input(args, kind)
        if kind == "quotation":
            create_quotation(data, output)
        elif kind == "packing-list":
            create_packing_list(data, output)
        elif kind in {"pi", "invoice"}:
            create_invoice_doc(kind, data, output)
        elif kind == "contract":
            create_contract(data, output)
        else:
            raise InputError(f"unsupported document type: {kind}")
    except InputError as exc:
        parser.error(str(exc))
    except ImportError as exc:
        parser.error(f"missing dependency: {exc}. Install python-docx and openpyxl")
    print(json.dumps({"status": "ok", "type": kind, "output": str(output)}, ensure_ascii=False))
    return 0
