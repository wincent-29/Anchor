import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from skeleton_kit import *

# Fog Captain d3 (6.5 stud): kapten tengkorak berjubah navy terbuka (rusuk terlihat!), topi tricorn berlis emas,
# epaulet emas, lengan navy manset emas, celana & bot tinggi, lentera kabut menyala (LowerTorso_Glow);
# OfficerSabre & NavalArbalest.
def build(b):
    build_skeleton(b, bone='bone', fat=1.02, ribs=True, sternum=True, pelvis=False,
                   bone_arms=(), bone_legs=(), cloth_arms=('Left', 'Right'), cloth_legs=('Left', 'Right'))
    # Panggul gelap celana di LowerTorso
    rects = outfit_rects('d3')
    b.r15_brick(0, 2.005, 2.50, b.tw * 0.92, b.td * 0.94, 'LowerTorso', rects['leg'], (0.00, 2.00), mat='trouser')
    # Mantel kapten A-line terbuka berkerah tinggi & lis emas (rusuk tetap terlihat di tengah!)
    open_coat_panels(b, mat='navy', trim='gold', collar_h=0.40, hem_y=0.78, flare=0.28, open_w=0.42)
    waist_belt(b, y=2.28, h=0.24, out=0.14, mat='leather', buckle='gold', part='LowerTorso')

    # Epaulet bahu emas berfaset + manset lipat navy berlis emas
    for side, sx in (('Left', -1), ('Right', 1)):
        X = sx * b.shx
        b.box((X + sx * 0.04, 4.02, 0), (X + sx * 0.04, 4.14, 0), 0.72, 0.76, 'gold', side + 'UpperArm', up=(0, 0, 1), ch=0.22)
        b.box((X + sx * 0.38, 4.04, 0), (X + sx * 0.44, 3.80, 0), 0.12, 0.70, 'gold', side + 'UpperArm', up=(0, 0, 1))
        # Bot lipat atas di betis
        LX = sx * b.hix
        b.box((LX, 0.96, 0), (LX, 0.80, 0), b.lw + 0.14, b.lw + 0.14, 'leather', side + 'LowerLeg', up=(0, 0, 1))

    # Lentera kabut menyala (LowerTorso_Glow) di pinggul kiri
    lx, lz, ly = -0.68, -0.82, 1.48
    b.box((lx, 2.24, -0.60), (lx, 2.12, lz), 0.10, 0.06, 'leather', 'LowerTorso', up=(0, 1, 0))
    b.lathe((lx, ly, lz), (lx, ly + 0.16, lz), [(0, 0.12), (0.06, 0.22), (0.16, 0.18)], 'gold', 'LowerTorso', 8)
    b.lathe((lx, ly + 0.14, lz), (lx, ly + 0.50, lz), [(0, 0.14), (0.36, 0.14)], 'glow', 'LowerTorso', 8)
    b.lathe((lx, ly + 0.48, lz), (lx, ly + 0.72, lz), [(0, 0.18), (0.06, 0.24), (0.18, 0.10), (0.24, 0.05)], 'gold', 'LowerTorso', 8)
    for i in range(4):
        a = math.pi * (i + 0.5) / 2
        cx, cz = lx + 0.18 * math.cos(a), lz + 0.18 * math.sin(a)
        b.rod((cx, ly + 0.12, cz), (cx, ly + 0.50, cz), 0.025, 'gold', 'LowerTorso', 4)

    # Topi Tricorn tajam berfaset (bersih di luar tengkorak, tanpa tembus dahi!)
    b.lathe((0, 4.98, 0.02), (0, 5.66, 0.02), [(0, 0.62), (0.36, 0.58), (0.58, 0.44), (0.68, 0.18)], 'navy', 'Head', 12)
    # 3 sayap tricorn terlipat ke atas + lis emas
    corners = [(0, 5.04, -1.04, 0, 5.62, -1.10), (1.12, 5.04, 0.60, 1.20, 5.60, 0.66), (-1.12, 5.04, 0.60, -1.20, 5.60, 0.66)]
    for i in range(3):
        p0, p1 = corners[i], corners[(i + 1) % 3]
        mx0, my0, mz0 = (p0[0] + p1[0]) / 2 * 0.90, 5.06, (p0[2] + p1[2]) / 2 * 0.90
        mx1, my1, mz1 = (p0[3] + p1[3]) / 2 * 0.92, 5.68, (p0[5] + p1[5]) / 2 * 0.92
        G_t = [
            [V(p0[:3]), V((mx0, my0, mz0)), V(p1[:3])],
            [V(p0[3:]), V((mx1, my1, mz1)), V(p1[3:])],
        ]
        b.sheet(G_t, 'navy', 'Head', solid=0.065)
        b.tube([p0[3:], (mx1, my1, mz1), p1[3:]], 0.044, 'gold', 'Head', 4)
    # Kokade emas di kiri depan topi
    b.orb((-0.60, 5.46, -0.68), 0.11, 'gold', 'Head', 6)

    # --- OfficerSabre (onehand)
    w = b.weapon('OfficerSabre', 'onehand')
    b.blade([(-.28, -.09, .09, .034), (-1.10, -.06, .12, .032), (-2.00, .04, .22, .028),
             (-2.75, .20, .32, .020), (-3.10, .32, .35, .006)], 'steel', w)
    b.rod((0, 0, .28), (0, 0, -.26), .058, 'leather', w, 6)
    b.lathe((0, 0, .26), (0, 0, .42), [(0, .06), (.05, .095), (.12, .095), (.16, .05)], 'gold', w, 6)
    b.tube([(0, 0, .36), (0, -.24, .24), (0, -.30, 0), (0, -.22, -.26), (0, .14, -.30), (0, .22, -.42)], (.052, .028), 'gold', w, 4)

    # --- NavalArbalest (gun)
    w = b.weapon('NavalArbalest', 'gun', 0.74)
    b.box((0, -.16, .92), (0, -.02, .16), .14, .34, 'wood', w, up=(0, 1, 0), w2=.11, h2=.15)
    b.box((0, .04, .18), (0, .06, -2.14), .16, .20, 'wood', w, up=(0, 1, 0), w2=.15, h2=.18)
    b.box((0, -.16, .98), (0, -.16, .91), .15, .36, 'iron', w, up=(0, 1, 0))
    b.box((0, .18, -.52), (0, .18, -1.96), .08, .06, 'iron', w, up=(0, 1, 0))
    for sx in (-1, 1):
        b.tube([(0, .10, -2.02), (sx * .46, .10, -1.96), (sx * .92, .10, -1.60)], [(.055, .085), (.045, .065), (.038, .048)], 'steel', w, 4)
        b.rod((sx * .88, .13, -1.62), (0, .20, -.62), .018, 'rope', w, 4)
    # Anak panah + ujung biru menyala
    b.rod((0, .24, -.64), (0, .24, -2.32), .026, 'boneo', w, 6)
    b.blade([(-2.28, .20, .28, .055), (-2.68, .24, .24, .008)], 'glow', w)
    b.tube([(0, -.04, -.42), (0, -.26, -.22), (0, -.34, .24)], .026, 'iron', w, 4)

run('d3', 6.5, build)
