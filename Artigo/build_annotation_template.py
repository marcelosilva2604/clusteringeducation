"""
Build the inter-rater annotation template for the open-ended topics question.

Purpose: Create an Excel file where Marcelo and Fernando fill in their
independent classifications, enabling later computation of Cohen's kappa
against the existing classification in the repo
(5 - Temas Desejados por Cluster/anexo_temas_classificados.csv).

Format: each category has a fixed number (1..16) per manuscript Table 4.
Cells contain comma-separated numbers only (e.g., "1,3" or "7"), sorted
ascending. "INVALID" is reserved for the 13 responses excluded from analysis.

Columns:
  A id
  B cluster
  C response_pt              original Portuguese response
  D marcelo                  MANUAL fill
  E fernando                 MANUAL fill
  F consensus                MANUAL fill (after D and E)
  G ai_script                AUTO — from anexo_temas_classificados.csv
  H match_m_f                formula: 1 if D==E, else 0
  I match_m_ai               formula: 1 if D==G, else 0
  J notes                    free text
"""

import pandas as pd
import numpy as np
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

DATA_PATH = Path("4 - Caracterização dos Clusters/dados_com_clusters.xlsx")
CLASSIFIED_PATH = Path("5 - Temas Desejados por Cluster/anexo_temas_classificados.csv")
OUT_PATH = Path("inter_rater_annotation_template.xlsx")

# Canonical schema: 16 categories as in manuscript Table 4, numbered 1..16.
CATEGORY_BY_NUM = {
    1:  "Technique/Management",
    2:  "Complications",
    3:  "Legislation/Work",
    4:  "Mother/Family Education",
    5:  "Benefits of Breastfeeding",
    6:  "Milk Production/Composition",
    7:  "Weaning",
    8:  "Support Network",
    9:  "Myths/Misinformation",
    10: "Expression/Storage",
    11: "Pediatrician Role",
    12: "Mental Health",
    13: "Tongue-tie",
    14: "Preterm/NICU",
    15: "Nipple Confusion/Bottles",
    16: "Allergy/CMPA",
}

# Alias map: variants found in the classified CSV -> canonical name.
# "Benefits of BF" in the CSV maps to "Benefits of Breastfeeding" (manuscript).
ALIASES = {
    "benefits of bf": "Benefits of Breastfeeding",
    "benefits of breastfeeding": "Benefits of Breastfeeding",
}
NAME_TO_NUM = {v.lower(): k for k, v in CATEGORY_BY_NUM.items()}


def categories_to_numbers(cat_string: str) -> str:
    """Convert 'Cat1; Cat2' -> '1,3' (sorted, deduplicated)."""
    if pd.isna(cat_string) or not str(cat_string).strip():
        return ""
    nums = set()
    for part in str(cat_string).split(";"):
        name = part.strip().lower()
        name = ALIASES.get(name, name)
        num = NAME_TO_NUM.get(name.lower())
        if num is None:
            # Also try canonical name lookup
            for k, v in CATEGORY_BY_NUM.items():
                if v.lower() == name.lower():
                    num = k
                    break
        if num is not None:
            nums.add(num)
        else:
            raise ValueError(f"Unrecognized category: {part!r}")
    return ",".join(str(n) for n in sorted(nums))


# Load source data (all 200 responders) and existing classification (187 valid)
df = pd.read_excel(DATA_PATH)
col_topics = [c for c in df.columns if "tema(s) que desejaria" in c][0]


def is_blank(x):
    if pd.isna(x):
        return True
    s = str(x).strip()
    return s == "" or s.lower() in {"nan", "none"}


responders = df[~df[col_topics].apply(is_blank)].copy()
assert len(responders) == 200, f"Expected 200 responders, got {len(responders)}"
responders = responders.sort_values(["Cluster", "id"]).reset_index(drop=True)

classified = pd.read_csv(CLASSIFIED_PATH)
assert len(classified) == 187, f"Expected 187 classified rows, got {len(classified)}"

# Build lookup: id -> categories string (numbers)
classified["ai_nums"] = classified["Category_English"].apply(categories_to_numbers)
id_to_ai = dict(zip(classified["ID"], classified["ai_nums"]))

# IDs of the 13 invalid responses (in responders but not in classified)
invalid_ids = set(responders["id"]) - set(classified["ID"])
print(f"Invalid IDs (excluded from analysis, n={len(invalid_ids)}): {sorted(invalid_ids)}")


# ----- Build workbook -----
wb = Workbook()
wb.remove(wb.active)

# Sheet: instructions
instructions = wb.create_sheet("instructions")
instr_lines = [
    ("Inter-rater annotation template — Clustering Education (BFM-2026-0036)", True, 14),
    ("", False, 11),
    ("Purpose", True, 12),
    ("Transcribe the independent manual classification done by Marcelo (M.C.S.) and", False, 11),
    ("Fernando (F.C.S.) for each open-ended response. Inter-rater agreement (Cohen's", False, 11),
    ("kappa) will be computed after the sheet is filled.", False, 11),
    ("", False, 11),
    ("How to fill", True, 12),
    ("1. Go to the 'annotations' sheet.", False, 11),
    ("2. Columns A–C are pre-filled: id, cluster, original Portuguese response.", False, 11),
    ("3. Fill column D (marcelo) and column E (fernando) with category NUMBERS", False, 11),
    ("   separated by commas, sorted ascending. Examples:", False, 11),
    ("     '1'          — one category", False, 11),
    ("     '1,3'        — two categories", False, 11),
    ("     '2,7,15'     — three categories", False, 11),
    ("     'INVALID'    — non-informative response (13 such responses exist)", False, 11),
    ("4. Use ONLY the numbers from the 'categories' sheet (1..16).", False, 11),
    ("", False, 11),
    ("Automatic columns", True, 12),
    ("- Column G (ai_script): from anexo_temas_classificados.csv, already in the repo,", False, 11),
    ("  mapped to the 1..16 numbering.", False, 11),
    ("- Column H (match_m_f): 1 if Marcelo and Fernando agree exactly, else 0.", False, 11),
    ("- Column I (match_m_ai): 1 if Marcelo matches the AI script output, else 0.", False, 11),
    ("", False, 11),
    ("After filling", True, 12),
    ("Run audit_kappa.py to compute Cohen's kappa with a per-category agreement report.", False, 11),
    ("", False, 11),
    ("Color coding", True, 12),
    ("  Yellow  — manual fill required", False, 11),
    ("  Green   — pre-populated from repo", False, 11),
    ("  Blue    — automatic formula", False, 11),
]
for row_idx, (text, bold, size) in enumerate(instr_lines, start=1):
    cell = instructions.cell(row=row_idx, column=1, value=text)
    cell.font = Font(bold=bold, size=size)
instructions.column_dimensions["A"].width = 100

# Sheet: categories
cats_sheet = wb.create_sheet("categories")
cats_sheet.cell(row=1, column=1, value="Number").font = Font(bold=True, color="FFFFFF")
cats_sheet.cell(row=1, column=2, value="Category").font = Font(bold=True, color="FFFFFF")
for col in [1, 2]:
    cats_sheet.cell(row=1, column=col).fill = PatternFill("solid", fgColor="4472C4")
    cats_sheet.cell(row=1, column=col).alignment = Alignment(horizontal="center")
for num, cat in CATEGORY_BY_NUM.items():
    cats_sheet.cell(row=num + 1, column=1, value=num).alignment = Alignment(horizontal="center")
    cats_sheet.cell(row=num + 1, column=2, value=cat)
cats_sheet.column_dimensions["A"].width = 10
cats_sheet.column_dimensions["B"].width = 38
cats_sheet.freeze_panes = "A2"

# Sheet: annotations
ws = wb.create_sheet("annotations")
header_font = Font(bold=True, color="FFFFFF", size=11)
header_fill = PatternFill("solid", fgColor="4472C4")
manual_fill = PatternFill("solid", fgColor="FFF2CC")
auto_fill = PatternFill("solid", fgColor="E2EFDA")
formula_fill = PatternFill("solid", fgColor="DDEBF7")
invalid_fill = PatternFill("solid", fgColor="FCE4D6")
header_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
cell_align_text = Alignment(vertical="top", wrap_text=True)
cell_align_center = Alignment(horizontal="center", vertical="center")
thin = Side(border_style="thin", color="808080")
border = Border(left=thin, right=thin, top=thin, bottom=thin)

headers = [
    "id", "cluster", "response_pt",
    "marcelo  (fill — e.g. 1,3)",
    "fernando  (fill — e.g. 1,3)",
    "consensus  (fill — final)",
    "ai_script  (auto)",
    "match_m_f", "match_m_ai", "notes",
]
for col_idx, label in enumerate(headers, start=1):
    cell = ws.cell(row=1, column=col_idx, value=label)
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = header_align
    cell.border = border

for row_idx, (_, row) in enumerate(responders.iterrows(), start=2):
    pid = row["id"]
    is_invalid = pid in invalid_ids
    ai_value = "INVALID" if is_invalid else id_to_ai.get(pid, "")

    ws.cell(row=row_idx, column=1, value=pid).alignment = cell_align_center
    ws.cell(row=row_idx, column=2, value=int(row["Cluster"])).alignment = cell_align_center
    ws.cell(row=row_idx, column=3, value=str(row[col_topics]).strip()).alignment = cell_align_text
    ws.cell(row=row_idx, column=4, value="").fill = manual_fill
    ws.cell(row=row_idx, column=5, value="").fill = manual_fill
    ws.cell(row=row_idx, column=6, value="").fill = manual_fill
    ws.cell(row=row_idx, column=7, value=ai_value).fill = invalid_fill if is_invalid else auto_fill

    ws.cell(
        row=row_idx, column=8,
        value=f'=IF(OR(D{row_idx}="",E{row_idx}=""),"",IF(D{row_idx}=E{row_idx},1,0))',
    ).fill = formula_fill
    ws.cell(
        row=row_idx, column=9,
        value=f'=IF(OR(D{row_idx}="",G{row_idx}=""),"",IF(D{row_idx}=G{row_idx},1,0))',
    ).fill = formula_fill
    ws.cell(row=row_idx, column=10, value="")

    for col_idx in range(1, 11):
        c = ws.cell(row=row_idx, column=col_idx)
        c.border = border
        if col_idx == 3:
            c.alignment = cell_align_text
        elif col_idx in (4, 5, 6, 7, 8, 9):
            c.alignment = cell_align_center

widths = {"A": 10, "B": 9, "C": 55, "D": 18, "E": 18, "F": 18, "G": 18, "H": 10, "I": 10, "J": 22}
for col_letter, w in widths.items():
    ws.column_dimensions[col_letter].width = w

ws.freeze_panes = "D2"
for row_idx in range(2, len(responders) + 2):
    ws.row_dimensions[row_idx].height = 42

# Sheet: summary
summary = wb.create_sheet("summary")
summary.cell(row=1, column=1, value="Summary").font = Font(bold=True, size=14)
summary_rows = [
    ("Total responders (open-ended)", len(responders)),
    ("Valid responses (classified in repo)", 187),
    ("Invalid responses (excluded from analysis)", len(invalid_ids)),
    ("Total non-responders (to open-ended)", 90),
    ("Total participants", 290),
    ("", ""),
    ("Responders by cluster", ""),
    ("  Cluster 1", int((responders["Cluster"] == 1).sum())),
    ("  Cluster 2", int((responders["Cluster"] == 2).sum())),
    ("  Cluster 3", int((responders["Cluster"] == 3).sum())),
    ("", ""),
    ("Agreement (after manual fill)", ""),
    ("  Agreement rate Marcelo vs Fernando",
     f'=IFERROR(AVERAGE(annotations!H2:H{len(responders)+1}),"pending")'),
    ("  Agreement rate Marcelo vs AI script",
     f'=IFERROR(AVERAGE(annotations!I2:I{len(responders)+1}),"pending")'),
    ("", ""),
    ("Cohen's kappa is computed by audit_kappa.py after the sheet is filled.", ""),
]
for row_idx, (label, value) in enumerate(summary_rows, start=3):
    summary.cell(row=row_idx, column=1, value=label).font = Font(bold=(isinstance(value, str) and value == ""))
    summary.cell(row=row_idx, column=2, value=value)
summary.column_dimensions["A"].width = 48
summary.column_dimensions["B"].width = 22

wb.active = wb.sheetnames.index("annotations")
wb.save(OUT_PATH)

print(f"\nTemplate created: {OUT_PATH}")
print(f"  Rows: {len(responders)}")
print(f"  AI classifications sourced from: {CLASSIFIED_PATH}")
print(f"  187 rows have AI categories; {len(invalid_ids)} rows marked INVALID.")
