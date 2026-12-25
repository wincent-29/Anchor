import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pirate_kit import *

# Marauder (d2): penyerbu kapal garang; badan R15 sedikit bidang, rompi kulit terbuka + dada luka di tekstur UV,
# 1 pelindung bahu kulit tunggal asimetris di kanan (tanpa pauldron ban!), tali tambang silang, kait serbu, jenggot faceted.
def outfit(b):
    build_body(b, 'skin2')
    leather_shoulder(b, 'Right', 'leatherd', 'brass')
    diagonal_strap(b, 'rope', out=0.068, w=0.17, dir_sign=1)
    belt_block(b, 2.38, 0.14, 0.055, 'redd', 'LowerTorso')
    belt_block(b, 2.18, 0.24, 0.075, 'leatherd', 'LowerTorso', buckle_mat='brass')
    sash_tails(b, 'red', y=2.34, side=-1)
    for side in ('Right', 'Left'):
        limb_cuff(b, side, False, 2.40, 2.74, 0.052, 'leatherd', trim='leatherl')
        limb_cuff(b, side, True, 0.78, 0.94, 0.052, 'leather')
    # Kait serbu besi (grappling hook) di pinggul kiri
    o = V((-b.tw / 2 - 0.16, 2.16, 0.04))
    b.lathe(o, o - V((0, 0.50, 0)), [(0, 0.03), (0.04, 0.052), (0.46, 0.046), (0.50, 0.052)], 'iron', 'LowerTorso', 8)
    for q in range(4):
        u = V((math.cos(q * math.pi / 2 + 0.8), 0, math.sin(q * math.pi / 2 + 0.8)))
        base = o - V((0, 0.48, 0))
        b.tube(smooth([base, base + u * 0.10 - V((0, 0.06, 0)), base + u * 0.21, base + u * 0.22 + V((0, 0.18, 0))], 2), [.038, .042, .042, .040, .032, .020, .008], 'iron', 'LowerTorso', 6)
    stylized_hair(b, 'haird', back_len=0.42, bangs=False, sideburns=True, y_top=4.96, has_cap=False)
    bandana(b, 'redd', tilt_deg=-5, side=-1)
    stylized_beard(b, 'haird', length=0.52, braided=False)

def axe(b):
    p, grip, edge, W = weapon_tools(b)
    b.tube(smooth([p(-.52, .07), p(-.40, .03), p(-.1, -.005), p(.6, .025), p(1.2, .0), p(1.80, 0)], 2),
           [.048, .068, .062, .056, .054, .052, .052, .052, .052, .054, .056], 'wood', W, 8)
    grip(-.24, .22, .072, 'leatherl')
    b.lathe(p(1.34), p(1.72), [(0, .062), (.02, .094), (.36, .094), (.38, .062)], 'iron', W, 10)
    b.lathe(p(1.72), p(1.82), [(0, .058), (.05, .060), (.10, .03)], 'wood', W, 8)
    O = [(1.40, 1.67, .07, .060), (1.38, 1.69, .16, .048), (1.33, 1.73, .27, .038), (1.23, 1.79, .38, .028), (1.12, 1.85, .47, .018)]
    b.rings([[p(a0, y_, t), p((a0 + a1) / 2, y_ + .01, t * 1.1), p(a1, y_, t), p(a1, y_, -t), p((a0 + a1) / 2, y_ + .01, -t * 1.1), p(a0, y_, -t)] for a0, a1, y_, t in O], 'iron', W, smooth_angle=25)
    N = 8; arc = lambda u, d: (mix(1.03, 1.93, u), .40 + .20 * math.sin(math.pi * u) ** .8 + d)
    b.rings([[p(*arc(i / N, -.15 * math.sin(math.pi * max(.06, min(.94, i / N)))), .020), p(*arc(i / N, 0), .003), p(*arc(i / N, 0), -.003), p(*arc(i / N, -.15 * math.sin(math.pi * max(.06, min(.94, i / N)))), -.020)] for i in range(N + 1)], 'steel', W, smooth_angle=25)
    b.rings([[p(1.53 + a * .10 * w, y_, c * .05 * w) for a, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y_, w in ((-.06, 1), (-.20, .75), (-.44, .08))], 'iron', W, smooth_angle=25)
    for a in (.98, 1.10): b.lathe(p(a), p(a + .09), [(0, .052), (.02, .074), (.07, .074), (.09, .052)], 'rope', W, 8)

def ranged(b):
    p, *_ = weapon_tools(b)
    q = gunframe(p, .80, (-.24, -.045)); X = q(0, 1) - q(0, 0); W = b._part('wpn')
    b.tube(smooth([q(.36, .13), q(.08, .10), q(-.14, .0), q(-.34, -.085), q(-.62, -.13), q(-1.10, -.20)], 2),
           [.082, .088, .088, .078, .068, .066, .072, .088, .112, .135, .145], 'wood', W, 9)
    b.box(q(-1.07, -.196), q(-1.14, -.206), .24, .32, 'brass', W, X)
    b.box(q(.18, .115), q(1.20, .13), .14, .13, 'wood', W, X)
    b.lathe(q(.10, .22), q(1.95, .22), [(0, .06), (.03, .110), (.5, .096), (1.20, .096), (1.55, .148), (1.74, .222), (1.79, .258), (1.85, .258), (1.86, .198)], 'bronze', W, 14)
    b.lathe(q(1.90, .22), q(1.985, .22), [(0, .188), (.085, .190)], 'pupil', W, 12)
    for a in (.56, 1.06): b.lathe(q(a, .185), q(a + .09, .185), [(0, .108), (.015, .135), (.075, .135), (.09, .108)], 'iron', W, 11)
    b.box(q(.0, .14, .105), q(.42, .15, .105), .05, .13, 'iron', W, X)
    b.tube([q(.09, .17, .115), q(.0, .32, .115), q(.04, .42, .11), q(.14, .40, .11)], [.034, .038, .042, .030], 'iron', W, 6)
    b.tube(smooth([q(.27, .05), q(.24, -.10), q(.05, -.165), q(-.10, -.06)], 2), .022, 'brass', W, 5)

gd = V((-.32, .02, -1)).normalized() if bpy else 0
q0 = V((1.10, 3.16, -.80)) if bpy else 0
d_, e_ = aim(gd, .80) if bpy else (0, 0)
HOLDS['melee'] = dict(rh=(1.50, 2.58, -.82), d=(.36, .86, -.36), lh=(-1.50, 2.38, -.68), ld=(-.12, .90, -.40), poles=dict(R=(.9, -.2, .9), L=(-.4, -.2, 1)))
HOLDS['gun'] = dict(rh=tuple(q0), d=d_, e=e_, lh=tuple(q0 + gd * .72 + V((0, .12, 0))), ld=tuple(gd), le=(0, 1, 0), poles=dict(R=(1, -.5, .3), L=(-1, -.8, .1))) if bpy else {}
run('d2', 5.5, outfit, dict(TwinBoardingAxes=(axe, 'melee', None, axe), MarauderBlunderbuss=(ranged, 'gun', None)))
