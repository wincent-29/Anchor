# Resep suara Flintlock. Jalankan: python flintlock_mix.py   (tanpa ffmpeg, rekaman dibuka lewat Blender)
# Hasil: ../Flintlock{Fire1-3,Reload,Hit1-2,Ready,Strong1-2,Ping1-3}.wav. Bahan sama dengan Blunderbuss, tetapi lebih tinggi, kering, & pendek (satu peluru). Rekaman tidak ada yang baru.
import os, shutil, subprocess, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); A = f'{HERE}/..'; sys.path[:0] = [f'{A}/..']
import mixkit
from mixkit import *
kit = Kit(A); layer, save = kit.layer, kit.save; M = '../../magic/raw/'
USED = ['BlunderShot1', 'Clink2', 'Clink3', 'Clink4', 'Cloth1', 'Cloth4', 'Scuff1', 'Scuff2', 'Scuff4', 'Slice1', 'Slice3', M + 'Boom1']
if not shutil.which(mixkit.FF):
    with tempfile.TemporaryDirectory() as t:
        code = f"import aud, numpy as np\nfor i, n in enumerate({USED!r}): np.save(rf'{t}/' + str(i), aud.Sound.file(r'{os.path.abspath(A)}/raw/' + n + '.mp3').resample(44100, 2).data().mean(1))"
        subprocess.run([r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe', '--background', '--python-expr', code], check=True, capture_output=True)
        for i, n in enumerate(USED): mixkit.RAW[f'{A}/raw/{n}.mp3'] = np.load(f'{t}/{i}.npy').astype(float)
x = kit.load('BlunderShot1'); on = int(np.argmax(np.abs(x) > .25 * np.abs(x).max())) / SR
fire = []
for i, (p, c, s) in enumerate(((1.3, 'Clink2', 'Scuff4'), (1.22, 'Clink3', 'Scuff2'), (1.38, 'Clink2', 'Scuff1'))):   # letupan kering tinggi + sedikit isi + klik pelatuk
    fire.append(mix([(0, layer('BlunderShot1', on - .003, on + .42, p, 0, 140, 11000, .0006, .25)), (.001, layer('BlunderShot1', on - .002, on + .16, p * .6, -9, 90, 1100, .001, .1)), (0, layer(M + 'Boom1', .012, .2, 1.6 * p, -15, 70, 260, .003, .15)),
                     (0, layer(c, 0, .1, 1.1, -13, 1200, 7000, .0005, .06)), (.09, layer(s, .7, 1.0, 1.1 + .1 * i, -25, 400, 6000, .02, .18))], .5, (-3.2, -3.5, -3)[i], 1.25))
# isi ulang: diputar di 0,45 dtk klip Shoot -> kain 0,04, dua dorongan di moncong 0,25 & 0,37 (klip 0,70 & 0,82), cocking 0,52
TAP = (.25, .37)
reload = mix([(.04, layer('Cloth4', .44, .62, 1.2, -9, 250, 5000, .01, .08)), *[(t, layer('Clink3', 0, .1, .95 + .1 * i, -4 - i, 500, 5000, .0008, .06)) for i, t in enumerate(TAP)], *[(t, layer('Cloth1', .413, .5, .95, -7, 150, 1500, .001, .06)) for t in TAP],
              (.52, layer('Clink4', 0, .08, 1.35, -7, 1000, 7000, .0006, .05))], .7, -11)
# Ricochet Shot: letusan lebih berat (nada turun, badan & gema lebih tebal), pelatuk ditarik siap, dan denging logam yang nadanya melorot tiap pantulan
def glide(x, a, b): r = np.geomspace(a, b, len(x)); t = np.cumsum(r); return np.interp(np.arange(0, t[-1]), t, x)
strong = [mix([(0, layer('BlunderShot1', on - .003, on + .5, p, 0, 90, 10000, .0006, .3)), (.001, layer('BlunderShot1', on - .002, on + .25, p * .6, -5, 60, 900, .001, .15)), (0, layer(M + 'Boom1', .012, .35, 1.2 * p, -9, 45, 240, .003, .25)), (0, layer('Clink2', 0, .1, 1, -13, 1200, 7000, .0005, .06))], .7, -2, 1.5) for p in (1.05, .98)]
ready = mix([(0, layer('Clink4', 0, .08, 1.1, -3, 700, 7000, .0006, .05)), (.07, layer('Clink3', 0, .1, 1.35, 0, 900, 8000, .0006, .06))], .3, -9)
ping = []
for c, a, b in (('Clink2', 1.25, .7), ('Clink3', 1.4, .75), ('Clink2', 1.05, .55)):
    body = glide(layer(c, 0, .3, .5, 0, 1100, 9000, .0006, .2), a, b); ping.append(mix([(0, body), (0, layer('Cloth1', .413, .5, .9, -8, 150, 1800, .001, .06)), (0, layer(c, 0, .06, 1.2, -4, 2000, 10000, .0004, .04))], .45, -5))
hit = [mix([(0, layer(s, pk - .010, pk + .1, .95, -4, 700, 9000, .0008, .05)), (0, layer('Cloth1', .413, .53, .7, 0, 100, 1400, .001, .08)), (.03, layer('Scuff4', .66, .85, 1.3, -16, 600, 6000, .01, .09))], .28, -6) for s, pk in (('Slice1', .515), ('Slice3', .499))]
check = Check(); db = lambda v: 20 * np.log10(v)
for n, s in {**{f'Fire{i+1}': f for i, f in enumerate(fire)}, 'Reload': reload, **{f'Hit{i+1}': h for i, h in enumerate(hit)}, 'Ready': ready, **{f'Strong{i+1}': h for i, h in enumerate(strong)}, **{f'Ping{i+1}': h for i, h in enumerate(ping)}}.items():
    save('Flintlock' + n, s); e = env(s); p = e.argmax(); d = np.argmax(e[p:] < e[p] / 10) / SR; check(f'{n} puncak <= -1 dBFS', round(db(np.abs(s).max()), 1), np.abs(s).max() <= .892)
    if n not in ('Reload', 'Ready'): check(f'{n} puncak < 15 ms', round(p / SR * 1000, 1), p / SR < .015); check(f'{n} luruh -20 dB (30-240 ms)', round(d * 1000), .03 < d < (.45 if n.startswith(('Strong', 'Ping')) else .24))
    print('   titik berat', n, centroid(s), 'Hz')
_, b = wavfile.read(f'{A}/BlunderbussFire1.wav'); check('Lebih tinggi dari Blunderbuss (Hz)', (centroid(fire[0]), centroid(b.astype(float))), centroid(fire[0]) > centroid(b.astype(float)) * 1.1)
check('Jurus lebih rendah dari tembakan biasa (Hz)', (centroid(strong[0]), centroid(fire[0])), centroid(strong[0]) < centroid(fire[0]))
e = env(reload)
for t in TAP: at = t - .03 + e[int((t - .03) * SR):int((t + .05) * SR)].argmax() / SR; check(f'Dorongan menempel di {t}', round(at, 3), abs(at - t) < .02)
check.done()
