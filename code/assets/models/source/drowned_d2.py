import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drowned_kit import *

# Barnacled Drowned (d2): blocky R15 kekar; papan lambung kapal bertepi patah di dada, bongkah teritip tajam di bahu kanan,
# jenggot rumput laut faceted, rok kain layar sobek. Senjata: BollardMaul, IronHarpoon.
def outfit(b):
    build_body(b, 'skin', ear_fins=True, arm_fins=True)
    hw, hd = b.tw / 2, b.td / 2
    # 3 papan kayu lambung kapal vertikal bertepi patah di dada depan (bersih di atas balok torso!)
    for dx, y0, y1, w, z_off, mat in ((-0.54, 2.66, 3.92, 0.44, 0.08, 'woodd'), (0.0, 2.58, 4.00, 0.48, 0.11, 'wood'), (0.54, 2.70, 3.88, 0.44, 0.08, 'woodd')):
        b.box((dx, y0, -hd - z_off), (dx, y1, -hd - z_off), w, 0.085, mat, 'UpperTorso', up=(0, 0, -1), ch=0.10)
    # 2 pita besi pengikat papan di dada + tali melingkar punggung
    for y in (3.00, 3.60):
        b.box((-hw - 0.06, y, -hd - 0.155), (hw + 0.06, y, -hd - 0.155), 0.12, 0.055, 'iron', 'UpperTorso', up=(0, 0, -1))
        b.box((-hw - 0.06, y, hd + 0.065), (hw + 0.06, y, hd + 0.065), 0.11, 0.055, 'rope', 'UpperTorso', up=(0, 0, 1))
        for sx in (-1, 1):
            b.box((sx * (hw + 0.065), y, -hd - 0.14), (sx * (hw + 0.065), y, hd + 0.06), 0.11, 0.055, 'rope', 'UpperTorso', up=(sx, 0, 0))
    # Pelindung bahu kanan berbentuk bongkah kerak & teritip tajam (faceted, bukan bola lumpur!)
    X = b.shx; h = b.lw / 2 + 0.065
    G = [[V((X + xo - 0.04 * t * t * (1 if xo > 0 else 0), y - 0.04 * t * t, h * zs * t)) for t in (-1, -0.5, 0, 0.5, 1)]
         for xo, y, zs in ((-0.32, 4.10, 0.85), (0.14, 4.14, 1.02), (h + 0.16, 3.96, 1.05), (h + 0.18, 3.62, 1.00), (h + 0.10, 3.36, 0.90))]
    b.sheet(G, 'woodd', 'RightUpperArm', solid=0.075, smooth_angle=25)
    for pos, nrm, r in (
        ((X + 0.18, 4.18, 0.02), (0.3, 1, 0), 0.19), ((X + 0.45, 4.12, -0.24), (0.6, 0.8, -0.4), 0.14),
        ((X + 0.45, 4.10, 0.26), (0.6, 0.8, 0.4), 0.15), ((X + h + 0.20, 3.88, 0.0), (1, 0.3, 0), 0.17),
        ((X + h + 0.18, 3.62, -0.28), (0.9, 0.1, -0.5), 0.13), ((X + h + 0.18, 3.64, 0.28), (0.9, 0.1, 0.5), 0.14),
        ((X + h + 0.14, 3.44, 0.04), (1, -0.1, 0.1), 0.11),
    ):
        barnacle(b, pos, nrm, r, r * 1.25, 'RightUpperArm')
    # Sedikit teritip di punggung atas
    for dx, y, r in ((-0.32, 3.72, 0.14), (-0.12, 3.48, 0.11), (0.36, 3.60, 0.12)):
        barnacle(b, (dx, y, hd + 0.04), (dx * 0.3, 0.1, 1), r, r * 1.15, 'UpperTorso')
    # Pinggang: rok kain layar sobek + sabuk tali
    torn_skirt(b, 'sail', y0=2.34, hem_y=1.32, out=0.07, flare=0.16)
    rope_belt(b, y=2.32, out=0.095)
    kelp_hair(b, back_len=0.52, bangs=False, has_cap=True)
    kelp_beard(b, length=0.72)

def melee(b):
    p, coil, plate2d, d, e, s, W = weapon_tools(b); L = 2.10
    b.lathe(p(-1.35), p(2.58), [(0, .085), (1.4, .092), (2.6, .085), (3.0, .10), (3.93, .10)], 'wood', W, 8)
    b.lathe(p(-1.47), p(-1.27), [(0, .10), (.03, .135), (.17, .135), (.20, .105)], 'iron', W, 8)
    coil(-1.12, .36, .118, 9)
    b.lathe(p(L, -.78), p(L, .78), [(0, .34), (.06, .42), (.14, .45), (.28, .45), (.36, .41), (.46, .33), (1.10, .33), (1.20, .41), (1.28, .45), (1.42, .45), (1.50, .42), (1.56, .34)], 'iron', W, 12)
    for y_ in (-.32, .12): coil_b = p(L, y_); b.lathe(coil_b, p(L, y_ + .20), [(0, .33), (.05, .375), (.10, .345), (.15, .375), (.20, .33)], 'rope', W, 10)
    for y_, q, r in ((.58, 78, .12), (-.58, 100, .11), (-.56, 260, .12), (.60, 10, .11)):
        t = math.radians(q); u = d * math.cos(t) + s * math.sin(t)
        barnacle(b, p(L, y_) + u * .43, u, r, r * 1.1, W)

def ranged(b):
    p, coil, plate2d, d, e, s, W = weapon_tools(b)
    b.lathe(p(-2.1), p(1.95), [(0, .058), (.15, .072), (2.0, .074), (4.05, .066)], 'wood', W, 8)
    b.lathe(p(1.60), p(3.0), [(0, .094), (.32, .090), (.42, .056), (1.4, .035)], 'iron', W, 8)
    coil(-.27, .29, .094, 5); coil(1.36, 1.64, .094, 3); coil(-1.98, -1.56, .088, 4)
    plate2d([(3.42, 0), (2.62, .24), (2.80, .05), (2.80, -.05), (2.62, -.24)], .07, 'iron')
    plate2d([(2.66, .02), (2.16, .20), (2.33, .05), (2.33, -.05), (2.16, -.20), (2.66, -.02)], .075, 'iron')

HOLDS['melee'] = dict(rh=(.78, 3.05, -1.35), d=(.84, .50, -.16), e=(.68, -.10, -.16), poles=dict(L=(-1.1, -.8, .4), R=(1.2, -.3, .3)))
HOLDS['throw'] = THROW
run('d2', 5.5, outfit, dict(BollardMaul=(melee, 'melee', -0.82), IronHarpoon=(ranged, 'throw', None)))
