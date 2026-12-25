import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from skeleton_kit import *

# Bone Warden d4 (8.0 stud, miniboss): zirah besi hitam terbelah berlis emas, rusuk patah + inti kabut biru
# (UpperTorso_Glow), helm bermahkota paku, bahu lapis berduri, jubah sobek, roda kemudi kapal patah di punggung,
# GlowingClaymore (Wpn_GlowingClaymore_Glow).
def splinter(b, p, d, side, w, mat, part):
    p, d, s = V(p), V(d).normalized(), V(side).normalized()
    for o, L, t in ((-0.32, 0.28, 0.08), (0.02, 0.36, 0.09), (0.34, 0.20, 0.075)):
        q0 = p + s * o * w
        b.box(q0 - d * 0.08, q0 + d * L, t, t, mat, part, up=s, w2=0.02, h2=0.02)

def build(b):
    build_skeleton(b, bone='boned', fat=1.18, ribs=True, sternum=False, broken_ribs=True, pelvis=False,
                   bone_arms=(), bone_legs=(), cloth_arms=('Left', 'Right'), cloth_legs=('Left', 'Right'))
    rects = outfit_rects('d4')
    b.r15_brick(0, 2.005, 2.50, b.tw * 0.94, b.td * 0.96, 'LowerTorso', rects['leg'], (0.00, 2.00), mat='black')

    # Inti kabut biru menyala di dada (UpperTorso_Glow)
    b.lathe((0, 2.96, -0.18), (0, 3.84, -0.18), [(0, 0.05), (0.20, 0.22), (0.44, 0.28), (0.68, 0.20), (0.88, 0.05)], 'glow', 'UpperTorso', 8)

    # Zirah dada besi hitam terbelah di depan (kiri & kanan + punggung) dengan lis emas
    hw, hd = b.tw / 2 + 0.08, b.td / 2 + 0.10
    for sx in (-1, 1):
        G_cu = [
            [V((sx * 0.36, 3.96, -hd)), V((sx * hw, 3.94, -hd + 0.06)), V((sx * (hw + 0.04), 3.94, 0.02)), V((sx * hw, 3.96, hd))],
            [V((sx * 0.48, 3.30, -hd - 0.04)), V((sx * (hw + 0.04), 3.30, -hd + 0.04)), V((sx * (hw + 0.06), 3.30, 0.02)), V((sx * hw, 3.30, hd))],
            [V((sx * 0.34, 2.54, -hd + 0.02)), V((sx * (hw - 0.04), 2.54, -hd + 0.08)), V((sx * hw, 2.54, 0.02)), V((sx * (hw - 0.04), 2.54, hd))],
        ]
        b.sheet(G_cu, 'black', 'UpperTorso', solid=0.07)
        b.tube([(sx * 0.36, 3.96, -hd - 0.05), (sx * 0.48, 3.30, -hd - 0.09), (sx * 0.34, 2.54, -hd - 0.03)], 0.05, 'gold', 'UpperTorso', 4)
    G_bk = [[V((x, y, hd + 0.02)) for x in (-hw, 0.0, hw)] for y in (3.96, 3.30, 2.54)]
    b.sheet(G_bk, 'black', 'UpperTorso', solid=0.07)

    # Sabuk emas + pelat pinggul (tassets) berfaset mengelilingi pinggang
    waist_belt(b, y=2.34, h=0.28, out=0.14, mat='black', buckle='gold', part='LowerTorso')
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        ux, uz = math.cos(a), math.sin(a)
        p0 = V((ux * (hw + 0.06), 2.24, uz * (hd + 0.06)))
        p1 = V((ux * (hw + 0.24), 1.34 + 0.10 * (i % 2), uz * (hd + 0.24)))
        s_vec = V((-uz, 0, ux)) * 0.28
        b.plate([p0 - s_vec * 0.85, p0 + s_vec * 0.85, p1 + s_vec, p1 - s_vec], 0.07, 'black' if i % 2 == 0 else 'iron', 'LowerTorso')
        mid = p0.lerp(p1, 0.45)
        b.box(mid - s_vec * 0.92 + V((ux, 0, uz)) * 0.04, mid + s_vec * 0.92 + V((ux, 0, uz)) * 0.04, 0.09, 0.06, 'gold', 'LowerTorso', up=(ux, 0, uz))

    # Bahu zirah berlapis tajam duduk rapat di bahu & pelindung lutut emas
    for side, sx in (('Left', -1), ('Right', 1)):
        X, LX = sx * b.shx, sx * b.hix
        G_sh = [
            [V((X - sx * 0.34, 4.04, -0.44)), V((X - sx * 0.34, 4.08, 0.0)), V((X - sx * 0.34, 4.04, 0.44))],
            [V((X + sx * 0.20, 4.10, -0.54)), V((X + sx * 0.24, 4.14, 0.0)), V((X + sx * 0.20, 4.10, 0.54))],
            [V((X + sx * 0.54, 3.78, -0.52)), V((X + sx * 0.60, 3.78, 0.0)), V((X + sx * 0.54, 3.78, 0.52))],
            [V((X + sx * 0.54, 3.42, -0.44)), V((X + sx * 0.60, 3.40, 0.0)), V((X + sx * 0.54, 3.42, 0.44))],
        ]
        b.sheet(G_sh, 'black', side + 'UpperArm', solid=0.08)
        b.box((X + sx * 0.54, 3.40, -0.46), (X + sx * 0.54, 3.40, 0.46), 0.11, 0.10, 'gold', side + 'UpperArm', up=(sx, 0, 0))
        b.lathe((X + sx * 0.18, 4.10, 0), (X + sx * 0.46, 4.52, 0), [(0, 0.14), (0.30, 0.09), (0.50, 0.02)], 'gold', side + 'UpperArm', 6)
        # Pelindung lutut tajam
        b.box((LX, 1.36, -b.lw / 2 - 0.09), (LX, 0.96, -b.lw / 2 - 0.09), 0.46, 0.12, 'gold', side + 'LowerLeg', up=(0, 0, -1), w2=0.22)

    # Helm besi hitam + mahkota paku kapal berfaset
    b.lathe((0, 4.96, 0.02), (0, 5.58, 0.02), [(0, 0.62), (0.28, 0.62), (0.50, 0.48), (0.62, 0.22)], 'black', 'Head', 12)
    b.rings([[V((0.66 * math.cos(TAU * i / 12), y, 0.02 + 0.66 * math.sin(TAU * i / 12))) for i in range(12)] for y in (5.04, 5.20)], 'gold', 'Head')
    for i in range(8):
        a = TAU * i / 8 - math.pi / 2
        ux, uz = math.cos(a), math.sin(a)
        h_sp = 0.68 if i == 0 else (0.54 if i in (1, 7) else 0.44)
        p0 = V((ux * 0.64, 5.14, 0.02 + uz * 0.64))
        b.lathe(p0, p0 + V((ux * 0.12, h_sp, uz * 0.12)), [(0, 0.085), (h_sp * 0.55, 0.06), (h_sp, 0.015)], 'iron', 'Head', 4)

    # Jubah belakang sobek berfaset
    ys = (3.88, 2.74, 1.62, 0.48)
    zs = (hd + 0.16, hd + 0.28, hd + 0.42, hd + 0.58)
    ws = (0.76, 0.94, 1.12, 1.24)
    jags = (0.04, 0.26, -0.02, 0.34, 0.08, 0.28, 0.02)
    G_cp = [[V((mix(-w, w, j / 6), y + (jags[j] if i == 3 else 0), z)) for j in range(7)] for i, (y, z, w) in enumerate(zip(ys, zs, ws))]
    b.sheet(G_cp, 'cape', 'UpperTorso', solid=0.055)

    # Roda kemudi kapal patah di punggung (ikonik Bone Warden!)
    wc = V((0, 4.18, hd + 0.46))
    R = 1.62
    at = lambda deg, r: wc + V((r * math.sin(math.radians(deg)), r * math.cos(math.radians(deg)), 0))
    # Pelek kayu & lis emas (terputus di sudut kanan-atas 40°..95°)
    A_deg = [95 + i * (360 + 40 - 95) / 16 for i in range(17)]
    b.tube([at(d, R) for d in A_deg], (0.11, 0.11), 'wood', 'UpperTorso', 4)
    b.tube([at(d, R - 0.10) for d in A_deg[1:-1]], (0.05, 0.14), 'gold', 'UpperTorso', 4)
    splinter(b, at(95, R), at(90, R) - at(95, R), at(95, 1) - wc, 0.20, 'wood', 'UpperTorso')
    splinter(b, at(40, R), at(45, R) - at(40, R), at(40, 1) - wc, 0.20, 'wood', 'UpperTorso')
    # 8 jari-jari (jari-jari ke-1 patah!) + poros emas + penyangga
    for i in range(8):
        d = 22.5 + 45 * i
        if i == 1:
            b.rod(at(d, 0.24), at(d, 0.96), 0.08, 'wood', 'UpperTorso', 6)
            splinter(b, at(d, 0.96), at(d, 1) - wc, (0, 0, 1), 0.14, 'wood', 'UpperTorso')
        else:
            b.rod(at(d, 0.24), at(d, R - 0.06), 0.08, 'wood', 'UpperTorso', 6)
            b.lathe(at(d, R + 0.06), at(d, R + 0.56), [(0, 0.075), (0.18, 0.11), (0.42, 0.12), (0.50, 0.06)], 'wood', 'UpperTorso', 6)
    b.lathe(wc - V((0, 0, 0.16)), wc + V((0, 0, 0.26)), [(0, 0.30), (0.08, 0.36), (0.30, 0.34), (0.42, 0.16)], 'gold', 'UpperTorso', 8)
    b.box((0, 3.74, hd + 0.04), (0, 4.14, hd + 0.42), 0.28, 0.20, 'iron', 'UpperTorso', up=(0, 1, 0))

    # --- GlowingClaymore (heavy)
    w = b.weapon('GlowingClaymore', 'heavy', -0.76)
    # Bilah baja tengah + tepi & rune kabut biru menyala (Wpn_GlowingClaymore_Glow)
    b.blade([(-.34, -.12, .12, .052), (-3.36, -.08, .08, .042), (-3.64, -.01, .01, .016)], 'steel', w)
    b.blade([(-.56, -.16, .16, .018), (-3.40, -.11, .11, .015), (-3.76, -.01, .01, .006)], 'glow', w)
    for z0 in (-0.82, -1.42, -2.02, -2.62, -3.14):
        b.box((0, 0, z0), (0, 0, z0 - 0.34), .13, .055, 'glow', w, up=(0, 1, 0))
    # Pelindung silang tajam + pegangan panjang + pommel
    b.box((0, 0, -.22), (0, 0, -.40), .18, .22, 'iron', w, up=(0, 1, 0))
    for sy in (-1, 1):
        b.box((0, sy * .06, -.28), (0, sy * .48, -.48), .10, .10, 'iron', w, up=(1, 0, 0), w2=.07, h2=.07)
        b.orb((0, sy * .54, -.52), .085, 'gold', w, 6)
    b.rod((0, 0, -.24), (0, 0, 1.32), .074, 'leather', w, 6)
    for z in (-.16, .46, 1.16):
        b.rod((0, 0, z - .04), (0, 0, z + .04), .098, 'gold', w, 8)
    b.orb((0, 0, 1.40), .13, 'iron', w, 8)

run('d4', 8.0, build)
