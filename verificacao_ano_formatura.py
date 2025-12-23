import pandas as pd
import matplotlib.pyplot as plt
import os

# Criar pasta se nao existir
os.makedirs('ano_formatura', exist_ok=True)

# Carregar os dois arquivos
df_csv = pd.read_csv('Planilha_Congresso Pediatria_MODIFICADO_out.csv')
df_xlsx = pd.read_excel('Planilha_Congresso Pediatria_MODIFICADO_out.xlsx', sheet_name='Sheet1')

col = 'Ano de formatura da graduação de Medicina'

# Iniciar conteudo do markdown
md = []
md.append('# Analise da Coluna: Ano de Formatura em Medicina')
md.append('Congresso de Pediatria - Dra Lelia\n')

print('='*60)
print('VERIFICACAO DA COLUNA: Ano de Formatura')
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

# 3. Estatisticas
dados = df_csv[col]
print('\n=== 3. ESTATISTICAS DESCRITIVAS ===')
md.append('## 3. Estatisticas Descritivas\n')

stats = [
    f'Total:         {len(dados)}',
    f'Minimo:        {dados.min()}',
    f'Maximo:        {dados.max()}',
    f'Range:         {dados.max() - dados.min()} anos',
    f'Media:         {dados.mean():.1f}',
    f'Mediana:       {dados.median():.0f}',
    f'Moda:          {dados.mode().values[0]}',
    f'Desvio padrao: {dados.std():.1f} anos',
]

for s in stats:
    print(s)
    md.append(f'- {s}')

md.append('')

# 4. Quartis
print('\n=== 4. QUARTIS ===')
md.append('## 4. Quartis\n')

quartis = [
    f'Q1 (25%):  {dados.quantile(0.25):.0f}',
    f'Q2 (50%):  {dados.quantile(0.50):.0f}',
    f'Q3 (75%):  {dados.quantile(0.75):.0f}',
]

for q in quartis:
    print(q)
    md.append(f'- {q}')

md.append('')

# 5. Distribuicao por decada
print('\n=== 5. DISTRIBUICAO POR DECADA ===')
md.append('## 5. Distribuicao por Decada\n')

bins = [1970, 1980, 1990, 2000, 2010, 2020, 2030]
labels = ['1970s', '1980s', '1990s', '2000s', '2010s', '2020s']
df_csv['Decada_formatura'] = pd.cut(df_csv[col], bins=bins, labels=labels, right=False)
decadas = df_csv['Decada_formatura'].value_counts().sort_index()

md.append('| Decada | Quantidade | Porcentagem |')
md.append('|--------|------------|-------------|')

for decada, qtd in decadas.items():
    pct = (qtd / len(df_csv)) * 100
    print(f'{decada}: {qtd} ({pct:.1f}%)')
    md.append(f'| {decada} | {qtd} | {pct:.1f}% |')

print(f'\nTOTAL: {decadas.sum()} (deve ser {len(df_csv)})')
md.append(f'\n**TOTAL: {decadas.sum()}**\n')

# 6. Frequencia por ano
print('\n=== 6. FREQUENCIA POR ANO (top 10) ===')
md.append('## 6. Frequencia por Ano\n')

freq = dados.value_counts().sort_index()
print(freq.tail(15).to_string())

md.append('| Ano | Quantidade |')
md.append('|-----|------------|')
for ano, qtd in freq.items():
    md.append(f'| {ano} | {qtd} |')

md.append('')

# 7. Cruzamentos
print('\n=== 7. TEMPO DESDE FORMATURA ===')
md.append('## 7. Tempo desde Formatura\n')

df_csv['Tempo_formado'] = 2024 - df_csv[col]
tempo = df_csv['Tempo_formado']

md.append(f'- Media: {tempo.mean():.1f} anos')
md.append(f'- Mediana: {tempo.median():.0f} anos')
md.append(f'- Min: {tempo.min()} anos')
md.append(f'- Max: {tempo.max()} anos\n')

print(f'Media: {tempo.mean():.1f} anos')
print(f'Mediana: {tempo.median():.0f} anos')
print(f'Min: {tempo.min()} anos')
print(f'Max: {tempo.max()} anos')

# 8. Graficos
print('\n=== 8. GERANDO GRAFICOS ===')
md.append('## 8. Graficos\n')

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# Histograma
axes[0, 0].hist(dados, bins=25, edgecolor='black', color='steelblue', alpha=0.7)
axes[0, 0].axvline(dados.mean(), color='red', linestyle='--', linewidth=2, label=f'Media: {dados.mean():.0f}')
axes[0, 0].axvline(dados.median(), color='green', linestyle='--', linewidth=2, label=f'Mediana: {dados.median():.0f}')
axes[0, 0].set_title('Histograma - Ano de Formatura', fontsize=14, fontweight='bold')
axes[0, 0].set_xlabel('Ano')
axes[0, 0].set_ylabel('Frequencia')
axes[0, 0].legend()
axes[0, 0].grid(axis='y', alpha=0.3)

# Boxplot
bp = axes[0, 1].boxplot(dados, vert=True, patch_artist=True)
bp['boxes'][0].set_facecolor('steelblue')
axes[0, 1].set_title('Boxplot - Ano de Formatura', fontsize=14, fontweight='bold')
axes[0, 1].set_ylabel('Ano')
axes[0, 1].grid(axis='y', alpha=0.3)

# Barras por decada
cores = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD']
bars = axes[1, 0].bar(decadas.index.astype(str), decadas.values, color=cores, edgecolor='black')
axes[1, 0].set_title(f'Distribuicao por Decada (Total: {decadas.sum()})', fontsize=14, fontweight='bold')
axes[1, 0].set_xlabel('Decada')
axes[1, 0].set_ylabel('Frequencia')
for bar, val in zip(bars, decadas.values):
    axes[1, 0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 2, str(val), ha='center', fontweight='bold')
axes[1, 0].grid(axis='y', alpha=0.3)

# Pizza
axes[1, 1].pie(decadas.values, labels=decadas.index.astype(str), autopct='%1.1f%%', colors=cores, startangle=90, explode=[0.02]*len(decadas))
axes[1, 1].set_title(f'Proporcao por Decada (Total: {decadas.sum()})', fontsize=14, fontweight='bold')

plt.tight_layout()
plt.savefig('ano_formatura/graficos_ano_formatura.png', dpi=150)
print('Grafico salvo em: ano_formatura/graficos_ano_formatura.png')

md.append('![Graficos Ano Formatura](graficos_ano_formatura.png)\n')

# Salvar arquivo markdown
with open('ano_formatura/analise_ano_formatura.md', 'w', encoding='utf-8') as f:
    f.write('\n'.join(md))

print('Relatorio salvo em: ano_formatura/analise_ano_formatura.md')
print('='*60)

plt.show()
