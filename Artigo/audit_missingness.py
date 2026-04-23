"""
Audit: Missingness quantification and MCAR check
Purpose: Address Reviewer 2 concern that missing data handling is descriptive but not methodological.

Outputs:
- audit_missingness.md  (human-readable report)
- audit_missingness.csv (per-variable missingness table)

Checks:
1. Per-variable missingness (raw counts + %)
2. Missingness in 14 binary clustering variables (must be 0% given checkbox format)
3. Open-ended "desired topics" non-respondents vs respondents:
   - Age (Kruskal-Wallis)
   - Sex (Chi-square)
   - Parental status (Chi-square)
   - Year of graduation (Kruskal-Wallis)
   - Year of pediatric certification / residency status (Chi-square)
   - Practice areas (6 binary vars; Chi-square each)
   - Perceived early weaning age (Chi-square)
   - Perceived causes of early weaning (8 binary vars; Chi-square each)
4. Classification of the 13 "invalid" responses (those who responded but were excluded)
"""

import pandas as pd
import numpy as np
from scipy import stats
from pathlib import Path

np.random.seed(42)

DATA_PATH = Path("Planilha_Congresso_Pediatria_ID.xlsx")
OUT_MD = Path("audit_missingness.md")
OUT_CSV = Path("audit_missingness.csv")

df = pd.read_excel(DATA_PATH)
N = len(df)

# Column references
COL_AGE = "Idade"
COL_SEX = "SEXO"
COL_PARENT = "Você é:"
COL_GRAD_YEAR = "Ano de formatura da graduação de Medicina"
COL_CERT_YEAR = "Ano de titulação como especialista em Pediatria"
COL_AREAS = [c for c in df.columns if "atua principalmente" in c][0]
COL_WEANING_AGE = [c for c in df.columns if "idade média do lactente" in c][0]
COL_CAUSES = [c for c in df.columns if "causa mais frequente do desmame" in c][0]
COL_TOPICS = [c for c in df.columns if "tema(s) que desejaria" in c][0]


def is_blank(x):
    if pd.isna(x):
        return True
    s = str(x).strip()
    return s == "" or s.lower() in {"nan", "none"}


# ---------- 1. Per-variable missingness ----------
records = []
for col in df.columns:
    if col == "id":
        continue
    n_missing = df[col].apply(is_blank).sum()
    records.append({
        "variable": col,
        "n_missing": int(n_missing),
        "pct_missing": round(n_missing / N * 100, 2),
        "n_complete": int(N - n_missing),
    })
miss_df = pd.DataFrame(records)
miss_df.to_csv(OUT_CSV, index=False)


# ---------- 2. Binary clustering variables (derived at script 01) ----------
# Clustering variables come from parsing COL_AREAS and COL_CAUSES; if the source
# cell is blank, ALL derived binaries are 0 (i.e., treated as "not selected").
# Quantify blanks in the two parent cells.
blank_areas = df[COL_AREAS].apply(is_blank).sum()
blank_causes = df[COL_CAUSES].apply(is_blank).sum()


# ---------- 3. Non-respondents vs respondents on open-ended question ----------
df["_topic_responded"] = ~df[COL_TOPICS].apply(is_blank)
g_resp = df[df["_topic_responded"]]
g_nonr = df[~df["_topic_responded"]]

def kw_test(series_a, series_b, label):
    a = pd.to_numeric(series_a, errors="coerce").dropna()
    b = pd.to_numeric(series_b, errors="coerce").dropna()
    if len(a) < 2 or len(b) < 2:
        return {"variable": label, "test": "Kruskal-Wallis", "statistic": np.nan, "p_value": np.nan,
                "median_responders": np.nan, "median_nonresponders": np.nan,
                "n_responders": len(a), "n_nonresponders": len(b)}
    h, p = stats.kruskal(a, b)
    return {"variable": label, "test": "Kruskal-Wallis", "statistic": round(h, 3), "p_value": round(p, 4),
            "median_responders": float(a.median()), "median_nonresponders": float(b.median()),
            "n_responders": len(a), "n_nonresponders": len(b)}

def chi2_test(series_a, series_b, label):
    a = series_a.value_counts()
    b = series_b.value_counts()
    cats = sorted(set(a.index).union(set(b.index)))
    table = np.array([[a.get(c, 0) for c in cats], [b.get(c, 0) for c in cats]])
    if table.sum() == 0 or (table.sum(axis=0) == 0).any():
        return {"variable": label, "test": "Chi-square", "statistic": np.nan, "p_value": np.nan,
                "categories": ";".join(map(str, cats))}
    chi2, p, dof, expected = stats.chi2_contingency(table)
    return {"variable": label, "test": "Chi-square", "statistic": round(chi2, 3), "p_value": round(p, 4),
            "categories": ";".join(map(str, cats)), "dof": int(dof)}

def binary_chi2(col_name, keyword):
    """Derive 0/1 from substring match in multi-select cell, then compare responders vs non-responders."""
    def parse(x):
        if is_blank(x):
            return 0
        return int(keyword.lower() in str(x).lower())
    a = g_resp[col_name].apply(parse)
    b = g_nonr[col_name].apply(parse)
    table = np.array([[(a == 1).sum(), (a == 0).sum()],
                      [(b == 1).sum(), (b == 0).sum()]])
    if (table.sum(axis=1) == 0).any():
        return {"variable": f"{keyword}", "test": "Chi-square", "statistic": np.nan, "p_value": np.nan}
    chi2, p, dof, expected = stats.chi2_contingency(table)
    return {"variable": keyword, "test": "Chi-square", "statistic": round(chi2, 3), "p_value": round(p, 4),
            "pct_resp": round((a == 1).mean() * 100, 1),
            "pct_nonresp": round((b == 1).mean() * 100, 1),
            "n_resp": int(len(a)), "n_nonresp": int(len(b))}

mcar_tests = []
mcar_tests.append(kw_test(g_resp[COL_AGE], g_nonr[COL_AGE], "Age (years)"))
mcar_tests.append(chi2_test(g_resp[COL_SEX], g_nonr[COL_SEX], "Sex"))
mcar_tests.append(chi2_test(g_resp[COL_PARENT], g_nonr[COL_PARENT], "Parental status"))
mcar_tests.append(kw_test(g_resp[COL_GRAD_YEAR], g_nonr[COL_GRAD_YEAR], "Year of medical graduation"))
mcar_tests.append(chi2_test(g_resp[COL_CERT_YEAR].astype(str), g_nonr[COL_CERT_YEAR].astype(str),
                            "Professional status (titulado/residente/não tem)"))
mcar_tests.append(chi2_test(g_resp[COL_WEANING_AGE], g_nonr[COL_WEANING_AGE], "Perceived early weaning age"))

# Practice areas (6)
for kw in ["Ambulatório", "Pronto socorro", "Enfermaria", "Neonatologia", "UTI Pediátrica", "Outra"]:
    mcar_tests.append(binary_chi2(COL_AREAS, kw))

# Causes (8)
for kw in ["Impressão da mãe", "Retorno ao trabalho", "Falta de rede de apoio", "Técnica e manejo",
           "Fissuras e complicações", "Desconhecimento das vantagens", "estética da mama", "Outros"]:
    mcar_tests.append(binary_chi2(COL_CAUSES, kw))


# ---------- 4. Classify the 13 "invalid" responses ----------
# Replicate the exclusion rule: responded but empty-after-trim OR non-informative
# (short, single-word, or filler).
def is_invalid(x):
    if is_blank(x):
        return False  # these are the 90 non-respondents, not invalid
    s = str(x).strip().lower()
    if len(s) <= 3:
        return True
    if s in {"sim", "não", "nao", "ok", "tudo", "nada", "não sei", "nao sei", "n/a", "na",
             "todos", "todas", "tudo sobre", "qualquer", "qualquer um"}:
        return True
    # Single word of <= 5 chars is borderline; flag but don't auto-exclude
    return False

df["_invalid_topic"] = df[COL_TOPICS].apply(is_invalid)
n_invalid_rule = int(df["_invalid_topic"].sum())
invalid_examples = df.loc[df["_invalid_topic"], COL_TOPICS].tolist()

# Responses that are short but not in the hard-coded filler list — candidates for manual review
df["_short_topic"] = df[COL_TOPICS].apply(
    lambda x: (not is_blank(x)) and (3 < len(str(x).strip()) <= 15) and (not is_invalid(x))
)
short_examples = df.loc[df["_short_topic"], COL_TOPICS].tolist()


# ---------- Write report ----------
lines = []
lines.append("# Missingness Audit — Clustering Education (BFM-2026-0036)\n")
lines.append(f"**Source:** `{DATA_PATH.name}`  \n**N:** {N}  \n")
lines.append("**Purpose:** Respond to Reviewer 2 comment — handling of missing data must be methodological, not descriptive.\n")
lines.append("---\n")

lines.append("## 1. Per-variable missingness\n")
lines.append("| Variable | n missing | % missing |")
lines.append("|---|---|---|")
for r in records:
    lines.append(f"| {r['variable']} | {r['n_missing']} | {r['pct_missing']:.2f}% |")
lines.append("")
lines.append(f"- Parent cell for practice areas blank: **{blank_areas}** ({blank_areas/N*100:.2f}%)")
lines.append(f"- Parent cell for perceived causes of early weaning blank: **{blank_causes}** ({blank_causes/N*100:.2f}%)")
lines.append("")
lines.append("Note: the 14 binary variables used for clustering are derived from the two multi-select cells above. "
             "If the source cell is blank, all derived binaries are 0 (i.e., 'not selected').")
lines.append("")

lines.append("## 2. MCAR check — respondents vs non-respondents on open-ended question (desired topics)\n")
lines.append(f"- Responded: **{int(df['_topic_responded'].sum())}** ({df['_topic_responded'].mean()*100:.1f}%)")
lines.append(f"- Did not respond: **{int((~df['_topic_responded']).sum())}** ({(~df['_topic_responded']).mean()*100:.1f}%)")
lines.append("")
lines.append("### Tests\n")
lines.append("| Variable | Test | Statistic | p-value | Notes |")
lines.append("|---|---|---|---|---|")
for t in mcar_tests:
    extra = ""
    if "pct_resp" in t:
        extra = f"{t['pct_resp']}% (resp) vs {t['pct_nonresp']}% (non-resp)"
    elif "median_responders" in t and not pd.isna(t.get("median_responders", np.nan)):
        extra = f"median {t['median_responders']} vs {t['median_nonresponders']}"
    elif "categories" in t:
        extra = t["categories"][:60] + ("..." if len(t["categories"]) > 60 else "")
    lines.append(f"| {t['variable']} | {t['test']} | {t['statistic']} | {t['p_value']} | {extra} |")
lines.append("")
lines.append("Interpretation: if all p > 0.05, missingness in the open-ended question is consistent with MCAR "
             "with respect to the measured covariates (supports complete-case analysis for that item).")
lines.append("")

lines.append("## 3. Invalid-response classification (rule-based replication)\n")
lines.append(f"- Responses flagged as invalid by rule (≤3 chars or filler words): **{n_invalid_rule}**")
lines.append("- Manuscript states 13 responses were excluded. Discrepancy between rule-based count and manuscript "
             "suggests manual review was applied — document the criteria explicitly for R1's request in §3.4.\n")
lines.append("### Examples flagged as invalid by rule")
for ex in invalid_examples[:20]:
    lines.append(f"- `{str(ex).strip()[:80]}`")
lines.append("")
lines.append("### Short responses needing manual review (4-15 chars, not in filler list)")
for ex in short_examples[:20]:
    lines.append(f"- `{str(ex).strip()[:80]}`")
lines.append("")

lines.append("## 4. Decisions this audit supports\n")
lines.append("- Methods §2.3 (new paragraph): describe missingness transparently with the numbers above.")
lines.append("- Methods §2.5.1 (new sentence): codify the invalid-response criteria explicitly.")
lines.append("- Methods §2.4 (new paragraph): sample size justification for exploratory clustering (MCA+K-means rules of thumb + stability metrics).")
lines.append("")

OUT_MD.write_text("\n".join(lines), encoding="utf-8")

print(f"Audit complete.")
print(f"  Report:  {OUT_MD}")
print(f"  Table:   {OUT_CSV}")
print(f"  N = {N}")
print(f"  Topic responders: {int(df['_topic_responded'].sum())}, non-responders: {int((~df['_topic_responded']).sum())}")
print(f"  Invalid-by-rule: {n_invalid_rule} (manuscript: 13)")
