# Missingness Audit — Clustering Education (BFM-2026-0036)

**Source:** `Planilha_Congresso_Pediatria_ID.xlsx`  
**N:** 290  

**Purpose:** Respond to Reviewer 2 comment — handling of missing data must be methodological, not descriptive.

---

## 1. Per-variable missingness

| Variable | n missing | % missing |
|---|---|---|
| Idade | 0 | 0.00% |
| SEXO | 0 | 0.00% |
| Você é: | 0 | 0.00% |
| Ano de formatura da graduação de Medicina | 0 | 0.00% |
| Ano de titulação como especialista em Pediatria | 0 | 0.00% |
| Você atua principalmente em quais áreas (escolha até 3 opções) | 0 | 0.00% |
| Qual é a idade média do lactente que as mães introduzem outros líquidos ou leite, segundo sua prática | 0 | 0.00% |
| 1.     Qual é a causa mais frequente do desmame precoce, na sua prática clínica? (escolha até três opções) | 0 | 0.00% |
| Qual o(s) tema(s) que desejaria que fosse discutido(s) em eventos e palestras sobre o aleitamento materno. | 90 | 31.03% |

- Parent cell for practice areas blank: **0** (0.00%)
- Parent cell for perceived causes of early weaning blank: **0** (0.00%)

Note: the 14 binary variables used for clustering are derived from the two multi-select cells above. If the source cell is blank, all derived binaries are 0 (i.e., 'not selected').

## 2. MCAR check — respondents vs non-respondents on open-ended question (desired topics)

- Responded: **200** (69.0%)
- Did not respond: **90** (31.0%)

### Tests

| Variable | Test | Statistic | p-value | Notes |
|---|---|---|---|---|
| Age (years) | Kruskal-Wallis | 50.681 | 0.0 | median 39.0 vs 28.5 |
| Sex | Chi-square | 0.022 | 0.8827 | F;M |
| Parental status | Chi-square | 36.295 | 0.0 | Mãe;Não tenho filho (s);Pai |
| Year of medical graduation | Kruskal-Wallis | 52.889 | 0.0 | median 2012.0 vs 2021.0 |
| Professional status (titulado/residente/não tem) | Chi-square | 66.017 | 0.028 | 1975;1978;1979;1980;1981;1983;1984;1985;1986;1987;1988;1989;... |
| Perceived early weaning age | Chi-square | 2.827 | 0.5871 | 1-2 meses;3- 4 meses;5-6 meses;<1mês;> de 6 meses |
| Ambulatório | Chi-square | 0.112 | 0.7374 | 92.0% (resp) vs 90.0% (non-resp) |
| Pronto socorro | Chi-square | 10.315 | 0.0013 | 62.5% (resp) vs 82.2% (non-resp) |
| Enfermaria | Chi-square | 7.933 | 0.0049 | 57.5% (resp) vs 75.6% (non-resp) |
| Neonatologia | Chi-square | 2.466 | 0.1163 | 34.5% (resp) vs 24.4% (non-resp) |
| UTI Pediátrica | Chi-square | 0.0 | 1.0 | 10.5% (resp) vs 10.0% (non-resp) |
| Outra | Chi-square | 16.229 | 0.0001 | 43.0% (resp) vs 17.8% (non-resp) |
| Impressão da mãe | Chi-square | 0.0 | 1.0 | 71.5% (resp) vs 71.1% (non-resp) |
| Retorno ao trabalho | Chi-square | 0.354 | 0.5516 | 64.5% (resp) vs 68.9% (non-resp) |
| Falta de rede de apoio | Chi-square | 0.648 | 0.4207 | 57.0% (resp) vs 51.1% (non-resp) |
| Técnica e manejo | Chi-square | 0.599 | 0.4389 | 41.0% (resp) vs 46.7% (non-resp) |
| Fissuras e complicações | Chi-square | 0.082 | 0.7742 | 32.5% (resp) vs 30.0% (non-resp) |
| Desconhecimento das vantagens | Chi-square | 0.175 | 0.6757 | 22.5% (resp) vs 25.6% (non-resp) |
| estética da mama | Chi-square | 0.0 | 1.0 | 6.0% (resp) vs 5.6% (non-resp) |
| Outros | Chi-square | 1.617 | 0.2035 | 5.0% (resp) vs 1.1% (non-resp) |

Interpretation: if all p > 0.05, missingness in the open-ended question is consistent with MCAR with respect to the measured covariates (supports complete-case analysis for that item).

## 3. Invalid-response classification (rule-based replication)

- Responses flagged as invalid by rule (≤3 chars or filler words): **8**
- Manuscript states 13 responses were excluded. Discrepancy between rule-based count and manuscript suggests manual review was applied — document the criteria explicitly for R1's request in §3.4.

### Examples flagged as invalid by rule
- `Nada`
- `TODOS`
- `..`
- `.`
- `.`
- `.`
- `-`
- `.`

### Short responses needing manual review (4-15 chars, not in filler list)
- `Leia de apoio`
- `APLV`
- `Rede de apoio`
- `Beneficios`
- `Anquiloglossia`
- `Mitos`
- `Amamentação`
- `Manejo de pega`
- `Técnicas`
- `Desmame precoce`
- `Orientaçao`
- `Armazenamento`
- `Colostroterapia`
- `Amamentação`
- `Relactacao`
- `Mastite`
- `Pega adequada`
- `Legislação`
- `……..`
- `Pega adequada`

## 4. Decisions this audit supports

- Methods §2.3 (new paragraph): describe missingness transparently with the numbers above.
- Methods §2.5.1 (new sentence): codify the invalid-response criteria explicitly.
- Methods §2.4 (new paragraph): sample size justification for exploratory clustering (MCA+K-means rules of thumb + stability metrics).
