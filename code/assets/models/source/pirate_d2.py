import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pirate_kit import *
# Marauder (d2): penyerbu kapal bertubuh besar; rompi kulit, pelindung bahu kanan berlapis, sarung tangan, tali & kait serbu. Senjata: TwinBoardingAxes, MarauderBlunderbuss.
def outfit(f, t):
    J = body(f, t, 'skin2', 'pantsd', 'black', hand='black', puff=.04, mouth=False); k = f.fat
    for n in 'RL':
        shin(f, J, n, 'pantsd', .34); boot(f, J, n, 'leatherd', 1.02, 'leather', straps=(.60,)); cuff(f, J, n, 2.34, 2.92, .325, .40, 'leatherd', 'leatherl'); [cyl(f, J[n][0].x, [(y - .04, .33), (y - .03, .385), (y + .03, .39), (y + .04, .33)], 'leatherl', n + 'arm') for y in (2.56,)]
    cyl(f, J['L'][0].x, [(3.52, .33), (3.53, .385), (3.66, .385), (3.67, .33)], 'red', 'Larm'); pauldron(f, J, 'R', 'leatherd', 'leatherl', 3, .44, studs='steel')
    shell(f, [4.25, 4.18, 4.08, 3.9, 3.6, 3.2, 2.9, 2.62], 286, 614, .05, 'leather', U, 25, .07, trim='leatherl')
    for y in (3.78, 3.55, 3.32, 3.09, 2.86): f.tube([tp(f, 285, y + .07, .09), tp(f, 270, y, .06), tp(f, 255, y - .07, .09)], .024, 'rope', U, 5); f.tube([tp(f, 285, y - .07, .095), tp(f, 270, y, .075), tp(f, 255, y + .07, .095)], .024, 'rope', U, 5)
    for o in (0, .12): f.tube([tp(f, a, 3.36 - .66 * math.cos(math.radians(a)) + o, .14) for a in range(0, 361, 15)], .062, 'rope', U, 6)
    shell(f, [2.60, 2.4, 2.1, 1.82], 296, 604, .05, 'leather', T, 24, .07, .06, trim='leatherl'); ring(f, 2.68, .16, .13, 'red', T, .015); ring(f, 2.48, .20, .13, 'leatherd', T); buckle(f, 2.48, .30, .26, 'brass', .13)
    c = tp(f, 240, 2.62, .17); orb(f, c, .12, 'red', T); [ribbon(f, smooth([c + V((dx * q, -l * q, -.03)) for q in (0, .35, .7, 1)], 2), (0, 0, 1), [.06, .10, .12, .13, .135, .13, .07], .04, 'red', T) for dx, l in ((-.14, .84), (.10, .64))]
    o = tp(f, 186, 2.40, .20); f.lathe(o, o - V((0, .55, 0)), [(0, .03), (.04, .055), (.50, .048), (.55, .055)], 'iron', T, 9)   # kait serbu di pinggul kiri
    for q in range(4): u = V((math.cos(q * math.pi / 2 + .8), 0, math.sin(q * math.pi / 2 + .8))); b = o - V((0, .52, 0)); f.tube(smooth([b, b + u * .11 - V((0, .07, 0)), b + u * .22 - V((0, .0, 0)), b + u * .23 + V((0, .20, 0))], 2), [.042, .046, .046, .044, .036, .022, .008], 'iron', T, 7)
    dome(f, 'redd', L=.52); patch(f, -1); beard(f, 'black', [(-.36, .42), (-.22, .62), (-.08, .76), (.08, .76), (.22, .62), (.36, .42)], .125)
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
