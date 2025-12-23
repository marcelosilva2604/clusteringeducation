import pandas as pd
import matplotlib.pyplot as plt
import os

# Criar pasta sexo se nao existir
os.makedirs('sexo', exist_ok=True)

# Carregar os dois arquivos
df_csv = pd.read_csv('Planilha_Congresso Pediatria_MODIFICADO_out.csv')
df_xlsx = pd.read_excel('Planilha_Congresso Pediatria_MODIFICADO_out.xlsx', sheet_name='Sheet1')

# Iniciar conteudo do markdown
md = []
md.append('# Analise da Coluna SEXO')
md.append('Congresso de Pediatria - Dra Lelia\n')

print('='*60)
print('VERIFICACAO DA COLUNA SEXO')
print('='*60)

# 1. Comparacao CSV vs XLSX
print('\n=== 1. COMPARACAO CSV vs XLSX ===')
md.append('## 1. Comparacao CSV vs XLSX\n')

diferencas = []
for i in range(len(df_csv)):
    csv_val = str(df_csv.iloc[i]['SEXO']).strip()
    xlsx_val = str(df_xlsx.iloc[i]['SEXO']).strip()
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

nulos = df_csv['SEXO'].isna().sum()
print(f'Nulos: {nulos}')
md.append(f'- Valores nulos: {nulos}')

if nulos == 0:
    print('NENHUM VALOR NULO!')
    md.append('- **NENHUM VALOR NULO!**\n')
else:
    print(f'{nulos} valores nulos encontrados')
    md.append(f'- {nulos} valores nulos encontrados\n')

# 3. Analise da coluna
sexo = df_csv['SEXO']
print('\n=== 3. ANALISE DA COLUNA SEXO ===')
md.append('## 3. Analise da Coluna SEXO\n')

print(f'Total:          {len(sexo)}')
print(f'Valores unicos: {list(sexo.unique())}')

md.append(f'- Total: {len(sexo)}')
md.append(f'- Valores unicos: {list(sexo.unique())}\n')

# 4. Distribuicao
contagem = sexo.value_counts()
print('\n=== 4. DISTRIBUICAO ===')
md.append('## 4. Distribuicao\n')

md.append('| Sexo | Quantidade | Porcentagem |')
md.append('|------|------------|-------------|')

for valor, qtd in contagem.items():
    pct = (qtd / len(sexo)) * 100
    nome = 'Feminino' if valor == 'F' else 'Masculino'
    print(f'{valor} ({nome}): {qtd} ({pct:.1f}%)')
    md.append(f'| {valor} ({nome}) | {qtd} | {pct:.1f}% |')

proporcao = contagem["F"]/contagem["M"]
print(f'\nProporcao F/M: {proporcao:.1f}:1')
print(f'TOTAL: {contagem.sum()} (deve ser {len(df_csv)})')

md.append(f'\n- **Proporcao F/M: {proporcao:.1f}:1**')
md.append(f'- **TOTAL: {contagem.sum()}**\n')

# 5. Cruzamentos
print('\n=== 5. SEXO x VOCE E ===')
md.append('## 5. Cruzamento: SEXO x Voce e\n')

cross = pd.crosstab(df_csv['SEXO'], df_csv['Você é:'], margins=True)
print(cross)

md.append('| SEXO | Mãe | Não tenho filho(s) | Pai | Total |')
md.append('|------|-----|-------------------|-----|-------|')
for idx in cross.index:
    row = cross.loc[idx]
    md.append(f'| {idx} | {row.get("Mãe", 0)} | {row.get("Não tenho filho (s)", 0)} | {row.get("Pai", 0)} | {row.get("All", 0)} |')

md.append('')

# 6. Idade por sexo
print('\n=== 6. IDADE MEDIA POR SEXO ===')
md.append('## 6. Idade por Sexo\n')

idade_por_sexo = df_csv.groupby('SEXO')['Idade'].agg(['mean', 'median', 'min', 'max', 'count'])
idade_por_sexo.columns = ['Media', 'Mediana', 'Min', 'Max', 'N']
print(idade_por_sexo.round(1))

md.append('| Sexo | Media | Mediana | Min | Max | N |')
md.append('|------|-------|---------|-----|-----|---|')
for idx, row in idade_por_sexo.iterrows():
    nome = 'Feminino' if idx == 'F' else 'Masculino'
    md.append(f'| {idx} ({nome}) | {row["Media"]:.1f} | {row["Mediana"]:.0f} | {row["Min"]:.0f} | {row["Max"]:.0f} | {row["N"]:.0f} |')

md.append('')

# 7. Graficos
print('\n=== 7. GERANDO GRAFICOS ===')
md.append('## 7. Graficos\n')

fig, axes = plt.subplots(1, 2, figsize=(12, 5))

cores = ['#FF69B4', '#4169E1']  # Rosa e Azul
labels = ['Feminino (F)', 'Masculino (M)']

# Grafico de Barras
bars = axes[0].bar(labels, contagem.values, color=cores, edgecolor='black')
axes[0].set_title(f'Distribuicao por Sexo (Total: {contagem.sum()})', fontsize=14, fontweight='bold')
axes[0].set_ylabel('Frequencia')
for bar, val in zip(bars, contagem.values):
    axes[0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 3, str(val), ha='center', fontweight='bold', fontsize=12)
axes[0].grid(axis='y', alpha=0.3)
axes[0].set_ylim(0, max(contagem.values) * 1.15)

# Grafico de Pizza
axes[1].pie(contagem.values, labels=labels, autopct='%1.1f%%', colors=cores, startangle=90, explode=[0.02, 0.02])
axes[1].set_title(f'Proporcao por Sexo (Total: {contagem.sum()})', fontsize=14, fontweight='bold')

plt.tight_layout()
plt.savefig('sexo/graficos_sexo.png', dpi=150)
print('Grafico salvo em: sexo/graficos_sexo.png')

md.append('![Graficos de Sexo](graficos_sexo.png)\n')

# Salvar arquivo markdown
with open('sexo/analise_sexo.md', 'w', encoding='utf-8') as f:
    f.write('\n'.join(md))

print('Relatorio salvo em: sexo/analise_sexo.md')
print('='*60)

plt.show()
