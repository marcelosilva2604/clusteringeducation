import pandas as pd
import matplotlib.pyplot as plt
import os

# Criar pasta se nao existir
os.makedirs('idade_introducao', exist_ok=True)

# Carregar os dois arquivos
df_csv = pd.read_csv('Planilha_Congresso Pediatria_MODIFICADO_out.csv')
df_xlsx = pd.read_excel('Planilha_Congresso Pediatria_MODIFICADO_out.xlsx', sheet_name='Sheet1')

col = 'Qual é a idade média do lactente que as mães introduzem outros líquidos ou leite, segundo sua prática'

# Iniciar conteudo do markdown
md = []
md.append('# Analise da Coluna: Idade Media de Introducao de Outros Liquidos')
md.append('Congresso de Pediatria - Dra Lelia\n')

print('='*60)
print('VERIFICACAO DA COLUNA: Idade Media Introducao Liquidos')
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

# 3. Analise da coluna
dados = df_csv[col]
print('\n=== 3. ANALISE DA COLUNA ===')
md.append('## 3. Analise da Coluna\n')

print(f'Total:          {len(dados)}')
print(f'Valores unicos: {dados.nunique()}')

md.append(f'- Total: {len(dados)}')
md.append(f'- Valores unicos: {dados.nunique()}\n')

# 4. Distribuicao - ordenar por faixa etaria logica
print('\n=== 4. DISTRIBUICAO ===')
md.append('## 4. Distribuicao\n')

# Ordem logica das faixas
ordem = ['<1mês', '1-2 meses', '3- 4 meses', '5-6 meses', '> de 6 meses']
contagem = dados.value_counts()

md.append('| Faixa Etaria | Quantidade | Porcentagem |')
md.append('|--------------|------------|-------------|')

total = 0
for faixa in ordem:
    qtd = contagem.get(faixa, 0)
    pct = (qtd / len(dados)) * 100
    print(f'{faixa}: {qtd} ({pct:.1f}%)')
    md.append(f'| {faixa} | {qtd} | {pct:.1f}% |')
    total += qtd

print(f'\nTOTAL: {total} (deve ser {len(df_csv)})')
md.append(f'\n**TOTAL: {total}**\n')

# 5. Analise: introducao precoce vs adequada
print('\n=== 5. INTRODUCAO PRECOCE vs ADEQUADA ===')
md.append('## 5. Introducao Precoce vs Adequada\n')
md.append('*OMS recomenda aleitamento materno exclusivo ate 6 meses*\n')

precoce = contagem.get('<1mês', 0) + contagem.get('1-2 meses', 0) + contagem.get('3- 4 meses', 0) + contagem.get('5-6 meses', 0)
adequada = contagem.get('> de 6 meses', 0)

print(f'Introducao PRECOCE (<6 meses): {precoce} ({precoce/len(dados)*100:.1f}%)')
print(f'Introducao ADEQUADA (>6 meses): {adequada} ({adequada/len(dados)*100:.1f}%)')

md.append('| Classificacao | Quantidade | Porcentagem |')
md.append('|---------------|------------|-------------|')
md.append(f'| Precoce (<6 meses) | {precoce} | {precoce/len(dados)*100:.1f}% |')
md.append(f'| Adequada (>6 meses) | {adequada} | {adequada/len(dados)*100:.1f}% |')
md.append('')

# 6. Graficos
print('\n=== 6. GERANDO GRAFICOS ===')
md.append('## 6. Graficos\n')

fig, axes = plt.subplots(1, 2, figsize=(14, 6))

# Grafico 1: Barras por faixa
cores = ['#FF6B6B', '#FFEAA7', '#4ECDC4', '#45B7D1', '#96CEB4']
valores = [contagem.get(f, 0) for f in ordem]
labels_curtos = ['<1 mes', '1-2 meses', '3-4 meses', '5-6 meses', '>6 meses']

bars = axes[0].bar(labels_curtos, valores, color=cores, edgecolor='black')
axes[0].set_title(f'Idade de Introducao de Outros Liquidos (Total: {len(dados)})', fontsize=14, fontweight='bold')
axes[0].set_xlabel('Faixa Etaria')
axes[0].set_ylabel('Frequencia')
for bar, val in zip(bars, valores):
    axes[0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1, str(val), ha='center', fontweight='bold')
axes[0].grid(axis='y', alpha=0.3)

# Grafico 2: Pizza precoce vs adequada
cores2 = ['#FF6B6B', '#96CEB4']
labels2 = ['Precoce (<6m)', 'Adequada (>6m)']
valores2 = [precoce, adequada]
axes[1].pie(valores2, labels=labels2, autopct='%1.1f%%', colors=cores2, startangle=90, explode=[0.02, 0.02])
axes[1].set_title(f'Precoce vs Adequada (Total: {len(dados)})', fontsize=14, fontweight='bold')

plt.tight_layout()
plt.savefig('idade_introducao/graficos_idade_introducao.png', dpi=150)
print('Grafico salvo em: idade_introducao/graficos_idade_introducao.png')

md.append('![Graficos Idade Introducao](graficos_idade_introducao.png)\n')

# Salvar arquivo markdown
with open('idade_introducao/analise_idade_introducao.md', 'w', encoding='utf-8') as f:
    f.write('\n'.join(md))

print('Relatorio salvo em: idade_introducao/analise_idade_introducao.md')
print('='*60)

plt.show()
