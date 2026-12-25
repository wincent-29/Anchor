import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drowned_kit import *

# Drowned (d1): kelasi tenggelam blocky R15; baju garis pelaut UV 2D, rambut rumput laut faceted, selempang rumput laut,
# tali pinggang, sirip siku & telinga tajam, sedikit teritip. Senjata: SmallAnchor, WoodHarpoon.
def outfit(b):
    build_body(b, 'skin', ear_fins=True, arm_fins=True)
    rope_belt(b, y=2.24, out=0.055)
    diagonal_strap(b, 'kelp', out=0.075, w=0.18, dir_sign=-1)
    # 2 helai rumput laut menjuntai dari selempang
    for x, y, L, m in ((0.62, 3.05, 0.72, 'kelpl'), (-0.42, 3.72, 0.48, 'kelp')):
        blade_clump(b, [(x, y, -b.td / 2 - 0.08), (x + 0.04, y - L * 0.5, -b.td / 2 - 0.12), (x + 0.02, y - L, -b.td / 2 - 0.08)], [0.09, 0.10, 0.018], [0.035, 0.04, 0.015], m, 'UpperTorso')
    # Teritip kecil di bahu kiri & dada kanan
    barnacle(b, (-b.shx - b.lw / 2, 3.84, -0.10), (-1, 0.2, -0.3), 0.11, 0.12, 'LeftUpperArm')
    barnacle(b, (-b.shx - b.lw / 2, 3.70, -0.22), (-1, 0.1, -0.4), 0.075, 0.08, 'LeftUpperArm')
    barnacle(b, (b.tw / 2 - 0.15, 3.85, -b.td / 2), (0.2, 0.2, -1), 0.095, 0.10, 'UpperTorso')
    kelp_hair(b, back_len=0.58, bangs=True, has_cap=True)

def melee(b):
    p, coil, plate2d, d, e, s, W = weapon_tools(b)
    b.rod(p(-.44), p(1.74), .062, 'rust', W, 8, .082)
    b.lathe(p(-.50), p(-.36), [(0, .05), (.03, .085), (.11, .085), (.14, .06)], 'rust', W, 6)
    b.tube([p(-.60 + .14 * math.cos(t), .14 * math.sin(t)) for t in [TAU * i / 10 for i in range(11)]], .032, 'rust', W, 5)
    coil(-.27, .29, .090, 4)
    b.lathe(p(.47, 0, -.52), p(.47, 0, .52), [(0, .04), (.03, .056), (.40, .074), (.64, .074), (1.01, .056), (1.04, .04)], 'wood', W, 8)
    for c in (-.36, .30): b.lathe(p(.47, 0, c), p(.47, 0, c + .06), [(0, .082), (.06, .082)], 'rust', W, 6)
    L, C, end = 1.80, .70, math.radians(72)
    for x in (1, -1):
        pts = [p(L - C + C * math.cos(end * i / 5), x * C * math.sin(end * i / 5)) for i in range(6)]
        b.tube(pts, [.086, .080, .072, .062, .050, .022], 'rust', W, 6)
        a0 = end - .16
        tip = p(L - C + C * math.cos(end), x * C * math.sin(end))
        back = p(L - C + (C - .16) * math.cos(a0), x * (C - .16) * math.sin(a0))
        b.plate([tip, back + s * .17, back - d * .12, back - s * .17], .06, 'rust', W)
    b.lathe(p(L - .20), p(L + .22), [(0, .085), (.12, .125), (.28, .115), (.42, .02)], 'rust', W, 8)

def ranged(b):
    p, coil, plate2d, d, e, s, W = weapon_tools(b)
    b.lathe(p(-2.1), p(1.95), [(0, .045), (.03, .062), (1.2, .068), (2.6, .066), (4.05, .056)], 'wood', W, 8)
    coil(-.27, .29, .088, 5); coil(1.46, 1.63, .078, 2)
    b.lathe(p(1.62), p(2.86), [(0, .070), (.03, .084), (.12, .082), (.45, .060), (1.24, .034)], 'rust', W, 8)
    plate2d([(3.24, 0), (2.62, .22), (2.78, .04), (2.78, -.04), (2.62, -.22)], .06, 'rust')
    coil(-1.98, -1.80, .084, 2)

HOLDS['melee'] = dict(rh=(1.46, 2.58, -.88), d=(.30, .86, -.42), lh=(-1.46, 2.18, -.20), poles=dict(R=(.8, -.2, .9), L=(-.3, -.2, 1)))
HOLDS['throw'] = THROW
run('d1', 5.0, outfit, dict(SmallAnchor=(melee, 'melee', None), WoodHarpoon=(ranged, 'throw', None)))
