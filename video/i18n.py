import os
EN = os.environ.get('VLANG') == 'en'

TR = {
    'Variação da supressão entre': 'Change in suppression between', '2024 e 2025 (%)': '2024 and 2025 (%)',
    'RN teve a maior variação percentual,': 'RN had the largest percentage change,', 'sobre uma área pequena (1,02 km²).': 'over a small area (1.02 km²).',
    'Incremento anual de supressão': 'Annual suppression increment', 'na Mata Atlântica (km²)': 'in the Atlantic Forest (km²)',
    'Redução de ~94% em relação ao pico': '~94% below the peak', '−15,32% vs. 2024': '−15.32% vs. 2024',
    'Pré-classificação, vetorização': 'Pre-classification, vectorization', 'e revisão humana': 'and human review',
    'Do cubo de dados ao vetor': 'From the data cube to the', 'de pré-classificação': 'pre-classification vector',
    'Séries temporais Sentinel-2': 'Sentinel-2 time series', 'no Brazil Data Cube': 'in the Brazil Data Cube',
    '0,40%': '0.40%', '27,82%': '27.82%', '71,77%': '71.77%',
    '10 m de resolução  ·  mosaicos de 16 dias  ·  jul/2021 a jul/2025': '10 m resolution  ·  16-day mosaics  ·  Jul 2021 to Jul 2025',
    '2025: 402 km² · menor valor da série': '2025: 402 km² · lowest value in the series',
    'A análise especializada continua': 'Expert analysis remains',
    'A automação amplia a capacidade': 'Automation expands the operational',
    'operacional do monitoramento.': 'capacity of monitoring.',
    'indispensável para a qualidade.': 'essential for quality.',
    'Analistas validam, editam, excluem ou criam polígonos;': 'Analysts validate, edit, delete or create polygons;',
    'auditoria interna reduz erros de omissão e comissão.': 'internal auditing reduces omission and commission errors.',
    'Assinatura temporal de um pixel': 'Temporal signature of one pixel',
    'CONCLUSÃO': 'CONCLUSION',
    'CUBO DE DADOS': 'DATA CUBE',
    'DO RASTER AO POLÍGONO': 'FROM RASTER TO POLYGON',
    'Dados disponíveis em terrabrasilis.dpi.inpe.br': 'Data available at terrabrasilis.dpi.inpe.br',
    'Dados: Prodes Mata Atlântica 2025 (INPE) · limite do bioma: IBGE (2019)': 'Data: Prodes Atlantic Forest 2025 (INPE) · biome boundary: IBGE (2019)',
    'Do cubo de dados ao vetor de pré-classificação': 'From the data cube to the pre-classification vector',
    'Fonte: Prodes/INPE': 'Source: Prodes/INPE',
    'Grade de tiles BDC · esquema ilustrativo': 'BDC tile grid · illustrative scheme',
    'INPE  ·  PROGRAMA BIOMASBR': 'INPE  ·  BIOMASBR PROGRAM',
    'INPE  ·  Programa BiomasBR': 'INPE  ·  BiomasBR Program',
    'Imagens ilustrativas': 'Illustrative imagery',
    'Incremento anual de supressão na Mata Atlântica (km²)': 'Annual suppression increment in the Atlantic Forest (km²)',
    'Interpretação visual tile a tile no TerraAmazon (1:50.000)': 'Tile-by-tile visual interpretation in TerraAmazon (1:50,000)',
    'MG, BA e SC concentram 80,13% do total': 'MG, BA and SC account for 80.13% of the total',
    'MG, BA e SC, com os maiores': 'MG, BA and SC, with the largest',
    'valores absolutos, reduziram.': 'absolute values, decreased.',
    'RN teve a maior variação': 'RN had the largest percentage',
    'percentual, sobre uma área': 'change, over a small',
    'pequena (1,02 km²).': 'area (1.02 km²).',
    'Mata Atlântica 2025': 'Atlantic Forest 2025',
    'Menor valor da série histórica, iniciada em 2001': 'Lowest value in the time series, started in 2001',
    'Minas Gerais': 'Minas Gerais',
    'nordeste de': 'northeastern',
    'centro-sul da Bahia': 'south-central Bahia',
    'POR ESTADO': 'BY STATE',
    'PRÉ-CLASSIFICAÇÃO AUTOMÁTICA': 'AUTOMATED PRE-CLASSIFICATION',
    'Pico: 6.384 km² (2005–2006)': 'Peak: 6,384 km² (2005–2006)',
    'Polígonos do incremento 2025, em detalhe': '2025 increment polygons, close-up',
    'Pré-classificação, vetorização e revisão humana': 'Pre-classification, vectorization and human review',
    'RESULTADO PRODES MATA ATLÂNTICA 2025': 'PRODES ATLANTIC FOREST 2025 RESULT',
    'Random Forest no pacote sits  ·  18 modelos regionalizados  ·  amostras de 2024 reaproveitadas e complementadas':
        'Random Forest with the sits package  ·  18 regionalized models  ·  2024 samples reused and complemented',
    'Redução de ~94% em relação ao pico  ·  −15,32% vs. 2024': '~94% below the peak  ·  −15.32% vs. 2024',
    'SÉRIE HISTÓRICA': 'TIME SERIES',
    'Séries temporais Sentinel-2 no Brazil Data Cube': 'Sentinel-2 time series in the Brazil Data Cube',
    'Séries temporais e inteligência artificial': 'Time series and artificial intelligence',
    'na semiautomatização do mapeamento': 'in semi-automated mapping',
    'Séries temporais e inteligência artificial na semiautomatização do Prodes Mata Atlântica 2025':
        'Time series and artificial intelligence in the semi-automation of Prodes Atlantic Forest 2025',
    'Variação da supressão entre 2024 e 2025 (%)': 'Change in suppression between 2024 and 2025 (%)',
    'aumento': 'increase', 'redução': 'decrease',
    'de supressão da vegetação nativa': 'of native vegetation suppression',
    '18 modelos regionais de classificação': '',
    'modelos regionais de classificação': 'regional classification models',
    'em toda a extensão continental do bioma': 'covering the entire continental biome',
    'floresta': 'forest', 'nuvem': 'cloud', 'supressão': 'suppression',
    'não observado (sombra de relevo)': 'unobserved (terrain shadow)',
    'remanescente em 2025': 'remaining in 2025',
    'suprimido até 2025': 'suppressed by 2025',
    'vegetação nativa': 'native vegetation',
    '−15,32% em relação a 2024 (475,18 km²)': '−15.32% compared with 2024 (475.18 km²)',
    # pipeline cards
    'Cubo de dados': 'Data cube', 'Coleta das amostras': 'Collection of', 'de treinamento': 'training samples',
    'Extração das': 'Extraction of', 'assinaturas temporais': 'temporal signatures',
    'Treinamento': 'Training', 'Classificação': 'Automated', 'automática': 'classification',
    'Suavização e': 'Smoothing and', 'rotulação das classes': 'class labeling',
    'Vetor para revisão': 'Vector for analyst', 'dos analistas': 'review',
    # raster scene
    'Classificação preliminar (pixel a pixel)': 'Preliminary classification (pixel by pixel)',
    'Suavização espacial: menos ruído': 'Spatial smoothing: less noise',
    'Agrupamento em 3 classes finais': 'Grouping into 3 final classes',
    'Conversão para vetor': 'Conversion to vector',
    'Polígonos menores que 1 ha são excluídos': 'Polygons smaller than 1 ha are excluded',
    'Desmatamento': 'Deforestation', 'Resíduo': 'Residue', 'Queimada': 'Burn scar',
    # dates
    'jul/21': 'Jul 21', 'jan/22': 'Jan 22', 'jul/22': 'Jul 22', 'jan/23': 'Jan 23', 'jul/23': 'Jul 23',
    'jan/24': 'Jan 24', 'jul/24': 'Jul 24', 'jan/25': 'Jan 25', 'jul/25': 'Jul 25',
}
SEEN_MISSING = set()

def tr(s):
    if not EN: return s
    if s in TR: return TR[s]
    if any(ch in s for ch in 'ãçéêíóôõúâÃÇÉ') or ' de ' in s or ' da ' in s:
        if s not in SEEN_MISSING:
            SEEN_MISSING.add(s); print('MISSING TR:', s)
    return s
