import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pirate_kit import *
# Deckhand (d1): kelasi perampok, kemeja kebesaran, tanpa alas kaki (sketsa disetujui user). Senjata: DeckhandCutlass, DeckhandPistol.
def outfit(f, t):
    J = body(f, t, 'skin1', 'pants', 'hair', left_grip=False); k = f.fat
    for n in 'RL':
        X = J[n + 'k'][0].x; shin(f, J, n, 'skin1'); shin(f, J, n, 'pants', 1.40, -.10, .42, .012); band(f, X, .885, .315 * k, .13, 'linend', n + 'leg'); barefoot(f, J, n, 'skin1')
        sleeve(f, J, n, 'linen', 'up', 1.42, -.19, .90, .016); band(f, J[n][0].x, 3.27, .325 * k, .17, 'linend', n + 'arm', 14, .03)
    folds(f, [(4.20, 0, .06, .56 * k, .34 * k), (4.10, 0, .055, .80 * k, .42 * k), (3.95, 0, .05, .95 * k, .50 * k), (3.7, 0, .02, .93 * k, .55 * k), (3.35, 0, 0, .82 * k, .53 * k), (3.0, 0, -.01, .74 * k, .52 * k), (2.78, 0, 0, .73 * k, .53 * k), (2.62, 0, 0, .62 * k, .46 * k)], 'linen', U, 24, .78, .026, 6)
    drape(f, [(2.56, .66 * k, .49 * k, 0, 0), (2.36, .74 * k, .54 * k, 0, 0), (2.10, .79 * k, .58 * k, 0, 0)], 0, 360, 24, 'linen', T, .04, 7, lambda i: JAG[i % 12] * .5, .045)
    neckline(f, 'skin1', .23, .05, 3.55, 'linend', 'leather', .030, (3.98, 3.85, 3.72))
    sash(f, 'red', 1.17, .90, .40); headwrap(f, 'red', .72); locks(f, [(18, .40), (38, .48), (62, .46), (88, .50), (114, .46), (140, .50), (162, .42)], 'hair', .17)
    pick(f, H); c = V((-.565, 4.66, .05)); f.tube([c + V((0, .078 * math.cos(q), .078 * math.sin(q))) for q in [TAU * i / 12 for i in range(13)]], .018, 'brass', 'deco', 5)
def melee(f):
    p, plate, grip, edge = tools(f)
    grip(-.21, .21, .070, 'leather'); f.lathe(p(-.33), p(-.20), [(0, .03), (.03, .075), (.10, .085), (.13, .06)], 'iron', 'wpn', 9); f.lathe(p(.20), p(.31), [(0, .06), (.02, .10), (.09, .10), (.11, .05)], 'iron', 'wpn', 9)
    P = smooth([p(-.27, .04), p(-.23, .22), p(-.02, .285), p(.16, .25), p(.255, .08)], 2); f.tube(P, [.030, .036, .044, .050, .054, .054, .052, .048, .040], 'iron', 'wpn', 6); f.tube([p(.255, -.04), p(.25, -.17), p(.30, -.25)], [.045, .040, .030], 'iron', 'wpn', 6)
    R = []
    for i in range(13): u = i / 12; c = -.25 * u * u; w = .215 * (1 + .22 * math.sin(math.pi * u)); tip = max(0, (u - .74) / .26); R.append((.28 + 1.98 * u, c - w * .5 * (1 - tip * .9) - .02 * tip, c + w * .5 * (1 - 1.9 * tip ** 1.7) - .0, .030 * (1 - .6 * u)))
    R[-1] = (2.27, -.285, -.262, .006); edge(R, 'steel')
d_, e_ = aim((-.06, .03, -1)) if bpy else (0, 0)
HOLDS['melee'] = dict(rh=(1.22, 2.72, -1.00), d=(.34, .86, -.38), lh=(-1.16, 2.36, -.52), poles=dict(L=(-1, -.3, .7)))
HOLDS['gun'] = dict(rh=(.70, 3.86, -1.50), d=d_, e=e_, lh=(-1.05, 2.16, -.20), poles=dict(R=(1, -.8, .1)))
run('d1', 5.0, outfit, dict(DeckhandCutlass=(melee, 'melee', None), DeckhandPistol=(pistol_weapon, 'gun', None)))
