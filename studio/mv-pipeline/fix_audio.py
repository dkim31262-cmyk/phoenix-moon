"""Patch the dead stop in the source song (abs 140.62-141.38 s) with the same bar
from the first chorus, then lift the thin breakdown after it. Writes src/song_fixed.wav."""
import os, numpy as np, soundfile as sf
os.chdir(os.environ.get('MV_DIR', '/tmp/mv'))
a, sr = sf.read('src/song.wav'); a = a.copy()
OFF = 141.36 - 110.06          # same musical spot, first chorus vs final chorus
g0, g1 = 140.62, 141.38        # the gap
i0, i1 = int(g0 * sr), int(g1 * sr); d0 = int((g0 - OFF) * sr)
donor = a[d0:d0 + (i1 - i0)].copy()
xf = int(0.045 * sr); ramp = np.linspace(0, 1, xf)[:, None]
w = np.ones((i1 - i0, 1)); w[:xf] = ramp; w[-xf:] = ramp[::-1]
a[i0:i1] = a[i0:i1] * (1 - w) + donor * w
b0, b1 = 141.38, 143.05; j0, j1 = int(b0 * sr), int(b1 * sr)   # +3.5 dB, 0.12 s ramps
gain = np.full((j1 - j0, 1), 10 ** (3.5 / 20)); r = int(0.12 * sr)
gain[:r] = np.linspace(1, gain[0, 0], r)[:, None]; gain[-r:] = np.linspace(gain[0, 0], 1, r)[:, None]
a[j0:j1] *= gain
sf.write('src/song_fixed.wav', np.clip(a, -1, 1), sr)
print('wrote src/song_fixed.wav')
