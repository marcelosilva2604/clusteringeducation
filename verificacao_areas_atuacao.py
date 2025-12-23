import pandas as pd
import matplotlib.pyplot as plt
import os
from collections import Counter

# Criar pasta se nao existir
os.makedirs('areas_atuacao', exist_ok=True)

# Carregar os dois arquivos
df_csv = pd.read_csv('Planilha_Congresso Pediatria_MODIFICADO_out.csv')
df_xlsx = pd.read_excel('Planilha_Congresso Pediatria_MODIFICADO_out.xlsx', sheet_name='Sheet1')

col = 'Você atua principalmente em quais áreas (escolha até 3 opções)'

# Iniciar conteudo do markdown
md = []
md.append('# Analise da Coluna: Areas de Atuacao')
md.append('Congresso de Pediatria - Dra Lelia\n')
md.append('*Pergunta de multipla escolha - cada participante podia escolher ate 3 opcoes*\n')

print('='*60)
print('VERIFICACAO DA COLUNA: Areas de Atuacao')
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

print(f'Total de participantes: {len(df_csv)}')
print(f'Diferencas: {len(diferencas)}')

md.append(f'- Total de participantes: {len(df_csv)}')
md.append(f'- Diferencas encontradas: {len(diferencas)}')

if len(diferencas) == 0:
    print('CSV e XLSX BATEM 100%!')
    md.append('- **CSV e XLSX BATEM 100%!**\n')

# 2. Valores nulos
print('\n=== 2. VALORES NULOS ===')
md.append('## 2. Valores Nulos\n')

nulos = df_csv[col].isna().sum()
print(f'Nulos: {nulos}')
md.append(f'- Valores nulos: {nulos}')

if nulos == 0:
    print('NENHUM VALOR NULO!')
    md.append('- **NENHUM VALOR NULO!**\n')

# 3. Separar respostas individuais
print('\n=== 3. SEPARANDO RESPOSTAS ===')
md.append('## 3. Totais\n')

todas_areas = []
qtd_por_pessoa = []

for resp in df_csv[col].dropna():
    areas = [a.strip() for a in str(resp).split(';') if a.strip()]
    todas_areas.extend(areas)
    qtd_por_pessoa.append(len(areas))

print(f'Total de participantes: {len(df_csv)}')
print(f'Total de respostas individuais: {len(todas_areas)}')
print(f'Media de areas por pessoa: {len(todas_areas)/len(df_csv):.1f}')

md.append(f'- Total de participantes: {len(df_csv)}')
md.append(f'- Total de respostas individuais: {len(todas_areas)}')
md.append(f'- Media de areas por pessoa: {len(todas_areas)/len(df_csv):.1f}\n')

# 4. Contagem por area
print('\n=== 4. CONTAGEM POR AREA ===')
md.append('## 4. Contagem por Area\n')
md.append('*Porcentagem calculada sobre os 290 participantes*\n')

contagem = Counter(todas_areas)

md.append('| Area | Quantidade | % dos participantes |')
md.append('|------|------------|---------------------|')

for area, qtd in contagem.most_common():
    pct = (qtd / len(df_csv)) * 100
    print(f'{area}: {qtd} ({pct:.1f}%)')
    md.append(f'| {area} | {qtd} | {pct:.1f}% |')

md.append('')

# 5. Quantidade de areas por pessoa
print('\n=== 5. QUANTIDADE DE AREAS POR PESSOA ===')
md.append('## 5. Quantidade de Areas por Pessoa\n')

qtd_counter = Counter(qtd_por_pessoa)

md.append('| Qtd de Areas | Pessoas | % |')
md.append('|--------------|---------|---|')

for qtd in sorted(qtd_counter.keys()):
    pessoas = qtd_counter[qtd]
    pct = (pessoas / len(df_csv)) * 100
    print(f'{qtd} area(s): {pessoas} pessoas ({pct:.1f}%)')
    md.append(f'| {qtd} | {pessoas} | {pct:.1f}% |')

md.append('')

# 6. Graficos
print('\n=== 6. GERANDO GRAFICOS ===')
md.append('## 6. Graficos\n')

fig, axes = plt.subplots(1, 2, figsize=(14, 6))

# Grafico 1: Barras por area
cores = ['#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#FF6B6B', '#DDA0DD']
areas_ordenadas = [x[0] for x in contagem.most_common()]
valores = [x[1] for x in contagem.most_common()]

# Nomes curtos para o grafico
nomes_curtos = []
for a in areas_ordenadas:
    if 'Ambulat' in a:
        nomes_curtos.append('Ambulatorio')
    elif 'Pronto' in a:
        nomes_curtos.append('PS/Emergencia')
    elif 'Enfermaria' in a:
        nomes_curtos.append('Enfermaria')
    elif 'Outra' in a:
        nomes_curtos.append('Outra')
    elif 'Neonatologia' in a:
        nomes_curtos.append('Neonatologia')
    elif 'UTI' in a:
        nomes_curtos.append('UTI Pediatrica')
    else:
        nomes_curtos.append(a[:15])

bars = axes[0].barh(nomes_curtos[::-1], valores[::-1], color=cores[::-1], edgecolor='black')
axes[0].set_title(f'Areas de Atuacao (Total respostas: {len(todas_areas)})', fontsize=14, fontweight='bold')
axes[0].set_xlabel('Quantidade de pessoas')
for bar, val in zip(bars, valores[::-1]):
    axes[0].text(val + 3, bar.get_y() + bar.get_height()/2, str(val), va='center', fontweight='bold')
axes[0].grid(axis='x', alpha=0.3)

# Grafico 2: Quantidade de areas por pessoa
qtd_labels = [f'{k} area(s)' for k in sorted(qtd_counter.keys())]
qtd_valores = [qtd_counter[k] for k in sorted(qtd_counter.keys())]
cores2 = ['#FF6B6B', '#FFEAA7', '#4ECDC4']

bars2 = axes[1].bar(qtd_labels, qtd_valores, color=cores2[:len(qtd_labels)], edgecolor='black')
axes[1].set_title(f'Qtd de Areas por Pessoa (Total: {len(df_csv)})', fontsize=14, fontweight='bold')
axes[1].set_ylabel('Quantidade de pessoas')
for bar, val in zip(bars2, qtd_valores):
    axes[1].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 2, str(val), ha='center', fontweight='bold')
axes[1].grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig('areas_atuacao/graficos_areas_atuacao.png', dpi=150)
print('Grafico salvo em: areas_atuacao/graficos_areas_atuacao.png')

md.append('![Graficos Areas Atuacao](graficos_areas_atuacao.png)\n')

# Salvar arquivo markdown
with open('areas_atuacao/analise_areas_atuacao.md', 'w', encoding='utf-8') as f:
    f.write('\n'.join(md))

print('Relatorio salvo em: areas_atuacao/analise_areas_atuacao.md')
print('='*60)

plt.show()
