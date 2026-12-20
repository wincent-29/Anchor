# Alat bersama peracik suara (dipakai weapon/source/cutlass_mix.py & magic/source/magic_mix.py): potong rekaman, ubah nada, filter, campur, ukur.
import os, subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, resample_poly
from fractions import Fraction
SR = 44100; FF = os.environ.get('FFMPEG', 'ffmpeg'); RAW = {}

class Kit:
    def __init__(self, folder): self.A = folder  # folder berisi raw/*.mp3
    def load(self, n):  # n boleh "../weapon/raw/Clink2" relatif terhadap raw/
        k = f'{self.A}/raw/{n}.mp3'
        if k not in RAW: RAW[k] = np.frombuffer(subprocess.run([FF, '-v', 'error', '-i', k, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, '<f4').astype(float)
        return RAW[k]
    def layer(self, n, a, b, pitch=1, gain=0, hp=0, lp=0, fi=.002, fo=.03):  # potong detik a..b, ubah nada, filter, fade
        x = self.load(n)[int(a * SR):int(b * SR)]; x = x / np.abs(x).max(); f = Fraction(1 / pitch).limit_denominator(60); x = resample_poly(x, f.numerator, f.denominator)
        if hp: x = sosfilt(butter(2, hp, 'high', fs=SR, output='sos'), x)
        if lp: x = sosfilt(butter(2, lp, 'low', fs=SR, output='sos'), x)
        t = np.arange(len(x)) / SR; return x * np.minimum(t / fi, 1) * np.minimum((t[-1] - t) / fo, 1) * 10 ** (gain / 20)
    def save(self, n, x): wavfile.write(f'{self.A}/{n}.wav', SR, (x * 32767).astype('<i2'))

def mix(parts, dur, peak, drive=1.15):  # parts = [(mulai, lapisan)]
    o = np.zeros(int(dur * SR))
    for s, x in parts: i = int(s * SR); x = x[:len(o) - i]; o[i:i + len(x)] += x
    o = np.tanh(o * drive); return o / np.abs(o).max() * 10 ** (peak / 20)
env = lambda x: np.sqrt(np.convolve(x ** 2, np.ones(220) / 220, 'same'))
def centroid(x): F = np.abs(np.fft.rfft(x)) ** 2; return int((F * np.fft.rfftfreq(len(x), 1 / SR)).sum() / F.sum())
class Check:
    ok = True
    def __call__(self, n, v, c): self.ok &= bool(c); print('LULUS' if c else 'GAGAL', n, v)
    def done(self): print('SEMUA LULUS' if self.ok else 'ADA YANG GAGAL')
