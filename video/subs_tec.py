def split2(txt):
    """quebra uma legenda longa em duas linhas equilibradas"""
    if len(txt) <= 40: return [txt]
    mid = len(txt) / 2
    best = None
    for i, ch in enumerate(txt):
        if ch == ' ':
            score = abs(i - mid) - (6 if txt[i - 1] in '.,:' else 0)
            if best is None or score < best[0]: best = (score, i)
    i = best[1]
    return [txt[:i], txt[i + 1:]]

def ts(s):
    ms = int(round(s * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); sec, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{sec:02d},{ms:03d}"

import os
K = float(os.environ.get('SLOW', '1'))
SCENES = [8.5, 14.0, 13.5, 15.5, 15.0, 11.0, 10.0, 12.5]
OFF = [sum(SCENES[:i]) for i in range(len(SCENES))]

# (scene, start, end, PT, EN) — times relative to scene start
CUES = [
    (0, 0.4, 4.2, "Prodes-MA 2025: mapeamento semiautomatizado da supressão da vegetação nativa.",
     "Prodes-MA 2025: semi-automated mapping of native vegetation suppression."),
    (0, 4.4, 8.3, "Toda a porção continental do bioma, com 18 modelos de classificação regionalizados.",
     "The entire continental extent of the biome, with 18 regionalized classification models."),
    (1, 0.2, 4.1, "Séries temporais Sentinel-2 (10 m) organizadas em cubos de dados do Brazil Data Cube.",
     "Sentinel-2 time series (10 m) organized into Brazil Data Cube data cubes."),
    (1, 4.3, 7.4, "Mosaicos de 16 dias, de 01/07/2021 a 31/07/2025.",
     "16-day mosaics, from 07/01/2021 to 07/31/2025."),
    (1, 7.6, 10.6, "Para cada pixel, extrai-se a assinatura temporal (ex.: NDVI).",
     "For each pixel, the temporal signature is extracted (e.g., NDVI)."),
    (1, 10.8, 13.8, "A supressão aparece como queda abrupta do NDVI na série.",
     "Suppression shows up as an abrupt NDVI drop in the series."),
    (2, 0.4, 4.4, "Amostras de treinamento coletadas no QGIS, com reaproveitamento das amostras de 2024.",
     "Training samples collected in QGIS, reusing the 2024 samples."),
    (2, 4.6, 8.6, "Classificador Random Forest treinado no pacote sits (R), por sub-região.",
     "Random Forest classifier trained with the sits package (R), per sub-region."),
    (2, 8.8, 13.3, "Resultado: classificação preliminar de uso e cobertura da terra.",
     "Output: a preliminary land use and land cover classification."),
    (3, 2.4, 5.4, "Suavização espacial para reduzir ruídos da classificação.",
     "Spatial smoothing to reduce classification noise."),
    (3, 5.6, 8.8, "Reclassificação em três classes: desmatamento, resíduo e queimada.",
     "Reclassification into three classes: deforestation, residue and burn scars."),
    (3, 8.9, 11.5, "Vetorização, com exclusão de polígonos menores que 1 ha.",
     "Vectorization, excluding polygons smaller than 1 ha."),
    (3, 11.6, 15.3, "Interpretação visual no TerraAmazon (1:50.000), seguida de auditoria interna.",
     "Visual interpretation in TerraAmazon (1:50,000), followed by internal auditing."),
    (4, 0.6, 4.4, "Incremento de 2025: 402,37 km² de supressão da vegetação nativa.",
     "2025 increment: 402.37 km² of native vegetation suppression."),
    (4, 4.6, 8.4, "Redução de 15,32% em relação a 2024; menor valor da série iniciada em 2001.",
     "A 15.32% reduction from 2024; the lowest value in the series since 2001."),
    (4, 8.6, 11.9, "Concentração no centro-sul da Bahia e no nordeste de Minas Gerais.",
     "Concentrated in south-central Bahia and northeastern Minas Gerais."),
    (4, 12.1, 14.8, "Em detalhe: polígonos do incremento 2025.",
     "Close-up: 2025 increment polygons."),
    (5, 1.5, 4.9, "Pico da série: 6.384 km² em 2005 e 2006.",
     "Series peak: 6,384 km² in 2005 and 2006."),
    (5, 5.2, 10.7, "O incremento de 2025 é cerca de 94% inferior ao pico.",
     "The 2025 increment is about 94% below the peak."),
    (6, 0.6, 4.6, "Redução na maior parte dos estados entre 2024 e 2025.",
     "Reduction in most states between 2024 and 2025."),
    (6, 4.8, 9.7, "RN: maior variação percentual (+64,52%), sobre área absoluta reduzida.",
     "RN: largest percentage change (+64.52%), over a small absolute area."),
    (7, 0.6, 4.6, "Remanescente: 27,82% de vegetação nativa; 0,40% não observado (sombra de relevo).",
     "Remaining: 27.82% native vegetation; 0.40% unobserved (terrain shadow)."),
    (7, 4.8, 8.2, "A automação amplia a capacidade operacional do monitoramento;",
     "Automation expands the operational capacity of monitoring;"),
    (7, 8.4, 12.2, "a interpretação especializada segue indispensável ao controle de qualidade.",
     "expert interpretation remains essential for quality control."),
]

def split_lines(txt):
    if len(txt) <= 42: return [txt]
    l = split2(txt)
    return l

os.makedirs('out', exist_ok=True)
for lang, k in (('PT', 3), ('EN', 4)):
    out = []
    for i, cue in enumerate(CUES, 1):
        a = (OFF[cue[0]] + cue[1]) * K; b = (OFF[cue[0]] + cue[2]) * K
        lines = split_lines(cue[k])
        assert max(len(x) for x in lines) <= 50, lines
        out.append(f"{i}\n{ts(a)} --> {ts(b)}\n" + "\n".join(lines) + "\n")
    open(f'out/Prodes_MA_2025_legendas_tecnicas_{lang}.srt', 'w', encoding='utf-8').write("\n".join(out))
for cue in CUES:
    for txt in cue[3:]:
        cps = len(txt) / ((cue[2] - cue[1]) * K)
        if cps > 16: print(f"{cps:.1f} cps: {txt}")
print('total', sum(SCENES))
