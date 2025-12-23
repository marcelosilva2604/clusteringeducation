# Clustering Analysis of Pediatricians' Educational Priorities on Breastfeeding Support

[![Python](https://img.shields.io/badge/Python-3.x-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Overview

This repository contains the complete analytical pipeline for identifying distinct professional profiles among Brazilian pediatricians and pediatric residents regarding breastfeeding educational priorities, using an unsupervised clustering approach combining **Multiple Correspondence Analysis (MCA)** and **K-means clustering**.

## Study Summary

- **Sample**: 290 pediatricians and pediatric residents surveyed at the Brazilian Congress of Pediatrics
- **Method**: MCA for dimensionality reduction + K-means clustering (K=3)
- **Key Finding**: Three distinct professional profiles emerged, differing in career stage and educational priorities

## Repository Structure

```
├── Artigo/                           # Main analysis pipeline
│   ├── 1 - transformando em binários atuação e causa/
│   │   ├── 01_binarizar_features.py  # Feature engineering script
│   │   └── Planilha_binarios.xlsx    # Binary encoded data
│   │
│   ├── 2 - Aplicando MCA/
│   │   ├── 02_aplicar_mca.py         # MCA analysis script
│   │   ├── coordenadas_MCA.xlsx      # MCA coordinates
│   │   ├── scree_plot.png            # Variance explained
│   │   ├── mapa_individuos.png       # Individual map
│   │   └── mapa_variaveis.png        # Variable map
│   │
│   ├── 3 - Seleção de K/
│   │   ├── 03_selecao_k.py           # K selection and validation
│   │   ├── comparison_table.xlsx     # Validation metrics
│   │   ├── elbow_plot.png            # Elbow method
│   │   ├── metrics_comparison.png    # CH and Silhouette
│   │   └── stability_comparison.png  # Jaccard and ARI
│   │
│   ├── 4 - Caracterização dos Clusters/
│   │   ├── 04_caracterizacao_clusters.py
│   │   ├── dados_com_clusters.xlsx   # Data with cluster assignments
│   │   └── cluster_characterization.xlsx
│   │
│   ├── 5 - Temas Desejados por Cluster/
│   │   ├── 05_temas_por_cluster.py   # Educational topics analysis
│   │   ├── anexo_temas_classificados.csv  # Classified responses
│   │   └── pie_charts_clusters.png
│   │
│   ├── methods.md                    # Methods documentation
│   └── Planilha_Congresso_Pediatria_ID.xlsx  # Source data with IDs
│
├── Figure1_Radar_Chart.png           # Main figure for publication
├── Table1_Sample_Characteristics.xlsx
├── Table2_Cluster_Validation.xlsx
├── Table3_Cluster_Characteristics_CI95.xlsx
├── Table4_Educational_Topics.xlsx
└── Manuscrito.docx                   # Full manuscript
```

## Methodology

### 1. Feature Engineering
- 6 binary variables for practice areas
- 8 binary variables for perceived causes of early weaning
- Demographic variables excluded from clustering (used for post-hoc characterization)

### 2. Dimensionality Reduction
- Multiple Correspondence Analysis (MCA) on 14 binary features
- 5 dimensions retained (100% cumulative variance)

### 3. Clustering
- K-means clustering on MCA coordinates
- K=2 to K=5 tested
- K=3 selected based on:
  - Highest Calinski-Harabasz Index (71.81)
  - Best stability (Jaccard=0.801, ARI=0.771)
  - Clinical interpretability

### 4. Validation Metrics
| K | Calinski-Harabasz | Silhouette | Jaccard | ARI |
|---|-------------------|------------|---------|-----|
| 2 | 68.72 | 0.209 | 0.809 | 0.691 |
| **3** | **71.81** | **0.238** | **0.801** | **0.771** |
| 4 | 70.19 | 0.258 | 0.689 | 0.699 |
| 5 | 66.89 | 0.230 | 0.607 | 0.472 |

## Results Summary

### Three Professional Profiles

| Characteristic | Cluster 1 | Cluster 2 | Cluster 3 |
|----------------|-----------|-----------|-----------|
| n (%) | 111 (38.3%) | 44 (15.2%) | 135 (46.6%) |
| Age, mean (SD) | 31.7 (8.4) | 38.7 (13.3) | 44.7 (13.6) |
| Residents (%) | 64.9% | 43.2% | 13.3% |
| Board-certified (%) | 31.5% | 54.5% | 77.8% |
| **Profile** | Early-career | Mid-career | Senior |
| **Priority** | Technique/Management | Support Network | Legislation, Myths, Role |

## Requirements

```bash
pip install pandas numpy matplotlib scikit-learn prince openpyxl
```

## Usage

Run scripts sequentially:

```bash
cd Artigo
python "1 - transformando em binários atuação e causa/01_binarizar_features.py"
python "2 - Aplicando MCA/02_aplicar_mca.py"
python "3 - Seleção de K/03_selecao_k.py"
python "4 - Caracterização dos Clusters/04_caracterizacao_clusters.py"
python "5 - Temas Desejados por Cluster/05_temas_por_cluster.py"
```

## Citation

If you use this code or methodology, please cite:

```
[Authors]. Clustering Analysis of Pediatricians' Educational Priorities
on Breastfeeding Support: A Cross-sectional Study. [Journal]. [Year].
```

## License

MIT License - See [LICENSE](LICENSE) for details.

## Contact

For questions about this analysis, please open an issue in this repository.
