"""
Script 01: Binarização das Features
Transforma variáveis de múltipla escolha em colunas binárias (0/1)

Input: Planilha_Congresso_Pediatria_ID.xlsx
Output: Planilha_binarios.xlsx
"""

import pandas as pd

# Carregar dados com IDs
df = pd.read_excel('../Planilha_Congresso_Pediatria_ID.xlsx')

# Colunas originais
areas_col = df.columns[6]  # "Você atua principalmente em quais áreas..."
causas_col = df.columns[8]  # "Qual é a causa mais frequente do desmame..."

# === ÁREAS DE ATUAÇÃO - criar binárias ===
areas_map = {
    'Ambulatório/consultório': 'area_ambulatorio',
    'Pronto socorro/emergência': 'area_ps_emergencia',
    'Enfermaria': 'area_enfermaria',
    'Neonatologia': 'area_neonatologia',
    'UTI Pediátrica': 'area_uti_pediatrica',
    'Outra': 'area_outra'
}

for original, novo in areas_map.items():
    df[novo] = df[areas_col].apply(lambda x: 1 if pd.notna(x) and original in str(x) else 0)

# === CAUSAS DO DESMAME - criar binárias com nomes originais ===
causas_map = {
    'Impressão da mãe de baixa produção de leite': 'Impressão da mãe de baixa produção de leite',
    'Retorno ao trabalho/estudos': 'Retorno ao trabalho/estudos',
    'Falta de rede de apoio': 'Falta de rede de apoio e incentivo à amamentação',
    'Técnica e manejo do aleitamento materno': 'Técnica e manejo do aleitamento materno',
    'Fissuras e complicações na mama': 'Fissuras e complicações na mama',
    'Desconhecimento das vantagens': 'Desconhecimento das vantagens da amamentação',
    'Informações equivocadas de alteração da estética': 'Alteração da estética da mama',
    'Outros': 'Outros'
}

for busca, nome_coluna in causas_map.items():
    df[nome_coluna] = df[causas_col].apply(lambda x: 1 if pd.notna(x) and busca in str(x) else 0)

# Salvar planilha com binárias
df.to_excel('Planilha_binarios.xlsx', index=False)

# Mostrar resumo
print('=== BINARY FEATURES CREATED ===')
print('\nAREAS OF PRACTICE:')
for col in [c for c in df.columns if c.startswith('area_')]:
    print(f'  {col}: {df[col].sum()}')

print('\nCAUSES OF EARLY WEANING:')
for nome in causas_map.values():
    print(f'  {nome}: {df[nome].sum()}')

print(f'\nOutput: Planilha_binarios.xlsx')
print(f'Total columns: {len(df.columns)}')
print(f'Total rows: {len(df)}')
