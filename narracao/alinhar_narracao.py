"""
Sincroniza uma narração gravada (ElevenLabs, voz humana etc.) com o vídeo.

Uso (rodar dentro da pasta narracao/):
    python3 alinhar_narracao.py caminho/da/narracao.mp3 [fator_de_lentidao]

Passos:
 1. Detecta as pausas do áudio e corta em trechos.
 2. Transcreve cada trecho com Whisper (sherpa-onnx) e mostra o texto na tela.
 3. Junta os trechos nas 24 frases do roteiro, conforme a lista GROUPS abaixo.
    >>> Se você gerar uma narração nova, confira a transcrição impressa e
        ajuste GROUPS (cada item = índices dos trechos que formam uma frase).
 4. Coloca cada frase no tempo da cena (mesmos tempos das legendas) e salva
    narracao_alinhada.wav, pronta para mixar com a música (ver gerar_videos.sh).

Requer o modelo Whisper small do sherpa-onnx na pasta narracao/:
    https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-small.tar.bz2
"""
import sys, subprocess, json
import numpy as np, soundfile as sf

SRC = sys.argv[1]
K = float(sys.argv[2]) if len(sys.argv) > 2 else 1.75   # mesmo SLOW usado na renderização
SR = 24000

# trechos (índices da transcrição) que formam cada uma das 24 frases do roteiro.
# Valores usados para a narração "Roberta - Smooth and Confident" (ElevenLabs, nov/2026).
GROUPS = [[0, 1], [2, 3], [4], [5], [6, 7], [8], [9, 10], [11, 12], [13, 14], [15], [16, 17, 18, 19], [20], [21],
          [22, 23, 24], [25, 26], [27], [28, 29], [30, 31], [32], [33], [34, 35], [36, 37, 38], [39, 40], [41, 42]]

# duração de cada cena em segundos (antes do fator de lentidão) e início de cada frase dentro da cena
SCENES = [8.5, 14.0, 13.5, 15.5, 15.0, 11.0, 10.0, 12.5]
CUES = [(0, 0.4), (0, 4.4), (1, 0.2), (1, 4.3), (1, 7.6), (1, 10.8), (2, 0.4), (2, 4.6), (2, 8.8), (3, 2.4), (3, 5.6),
        (3, 8.9), (3, 11.6), (4, 0.6), (4, 4.6), (4, 8.6), (4, 12.1), (5, 1.5), (5, 5.2), (6, 0.6), (6, 4.8), (7, 0.6),
        (7, 4.8), (7, 8.4)]

subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', SRC, '-ac', '1', '-ar', str(SR), 'narr.wav'], check=True)
y, sr = sf.read('narr.wav'); y = y.astype(np.float32)

# 1. pausas (energia em janelas de 10 ms, pausa = 38 dB abaixo do pico por >= 120 ms)
hop = int(0.01 * sr)
e = np.array([np.sqrt(np.mean(y[i:i + hop] ** 2)) for i in range(0, len(y) - hop, hop)])
db = 20 * np.log10(e + 1e-9); sil = db < db.max() - 38
gaps, i = [], 0
while i < len(sil):
    if sil[i]:
        j = i
        while j < len(sil) and sil[j]: j += 1
        if j - i >= 12: gaps.append((i / 100, j / 100))
        i = j
    else:
        i += 1
cuts = [0.0] + [(a + b) / 2 for a, b in gaps] + [len(y) / sr]

# 2. transcrição de cada trecho
import sherpa_onnx
d = 'sherpa-onnx-whisper-small/'
rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d + 'small-encoder.int8.onnx', decoder=d + 'small-decoder.int8.onnx',
                                                 tokens=d + 'small-tokens.txt', language='pt', task='transcribe', num_threads=2)
segs = []
for k in range(len(cuts) - 1):
    a, b = cuts[k], cuts[k + 1]
    s = rec.create_stream(); s.accept_waveform(sr, y[int(a * sr):int(b * sr)]); rec.decode_stream(s)
    segs.append((a, b, s.result.text.strip()))
    print(f"{k:2d} {a:6.2f}-{b:6.2f} {segs[-1][2]}")
json.dump(segs, open('trechos.json', 'w'), ensure_ascii=False, indent=1)

if sum(len(g) for g in GROUPS) != len(segs):
    sys.exit(f"\nA narração tem {len(segs)} trechos, mas GROUPS soma {sum(len(g) for g in GROUPS)}. "
             "Ajuste GROUPS conforme a transcrição acima e rode de novo.")

# 3-4. corta cada frase (sem silêncio nas pontas) e posiciona no tempo da cena
def trim(a, b):
    seg = y[int(a * sr):int(b * sr)]
    h = int(0.005 * sr)
    en = np.array([np.sqrt(np.mean(seg[i:i + h] ** 2)) for i in range(0, len(seg) - h, h)])
    th = np.abs(y).max() * 10 ** (-40 / 20)
    idx = np.where(en > th)[0]
    return seg[max(0, idx[0] * h - int(0.04 * sr)): min(len(seg), (idx[-1] + 1) * h + int(0.12 * sr))]

off = [sum(SCENES[:i]) for i in range(len(SCENES))]
starts = [(off[s] + a) * K for s, a in CUES]
total = sum(SCENES) * K
out = np.zeros(int((total + 5) * sr), np.float32); tend = 0
for n, g in enumerate(GROUPS):
    clip = trim(segs[g[0]][0], segs[g[-1]][1])
    st = max(starts[n], tend + 0.35)          # nunca sobrepõe a frase anterior
    i0 = int(st * sr); out[i0:i0 + len(clip)] += clip; tend = st + len(clip) / sr
    print(f"frase {n + 1:2d}: legenda {starts[n]:6.2f}s  voz {st:6.2f}s  duração {len(clip) / sr:4.2f}s")
sf.write('narracao_alinhada.wav', out[:int(total * sr)], sr)
print('\nSalvo: narracao_alinhada.wav')
