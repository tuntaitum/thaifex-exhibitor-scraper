"""
clean_categories.py
-------------------
Post-processing script for the THAIFEX–Anuga Asia 2026 exhibitor CSV
produced by scraper.js.

Usage:
    python clean_categories.py thaifex_exhibitors_2026.csv

Output:
    thaifex_exhibitors_2026_final.xlsx  (same folder as input file)

Requirements:
    pip install pandas openpyxl
"""

import sys
import os
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation


# ── Constants ──────────────────────────────────────────────────────────────────

CONTINENT_KEYS = {"AFRICA", "AMERICA", "EUROPE", "OCEANIA", "ASIA"}

FOOD_TECH_KEYS = {"Food Technology", "Food Technology."}

L1_KEYS = {
    "Sweets & Confectionery", "Fine Food", "Drinks", "Frozen Food",
    "Fruits & Vegetables", "Seafood", "Meat", "Bread & Bakery", "Rice",
    "Associations, Organisations, Trade Press. Services, IT",
    "Associations and organisations", "Services, IT", "Trade press",
    "Ready-meals and Soup Products", "Raw Materials, Reagents and Additives",
}

# Columns that get dropdown validation in the Excel output
STRICT_SINGLE_COLS = ["country", "hall", "segment", "trade_show", "continents"]
MULTI_SELECT_COLS  = [
    "distribution_channels", "trend_topics", "target_countries",
    "product_categories_l1", "food_technology",
]

COL_ORDER = [
    "name", "country", "booth", "hall", "segment", "trade_show",
    "distribution_channels", "trend_topics",
    "continents", "target_countries",
    "product_categories_l1", "product_categories_l2", "food_technology",
    "description", "website", "instagram", "linkedin", "facebook", "id_object",
]

COL_WIDTHS = {
    "name": 35, "country": 20, "booth": 10, "hall": 8,
    "segment": 18, "trade_show": 18, "distribution_channels": 40,
    "trend_topics": 30, "continents": 30, "target_countries": 40,
    "product_categories_l1": 40, "product_categories_l2": 60,
    "food_technology": 40, "description": 60, "website": 30,
    "instagram": 25, "linkedin": 25, "facebook": 25, "id_object": 22,
}


# ── Helpers ────────────────────────────────────────────────────────────────────

def fix_encoding(s):
    """Fix garbled UTF-8 characters that appear in the raw API output."""
    if not isinstance(s, str):
        return s
    return (
        s.replace("√©", "é")
         .replace("√¢", "â")
         .replace("√´", "ô")
         .replace("√®", "è")
         .replace("√à", "à")
         .replace("√ü", "ü")
         .replace("√ñ", "ñ")
         .replace("√ç", "ç")
         .replace("Ros√© wines", "Rosé wines")
         .replace("P√¢t√©s", "Pâtés")
         .replace("Fruit pur√©e", "Fruit purée")
    )


def dedupe(lst):
    """Remove duplicates from a list while preserving order."""
    seen = set()
    return [x for x in lst if not (x in seen or seen.add(x))]


def parse_all_categories(val):
    """
    Parse the pipe-separated all_categories string into five structured buckets:
        continents, target_countries, food_technology,
        product_categories_l1, product_categories_l2
    """
    result = {
        "continents": [],
        "target_countries": [],
        "food_technology": [],
        "product_categories_l1": [],
        "product_categories_l2": [],
    }

    if not isinstance(val, str) or not val.strip():
        return result

    for part in val.split(" | "):
        if ":" not in part:
            continue
        key, values_str = part.split(":", 1)
        key = key.strip()
        values = [v.strip() for v in values_str.split(",") if v.strip()]

        if key in CONTINENT_KEYS:
            result["continents"].append(key)
            result["target_countries"].extend(values)

        elif key in FOOD_TECH_KEYS:
            result["food_technology"].extend(values)

        elif key in L1_KEYS:
            result["product_categories_l1"].append(key)
            result["product_categories_l2"].extend(values)

        else:
            # Sub-group with its own sub-items — stored as "Parent > Child"
            for v in values:
                result["product_categories_l2"].append(f"{key} > {v}")

    for k in result:
        result[k] = dedupe(result[k])

    return result


def collect_unique_values(df, columns):
    """Collect sorted unique values from semicolon-separated columns."""
    unique = {}
    for col in columns:
        if col not in df.columns:
            continue
        vals = set()
        for cell in df[col].dropna():
            for item in str(cell).split(";"):
                item = item.strip()
                if item and item != "nan":
                    vals.add(item)
        unique[col] = sorted(vals)
    return unique


# ── Excel builder ──────────────────────────────────────────────────────────────

def build_excel(df, output_path):
    """Write df to a formatted Excel file with data validation dropdowns."""

    wb = Workbook()

    # ── Hidden Options sheet (dropdown source lists) ───────────────────────────
    opt_ws = wb.active
    opt_ws.title = "Options"

    all_dropdown_cols = STRICT_SINGLE_COLS + MULTI_SELECT_COLS
    unique_vals = collect_unique_values(df, all_dropdown_cols)

    named_ranges = {}
    for col_idx, col in enumerate(all_dropdown_cols, 1):
        if col not in unique_vals:
            continue
        vals = unique_vals[col]
        opt_ws.cell(1, col_idx, col).font = Font(bold=True, size=10, name="Arial")
        for row_idx, val in enumerate(vals, 2):
            opt_ws.cell(row_idx, col_idx, val)
        col_letter = get_column_letter(col_idx)
        named_ranges[col] = f"Options!${col_letter}$2:${col_letter}${len(vals) + 1}"
        opt_ws.column_dimensions[col_letter].width = 30

    opt_ws.sheet_state = "hidden"

    # ── Main Exhibitors sheet ──────────────────────────────────────────────────
    ws = wb.create_sheet("Exhibitors")

    HEADER_FILL  = PatternFill("solid", start_color="1F4E79")
    HEADER_FONT  = Font(bold=True, color="FFFFFF", size=10, name="Arial")
    ALT_FILL     = PatternFill("solid", start_color="EBF3FB")
    NORM_FILL    = PatternFill("solid", start_color="FFFFFF")
    BORDER_SIDE  = Side(style="thin", color="D0D0D0")
    CELL_BORDER  = Border(
        left=BORDER_SIDE, right=BORDER_SIDE,
        top=BORDER_SIDE,  bottom=BORDER_SIDE,
    )
    DATA_FONT    = Font(size=9, name="Arial")

    # Headers
    for c_idx, col in enumerate(COL_ORDER, 1):
        cell = ws.cell(1, c_idx, col.replace("_", " ").title())
        cell.font      = HEADER_FONT
        cell.fill      = HEADER_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border    = CELL_BORDER
        ws.column_dimensions[get_column_letter(c_idx)].width = COL_WIDTHS.get(col, 20)

    ws.row_dimensions[1].height = 30
    ws.freeze_panes = "A2"

    # Data rows
    WRAP_COLS = {"description", "product_categories_l2"}
    for r_idx, row in enumerate(df.itertuples(index=False), 2):
        fill = ALT_FILL if r_idx % 2 == 0 else NORM_FILL
        for c_idx, col in enumerate(COL_ORDER, 1):
            val = getattr(row, col)
            if pd.isna(val):
                val = ""
            cell = ws.cell(r_idx, c_idx, str(val) if val else "")
            cell.font      = DATA_FONT
            cell.fill      = fill
            cell.border    = CELL_BORDER
            cell.alignment = Alignment(
                vertical="top",
                wrap_text=(col in WRAP_COLS),
            )

    nrows = len(df) + 1  # includes header

    # Data validation dropdowns
    for col in STRICT_SINGLE_COLS + MULTI_SELECT_COLS:
        if col not in COL_ORDER or col not in named_ranges:
            continue
        c_idx      = COL_ORDER.index(col) + 1
        col_letter = get_column_letter(c_idx)
        cell_range = f"{col_letter}2:{col_letter}{nrows}"
        is_strict  = col in STRICT_SINGLE_COLS

        dv = DataValidation(
            type="list",
            formula1=named_ranges[col],
            allow_blank=True,
            showDropDown=False,
            showErrorMessage=is_strict,
            errorTitle="Invalid value" if is_strict else None,
            error="Please select a value from the dropdown list." if is_strict else None,
            showInputMessage=True,
            promptTitle=col.replace("_", " ").title(),
            prompt=(
                "Select from list"
                if is_strict
                else "Multiple values separated by ; — click dropdown to see options"
            ),
        )
        ws.add_data_validation(dv)
        dv.add(cell_range)

    # Auto-filter on all columns
    ws.auto_filter.ref = f"A1:{get_column_letter(len(COL_ORDER))}{nrows}"

    wb.save(output_path)


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    # Resolve input path
    if len(sys.argv) < 2:
        # Try default filename in current directory
        input_path = "thaifex_exhibitors_2026.csv"
        if not os.path.exists(input_path):
            print("Usage: python clean_categories.py <path_to_csv>")
            print("Example: python clean_categories.py thaifex_exhibitors_2026.csv")
            sys.exit(1)
    else:
        input_path = sys.argv[1]

    if not os.path.exists(input_path):
        print(f"Error: file not found — {input_path}")
        sys.exit(1)

    # Output path: current working directory
    output_path = os.path.join(os.getcwd(), "thaifex_exhibitors_2026_final.xlsx")

    print(f"Reading: {input_path}")
    df = pd.read_csv(input_path)
    print(f"  {len(df)} companies loaded")

    # Fix encoding issues in all string columns
    print("Fixing encoding...")
    for col in df.select_dtypes(include=["object", "str"]).columns:
        df[col] = df[col].apply(fix_encoding)

    # Parse all_categories into structured columns
    if "all_categories" in df.columns:
        print("Parsing all_categories...")
        parsed = df["all_categories"].apply(parse_all_categories)
        for col in ["continents", "target_countries", "food_technology",
                    "product_categories_l1", "product_categories_l2"]:
            df[col] = parsed.apply(lambda x: "; ".join(x[col]))
        df = df.drop(columns=["all_categories"])
    else:
        print("  Note: all_categories column not found — skipping parse step")
        # Ensure expected columns exist even if empty
        for col in ["continents", "target_countries", "food_technology",
                    "product_categories_l1", "product_categories_l2"]:
            if col not in df.columns:
                df[col] = ""

    # Reorder columns (keep any unexpected columns at the end)
    extra_cols = [c for c in df.columns if c not in COL_ORDER]
    final_cols = [c for c in COL_ORDER if c in df.columns] + extra_cols
    df = df[final_cols]

    # Build Excel
    print(f"Building Excel with {len(df)} rows and {len(final_cols)} columns...")
    build_excel(df, output_path)

    print(f"\nDone! Output saved to:\n  {output_path}")
    print("\nColumn summary:")
    for col in final_cols:
        non_empty = df[col].astype(str).str.strip().replace("", pd.NA).notna().sum()
        print(f"  {col:<30} {non_empty:>5} / {len(df)} non-empty")


if __name__ == "__main__":
    main()
