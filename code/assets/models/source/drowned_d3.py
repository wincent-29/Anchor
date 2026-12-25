import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drowned_kit import *

# Abyssal Drowned (d3): pemburu palung laut RAMPING tanpa zirah; badan blocky ramping gelap bertitik cahaya,
# tudung runcing tajam berfaset, umpan anglerfish menyala (Head_Glow), sirip punggung tajam, kain pinggul & jaring.
# Senjata: AnchorScythe, BrassTrident.
def outfit(b):
    build_body(b, 'abyss', ear_fins=False, arm_fins=True)
    hw, hd = b.tw / 2, b.td / 2
    # Tudung runcing tajam berfaset (gaya assassin/hunter Arcane Odyssey — bukan balon bulat!)
    G_hood = []
    for y, wx, zb, zf in ((5.72, 0.08, 0.72, 0.25), (5.52, 0.42, 0.76, -0.35), (5.26, 0.68, 0.76, -0.78), (4.82, 0.72, 0.72, -0.80), (4.36, 0.68, 0.68, -0.66), (4.06, 0.64, 0.64, -0.45)):
        G_hood.append([V((-wx * 0.72, y, zf)), V((-wx, y, 0.0)), V((-wx * 0.85, y, zb * 0.75)), V((0, y + (0.08 if y > 5.0 else 0), zb)),
                       V((wx * 0.85, y, zb * 0.75)), V((wx, y, 0.0)), V((wx * 0.72, y, zf))])
    b.sheet(G_hood, 'cloak', 'Head', solid=0.055, smooth_angle=25)
    # Tangkai & umpan anglerfish menyala di depan dahi (Head_Glow)
    L_lure = smooth([(0, 5.18, -0.48), (0, 5.56, -0.82), (0.04, 5.84, -1.16), (0.06, 5.66, -1.44), (0.06, 5.44, -1.46)], 2)
    b.tube(L_lure, [mix(0.075, 0.028, i / (len(L_lure) - 1)) for i in range(len(L_lure))], 'abyss', 'Head', 6)
    o = L_lure[-1]
    b.lathe(o + V((0, 0.08, 0)), o - V((0, 0.30, 0)), [(0, 0.04), (0.08, 0.13), (0.18, 0.16), (0.28, 0.12), (0.38, 0.03)], 'glow', 'Head', 8)
    b.lathe(o + V((0, 0.12, 0)), o - V((0, 0.04, 0)), [(0, 0.05), (0.08, 0.11), (0.16, 0.12)], 'abyssd', 'Head', 6)

    # Selendang bahu sobek tipis (tanpa zirah bulky!)
    G_shawl = []
    cut = (0.0, 0.22, 0.06, 0.28, 0.08, 0.22, 0.0)
    for j, (y, ox, oz) in enumerate(((4.04, 0.10, 0.10), (3.62, 0.18, 0.18), (3.16, 0.22, 0.24))):
        w, d = hw + ox, hd + oz
        G_shawl.append([
            V((-w * 0.60, y + (cut[0] if j == 2 else 0), -d)), V((-w, y + (cut[1] if j == 2 else 0), -d * 0.7)),
            V((-w, y + (cut[2] if j == 2 else 0), d * 0.8)), V((0, y + (cut[3] if j == 2 else 0), d * 1.1)),
            V((w, y + (cut[4] if j == 2 else 0), d * 0.8)), V((w, y + (cut[5] if j == 2 else 0), -d * 0.7)),
            V((w * 0.60, y + (cut[6] if j == 2 else 0), -d))
        ])
    b.sheet(G_shawl, 'cloak', 'UpperTorso', solid=0.048, smooth_angle=24)
    # Kalung kerang & tali di dada atas
    b.tube([(-0.42, 4.02, -hd - 0.06), (-0.22, 3.82, -hd - 0.08), (0, 3.74, -hd - 0.09), (0.22, 3.82, -hd - 0.08), (0.42, 4.02, -hd - 0.06)], 0.032, 'rope', 'UpperTorso', 5)
    b.plate([(0, 3.72, -hd - 0.11), (-0.14, 3.54, -hd - 0.12), (0, 3.46, -hd - 0.13), (0.14, 3.54, -hd - 0.12)], 0.045, 'corall', 'UpperTorso')
    # Sirip punggung tajam keluar di belakang punggung
    b.plate([
        (0, 3.92, hd + 0.10), (0, 4.18, hd + 0.65), (0, 3.74, hd + 0.52), (0, 3.58, hd + 0.88),
        (0, 3.22, hd + 0.62), (0, 2.98, hd + 0.76), (0, 2.74, hd + 0.10)
    ], 0.05, 'abyssd', 'UpperTorso')
    for y0, y1, z1 in ((3.90, 4.18, hd + 0.68), (3.54, 3.58, hd + 0.90), (3.00, 2.98, hd + 0.78)):
        b.rod((0, y0, hd + 0.10), (0, y1, z1), 0.035, 'corall', 'UpperTorso', 5, 0.012)

    # Pinggang: kain panjang sobek + tali pinggang + jaring berpelampung kayu di pinggul kiri
    torn_skirt(b, 'cloak', y0=2.34, hem_y=0.92, out=0.075, flare=0.22)
    rope_belt(b, y=2.32, out=0.10)
    # Jaring & 3 pelampung kayu di pinggul kiri
    for i, z in enumerate((-0.30, 0.0, 0.30)):
        p0 = V((-hw - 0.14, 2.24, z))
        b.rod(p0, p0 + V((-0.14, -0.82, 0)), 0.025, 'rope', 'LowerTorso', 4)
        b.lathe(p0 + V((-0.14, -0.78, 0)), p0 + V((-0.14, -0.96, 0)), [(0, 0.04), (0.04, 0.085), (0.14, 0.085), (0.18, 0.04)], 'wood', 'LowerTorso', 7)

def melee(b):
    p, coil, plate2d, d, e, s, W = weapon_tools(b)
    b.tube(smooth([p(-1.75, .05), p(-.9, 0), p(0, 0), p(1.0, .05), p(2.0, -.03), p(3.12, 0)], 2), [.062, .072, .076, .078, .078, .078, .076, .074, .078, .078, .062], 'wood', W, 7)
    coil(-1.0, .32, .112, 8); coil(2.36, 2.70, .116, 3)
    C = [V((q[0], q[1], 0)) for q in smooth([(2.98, -.34, 0), (3.04, .16, 0), (2.97, .72, 0), (2.70, 1.28, 0), (2.24, 1.72, 0), (1.66, 1.98, 0)], 2)]
    n = len(C) - 1; A, B = [], []
    for i, c in enumerate(C):
        tn = (C[min(i + 1, n)] - C[max(i - 1, 0)]).normalized(); q = V((-tn.y, tn.x, 0)); u = i / n
        w = .36 * (1 - u ** 2.4) * (.72 + .28 * min(1, u * 4)) + .012; h = .060 * (1 - .75 * u ** 2)
        at = lambda k, z: p(c.x + q.x * w * k, c.y + q.y * w * k, z)
        K_ = mix(.62, 1, min(1, max(0, i - 2) / 2))
        A.append([at(0, h * .55), at(.20, h), at(.58, h * .8), at(.58, -h * .8), at(.20, -h), at(0, -h * .55)])
        B.append([at(.50, h * .62), at(K_, .004), at(K_, -.004), at(.50, -h * .62)])
    b.rings(A, 'rust', W, smooth_angle=25); b.rings(B[2:], 'iron', W, smooth_angle=25)
    plate2d([(2.62, 1.36), (3.02, 1.66), (2.36, 1.60)], .075, 'rust')

def ranged(b):
    p, coil, plate2d, d, e, s, W = weapon_tools(b)
    b.rod(p(-2.1), p(2.0), .068, 'woodd', W, 8)
    b.lathe(p(-2.22), p(-2.0), [(0, .04), (.06, .088), (.17, .088), (.22, .072)], 'brass', W, 8)
    coil(-.28, .30, .102, 5)
    b.lathe(p(1.62), p(2.06), [(0, .078), (.04, .112), (.12, .112), (.16, .090), (.34, .106), (.44, .068)], 'brass', W, 8)
    b.lathe(p(2.0), p(3.1), [(0, .072), (.4, .054), (1.1, .038)], 'patina', W, 7)
    b.tube(smooth([p(2.98, -.40), p(2.62, -.40), p(2.40, -.24), p(2.34, 0), p(2.40, .24), p(2.62, .40), p(2.98, .40)], 2), [.034, .040, .046, .050, .056, .060, .064, .060, .056, .050, .046, .040, .034], 'patina', W, 6)
    for y_, l in ((-.40, 3.28), (0, 3.52), (.40, 3.28)):
        plate2d([(l, y_), (l - .40, y_ + .115), (l - .33, y_ + .03), (l - .42, y_ + .03), (l - .42, y_ - .03), (l - .33, y_ - .03), (l - .40, y_ - .115)], .06, 'patina')

HOLDS['melee'] = dict(rh=(.78, 2.86, -1.06), d=(.56, .80, -.20), e=(.76, -.54, -.36), poles=dict(L=(-1, -.2, .2), R=(1, -.2, .6)))
HOLDS['throw'] = THROW
run('d3', 6.5, outfit, dict(AnchorScythe=(melee, 'melee', -0.78), BrassTrident=(ranged, 'throw', None)))
