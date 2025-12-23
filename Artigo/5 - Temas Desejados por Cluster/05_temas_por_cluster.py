"""
Script 05: Desired Topics Analysis by Cluster
Analyzes open-ended responses about desired educational topics

Input: ../4 - Caracterização dos Clusters/dados_com_clusters.xlsx
Output:
- pie_charts_detailed.png
- anexo_temas_classificados.xlsx (appendix with all responses)
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

# Load data with clusters
df = pd.read_excel('../4 - Caracterização dos Clusters/dados_com_clusters.xlsx')
temas_col = df.columns[9]  # "Qual o(s) tema(s) que desejaria..."

# Categories with keywords (Portuguese)
categorias = {
    'Technique/Management': ['técnica', 'manejo', 'pega', 'posição', 'mamada', 'sucção', 'ordenha'],
    'Complications': ['fissura', 'mastite', 'dor', 'complicaç', 'ingurgitamento', 'abscesso'],
    'Legislation/Work': ['lei', 'legisla', 'trabalho', 'licença', 'CLT', 'direito', 'empresa'],
    'Support Network': ['rede', 'apoio', 'família', 'familiar', 'pai', 'avó', 'parceiro'],
    'Benefits of BF': ['benefício', 'vantagem', 'importância', 'proteção', 'imunidade'],
    'Myths/Misinformation': ['mito', 'fake', 'desinformação', 'influenciador', 'mídia'],
    'Weaning': ['desmame', 'introdução alimentar', 'alimentação complementar'],
    'Milk Production': ['produção', 'pouco leite', 'leite fraco', 'insuficiente', 'hipogalactia'],
    'Expression/Storage': ['ordenha', 'armazenamento', 'banco de leite', 'estoque', 'congelamento'],
    'Tongue-tie': ['freio', 'frênulo', 'língua', 'anquiloglossia', 'frenotomia'],
    'Special Situations': ['prematuro', 'APLV', 'alergia', 'gemelar', 'adoção', 'especial', 'UTI'],
    'Pediatrician Role': ['pediatra', 'papel', 'protagonismo', 'capacitação', 'formação médica'],
    'Mother Education': ['orientação', 'educação', 'pré-natal', 'puérpera', 'gestante'],
    'Mental Health': ['psicológico', 'mental', 'depressão', 'ansiedade', 'emocional', 'stress']
}

def categorize_text(text):
    """Categorize text based on keywords"""
    if pd.isna(text) or str(text).strip() == '':
        return []
    text_lower = str(text).lower()
    found = []
    for cat, keywords in categorias.items():
        for kw in keywords:
            if kw.lower() in text_lower:
                found.append(cat)
                break
    return found if found else ['Other/Unclassified']

# Apply categorization
df['Categories'] = df[temas_col].apply(categorize_text)
df['Categories_str'] = df['Categories'].apply(lambda x: '; '.join(x) if x else '')

# ============================================================
# CREATE APPENDIX TABLE
# ============================================================
appendix_data = []

for cluster in [1, 2, 3]:
    subset = df[df['Cluster'] == cluster]
    for idx, row in subset.iterrows():
        if pd.notna(row[temas_col]) and str(row[temas_col]).strip() != '':
            appendix_data.append({
                'Cluster': cluster,
                'ID': row['id'],
                'Topic_Portuguese': row[temas_col],
                'Category_English': row['Categories_str']
            })

appendix_df = pd.DataFrame(appendix_data)
appendix_df = appendix_df.sort_values(['Cluster', 'ID'])
appendix_df.to_excel('anexo_temas_classificados.xlsx', index=False)
print(f"Appendix saved: anexo_temas_classificados.xlsx ({len(appendix_df)} responses)")

# ============================================================
# COUNT CATEGORIES BY CLUSTER
# ============================================================
def get_cluster_counts(cluster_num):
    subset = df[df['Cluster'] == cluster_num]
    counts = {cat: 0 for cat in list(categorias.keys()) + ['Other/Unclassified']}
    for idx, row in subset.iterrows():
        for cat in row['Categories']:
            counts[cat] += 1
    return counts

print("\n" + "=" * 70)
print("CATEGORIES BY CLUSTER")
print("=" * 70)

cluster_sizes = {1: 111, 2: 44, 3: 135}

for cluster in [1, 2, 3]:
    print(f"\n### Cluster {cluster} (n={cluster_sizes[cluster]}) ###")
    counts = get_cluster_counts(cluster)
    sorted_counts = sorted(counts.items(), key=lambda x: x[1], reverse=True)
    for cat, count in sorted_counts[:5]:
        if count > 0:
            pct = count / cluster_sizes[cluster] * 100
            print(f"  {cat}: {count} ({pct:.1f}%)")

# ============================================================
# PIE CHARTS
# ============================================================
fig, axes = plt.subplots(1, 3, figsize=(18, 6))

cluster_names = ['Cluster 1\n(Young Pediatricians)\nn=111',
                 'Cluster 2\n(Mid-career)\nn=44',
                 'Cluster 3\n(Senior Pediatricians)\nn=135']

colors = plt.cm.Set3(np.linspace(0, 1, 15))

for i, cluster in enumerate([1, 2, 3]):
    counts = get_cluster_counts(cluster)
    filtered = {k: v for k, v in counts.items() if v > 0}
    sorted_items = sorted(filtered.items(), key=lambda x: x[1], reverse=True)

    # Top 7 + group rest
    if len(sorted_items) > 8:
        top_items = sorted_items[:7]
        other_sum = sum([item[1] for item in sorted_items[7:]])
        if other_sum > 0:
            top_items.append(('Other topics', other_sum))
        sorted_items = top_items

    labels = [item[0] for item in sorted_items]
    sizes = [item[1] for item in sorted_items]

    wedges, texts, autotexts = axes[i].pie(
        sizes,
        labels=labels,
        autopct=lambda pct: f'{pct:.0f}%' if pct > 4 else '',
        colors=colors[:len(sizes)],
        startangle=90,
        pctdistance=0.80,
        labeldistance=1.15,
        textprops={'fontsize': 8}
    )

    for autotext in autotexts:
        autotext.set_fontsize(8)
        autotext.set_fontweight('bold')

    axes[i].set_title(cluster_names[i], fontsize=11, fontweight='bold', pad=10)

plt.suptitle('Figure 1. Desired Educational Topics by Pediatrician Profile',
             fontsize=13, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig('pie_charts_detailed.png', dpi=200, bbox_inches='tight', facecolor='white')
print("\nPie charts saved: pie_charts_detailed.png")

print("\n" + "=" * 70)
print("ANALYSIS COMPLETE")
print("=" * 70)
