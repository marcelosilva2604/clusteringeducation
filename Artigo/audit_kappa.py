"""
Compute inter-rater agreement (Cohen's kappa) from the filled annotation template.

Input: inter_rater_annotation_template.xlsx (columns D marcelo, E fernando, G ai_script)
Output:
  - audit_kappa.md            human-readable report
  - audit_kappa_details.csv   per-row agreement detail

Reports:
  1. Dataset overview
  2. Exact-match agreement (all categories together as a single label string)
  3. Cohen's kappa — exact-match label treatment
  4. Binary per-category kappa (multi-label) — one kappa per category; macro average
  5. Disagreement breakdown (rows where Marcelo != Fernando)
"""

import pandas as pd
import numpy as np
from pathlib import Path
from openpyxl import load_workbook
from sklearn.metrics import cohen_kappa_score

INPUT_PATH = Path("inter_rater_annotation_template.xlsx")
OUT_MD = Path("audit_kappa.md")
OUT_CSV = Path("audit_kappa_details.csv")

CATEGORY_BY_NUM = {
    1: "Technique/Management", 2: "Complications", 3: "Legislation/Work",
    4: "Mother/Family Education", 5: "Benefits of Breastfeeding",
    6: "Milk Production/Composition", 7: "Weaning", 8: "Support Network",
    9: "Myths/Misinformation", 10: "Expression/Storage", 11: "Pediatrician Role",
    12: "Mental Health", 13: "Tongue-tie", 14: "Preterm/NICU",
    15: "Nipple Confusion/Bottles", 16: "Allergy/CMPA",
}
NUM_CATS = len(CATEGORY_BY_NUM)


def parse_cats(value) -> tuple[str, set[int]]:
    """Return ('VALID', {nums}) or ('INVALID', set()) or ('EMPTY', set()).

    Handles Excel locale quirk where '2,6' may be stored as float 2.6.
    Floats are rendered without trailing zeros and split on the decimal point.
    """
    if value is None:
        return "EMPTY", set()

    if isinstance(value, (int, float)):
        if isinstance(value, float):
            # 2.6 -> "2.6" -> ["2", "6"] ; 1.16 -> "1.16" -> ["1", "16"]
            s = f"{value:g}".replace(",", ".")
            tokens = s.split(".")
        else:
            tokens = [str(int(value))]
    else:
        s = str(value).strip()
        if s == "":
            return "EMPTY", set()
        if s.upper() == "INVALID":
            return "INVALID", set()
        tokens = [t.strip() for t in s.replace(";", ",").replace(".", ",").split(",")]

    nums = set()
    for tok in tokens:
        if not tok:
            continue
        try:
            n = int(tok)
        except ValueError:
            raise ValueError(f"Could not parse category token {tok!r} in value {value!r}")
        if not (1 <= n <= NUM_CATS):
            raise ValueError(f"Category number out of range: {n} in value {value!r}")
        nums.add(n)
    return "VALID", nums


def canonical(status: str, nums: set[int]) -> str:
    if status == "INVALID":
        return "INVALID"
    if status == "EMPTY":
        return ""
    return ",".join(str(n) for n in sorted(nums))


# ----- Load -----
wb = load_workbook(INPUT_PATH, data_only=False)
ws = wb["annotations"]

rows = []
for r in range(2, ws.max_row + 1):
    pid = ws.cell(row=r, column=1).value
    cluster = ws.cell(row=r, column=2).value
    response = ws.cell(row=r, column=3).value
    m_raw = ws.cell(row=r, column=4).value
    f_raw = ws.cell(row=r, column=5).value
    g_raw = ws.cell(row=r, column=7).value

    m_status, m_nums = parse_cats(m_raw)
    f_status, f_nums = parse_cats(f_raw)
    g_status, g_nums = parse_cats(g_raw)

    rows.append({
        "id": pid,
        "cluster": cluster,
        "response": str(response or "").strip(),
        "m_raw": m_raw, "m_status": m_status, "m_nums": m_nums, "m_canon": canonical(m_status, m_nums),
        "f_raw": f_raw, "f_status": f_status, "f_nums": f_nums, "f_canon": canonical(f_status, f_nums),
        "g_raw": g_raw, "g_status": g_status, "g_nums": g_nums, "g_canon": canonical(g_status, g_nums),
    })

df = pd.DataFrame(rows)
assert len(df) == 200

# ----- Filter out rows where either rater is EMPTY (incomplete fills) -----
complete = df[(df["m_status"] != "EMPTY") & (df["f_status"] != "EMPTY")].copy()
n_complete = len(complete)
n_either_invalid = ((complete["m_status"] == "INVALID") | (complete["f_status"] == "INVALID")).sum()
n_both_valid = (
    (complete["m_status"] == "VALID") & (complete["f_status"] == "VALID")
).sum()

# ----- Exact-match metrics (treat canonical string as single label) -----
def kappa_exact(a: pd.Series, b: pd.Series) -> tuple[float, float]:
    agree = (a == b).mean()
    kappa = cohen_kappa_score(a, b)
    return agree, kappa


agree_mf, kappa_mf = kappa_exact(complete["m_canon"], complete["f_canon"])
agree_mg, kappa_mg = kappa_exact(complete["m_canon"], complete["g_canon"])
agree_fg, kappa_fg = kappa_exact(complete["f_canon"], complete["g_canon"])


# ----- Binary per-category kappa (multi-label) -----
def per_cat_kappa(df_valid: pd.DataFrame, col_a: str, col_b: str) -> pd.DataFrame:
    records = []
    for num, name in CATEGORY_BY_NUM.items():
        a = df_valid[col_a].apply(lambda s: int(num in s))
        b = df_valid[col_b].apply(lambda s: int(num in s))
        if a.sum() == 0 and b.sum() == 0:
            records.append({"num": num, "category": name, "a_count": 0, "b_count": 0,
                            "agree": 1.0, "kappa": np.nan})
            continue
        agree = (a == b).mean()
        try:
            k = cohen_kappa_score(a, b)
        except Exception:
            k = np.nan
        records.append({"num": num, "category": name,
                        "a_count": int(a.sum()), "b_count": int(b.sum()),
                        "agree": round(float(agree), 4), "kappa": round(float(k), 4)})
    return pd.DataFrame(records)


valid_mf = complete[(complete["m_status"] == "VALID") & (complete["f_status"] == "VALID")]
valid_mg = complete[(complete["m_status"] == "VALID") & (complete["g_status"] == "VALID")]

per_cat_mf = per_cat_kappa(valid_mf, "m_nums", "f_nums")
per_cat_mg = per_cat_kappa(valid_mg, "m_nums", "g_nums")

macro_kappa_mf = per_cat_mf["kappa"].dropna().mean()
macro_kappa_mg = per_cat_mg["kappa"].dropna().mean()


# ----- Disagreement breakdown -----
disagree = complete[complete["m_canon"] != complete["f_canon"]].copy()
disagree_rows = disagree[["id", "cluster", "response", "m_canon", "f_canon", "g_canon"]].copy()
disagree_rows.to_csv(OUT_CSV, index=False)


# ----- Write report -----
lines = []
lines.append("# Cohen's kappa audit — Inter-rater annotation (BFM-2026-0036)\n")
lines.append(f"**Input:** `{INPUT_PATH.name}`  ")
lines.append("**Raters:** Marcelo (M.C.S.) and Fernando (F.C.S.), independent manual classification.  ")
lines.append("**Reference:** AI script classification from `anexo_temas_classificados.csv` (repo).\n")
lines.append("---\n")

lines.append("## 1. Dataset overview\n")
lines.append(f"- Total rows: **{len(df)}**")
lines.append(f"- Marcelo filled: **{(df['m_status'] != 'EMPTY').sum()}**")
lines.append(f"- Fernando filled: **{(df['f_status'] != 'EMPTY').sum()}**")
lines.append(f"- Rows with both raters complete: **{n_complete}**")
lines.append(f"- Rows where either rater marked INVALID: **{int(n_either_invalid)}**")
lines.append(f"- Rows where both raters marked a category (VALID): **{int(n_both_valid)}**")
lines.append("")

lines.append("## 2. Exact-match agreement (treating the full label set as a single class)\n")
lines.append("This treats e.g. '1,3' as a distinct label from '3' or '1,4'. Strict definition.\n")
lines.append("| Comparison | Agreement rate | Cohen's kappa |")
lines.append("|---|---|---|")
lines.append(f"| Marcelo vs Fernando | {agree_mf*100:.1f}% | **{kappa_mf:.4f}** |")
lines.append(f"| Marcelo vs AI script | {agree_mg*100:.1f}% | {kappa_mg:.4f} |")
lines.append(f"| Fernando vs AI script | {agree_fg*100:.1f}% | {kappa_fg:.4f} |")
lines.append("")

lines.append("## 3. Per-category binary kappa (Marcelo vs Fernando)\n")
lines.append("Each row is a separate binary agreement task: did the rater assign this category?\n")
lines.append("| # | Category | n (Marcelo) | n (Fernando) | Agreement | Kappa |")
lines.append("|---|---|---|---|---|---|")
for _, r in per_cat_mf.iterrows():
    k = r["kappa"]
    k_str = "—" if pd.isna(k) else f"{k:.4f}"
    lines.append(f"| {int(r['num'])} | {r['category']} | {r['a_count']} | {r['b_count']} | {r['agree']*100:.1f}% | {k_str} |")
lines.append(f"\n**Macro-average kappa (Marcelo vs Fernando): {macro_kappa_mf:.4f}**")
lines.append("")

lines.append("## 4. Per-category binary kappa (Marcelo vs AI script)\n")
lines.append("| # | Category | n (Marcelo) | n (AI) | Agreement | Kappa |")
lines.append("|---|---|---|---|---|---|")
for _, r in per_cat_mg.iterrows():
    k = r["kappa"]
    k_str = "—" if pd.isna(k) else f"{k:.4f}"
    lines.append(f"| {int(r['num'])} | {r['category']} | {r['a_count']} | {r['b_count']} | {r['agree']*100:.1f}% | {k_str} |")
lines.append(f"\n**Macro-average kappa (Marcelo vs AI): {macro_kappa_mg:.4f}**")
lines.append("")

lines.append("## 5. Disagreements (Marcelo vs Fernando)\n")
lines.append(f"- Rows in disagreement: **{len(disagree)}** of {n_complete} ({len(disagree)/n_complete*100:.1f}%)")
lines.append(f"- Full list saved in `{OUT_CSV.name}`.\n")
if len(disagree) > 0:
    lines.append("First 20 disagreements:\n")
    lines.append("| id | cluster | response | marcelo | fernando | ai |")
    lines.append("|---|---|---|---|---|---|")
    for _, r in disagree.head(20).iterrows():
        resp = r["response"][:70].replace("\n", " ") + ("…" if len(r["response"]) > 70 else "")
        lines.append(f"| {r['id']} | {r['cluster']} | {resp} | {r['m_canon']} | {r['f_canon']} | {r['g_canon']} |")
    lines.append("")

lines.append("## 6. Summary for Methods §2.5.1\n")
lines.append("For reporting in the manuscript (inter-rater reliability sentence):")
lines.append("")
lines.append(f"- **Exact-match kappa (Marcelo vs Fernando): κ = {kappa_mf:.3f}** ({agree_mf*100:.1f}% agreement)")
lines.append(f"- **Macro-average binary kappa (Marcelo vs Fernando): κ = {macro_kappa_mf:.3f}**")
lines.append(f"- N = {n_complete} responses with both raters, of which {int(n_both_valid)} had category assignments (valid) and {int(n_either_invalid)} were classified as invalid by at least one rater.")
lines.append("")

OUT_MD.write_text("\n".join(lines), encoding="utf-8")

print(f"Report: {OUT_MD}")
print(f"Details: {OUT_CSV}")
print()
print(f"Exact-match kappa (M vs F): {kappa_mf:.4f} ({agree_mf*100:.1f}% agreement)")
print(f"Macro binary kappa (M vs F): {macro_kappa_mf:.4f}")
print(f"Exact-match kappa (M vs AI): {kappa_mg:.4f} ({agree_mg*100:.1f}%)")
print(f"Macro binary kappa (M vs AI): {macro_kappa_mg:.4f}")
print(f"Disagreements (M vs F): {len(disagree)}/{n_complete}")
