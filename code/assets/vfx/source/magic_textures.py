# Tekstur VFX sihir (showcase "Magic Lab"). Semua abu-abu/putih + alpha: warnanya diberi di ParticleEmitter.Color, jadi satu gambar dipakai banyak jurus.
# Jalankan: python magic_textures.py [nama ...]  -> ../<Nama>.png. Flipbook = 4x4 bingkai @256 px (1024 px, batas Roblox).
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter, map_coordinates
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sst = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

def noise(n, beta, seed, lo=1):  # derau berulang (bisa disambung tepinya), 0..1
    r = np.random.default_rng(seed); f = np.hypot(*np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n)); f[0, 0] = 1
    a = np.where(f < lo, 0, f ** -beta); z = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * a).real
    z = (z - z.mean()) / z.std(); return 1 / (1 + np.exp(-1.6 * z))
def grid(n): v = (np.arange(n) + .5) / n * 2 - 1; x, y = np.meshgrid(v, v); return x, y, np.hypot(x, y), np.arctan2(y, x)
def samp(img, x, y): n = img.shape[0]; return map_coordinates(img, [((y + 1) / 2 * n) % n, ((x + 1) / 2 * n) % n], order=1, mode='wrap')
def rgba(lum, a):
    lum = np.broadcast_to(lum, a.shape); return Image.fromarray((np.clip(np.dstack([lum, lum, lum, a]), 0, 1) * 255).astype('uint8'), 'RGBA')
def small(lum, a, s):  # perkecil dengan alpha dikalikan dulu supaya tepinya tidak menggelap
    f = a.shape[0] // s; lum = np.broadcast_to(lum, a.shape); m = lambda q: q.reshape(s, f, s, f).mean((1, 3)); A = m(a); return m(lum * a) / np.maximum(A, 1e-4), A
def book(fn, name, k=4, s=256, ss=2):
    W = Image.new('RGBA', (k * s, k * s), (255, 255, 255, 0))
    for i in range(k * k): l, a = fn(i / (k * k), i, s * ss); l, a = small(l, a, s); W.paste(rgba(np.where(a < .004, 1, l), a), (i % k * s, i // k * s))
    W.save(f'{OUT}/{name}.png')
edge = lambda r: 1 - sst(.86, .98, r)

# ---------- asap kartun: gumpalan diaduk medan pusaran lalu habis terkikis jadi sulur ----------
def smoke(name, seed, bulge=.5, soft=.035):
    n = 512; psi = gaussian_filter(np.random.default_rng(seed).normal(size=(n, n)), 38, mode='wrap'); psi /= psi.std(); vy, vx = np.gradient(psi); k = np.hypot(vx, vy).mean(); vx, vy = -vy / k * -1, -vx / k
    fine = noise(n, 1.5, seed + 1, 4); big = noise(n, 2.2, seed + 2, 2)
    def fr(t, i, N):
        x, y, r, _ = grid(N); px, py = x.copy(), y.copy(); g = .55 + .45 * (1 - (1 - t) ** 2.2); st = 26; T = .12 + .62 * t
        for _ in range(st): dx, dy = samp(vx, px, py), samp(vy, px, py); px -= dx * T / st * .9; py -= dy * T / st * .9
        R = np.hypot(px, py) / g; d = bulge * 1.32 - R + (samp(big, px / g * .8, py / g * .8) - .5) * .62 + (samp(fine, px, py) - .5) * .18
        er = sst(.3, 1, t) * .62; hole = samp(fine, px * .9 + .3, py * .9) * .6 + samp(big, px * 1.2, py * 1.2) * .5
        a = sst(0, soft, d) * (1 - sst(er - .03, er + .03, er * 1.0 + (er - hole))) if er > 0 else sst(0, soft, d)
        lit = .62 + .38 * sst(.06, .22, d + (samp(big, px * 1.3 + .4, py * 1.3 - .25) - .5) * .5)
        return lit, a * edge(r)
    book(fr, name)
# ---------- gumpalan bulat ala anime (pilar, ledakan): gugus bola + sedikit pusaran ----------
def puff(name, seed):
    n = 512; rng = np.random.default_rng(seed); psi = gaussian_filter(rng.normal(size=(n, n)), 46, mode='wrap'); gy, gx = np.gradient(psi); k = np.hypot(gx, gy).mean(); vx, vy = gy / k, -gx / k; fine = noise(n, 1.6, seed + 5, 3)
    A = np.arange(11) / 11 * 6.283 + rng.normal(size=11) * .12; D = rng.uniform(.4, .58, 11); S = rng.uniform(.2, .33, 11); L = [(np.cos(a) * d, np.sin(a) * d, s) for a, d, s in zip(A, D, S)] + [(0, 0, .6)]
    def fr(t, i, N):
        x, y, r, _ = grid(N); g = .62 + .4 * (1 - (1 - t) ** 2.2); px, py = x.copy(), y.copy(); T = .01 + .24 * t ** 1.6
        for _ in range(18): dx, dy = samp(vx, px, py), samp(vy, px, py); px -= dx * T / 18; py -= dy * T / 18
        px, py = px / g, py / g; F = np.stack([1 - np.hypot(px - a, py - b) / s for a, b, s in L]); d = F.max(0) + (samp(fine, px, py) - .5) * .12; top = np.stack([1 - np.hypot(px - a + .05, py - b + .07) / s for a, b, s in L]).max(0)
        er = sst(.35, 1, t); h = samp(fine, px * .55 + .2, py * .55) * .75 + .25 * np.clip(1 - d, 0, 1); a = sst(0, .05, d) * (sst(er * 1.05 - .04, er * 1.05 + .02, 1 - h * .98) if er > 0 else 1)
        return .58 + .2 * sst(.1, .16, top) + .22 * sst(.22, .27, top), a * edge(r)
    book(fr, name)
# ---------- bola tenaga: kabut terang bergejolak ----------
def energy():
    a1, a2 = noise(512, 1.7, 5, 2), noise(512, 1.3, 6, 4)
    def fr(t, i, N):
        x, y, r, th = grid(N); s = .35 + .62 * (1 - (1 - t) ** 2); q = r / s; sw = .5 * (1 - q)
        X, Y = x * np.cos(sw) - y * np.sin(sw), x * np.sin(sw) + y * np.cos(sw)
        n = samp(a1, X / s * .7 + t * .2, Y / s * .7) * .65 + samp(a2, X / s, Y / s - t * .3) * .45
        shell = np.exp(-((q - .78) / .17) ** 2); body = (1 - sst(.5, 1.05, q)) * .75
        d = (body * (1 - .75 * t) + shell * .95) * (.35 + 1.3 * sst(.38, .78, n)); d *= 1 - sst(.55, 1, t) * sst(.25, .75, 1 - n + t * .3)
        return 1, np.clip(d, 0, 1) * edge(r)
    book(fr, 'EnergyBurst')
# ---------- cincin: tebal -> tipis -> putus-putus ----------
def ring():
    nz = noise(512, 1.6, 9, 2)
    def fr(t, i, N):
        x, y, r, th = grid(N); cx, cy = x - .03 * t, y + .02 * t; q = np.hypot(cx, cy); w = .075 * (1 - t) ** 1.3 + .007; w = w * (1 + .55 * np.cos(th - 2.2))
        arc = samp(nz, np.cos(th) * .55 + .1, np.sin(th) * .55); cut = sst(.45, 1, t) * 1.02; keep = sst(cut - .16, cut + .02, arc * .98 + .02) if t > .45 else 1
        core = 1 - sst(w * .35, w, np.abs(q - .8)); glow = np.exp(-(np.abs(q - .8) / (w * 2.2 + .012)) ** 1.3) * .42
        return 1, np.clip(core + glow, 0, 1) * keep * edge(r)
    book(fr, 'RingBreak')
def flipwing():  # kupu-kupu mengepak: lebar sayap = cos
    def wing(d, cx, cy, s, w, fill):  # satu sisi, w = skala lebar (+kanan, -kiri)
        up = [(0, -.05), (.12, -.34), (.34, -.62), (.62, -.74), (.8, -.66), (.82, -.46), (.7, -.2), (.5, -.02), (.26, .06), (0, .06)]
        lo = [(0, .04), (.28, .06), (.5, .1), (.6, .26), (.54, .46), (.4, .58), (.3, .72), (.24, .5), (.1, .3), (0, .16)]
        for p in (up, lo): d.polygon([(cx + a * w * s, cy + b * s) for a, b in spline(p)], fill=fill)
    def spline(p):
        p = np.array(p + p[:1]); t = np.arange(len(p)); from_t = np.linspace(0, len(p) - 1, 90); q = np.stack([np.interp(from_t, t, p[:, k]) for k in (0, 1)], 1)
        ker = np.ones(5) / 5; return np.stack([np.convolve(np.r_[q[-2:, k], q[:, k], q[:2, k]], ker, 'valid') for k in (0, 1)], 1)
    def fr(t, i, N):
        w = .28 + .72 * abs(np.cos(np.pi * t * 2)); M = Image.new('L', (N, N)); V = Image.new('L', (N, N)); d = ImageDraw.Draw(M); v = ImageDraw.Draw(V); c, s = N / 2, N * .46
        for sg, k in ((1, w), (-1, w * .92)):
            wing(d, c, c, s, sg * k, 255); wing(v, c + sg * .05 * s * k, c - .015 * s, s * .74, sg * k, 255)
            for a, b in ((.66, -.6), (.74, -.4), (.5, -.1), (.48, .4), (.34, .55)): v.line((c, c, c + a * sg * k * s, c + b * s), fill=90, width=int(N * .012))
        d.ellipse((c - .035 * s, c - .3 * s, c + .035 * s, c + .42 * s), fill=255)
        m = np.asarray(M.filter(ImageFilter.GaussianBlur(N * .004)), float) / 255; g = np.asarray(M.filter(ImageFilter.GaussianBlur(N * .035)), float) / 255; V = np.asarray(V.filter(ImageFilter.GaussianBlur(N * .008)), float) / 255
        return .5 + .5 * V, np.clip(m * (.8 + .2 * V) + g * .4, 0, 1) * edge(grid(N)[2])
    book(fr, 'Butterfly')
# ---------- petir ----------
def path(p, q, rng, rough, it=6):
    P = [np.array(p, float), np.array(q, float)]
    for k in range(it):
        Q = [P[0]]
        for a, b in zip(P, P[1:]): d = b - a; m = (a + b) / 2 + np.array([-d[1], d[0]]) * rng.normal() * rough; Q += [m, b]
        P = Q
    return P
def strokes(N, lines):  # lines = [(titik, tebal)] -> inti + pendar
    M = Image.new('L', (N, N)); d = ImageDraw.Draw(M)
    for P, w in lines:
        L = len(P) - 1
        for j, (a, b) in enumerate(zip(P, P[1:])): ww = max(1, w * (1 - .75 * abs(2 * j / L - .85) ** 1.6)); d.line((*a, *b), fill=255, width=int(round(ww))); d.ellipse((b[0] - ww / 2, b[1] - ww / 2, b[0] + ww / 2, b[1] + ww / 2), fill=255)
    f = lambda s: np.asarray(M.filter(ImageFilter.GaussianBlur(N * s)), float) / 255
    return np.clip(f(.002) + f(.012) * .75 + f(.035) * .6, 0, 1)
def arcs():
    def fr(t, i, N):
        rng = np.random.default_rng(100 + i); L = []
        for _ in range(rng.integers(1, 3)):
            a = rng.uniform(0, 6.28); b = a + rng.uniform(.9, 2.4); R = lambda: rng.uniform(.45, .8)
            p, q = [(N / 2 * (1 + np.cos(z) * k), N / 2 * (1 + np.sin(z) * k)) for z, k in ((a, R()), (b, R()))]; P = path(p, q, rng, .24); L.append((P, N * rng.uniform(.012, .03)))
            for _ in range(2): k = rng.integers(8, len(P) - 8); o = P[k] + rng.normal(size=2) * N * .13; L.append((path(P[k], o, rng, .25, 4), N * .009))
        return 1, strokes(N, L) * edge(grid(N)[2])
    book(fr, 'LightningArcs')
# ---------- bola putih berduri (fase mengisi) & semburan duri ----------
def spikes(th, r, rng, n, r0, l, w):
    a = np.zeros_like(r)
    for _ in range(n):
        c, L, W = rng.uniform(0, 6.283), l * rng.uniform(.35, 1), w * rng.uniform(.5, 1); dth = np.abs((th - c + np.pi) % (2 * np.pi) - np.pi); k = np.clip((r - r0) / L, 0, 1); a = np.maximum(a, (1 - sst(.75, 1, dth * r / (W * (1 - k) + 1e-4))) * (r < r0 + L))
    return a
def core():
    nz, n2 = noise(512, 1.6, 21, 3), noise(512, 1.9, 22, 2)
    def fr(t, i, N):
        rng = np.random.default_rng(300 + i); x, y, r, th = grid(N); rr = r + (samp(n2, x * .6 + t, y * .6) - .5) * .13; ball = 1 - sst(.5, .53, rr); sp = spikes(th, r, rng, 34, .42, .42, .05)
        hole = sst(.62, .7, samp(nz, x * .45 + np.cos(t * 6.283) * .16, y * .45 + np.sin(t * 6.283) * .16)) * (1 - sst(.28, .46, r)); a = np.maximum(ball, sp); glow = np.exp(-np.maximum(r - .5, 0) / .13) * .55 * (1 - a)
        return 1 - .72 * hole, np.clip(a + glow, 0, 1) * edge(r)
    book(fr, 'SpikedCore')
def burst():
    x, y, r, th = grid(2048); a = spikes(th, r, np.random.default_rng(4), 80, .1, .86, .055); a = np.maximum(a, 1 - sst(.26, .3, r)); g = gaussian_filter(a, 22) * .8; l, a = small(1, np.clip(a + g, 0, 1) * edge(r), 1024); rgba(1, a).save(f'{OUT}/SpikeBurst.png')
# ---------- bola belang (pita berjalan turun, dilihat agak dari atas) ----------
def striped():
    nz = noise(512, 1.2, 33, 6)
    def fr(t, i, N):
        x, y, r, th = grid(N); q = r / .74; z = np.sqrt(np.clip(1 - q * q, 0, 1)); X, Y = x / .74, -y / .74; c, s = np.cos(.55), np.sin(.55); Yw = Y * c + z * s; Zw = -Y * s + z * c; lon = np.arctan2(X, Zw)
        j = (samp(nz, lon / np.pi * .9, Yw * .06 + t) - .5) * .3; v = np.arcsin(np.clip(Yw, -1, 1)) / np.pi * 3.2 + t + j * .25; b = np.abs((v % 1) - .5) * 2; band = sst(.36, .56, b); inside = 1 - sst(.97, 1.0, q); rim = np.exp(-((q - .97) / .07) ** 2)
        glow = np.exp(-np.maximum(q - 1, 0) / .1) * .6 * (q > 1); lum = .3 + .7 * np.maximum(band, rim * .9)
        return np.where(q < 1, lum, .45), np.clip(inside + glow, 0, 1) * edge(r)
    book(fr, 'StripedSphere')
# ---------- jaring listrik di tanah ----------
def net():
    n = 512; rng = np.random.default_rng(8); nz = noise(n, 1.5, 41, 3)
    def fr(t, i, N):
        pts = np.random.default_rng(60 + i // 2).uniform(-1.1, 1.1, (70, 2)); x, y, r, th = grid(N); wx, wy = x + (samp(nz, x, y) - .5) * .22, y + (samp(nz, y + .5, x) - .5) * .22
        D = np.sort(np.stack([np.hypot(wx - a, wy - b) for a, b in pts]), 0)[:2]; e = D[1] - D[0]; w = .05 * (1 - t * .8) * (1.5 - r); c = 1 - sst(w * .4, w + .004, e); blot = sst(.6, .68, samp(nz, x * .7 + i * .13, y * .7)) * (1 - t)
        gate = sst(t * .9 - .1, t * .9 + .1, samp(nz, x * .5 + .2, y * .5 + .6) * 1.1); a = np.clip(np.maximum(c, blot * .9) * gate, 0, 1) * (1 - sst(.62, .95, r + (samp(nz, x, y) - .5) * .3)); g = gaussian_filter(a, N * .014) * 1.1
        return 1, np.clip(a + g, 0, 1) * edge(r)
    book(fr, 'GroundNet')
# ---------- gambar tunggal ----------
def glow(): x, y, r, _ = grid(256); rgba(1, np.clip(np.exp(-(r / .36) ** 1.6) - .03, 0, 1) * edge(r)).save(f'{OUT}/Glow.png')
def star():
    x, y, r, _ = grid(1024); f = lambda a, b, L, w: np.exp(-np.abs(b) / (w * np.clip(1 - np.abs(a) / L, 1e-4, 1) ** 2.2)) * (np.abs(a) < L)
    a = f(x, y, .97, .05) + f(y, x, .97, .05) + np.exp(-(r / .085) ** 1.4) * 1.4 + np.exp(-(r / .3) ** 1.1) * .28; rgba(1, np.clip(a, 0, 1) * edge(r)).resize((512, 512), 1).save(f'{OUT}/StarFlare.png')
def shard(): x, y, r, _ = grid(512); w = .2 * np.clip(1 - np.abs(y + .15) / np.where(y < -.15, .78, 1.08), 0, 1); a = 1 - sst(.7, 1, np.abs(x) / (w + 1e-4)); g = gaussian_filter(a, 18) * .7; rgba(.8 + .2 * (x < 0), np.clip(a + g, 0, 1) * edge(r)).resize((256, 256), 1).save(f'{OUT}/Shard.png')
def brush():  # sapuan kuas kering, berulang ke arah X (untuk Beam / Trail)
    n = 1024; r = np.random.default_rng(12); z = r.normal(size=(256, n)); f = np.abs(np.fft.fftfreq(n) * n); s = np.fft.ifft(np.fft.fft(z, axis=1) * np.exp(-(f / 7) ** 2), axis=1).real; s = gaussian_filter(s, (1.6, 0), mode='nearest'); s = (s - s.mean()) / s.std()
    y = np.abs((np.arange(256) + .5) / 128 - 1)[:, None]; a = sst(-.12, .06, .74 - y + s * .13) * (1 - .55 * sst(.9, 1.5, s) * sst(.15, .5, y)); rgba(np.clip(.86 + .14 * s, .55, 1), a * (1 - sst(.93, 1, y))).save(f'{OUT}/BrushStreak.png')
def wisp():  # sulur melengkung
    x, y, r, th = grid(1024); nz = noise(1024, 1.7, 50, 3); q = np.hypot(x * .95 + .06, y); k = (th + np.pi) / (2 * np.pi); w = .13 * np.sin(np.pi * np.clip(k / .72, 0, 1)) ** 1.5; a = 1 - sst(.8, 1.05, np.abs(q - .7 + .12 * k + (nz - .5) * .05) / (w + 1e-4)); rgba(.75 + .25 * nz, a * (k < .72) * edge(r)).resize((512, 512), 1).save(f'{OUT}/Wisp.png')
def cracks():
    N = 2048; rng = np.random.default_rng(77); M = Image.new('L', (N, N)); d = ImageDraw.Draw(M)
    def go(p, ang, L, w, dep):
        n = int(L / 26)
        for j in range(n):
            ang += rng.normal() * .28; q = p + np.array([np.cos(ang), np.sin(ang)]) * 26; ww = w * (1 - j / n) + 1.5; d.line((*p, *q), fill=255, width=int(ww)); d.ellipse((q[0] - ww / 2, q[1] - ww / 2, q[0] + ww / 2, q[1] + ww / 2), fill=255); p = q
            if dep < 3 and rng.random() < .16: go(p, ang + rng.choice([-1, 1]) * rng.uniform(.5, 1.1), L * (1 - j / n) * .62, ww * .65, dep + 1)
    for k in range(13): go(np.array([N / 2, N / 2]) + rng.normal(size=2) * 60, k / 13 * 6.283 + rng.normal() * .15, N * rng.uniform(.3, .47), 34, 0)
    a = np.asarray(M, float) / 255; x, y, r, _ = grid(N); nz = noise(1024, 1.8, 78, 2); nz = np.kron(nz, np.ones((2, 2))); sc = (1 - sst(.1, .75, r + (nz - .5) * .3)) * .85; l, a = small(0 * a + .02, np.maximum(a, sc) * (1 - sst(.8, .97, r)), 1024); rgba(l, a).save(f'{OUT}/GroundCrack.png')
def impact():  # bingkai hantaman satu layar (RGB jadi, tidak diwarnai)
    N = 1024; x, y, r, th = grid(N); rng = np.random.default_rng(3); f = lambda a, b, L, p: np.abs(b) < .42 * np.clip(1 - np.abs(a) / L, 0, 1) ** p
    s = (f(x, y, 1.6, 3.6) | f(y, x, 1.6, 3.6)).astype(float); g = gaussian_filter(s, 34); im = np.dstack([s + g * .25, s + g * .28, s + g * 1.15]); Image.fromarray((np.clip(im, 0, 1) * 255).astype('uint8')).save(f'{OUT}/ImpactStar.png')
    ray = np.zeros(4096); [ray.__setitem__(slice(c, c + w), h) for c, w, h in zip(rng.integers(0, 4000, 90), rng.integers(12, 90, 90), rng.uniform(.3, 1, 90))]; R = ray[((th + np.pi) / 6.2832 * 4095).astype(int)]; gr = rng.random((N, N))
    ink = R * sst(.34, .42, r) * (1 - sst(.5 + .42 * R, .62 + .5 * R, r)) + .8 * R * sst(.95, 1.15, r); v = 1 - (gr < ink * 1.25); v = np.asarray(Image.fromarray((v * 255).astype('uint8')).filter(ImageFilter.MedianFilter(3)), float) / 255; Image.fromarray((np.dstack([v] * 3) * 255).astype('uint8')).save(f'{OUT}/ImpactInk.png')
    nz = noise(4096 // 4, 1.2, 4, 8); b = samp(nz, th / np.pi * 1.0, 0 * th + .2); v = np.exp(-((r - .5 - .05 * b) / (.05 + .1 * b)) ** 2) * sst(.3, .7, b); im = np.dstack([v, v, np.clip(v + gaussian_filter(v, 30) * .5, 0, 1)]); Image.fromarray((im * 255).astype('uint8')).save(f'{OUT}/ImpactRing.png')
ALL = dict(SmokeA=lambda: smoke('SmokeA', 1), SmokePuff=lambda: puff('SmokePuff', 7), EnergyBurst=energy, RingBreak=ring, Butterfly=flipwing, LightningArcs=arcs, SpikedCore=core, SpikeBurst=burst, StripedSphere=striped, GroundNet=net, Glow=glow, StarFlare=star, Shard=shard, BrushStreak=brush, Wisp=wisp, GroundCrack=cracks, Impact=impact)
for n in sys.argv[1:] or ALL: ALL[n](); print(n, flush=True)
