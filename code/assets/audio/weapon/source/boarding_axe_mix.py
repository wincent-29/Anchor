# Resep suara Boarding Axe (semua dari rekaman yang sudah ada). Jalankan: FFMPEG=<path> python boarding_axe_mix.py
# Hasil: ../BoardingAxe{Swing1,Swing2,SwingHeavy,Hit1,Hit2,HitHeavy,CleaveLift,CleaveHit}.wav. Lebih rendah & lebih "kayu" daripada Cutlass.
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); A = f'{HERE}/..'; sys.path.insert(0, f'{A}/..')
from mixkit import *
kit = Kit(A); L = kit.layer; M = '../../magic/raw/'
# Desiran: bilah lebar (nada agak turun) + kain lengan. Berat = lebih rendah, lebih panjang, ada dorongan udara
swing = [mix([(0, L('Cloth1', .39, .62, .85, -8, 90, 4000)), (0, L(s, a, b, .86, 0, 900, 11000, .02, .08)), (.01, L(s, a, b, .5, -7, 300, 4500, .03, .14))], .5, -8) for s, a, b in (('Swish2', .05, .36), ('Swish3', .13, .42))]
heavy = mix([(0, L('Cloth4', .4, .75, .75, -5, 80, 3000)), (.02, L('Swish1', .33, .66, .78, 0, 850, 10000, .03, .1)), (.03, L('Swish4', .36, .68, .45, -4, 250, 4000, .04, .2)), (.0, L(M + 'Whoosh1', .9, 1.2, 1.1, -9, 90, 900, .06, .12))], .65, -6)
# Kena: sayatan pendek + isi rendah + ketukan logam teredam; berat = tambah hentakan dada
def hit(sl, pk, up, thud, peak, clink, big=0):
    p = [(0, L(sl, pk - .01, pk + .13, up, -1, 500, 9500, .0008, .06)), (.001, L(sl, pk - .009 * .36 * up, pk + .1, .36 * up, 0, 170, 2800, .0008, .09)), (.001, L('Cloth1', .413, .6, .42 * up, -2, 60, 900, .001, .12)), (.001, L(clink, 0, .2, .7, -10, 500, 5000, .0005, .1)), (.07, L('Scuff4', .62, .95, .8, -24, 250, 4000))]
    if big: p.append((0, L(M + 'Boom2', .006, .22, thud, big, 55, 700, .001, .16)))
    return mix(p, .55, peak)
hits = [hit('Slice4', .532, .92, 1, -3.5, 'Clink3'), hit('Slice1', .515, 1.0, 1, -3, 'Clink2'), hit('Slice2', .53, .84, 1.2, -2, 'Clink2', -5), hit('Slice3', .499, .74, .95, -1.2, 'Clink2', -1)]
lift = mix([(0, L('Scuff2', 1.02, 1.35, .9, -8, 120, 5000, .02, .1)), (.05, L('Cloth4', .4, .8, .7, -6, 90, 3500, .04, .15)), (.12, L('Scrape1', 1.7, 2.15, .8, -3, 300, 5500, .2, .12))], .7, -11)
for n, x in (('Swing1', swing[0]), ('Swing2', swing[1]), ('SwingHeavy', heavy), ('Hit1', hits[0]), ('Hit2', hits[1]), ('HitHeavy', hits[2]), ('CleaveLift', lift), ('CleaveHit', hits[3])): kit.save(f'BoardingAxe{n}', x)
# ===== Ukur =====
check = Check(); rms = lambda x, s: np.sqrt((x[:int(s * SR)] ** 2).mean())
for n, h, s in (('Hit1', hits[0], swing[0]), ('Hit2', hits[1], swing[1]), ('HitHeavy', hits[2], heavy), ('CleaveHit', hits[3], heavy)):
    e = env(h); p = e.argmax(); check(f'{n} puncak < 15 ms', round(p / SR * 1000, 1), p / SR < .015); d = np.argmax(e[p:] < e[p] / 10) / SR; check(f'{n} luruh -20 dB 60-260 ms', round(d * 1000), .06 < d < .26)
    r = 20 * np.log10(rms(h, .1) / rms(s, .21)); check(f'{n} >= 3 dB di atas desiran', round(r, 1), r >= 3); check(f'{n} puncak <= -1 dBFS', round(20 * np.log10(np.abs(h).max()), 2), np.abs(h).max() <= .892)
for n, x in (('Swing1', swing[0]), ('Swing2', swing[1]), ('SwingHeavy', heavy)): check(f'{n} titik berat > 3000 Hz', centroid(x), centroid(x) > 3000); check(f'{n} puncak desiran 0,03-0,2 dtk', round(env(x).argmax() / SR, 3), .03 < env(x).argmax() / SR < .2)
# Serempak dengan animasi: desiran dipicu sebelum kena (Config: Cue), hantaman tepat saat kena & menonjol di atas desiran
AN = lambda n: json.load(open(f'{A}/../../animations/BoardingAxe{n}.json'))['beats']
for n, s, h, lead in (('Swing1', swing[0], hits[0], .08), ('Swing2', swing[1], hits[1], .08), ('Swing3', heavy, hits[2], .1), ('CleaveDown', heavy, hits[3], .1)):
    at = AN(n)['Hit']; o = np.zeros(int(2.2 * SR)); i = int((at - lead) * SR); o[i:i + len(s)] += s; t = np.arange(len(o)) / SR; o *= 1 - .6 * np.exp(-np.maximum(t - at, 0) / .05) * (t >= at); q = env(o)[int((at - .015) * SR):int(at * SR)].mean(); i = int(at * SR); o[i:i + len(h)] += h; e = env(o)
    a = int((at - .02) * SR); on = (a + np.argmax(np.diff(e[a:a + 1800]))) / SR; check(f'{n} hantaman menempel (<= 16 ms)', round(on - at, 4), abs(on - at) <= 1 / 60); w = e[i:i + int(.03 * SR)].max(); check(f'{n} >= 6 dB di atas sebelumnya', round(20 * np.log10(w / q), 1), w / q >= 2)
check.done()
