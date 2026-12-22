# Resep suara Blunderbuss. Jalankan: python blunderbuss_mix.py   (tanpa ffmpeg, rekaman dibuka lewat Blender)
# Hasil: ../Blunderbuss{Fire1-3,Kick1-2,Reload,Hit1-2}.wav. Rekaman baru hanya BlunderShot1 (ElevenLabs gratis); lainnya dipakai ulang.
import glob, os, shutil, subprocess, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); A = f'{HERE}/..'; sys.path[:0] = [f'{A}/..', f'{A}/../animations/source']
import mixkit
from mixkit import *
kit = Kit(A); layer, save = kit.layer, kit.save; M = '../../magic/raw/'
USED = ['BlunderShot1', 'Clink2', 'Clink3', 'Cloth1', 'Cloth4', 'Scuff1', 'Scuff2', 'Scuff4', 'Scrape1', 'Slice1', 'Slice3', M + 'Boom1', M + 'Boom2', M + 'Fire2', M + 'Blast3']
if not shutil.which(mixkit.FF):
    with tempfile.TemporaryDirectory() as t:
        code = f"import aud, numpy as np\nfor i, n in enumerate({USED!r}): np.save(rf'{t}/' + str(i), aud.Sound.file(r'{os.path.abspath(A)}/raw/' + n + '.mp3').resample(44100, 2).data().mean(1))"
        subprocess.run([r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe', '--background', '--python-expr', code], check=True, capture_output=True)
        for i, n in enumerate(USED): mixkit.RAW[f'{A}/raw/{n}.mp3'] = np.load(f'{t}/{i}.npy').astype(float)
x = kit.load('BlunderShot1'); on = int(np.argmax(np.abs(x) > .25 * np.abs(x).max())) / SR   # saat letusan mulai
fire = []
for i, (p, c, s) in enumerate(((1, 'Clink2', 'Scuff4'), (.93, 'Clink3', 'Scuff2'), (1.06, 'Clink2', 'Scuff1'))):   # letupan kering + isi rendah + serpihan logam yang jatuh
    fire.append(mix([(0, layer('BlunderShot1', on - .003, on + .5, p, 0, 90, 9500, .0008, .3)), (.001, layer('BlunderShot1', on - .002, on + .2, p * .55, -5, 60, 900, .001, .12)), (0, layer(M + 'Boom1', .012, .3, 1.15 * p, -8, 50, 220, .003, .22)),
                     (0, layer(c, 0, .12, .8, -12, 900, 6000, .0005, .08)), (.10, layer(s, .7, 1.05, .9 + .1 * i, -21, 300, 5000, .02, .2))], .62, (-2.5, -2.8, -2.2)[i], 1.3))
kick = []
for i, p in enumerate((.82, .88)):   # letusan lebih rendah & panjang + semburan api + pasir terlempar
    kick.append(mix([(0, layer('BlunderShot1', on - .003, on + .55, p, 0, 60, 9000, .0008, .3)), (.001, layer('BlunderShot1', on - .002, on + .3, p * .62, -8, 45, 900, .0005, .2)), (0, layer(M + ('Boom2', 'Boom1')[i], (.1, .012)[i], (.62, .5)[i], 1.2, -8, 42, 200, .002, .3)),
                     (.004, layer(M + 'Blast3', .49, 1.0, 1.1, -6, 150, 3500, .004, .35)), (.05, layer(M + 'Fire2', .08, .6, 1.2, -19, 500, 6000, .03, .35)), (.16, layer(('Scuff2', 'Scuff4')[i], .95 if i == 0 else .62, 1.4 if i == 0 else 1.1, .85, -20, 250, 5000, .03, .25))], 1.0, -1.2, 1.5))
# isi ulang: mulai diputar di 0,52 dtk klip Shoot -> kain kantong 0,10, butiran masuk laras 0,30-0,55, tepukan 0,60
reload = mix([(.04, layer('Cloth4', .44, .62, 1.1, -7, 200, 5000, .01, .08)), (.27, layer('Scuff1', 1.18, 1.62, 1.5, -5, 900, 8000, .03, .1)), (.33, layer('Scrape1', 2.0, 2.3, 1.7, -14, 900, 6000, .03, .1)), (.38, layer('Clink3', 0, .1, 1.3, -14, 1500, 8000, .001, .06)),
              (.60, layer('Clink2', 0, .16, .62, -3, 300, 4500, .0006, .1)), (.60, layer('Cloth1', .413, .52, .8, -4, 120, 1400, .001, .07))], .85, -9)
hit = [mix([(0, layer(s, pk - .010, pk + .12, .8, -4, 600, 8000, .0008, .06)), (0, layer('Cloth1', .413, .56, .55, 0, 80, 1200, .001, .1)), (.03, layer('Scuff4', .66, .9, 1.2, -14, 500, 5000, .01, .1))], .32, -5) for s, pk in (('Slice1', .515), ('Slice3', .499))]
out = {**{f'Fire{i+1}': f for i, f in enumerate(fire)}, **{f'Kick{i+1}': k for i, k in enumerate(kick)}, 'Reload': reload, **{f'Hit{i+1}': h for i, h in enumerate(hit)}}
check = Check(); db = lambda v: 20 * np.log10(v)
for n, s in out.items():
    save('Blunderbuss' + n, s); e = env(s); p = e.argmax(); d = np.argmax(e[p:] < e[p] / 10) / SR
    check(f'{n} puncak <= -1 dBFS', round(db(np.abs(s).max()), 1), np.abs(s).max() <= .892)
    if n != 'Reload': lim = .45 if 'Kick' in n else .26; check(f'{n} puncak < 15 ms', round(p / SR * 1000, 1), p / SR < .015); check(f'{n} luruh -20 dB (60-{lim*1000:.0f} ms)', round(d * 1000), .06 < d < lim)
    print('   titik berat', n, centroid(s), 'Hz')
rms = lambda s: np.sqrt((s[:8820] ** 2).mean()); check('Kick lebih berat dari Fire (dB, 0,2 dtk pertama)', round(db(rms(kick[0]) / rms(fire[0])), 1), rms(kick[0]) > rms(fire[0]) * 1.15)
check('Fire >= 3 dB di atas Reload', round(db(np.abs(fire[0]).max() / np.abs(reload).max()), 1), np.abs(fire[0]).max() > np.abs(reload).max() * 1.41)
e = env(reload); check('Tepukan menempel di 0,60', round(.55 + e[int(.55 * SR):].argmax() / SR, 3), abs(.55 + e[int(.55 * SR):].argmax() / SR - .60) < .017); check.done()
