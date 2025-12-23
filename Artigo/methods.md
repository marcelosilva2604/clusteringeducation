# Methods

## Preparação dos Dados

1. **Fonte original:** `Planilha_Congresso Pediatria_MODIFICADO_out.xlsx`
2. **Identificação:** Adicionada coluna `id` (CP-001 a CP-290) como primeira coluna para rastreabilidade dos participantes
3. **Arquivo de trabalho:** `Planilha_Congresso_Pediatria_ID.xlsx`
4. **Total:** 290 participantes

## Binarização das Features

As variáveis de múltipla escolha foram transformadas em colunas binárias (0/1) para análise de clustering.

**Áreas de atuação (6 variáveis):**
- area_ambulatorio (n=265)
- area_ps_emergencia (n=199)
- area_enfermaria (n=183)
- area_neonatologia (n=91)
- area_uti_pediatrica (n=30)
- area_outra (n=102)

**Causas do desmame precoce (8 variáveis):**
- Impressão da mãe de baixa produção de leite (n=207)
- Retorno ao trabalho/estudos (n=191)
- Falta de rede de apoio e incentivo à amamentação (n=160)
- Técnica e manejo do aleitamento materno (n=124)
- Fissuras e complicações na mama (n=92)
- Desconhecimento das vantagens da amamentação (n=68)
- Alteração da estética da mama (n=17)
- Outros (n=11)

**Arquivo gerado:** `1 - transformando em binários atuação e causa/Planilha_binarios.xlsx`

## Multiple Correspondence Analysis (MCA)

Redução de dimensionalidade para dados categóricos/binários, seguindo metodologia de Violán et al. (BMC Family Practice, 2018).

**Input:** 14 variáveis binárias (6 áreas + 8 causas)

**Variância explicada:**
| Dimensão | Individual | Acumulada |
|----------|------------|-----------|
| 1 | 26.3% | 26.3% |
| 2 | 20.7% | 47.0% |
| 3 | 19.5% | 66.5% |
| 4 | 17.4% | 83.9% |
| 5 | 16.0% | 100% |

**Outputs:**
- `coordenadas_MCA.xlsx` - coordenadas dos 290 participantes no espaço MCA
- `scree_plot.png` - variância explicada por dimensão
- `mapa_individuos.png` - distribuição dos participantes
- `mapa_variaveis.png` - posição das variáveis (apenas categorias positivas)

**Script:** `2 - Aplicando MCA/02_aplicar_mca.py`

## K-means Clustering and Validation

### Seleção do Número de Clusters (K)

K-means clustering was performed on the MCA coordinates testing K=2, 3, 4, and 5 clusters. The optimal K was selected based on:

1. **Calinski-Harabasz Index** - measures between-cluster vs within-cluster variance (higher = better separation)
2. **Silhouette Score** - measures cluster cohesion and separation (range -1 to 1, higher = better)
3. **Jaccard Bootstrap Stability** - assesses cluster reproducibility across 100 bootstrap samples
4. **Adjusted Rand Index (ARI)** - measures agreement between reference and bootstrap clusterings

### Resultados da Validação

| K | Calinski-Harabasz | Silhouette | Jaccard | ARI |
|---|-------------------|------------|---------|-----|
| 2 | 68.72 | 0.209 | 0.809 | 0.691 |
| **3** | **71.81** | 0.238 | **0.801** | **0.771** |
| 4 | 70.19 | 0.258 | 0.689 | 0.699 |
| 5 | 66.89 | 0.230 | 0.607 | 0.472 |

### Justificativa para K=3

**K=3 foi selecionado** com base nos seguintes critérios:

1. **Melhor Calinski-Harabasz Index (71.81)** - indica a melhor separação entre clusters
2. **Maior estabilidade (Jaccard=0.801, ARI=0.771)** - valores indicam estabilidade moderada, consistente com a natureza exploratória da análise
3. **Parcimônia** - 3 clusters permitem interpretação clínica mais clara que 4 ou 5

> "Cluster stability was assessed using Jaccard bootstrap (0.801) and Adjusted Rand Index (0.771), indicating moderate stability consistent with the exploratory nature of the analysis."

### Outputs

- `comparison_table.xlsx` - métricas de validação para cada K
- `table_k_selection.png` - tabela formatada para publicação
- `elbow_plot.png` - método do cotovelo
- `metrics_comparison.png` - comparação Calinski-Harabasz e Silhouette
- `stability_comparison.png` - comparação Jaccard e ARI

**Script:** `3 - Seleção de K/03_selecao_k.py`

## Cluster Characterization

K-means clustering with K=3 was applied to the MCA coordinates, resulting in three distinct pediatrician profiles.

### Cluster Distribution

| Cluster | n | % |
|---------|---|---|
| 1 | 111 | 38.3% |
| 2 | 44 | 15.2% |
| 3 | 135 | 46.6% |

### Demographic Characteristics by Cluster

| Characteristic | Cluster 1 | Cluster 2 | Cluster 3 | Total |
|----------------|-----------|-----------|-----------|-------|
| n (%) | 111 (38.3%) | 44 (15.2%) | 135 (46.6%) | 290 (100%) |
| Age, mean (SD) | 31.7 (8.4) | 38.7 (13.3) | 44.7 (13.6) | 38.8 (13.2) |
| Female, n (%) | 96 (86.5%) | 39 (88.6%) | 116 (85.9%) | 251 (86.6%) |
| Parent, n (%) | 22 (19.8%) | 16 (36.4%) | 81 (60.0%) | 119 (41.0%) |
| Year of graduation, mean (SD) | 2018 (7.9) | 2011 (13.6) | 2005 (14.5) | 2011 (13.5) |

### Weaning Age Perception by Cluster

| Weaning Age | Cluster 1 | Cluster 2 | Cluster 3 | Total |
|-------------|-----------|-----------|-----------|-------|
| 3-4 months | 40 (36.0%) | 16 (36.4%) | 40 (29.6%) | 96 (33.1%) |
| 5-6 months | 33 (29.7%) | 15 (34.1%) | 36 (26.7%) | 84 (29.0%) |
| >6 months | 25 (22.5%) | 8 (18.2%) | 46 (34.1%) | 79 (27.2%) |

### Cluster Profiles

**Cluster 1 - "Young Pediatricians" (38.3%)**
- Youngest group (mean age 31.7 years)
- Recently graduated (2018)
- Low parental rate (19.8%)
- Perceive earlier weaning (36% report 3-4 months)

**Cluster 2 - "Mid-career Pediatricians" (15.2%)**
- Intermediate age (38.7 years)
- Graduated 2011
- Moderate parental rate (36.4%)
- Smallest cluster - transitional profile

**Cluster 3 - "Senior Pediatricians" (46.6%)**
- Oldest group (mean age 44.7 years)
- Most experienced (graduated 2005)
- Highest parental rate (60.0%)
- Perceive later weaning (34.1% report >6 months)

### Key Findings

1. **Parental experience influences perception:** Clusters with higher parental rates perceive later weaning ages
2. **Professional experience matters:** Senior pediatricians have different perceptions than younger colleagues
3. **Gender homogeneity:** ~86% female across all clusters (not a differentiating factor)

### Outputs

- `dados_com_clusters.xlsx` - original data with cluster assignments
- `cluster_characterization.xlsx` - summary statistics by cluster
- `table_cluster_characterization.png` - formatted table for publication

**Script:** `4 - Caracterização dos Clusters/04_caracterizacao_clusters.py`

## Desired Educational Topics Analysis

### Open-ended Question

Participants were asked about educational topics they would like to learn more about regarding breastfeeding. From the 290 pediatricians surveyed, 200 responded to this open-ended question (69.0%). After excluding 13 invalid responses (empty or too vague), 187 valid responses were analyzed.

### Classification Process

Responses were manually classified into thematic categories. Since responses could address multiple topics, each response could be assigned to more than one category.

### Final Categories (16)

| Category | n |
|----------|---|
| Technique/Management | 48 |
| Complications | 27 |
| Legislation/Work | 26 |
| Mother/Family Education | 24 |
| Benefits of BF | 23 |
| Milk Production/Composition | 16 |
| Weaning | 16 |
| Support Network | 15 |
| Myths/Misinformation | 12 |
| Expression/Storage | 11 |
| Pediatrician Role | 10 |
| Mental Health | 7 |
| Tongue-tie | 5 |
| Preterm/NICU | 3 |
| Nipple Confusion/Bottles | 1 |
| Allergy/CMPA | 1 |

### Normalization for Cluster Comparison

To enable fair comparison across clusters with different sample sizes (Cluster 1: n=57, Cluster 2: n=27, Cluster 3: n=103), the category frequencies were normalized within each cluster:

**Formula:** Category % = (Category mentions in cluster / Total mentions in cluster) × 100

This ensures each cluster sums to 100%, making the distributions directly comparable regardless of cluster size.

### Visualization

A **radar chart (spider chart)** was used to compare topic preferences across the three clusters. This visualization allows simultaneous comparison of all 16 categories across clusters, with each axis representing a category and the distance from center representing the normalized percentage.

### Key Findings by Cluster

**Cluster 1 - Young Pediatricians (n=57 respondents)**
- Highest priority: Technique/Management (practical skills for patient care)
- Lower interest in Legislation/Work and Pediatrician Role
- Less focus on Myths/Misinformation (less clinical experience to identify fake news)

**Cluster 2 - Mid-career Pediatricians (n=27 respondents)**
- Highest priority: Mother/Family Education and Support Network
- Greater interest in psychosocial aspects of breastfeeding
- More mentions of Mental Health topics
- Focus on empowering mothers and building support systems

**Cluster 3 - Senior Pediatricians (n=103 respondents)**
- Diversified priorities: Legislation/Work, Myths/Misinformation, Pediatrician Role
- Only group mentioning Preterm/NICU and Allergy/CMPA (experience with complex cases)
- Higher interest in Tongue-tie (controversial topic requiring experienced judgment)
- Greater focus on Weaning (extended breastfeeding concerns)
- Concern about "reclaiming the pediatrician's central role" vs. lactation consultants

### Main Conclusion

> **Career stage influences educational priorities:** Young pediatricians prioritize practical techniques, mid-career professionals focus on social support systems, and senior pediatricians aim to combat misinformation and strengthen their professional role.

This finding is consistent with demographic data: senior pediatricians have higher parental rates (60.0% vs 19.8% in young pediatricians), which may explain their broader perspective on breastfeeding challenges and their interest in topics beyond clinical technique.

### Outputs

- `anexo_temas_classificados.csv` - all responses with assigned categories
- `pie_chart_total.png` - overall topic distribution (all respondents)
- `pie_charts_clusters.png` - pie charts by cluster (normalized)
- `radar_chart_clusters.png` - radar chart comparing all clusters

**Script:** `5 - Temas Desejados por Cluster/05_temas_por_cluster.py`
