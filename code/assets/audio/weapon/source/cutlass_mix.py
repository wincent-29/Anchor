# Resep suara Cutlass Lunge: tiap lapisan = potongan rekaman + nada + filter + waktu. Jalankan: python cutlass_mix.py
# Hasil: ../Cutlass{Charge,Lunge1-3,Hit1-3}.wav (dipakai game) + ../preview_mix.wav (mengikuti ketukan CutlassLunge.json).
import json, os, subprocess, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, resample_poly
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); A = f'{HERE}/..'; SR = 44100
FF = os.environ.get('FFMPEG', 'ffmpeg'); B = json.load(open(f'{A}/../../animations/CutlassLunge.json'))['beats']
def load(n):
    r = subprocess.run([FF, '-v', 'error', '-i', f'{A}/raw/{n}.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout; return np.frombuffer(r, '<f4').astype(float)
RAW = {}
def layer(n, a, b, pitch=1, gain=0, hp=0, lp=0, fi=.002, fo=.03):  # potong detik a..b, ubah nada, filter, fade
    if n not in RAW: RAW[n] = load(n)
    x = RAW[n][int(a * SR):int(b * SR)]; x = x / np.abs(x).max(); f = Fraction(1 / pitch).limit_denominator(60); x = resample_poly(x, f.numerator, f.denominator)
    if hp: x = sosfilt(butter(2, hp, 'high', fs=SR, output='sos'), x)
    if lp: x = sosfilt(butter(2, lp, 'low', fs=SR, output='sos'), x)
    t = np.arange(len(x)) / SR; return x * np.minimum(t / fi, 1) * np.minimum((t[-1] - t) / fo, 1) * 10 ** (gain / 20)
def mix(parts, dur, peak):  # parts = [(mulai, lapisan)]
    o = np.zeros(int(dur * SR))
    for s, x in parts: i = int(s * SR); x = x[:len(o) - i]; o[i:i + len(x)] += x
    o = np.tanh(o * 1.15) ; return o / np.abs(o).max() * 10 ** (peak / 20)
def save(n, x): wavfile.write(f'{A}/{n}.wav', SR, (x * 32767).astype('<i2'))
charge = mix([(0, layer('Scuff4', .34, .9, 1, -5, 120, 7000)), (.1, layer('Scrape1', 1.7, 2.4, 1.15, 0, 350, 7500, .3, .04))], .75, -9)
lunge, hit = [], []
for i, (sw, a, b) in enumerate((('Swish3', .13, .42), ('Swish2', .05, .36), ('Swish4', .36, .68))):
    # Puncak desiran ditaruh 0,11 dtk setelah suara mulai (= saat bilah paling cepat)
    lunge.append(mix([(0, layer('Cloth1', .39, .62, .9 + .06 * i, -5, 90, 5000)), (.015, layer(('Scuff1', 'Scuff2', 'Scuff1')[i], 1.2, 1.6, 1.05, -13, 200, 6000)),
                      (.0, layer(sw, a, b, 1, 0, 900, 11000, .01, .08)), (.0, layer(sw, a, b, .62, -7, 400, 5000, .02, .1))], .5, -5.5))
    hit.append(mix([(0, layer(sw, a + .1, a + .16, 1.1, -5, 2000, 11000, .0005, .03)), (0, layer('Cloth1', .415, .57, .82 + .05 * i, 0, 150, 6500, .0005, .05)),
                    (.002, layer('Cloth1', .413, .6, (.42, .40, .46)[i], -1.5, 55, 900, .001, .12)), (.07, layer('Scuff4', .62, .95, .9, -15, 300, 5000))], .5, -1))
save('CutlassCharge', charge)
for i in range(3): save(f'CutlassLunge{i + 1}', lunge[i]); save(f'CutlassHit{i + 1}', hit[i])
o = np.zeros(int(2.3 * SR))
for s, x in ((B['ChargeStart'] + .01, charge), (B['Release'], lunge[0]), (B['Hit'], hit[0])):
    i = int(s * SR)
    if x is hit[0]: o[i:] *= .35                       # desiran diredam tepat saat kena, supaya hantaman bersih
    o[i:i + len(x)] += x
if np.abs(o).max() > .89: o *= .89 / np.abs(o).max()
save('preview_mix', o)
# ===== Ukur, jangan menebak =====
env = lambda x: np.sqrt(np.convolve(x ** 2, np.ones(220) / 220, 'same')); ok = True
def check(n, v, c):
    global ok; ok &= bool(c); print('LULUS' if c else 'GAGAL', n, v)
def cen(x): F = np.abs(np.fft.rfft(x)) ** 2; return int((F * np.fft.rfftfreq(len(x), 1 / SR)).sum() / F.sum())
for i in range(3):
    h, l = hit[i], lunge[i]; eh = env(h); p = eh.argmax(); check(f'Hit{i+1} puncak < 15 ms', round(p / SR * 1000, 1), p / SR < .015)
    d = np.argmax(eh[p:] < eh[p] / 10) / SR; check(f'Hit{i+1} luruh -20 dB 60-260 ms', round(d * 1000), .06 < d < .26)
    check(f'Lunge{i+1} puncak desiran (dtk) 0.05-0.2', round(env(l).argmax() / SR, 3), .03 < env(l).argmax() / SR < .2); check(f'Lunge{i+1} tajam: titik berat > 3000 Hz', cen(l), cen(l) > 3000)
    r = 20 * np.log10(np.sqrt((h[:4410] ** 2).mean()) / np.sqrt((l[:int(.21 * SR)] ** 2).mean())); check(f'Hit{i+1} lebih keras dari desiran >= 3 dB', round(r, 1), r >= 3)
e = env(o); a = int((B['Hit'] - .03) * SR); on = (a + np.argmax(np.diff(e[a:a + 4410]))) / SR; check('Hit menempel di gambar (selisih <= 1 frame)', round(on - B['Hit'], 4), abs(on - B['Hit']) <= 1 / 60)
check('Puncak tidak pecah (<= -1 dBFS)', round(20 * np.log10(np.abs(o).max()), 2), np.abs(o).max() <= .892); print('SEMUA LULUS' if ok else 'ADA YANG GAGAL')
