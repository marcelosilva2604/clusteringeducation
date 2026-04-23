# Cohen's kappa audit — Inter-rater annotation (BFM-2026-0036)

**Input:** `inter_rater_annotation_template.xlsx`  
**Raters:** Marcelo (M.C.S.) and Fernando (F.C.S.), independent manual classification.  
**Reference:** AI script classification from `anexo_temas_classificados.csv` (repo).

---

## 1. Dataset overview

- Total rows: **200**
- Marcelo filled: **200**
- Fernando filled: **200**
- Rows with both raters complete: **200**
- Rows where either rater marked INVALID: **13**
- Rows where both raters marked a category (VALID): **187**

## 2. Exact-match agreement (treating the full label set as a single class)

This treats e.g. '1,3' as a distinct label from '3' or '1,4'. Strict definition.

| Comparison | Agreement rate | Cohen's kappa |
|---|---|---|
| Marcelo vs Fernando | 96.0% | **0.9574** |
| Marcelo vs AI script | 97.0% | 0.9681 |
| Fernando vs AI script | 99.0% | 0.9894 |

## 3. Per-category binary kappa (Marcelo vs Fernando)

Each row is a separate binary agreement task: did the rater assign this category?

| # | Category | n (Marcelo) | n (Fernando) | Agreement | Kappa |
|---|---|---|---|---|---|
| 1 | Technique/Management | 48 | 48 | 98.9% | 0.9720 |
| 2 | Complications | 27 | 27 | 100.0% | 1.0000 |
| 3 | Legislation/Work | 26 | 26 | 100.0% | 1.0000 |
| 4 | Mother/Family Education | 23 | 24 | 99.5% | 0.9757 |
| 5 | Benefits of Breastfeeding | 22 | 22 | 98.9% | 0.9485 |
| 6 | Milk Production/Composition | 16 | 16 | 100.0% | 1.0000 |
| 7 | Weaning | 16 | 16 | 100.0% | 1.0000 |
| 8 | Support Network | 15 | 15 | 100.0% | 1.0000 |
| 9 | Myths/Misinformation | 10 | 12 | 98.9% | 0.9035 |
| 10 | Expression/Storage | 11 | 11 | 100.0% | 1.0000 |
| 11 | Pediatrician Role | 11 | 11 | 98.9% | 0.9034 |
| 12 | Mental Health | 7 | 7 | 100.0% | 1.0000 |
| 13 | Tongue-tie | 5 | 5 | 100.0% | 1.0000 |
| 14 | Preterm/NICU | 3 | 3 | 100.0% | 1.0000 |
| 15 | Nipple Confusion/Bottles | 1 | 1 | 100.0% | 1.0000 |
| 16 | Allergy/CMPA | 1 | 1 | 100.0% | 1.0000 |

**Macro-average kappa (Marcelo vs Fernando): 0.9814**

## 4. Per-category binary kappa (Marcelo vs AI script)

| # | Category | n (Marcelo) | n (AI) | Agreement | Kappa |
|---|---|---|---|---|---|
| 1 | Technique/Management | 48 | 48 | 98.9% | 0.9720 |
| 2 | Complications | 27 | 27 | 100.0% | 1.0000 |
| 3 | Legislation/Work | 26 | 26 | 100.0% | 1.0000 |
| 4 | Mother/Family Education | 23 | 24 | 99.5% | 0.9757 |
| 5 | Benefits of Breastfeeding | 22 | 23 | 99.5% | 0.9747 |
| 6 | Milk Production/Composition | 16 | 16 | 100.0% | 1.0000 |
| 7 | Weaning | 16 | 16 | 100.0% | 1.0000 |
| 8 | Support Network | 15 | 15 | 100.0% | 1.0000 |
| 9 | Myths/Misinformation | 10 | 12 | 98.9% | 0.9035 |
| 10 | Expression/Storage | 11 | 11 | 100.0% | 1.0000 |
| 11 | Pediatrician Role | 11 | 10 | 99.5% | 0.9496 |
| 12 | Mental Health | 7 | 7 | 100.0% | 1.0000 |
| 13 | Tongue-tie | 5 | 5 | 100.0% | 1.0000 |
| 14 | Preterm/NICU | 3 | 3 | 100.0% | 1.0000 |
| 15 | Nipple Confusion/Bottles | 1 | 1 | 100.0% | 1.0000 |
| 16 | Allergy/CMPA | 1 | 1 | 100.0% | 1.0000 |

**Macro-average kappa (Marcelo vs AI): 0.9860**

## 5. Disagreements (Marcelo vs Fernando)

- Rows in disagreement: **8** of 200 (4.0%)
- Full list saved in `audit_kappa_details.csv`.

First 20 disagreements:

| id | cluster | response | marcelo | fernando | ai |
|---|---|---|---|---|---|
| CP-005 | 1 | O leite materno tem tudo que pode atender as crianças atualuzação  e p… | 4,5 | 4 | 4,5 |
| CP-026 | 1 | Tecnicas de amamentacao, soluções de problemas (fissura, hipogalactia,… | 2,6 | 1,2,6 | 1,2,6 |
| CP-078 | 1 | Desmame precoce: como evitar? O que o pediatra orienta e o que a mãe e… | 4,7 | 4,7,9 | 4,7,9 |
| CP-109 | 1 | Aleitamento Materno: A importância da consulta pré-natal, entendo as d… | 1,2,8 | 1,2,4,5,8 | 1,2,4,5,8 |
| CP-159 | 1 | Percebo esgotamento das maes nas primeiras semanas de vida sem rede de… | 3,11,12 | 3,9,11,12 | 3,9,11,12 |
| CP-263 | 1 | Benefícios  Métodos e possibilidades do armazenamento do leite materno | 5,10 | 5,10,11 | 5,10 |
| CP-203 | 2 | Como manter o aleitamento em mulheres que retornam ao trabalho | 3,11 | 3 | 3 |
| CP-068 | 3 | O protagonismo do pediatra na equipe Multi como prescritor e mastro da… | 1,11 | 11 | 11 |

## 6. Summary for Methods §2.5.1

For reporting in the manuscript (inter-rater reliability sentence):

- **Exact-match kappa (Marcelo vs Fernando): κ = 0.957** (96.0% agreement)
- **Macro-average binary kappa (Marcelo vs Fernando): κ = 0.981**
- N = 200 responses with both raters, of which 187 had category assignments (valid) and 13 were classified as invalid by at least one rater.
