import pandas as pd
import matplotlib.pyplot as plt
import os

# Criar pasta idade se nao existir
os.makedirs('idade', exist_ok=True)

# Carregar os dois arquivos
df_csv = pd.read_csv('Planilha_Congresso Pediatria_MODIFICADO_out.csv')
df_xlsx = pd.read_excel('Planilha_Congresso Pediatria_MODIFICADO_out.xlsx', sheet_name='Sheet1')

# Iniciar conteudo do markdown
md = []
md.append('# Analise da Coluna Idade')
md.append('Congresso de Pediatria - Dra Lelia\n')

print('='*60)
print('VERIFICACAO DA COLUNA IDADE')
print('='*60)

# 1. Comparacao CSV vs XLSX
print('\n=== 1. COMPARACAO CSV vs XLSX ===')
md.append('## 1. Comparacao CSV vs XLSX\n')

diferencas = []
for i in range(len(df_csv)):
    csv_val = str(df_csv.iloc[i]['Idade']).strip()
    xlsx_val = str(df_xlsx.iloc[i]['Idade']).strip()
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

nulos = df_csv['Idade'].isna().sum()
print(f'Nulos: {nulos}')
md.append(f'- Valores nulos: {nulos}')

if nulos == 0:
    print('NENHUM VALOR NULO!')
    md.append('- **NENHUM VALOR NULO!**\n')
else:
    print(f'{nulos} valores nulos encontrados')
    md.append(f'- {nulos} valores nulos encontrados\n')

# 3. Estatisticas
idade = df_csv['Idade']
print('\n=== 3. ESTATISTICAS DESCRITIVAS ===')
md.append('## 3. Estatisticas Descritivas\n')

stats = [
    f'Total:         {len(idade)}',
    f'Minimo:        {idade.min()} anos',
    f'Maximo:        {idade.max()} anos',
    f'Range:         {idade.max() - idade.min()} anos',
    f'Media:         {idade.mean():.1f} anos',
    f'Mediana:       {idade.median():.0f} anos',
    f'Moda:          {idade.mode().values[0]} anos',
    f'Desvio padrao: {idade.std():.1f} anos',
]

for s in stats:
    print(s)
    md.append(f'- {s}')

md.append('')

# 4. Quartis
print('\n=== 4. QUARTIS ===')
md.append('## 4. Quartis\n')

quartis = [
    f'Q1 (25%):  {idade.quantile(0.25):.0f} anos',
    f'Q2 (50%):  {idade.quantile(0.50):.0f} anos',
    f'Q3 (75%):  {idade.quantile(0.75):.0f} anos',
]

for q in quartis:
    print(q)
    md.append(f'- {q}')

md.append('')

# 5. Distribuicao por faixa etaria
print('\n=== 5. DISTRIBUICAO POR FAIXA ETARIA ===')
md.append('## 5. Distribuicao por Faixa Etaria\n')

bins = [0, 30, 40, 50, 60, 70, 100]
labels = ['<30', '30-39', '40-49', '50-59', '60-69', '70+']
df_csv['Faixa_etaria'] = pd.cut(df_csv['Idade'], bins=bins, labels=labels, right=False)
faixas = df_csv['Faixa_etaria'].value_counts().sort_index()

md.append('| Faixa Etaria | Quantidade | Porcentagem |')
md.append('|--------------|------------|-------------|')

for faixa, qtd in faixas.items():
    pct = (qtd / len(df_csv)) * 100
    print(f'{faixa}: {qtd} ({pct:.1f}%)')
    md.append(f'| {faixa} | {qtd} | {pct:.1f}% |')

print(f'\nTOTAL: {faixas.sum()} (deve ser {len(df_csv)})')
md.append(f'\n**TOTAL: {faixas.sum()}**\n')

# 6. Frequencia por idade
print('\n=== 6. FREQUENCIA POR IDADE ===')
md.append('## 6. Frequencia por Idade\n')

freq = idade.value_counts().sort_index()
print(freq.to_string())

md.append('| Idade | Quantidade |')
md.append('|-------|------------|')
for i, qtd in freq.items():
    md.append(f'| {i} | {qtd} |')

md.append('')

# 7. Graficos
print('\n=== 7. GERANDO GRAFICOS ===')
md.append('## 7. Graficos\n')

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# Histograma
axes[0, 0].hist(idade, bins=20, edgecolor='black', color='steelblue', alpha=0.7)
axes[0, 0].axvline(idade.mean(), color='red', linestyle='--', linewidth=2, label=f'Media: {idade.mean():.1f}')
axes[0, 0].axvline(idade.median(), color='green', linestyle='--', linewidth=2, label=f'Mediana: {idade.median():.0f}')
axes[0, 0].set_title('Histograma da Idade', fontsize=14, fontweight='bold')
axes[0, 0].set_xlabel('Idade (anos)')
axes[0, 0].set_ylabel('Frequencia')
axes[0, 0].legend()
axes[0, 0].grid(axis='y', alpha=0.3)

# Boxplot
bp = axes[0, 1].boxplot(idade, vert=True, patch_artist=True)
bp['boxes'][0].set_facecolor('steelblue')
axes[0, 1].set_title('Boxplot da Idade', fontsize=14, fontweight='bold')
axes[0, 1].set_ylabel('Idade (anos)')
axes[0, 1].grid(axis='y', alpha=0.3)

# Barras por faixa etaria
cores = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD']
bars = axes[1, 0].bar(faixas.index.astype(str), faixas.values, color=cores, edgecolor='black')
axes[1, 0].set_title(f'Distribuicao por Faixa Etaria (Total: {faixas.sum()})', fontsize=14, fontweight='bold')
axes[1, 0].set_xlabel('Faixa Etaria')
axes[1, 0].set_ylabel('Frequencia')
for bar, val in zip(bars, faixas.values):
    axes[1, 0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 2, str(val), ha='center', fontweight='bold')
axes[1, 0].grid(axis='y', alpha=0.3)

# Pizza
axes[1, 1].pie(faixas.values, labels=faixas.index.astype(str), autopct='%1.1f%%', colors=cores, startangle=90, explode=[0.02]*len(faixas))
axes[1, 1].set_title(f'Proporcao por Faixa Etaria (Total: {faixas.sum()})', fontsize=14, fontweight='bold')

plt.tight_layout()
plt.savefig('idade/graficos_idade.png', dpi=150)
print('Grafico salvo em: idade/graficos_idade.png')

md.append('![Graficos de Idade](graficos_idade.png)\n')

# Salvar arquivo markdown
with open('idade/analise_idade.md', 'w', encoding='utf-8') as f:
    f.write('\n'.join(md))

print('Relatorio salvo em: idade/analise_idade.md')
print('='*60)

plt.show()
