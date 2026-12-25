import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pirate_kit import *

# Broadside Captain (d4, miniboss 8 stud): mantel kapten merah A-line terbuka berkerah tinggi + lapel tajam,
# epaulette bahu berumbai emas (TANPA pauldron ban 4 lapis!), kaki kiri kayu, jenggot kepang dua faceted,
# topi bicorn/tricorn miring gagah, 3 bendera rampasan di punggung, Broadside Lance (pilihan user).
def outfit(b):
    build_body(b, 'skin4', peg_left=True)
    open_coat(b, 'red', 'redd', collar_h=0.44, hem_y=0.72, flare=0.30, lapel_trim='gold', use_coat_uv=True)
    for side in ('Right', 'Left'):
        epaulette(b, side, 'redd', 'gold')
        # Manset mantel kapten lipat balik
        limb_cuff(b, side, False, 2.40, 2.84, 0.062, 'redd', trim='gold')
    limb_cuff(b, 'Right', True, 0.86, 1.02, 0.056, 'black', trim='gold')
    belt_block(b, 2.24, 0.28, 0.125, 'leatherd', 'LowerTorso', buckle_mat='gold')
    diagonal_strap(b, 'leatherl', out=0.125, w=0.18, dir_sign=1)
    # Pistol flintlock terselip di selempang dada
    c_p = V((-0.18, 3.05, -b.td / 2 - 0.20))
    A = V((-0.62, -0.78, 0)).normalized()
    n_ = V((0, 0, -1))
    B = n_.cross(A).normalized()
    if B.y < 0: B = -B
    pistol(b, lambda u, v, w=0: c_p + A * u * 0.68 + B * v * 0.68 + n_ * w * 0.68, part='UpperTorso')

    stylized_hair(b, 'haird', back_len=0.66, bangs=True, sideburns=True, y_top=5.02, has_cap=True, back_out=0.05)
    stylized_beard(b, 'haird', length=0.52, braided=True, trim='gold')
    M_hat, _ = pirate_hat(b, 'felt', 'gold', 'redd', brim_r=0.80, style='captain', tilt_z=5, tilt_x=4, y=5.06)
    # Lambang pedang silang tajam di depan topi kapten
    em = V((0, 5.44, -0.92))
    for sx in (-1, 1):
        b.box(M_hat @ (em + V((-sx * 0.24, -0.22, -0.02 * (sx > 0)))), M_hat @ (em + V((sx * 0.24, 0.22, -0.02 * (sx > 0)))), 0.07, 0.04, 'linen', 'Head', up=(0, 0, 1))
        b.box(M_hat @ (em + V((-sx * 0.22, -0.09, -0.04))), M_hat @ (em + V((-sx * 0.09, -0.22, -0.04))), 0.055, 0.04, 'gold', 'Head', up=(0, 0, 1))
    b.orb(M_hat @ (em + V((0, 0, -0.05))), 0.06, 'gold', 'Head', 8)

    # 3 bendera rampasan di galah punggung (menyebar gagah seperti kipas, ujung kain sobek tajam)
    z_rack = b.td / 2 + 0.22
    for (x0, x1, y1, z1), m1, m2, q0, q1, L in (
        ((0.28, 1.65, 6.25, z_rack + 0.65), 'flag2', 'flag3', 0.46, 0.94, 1.55),
        ((-0.28, -1.75, 6.10, z_rack + 0.65), 'flag1', 'redd', 0.46, 0.94, 1.50),
        ((0.0, -0.15, 7.05, z_rack + 0.82), 'flag3', 'flag2', 0.62, 0.95, 1.15),
    ):
        a_, b_ = V((x0, 2.58, z_rack)), V((x1, y1, z1))
        l_pole = (b_ - a_).length
        u = (b_ - a_) / l_pole
        b.lathe(a_, b_, [(0, .05), (.04, .072), (l_pole, .054)], 'woodd', 'UpperTorso', 8)
        # Ujung tombak besi
        b.lathe(b_ - u * .06, b_ + u * .44, [(0, .055), (.08, .085), (.24, .055), (.44, .008)], 'iron', 'UpperTorso', 6)
        if abs(x1) < 1:
            arm_ = V((1, -0.03, 0)).normalized()
            c0 = a_ + (b_ - a_) * 0.90
            b.lathe(c0 - arm_ * 0.72, c0 + arm_ * 0.72, [(0, .03), (.04, .042), (1.40, .042), (1.44, .03)], 'woodd', 'UpperTorso', 7)
            top = [c0 + arm_ * (-0.62 + 1.24 * i / 8) + V((0, -0.02, 0.065)) for i in range(9)]
        else:
            top = [a_ + (b_ - a_) * mix(q0, q1, i / 8) + V((0, -0.02, 0.07)) for i in range(9)]
        cut = (0.0, 0.28, 0.06, 0.34, 0.10, 0.26, 0.04, 0.30, 0.08)
        R = [[p + V((0.02 * math.sin(i * 1.4 + j), -(L - cut[i] * (j == 4)) * j / 4, 0.06 * math.sin(i * 1.2) * j / 4)) for i, p in enumerate(top)] for j in range(5)]
        b.sheet(R[0:2], m1, 'UpperTorso', solid=0.04)
        b.sheet(R[1:4], m2, 'UpperTorso', solid=0.04)
        b.sheet(R[3:5], m1, 'UpperTorso', solid=0.04)
    # Rangka ikat kayu-kulit punggung untuk galah
    for y, w in ((2.90, 0.56), (3.58, 0.74)):
        b.box((-w, y, z_rack - 0.02), (w, y, z_rack - 0.02), 0.16, 0.14, 'leatherd', 'UpperTorso')

def lance(b):
    # Broadside Lance (pilihan user): meriam putar kapal di ujung galah + bilah tombak di sisi bawah
    p, grip, edge, W = weapon_tools(b)
    d_ax = p(1) - p(0)
    b.lathe(p(-1.72), p(.98), [(0, .098), (.8, .110), (2.0, .110), (2.70, .102)], 'wood', W, 10)
    b.lathe(p(-1.98), p(-1.64), [(0, .04), (.08, .128), (.14, .152), (.30, .148), (.34, .112)], 'iron', W, 10)
    grip(-1.12, -.56, .138); grip(-.26, .28, .138)
    b.lathe(p(.54), p(.70), [(0, .108), (.02, .162), (.14, .162), (.16, .108)], 'iron', W, 10)
    b.lathe(p(.66), p(3.07), [(0, .09), (.06, .15), (.14, .13), (.18, .18), (.22, .28), (.32, .36), (.40, .372), (.50, .362), (.52, .328), (1.06, .300), (1.08, .332), (1.20, .332), (1.22, .282), (1.95, .238), (1.98, .265), (2.03, .265), (2.08, .248), (2.22, .302), (2.34, .320), (2.41, .282), (2.41, .188)], 'bronze', W, 16)
    b.lathe(p(2.98), p(3.092), [(0, .182), (.112, .184)], 'pupil', W, 12)
    b.lathe(p(1.62, 0, -.46), p(1.62, 0, .46), [(0, .05), (.03, .084), (.90, .084), (.92, .05)], 'bronze', W, 8)
    for c in (-.40, .40):
        b.tube(smooth([p(1.70, -.06, c), p(1.55, .10, c), p(1.30, .28, c * .85), p(1.10, .40, c * .3)], 2), [.048, .050, .052, .052, .050, .048, .044], 'iron', W, 6)
    for a, r in ((1.28, .350), (2.33, .286)):
        b.lathe(p(a), p(a + .15), [(0, r - .04), (.015, r), (.135, r), (.15, r - .04)], 'iron', W, 14)
        b.box(p(a + .075, r - .06), p(a + .075, .53), .16, .11, 'iron', W, d_ax)
    edge([(1.02, .405, .53, .038), (1.10, .385, .585, .042), (1.7, .385, .655, .044), (2.6, .385, .725, .042), (3.35, .385, .775, .038), (3.75, .37, .73, .030), (4.05, .385, .62, .020), (4.36, .425, .445, .004)], 'iron', 'steel')
    # Sumbu membara (glow)
    q = p(1.10, -.34); u = (p(0, -1) - p(0, 0)); v = p(1) - p(0)
    b.lathe(q - u * .03, q + u * .05, [(0, .068), (.05, .062), (.08, .042)], 'iron', W, 8)
    P = [q, q + u * .14 - v * .02, q + u * .24 - v * .10, q + u * .24 - v * .19]
    b.tube(P, [.026, .028, .028, .024], 'rope', W, 6)
    b.orb(P[-1] - v * .03, .052, 'glow', W, 8)

HOLDS['melee'] = dict(rh=(1.22, 2.72, -1.04), d=(.74, -.14, -.64), e=(0, -1, 0), poles=dict(R=(1, -.2, .8), L=(-1, -.2, .4)))
run('d4', 8.0, outfit, dict(BroadsideLance=(lance, 'melee', -1.05)))
