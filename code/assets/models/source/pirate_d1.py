import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pirate_kit import *

# Deckhand (d1): kelasi perampok lincah; badan R15 blocky bersih, kemeja terbuka + rompi gelap di tekstur UV,
# bandana merah miring, rambut stylized berponi, selempang pinggang merah berekor tajam, cuff sepatu rendah.
def outfit(b):
    build_body(b, 'skin1')
    shirt_collar(b, 'linen')
    belt_block(b, 2.25, 0.26, 0.055, 'red', 'LowerTorso')
    sash_tails(b, 'red', y=2.24, side=-1)
    for side in ('Right', 'Left'):
        limb_cuff(b, side, True, 0.36, 0.50, 0.048, 'leather')
    stylized_hair(b, 'hair', back_len=0.45, bangs=True, sideburns=True, y_top=4.96, has_cap=False)
    bandana(b, 'red', tilt_deg=6, side=1)
    # Anting kuningan tipis di sisi kiri kepala
    b.tube([(-HR - 0.04, 4.50 + 0.075 * math.cos(q), 0.02 + 0.075 * math.sin(q)) for q in [TAU * i / 12 for i in range(13)]], 0.020, 'brass', 'Head', 5)

def melee(b):
    p, grip, edge, W = weapon_tools(b)
    grip(-.21, .21, .068, 'leather')
    b.lathe(p(-.33), p(-.20), [(0, .03), (.03, .074), (.10, .084), (.13, .06)], 'iron', W, 9)
    b.lathe(p(.20), p(.31), [(0, .06), (.02, .10), (.09, .10), (.11, .05)], 'iron', W, 9)
    P = smooth([p(-.27, .04), p(-.23, .22), p(-.02, .285), p(.16, .25), p(.255, .08)], 2)
    b.tube(P, [.028, .034, .042, .048, .050, .048, .044, .040, .034], 'iron', W, 6)
    b.tube([p(.255, -.04), p(.25, -.17), p(.30, -.25)], [.042, .038, .028], 'iron', W, 6)
    R = []
    for i in range(13):
        u = i / 12; c = -.25 * u * u; w = .215 * (1 + .22 * math.sin(math.pi * u)); tip = max(0, (u - .74) / .26)
        R.append((.28 + 1.98 * u, c - w * .5 * (1 - tip * .9) - .02 * tip, c + w * .5 * (1 - 1.9 * tip ** 1.7), .028 * (1 - .6 * u)))
    R[-1] = (2.27, -.285, -.262, .006)
    edge(R, 'steel')

d_, e_ = aim((-.06, .03, -1)) if bpy else (0, 0)
HOLDS['melee'] = dict(rh=(1.46, 2.58, -.82), d=(.28, .86, -.42), lh=(-1.46, 2.18, -.10), poles=dict(R=(.8, -.2, .9), L=(-.3, -.2, 1)))
HOLDS['gun'] = dict(rh=(1.10, 3.55, -1.25), d=d_, e=e_, lh=(-1.46, 2.18, -.10), poles=dict(R=(1, -.6, .2), L=(-.3, -.2, 1)))
run('d1', 5.0, outfit, dict(DeckhandCutlass=(melee, 'melee', None), DeckhandPistol=(pistol_weapon, 'gun', None)))
