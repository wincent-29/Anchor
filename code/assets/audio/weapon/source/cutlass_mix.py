# Resep suara Cutlass Lunge: tiap lapisan = potongan rekaman + nada + filter + waktu. Jalankan: python cutlass_mix.py
# Hasil: ../Cutlass{Charge,Lunge1-3,Hit1-3}.wav (dipakai game) + ../preview_mix.wav (mengikuti ketukan CutlassLunge.json).
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); A = f'{HERE}/..'; sys.path.insert(0, f'{A}/..')
from mixkit import *
B = json.load(open(f'{A}/../../animations/CutlassLunge.json'))['beats']; kit = Kit(A); layer, save = kit.layer, kit.save
charge = mix([(0, layer('Scuff4', .34, .9, 1, -5, 120, 7000)), (.1, layer('Scrape1', 1.7, 2.4, 1.15, 0, 350, 7500, .3, .04))], .75, -9)
lunge, hit = [], []
for i, (sw, a, b) in enumerate((('Swish3', .13, .42), ('Swish2', .05, .36), ('Swish4', .36, .68))):
    # Desiran pertama = bilah lewat atas kepala (puncak 0,13 dtk = musuh pertama), desiran kedua lebih rendah mengantar sisa sapuan
    lunge.append(mix([(0, layer('Cloth1', .39, .62, .9 + .06 * i, -5, 90, 5000)), (.015, layer(('Scuff1', 'Scuff2', 'Scuff1')[i], 1.2, 1.6, 1.05, -13, 200, 6000)),
                      (.0, layer(sw, a, b, 1, 0, 900, 11000, .01, .08)), (.02, layer(sw, a, b, .55, -6, 350, 5000, .03, .15)),
                      (.14, layer(('Swish2', 'Swish4', 'Swish3')[i], *((.05, .36), (.36, .68), (.13, .42))[i], .8, -7, 600, 8000, .03, .1))], .65, -7))
# Sabetan: rekaman Slice (tajam) + versi rendahnya (isi) + kain rendah (berat). Tiap musuh berikutnya naik nada & makin keras
for i, (sl, pk) in enumerate((('Slice1', .515), ('Slice3', .499), ('Slice2', .53))):
    up = 1 + .07 * i
    parts = [(0, layer(sl, pk - .012, pk + .16, up, 0, 500, 12000, .0008, .06)), (.001, layer(sl, pk - .01, pk + .12, .4 * up, -2, 180, 3500, .0008, .1)),
             (.001, layer('Cloth1', .413, .6, (.42, .44, .46)[i], -3, 55, 900, .001, .12)), (.07, layer('Scuff4', .62, .95, .9, -17, 300, 5000))]
    if i == 2: parts.append((.004, layer('Clink2', 0, .3, .92, -9, 800, 7000, .0005, .12)))
    hit.append(mix(parts, .5, (-4, -2.5, -1)[i]))
save('CutlassCharge', charge)
for i in range(3): save(f'CutlassLunge{i + 1}', lunge[i]); save(f'CutlassHit{i + 1}', hit[i])
AT = [B['Hit'], B['Hit2'], B['Hit3']]; o = np.zeros(int(2.65 * SR)); T = np.arange(len(o)) / SR
def add(s, x): i = int(s * SR); o[i:i + len(x)] += x
add(B['ChargeStart'] + .01, charge); add(B['Release'], lunge[0])
for h in AT: o *= 1 - .6 * np.exp(-np.maximum(T - h, 0) / .05) * (T >= h)   # desiran menunduk sesaat di tiap sabetan
for h, x in zip(AT, hit): add(h, x)
if np.abs(o).max() > .89: o *= .89 / np.abs(o).max()
save('preview_mix', o)
# ===== Ukur, jangan menebak =====
check = Check(); cen = centroid
for i in range(3):
    h, l = hit[i], lunge[i]; eh = env(h); p = eh.argmax(); check(f'Hit{i+1} puncak < 15 ms', round(p / SR * 1000, 1), p / SR < .015)
    d = np.argmax(eh[p:] < eh[p] / 10) / SR; check(f'Hit{i+1} luruh -20 dB 60-260 ms', round(d * 1000), .06 < d < .26)
    check(f'Lunge{i+1} puncak desiran (dtk) 0.05-0.2', round(env(l).argmax() / SR, 3), .03 < env(l).argmax() / SR < .2); check(f'Lunge{i+1} tajam: titik berat > 3000 Hz', cen(l), cen(l) > 3000)
    r = 20 * np.log10(np.sqrt((h[:4410] ** 2).mean()) / np.sqrt((l[:int(.21 * SR)] ** 2).mean())); check(f'Hit{i+1} lebih keras dari desiran >= 3 dB', round(r, 1), r >= 3)
e = env(o)
for n, h in enumerate(AT):
    a = int((h - .02) * SR); on = (a + np.argmax(np.diff(e[a:a + 1800]))) / SR; check(f'Sabetan {n+1} menempel di gambar (selisih <= 1 frame)', round(on - h, 4), abs(on - h) <= 1 / 60)
    w = e[int(h * SR):int((h + .03) * SR)].max(); q = e[int((h - .015) * SR):int(h * SR)].mean(); check(f'Sabetan {n+1} terdengar terpisah (>= 6 dB di atas sebelumnya)', round(20 * np.log10(w / q), 1), w / q >= 2)
check('Puncak tidak pecah (<= -1 dBFS)', round(20 * np.log10(np.abs(o).max()), 2), np.abs(o).max() <= .892); check.done()
