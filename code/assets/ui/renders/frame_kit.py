# Potongan UI Main Game & Lobby tanpa bingkai emas: kertas bertepi terbakar & kayu tua (pilihan user 2026-12-28, opsi A),
# ikon mata uang datar bersegi (acuan: Sea of Thieves), dan aura tool.
#   python renders/frame_kit.py            -> frames/*.png, frames/*.svg (koin), tool_icons/*Aura.png
import os
import numpy as np
from scipy.ndimage import gaussian_filter as blur
from PIL import Image, ImageDraw

UI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT, TOOLS = os.path.join(UI, 'frames'), os.path.join(UI, 'tool_icons')
rng = np.random.default_rng(4)


def rgb(h): return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


def noise(h, w, s):
    m = int(max(h, w, 8 * np.max(s)))
    n = blur(rng.standard_normal((m, m)), s, mode='wrap')
    return (n / n.std())[:h, :w]


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def inside(w, h, r, pad, disc=False):
    """Jarak ke tepi (positif = di dalam)."""
    y, x = np.mgrid[0:h, 0:w] + .5
    if disc: return min(w, h) / 2 - pad - np.hypot(x - w / 2, y - h / 2)
    qx, qy = abs(x - w / 2) - (w / 2 - pad - r), abs(y - h / 2) - (h / 2 - pad - r)
    return -(np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r)


def picture(c, a):
    return Image.fromarray(np.dstack([np.clip(c, 0, 255), np.clip(a, 0, 1) * 255]).astype('uint8'), 'RGBA')


def shadow(im, size, alpha, dy):
    a = np.asarray(im)[..., 3] / 255.
    s = np.roll(blur(a, size), dy, 0) * alpha
    out = picture(np.zeros(a.shape + (3,)), s)
    out.alpha_composite(im)
    return out


def paper(w, h, pad=9, k=1., disc=False):
    d = inside(w, h, 4, pad, disc) + k * (noise(h, w, 14) * 1.5 + noise(h, w, 4) + noise(h, w, 1.3) * .45)
    c = rgb('ecdcb8') + noise(h, w, 50)[..., None] * 2 + noise(h, w, 12)[..., None] * 1.2 + noise(h, w, .8)[..., None] * 1.3
    c = c * (1 - .42 * (1 - step(0, 26 * k, d))[..., None] * np.array([.75, 1, 1.25]))
    burnt = (1 - step(0, 5 * k, d))[..., None] * .6
    c = c * (1 - burnt) + rgb('3a2212') * burnt
    return shadow(picture(c, step(-.7, .7, d)), 3 * min(k, 1), .5, 3)


STAIN = '5e3a18'


def stain(w, h, folds=True, disc=False, fade=True):
    """Lapisan noda transparan untuk kertas (user 2026-12-28: kertas jangan polos, noda halus & tidak mengganggu teks).
    Terpisah dari kertas karena 9-slice Roblox memotong bagian tengah bila panel lebih kecil dari gambarnya; noda yang
    menyatu dengan kertas menampakkan garis sambungan. Mengembalikan alpha; acaknya sendiri supaya potongan lain tetap."""
    global rng
    main, rng = rng, np.random.default_rng(11)
    m, d = min(w, h), inside(w, h, 4, 0, disc)
    a = .055 * np.clip(noise(h, w, m * (.15 if folds else .4)) + .4 * noise(h, w, m * (.06 if folds else .16)) + .2, 0, 2.2)  # bercak
    a = a + .15 * (1 - step(0, m * .34, d + noise(h, w, m * .05) * m * .03))                                    # tepi menggelap
    if folds:
        y, x = np.mgrid[0:h, 0:w]
        for cx, cy, r in ((.80, .78, .20), (.17, .27, .13)):                                                    # bekas basah
            q, r = np.hypot(x - cx * w, y - cy * h) + noise(h, w, 18) * 6, r * m
            a = a + .045 * np.exp(-((q - r) / 3.5) ** 2) + .03 * (1 - step(r - 10, r, q))
        for t, line in ((x, w / 3), (x, 2 * w / 3), (y, h / 2)):                                                # lipatan
            a = a + .10 * np.exp(-((t - line + noise(h, w, 40) * 1.6) / 1.9) ** 2) * (.55 + .45 * step(-1, 1, noise(h, w, 30)))
    a = np.maximum(a + .012 * noise(h, w, 1.6), 0)
    if fade: a = a * step(0, m * .03, d)
    rng = main
    return a


def aged(*size, disc=False):
    """Kertas yang tidak dipakai sebagai 9-slice: noda langsung menyatu."""
    im = np.asarray(paper(*size, disc=disc)).astype(float)
    k = stain(*size[:2], folds=False, disc=disc, fade=False)[..., None]
    return picture(im[..., :3] * (1 - k) + rgb(STAIN) * k, im[..., 3] / 255.)


def wood(w, h, base='4a3122', pad=6, planks=1):
    d = inside(w, h, 5, pad) + noise(h, w, 5) * .8 + noise(h, w, 1.5) * .3
    m = max(h, w, 720)
    n, b = blur(rng.standard_normal((h, m)), (1.1, 45)), blur(rng.standard_normal((h, m)), (5, 90))
    c = rgb(base) * (1 + .06 * n / n.std() + .09 * b / b.std())[:, :w, None]
    y = np.arange(h)[:, None]
    for i in range(1, planks):
        line = pad + (h - 2 * pad) * i / planks
        c = c * (1 - .6 * np.exp(-((y - line) / 1.6) ** 2) + .14 * np.exp(-((y - line - 4) / 1.6) ** 2))[..., None]
    c = c * (1 - .38 * (1 - step(0, 10, d)))[..., None]
    c = c + (np.exp(-((y - pad - 4) / 2.) ** 2) * (d > 2))[..., None] * 24
    return shadow(picture(c, step(-.7, .7, d)), 2, .5, 2)


# ---------- Lobby ----------
def scroll():
    """Tombol PLAY: kertas di antara dua gulungan kayu tua."""
    w, h = 772, 278
    im = Image.new('RGBA', (w, h))
    im.alpha_composite(aged(w - 60, h - 56, 9), (30, 28))
    rod = np.asarray(wood(h - 12, 62)).astype(float)
    k = 1 - .55 * ((np.arange(62) - 24) / 38.) ** 2  # membulat: terang di kiri tengah, gelap di tepi
    rod[..., :3] = np.clip(rod[..., :3] * k[:, None, None] * 1.15, 0, 255)
    rod = Image.fromarray(rod.astype('uint8'), 'RGBA').rotate(90, expand=True)
    for x in (4, w - 66): im.alpha_composite(rod, (x, 6))
    return im


def degild(name, target, rim=None):
    """Potongan lama: warna emasnya saja yang diganti. rim = hanya cincin luar (gambar mode)."""
    im = np.asarray(Image.open(f'{UI}/play_menu/{name}.png').convert('RGBA')).astype(float)
    c = im[..., :3]; hi, lo = c.max(-1), c.min(-1)
    sat = (hi - lo) / np.maximum(hi, 1)
    gold = (step(.2, .35, sat) if rim else step(.45, .62, sat)) * step(110, 150, hi) * (c[..., 0] > c[..., 2] * 1.6)
    if rim:
        h, w = gold.shape; y, x = np.mgrid[0:h, 0:w]
        gold = gold * (np.hypot(x - w / 2, y - h / 2) > rim)
    tone = rgb(target) * (.45 + .75 * np.minimum(c.mean(-1), 185) / 170.)[..., None]
    out = c * (1 - gold[..., None]) + tone * gold[..., None]
    return picture(out, im[..., 3] / 255.)


# ---------- Mata uang: bidang datar bersegi, tanpa garis tepi ----------
def ring(n, r, turn=0., jitter=()):
    a = np.arange(n) / n * 2 * np.pi + np.radians(turn)
    k = np.array([1 + (jitter[i % len(jitter)] if jitter else 0) for i in range(n)])
    return [(128 + r * k[i] * np.cos(a[i]), 128 + r * k[i] * np.sin(a[i])) for i in range(n)]


def coin(sides, tones, emblem):
    """tones: gelap, sedang, terang, cekungan, lambang, bayangan lambang."""
    dark, mid, light, dish, mark, mark2 = tones
    jitter = (0, -.025, .01, -.015, .015)
    out, inn = ring(sides, 116, 8, jitter), ring(sides, 82, 8, jitter)
    shapes = []
    for i in range(sides):
        j = (i + 1) % sides
        nx, ny = (out[i][0] + out[j][0]) / 2 - 128, (out[i][1] + out[j][1]) / 2 - 128
        lit = -(nx * .55 + ny * .83) / np.hypot(nx, ny)  # cahaya dari kiri atas
        shapes.append((light if lit > .35 else mid if lit > -.45 else dark, [out[i], out[j], inn[j], inn[i]]))
    shapes.append((dish, inn))
    for index, poly in enumerate(emblem): shapes.append(((mark, mark2)[poly[0]], poly[1]))
    return shapes


def star(points, ro, ri):
    """Mawar kompas: tiap ujung dibelah dua bidang, terang & gelap."""
    faces = []
    for i in range(points):
        a, s = 2 * np.pi * i / points - np.pi / 2, np.pi / points
        p = lambda r, t: (128 + r * np.cos(t), 128 + r * np.sin(t))
        faces += [(0, [(128, 128), p(ri, a - s), p(ro, a)]), (1, [(128, 128), p(ro, a), p(ri, a + s)])]
    return faces


COINS = {
    'Gold': coin(11, ('b9770f', 'e3a51f', 'ffd24d', '8a5410', 'ffd96a', 'e0a024'), star(4, 66, 20)),
}


def draw_coin(name, shapes):
    k = 6
    im = Image.new('RGBA', (256 * k, 256 * k))
    d = ImageDraw.Draw(im)
    svg = []
    for color, pts in shapes:
        d.polygon([(x * k, y * k) for x, y in pts], fill='#' + color, outline='#' + color, width=5)
        svg.append(f'<polygon fill="#{color}" points="' + ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts) + '"/>')
    im.resize((256, 256), Image.LANCZOS).save(f'{OUT}/Coin{name}.png')
    with open(f'{OUT}/Coin{name}.svg', 'w') as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256" viewBox="0 0 256 256">' + ''.join(svg) + '</svg>')


def auras():
    """Aura = alpha tool yang dikaburkan (putih, diwarnai kode sesuai tier) + pendar kotak di luar slot."""
    for f in sorted(os.listdir(TOOLS)):
        if not f.endswith('.png') or f.endswith('Aura.png'): continue
        a = np.asarray(Image.open(f'{TOOLS}/{f}').convert('RGBA').resize((256, 256), Image.LANCZOS))[..., 3] / 255.
        a = np.pad(a, 32)
        g = np.clip(blur(a, 5) * 1.0 + blur(a, 14) * 1.5, 0, 1)
        picture(np.full(g.shape + (3,), 255.), g).save(f'{TOOLS}/{f[:-4]}Aura.png')
    d = inside(256, 256, 14, 52)
    g = np.where(d > 0, 1, np.exp(-(np.minimum(d, 0) / 12) ** 2)) * step(0, 14, inside(256, 256, 60, 0))
    picture(np.full((256, 256, 3), 255.), g).save(f'{OUT}/SlotAura.png')


if __name__ == '__main__':
    for name, im in {
        'PaperPanel': paper(1000, 760, 12), 'PaperRow': paper(720, 160, 8, .7), 'PaperBar': paper(800, 120, 8, .7),
        'PaperRound': aged(248, 250, 9, .8, disc=True), 'WoodPlaque': wood(444, 140, '4a3122', 7, 3),
        'WoodButton': wood(464, 160), 'WoodSquare': wood(160, 160), 'RedButton': wood(464, 160, '7c2a20'),
        'RedBanner': wood(720, 150, '7c2a20'),
    }.items(): im.save(f'{OUT}/{name}.png')
    dark = np.asarray(wood(800, 120, '33231f', 8))
    for name, im in {
        'PlayScroll': scroll(), 'DarkBar': Image.fromarray(dark, 'RGBA'),
        'CardSelected': degild('CardSelected', '8e2c22'), 'SlotFilled': degild('SlotFilled', '6b4630'),
        **{f'Mode{m}': degild(f'Mode{m}', '6b4630', 98) for m in ('Easy', 'Medium', 'Hard', 'Extreme')},
    }.items(): im.save(f'{OUT}/{name}.png')
    for name, shapes in COINS.items(): draw_coin(name, shapes)
    auras()
    for name, a in {'StainPanel': stain(1024, 768), 'StainRow': stain(1024, 256, folds=False)}.items():
        picture(np.ones(a.shape + (3,)) * rgb(STAIN), a).save(f'{OUT}/{name}.png')
