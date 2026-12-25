import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pirate_kit import *
# Marauder (d2): penyerbu kapal; rompi & bahu kulit, gulungan tali, kait serbu, penutup mata (sketsa disetujui user). Senjata: TwinBoardingAxes (dua tangan terpisah), MarauderBlunderbuss.
def outfit(f, t):
    J = body(f, t, 'skin2', 'pantsd', 'black', beard=True); k = f.fat
    for n in 'RL':
        shin(f, J, n, 'pantsd', 1.12, -.08, .40, .008); boot(f, J, n, 'leatherd', .98); cuffed(f, J, n, 'leather', 2.48, 3.02, .205 * k, .285 * k, 'leatherl')
        for y, r in ((2.58, .222), (2.86, .262)): r = .395 + (r - .222) * .5; band(f, J[n][0].x, y, r * k + .025, .075, 'leatherd', n + 'arm'); f.beam((J[n][0].x, y, -(r * k + .015)), (J[n][0].x, y, -(r * k + .05)), .085, .09, 'iron', n + 'arm')
    vest(f, [(4.22, 0, .0, .44 * k, .27 * k), (4.17, 0, .0, .77 * k, .41 * k), (4.0, 0, .0, .895 * k, .475 * k), (3.7, 0, .02, .905 * k, .54 * k), (3.3, 0, 0, .775 * k, .515 * k), (2.95, 0, 0, .65 * k, .475 * k), (2.66, 0, 0, .61 * k, .46 * k)], 'leather')
    drape(f, [(2.52, .64 * k, .50 * k, 0, 0), (2.28, .73 * k, .53 * k, 0, 0), (1.98, .80 * k, .58 * k, 0, 1)], 292, 608, 22, 'leather', T, .03, 6, lambda i: .10 * noise(i, 2) + (.10 if i in (5, 11, 17) else 0), .07)
    neckline(f, 'skin2', .26, .12, 2.86, 'leatherl', 'rope', .038, (3.5, 3.28, 3.06))
    for y0, a in ((3.05, 62), (3.05, 118)): pick(f, U); P = [h[0] + h[1] * .008 for y in (2.75, 3.0, 3.3, 3.6, 3.9) for h in [f.polar(U, a, y)] if h]; pick(f, U); f.tube(P, .022, 'leatherd', 'deco', 5)   # jahitan punggung
    # bahu kanan: tiga lapis kulit berpaku, ikut lengan atas
    X = J['R'][0].x + .02; f.only('RightUpperArm')
    for i, (y0, z, m) in enumerate(((3.66, 1.10, 'leatherd'), (3.84, .98, 'leather'), (4.02, .85, 'leatherd'))):
        G = lambda y, R, dy=0: [(X + R * z * k * sgn(math.cos(q), .8) + .03, y0 + y * k - .14 * R * sgn(math.cos(q), .8) + dy, R * z * k * sgn(math.sin(q), .8)) for q in [TAU * j / 20 for j in range(20)]]
        f.rings([G(.02, .42), G(-.005, .455), G(.03, .465), G(.14, .455), G(.22, .40), G(.24, .20)], m, 'Rarm')
        for zz in ((-.30, -.10, .10, .30) if i < 2 else ()): R_ = .465 * z * k; c = V((X + R_ + .03, y0 + .08 * k - .065, zz * z * k)); f.lathe(c - V((.03, 0, 0)), c + V((.05, 0, 0)), [(0, .046), (.045, .040), (.08, .012)], 'steel', 'Rarm', 7)
        for xx in ((-.25, 0, .25) if i < 2 else ()): c = V((X + .03 + xx * z * k, y0 + .08 * k - .14 * xx, -.465 * z * k)); f.lathe(c + V((0, 0, .03)), c - V((0, 0, .05)), [(0, .046), (.045, .040), (.08, .012)], 'steel', 'Rarm', 7)
    f.only(None)
    # gulungan tali bahu kiri -> pinggul kanan
    for o, dy in ((0, 0), (.02, .105), (.0, .21)):
        P = []
        for i in range(30):
            a = TAU * i / 30; h = f.polar(U, math.degrees(a), 3.36 - .62 * math.cos(a) + dy)
            if h: nn = V((h[1].x, 0, h[1].z)).normalized(); P.append(h[0] + nn * (.055 + o + .012 * math.sin(i * 1.9)))
        pick(f, U); f.tube(P + P[:1], .054, 'rope', 'deco', 6)
    sash(f, 'red', 1.05, .92, .46, 2.50, 2.78); beltloop(f, 'leatherd', 2.42, .15, .72 * k, .56 * k); buckle(f, (0, 2.42, -.525 * k), .24, .20, 'iron')
    o = V((-1.02 * k, 2.40, .10)); f.tube([o + V((-.02, .10, 0)), o + V((-.09, .02, 0)), o + V((-.05, -.06, 0)), o + V((.0, .02, 0))], .028, 'rope', T, 5); o += V((-.06, -.05, 0)); f.lathe(o, o - V((0, .60, 0)), [(0, .03), (.05, .05), (.55, .04), (.60, .05)], 'iron', T, 7)   # kait serbu
    for q in range(4): u = V((math.cos(q * math.pi / 2 + .8), 0, math.sin(q * math.pi / 2 + .8))); b = o - V((0, .57, 0)); f.tube([b, b + u * .10 - V((0, .06, 0)), b + u * .20 - V((0, .01, 0)), b + u * .235 + V((0, .11, 0)), b + u * .20 + V((0, .22, 0))], [.038, .042, .038, .030, .008], 'iron', T, 6)
    headwrap(f, 'redd', .52, -1); patch(f, -1); beard(f, 'black', [(-.37, .34), (-.26, .54), (-.13, .70), (0, .76), (.13, .70), (.26, .54), (.37, .34)], .19)
def axe(f):
    p, plate, grip, edge = tools(f)
    f.tube(smooth([p(-.52, .07), p(-.40, .03), p(-.1, -.005), p(.6, .025), p(1.2, .0), p(1.80, 0)], 2), [.050, .072, .066, .060, .058, .056, .056, .056, .056, .058, .060], 'wood', 'wpn', 8); grip(-.24, .22, .076, 'leatherl')
    f.lathe(p(1.34), p(1.72), [(0, .065), (.02, .098), (.36, .098), (.38, .065)], 'iron', 'wpn', 10); f.lathe(p(1.72), p(1.82), [(0, .06), (.05, .062), (.10, .03)], 'wood', 'wpn', 8)
    O = [(1.40, 1.67, .07, .062), (1.38, 1.69, .16, .050), (1.33, 1.73, .27, .040), (1.23, 1.79, .38, .030), (1.12, 1.85, .47, .020)]   # kepala: penampang dari gagang ke mata (a bawah, a atas, b, tebal)
    f.rings([[p(a0, b, t), p((a0 + a1) / 2, b + .01, t * 1.1), p(a1, b, t), p(a1, b, -t), p((a0 + a1) / 2, b + .01, -t * 1.1), p(a0, b, -t)] for a0, a1, b, t in O], 'iron', 'wpn')
    N = 8; arc = lambda u, d: (mix(1.03, 1.93, u), .40 + .20 * math.sin(math.pi * u) ** .8 + d); f.rings([[p(*arc(i / N, -.15 * math.sin(math.pi * max(.06, min(.94, i / N)))), .021), p(*arc(i / N, 0), .003), p(*arc(i / N, 0), -.003), p(*arc(i / N, -.15 * math.sin(math.pi * max(.06, min(.94, i / N)))), -.021)] for i in range(N + 1)], 'steel', 'wpn')
    f.rings([[p(1.53 + a * .10 * w, b, c * .05 * w) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for b, w in ((-.06, 1), (-.20, .75), (-.44, .08))], 'iron', 'wpn')   # paku belakang
    for a in (.98, 1.10): f.lathe(p(a), p(a + .09), [(0, .055), (.02, .078), (.07, .078), (.09, .055)], 'rope', 'wpn', 8)
def ranged(f):
    p, *_ = tools(f); q = gunframe(p, .80, (-.24, -.045)); X = q(0, 1) - q(0, 0); W = 'wpn'
    f.tube(smooth([q(.36, .13), q(.08, .10), q(-.14, .0), q(-.34, -.085), q(-.62, -.13), q(-1.10, -.20)], 2), [.085, .092, .092, .082, .072, .070, .076, .092, .115, .140, .150], 'wood', W, 9); f.beam(q(-1.07, -.196), q(-1.14, -.206), .24, .33, 'brass', W, X); f.beam(q(.18, .115), q(1.20, .13), .15, .14, 'wood', W, X)
    f.lathe(q(.10, .22), q(1.95, .22), [(0, .06), (.03, .112), (.5, .098), (1.20, .098), (1.55, .150), (1.74, .225), (1.79, .262), (1.85, .262), (1.86, .20)], 'bronze', W, 14); f.lathe(q(1.90, .22), q(1.985, .22), [(0, .19), (.085, .192)], 'pupil', W, 12)
    for a in (.56, 1.06): f.lathe(q(a, .185), q(a + .09, .185), [(0, .11), (.015, .138), (.075, .138), (.09, .11)], 'iron', W, 11)
    f.beam(q(.0, .14, .105), q(.42, .15, .105), .05, .13, 'iron', W, X); f.tube([q(.09, .17, .115), q(.0, .32, .115), q(.04, .42, .11), q(.14, .40, .11)], [.036, .040, .044, .032], 'iron', W, 6); f.beam(q(.25, .19, .11), q(.32, .32, .11), .06, .07, 'steel', W, X); f.tube(smooth([q(.27, .05), q(.24, -.10), q(.05, -.165), q(-.10, -.06)], 2), .022, 'brass', W, 5); f.tube([q(.11, .05), q(.12, -.05), q(.07, -.11)], .017, 'iron', W, 5)
gd = V((-.42, .02, -1)).normalized() if bpy else 0; q0 = V((.50, 3.50, -.92)) if bpy else 0; d_, e_ = aim(gd, .80) if bpy else (0, 0)
HOLDS['melee'] = dict(rh=(1.40, 2.72, -1.0), d=(.42, .86, -.34), lh=(-1.44, 2.42, -.88), ld=(-.46, .82, -.36), poles=dict(R=(.8, -.2, .9), L=(-.8, -.2, .9)))
HOLDS['gun'] = dict(rh=tuple(q0), d=d_, e=e_, lh=tuple(q0 + gd * .84 + V((0, .13, 0))), ld=tuple(gd), le=(0, 1, 0), poles=dict(R=(1, -.5, .2), L=(-1, -.9, 0))) if bpy else {}
run('d2', 5.5, outfit, dict(TwinBoardingAxes=(axe, 'melee', None, axe), MarauderBlunderbuss=(ranged, 'gun', None)))
