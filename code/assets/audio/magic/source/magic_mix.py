# Suara 5 jurus Arcane Staff: satu rekaman utuh per jurus, ketukannya dibaca dari MagicConfig.luau. Jalankan: python magic_mix.py (butuh FFMPEG)
# Hasil: ../Magic{Burst,Orb,Dive,Pillar,Sphere}.wav. Gaya: 4 jurus kupu-kupu = gelap & berat; Thunder Sphere = petir anime (kurva keras-pelannya mengikuti video contoh).
import json, os, subprocess, sys, tempfile
import numpy as np
from scipy.ndimage import gaussian_filter1d
HERE = os.path.dirname(os.path.abspath(__file__)); A = f'{HERE}/..'; CODE = f'{A}/../../..'; sys.path.insert(0, f'{A}/..')
from scipy.signal import butter, sosfilt
from mixkit import *
tmp = tempfile.mktemp('.json'); subprocess.run([sys.executable, f'{CODE}/assets/models/source/luau_config.py', f'{CODE}/src/magiclab/Shared/MagicConfig.luau', tmp], check=True)
BEAT = {n: m['Beat'] for n, m in json.load(open(tmp))['Moves'].items()}; kit = Kit(A); CLINK = '../../weapon/raw/Clink2'
def at(T, n, a, b, pk, pitch=1, gain=0, **k):  # letakkan rekaman supaya detik `pk`-nya jatuh tepat di T; yang mulai sebelum 0 dipotong
    s = T - (pk - a) / pitch
    if s < 0: a -= s * pitch; s = 0
    return (s, kit.layer(n, a, b, pitch, gain, **k))
def hit(T, n, a, b, pk, pitch=1, gain=0, **k): return at(T, n, max(a, pk - .008 * pitch), b, pk, pitch, gain, **{'fi': .003, **k})  # dentuman: bagian sebelum puncak dibuang supaya mulai tepat di T
def boom(T, g=0, p=1): return [hit(T, 'Boom1', 0, 1.6, .012, .8 * p, g - 4, lp=1400, fo=.8), hit(T, 'Boom2', .09, 2.2, .121, .62 * p, g - 5, lp=260, fo=1.0)]
def ping(T, g=-9): return [at(T, CLINK, .0, .48, .004, 1.5, g, hp=1500, fo=.25), at(T, CLINK, .0, .48, .004, .75, g - 4, hp=500, fo=.3)]
def flaps(T, d, g=-14, p=1): return [(T, kit.layer('Wings1', .7, min(5, .7 + d * p), p, g, hp=180, lp=6000, fi=.04, fo=.5))]
def duck(o, T, k=.85, a=.06): t = np.arange(len(o)) / SR; return o * (1 - k * np.exp(-((t - (T - .02)) / a) ** 2) * (t < T))  # hening sesaat sebelum ledakan
def body(x, k=.9): # nada tengah dari gesekan jenuh, supaya ledakan tetap terdengar di speaker HP yang tidak punya bass
    m = sosfilt(butter(2, (250, 3200), 'band', fs=SR, output='sos'), np.tanh(x * 3)); return x + m * k
def track(parts, dur, hits, peak=-1.5, grit=.55):  # ledakan dicampur terpisah supaya lapisan lain menunduk dulu
    a = np.zeros(int(dur * SR)); b = a.copy()
    for s, x in parts: i = int(s * SR); x = x[:len(a) - i]; a[i:i + len(x)] += x
    for T, H in hits:
        a = duck(a, T)
        for s, x in H: i = int(s * SR); x = x[:len(b) - i]; b[i:i + len(x)] += x
    o = np.tanh((a * .7 + body(b, grit)) * 1.25); t = np.arange(len(o)) / SR; o *= np.minimum((t[-1] - t) / .5, 1); return o / np.abs(o).max() * 10 ** (peak / 20)

def burst(B):
    f, b = B['Flash'], B['Blast']
    return [at(f, 'Suck1', 1.2, 2, 1.995, 1.1, -5, hp=60, lp=3500, fi=.1, fo=.01), at(f + .08, 'Whoosh1', .6, 1.6, 1.057, 1.3, -12, lp=4000, fi=.1, fo=.2), at(b - .02, 'Suck2', .2, 1.32, 1.31, 1.35, -5, hp=70, lp=3000, fi=.2, fo=.01),
            *flaps(f, .75, -11, 1.25), *flaps(b + .25, 1.9, -13, 1.1), at(b + .3, 'Fire1', 0, 2.2, .5, .8, -12, lp=2500, fi=.25, fo=.9)], b + 2.2, [
            (f, [hit(f, 'Blast2', .2, .9, .246, 1.1, -7, hp=50, lp=5000, fo=.4), *boom(f, -7, 1.3), *ping(f, -16)]),
            (b, [hit(b, 'Blast2', .2, 2.6, .246, .72, -1, lp=6500, fo=1.4), hit(b, 'Blast1', .215, 1.8, .321, .6, -5, lp=1800, fo=1), *boom(b, 0, .9)])]
def orb(B):
    s, b, k = B['Star'], B['Burst'], B['Smoke']
    return [at(s, 'Suck2', .3, 1.32, 1.31, 1.9, -6, hp=90, lp=4000, fi=.1, fo=.01), *ping(s, -5), at(b + .25, 'Fire2', 0, 1.7, .1, .8, -9, lp=3000, fi=.08, fo=.9),
            at(k + .45, 'Whoosh1', .1, 2, 1.057, .7, -7, lp=1800, fi=.4, fo=.6), at(k + .3, 'Fire1', 0, 2.2, .5, .6, -9, lp=1400, fi=.3, fo=1), *flaps(k, 1.8, -13, 1.15)], b + 2.6, [
            (b, [hit(b, 'Blast1', .215, 2.6, .321, .78, -1, lp=7000, fo=1.4), hit(b, 'Strike3', .2, .8, .291, .7, -10, hp=300, lp=6000, fo=.4), *boom(b, 0, .95)])]
def dive(B):
    s, d, h, b, k, c = (B[x] for x in ('Star', 'Dash', 'Hit', 'Blast', 'Dark', 'Clear'))
    return [at(.2, 'Whoosh1', .6, 1.6, 1.057, 1.4, -7, lp=5000, fi=.08, fo=.2), *ping(s, -4), at(h - .06, 'Whoosh2', .4, 1.5, .995, 1.15, -1, fi=.15, fo=.08), at(h - .1, 'Fire2', .1, .9, .5, 1.3, -9, hp=200, lp=6000, fi=.2, fo=.1),
            at(b - .01, 'Suck1', 1.55, 2, 1.995, 1.6, -6, hp=80, lp=4000, fi=.05, fo=.005), at(k + .2, 'Boom2', .09, 2.6, .3, .45, -4, lp=170, fi=.3, fo=.8), at(c, 'Suck2', .3, 1.5, 1.312, .8, -15, lp=900, fi=.4, fo=.2),
            *flaps(k + .1, 1.6, -12, .9), at(c + .1, 'Fire1', 0, 2, .5, .7, -13, lp=1600, fi=.3, fo=.8)], b + 2.6, [
            (h, [hit(h, 'Strike2', .42, .9, .503, .8, -6, hp=120, lp=7000, fo=.2), *boom(h, -5, 1.5)]),
            (b, [hit(b, 'Blast4', .1, 3, .19, .68, 0, lp=6000, fo=1.6), hit(b, 'Blast3', .4, 2, .511, .6, -5, lp=2200, fo=1), *boom(b, 1, .8)])]
def pillar(B):
    m, u, f = B['Mark'], B['Erupt'], B['Fade']
    return [at(u, 'Suck1', .9, 2, 1.995, 1.9, -4, hp=50, lp=2500, fi=.15, fo=.005), at(m, 'Boom2', .05, 1, .121, .5, -8, lp=160, fi=.02, fo=.3),
            *[(u + .1 + i * 1.05, kit.layer('Fire2', .1 + .25 * i, 1.7, (.75, .68)[i], (-3, -5)[i], lp=3800, fi=.15, fo=.6)) for i in range(2)], at(u + .9, 'Fire1', 0, 3, .9, .55, -6, lp=900, fi=.4, fo=1.4),
            at(u + .5, 'Whoosh1', .1, 2.4, 1.057, .6, -9, lp=1500, fi=.4, fo=.8), *flaps(u + .3, 1.5, -14, .8), *flaps(f - .1, 1.8, -8, 1.35), at(f + .1, 'Whoosh1', .5, 1.8, 1.057, 1.1, -8, lp=4500, fi=.1, fo=.5)], f + 1.9, [
            (u, [hit(u, 'Blast3', .379, 2.6, .511, .72, 0, lp=6000, fo=1.3), hit(u, 'Fire2', 0, 1.2, .102, .9, -3, fo=.6), *boom(u, 0, .85)])]
ZAPS = []
def sphere(B):
    c, s, r, l, d, a = (B[x] for x in ('Cast', 'Strike', 'Return', 'Land', 'Detonate', 'Aftershock')); arcs = []
    for i, n in enumerate(('Arc1', 'Arc2', 'Arc3')): arcs.append((c, kit.layer(n, (1, 1, 1.3)[i], (1, 1, 1.3)[i] + a + 1.4 - c, 1, (-12, -5, -6)[i], hp=(1400, 1100, 2500)[i], lp=13000, fi=1.2, fo=1)))
    zap = lambda T, g, n='Strike3', p=1.6: at(T, n, dict(Strike3=.24, Strike2=.45, Strike1=.46)[n], dict(Strike3=.62, Strike2=.8, Strike1=.85)[n], dict(Strike3=.291, Strike2=.503, Strike1=.511)[n], p, g, hp=500, lp=11000, fo=.2)
    ZAPS.extend([zap(c - .1 + T, g, n, p) for T, g, n, p in ((.81, -14, 'Strike3', 1.9), (1.34, -11, 'Strike2', 1.7), (1.79, -10, 'Strike3', 1.5), (2.17, -8, 'Strike1', 1.6), (2.96, -6, 'Strike2', 1.4), (5.1, -8, 'Strike3', 1.5), (5.44, -6, 'Strike1', 1.4), (5.55, -8, 'Strike3', 1.8), (5.75, -6, 'Strike2', 1.5), (6.0, -4, 'Strike1', 1.25), (6.3, -4, 'Strike3', 1.2), (7.75, -9, 'Strike3', 1.3), (8.1, -13, 'Strike2', 1.6))])  # sambaran kecil: ditambahkan setelah volume diatur supaya tidak ikut diratakan
    rng = np.random.default_rng(7); ZAPS.extend(zap(T, -13 - 5 * rng.random(), ('Strike3', 'Strike2', 'Strike1')[k % 3], 1.7 + rng.random()) for k, T in enumerate([*np.sort(rng.uniform(.6, 3.2, 12)), *np.sort(rng.uniform(4.9, 6.6, 10)), *np.sort(rng.uniform(7.5, 8.8, 7))]))
    rumble = [(T, kit.layer('Fire2', .2, 1.7, .5, g, lp=300, fi=.6, fo=.8)) for T, g in ((.1, -7), (1.2, -5), (2.2, -4), (3.5, -7), (4.8, -4), (5.6, -2))]
    return [*arcs, *rumble, at(c + .2, 'Whoosh1', .5, 1.6, 1.057, 1.3, -9, lp=6000, fi=.1, fo=.2), *ping(.8, -14), at(s - .01, 'Suck1', .2, 2, 1.995, .9, -5, hp=120, lp=7000, fi=1, fo=.005), at(l - .01, 'Suck2', .4, 1.32, 1.31, 1.2, -5, hp=100, lp=6000, fi=.2, fo=.005), at(d - .01, 'Suck1', .4, 2, 1.995, 1.0, -3, hp=80, fi=.8, fo=.005)], B['End'] + 1.1, [
            (s, [hit(s, 'Strike2', .42, 2.2, .503, 1, 0, hp=90, fo=1), hit(s, 'Strike3', .26, 1.8, .291, .8, -4, lp=7000, fo=.9), *boom(s, -7, 1.3)]),
            (l, [hit(l, 'Blast2', .2, 2.2, .246, .8, 0, fo=1.1), hit(l, 'Strike1', .47, 1.6, .511, .9, -5, hp=200, fo=.8), *boom(l, 3, 1)]),
            (d, [hit(d, 'Blast4', .1, 3, .19, .8, 2, fo=1.4), hit(d, 'Strike4', .33, 3, .369, .85, 0, hp=60, fo=1.6), hit(d, 'Strike2', .46, 1.5, .503, 1.2, -3, hp=400, fo=.6), *boom(d, 4, .8)]),
            (a + .03, [hit(a + .03, 'Blast3', .45, 2.8, .511, .9, -3, fo=1.5), hit(a + .03, 'Strike1', .47, 2.6, .511, 1.1, -5, hp=200, fo=1.2), *boom(a + .03, -4, 1.2)])]
# Kurva keras-pelan video contoh (dB RMS, detik jurus): dipakai sebagai pengatur volume & pembanding Thunder Sphere
REF = [(.1, -26), (1, -23), (2, -21), (3.2, -17), (3.6, -15.4), (4.3, -17), (4.6, -17.5), (4.68, -11.9), (5.0, -13.5), (5.4, -18), (6.6, -14), (6.74, -10.6), (6.95, -12.5), (7.06, -16.9), (7.2, -14.2), (7.9, -17), (8.8, -21), (9.9, -30)]
def ride(o, peak=-1.5):
    t = np.arange(len(o)) / SR; lvl = lambda x, w: 10 * np.log10(gaussian_filter1d(x ** 2, w * SR, mode='nearest') + 1e-7)
    for _ in range(3): o = np.tanh(o * 10 ** (gaussian_filter1d(np.clip(np.interp(t, *zip(*REF)) - lvl(o, .05), -14, 14), .02 * SR) / 20) * 1.02)
    return o * 10 ** (peak / 20) / np.abs(o).max()

check = Check(); t10 = lambda o, a, b: 20 * np.log10(np.sqrt((o[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)
for n, f in dict(Burst=burst, Orb=orb, Dive=dive, Pillar=pillar, Sphere=sphere).items():
    if sys.argv[1:] and n not in sys.argv[1:]: continue
    parts, dur, hits = f(BEAT[n]); o = track(parts, dur, hits);
    if n == 'Sphere':
        o = ride(o); p = 10 ** (-1.5 / 20)
        for s, x in ZAPS: i = int(s * SR); o[i:i + len(x)] += x[:len(o) - i] * .5
        o = np.tanh(o / p) * p
        for T, _ in hits: o = duck(o, T, .85, .045)
    o = o * 10 ** (-1.5 / 20) / np.abs(o).max(); kit.save(f'Magic{n}', o); e = env(o)
    for T, _ in hits:
        w = e[int((T - .05) * SR):int((T + .06) * SR)]; on = T - .05 + np.argmax(w > w.max() * .5) / SR; check(f'{n} {T:.2f}: suara menempel di gambar (selisih <= 1 frame)', round(on - T, 4), abs(on - T) <= 1 / 60)
        r = t10(o, T, T + .12) - t10(o, T - .1, T - .01); check(f'{n} {T:.2f}: ledakan menonjol >= 6 dB dari sebelumnya', round(r, 1), r >= 6)
    F = np.abs(np.fft.rfft(o)) ** 2; q = np.fft.rfftfreq(len(o), 1 / SR); low = F[q < 250].sum() / F.sum(); check(f'{n} porsi bawah 250 Hz', round(low, 2), (.25 if n == 'Sphere' else .5) < low < .85)
    hi = sosfilt(butter(4, 300, 'high', fs=SR, output='sos'), o)
    for T, _ in hits: r = t10(hi, T, T + .2) - t10(o, T, T + .2); check(f'{n} {T:.2f}: tetap terdengar di speaker HP (di atas 300 Hz turun <= 8 dB)', round(r, 1), r >= -8)
    check(f'{n} puncak <= -1 dBFS, panjang {dur:.1f} dtk, titik berat {centroid(o)} Hz', round(20 * np.log10(np.abs(o).max()), 2), np.abs(o).max() <= .892)
    if n == 'Sphere':
        D = [(T, round(t10(o, T, T + .1), 1), R) for T, R in REF if .5 < T < 8.5]; off = np.median([x - y for _, x, y in D]); D = [(T, round(x - off, 1), R) for T, x, R in D]; dev = max(abs(x - y) for _, x, y in D); print(D); check('Sphere mengikuti kurva video (meleset <= 4 dB)', round(dev, 1), dev <= 4)
check.done()
