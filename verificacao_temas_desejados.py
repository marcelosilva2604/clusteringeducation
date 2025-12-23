import pandas as pd
import matplotlib.pyplot as plt
import os
from collections import Counter

# Criar pasta se nao existir
os.makedirs('temas_desejados', exist_ok=True)

# Carregar os dois arquivos
df_csv = pd.read_csv('Planilha_Congresso Pediatria_MODIFICADO_out.csv')
df_xlsx = pd.read_excel('Planilha_Congresso Pediatria_MODIFICADO_out.xlsx', sheet_name='Sheet1')

col = 'Qual o(s) tema(s) que desejaria que fosse discutido(s) em eventos e palestras sobre o aleitamento materno.'

# Dicionario de categorias (versao 2 - mais especificas)
CATEGORIAS = {
    'PEGA': 'Técnica de pega/posição',
    'INICIO': 'Manejo primeiros dias',
    'FISSURA': 'Fissuras/dor mamária',
    'MASTITE': 'Mastite/infecções',
    'LEG': 'Legislação trabalhista',
    'ORD': 'Ordenha/armazenamento',
    'PRO': 'Produção láctea',
    'FRE': 'Freio lingual',
    'PREMA': 'Prematuridade/UTI',
    'DES_PRE': 'Desmame precoce',
    'DES_TAR': 'Desmame tardio',
    'MIT': 'Mitos/desinformação',
    'PED': 'Papel do pediatra',
    'SAU': 'Saúde mental materna',
    'RED': 'Rede de apoio',
    'BEN': 'Benefícios do AM',
    'ESP': 'Outras situações especiais',
}

# Categorizacao manual (v2 - mais especifica)
CATEGORIZACAO = {
    0: ['SAU', 'RED'],
    1: ['PREMA', 'ORD', 'PRO'],
    2: ['RED'],
    3: ['LEG'],
    4: ['BEN', 'RED'],
    5: ['SAU', 'INICIO'],
    6: ['LEG'],
    7: ['LEG'],
    8: ['BEN', 'RED'],
    9: ['PEGA'],
    10: ['PEGA', 'FISSURA'],
    11: ['BEN'],
    12: ['ESP'],
    13: ['INICIO'],
    14: ['MIT', 'PED'],
    15: ['MIT', 'FRE'],
    16: ['PEGA'],
    17: ['PRO', 'MIT'],
    18: ['MIT'],
    19: ['FISSURA'],
    20: ['LEG'],
    21: ['INICIO'],
    22: ['PEGA', 'FISSURA', 'PRO'],
    23: ['PEGA'],
    24: ['PED'],
    25: ['RED'],
    26: ['PREMA'],
    27: ['INICIO', 'DES_PRE'],
    28: ['PRO', 'ESP'],
    29: ['FISSURA'],
    30: ['INICIO'],
    31: ['DES_PRE'],
    32: ['BEN'],
    33: ['ORD'],
    34: ['PEGA', 'FISSURA'],
    35: ['DES_PRE'],
    36: ['DES_PRE'],
    37: ['RED'],
    38: ['INICIO', 'PEGA'],
    39: [],  # VAZ
    40: [],  # VAZ
    41: ['SAU', 'RED'],
    42: ['BEN'],
    43: ['LEG', 'FRE'],
    44: ['LEG'],
    45: ['BEN'],
    46: ['INICIO'],
    47: ['ORD'],
    48: ['PED'],
    49: ['BEN'],
    50: ['MIT'],
    51: ['FRE'],
    52: ['PED'],
    53: ['RED'],
    54: ['BEN'],
    55: ['PEGA'],
    56: [],  # VAZ
    57: ['MIT'],
    58: ['INICIO', 'PED'],
    59: ['INICIO'],
    60: ['PED'],
    61: ['PEGA'],
    62: ['ESP'],
    63: ['FISSURA'],
    64: ['INICIO'],
    65: ['INICIO'],
    66: ['MIT'],
    67: ['FISSURA'],
    68: ['PRO'],
    69: ['DES_PRE', 'PED', 'RED'],
    70: ['PEGA'],
    71: ['PEGA', 'MASTITE', 'FISSURA'],
    72: ['PEGA'],
    73: ['PEGA', 'FISSURA'],
    74: ['PRO'],
    75: ['ORD'],
    76: ['DES_PRE', 'BEN'],
    77: ['INICIO'],
    78: ['RED', 'FISSURA'],
    79: ['DES_PRE'],
    80: ['LEG'],
    81: ['ESP'],
    82: ['RED'],
    83: ['MIT'],
    84: ['FRE'],
    85: ['ESP'],
    86: ['ESP'],
    87: ['PEGA'],
    88: ['LEG'],
    89: ['LEG'],
    90: ['BEN'],
    91: ['BEN', 'SAU'],
    92: ['RED', 'LEG'],
    93: ['PED'],
    94: ['FRE'],
    95: ['DES_TAR'],
    96: ['PED'],
    97: ['PEGA'],
    98: ['PRO', 'SAU'],
    99: ['INICIO', 'BEN', 'RED'],
    100: ['PED', 'SAU'],
    101: [],  # VAZ
    102: ['ESP'],
    103: ['LEG', 'RED'],
    104: ['MIT'],
    105: ['FISSURA', 'PEGA'],
    106: [],  # VAZ
    107: ['ORD'],
    108: ['ESP'],
    109: ['LEG'],
    110: ['LEG'],
    111: ['PRO', 'DES_PRE'],
    112: ['BEN'],
    113: ['FISSURA', 'MASTITE'],
    114: ['ESP'],
    115: ['BEN'],
    116: ['FISSURA'],
    117: ['PEGA'],
    118: ['BEN'],
    119: ['PEGA'],
    120: ['BEN'],
    121: ['PEGA'],
    122: ['PEGA'],
    123: ['ORD'],
    124: ['FISSURA', 'FRE'],
    125: ['DES_PRE'],
    126: ['ESP', 'LEG'],
    127: ['PEGA'],
    128: ['RED'],
    129: ['BEN'],
    130: ['RED', 'SAU', 'PED'],
    131: ['DES_TAR'],
    132: ['DES_PRE'],
    133: ['MIT'],
    134: [],  # VAZ
    135: ['PED'],
    136: ['BEN', 'DES_TAR'],
    137: ['LEG'],
    138: ['PED'],
    139: ['LEG', 'ORD'],
    140: ['PREMA'],
    141: ['ORD'],
    142: ['LEG'],
    143: ['PEGA'],
    144: [],  # VAZ
    145: ['FISSURA'],
    146: ['LEG'],
    147: ['SAU'],
    148: ['PREMA'],
    149: ['LEG'],
    150: ['RED'],
    151: ['PRO'],
    152: ['MASTITE'],
    153: ['PEGA'],
    154: ['DES_PRE'],
    155: ['PEGA'],
    156: ['PEGA'],
    157: [],  # VAZ
    158: ['LEG'],
    159: ['LEG'],
    160: ['INICIO'],
    161: ['LEG'],
    162: ['RED'],
    163: ['FISSURA'],
    164: ['PRO', 'ESP'],
    165: ['PEGA', 'ORD'],
    166: ['ESP'],
    167: ['PRO', 'MIT'],
    168: ['BEN', 'FISSURA'],
    169: ['RED'],
    170: ['BEN', 'LEG', 'ORD'],
    171: ['PRO', 'FISSURA'],
    172: ['PEGA', 'LEG'],
    173: ['INICIO'],
    174: ['PEGA', 'ORD'],
    175: ['PEGA'],
    176: ['DES_PRE'],
    177: ['DES_PRE'],
    178: ['BEN'],
    179: ['RED'],
    180: ['LEG'],
    181: [],  # VAZ
    182: ['PRO'],
    183: ['BEN', 'ORD'],
    184: ['INICIO'],
    185: ['PRO'],
    186: ['ESP'],
    187: [],  # VAZ
    188: ['PEGA', 'FISSURA'],
    189: ['PEGA', 'FISSURA'],
    190: ['BEN'],
    191: ['PEGA'],
    192: [],  # VAZ
    193: ['PED'],
}

# Iniciar conteudo do markdown
md = []
md.append('# Analise da Coluna: Temas Desejados em Eventos')
md.append('Congresso de Pediatria - Dra Lelia\n')
md.append('*Pergunta aberta - respostas categorizadas manualmente (v2)*\n')

print('='*60)
print('VERIFICACAO DA COLUNA: Temas Desejados')
print('='*60)

# 1. Comparacao CSV vs XLSX
print('\n=== 1. COMPARACAO CSV vs XLSX ===')
md.append('## 1. Comparacao CSV vs XLSX\n')

col_idx = 8

diferencas = []
for i in range(len(df_csv)):
    csv_val = str(df_csv.iloc[i, col_idx]).strip() if pd.notna(df_csv.iloc[i, col_idx]) else ''
    xlsx_val = str(df_xlsx.iloc[i, col_idx]).strip() if pd.notna(df_xlsx.iloc[i, col_idx]) else ''
    if csv_val != xlsx_val:
        diferencas.append({'Linha': i + 1, 'CSV': csv_val[:50], 'XLSX': xlsx_val[:50]})

print(f'Total de participantes: {len(df_csv)}')
print(f'Diferencas: {len(diferencas)}')

md.append(f'- Total de participantes: {len(df_csv)}')
md.append(f'- Diferencas encontradas: {len(diferencas)}')

if len(diferencas) == 0:
    print('CSV e XLSX BATEM 100%!')
    md.append('- **CSV e XLSX BATEM 100%!**\n')

# 2. Valores nulos
print('\n=== 2. VALORES NULOS/VAZIOS ===')
md.append('## 2. Valores Nulos/Vazios\n')

nulos = df_csv[col].isna().sum()
preenchidos = df_csv[col].notna().sum()
print(f'Nulos: {nulos}')
print(f'Preenchidos: {preenchidos}')

md.append(f'- Valores nulos: {nulos}')
md.append(f'- Preenchidos: {preenchidos}\n')

# 3. Contagem por categoria
print('\n=== 3. CONTAGEM POR CATEGORIA ===')
md.append('## 3. Contagem por Categoria\n')
md.append('*Cada resposta pode pertencer a multiplas categorias*\n')

# Contar todas as categorias
todas_categorias = []
for cats in CATEGORIZACAO.values():
    todas_categorias.extend(cats)

contagem = Counter(todas_categorias)

md.append('| Categoria | Codigo | Quantidade | % das respostas |')
md.append('|-----------|--------|------------|-----------------|')

# Ordenar por quantidade
for cod, qtd in contagem.most_common():
    nome = CATEGORIAS.get(cod, cod)
    pct = (qtd / preenchidos) * 100
    print(f'{nome} ({cod}): {qtd} ({pct:.1f}%)')
    md.append(f'| {nome} | {cod} | {qtd} | {pct:.1f}% |')

md.append('')

# Total de categorizacoes
total_cats = len(todas_categorias)
print(f'\nTotal de categorizacoes: {total_cats}')
print(f'Media de categorias por resposta: {total_cats/preenchidos:.1f}')

md.append(f'**Total de categorizacoes:** {total_cats}')
md.append(f'**Media de categorias por resposta:** {total_cats/preenchidos:.1f}\n')

# 4. Respostas vazias
vazias = sum(1 for cats in CATEGORIZACAO.values() if len(cats) == 0)
print(f'\nRespostas vazias/genericas: {vazias}')
md.append(f'**Respostas vazias/genericas:** {vazias}\n')

# 5. Graficos
print('\n=== 4. GERANDO GRAFICOS ===')
md.append('## 4. Graficos\n')

fig, axes = plt.subplots(1, 2, figsize=(16, 8))

# Cores para cada categoria
cores = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD', '#FFB347', '#87CEEB',
         '#98D8C8', '#F7DC6F', '#BB8FCE', '#85C1E9', '#F8B500', '#82E0AA', '#E74C3C', '#3498DB', '#2ECC71']

categorias_ordenadas = [CATEGORIAS[x[0]] for x in contagem.most_common()]
valores = [x[1] for x in contagem.most_common()]

bars = axes[0].barh(categorias_ordenadas[::-1], valores[::-1], color=cores[:len(valores)][::-1], edgecolor='black')
axes[0].set_title(f'Temas Desejados por Categoria\n(Total respostas: {preenchidos})', fontsize=14, fontweight='bold')
axes[0].set_xlabel('Quantidade de mencoes')
for bar, val in zip(bars, valores[::-1]):
    axes[0].text(val + 0.5, bar.get_y() + bar.get_height()/2, str(val), va='center', fontweight='bold')
axes[0].grid(axis='x', alpha=0.3)

# Grafico 2: Top 6 em pizza
top6 = contagem.most_common(6)
outros_total = sum([x[1] for x in contagem.most_common()[6:]])
labels_pizza = [CATEGORIAS[x[0]] for x in top6] + ['Outras']
valores_pizza = [x[1] for x in top6] + [outros_total]
cores_pizza = cores[:6] + ['#D3D3D3']

axes[1].pie(valores_pizza, labels=labels_pizza, autopct='%1.1f%%', colors=cores_pizza, startangle=90, explode=[0.02]*7)
axes[1].set_title(f'Top 6 Categorias + Outras\n(Total categorizacoes: {total_cats})', fontsize=14, fontweight='bold')

plt.tight_layout()
plt.savefig('temas_desejados/graficos_temas_desejados.png', dpi=150)
print('Grafico salvo em: temas_desejados/graficos_temas_desejados.png')

md.append('![Graficos Temas Desejados](graficos_temas_desejados.png)\n')

# 6. Insights principais
md.append('## 5. Principais Insights\n')
md.append('1. **Tecnica de pega/posicao** e o tema mais solicitado - pediatras querem treinamento pratico')
md.append('2. **Legislacao trabalhista** e muito citada - preocupacao com retorno ao trabalho')
md.append('3. **Fissuras/dor mamaria** aparece frequentemente - demanda por manejo de complicacoes')
md.append('4. **Papel do pediatra** reflete discussao sobre protagonismo vs outros profissionais')
md.append('5. **Mitos/desinformacao** inclui fake news, osteopatas, industria de formulas\n')

# Salvar arquivo markdown
with open('temas_desejados/analise_temas_desejados.md', 'w', encoding='utf-8') as f:
    f.write('\n'.join(md))

print('Relatorio salvo em: temas_desejados/analise_temas_desejados.md')
print('='*60)
