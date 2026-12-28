# Ikon Lobby = siluet bersih satu warna, keluarga yang sama dengan ikon HUD Main Game (glyphs.py). Putih, diwarnai ImageColor3.
#   python renders/lobby_icons.py        -> hud/{Logbook,Shop,Quest,Classes,Invite,Lock,Star}.png
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HUD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'hud')
N, GAP = 1024, 22


class Glyph:
    """Kanvas 1024. gap = bagian baru memotong celah kosong di sekelilingnya (batas antar-bagian)."""
    def __init__(self): self.im = Image.new('L', (N, N))

    def put(self, mask, gap=GAP):
        if gap: self.im.paste(0, mask=mask.filter(ImageFilter.GaussianBlur(gap * .7)).point(lambda v: 255 if v > 14 else 0))
        self.im.paste(255, mask=mask)

    def poly(self, pts, gap=GAP):
        m = Image.new('L', (N, N)); ImageDraw.Draw(m).polygon(pts, fill=255); self.put(m, gap)

    def shape(self, kind, box, gap=GAP, **k):
        m = Image.new('L', (N, N)); getattr(ImageDraw.Draw(m), kind)(box, fill=255, **k); self.put(m, gap)

    def cut(self, kind, box, **k): getattr(ImageDraw.Draw(self.im), kind)(box, fill=0, **k)

    def save(self, name):
        m = self.im.filter(ImageFilter.GaussianBlur(9)).point(lambda v: 255 if v > 127 else 0).filter(ImageFilter.GaussianBlur(2))
        out = Image.new('RGBA', (N, N), (255, 255, 255, 0)); out.putalpha(m)
        a = np.asarray(m) > 127; y, x = np.where(a); cx, cy = (x.min() + x.max()) / 2, (y.min() + y.max()) / 2
        r = max(np.ptp(x), np.ptp(y)) / 2 / .94
        out = out.crop((int(cx - r), int(cy - r), int(cx + r), int(cy + r))).resize((256, 256), Image.LANCZOS)
        white = Image.new('RGBA', (256, 256), (255, 255, 255, 0)); white.putalpha(out.getchannel('A')); white.save(f'{HUD}/{name}.png', optimize=True)


def curve(p0, p1, p2, p3, n=30):
    t = np.linspace(0, 1, n)[:, None]; p = [np.array(q, float) for q in (p0, p1, p2, p3)]
    return [tuple(q) for q in (1 - t) ** 3 * p[0] + 3 * (1 - t) ** 2 * t * p[1] + 3 * (1 - t) * t ** 2 * p[2] + t ** 3 * p[3]]


def flip(pts): return [(N - x, y) for x, y in pts]


def logbook():
    g = Glyph()
    cover = [(70, 300), (130, 300), (130, 800), (512, 850), (512, 900), (70, 850)]
    g.poly(cover, 0); g.poly(flip(cover), 0)
    page = curve((490, 270), (400, 180), (260, 170), (165, 200)) + curve((165, 740), (280, 710), (400, 720), (490, 800))
    g.poly(page); g.poly(flip(page))
    for y in (330, 440, 550):  # baris tulisan
        d = ImageDraw.Draw(g.im)
        d.line(curve((235, y), (300, y - 12), (370, y), (425, y + 38)), fill=0, width=26)
        if y < 500: d.line(flip(curve((235, y), (300, y - 12), (370, y), (425, y + 38))), fill=0, width=26)
    g.poly([(690, 150), (780, 150), (780, 520), (735, 465), (690, 520)])  # pita pembatas
    g.save('Logbook')


def shop():
    g = Glyph()
    g.shape('rectangle', (150, 480, 874, 900), 0)
    g.cut('rectangle', (230, 570, 520, 760)); g.cut('rectangle', (610, 570, 790, 900))
    top, low, y0, y1 = np.linspace(210, 814, 6), np.linspace(80, 944, 6), 130, 420
    for i in range(5):
        a, b, c, e = top[i], top[i + 1], low[i], low[i + 1]; r = (e - c) / 2; t = np.linspace(0, np.pi, 24)
        g.poly([(a, y0), (b, y0), (e, y1)] + [(c + r + r * np.cos(q), y1 + r * np.sin(q)) for q in t] + [(c, y1)], GAP if i else 34)
    g.save('Shop')


def quest():
    g = Glyph()
    g.poly([(230, 200), (800, 200), (800, 830), (230, 830)], 0)
    for y, x in ((370, 690), (490, 690), (610, 560)): g.cut('rounded_rectangle', (330, y, x, y + 42), radius=20)
    g.shape('rounded_rectangle', (130, 110, 894, 240), radius=65); g.shape('rounded_rectangle', (130, 790, 894, 920), radius=65)
    g.shape('ellipse', (610, 590, 800, 780)); g.cut('ellipse', (675, 655, 735, 715))  # segel lilin
    g.save('Quest')


def classes():
    g = Glyph()
    for side in (0, 1):  # pedang bersilang: ujung keluar di kiri-kanan topi, gagang di bawah
        put = lambda pts, gap: g.poly(flip(pts) if side else pts, gap)
        p = lambda t, o: (215 + 690 * t + .77 * o, 930 - 880 * t + .6 * o)  # t = sepanjang pedang, o = ke samping
        put([p(.2, -36), p(.9, -36), p(1, 30), p(.9, 40), p(.2, 36)], 30 if side else 0)
        put([p(.17, -120), p(.225, -120), p(.225, 120), p(.17, 120)], 0)
        put([p(0, -34), p(.2, -26), p(.2, 26), p(0, 34)], 0)
    crown = curve((290, 400), (310, 150), (420, 90), (512, 90)); crown += flip(crown)[::-1]
    g.poly(crown, 34)
    half = curve((120, 250), (200, 400), (340, 340), (512, 310)); low = curve((512, 560), (330, 560), (170, 540), (120, 250))
    g.poly(half + flip(half)[::-1] + flip(low)[::-1] + low, 34)
    g.save('Classes')


def invite():
    g = Glyph()
    def bust(x, y, s, gap):
        g.poly([(x - 230 * s, y + 520 * s)] + curve((x - 230 * s, y + 380 * s), (x - 200 * s, y + 230 * s), (x - 80 * s, y + 220 * s), (x, y + 220 * s))
               + curve((x, y + 220 * s), (x + 80 * s, y + 220 * s), (x + 200 * s, y + 230 * s), (x + 230 * s, y + 380 * s)) + [(x + 230 * s, y + 520 * s)], gap)
        g.shape('ellipse', (x - 125 * s, y - 70 * s, x + 125 * s, y + 190 * s), gap)
    bust(680, 300, .95, 0); bust(370, 310, 1.15, 30)
    for box in ((730, 560, 800, 850), (620, 670, 910, 740)): g.shape('rounded_rectangle', box, 40, radius=20)
    g.shape('rounded_rectangle', (730, 560, 800, 850), 0, radius=20)
    g.save('Invite')


def lock():
    g = Glyph()
    ImageDraw.Draw(g.im).arc((300, 100, 724, 640), 180, 360, fill=255, width=95)
    g.shape('rectangle', (300, 360, 395, 520), 0); g.shape('rectangle', (629, 360, 724, 520), 0)
    g.shape('rounded_rectangle', (190, 460, 834, 930), radius=70)
    g.cut('ellipse', (452, 590, 572, 710)); g.cut('polygon', [(490, 680), (534, 680), (560, 820), (464, 820)])
    g.save('Lock')


def star():
    g = Glyph(); a = np.arange(10) * np.pi / 5 - np.pi / 2
    g.poly([(512 + (460 if i % 2 == 0 else 215) * np.cos(t), 540 + (460 if i % 2 == 0 else 215) * np.sin(t)) for i, t in enumerate(a)], 0)
    g.save('Star')


if __name__ == '__main__':
    for f in (logbook, shop, quest, classes, invite, lock, star): f()
