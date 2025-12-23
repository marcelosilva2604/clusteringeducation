"""
Script 02: Multiple Correspondence Analysis (MCA)
Dimensionality reduction for categorical/binary data

Input: ../1 - transformando em binários atuação e causa/Planilha_binarios.xlsx
Output:
    - coordenadas_MCA.xlsx (MCA coordinates for each participant)
    - scree_plot.png
    - mapa_individuos.png (individuals map)
    - mapa_variaveis.png (variables map)
"""

import pandas as pd
import numpy as np
import prince
import matplotlib.pyplot as plt

# Load binary data
df = pd.read_excel('../1 - transformando em binários atuação e causa/Planilha_binarios.xlsx')

# Select only binary columns (features for clustering)
areas_cols = [c for c in df.columns if c.startswith('area_')]
causas_cols = [
    'Impressão da mãe de baixa produção de leite',
    'Retorno ao trabalho/estudos',
    'Falta de rede de apoio e incentivo à amamentação',
    'Técnica e manejo do aleitamento materno',
    'Fissuras e complicações na mama',
    'Desconhecimento das vantagens da amamentação',
    'Alteração da estética da mama',
    'Outros'
]

features = areas_cols + causas_cols
X = df[features].copy()

# Convert to string for MCA (categorical)
X = X.astype(str)

print(f"=== DATA FOR MCA ===")
print(f"Participants: {len(X)}")
print(f"Features: {len(features)}")

# Apply MCA
mca = prince.MCA(n_components=5, random_state=42)
mca = mca.fit(X)

# Results
print(f"\n=== EXPLAINED VARIANCE ===")
eigenvalues = mca.eigenvalues_
total_inertia = sum(eigenvalues)
variance_pct = [(e / total_inertia) * 100 for e in eigenvalues]
cumulative_pct = np.cumsum(variance_pct)

for i, (var, cum) in enumerate(zip(variance_pct, cumulative_pct)):
    print(f"Dimension {i+1}: {var:.2f}% (Cumulative: {cum:.2f}%)")

# Individual coordinates in MCA space
coords = mca.row_coordinates(X)
coords.index = df['id']

# Save coordinates
coords.to_excel('coordenadas_MCA.xlsx')
print(f"\nCoordinates saved: coordenadas_MCA.xlsx")

# === PLOTS (ENGLISH) ===

# 1. Scree plot
fig, ax = plt.subplots(figsize=(10, 6))
dims = range(1, len(eigenvalues) + 1)

ax.bar(dims, variance_pct, alpha=0.7, label='Individual')
ax.plot(dims, cumulative_pct, 'ro-', label='Cumulative')
ax.set_xlabel('Dimension')
ax.set_ylabel('Explained Variance (%)')
ax.set_title('Scree Plot - MCA')
ax.legend()
ax.set_xticks(dims)
plt.tight_layout()
plt.savefig('scree_plot.png', dpi=150)
print("Plot saved: scree_plot.png")

# 2. Individuals map (Dim 1 vs Dim 2)
fig, ax = plt.subplots(figsize=(10, 8))
ax.scatter(coords[0], coords[1], alpha=0.5, s=30)
ax.axhline(y=0, color='gray', linestyle='--', linewidth=0.5)
ax.axvline(x=0, color='gray', linestyle='--', linewidth=0.5)
ax.set_xlabel(f'Dimension 1 ({variance_pct[0]:.1f}%)')
ax.set_ylabel(f'Dimension 2 ({variance_pct[1]:.1f}%)')
ax.set_title('MCA - Participants Map')
plt.tight_layout()
plt.savefig('mapa_individuos.png', dpi=150)
print("Plot saved: mapa_individuos.png")

# 3. Variables map
col_coords = mca.column_coordinates(X)
fig, ax = plt.subplots(figsize=(14, 10))

# Translation dictionary (Portuguese -> English)
# Format: 'original__value': 'English label'
translation = {
    # Areas of practice - presence (1)
    'area_ambulatorio__1': 'Outpatient clinic',
    'area_ps_emergencia__1': 'Emergency department',
    'area_enfermaria__1': 'Inpatient ward',
    'area_neonatologia__1': 'NICU',
    'area_uti_pediatrica__1': 'PICU',
    'area_outra__1': 'Other practice area',
    # Areas of practice - absence (0)
    'area_ambulatorio__0': 'No outpatient',
    'area_ps_emergencia__0': 'No emergency',
    'area_enfermaria__0': 'No inpatient',
    'area_neonatologia__0': 'No NICU',
    'area_uti_pediatrica__0': 'No PICU',
    'area_outra__0': 'No other area',
    # Causes of early weaning - presence (1)
    'Impressão da mãe de baixa produção de leite__1': 'Low milk perception',
    'Retorno ao trabalho/estudos__1': 'Return to work',
    'Falta de rede de apoio e incentivo à amamentação__1': 'Lack of support',
    'Técnica e manejo do aleitamento materno__1': 'Poor technique',
    'Fissuras e complicações na mama__1': 'Nipple complications',
    'Desconhecimento das vantagens da amamentação__1': 'Lack of knowledge',
    'Alteração da estética da mama__1': 'Aesthetic concerns',
    'Outros__1': 'Other causes',
    # Causes of early weaning - absence (0)
    'Impressão da mãe de baixa produção de leite__0': 'No low milk perception',
    'Retorno ao trabalho/estudos__0': 'No work return',
    'Falta de rede de apoio e incentivo à amamentação__0': 'No lack of support',
    'Técnica e manejo do aleitamento materno__0': 'No poor technique',
    'Fissuras e complicações na mama__0': 'No nipple complications',
    'Desconhecimento das vantagens da amamentação__0': 'No lack of knowledge',
    'Alteração da estética da mama__0': 'No aesthetic concerns',
    'Outros__0': 'No other causes'
}

for idx, row in col_coords.iterrows():
    original = str(idx)
    # Only show positive categories (presence = 1), skip absence (0)
    if original.endswith('__0'):
        continue
    ax.scatter(row[0], row[1], s=50)
    label = translation.get(original, original)
    ax.annotate(label, (row[0], row[1]), fontsize=8, alpha=0.9)

ax.axhline(y=0, color='gray', linestyle='--', linewidth=0.5)
ax.axvline(x=0, color='gray', linestyle='--', linewidth=0.5)
ax.set_xlabel(f'Dimension 1 ({variance_pct[0]:.1f}%)')
ax.set_ylabel(f'Dimension 2 ({variance_pct[1]:.1f}%)')
ax.set_title('MCA - Variables Map')
plt.tight_layout()
plt.savefig('mapa_variaveis.png', dpi=150)
print("Plot saved: mapa_variaveis.png")

print("\n=== MCA COMPLETED ===")
