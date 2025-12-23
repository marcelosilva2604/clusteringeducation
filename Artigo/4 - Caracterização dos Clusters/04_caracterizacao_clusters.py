"""
Script 04: Cluster Characterization
Applies K-means with K=3 and characterizes clusters by demographic variables

Input:
- ../2 - Aplicando MCA/coordenadas_MCA.xlsx
- ../Planilha_Congresso_Pediatria_ID.xlsx

Output:
- dados_com_clusters.xlsx
- cluster_characterization.xlsx
- table_cluster_characterization.png
"""

import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')
np.random.seed(42)

# Load MCA coordinates
coords = pd.read_excel('../2 - Aplicando MCA/coordenadas_MCA.xlsx', index_col=0)
X = coords.values

# Load original data with all variables
df_original = pd.read_excel('../Planilha_Congresso_Pediatria_ID.xlsx')

# Run K-means with K=3
kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
labels = kmeans.fit_predict(X)

# Add cluster labels to original dataframe
df_original['Cluster'] = labels + 1  # 1, 2, 3 instead of 0, 1, 2

# Save data with cluster assignments
df_original.to_excel('dados_com_clusters.xlsx', index=False)

print("=" * 70)
print("CLUSTER CHARACTERIZATION (K=3)")
print("=" * 70)

# Cluster sizes
print("\n### CLUSTER SIZES ###")
for c in [1, 2, 3]:
    n = (df_original['Cluster'] == c).sum()
    pct = n / len(df_original) * 100
    print(f"  Cluster {c}: n={n} ({pct:.1f}%)")

# Age
print("\n### AGE ###")
for c in [1, 2, 3]:
    subset = df_original[df_original['Cluster'] == c]['Idade']
    print(f"  Cluster {c}: Mean={subset.mean():.1f}, SD={subset.std():.1f}")

# Sex
print("\n### SEX ###")
for c in [1, 2, 3]:
    subset = df_original[df_original['Cluster'] == c]['SEXO']
    female = (subset == 'F').sum()
    total = len(subset)
    print(f"  Cluster {c}: Female={female} ({female/total*100:.1f}%)")

# Parental status
print("\n### PARENTAL STATUS ###")
for c in [1, 2, 3]:
    subset = df_original[df_original['Cluster'] == c]['Você é:']
    parent = subset.isin(['Pai', 'Mãe']).sum()
    total = len(subset)
    print(f"  Cluster {c}: Parent={parent} ({parent/total*100:.1f}%)")

# Year of graduation
print("\n### YEAR OF GRADUATION ###")
for c in [1, 2, 3]:
    subset = df_original[df_original['Cluster'] == c]['Ano de formatura da graduação de Medicina']
    subset = pd.to_numeric(subset, errors='coerce').dropna()
    print(f"  Cluster {c}: Mean={subset.mean():.0f}, SD={subset.std():.1f}")

# Weaning age perception
print("\n### WEANING AGE PERCEPTION ###")
weaning_col = df_original.columns[7]
for c in [1, 2, 3]:
    subset = df_original[df_original['Cluster'] == c][weaning_col]
    print(f"  Cluster {c}:")
    for val in ['3- 4 meses', '5-6 meses', '> de 6 meses']:
        count = (subset == val).sum()
        pct = count / len(subset) * 100
        print(f"    - {val}: {count} ({pct:.1f}%)")

# Create summary table
df = df_original.copy()
data = {
    'Characteristic': [
        'n (%)',
        'Age, mean (SD)',
        'Female, n (%)',
        'Parent, n (%)',
        'Year of graduation, mean (SD)',
        'Weaning age perception:',
        '  3-4 months, n (%)',
        '  5-6 months, n (%)',
        '  >6 months, n (%)'
    ],
    'Cluster 1': [],
    'Cluster 2': [],
    'Cluster 3': [],
    'Total': []
}

for c in [1, 2, 3]:
    subset = df[df['Cluster'] == c]
    n = len(subset)

    data[f'Cluster {c}'].append(f"{n} ({n/290*100:.1f}%)")

    age = subset['Idade']
    data[f'Cluster {c}'].append(f"{age.mean():.1f} ({age.std():.1f})")

    female = (subset['SEXO'] == 'F').sum()
    data[f'Cluster {c}'].append(f"{female} ({female/n*100:.1f}%)")

    parent = subset['Você é:'].isin(['Pai', 'Mãe']).sum()
    data[f'Cluster {c}'].append(f"{parent} ({parent/n*100:.1f}%)")

    year = pd.to_numeric(subset['Ano de formatura da graduação de Medicina'], errors='coerce').dropna()
    data[f'Cluster {c}'].append(f"{year.mean():.0f} ({year.std():.1f})")

    weaning = subset[weaning_col]
    data[f'Cluster {c}'].append('')

    w34 = (weaning == '3- 4 meses').sum()
    data[f'Cluster {c}'].append(f"{w34} ({w34/n*100:.1f}%)")

    w56 = (weaning == '5-6 meses').sum()
    data[f'Cluster {c}'].append(f"{w56} ({w56/n*100:.1f}%)")

    w6 = (weaning == '> de 6 meses').sum()
    data[f'Cluster {c}'].append(f"{w6} ({w6/n*100:.1f}%)")

# Total column
n_total = 290
data['Total'].append(f"{n_total} (100%)")
data['Total'].append(f"{df['Idade'].mean():.1f} ({df['Idade'].std():.1f})")
female_total = (df['SEXO'] == 'F').sum()
data['Total'].append(f"{female_total} ({female_total/n_total*100:.1f}%)")
parent_total = df['Você é:'].isin(['Pai', 'Mãe']).sum()
data['Total'].append(f"{parent_total} ({parent_total/n_total*100:.1f}%)")
year_total = pd.to_numeric(df['Ano de formatura da graduação de Medicina'], errors='coerce').dropna()
data['Total'].append(f"{year_total.mean():.0f} ({year_total.std():.1f})")
data['Total'].append('')
w34_total = (df[weaning_col] == '3- 4 meses').sum()
data['Total'].append(f"{w34_total} ({w34_total/n_total*100:.1f}%)")
w56_total = (df[weaning_col] == '5-6 meses').sum()
data['Total'].append(f"{w56_total} ({w56_total/n_total*100:.1f}%)")
w6_total = (df[weaning_col] == '> de 6 meses').sum()
data['Total'].append(f"{w6_total} ({w6_total/n_total*100:.1f}%)")

table_df = pd.DataFrame(data)
table_df.to_excel('cluster_characterization.xlsx', index=False)

# Create figure
fig, ax = plt.subplots(figsize=(12, 5))
ax.axis('off')

table = ax.table(
    cellText=table_df.values,
    colLabels=table_df.columns,
    cellLoc='center',
    loc='center',
    colColours=['#4472C4']*5
)

table.auto_set_font_size(False)
table.set_fontsize(9)
table.scale(1.2, 1.6)

for i in range(5):
    table[(0, i)].set_text_props(color='white', fontweight='bold')

for i in range(1, len(table_df) + 1):
    table[(i, 0)].set_text_props(ha='left')

plt.title('Table 2. Cluster Characterization by Demographic Variables', fontsize=12, fontweight='bold', pad=20)
plt.tight_layout()
plt.savefig('table_cluster_characterization.png', dpi=200, bbox_inches='tight', facecolor='white')

print("\n" + "=" * 70)
print("Files saved:")
print("  - dados_com_clusters.xlsx")
print("  - cluster_characterization.xlsx")
print("  - table_cluster_characterization.png")
print("=" * 70)
