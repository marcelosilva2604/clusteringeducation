import pandas as pd
import matplotlib.pyplot as plt
import os

# Criar pasta voce_e se nao existir
os.makedirs('voce_e', exist_ok=True)

# Carregar os dois arquivos
df_csv = pd.read_csv('Planilha_Congresso Pediatria_MODIFICADO_out.csv')
df_xlsx = pd.read_excel('Planilha_Congresso Pediatria_MODIFICADO_out.xlsx', sheet_name='Sheet1')

col = 'Você é:'

# Iniciar conteudo do markdown
md = []
md.append('# Analise da Coluna: Voce e')
md.append('Congresso de Pediatria - Dra Lelia\n')

print('='*60)
print('VERIFICACAO DA COLUNA: Voce e:')
print('='*60)

# 1. Comparacao CSV vs XLSX
print('\n=== 1. COMPARACAO CSV vs XLSX ===')
md.append('## 1. Comparacao CSV vs XLSX\n')

diferencas = []
for i in range(len(df_csv)):
    csv_val = str(df_csv.iloc[i][col]).strip()
    xlsx_val = str(df_xlsx.iloc[i][col]).strip()
    if csv_val != xlsx_val:
        diferencas.append({'Linha': i + 1, 'CSV': csv_val, 'XLSX': xlsx_val})

print(f'Total de linhas: {len(df_csv)}')
print(f'Diferencas: {len(diferencas)}')

md.append(f'- Total de linhas: {len(df_csv)}')
md.append(f'- Diferencas encontradas: {len(diferencas)}')

if len(diferencas) == 0:
    print('CSV e XLSX BATEM 100%!')
    md.append('- **CSV e XLSX BATEM 100%!**\n')
else:
    for d in diferencas:
        print(f"  Linha {d['Linha']}: CSV={d['CSV']} vs XLSX={d['XLSX']}")
        md.append(f"  - Linha {d['Linha']}: CSV={d['CSV']} vs XLSX={d['XLSX']}")

# 2. Valores nulos
print('\n=== 2. VALORES NULOS ===')
md.append('## 2. Valores Nulos\n')

nulos = df_csv[col].isna().sum()
print(f'Nulos: {nulos}')
md.append(f'- Valores nulos: {nulos}')

if nulos == 0:
    print('NENHUM VALOR NULO!')
    md.append('- **NENHUM VALOR NULO!**\n')
else:
    print(f'{nulos} valores nulos encontrados')
    md.append(f'- {nulos} valores nulos encontrados\n')

# 3. Analise da coluna
dados = df_csv[col]
print('\n=== 3. ANALISE DA COLUNA ===')
md.append('## 3. Analise da Coluna\n')

print(f'Total:          {len(dados)}')
print(f'Valores unicos: {list(dados.unique())}')

md.append(f'- Total: {len(dados)}')
md.append(f'- Valores unicos: {dados.nunique()}')
md.append(f'- Categorias: {list(dados.unique())}\n')

# 4. Distribuicao
contagem = dados.value_counts()
print('\n=== 4. DISTRIBUICAO ===')
md.append('## 4. Distribuicao\n')

md.append('| Categoria | Quantidade | Porcentagem |')
md.append('|-----------|------------|-------------|')

for valor, qtd in contagem.items():
    pct = (qtd / len(dados)) * 100
    print(f'{valor}: {qtd} ({pct:.1f}%)')
    md.append(f'| {valor} | {qtd} | {pct:.1f}% |')

print(f'\nTOTAL: {contagem.sum()} (deve ser {len(df_csv)})')
md.append(f'\n**TOTAL: {contagem.sum()}**\n')

# 5. Cruzamento com SEXO
print('\n=== 5. VOCE E x SEXO ===')
md.append('## 5. Cruzamento: Voce e x SEXO\n')

cross = pd.crosstab(df_csv[col], df_csv['SEXO'], margins=True)
print(cross)

md.append('| Voce e | F | M | Total |')
md.append('|--------|---|---|-------|')
for idx in cross.index:
    row = cross.loc[idx]
    md.append(f'| {idx} | {row.get("F", 0)} | {row.get("M", 0)} | {row.get("All", 0)} |')

md.append('')

# 6. Idade por categoria
print('\n=== 6. IDADE POR CATEGORIA ===')
md.append('## 6. Idade por Categoria\n')

idade_por_cat = df_csv.groupby(col)['Idade'].agg(['mean', 'median', 'min', 'max', 'count'])
idade_por_cat.columns = ['Media', 'Mediana', 'Min', 'Max', 'N']
print(idade_por_cat.round(1))

md.append('| Categoria | Media | Mediana | Min | Max | N |')
md.append('|-----------|-------|---------|-----|-----|---|')
for idx, row in idade_por_cat.iterrows():
    md.append(f'| {idx} | {row["Media"]:.1f} | {row["Mediana"]:.0f} | {row["Min"]:.0f} | {row["Max"]:.0f} | {row["N"]:.0f} |')

md.append('')

# 7. Graficos
print('\n=== 7. GERANDO GRAFICOS ===')
md.append('## 7. Graficos\n')

fig, axes = plt.subplots(1, 2, figsize=(14, 6))

cores = ['#FF6B6B', '#4ECDC4', '#45B7D1']
labels = ['Não tenho filho(s)', 'Mãe', 'Pai']
valores = [contagem.get('Não tenho filho (s)', 0), contagem.get('Mãe', 0), contagem.get('Pai', 0)]

# Grafico de Barras
bars = axes[0].bar(labels, valores, color=cores, edgecolor='black')
axes[0].set_title(f'Distribuicao: Voce e (Total: {sum(valores)})', fontsize=14, fontweight='bold')
axes[0].set_ylabel('Frequencia')
for bar, val in zip(bars, valores):
    axes[0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 3, str(val), ha='center', fontweight='bold', fontsize=12)
axes[0].grid(axis='y', alpha=0.3)
axes[0].set_ylim(0, max(valores) * 1.15)

# Grafico de Pizza
axes[1].pie(valores, labels=labels, autopct='%1.1f%%', colors=cores, startangle=90, explode=[0.02, 0.02, 0.02])
axes[1].set_title(f'Proporcao: Voce e (Total: {sum(valores)})', fontsize=14, fontweight='bold')

plt.tight_layout()
plt.savefig('voce_e/graficos_voce_e.png', dpi=150)
print('Grafico salvo em: voce_e/graficos_voce_e.png')

md.append('![Graficos Voce e](graficos_voce_e.png)\n')

# Salvar arquivo markdown
with open('voce_e/analise_voce_e.md', 'w', encoding='utf-8') as f:
    f.write('\n'.join(md))

print('Relatorio salvo em: voce_e/analise_voce_e.md')
print('='*60)

plt.show()
