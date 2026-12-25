import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pirate_kit import *
# Broadside Captain (d4, miniboss): mantel merah, topi depan tegak, janggut kepang dua, kaki kayu, tiga bendera rampasan (sketsa disetujui user). Senjata: BroadsideLance (pilihan user).
def outfit(f, t):
    J = body(f, t, 'skin4', 'pantsd', 'black', beard=True); k = f.fat
    for n in 'RL':
        X = J[n][0].x; sleeve(f, J, n, 'red', 'up', 1.40, -.33, 1.06, .024); sleeve(f, J, n, 'red', 'fore', 1.45, -.08, .55, .018, 2); cuffed(f, J, n, 'redd', 2.56, 2.98, .29 * k, .365 * k, 'brass')
        for y, a in ((2.70, .32), (2.86, .345)): a = CU(k, a * k) / k; f.lathe((X + .06, y, -(a * k - .01)), (X + .06, y, -(a * k + .055)), [(0, .05), (.04, .048), (.065, .02)], 'brass', n + 'arm', 8)
    shin(f, J, 'R', 'pantsd', 1.12, -.08, .35, .01); boot(f, J, 'R', 'leatherd', 1.02); X = J['Lk'][0].x   # kaki kiri: potongan tiang berikat besi
    shin(f, J, 'L', 'pantsd', 1.20, -.08, .16, .008); f.lathe((X, 1.20, 0), (X, .22, 0), [(0, .22), (.05, .285), (.20, .275), (.34, .185), (.70, .150), (.98, .140)], 'wood', 'Lleg', 12); band(f, X, 1.08, .310, .11, 'iron', 'Lleg', e=1); band(f, X, .84, .215, .08, 'iron', 'Lleg', e=1); f.only('LeftFoot'); f.lathe((X, .28, 0), (X, 0, 0), [(0, .135), (.03, .138), (.12, .140), (.13, .185), (.25, .195), (.28, .16)], 'iron', 'Lleg', 12); f.only(None)
    for a in (0, 1): f.tube([(X + .445 * k * sgn(math.cos(q), .8), 1.15 + a * .09, .445 * k * sgn(math.sin(q), .8)) for q in [TAU * i / 16 for i in range(17)]], .032, 'leatherl', 'Lleg', 5)
    folds(f, [(4.21, 0, .0, .46 * k, .26 * k), (4.12, 0, .0, .88 * k, .45 * k), (3.65, 0, .02, .87 * k, .52 * k), (3.2, 0, 0, .71 * k, .49 * k), (2.62, 0, 0, .60 * k, .455 * k)], 'linen', U, 20, .78, .012, 6)
    line(f, U, [(0, 4.05 - .2 * i) for i in range(7)], .02, 'linend', .006); [(pick(f, U), f.lathe(h + V((0, 0, .02)), h - V((0, 0, .035)), [(0, .036), (.035, .034), (.055, .012)], 'leatherd', 'deco', 7)) for y in (3.45, 3.2, 2.95) for h in [on(f, U, .07, y, 0)]]
    # mantel: badan (UpperTorso) & rok (LowerTorso)
    pick(f, U); G = drape(f, [(4.30, -.12 * k, -.02 * k, .0, 0), (4.22, .57 * k, .38 * k, .0, 0), (4.0, .985 * k, .53 * k, .06, 0), (3.65, .985 * k, .60 * k, .04, 0), (3.1, .84 * k, .575 * k, .02, 0), (2.60, .735 * k, .535 * k, 0, 0)], 294, 606, 28, 'red', U, .012, 6, None, .085)
    for e, x in ((0, 1), (-1, -1)):
        pick(f, U); P = [r[e] for r in G]; f.tube([p + V((0, 0, -.02)) for p in P], .040, 'brass', 'deco', 6)
        Z = V((0, 0, -.045)); L = [[P[1] + V((-x * .02, .06, -.03)), P[1] + V((x * .32, .06, .0))], [P[2] + V((-x * .02, 0, -.06)), P[2] + V((x * .47, .02, .03))], [P[3] + V((0, .08, -.06)), P[3] + V((x * .38, .16, -.0))], [P[3] + V((x * .02, -.22, -.065)), P[3] + V((x * .14, -.14, -.05))]]; L = [[a + Z, b + Z] for a, b in L]; pick(f, U); sheet(f, L, 'redd', 'deco', .06); pick(f, U); f.tube([r[1] for r in L] + [L[-1][0]], .026, 'brass', 'deco', 5)
    f.rings([[((.50 + o) * cs(q, .9)[0], y + .07 * math.sin(q), .03 + (.43 + o) * cs(q, .9)[1]) for i in range(17) for q in [math.radians(-52 + 284 * i / 16)]] + [((.40 + o) * cs(q, .9)[0], y - .02 + .07 * math.sin(q), .03 + (.34 + o) * cs(q, .9)[1]) for i in range(16, -1, -1) for q in [math.radians(-52 + 284 * i / 16)]] for y, o in ((4.14, .10), (4.30, .10), (4.46, .16))], 'redd', U)   # kerah tegak
    H_ = lambda i: JAG[(i * 5) % 12] * .8; G = drape(f, [(2.60, .73 * k, .535 * k, 0, 0), (2.2, .80 * k, .60 * k, .01, 0), (1.5, .92 * k, .70 * k, .03, 1), (.66, 1.05 * k, .80 * k, .06, 2)], 300, 600, 30, 'red', T, .055, 6, H_, .075)
    for e in (0, -1): f.tube([r[e] + V((0, 0, -.015)) for r in G[:-1]] + [mix(G[-2][e], G[-1][e], .93)], .036, 'brass', T, 6)
    beltloop(f, 'leatherd', 2.50, .27, .85 * k, .65 * k); buckle(f, (0, 2.52, -.61 * k), .42, .36, 'brass', .042); drape(f, [(2.42, .62 * k, .50 * k, 0, 0), (2.0, .62 * k, .54 * k, 0, 0), (1.28, .64 * k, .58 * k, 0, 0)], 240, 300, 9, 'linend', T, .035, 2, lambda i: JAG[(i * 5 + 2) % 12] * .9, .045)
    strap(f, [(215, 4.0), (240, 3.72), (266, 3.34), (292, 3.02), (316, 2.74)], .24, 'leatherl', .115, 7, .055)
    f.only(U)
    for a, y in ((238, 3.72), (298, 2.98)):   # dua pistol terselip di selempang
        h = f.polar(U, a, y); n_ = V((h[1].x * .6, 0, h[1].z)).normalized(); A = (V((-.62, -.72, 0)) - n_ * V((-.62, -.72, 0)).dot(n_)).normalized(); B = n_.cross(A); B = B if B.y > 0 else -B; c = h[0] + n_ * .21 - A * .28; q = lambda u, v, w=0, c=c, A=A, B=B, n_=n_: c + A * u * .74 + B * v * .74 + n_ * w * .74; pistol(f, q, U); f.tube([c + A * .33 + B * .0 + n_ * .09, c + A * .36 + B * .09 + n_ * .09, c + A * .36 + B * .24 + n_ * .03, c + A * .36 + B * .22 - n_ * .09], .028, 'leatherd', U, 5)
    f.only(None)
    beard(f, 'black', [(-.40, .42), (-.29, .62), (-.17, .60), (-.05, .50), (.05, .50), (.17, .60), (.29, .62), (.40, .42)], .20)
    for x in (-1, 1):   # dua kepang berikat
        P = smooth([V((x * (.15 + .03 * i), 4.28 - .18 * i, -.70 - .05 * math.sin(i * .6))) for i in range(6)], 3); f.tube(P, [(.155 + .035 * math.sin(i * 2.1)) * (1 - .035 * i) if i < 14 else (.09, .02)[min(1, i - 14)] for i in range(len(P))], 'black', H, 8)
        for i, m in ((5, 'redl'), (12, 'brass')): d = (P[i + 1] - P[i - 1]).normalized(); r = .175 if i == 5 else .125; f.lathe(P[i] - d * .05, P[i] + d * .05, [(0, r - .03), (.02, r), (.08, r), (.10, r - .03)], m, H, 10)
    locks(f, [(14, .62), (32, .80), (50, .90), (70, .92), (90, .95), (110, .92), (130, .90), (148, .80), (166, .62)], 'black', .22, 5.0, .05); rows = hat(f, 'felt', 'brass', .80, 270, .78, .44)
    c = rows[3][24] + V((0, .03, -.05)); [f.beam(c + V((x * -.19, -.19, -.02 - .02 * (x > 0))), c + V((x * .19, .19, -.02 - .02 * (x > 0))), .055, .025, 'white', H, (0, 0, 1)) for x in (-1, 1)]; [f.beam(c + V((x * -.14, -.07, -.045)), c + V((x * -.07, -.14, -.045)), .05, .04, 'brass', H, (0, 0, 1)) for x in (-1, 1)]; f.lathe(c, c - V((0, 0, .09)), [(0, .07), (.06, .075), (.09, .03)], 'brass', H, 10)
    # bendera rampasan di galah serbu; kain menggantung lurus (game tanpa angin)
    for (x0, x1, y1, z1), m, m2, q0, q1, L in (((.30, 1.75, 6.55, 1.62), 'flag2', 'flag3', .46, .93, 1.7), ((-.30, -1.95, 6.35, 1.62), 'flag1', 'redd', .46, .93, 1.6), ((0, -.22, 7.35, 1.85), 'flag3', 'flag2', .62, .95, 1.2)):
        f.only(U); a_, b_ = V((x0, 2.62, .86)), V((x1, y1, z1)); l = (b_ - a_).length; u = (b_ - a_) / l; f.lathe(a_, b_, [(0, .05), (.03, .075), (l, .058)], 'woodd', U, 8); f.lathe(b_ - u * .08, b_ + u * .52, [(0, .06), (.02, .085), (.12, .080), (.20, .045)], 'iron', U, 8); s_ = u.cross(V((0, 0, 1))).normalized(); w_ = u.cross(s_); f.rings([[b_ + u * h + s_ * g * .12 * r, b_ + u * h + w_ * .035 * r, b_ + u * h - s_ * g * .12 * r, b_ + u * h - w_ * .035 * r] for g in (1,) for h, r in ((.10, .3), (.22, 1), (.36, .7), (.56, .03))], 'iron', U)
        if abs(x1) < 1: arm_ = V((1, -.04, 0)); c0 = a_ + (b_ - a_) * .90; f.lathe(c0 - arm_ * .78, c0 + arm_ * .78, [(0, .03), (.04, .045), (1.52, .045), (1.56, .03)], 'woodd', U, 7); top = [c0 + arm_ * (-.66 + 1.32 * i / 10) + V((0, -.03, .075)) for i in range(11)]
        else: top = [a_ + (b_ - a_) * mix(q0, q1, i / 10) + V((0, -.02, .085)) for i in range(11)]
        cut = (0, .28, .08, .36, .14, .30, .02, .24, .05, .33, .10); R = [[p + V((.03 * math.sin(i * 1.4 + j), -(L - cut[i] * (j == 6)) * j / 6, .10 * math.sin(i * 1.3) * j / 6 + .02 * j)) for i, p in enumerate(top)] for j in range(7)]
        for j0, j1, m_ in ((0, 2, m), (2, 4, m2), (4, 6, m)): sheet(f, R[j0:j1 + 1], m_, U, .045)
        for i in (0, 5, 10): c = top[i] + V((0, 0, -.08)); d = u if abs(x1) >= 1 else V((1, -.04, 0)).normalized(); f.lathe(c - d * .06, c + d * .06, [(0, .085), (.02, .118), (.10, .118), (.12, .085)], 'rope', U, 9)
        f.only(None)
    f.only(U)
    for y, w, d in ((2.98, .52, .82), (3.72, .74, .78)): f.beam((-w, y, d), (w, y, d), .20, .17, 'leatherd', U); [f.lathe((x * (w - .08), y, d + .07), (x * (w - .08), y, d + .13), [(0, .05), (.03, .05), (.06, .02)], 'brass', U, 7) for x in (-1, 1)]
    f.only(None)
def lance(f):   # meriam putar kapal di ujung galah; bilah di sisi bawah saat dipegang (+b = arah mata)
    p, plate, grip, edge = tools(f); W = 'wpn'
    f.lathe(p(-1.72), p(.98), [(0, .10), (.8, .112), (2.0, .112), (2.70, .104)], 'wood', W, 11); f.lathe(p(-1.98), p(-1.64), [(0, .04), (.08, .13), (.14, .155), (.30, .150), (.34, .115)], 'iron', W, 11); grip(-1.12, -.56, .142); grip(-.26, .28, .142); f.lathe(p(.54), p(.70), [(0, .11), (.02, .165), (.14, .165), (.16, .11)], 'iron', W, 11)
    f.lathe(p(.66), p(3.07), [(0, .09), (.06, .15), (.14, .13), (.18, .18), (.22, .28), (.32, .36), (.40, .375), (.50, .365), (.52, .33), (1.06, .302), (1.08, .335), (1.20, .335), (1.22, .284), (1.95, .240), (1.98, .268), (2.03, .268), (2.08, .250), (2.22, .305), (2.34, .322), (2.41, .285), (2.41, .19)], 'bronze', W, 18); f.lathe(p(2.98), p(3.092), [(0, .184), (.112, .186)], 'pupil', W, 14)
    f.lathe(p(1.62, 0, -.48), p(1.62, 0, .48), [(0, .05), (.03, .085), (.93, .085), (.96, .05)], 'bronze', W, 9)
    for c in (-.415, .415): f.tube(smooth([p(1.70, -.06, c), p(1.55, .10, c), p(1.30, .28, c * .85), p(1.10, .40, c * .3)], 2), [.05, .052, .054, .054, .052, .05, .046], 'iron', W, 6)
    for a, r in ((1.28, .352), (2.33, .288)): f.lathe(p(a), p(a + .15), [(0, r - .04), (.015, r), (.135, r), (.15, r - .04)], 'iron', W, 16); f.beam(p(a + .075, r - .06), p(a + .075, .53), .17, .115, 'iron', W, d_ax(p)); [f.lathe(p(a + .075, .44, c * .05), p(a + .075, .44, c * .085), [(0, .04), (.02, .036), (.035, .015)], 'steel', W, 7) for c in (-1, 1)]
    edge([(1.02, .405, .53, .040), (1.10, .385, .585, .044), (1.7, .385, .655, .046), (2.6, .385, .725, .044), (3.35, .385, .775, .040), (3.75, .37, .73, .032), (4.05, .385, .62, .022), (4.36, .425, .445, .004)], 'iron', 'steel')
    q = p(1.10, -.34); u = (p(0, -1) - p(0, 0)); v = p(1) - p(0); f.lathe(q - u * .03, q + u * .05, [(0, .07), (.05, .065), (.08, .045)], 'iron', W, 9); P = [q, q + u * .14 - v * .02, q + u * .25 - v * .10, q + u * .25 - v * .20]; f.tube(P, [.028, .030, .030, .026], 'rope', W, 6); f.orb_(P[-1] - v * .03, .052, 'glow', W)   # sumbu membara
def d_ax(p): return p(1) - p(0)
HOLDS['melee'] = dict(rh=(.86, 2.80, -1.26), d=(.80, -.17, -.52), e=(0, -1, 0), poles=dict(R=(1, -.2, .6), L=(-1, -.1, -.1)))
run('d4', 8.0, outfit, dict(BroadsideLance=(lance, 'melee', -.80)))
