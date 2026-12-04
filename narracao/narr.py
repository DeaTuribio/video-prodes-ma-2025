import sys, numpy as np, soundfile as sf
sys.path.insert(0, '.')
from mix import say
import os
os.environ['SLOW'] = '1.75'
K = 1.75
SCENES = [8.5, 14.0, 13.5, 15.5, 15.0, 11.0, 10.0, 12.5]
OFF = [sum(SCENES[:i]) for i in range(len(SCENES))]
# (scene, start, spoken text) — starts match the technical subtitles
N = [
 (0, 0.4, "Pródes Mata Atlântica dois mil e vinte e cinco: mapeamento semiautomatizado da supressão da vegetação nativa."),
 (0, 4.4, "Toda a porção continental do bioma, com dezoito modelos de classificação regionalizados."),
 (1, 0.2, "Séries temporais {Sentinel} dois, de dez metros, em cubos de dados do [[bɾazˈiʊ dˈeɪɾɐ kjˈub]]."),
 (1, 4.3, "Mosaicos de dezesseis dias, de dois mil e vinte um a dois mil e vinte e cinco."),
 (1, 7.6, "Para cada pícsel, extrai-se a assinatura temporal, por exemplo, o {NDVI}."),
 (1, 10.8, "A supressão aparece como uma queda abrupta do {NDVI} na série."),
 (2, 0.4, "Amostras de treinamento coletadas no quê gis, reaproveitando as de dois mil e vinte e quatro."),
 (2, 4.6, "Classificador {Random Forest} treinado no pacote sits, em érre, por sub-região."),
 (2, 8.8, "Resultado: classificação preliminar de uso e cobertura da terra."),
 (3, 2.4, "Suavização espacial para reduzir ruídos da classificação."),
 (3, 5.6, "Reclassificação em três classes: desmatamento, resíduo e queimada."),
 (3, 8.9, "Vetorização, com exclusão de polígonos menores que um hectare."),
 (3, 11.6, "Interpretação visual no Terra Amazon, na escala de um para cinquenta mil, seguida de auditoria interna."),
 (4, 0.6, "Incremento de dois mil e vinte e cinco: quatrocentos e dois vírgula trinta e sete quilômetros quadrados."),
 (4, 4.6, "Redução de quinze vírgula trinta e dois por cento em relação a dois mil e vinte e quatro, o menor valor da série."),
 (4, 8.6, "Concentração no centro-sul da Bahia e no nordeste de Minas Gerais."),
 (4, 12.1, "Em detalhe: polígonos do incremento de dois mil e vinte e cinco."),
 (5, 1.5, "Pico da série: seis mil trezentos e oitenta e quatro quilômetros quadrados, em dois mil e cinco e dois mil e seis."),
 (5, 5.2, "O incremento de dois mil e vinte e cinco é cerca de noventa e quatro por cento inferior ao pico."),
 (6, 0.6, "Redução na maior parte dos estados entre dois mil e vinte e quatro e dois mil e vinte e cinco."),
 (6, 4.8, "O Rio Grande do Norte teve a maior variação percentual, sobre uma área absoluta reduzida."),
 (7, 0.6, "Remanescente: vinte e sete vírgula oitenta e dois por cento de vegetação nativa."),
 (7, 4.8, "A automação amplia a capacidade operacional do monitoramento,"),
 (7, 8.4, "e a interpretação especializada segue indispensável ao controle de qualidade."),
]
if __name__ == '__main__':
    SP = float(sys.argv[1]) if len(sys.argv) > 1 else 1.05
    starts = [(OFF[s] + a) * K for s, a, _ in N]
    voice = np.zeros(int(190 * 24000), np.float32)
    t_end = 0; maxdrift = 0
    for i, (s, a, txt) in enumerate(N):
        y, sr = say(txt, SP)
        # trim silence
        nz = np.where(np.abs(y) > 0.01)[0]; y = y[max(0, nz[0] - 600): nz[-1] + 2400]
        st = max(starts[i], t_end + 0.3)
        drift = st - starts[i]; maxdrift = max(maxdrift, drift)
        i0 = int(st * sr); voice[i0:i0 + len(y)] += y
        t_end = st + len(y) / sr
        print(f"{i+1:2d} nominal {starts[i]:6.2f} placed {st:6.2f} drift {drift:4.2f} dur {len(y)/sr:4.2f}")
    print('end', round(t_end, 2), 'maxdrift', round(maxdrift, 2))
    sf.write('narracao_pt.wav', voice[:int(175 * 24000)], 24000)
