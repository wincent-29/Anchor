# Atlas tekstur 1024x1024 untuk Skeleton d1-d4 (gaya blocky-faceted Roblox / Arcane Odyssey).
# Jalankan: python skeleton_tex.py  -> ../textures_skeleton/Skeleton_{Color,Normal,ORM}.png
# Layout 1024x1024 (UV v=1 di atas, v=0 di bawah):
#   Baris atas 1 (y 0..256):    4 Wajah Tengkorak 2D (d1, d2, d3, d4) @ 256x256
#   Baris atas 2 (y 256..512):  4 Pakaian/Zirah 2D UV (d1, d2, d3, d4) @ 256x256
#   Separuh bawah (y 512..1024): 6x4 = 24 petak bahan PBR lembut kontras rendah @ 128x128 (di-scale dari 170x170)
import os
try:
    import numpy as np
    from PIL import Image, ImageDraw
except ImportError:
    np = Image = ImageDraw = None

OUT = os.path.normpath(os.path.dirname(os.path.abspath(__file__)) + '/../textures_skeleton')
S = 1024

# 24 petak bahan PBR lembut (6 kolom x 4 baris di y 512..1024)
# (warna terang, warna gelap, roughness, metallic, corak)
MATS = dict(
    bone    =((224, 212, 180), (186, 170, 134), .82, 0.0, 'bone'),
    boned   =((168, 152, 118), (128, 112, 84),  .86, 0.0, 'bone'),
    boneo   =((202, 196, 178), (156, 148, 132), .84, 0.0, 'bone'),
    socket  =((26, 30, 38),    (16, 18, 24),    .95, 0.0, 'flat'),
    rust    =((142, 86, 54),   (98, 60, 42),    .82, .18, 'blotch'),
    steel   =((168, 174, 182), (128, 134, 144), .48, .55, 'metal'),
    iron    =((98, 104, 112),  (68, 72, 80),    .56, .50, 'metal'),
    black   =((58, 64, 76),    (38, 42, 52),    .52, .45, 'metal'),
    gold    =((206, 164, 80),  (152, 114, 48),  .44, .58, 'metal'),
    cloth   =((114, 128, 142), (82, 94, 108),   .92, 0.0, 'weave'),
    navy    =((44, 58, 84),    (28, 38, 58),    .90, 0.0, 'weave'),
    cape    =((46, 56, 68),    (30, 38, 48),    .93, 0.0, 'weave'),
    leather =((118, 80, 52),   (82, 54, 34),    .78, 0.0, 'blotch'),
    wood    =((128, 88, 54),   (90, 60, 36),    .82, 0.0, 'grain'),
    woodd   =((84, 58, 38),    (58, 38, 26),    .85, 0.0, 'grain'),
    trouser =((96, 90, 78),    (68, 64, 54),    .92, 0.0, 'weave'),
    bronze  =((96, 138, 122),  (64, 98, 86),    .56, .45, 'metal'),
    cream   =((214, 204, 182), (178, 168, 146), .90, 0.0, 'weave'),
    slate   =((74, 88, 104),   (50, 60, 74),    .88, 0.0, 'weave'),
    rope    =((176, 152, 108), (132, 110, 74),  .90, 0.0, 'grain'),
    crimson =((126, 46, 54),   (86, 30, 38),    .88, 0.0, 'weave'),
    teald   =((40, 74, 92),    (26, 50, 66),    .84, 0.0, 'weave'),
    dark    =((36, 40, 48),    (24, 26, 34),    .88, 0.0, 'flat'),
    ash     =((136, 140, 146), (102, 106, 114), .88, 0.0, 'blotch'),
)
MAT_NAMES = list(MATS)

# Pembantu UV: kembalikan (u0, v0, u1, v1) di ruang UV Blender (v=1 atas, v=0 bawah)
def _px_rect(x0, y0, x1, y1, pad=3):
    return ((x0 + pad) / S, 1 - (y1 - pad) / S, (x1 - pad) / S, 1 - (y0 + pad) / S)

def face_rect(tier):
    idx = {'d1': 0, 'd2': 1, 'd3': 2, 'd4': 3}[tier]
    return _px_rect(idx * 256, 0, (idx + 1) * 256, 256, pad=4)

def outfit_rects(tier):
    idx = {'d1': 0, 'd2': 1, 'd3': 2, 'd4': 3}[tier]
    ox, oy = idx * 256, 256
    return dict(
        chest=_px_rect(ox + 0,   oy + 0,   ox + 128, oy + 128, pad=2),
        back =_px_rect(ox + 128, oy + 0,   ox + 256, oy + 128, pad=2),
        arm  =_px_rect(ox + 0,   oy + 128, ox + 128, oy + 256, pad=2),
        leg  =_px_rect(ox + 128, oy + 128, ox + 256, oy + 256, pad=2),
    )

def mat_rect(name):
    i = MAT_NAMES.index(name)
    c, r = i % 6, i // 6
    x0, y0 = round(c * S / 6), 512 + r * 128
    x1, y1 = round((c + 1) * S / 6), 512 + (r + 1) * 128
    return _px_rect(x0, y0, x1, y1, pad=5)

def _noise(rng, h, w, fy, fx):
    F = np.fft.rfft2(rng.standard_normal((h, w)))
    ky, kx = np.meshgrid(np.fft.fftfreq(h) * h, np.fft.rfftfreq(w) * w, indexing='ij')
    n = np.fft.irfft2(F * np.exp(-(ky / fy) ** 2 - (kx / fx) ** 2), (h, w))
    return n / (np.abs(n).max() + 1e-6)

def _draw_skull_face(tier, col, nrm, orm):
    idx = {'d1': 0, 'd2': 1, 'd3': 2, 'd4': 3}[tier]
    ox = idx * 256
    base = {'d1': (218, 206, 174), 'd2': (206, 194, 164), 'd3': (220, 212, 186), 'd4': (194, 184, 158)}[tier]
    shade = tuple(max(0, c - 34) for c in base)
    im = Image.new('RGB', (256, 256), base)
    dr = ImageDraw.Draw(im)
    # Bayangan lembut rahang & pelipis
    dr.rectangle([0, 0, 256, 36], fill=tuple(max(0, c - 14) for c in base))
    dr.rectangle([0, 214, 256, 256], fill=shade)
    # Rongga mata gelap tajam (gaya Roblox blocky skull; mata biru Neon 3D duduk di tengahnya)
    sock = (20, 24, 34)
    rim = tuple(max(0, c - 46) for c in base)
    if tier in ('d3', 'd4'):
        # Alis menukik tegas
        dr.polygon([(44, 84), (112, 102), (108, 150), (48, 146)], fill=sock, outline=rim)
        dr.polygon([(212, 84), (144, 102), (148, 150), (208, 146)], fill=sock, outline=rim)
    else:
        dr.polygon([(46, 90), (110, 98), (108, 148), (48, 146)], fill=sock, outline=rim)
        dr.polygon([(210, 90), (146, 98), (148, 148), (208, 146)], fill=sock, outline=rim)
    # Cekungan tulang pipi ringan
    dr.line([(36, 154), (72, 164)], fill=shade, width=4)
    dr.line([(220, 154), (184, 164)], fill=shade, width=4)
    # Hidung tengkorak segitiga terbalik (ikonik & ramah anak)
    dr.polygon([(128, 144), (112, 176), (144, 176)], fill=sock)
    dr.line([(128, 148), (128, 176)], fill=shade, width=3)
    # Mulut / gigi balok bergaris bersih
    dr.rectangle([72, 192, 184, 224], fill=sock)
    for tx in range(78, 180, 21):
        dr.rectangle([tx, 194, tx + 16, 207], fill=base)
        dr.rectangle([tx, 210, tx + 16, 222], fill=tuple(max(0, c - 10) for c in base))
    # Detail khas per tier
    if tier == 'd1':
        dr.line([(166, 24), (176, 56), (168, 74)], fill=shade, width=3)
    elif tier == 'd2':
        dr.line([(86, 26), (98, 62), (90, 82)], fill=(78, 68, 52), width=4)
        dr.line([(98, 62), (112, 72)], fill=(78, 68, 52), width=3)
    elif tier == 'd3':
        dr.line([(44, 78), (114, 96)], fill=(68, 64, 58), width=5)
        dr.line([(212, 78), (142, 96)], fill=(68, 64, 58), width=5)
    elif tier == 'd4':
        # Retakan kabut biru di dahi bos
        dr.line([(128, 22), (120, 52), (132, 74), (126, 92)], fill=(58, 178, 240), width=4)
        dr.line([(120, 52), (104, 62)], fill=(44, 142, 204), width=3)
        dr.line([(132, 74), (148, 82)], fill=(44, 142, 204), width=3)

    arr = np.asarray(im, dtype=np.float32) / 255.0
    col[0:256, ox:ox + 256] = arr
    nrm[0:256, ox:ox + 256] = np.array([0.5, 0.5, 1.0])
    orm[0:256, ox:ox + 256] = np.array([1.0, 0.84, 0.0])

def _draw_outfit(tier, col, nrm, orm):
    idx = {'d1': 0, 'd2': 1, 'd3': 2, 'd4': 3}[tier]
    ox, oy = idx * 256, 256
    im = Image.new('RGB', (256, 256), (80, 86, 94))
    dr = ImageDraw.Draw(im)
    ro_map = np.full((256, 256), 0.88, dtype=np.float32)
    me_map = np.full((256, 256), 0.0, dtype=np.float32)

    if tier == 'd1':
        # d1 sebagian besar tulang terbuka; kain celana sobek di kuadran leg & kain lap di chest/back bila dipakai
        dr.rectangle([0, 0, 256, 256], fill=(102, 114, 128))
        # chest/back: kain sobek + sabuk
        for bx in (0, 128):
            dr.rectangle([bx, 0, bx + 128, 128], fill=(108, 120, 136))
            dr.rectangle([bx, 102, bx + 128, 124], fill=(104, 70, 44))
            dr.rectangle([bx + 54, 100, bx + 74, 126], fill=(120, 78, 50))
        # leg: kain pelaut kusam + tambalan navy
        dr.rectangle([128, 128, 256, 256], fill=(100, 114, 128))
        dr.rectangle([152, 166, 198, 208], fill=(46, 58, 84), outline=(72, 82, 96), width=2)
        dr.rectangle([128, 234, 256, 256], fill=(78, 88, 100))

    elif tier == 'd2':
        # d2 ArmoredSkeleton: pelat dada baja berpakuan (chest & back), tali kulit pinggang, kain sobek
        for bx in (0, 128):
            dr.rectangle([bx, 0, bx + 128, 128], fill=(150, 156, 164))
            # Tepi gelap atas/bawah + alur tengah dada
            dr.rectangle([bx, 0, bx + 128, 16], fill=(92, 98, 108))
            dr.rectangle([bx, 104, bx + 128, 128], fill=(92, 98, 108))
            dr.line([(bx + 64, 16), (bx + 64, 104)], fill=(120, 126, 136), width=4)
            # Tali kulit samping
            for sy in (42, 74):
                dr.rectangle([bx, sy, bx + 18, sy + 14], fill=(106, 72, 46))
                dr.rectangle([bx + 110, sy, bx + 128, sy + 14], fill=(106, 72, 46))
            # Paku keling
            for rx in (18, 110):
                for ry in (26, 94):
                    dr.ellipse([bx + rx - 5, ry - 5, bx + rx + 5, ry + 5], fill=(82, 88, 96))
        ro_map[0:128, 0:256] = 0.50
        me_map[0:128, 0:256] = 0.52
        # arm (bracer kiri baja)
        dr.rectangle([0, 128, 128, 256], fill=(146, 152, 160))
        dr.rectangle([0, 128, 128, 146], fill=(88, 94, 102))
        dr.rectangle([0, 236, 128, 256], fill=(88, 94, 102))
        ro_map[128:256, 0:128] = 0.52
        me_map[128:256, 0:128] = 0.50
        # leg (kain pelaut abu kusam)
        dr.rectangle([128, 128, 256, 256], fill=(96, 108, 122))
        dr.rectangle([128, 128, 256, 148], fill=(102, 68, 44))

    elif tier == 'd3':
        # d3 FogCaptain: rompi/mantel biru navy + lis emas, lengan navy manset emas, celana & sepatu bot tinggi
        # chest: mantel navy terbuka di tengah (karena rusuk terlihat), kerah krem & kancing emas
        dr.rectangle([0, 0, 128, 128], fill=(40, 54, 78))
        dr.rectangle([38, 0, 90, 128], fill=(26, 32, 44))   # rongga gelap belakang rusuk
        # Lis emas tepi bukaan mantel + kancing
        dr.rectangle([34, 0, 40, 128], fill=(198, 158, 76))
        dr.rectangle([88, 0, 94, 128], fill=(198, 158, 76))
        for ky in (28, 56, 84):
            dr.ellipse([18, ky - 5, 28, ky + 5], fill=(208, 168, 82))
            dr.ellipse([100, ky - 5, 110, ky + 5], fill=(208, 168, 82))
        # back: mantel navy + sabuk kulit
        dr.rectangle([128, 0, 256, 128], fill=(40, 54, 78))
        dr.rectangle([128, 98, 256, 118], fill=(96, 64, 42))
        dr.line([(192, 0), (192, 128)], fill=(28, 38, 58), width=3)
        # arm: lengan navy + manset tebal berlis emas
        dr.rectangle([0, 128, 128, 256], fill=(40, 54, 78))
        dr.rectangle([0, 212, 128, 222], fill=(198, 158, 76))
        dr.rectangle([0, 222, 128, 246], fill=(32, 44, 66))
        dr.rectangle([0, 246, 128, 256], fill=(206, 194, 164))  # ujung tulang pergelangan
        # leg: celana abu-cokelat atas + sepatu bot kulit tinggi bawah
        dr.rectangle([128, 128, 256, 196], fill=(90, 84, 72))
        dr.rectangle([128, 196, 256, 210], fill=(82, 54, 34))
        dr.rectangle([128, 210, 256, 256], fill=(64, 44, 30))
        dr.rectangle([128, 244, 256, 256], fill=(34, 30, 28))

    elif tier == 'd4':
        # d4 BoneWarden: zirah besi hitam terbelah + lis emas + semburat kabut biru di tengah, gauntlet & greave gelap
        # chest: pelat besi hitam kiri-kanan + tepi emas + bayangan kabut biru di celah tengah
        dr.rectangle([0, 0, 128, 128], fill=(48, 54, 66))
        dr.rectangle([42, 0, 86, 128], fill=(22, 34, 48))
        dr.rectangle([36, 0, 44, 128], fill=(198, 156, 74))
        dr.rectangle([84, 0, 92, 128], fill=(198, 156, 74))
        dr.rectangle([0, 108, 128, 124], fill=(198, 156, 74))
        # back: zirah besi hitam + lis emas
        dr.rectangle([128, 0, 256, 128], fill=(48, 54, 66))
        dr.rectangle([128, 108, 256, 124], fill=(198, 156, 74))
        dr.line([(192, 0), (192, 108)], fill=(34, 38, 48), width=4)
        # arm: gauntlet hitam + gelang emas
        dr.rectangle([0, 128, 128, 256], fill=(50, 56, 68))
        dr.rectangle([0, 148, 128, 160], fill=(198, 156, 74))
        dr.rectangle([0, 224, 128, 236], fill=(198, 156, 74))
        # leg: pelindung kaki gelap + lis emas
        dr.rectangle([128, 128, 256, 256], fill=(48, 54, 66))
        dr.rectangle([128, 184, 256, 196], fill=(198, 156, 74))
        dr.rectangle([128, 234, 256, 246], fill=(198, 156, 74))
        ro_map[:, :] = 0.50
        me_map[:, :] = 0.48

    arr = np.asarray(im, dtype=np.float32) / 255.0
    col[oy:oy + 256, ox:ox + 256] = arr
    nrm[oy:oy + 256, ox:ox + 256] = np.array([0.5, 0.5, 1.0])
    orm[oy:oy + 256, ox:ox + 256] = np.dstack([np.ones((256, 256)), ro_map, me_map])

def build():
    rng = np.random.default_rng(19)
    col = np.zeros((S, S, 3), dtype=np.float32)
    nrm = np.zeros((S, S, 3), dtype=np.float32)
    orm = np.zeros((S, S, 3), dtype=np.float32)

    for t in ('d1', 'd2', 'd3', 'd4'):
        _draw_skull_face(t, col, nrm, orm)
        _draw_outfit(t, col, nrm, orm)

    # 24 petak bahan PBR lembut di separuh bawah (y 512..1024)
    for i, (name, (a, b, ro, me, kind)) in enumerate(MATS.items()):
        c, r = i % 6, i // 6
        x0, y0 = round(c * S / 6), 512 + r * 128
        x1, y1 = round((c + 1) * S / 6), 512 + (r + 1) * 128
        tw, th = x1 - x0, y1 - y0
        lo = _noise(rng, th, tw, 3, 3)
        mid = _noise(rng, th, tw, 8, 8)
        fine = _noise(rng, th, tw, 32, 32)
        k = 0.44 + 0.36 * lo + 0.16 * mid
        h = 0.25 * mid + 0.08 * fine
        if kind == 'bone':
            g = _noise(rng, th, tw, 3, 18); k += 0.18 * g; h += 0.25 * g
        elif kind == 'grain':
            g = _noise(rng, th, tw, 2, 22); k += 0.34 * g; h += 0.48 * g
        elif kind == 'weave':
            k += 0.14 * _noise(rng, th, tw, 5, 12); h += 0.30 * _noise(rng, th, tw, 5, 12)
        elif kind == 'metal':
            g = _noise(rng, th, tw, 4, 36); k += 0.10 * g; h = 0.18 * mid + 0.08 * g
        elif kind == 'blotch':
            k += 0.26 * mid; h += 0.22 * mid
        elif kind == 'flat':
            h *= 0.15
        k = np.clip(k, 0, 1)[..., None]
        tile_c = (np.array(a) * (1 - k) + np.array(b) * k) / 255.0
        gy = np.roll(h, -1, 0) - np.roll(h, 1, 0)
        gx = np.roll(h, -1, 1) - np.roll(h, 1, 1)
        v = np.dstack([-gx * 1.1, gy * 1.1, np.ones_like(h)])
        v /= np.linalg.norm(v, axis=2, keepdims=True)
        col[y0:y1, x0:x1] = tile_c
        nrm[y0:y1, x0:x1] = v * 0.5 + 0.5
        orm[y0:y1, x0:x1] = np.dstack([np.ones((th, tw)), np.clip(ro + 0.05 * lo, 0, 1), np.full((th, tw), me)])

    os.makedirs(OUT, exist_ok=True)
    for tag, arr in (('Color', col), ('Normal', nrm), ('ORM', orm)):
        Image.fromarray((np.clip(arr, 0, 1) * 255).astype('uint8')).save(f'{OUT}/Skeleton_{tag}.png')
    print(f'Tersimpan {OUT}/Skeleton_{{Color,Normal,ORM}}.png ({S}x{S})')

if __name__ == '__main__':
    build()
