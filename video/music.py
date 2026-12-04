"""Original ambient track synthesized from scratch (no samples)."""
import numpy as np, wave

SR = 44100
DUR = 175.0
n = int(SR * DUR)
t = np.arange(n) / SR
rng = np.random.default_rng(1)

def midi(m): return 440.0 * 2 ** ((m - 69) / 12)

# progression (each chord 5.5 s): Am9 - Fmaj7 - C(add9) - G6
CH = [[57, 64, 67, 71, 72], [53, 60, 64, 67, 69], [48, 55, 62, 64, 67], [55, 59, 62, 64, 66]]
CL = 5.5
out = np.zeros(n)

def lowpass(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x); acc = 0.0
    # vectorised one-pole via lfilter-like recursion
    from scipy.signal import lfilter
    return lfilter([1 - a], [1, -a], x)

# pad: detuned soft saws, slow attack/release per chord
pad = np.zeros(n)
nch = int(np.ceil(DUR / CL)) + 1
for k in range(nch):
    X = 1.6
    t0 = k * CL - X / 2
    i0 = max(0, int(t0 * SR)); i1 = min(n, int((t0 + CL + X) * SR))
    if i0 >= n: break
    tt = t[i0:i1] - t0
    L = CL + X
    up = np.sin(np.clip(tt / X, 0, 1) * np.pi / 2)
    dn = np.cos(np.clip((tt - CL) / X, 0, 1) * np.pi / 2)
    envl = up * dn
    sig = np.zeros(i1 - i0)
    for m in CH[k % 4]:
        for det in (-0.07, 0.0, 0.06):
            f = midi(m + det)
            ph = rng.random() * 2 * np.pi
            # soft saw approx: first 6 harmonics
            for h in range(1, 7):
                sig += np.sin(2 * np.pi * f * h * tt + ph * h) / (h ** 1.6)
    sig /= np.sqrt((sig ** 2).mean()) + 1e-9
    pad[i0:i1] += sig * envl
pad = lowpass(pad, 1100)
pad /= np.abs(pad).max()

# bass: root note sine
bass = np.zeros(n)
for k in range(nch):
    t0 = k * CL
    i0 = int(t0 * SR); i1 = min(n, int((t0 + CL) * SR))
    if i0 >= n: break
    tt = t[i0:i1] - t0
    e = np.clip(tt / 0.6, 0, 1) * np.clip((CL - tt) / 0.8, 0, 1)
    bass[i0:i1] += np.sin(2 * np.pi * midi(CH[k % 4][0] - 12) * tt) * e
bass /= np.abs(bass).max()

# bell arpeggio (sparse), pentatonic over A minor
bells = np.zeros(n)
scale = [69, 72, 74, 76, 79, 81, 84]
step = 60 / 72 * 1.0
tb = 6.0
while tb < DUR - 4:
    if rng.random() < 0.62:
        m = scale[rng.integers(0, len(scale))]
        i0 = int(tb * SR); L = int(3.0 * SR); i1 = min(n, i0 + L)
        tt = t[i0:i1] - tb
        f = midi(m)
        s = (np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * f * 2.01 * tt) + 0.08 * np.sin(2 * np.pi * f * 3.0 * tt))
        s *= np.exp(-tt * 2.2) * np.clip(tt / 0.01, 0, 1)
        bells[i0:i1] += s * (0.6 + 0.4 * rng.random())
    tb += step
bells = lowpass(bells, 4000)
bells /= max(1e-9, np.abs(bells).max())

mix = 0.55 * pad + 0.35 * bass + 0.22 * bells
from scipy.ndimage import uniform_filter1d
rms = np.sqrt(uniform_filter1d(mix ** 2, size=int(2.5 * SR)) + 1e-6)
rms = uniform_filter1d(rms, size=int(1.5 * SR))
mix = mix / np.maximum(rms, rms.max() * 0.08)
pad_n = mix
# simple reverb: convolve with decaying noise
from scipy.signal import fftconvolve
ir_t = np.arange(int(2.8 * SR)) / SR
ir = rng.normal(0, 1, len(ir_t)) * np.exp(-ir_t * 2.4)
ir = lowpass(ir, 3000); ir /= np.abs(ir).sum() ** 0.5 * 30
wet = fftconvolve(0.55 * pad + 0.22 * bells, ir)[:n]
wet /= np.abs(wet).max()
mix = 0.65 * mix / np.abs(mix).max() + 0.45 * wet
# stereo widening via small delay on wet
L_ = mix
R_ = 0.65 * pad_n / np.abs(pad_n).max() + 0.45 * np.roll(wet, int(0.017 * SR))
fade = np.clip(t / 3.0, 0, 1) * np.clip((DUR - t) / 4.0, 0, 1)
st = np.stack([L_ * fade, R_ * fade], 1)
st /= np.abs(st).max()
st *= 0.8
pcm = (st * 32767).astype(np.int16)
with wave.open('music_raw.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok')
