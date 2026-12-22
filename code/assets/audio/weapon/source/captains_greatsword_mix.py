# Resep suara Captain's Greatsword dari rekaman yang sudah ada (weapon/raw + magic/raw). Jalankan: FFMPEG=... python captains_greatsword_mix.py
# Hasil: ../Greatsword{Swing1,Swing2,Leap,Fall,Slam,Drag,Hit1,Hit2}.wav. Puncak ayunan di PEAK dtk, jadi dimulai sedini itu sebelum hitbox.
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); A = f'{HERE}/..'; sys.path.insert(0, f'{A}/..')
from mixkit import *
kit = Kit(A); layer = kit.layer; M = '../../magic/raw/'; PEAK = .13
def at(T, n, a, b, pk, pitch=1, gain=0, **k):   # detik `pk` rekaman jatuh di T; yang mulai sebelum 0 dipotong
    s = T - (pk - a) / pitch
    if s < 0: a -= s * pitch; s = 0
    return (s, layer(n, a, b, pitch, gain, **k))
hit = lambda T, n, b, pk, pitch=1, gain=0, **k: (T, layer(n, pk - .004 * pitch, b, pitch, gain, **{'fi': .0015, **k}))   # hantaman: mulai tepat di puncaknya
def fade(x, t0, d): t = np.arange(len(x)) / SR; return x * np.where(t > t0, 10 ** (-(t - t0) / d), 1)   # luruh 20 dB tiap d dtk setelah t0
O = {}
for i, (a, b) in enumerate((('Swish2', 'Swish4'), ('Swish3', 'Swish1'))):   # bilah panjang: desiran lebar + udara rendah
    pk = dict(Swish1=.46, Swish2=.17, Swish3=.25, Swish4=.51)
    O[f'Swing{i + 1}'] = mix([at(PEAK, a, pk[a] - .12, pk[a] + .2, pk[a], .82, 0, hp=700, lp=11000, fi=.02, fo=.1), at(PEAK + .02, b, pk[b] - .1, pk[b] + .16, pk[b], .48, -4, hp=220, lp=5000, fi=.03, fo=.14),
                              at(PEAK, M + 'Whoosh1', .8, 1.35, 1.05, 1.25, -9, hp=80, lp=1200, fi=.06, fo=.15), at(.05, 'Cloth1', .37, .6, .42, .8, -11, hp=90, lp=3000)], .6, -7)
O['Leap'] = mix([(0, layer('Scuff2', 1.0, 1.4, .85, -7, 150, 5000, .002, .15)), at(.05, 'Cloth1', .36, .62, .42, .72, 0, hp=70, lp=4000), at(.14, 'Swish4', .4, .68, .51, .6, -4, hp=400, lp=7000, fi=.03, fo=.12)], .55, -9)
O['Fall'] = mix([at(.2, M + 'Whoosh1', .6, 1.2, 1.05, 1.5, -4, hp=90, lp=2500, fi=.08, fo=.04), at(.2, 'Swish2', .05, .27, .17, .55, 0, hp=350, lp=8000, fi=.05, fo=.05)], .3, -6)
slam = [hit(0, M + 'Boom1', .8, .012, 1.05, -2, lp=900, fo=.4), hit(0, M + 'Blast2', .8, .246, 1.3, -4, hp=90, lp=4200, fo=.3), hit(.001, 'Slice1', .7, .515, .42, 0, hp=250, lp=6500, fo=.1), hit(.002, 'Clink2', .3, .004, .55, -9, hp=500, lp=5000, fo=.12)]
O['Slam'] = mix([(s, fade(x, .03, .19)) for s, x in slam] + [(.09, layer('Scuff1', 1.42, 1.62, .7, -15, 200, 4500, .01, .12)), (.2, layer('Scuff4', .62, 1.1, .8, -17, 250, 5000, .02, .3)), (.34, layer('Scuff2', 1.05, 1.5, .75, -20, 250, 4000, .02, .3))], .95, -1.2, 1.5)
O['Drag'] = mix([(0, layer('Scrape1', 1.75, 2.35, 1.0, 0, 400, 7000, .04, .2)), (.0, layer('Scuff1', 1.2, 1.6, .7, -6, 120, 2500, .03, .15))], .55, -11)
for i, (sl, pk, p) in enumerate((('Slice3', .499, .92), ('Slice2', .53, 1.0))):
    O[f'Hit{i + 1}'] = mix([(s, fade(x, .025, .17)) for s, x in [hit(0, sl, pk + .16, pk, p, 0, hp=450, lp=10000, fo=.07), hit(.001, sl, pk + .12, pk, .36 * p, 0, hp=130, lp=2800, fo=.12), hit(.001, 'Cloth1', .6, .42, .4, -2, hp=55, lp=800, fo=.14), hit(.004, 'Clink2', .3, .004, .7, -13, hp=600, lp=5000, fo=.1)]], .5, -2.2)
for n, x in O.items(): kit.save(f'Greatsword{n}', x)
check = Check(); db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()))
for n in ('Hit1', 'Hit2', 'Slam'):
    e = env(O[n]); p = e.argmax(); d = np.argmax(e[p:] < e[p] / 10) / SR; check(f'{n} puncak < 15 ms', round(p / SR * 1000, 1), p / SR < .015); check(f'{n} luruh -20 dB 60-260 ms', round(d * 1000), .06 < d < .26)
    for s in ('Swing1', 'Swing2'): r = db(O[n][:4410]) - db(O[s][:int(.25 * SR)]); check(f'{n} >= 3 dB di atas {s}', round(r, 1), r >= 3)
for s in ('Swing1', 'Swing2'): e = env(O[s]).argmax() / SR; check(f'{s} puncak di PEAK (selisih <= 25 ms)', round(e, 3), abs(e - PEAK) < .025); check(f'{s} titik berat > 3000 Hz', centroid(O[s]), centroid(O[s]) > 3000)
e = env(O['Fall']).argmax() / SR; check('Fall puncak sebelum 0,24', round(e, 3), .12 < e < .24)
for n, x in O.items(): check(f'{n} puncak <= -1 dBFS, mulai <= 10 ms', (round(20 * np.log10(np.abs(x).max()), 1), len(x) / SR, round(np.argmax(np.abs(x) > .004) / SR, 3)), np.abs(x).max() <= .892 and np.argmax(np.abs(x) > .004) / SR <= .02)
check.done()
