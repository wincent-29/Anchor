import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pirate_kit import *
# Deckhand (d1): kelasi perampok; ikat kepala, kemeja lengan pendek, rompi gelap, selempang merah, bot rendah. Senjata: DeckhandCutlass, DeckhandPistol.
def outfit(f, t):
    J = body(f, t, 'skin1', 'pants', 'hair', torso='linen', puff=.02); k = f.fat
    for n in 'RL':
        shin(f, J, n, 'skin1', .355); boot(f, J, n, 'leatherd', .66, 'leather'); sleeve(f, J, n, 0, 3.42, 'linen', .05); cyl(f, J[n][0].x, [(3.40, .36), (3.41, .447), (3.51, .447), (3.52, .36)], 'linend', n + 'arm')
        cyl(f, J[n][0].x, [(2.42, .30), (2.43, .372), (2.58, .372), (2.59, .30)], 'leatherd', n + 'arm'); cyl(f, J[n + 'k'][0].x, [(1.13, .37), (1.14, .447), (1.25, .447), (1.26, .37)], 'pantsd', n + 'leg')
    YS = [4.20, 4.12, 4.0, 3.85, 3.7]; sheet(f, [[tp(f, 270 + g * w, y, .022) for g in (-1, -.5, 0, .5, 1)] for y, w in zip(YS, (17, 15, 11, 6.5, 1.5))], 'skin1', U, .045); [f.tube([tp(f, 270 + g * w, y, .045) for y, w in zip(YS, (17, 15, 11, 6.5, 1.5))], .030, 'linend', U, 7) for g in (-1, 1)]
    shell(f, [4.24, 4.18, 4.08, 3.9, 3.6, 3.2, 2.9, 2.62], 296, 604, .05, 'pantsd', U, 22, .06, trim='leatherl'); [button(f, a, y, .038, 'brass', .085) for a in (300, 240) for y in (3.45, 3.2, 2.95)]
    shell(f, [2.6, 2.4, 2.15], 0, 360, .05, 'linen', T, 24, .05, .05, .02, 6); ring(f, 2.50, .15, .13, 'red', T, .02); ring(f, 2.63, .15, .145, 'red', T, -.02)
    c = tp(f, 247, 2.55, .17); orb(f, c, .12, 'red', T); [ribbon(f, smooth([c + V((dx * q, -l * q, -.03)) for q in (0, .35, .7, 1)], 2), (0, 0, 1), [.06, .10, .12, .13, .135, .13, .07], .04, 'red', T) for dx, l in ((-.14, .80), (.10, .62))]
    dome(f, 'red', L=.62); [lock(f, a, 5.02, l, .10, 'hair') for a, l in ((20, .34), (48, .42), (76, .46), (104, .46), (132, .42), (160, .34))]
    f.tube([(-HR - .03, 4.70 + .075 * math.cos(q), .02 + .075 * math.sin(q)) for q in [TAU * i / 14 for i in range(15)]], .022, 'brass', H, 5)
def melee(f):
    p, plate, grip, edge = tools(f)
    grip(-.21, .21, .070, 'leather'); f.lathe(p(-.33), p(-.20), [(0, .03), (.03, .075), (.10, .085), (.13, .06)], 'iron', 'wpn', 9); f.lathe(p(.20), p(.31), [(0, .06), (.02, .10), (.09, .10), (.11, .05)], 'iron', 'wpn', 9)
    P = smooth([p(-.27, .04), p(-.23, .22), p(-.02, .285), p(.16, .25), p(.255, .08)], 2); f.tube(P, [.030, .036, .044, .050, .054, .054, .052, .048, .040], 'iron', 'wpn', 6); f.tube([p(.255, -.04), p(.25, -.17), p(.30, -.25)], [.045, .040, .030], 'iron', 'wpn', 6)
    R = []
    for i in range(13): u = i / 12; c = -.25 * u * u; w = .215 * (1 + .22 * math.sin(math.pi * u)); tip = max(0, (u - .74) / .26); R.append((.28 + 1.98 * u, c - w * .5 * (1 - tip * .9) - .02 * tip, c + w * .5 * (1 - 1.9 * tip ** 1.7) - .0, .030 * (1 - .6 * u)))
    R[-1] = (2.27, -.285, -.262, .006); edge(R, 'steel')
d_, e_ = aim((-.06, .03, -1)) if bpy else (0, 0)
HOLDS['melee'] = dict(rh=(1.22, 2.72, -1.00), d=(.34, .86, -.38), lh=(-1.20, 2.09, -.16), poles=dict(L=(-.1, -.2, 1)))
HOLDS['gun'] = dict(rh=(.70, 3.86, -1.50), d=d_, e=e_, lh=(-1.20, 2.09, -.16), poles=dict(R=(1, -.8, .1), L=(-.1, -.2, 1)))
run('d1', 5.0, outfit, dict(DeckhandCutlass=(melee, 'melee', None), DeckhandPistol=(pistol_weapon, 'gun', None)))
