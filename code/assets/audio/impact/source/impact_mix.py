# Resep suara bahan sasaran (dilapis di atas suara kena senjata), pemain terluka, dan musuh kalah.
# Hasil: ../Impact{Bone,Wet,Cloth}1-3.wav, ImpactPlate1-2.wav, ImpactKill.wav, HurtSelf1-2.wav, HurtAlly.wav.
# Jalankan: FFMPEG=... python impact_mix.py
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); A = f'{HERE}/..'; sys.path.insert(0, f'{A}/..')
from mixkit import *
kit = Kit(A); layer, W = kit.layer, '../../weapon/raw/'
out = {}
def cut(n, long=.2, pitch=1, gain=0, **k):  # puncaknya selalu jatuh di milidetik ke-7, jadi semua lapisan menghantam bersamaan
    x = kit.load(n); p = env(x).argmax() / SR; a = p - .007 * pitch
    return layer(n, max(a, 0), min(a + long, len(x) / SR), pitch, gain, fi=.003, **k)

for i, (n, m) in enumerate((('Bone1', 'Bone4'), ('Bone2', 'Bone3'), ('Bone3', 'Bone1'))):  # retak kering + isi rendah + derak kecil menyusul
    out[f'ImpactBone{i+1}'] = mix([(0, cut(n, hp=350, lp=11000, long=.16)), (0, cut(m, pitch=.55, gain=-5, hp=140, lp=1800)),
                                   (.055, cut(m, pitch=1.35, gain=-13, hp=1500, long=.1))], .34, -3)
for i, (n, m) in enumerate((('Wet3', 'Coat1'), ('Wet1', 'Coat2'), ('Wet2', 'Coat3'))):  # tamparan basah + badan berat; rekaman 2 mulai pelan, jadi diberi hentakan dari 3
    p = [(0, cut(n, hp=300, lp=9000, long=.2, gain=(0, -2, -3)[i], fo=.09)), (0, cut(m, pitch=.7, gain=-2, lp=900))]
    if i: p.append((0, cut('Wet3', pitch=(.85, 1.15)[i - 1], gain=-3, hp=400, long=.09)))
    out[f'ImpactWet{i+1}'] = mix(p, .36, -3)
for i, (n, m) in enumerate((('Coat1', 'Coat2'), ('Coat2', 'Coat3'), ('Coat3', 'Coat2'))):  # tumpul: kain & kulit
    out[f'ImpactCloth{i+1}'] = mix([(0, cut(n, lp=6000, long=.16)), (0, cut(m, pitch=.62, gain=-4, lp=700)),
                                    (.002, layer(W + 'Slice%d' % (i + 1), (.515, .499, .53)[i] - .008, (.515, .499, .53)[i] + .05, .6, -11, 700, 5000, .001, .03))], .3, -3)
for i, (c, p) in enumerate((('Clink2', .62), ('Clink3', .74))):  # pelat zirah: denting tertahan, tidak nyaring
    out[f'ImpactPlate{i+1}'] = mix([(0, layer(W + c, 0, .26, p, 0, 500, 6500, .0008, .16)), (0, layer(W + c, 0, .12, p * .5, -3, 180, 2200, .0008, .08)),
                                    (0, cut('Coat2', pitch=.8, gain=-9, lp=900, long=.1))], .42, -5)
out['ImpactKill'] = mix([(0, cut('Coat3', pitch=.5, gain=0, lp=900)), (0, cut('Bone2', pitch=.7, gain=-5, hp=300, lp=7000)),
                         (0, layer(W + 'Slice3', .491, .62, .55, -4, 400, 6000, .001, .08)), (.03, layer(W + 'Cloth1', .413, .6, .5, -6, 60, 900, .004, .12))], .5, -2)
for i, (n, m) in enumerate((('Coat3', 'Coat1'), ('Coat2', 'Coat3'))):  # pemain terluka: hentakan dalam & teredam, tidak mirip suara pukulan sendiri
    out[f'HurtSelf{i+1}'] = mix([(0, cut(n, pitch=.9, lp=4500, gain=3, hp=250, long=.18)), (0, cut(m, pitch=.5, gain=-3, lp=600, hp=90)),
                                 (.003, layer(W + ('Slice2', 'Slice4')[i], (.522, .5)[i], (.59, .57)[i], .5, -5, 500, 3500, .001, .05))], .4, -2)
out['HurtAlly'] = mix([(0, cut('Coat1', pitch=.95, lp=3000, long=.15)), (0, cut('Coat2', pitch=.6, gain=-8, lp=600))], .28, -6)

check = Check()
for n, x in out.items():
    kit.save(n, x); e = env(x); p = e.argmax(); d = np.argmax(e[p:] < e[p] / 10) / SR
    check(f'{n} puncak < 15 ms', round(p / SR * 1000, 1), p / SR < .015); check(f'{n} luruh 20 dB 25-260 ms, titik berat {centroid(x)} Hz', round(d * 1000), .025 < d < .26)
c = lambda n: centroid(out[n])
check('Tulang lebih tajam dari basah & kain', (c('ImpactBone1'), c('ImpactWet1'), c('ImpactCloth1')), c('ImpactBone1') > 1.4 * c('ImpactCloth1'))
check.done()
