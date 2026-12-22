# Resep suara Boarding Pike dari rekaman yang sudah ada (tanpa prompt baru).  python boarding_pike_mix.py   (FFMPEG = letak ffmpeg bila tidak di PATH)
# Hasil: ../PikeThrust1-3 (desiran, mulai 0,05 dtk sebelum kena), PikeHit1-3, PikeRush (lari, langkah tiap 0,16 dtk), PikeShove (dorongan akhir).
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); A = f'{HERE}/..'; sys.path.insert(0, f'{A}/..')
from mixkit import *
kit = Kit(A); layer = kit.layer; SW = (('Swish3', .13, .42), ('Swish2', .05, .36), ('Swish4', .36, .68)); SL = (('Slice1', .515), ('Slice3', .499), ('Slice2', .53)); STEP = .16
def whoosh(i, up, dur, peak, body):   # tusukan: pendek & rapat; batang bergeser di telapak, lalu udara
    sw, a, b = SW[i]; return mix([(0, layer(sw, a, b, 1.16 * up, 0, 1100, 12000, .008, .07)), (.01, layer(sw, a, b, .7 * up, -8, 400, 5000, .02, .1)), (0, layer('Scrape1', 1.7, 1.9, 1.3 * up, -13, 500, 6000, .01, .08)), (0, layer('Cloth1', .39, .56, .95 * up, body, 90, 4000))], dur, peak)
def stab(i, up, peak, heavy=0):       # kena: ujung tajam, isi kain padat, ketukan batang kayu
    sl, pk = SL[i]; p = [(0, layer(sl, pk - .012, pk + .10, 1.08 * up, 0, 600, 11000, .0008, .05)), (.001, layer(sl, pk - .01, pk + .11, .36 * up, 0, 160, 2600, .0008, .08)), (.001, layer('Cloth1', .413, .58, .40 * up, -1 + heavy, 55, 800, .001, .1)), (.05, layer('Scuff4', .62, .9, .9, -18, 300, 5000))]
    if heavy: p += [(.003, layer('Clink2', 0, .25, .7, -11, 500, 5000, .0005, .1)), (.0, layer('../../magic/raw/Boom1', 0, .4, 1, -7, 45, 260, .002, .2))] if os.path.exists(f'{A}/../magic/raw/Boom1.mp3') else []
    x = mix(p, .55 if heavy else .42, peak); return x * 10 ** (-np.maximum(np.arange(len(x)) / SR - .05, 0) * 70 / 20)   # ekor diperpendek supaya kering
thrust = [whoosh(i, (1, 1.05, .96)[i], .42, -8, -9) for i in range(3)]; hit = [stab(i, (1, 1.06, .95)[i], -3) for i in range(3)]; shove = stab(2, .9, -1, 4)
rush = [(0, layer('Cloth1', .39, .62, .8, -3, 90, 4500)), (0, layer('Swish2', .05, .36, .5, -7, 300, 4000, .05, .2))]
for k in range(8): sc = ('Scuff1', 'Scuff2')[k % 2]; rush += [(.10 + k * STEP, layer(sc, 1.2, 1.38, (.82, .9)[k % 2] * (1 + .02 * (k % 3)), -4, 90, 5000, .003, .06)), (.12 + k * STEP, layer('Cloth4' if k % 2 else 'Cloth1', .39, .5, .9, -12, 200, 5000, .01, .05))]
rush = mix(rush, 1.5, -7); T = np.arange(len(rush)) / SR; rush *= np.clip((1.45 - T) / .15, 0, 1)
for n, x in [(f'PikeThrust{i + 1}', thrust[i]) for i in range(3)] + [(f'PikeHit{i + 1}', hit[i]) for i in range(3)] + [('PikeRush', rush), ('PikeShove', shove)]: kit.save(n, x)
check = Check(); rms = lambda x, d: np.sqrt((x[:int(d * SR)] ** 2).mean()); dB = lambda q: 20 * np.log10(q)
for n, h in [(f'Hit{i + 1}', hit[i]) for i in range(3)] + [('Shove', shove)]:
    e = env(h); p = e.argmax(); check(f'{n} puncak < 15 ms', round(p / SR * 1000, 1), p / SR < .015); d = np.argmax(e[p:] < e[p] / 10) / SR; check(f'{n} luruh -20 dB 60-260 ms', round(d * 1000), .06 < d < .26)
for i, l in enumerate(thrust):
    check(f'Thrust{i + 1} tajam: titik berat > 3000 Hz', centroid(l), centroid(l) > 3000); p = env(l).argmax() / SR; check(f'Thrust{i + 1} puncak 0,02-0,15 dtk', round(p, 3), .02 < p < .15); r = dB(rms(hit[i], .1) / rms(l, .2)); check(f'Hit{i + 1} >= 3 dB di atas desiran', round(r, 1), r >= 3)
check('Shove lebih keras dari Hit', round(dB(rms(shove, .15) / rms(hit[0], .15)), 1), rms(shove, .15) > rms(hit[0], .15))
for x in thrust + hit + [rush, shove]: 
    if np.abs(x).max() > .892: check('Puncak <= -1 dBFS', round(dB(np.abs(x).max()), 2), False)
check.done()
