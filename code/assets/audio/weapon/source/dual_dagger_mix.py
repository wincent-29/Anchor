# Resep suara Dual Dagger dari rekaman yang sudah ada (tanpa ElevenLabs baru). Jalankan: python dual_dagger_mix.py (butuh ffmpeg / FFMPEG)
# Hasil: ../DualDagger{Swish1,Swish2,Hit1,Hit2,Hit3,Cross,Vault,Pounce}.wav. Waktu mengikuti BEATS di dual_dagger_moves.py.
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); A = f'{HERE}/..'; sys.path.insert(0, f'{A}/..'); sys.path.insert(0, f'{A}/../../animations/source')
from mixkit import *
kit = Kit(A); layer = kit.layer; O = {}
SW = dict(Swish1=(.396, .6), Swish2=(.085, .33), Swish3=(.16, .4), Swish4=(.405, .62)); SL = dict(Slice1=.515, Slice2=.53, Slice3=.499)
sw = lambda n, pitch, gain, hp=900, lp=11000, fi=.01, fo=.06: layer(n, *SW[n], pitch, gain, hp, lp, fi, fo)
# Tebasan biasa: bilah kecil = lebih pendek & lebih tinggi dari Cutlass, sedikit gesekan kain di bawahnya
O['Swish1'] = mix([(0, sw('Swish3', 1.3, 0)), (.01, sw('Swish4', .8, -9, 500, 5000)), (0, layer('Cloth1', .39, .5, 1.1, -13, 200, 3500))], .3, -8)
O['Swish2'] = mix([(0, sw('Swish2', 1.38, 0)), (.01, sw('Swish1', .84, -9, 500, 5000)), (0, layer('Cloth1', .4, .52, 1.18, -13, 200, 3500))], .3, -8)
for i, (n, pk) in enumerate(SL.items()):   # kena: sayatan kering + isi pendek; yang ketiga lebih berat untuk jurus
    up, heavy = (1.12, 1.2, 1.0)[i], i == 2
    parts = [(0, layer(n, pk - .012, pk + .12, up, 0, 600, 12000, .0008, .05)), (.001, layer(n, pk - .01, pk + .11, .46 * up, -3, 220, 3800, .0008, .08)), (.001, layer('Cloth1', .413, .56, (.52, .56, .44)[i], -5 if not heavy else -2, 80 if not heavy else 55, 1000, .001, .1))]
    if heavy: parts.append((.004, layer('Clink2', 0, .2, .95, -11, 900, 7000, .0005, .09)))
    O[f'Hit{i + 1}'] = mix(parts, .4, (-4, -4, -1.5)[i])
# Tebas silang: dua desiran hampir bersamaan (kanan 0, kiri +0,035) yang menutup rendah
O['Cross'] = mix([(0, sw('Swish4', 1.05, 0)), (.035, sw('Swish2', 1.18, -1)), (.03, sw('Swish3', .6, -5, 350, 5000, .02, .12)), (0, layer('Cloth1', .37, .6, .9, -8, 100, 4000))], .5, -5)
# Salto: injakan, kain berputar, lalu sol mendarat & meluncur (Land = 0,42 dtk setelah Launch)
O['Vault'] = mix([(0, layer('Scuff1', 1.43, 1.6, 1.05, -5, 150, 6000)), (.02, layer('Cloth4', .46, .95, 1.2, -4, 150, 5000, .05, .2)), (.12, sw('Swish1', .5, -9, 300, 4000, .05, .2)),
                 (.42, layer('Scuff2', 1.086, 1.5, .85, -1, 90, 5000, .001, .25)), (.42, layer('Cloth1', .413, .56, .42, -3, 50, 700, .001, .1))], 1.0, -7)
# Terjang: sol menolak + dorongan angin, puncak desiran saat bilah robek keluar (Rip - Pounce = 0,20)
O['Pounce'] = mix([(0, layer('Scuff2', 1.07, 1.3, 1.1, -7, 150, 6000, .001)), (.03, layer('Cloth1', .37, .6, .85, -4, 90, 4500)), (.05, sw('Swish3', .62, -4, 350, 6000, .03, .15)), (.13, sw('Swish2', 1.02, 0)), (.16, sw('Swish4', 1.12, -2))], .6, -4.5)
for n, x in O.items(): kit.save(f'DualDagger{n}', x)
check = Check(); rms = lambda x, a, b: np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean())
for i in (1, 2, 3):
    h = O[f'Hit{i}']; e = env(h); p = e.argmax(); check(f'Hit{i} puncak < 15 ms', round(p / SR * 1000, 1), p / SR < .015); d = np.argmax(e[p:] < e[p] / 10) / SR; check(f'Hit{i} luruh 60-260 ms', round(d * 1000), .06 <= d <= .26)
    s = O[('Swish1', 'Swish2', 'Cross')[i - 1]]; q = 20 * np.log10(rms(h, 0, .1) / rms(s, 0, .18)); check(f'Hit{i} >= 3 dB di atas desiran', round(q, 1), q >= 3)
for n in ('Swish1', 'Swish2', 'Cross', 'Pounce'): check(f'{n} titik berat > 3000 Hz', centroid(O[n]), centroid(O[n]) > 3000)
for n, a, b in (('Swish1', .02, .12), ('Swish2', .02, .12), ('Cross', .02, .16), ('Pounce', .15, .3)): q = env(O[n]).argmax() / SR; check(f'{n} puncak di {a}-{b} dtk', round(q, 3), a <= q <= b)
e = env(O['Vault']); q = (int(.4 * SR) + e[int(.4 * SR):].argmax()) / SR; check('Vault mendarat di 0,42 (<= 1 bingkai)', round(q, 3), abs(q - .42) < .025)
check('Puncak semua <= -1 dBFS', round(max(20 * np.log10(np.abs(x).max()) for x in O.values()), 2), max(np.abs(x).max() for x in O.values()) <= .892); check.done()
