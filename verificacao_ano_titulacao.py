import pandas as pd
import matplotlib.pyplot as plt
import os

# Criar pasta se nao existir
os.makedirs('ano_titulacao', exist_ok=True)

# Carregar os dois arquivos
df_csv = pd.read_csv('Planilha_Congresso Pediatria_MODIFICADO_out.csv')
df_xlsx = pd.read_excel('Planilha_Congresso Pediatria_MODIFICADO_out.xlsx', sheet_name='Sheet1')

col = 'Ano de titulação como especialista em Pediatria'

# Iniciar conteudo do markdown
md = []
md.append('# Analise da Coluna: Ano de Titulacao como Especialista em Pediatria')
md.append('Congresso de Pediatria - Dra Lelia\n')

print('='*60)
print('VERIFICACAO DA COLUNA: Ano de Titulacao')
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

# 2. Valores nulos
print('\n=== 2. VALORES NULOS ===')
md.append('## 2. Valores Nulos\n')

nulos = df_csv[col].isna().sum()
print(f'Nulos: {nulos}')
md.append(f'- Valores nulos: {nulos}')

if nulos == 0:
    print('NENHUM VALOR NULO!')
    md.append('- **NENHUM VALOR NULO!**\n')

# 3. Separar quem tem e quem nao tem titulo
print('\n=== 3. DISTRIBUICAO GERAL ===')
md.append('## 3. Distribuicao Geral\n')

# Identificar quem tem titulo (valor numerico)
def tem_titulo(val):
    try:
        int(val)
        return True
    except:
        return False

df_csv['Tem_titulo'] = df_csv[col].apply(tem_titulo)
com_titulo = df_csv[df_csv['Tem_titulo'] == True]
sem_titulo = df_csv[df_csv['Tem_titulo'] == False]

print(f'COM titulo: {len(com_titulo)} ({len(com_titulo)/len(df_csv)*100:.1f}%)')
print(f'SEM titulo: {len(sem_titulo)} ({len(sem_titulo)/len(df_csv)*100:.1f}%)')

md.append('| Situacao | Quantidade | Porcentagem |')
md.append('|----------|------------|-------------|')
md.append(f'| Com titulo | {len(com_titulo)} | {len(com_titulo)/len(df_csv)*100:.1f}% |')
md.append(f'| Sem titulo | {len(sem_titulo)} | {len(sem_titulo)/len(df_csv)*100:.1f}% |')
md.append(f'\n**TOTAL: {len(df_csv)}**\n')

# 4. Detalhamento dos SEM titulo
print('\n=== 4. SEM TITULO - DETALHAMENTO ===')
md.append('## 4. Sem Titulo - Detalhamento\n')

sem_titulo_dist = sem_titulo[col].value_counts()
md.append('| Categoria | Quantidade | Porcentagem |')
md.append('|-----------|------------|-------------|')

for cat, qtd in sem_titulo_dist.items():
    pct = (qtd / len(sem_titulo)) * 100
    print(f'{cat}: {qtd} ({pct:.1f}%)')
    md.append(f'| {cat} | {qtd} | {pct:.1f}% |')

md.append('')

# 5. Estatisticas dos COM titulo
print('\n=== 5. COM TITULO - ESTATISTICAS ===')
md.append('## 5. Com Titulo - Estatisticas\n')

anos = com_titulo[col].astype(int)
print(f'Total:   {len(anos)}')
print(f'Minimo:  {anos.min()}')
print(f'Maximo:  {anos.max()}')
print(f'Media:   {anos.mean():.1f}')
print(f'Mediana: {anos.median():.0f}')
print(f'Moda:    {anos.mode().values[0]}')

md.append(f'- Total: {len(anos)}')
md.append(f'- Minimo: {anos.min()}')
md.append(f'- Maximo: {anos.max()}')
md.append(f'- Media: {anos.mean():.1f}')
md.append(f'- Mediana: {anos.median():.0f}')
md.append(f'- Moda: {anos.mode().values[0]}\n')

# 6. Distribuicao por decada (dos com titulo)
print('\n=== 6. COM TITULO - POR DECADA ===')
md.append('## 6. Com Titulo - Por Decada\n')

bins = [1970, 1980, 1990, 2000, 2010, 2020, 2030]
labels = ['1970s', '1980s', '1990s', '2000s', '2010s', '2020s']
com_titulo_copy = com_titulo.copy()
com_titulo_copy['Decada'] = pd.cut(anos, bins=bins, labels=labels, right=False)
decadas = com_titulo_copy['Decada'].value_counts().sort_index()

md.append('| Decada | Quantidade | Porcentagem |')
md.append('|--------|------------|-------------|')

for decada, qtd in decadas.items():
    pct = (qtd / len(com_titulo)) * 100
    print(f'{decada}: {qtd} ({pct:.1f}%)')
    md.append(f'| {decada} | {qtd} | {pct:.1f}% |')

md.append('')

# 7. Graficos
print('\n=== 7. GERANDO GRAFICOS ===')
md.append('## 7. Graficos\n')

fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# Grafico 1: Com titulo vs Sem titulo
cores1 = ['#4ECDC4', '#FF6B6B']
labels1 = ['Com titulo', 'Sem titulo']
valores1 = [len(com_titulo), len(sem_titulo)]
axes[0, 0].pie(valores1, labels=labels1, autopct='%1.1f%%', colors=cores1, startangle=90, explode=[0.02, 0.02])
axes[0, 0].set_title(f'Com Titulo vs Sem Titulo (Total: {len(df_csv)})', fontsize=14, fontweight='bold')

# Grafico 2: Detalhamento sem titulo
cores2 = ['#45B7D1', '#96CEB4']
bars2 = axes[0, 1].bar(sem_titulo_dist.index, sem_titulo_dist.values, color=cores2, edgecolor='black')
axes[0, 1].set_title(f'Sem Titulo - Detalhamento (Total: {len(sem_titulo)})', fontsize=14, fontweight='bold')
axes[0, 1].set_ylabel('Frequencia')
for bar, val in zip(bars2, sem_titulo_dist.values):
    axes[0, 1].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1, str(val), ha='center', fontweight='bold')
axes[0, 1].grid(axis='y', alpha=0.3)

# Grafico 3: Histograma dos anos (com titulo)
axes[1, 0].hist(anos, bins=20, edgecolor='black', color='steelblue', alpha=0.7)
axes[1, 0].axvline(anos.mean(), color='red', linestyle='--', linewidth=2, label=f'Media: {anos.mean():.0f}')
axes[1, 0].axvline(anos.median(), color='green', linestyle='--', linewidth=2, label=f'Mediana: {anos.median():.0f}')
axes[1, 0].set_title(f'Ano de Titulacao (Total: {len(anos)})', fontsize=14, fontweight='bold')
axes[1, 0].set_xlabel('Ano')
axes[1, 0].set_ylabel('Frequencia')
axes[1, 0].legend()
axes[1, 0].grid(axis='y', alpha=0.3)

# Grafico 4: Por decada
cores4 = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD']
bars4 = axes[1, 1].bar(decadas.index.astype(str), decadas.values, color=cores4, edgecolor='black')
axes[1, 1].set_title(f'Titulacao por Decada (Total: {len(anos)})', fontsize=14, fontweight='bold')
axes[1, 1].set_xlabel('Decada')
axes[1, 1].set_ylabel('Frequencia')
for bar, val in zip(bars4, decadas.values):
    axes[1, 1].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1, str(val), ha='center', fontweight='bold')
axes[1, 1].grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig('ano_titulacao/graficos_ano_titulacao.png', dpi=150)
print('Grafico salvo em: ano_titulacao/graficos_ano_titulacao.png')

md.append('![Graficos Ano Titulacao](graficos_ano_titulacao.png)\n')

# Salvar arquivo markdown
with open('ano_titulacao/analise_ano_titulacao.md', 'w', encoding='utf-8') as f:
    f.write('\n'.join(md))

print('Relatorio salvo em: ano_titulacao/analise_ano_titulacao.md')
print('='*60)

plt.show()
