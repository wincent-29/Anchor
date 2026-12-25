import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pirate_kit import *
# Corsair (d3): pendekar pedang ramping; topi lebar berbulu, kain wajah, jubah bahu kiri, bot tinggi (sketsa disetujui user). Senjata: CorsairRapier (+ belati kiri), CorsairPistols (sepasang).
def outfit(f, t):
    J = body(f, t, 'skin3', 'pantsd', 'hair', mask=True); k = f.fat
    for n in 'RL':
        shin(f, J, n, 'pantsd', 1.05, -.08, .10); boot(f, J, n, 'leatherd', 1.12, 1.62); X = J[n][0].x
        sleeve(f, J, n, 'linen', 'up', 1.46, -.19, 1.04, .022); sleeve(f, J, n, 'linen', 'fore', 1.36, -.06, .44, .014, 2); cuffed(f, J, n, 'leatherd', 2.42, 2.86, .215 * k, .345 * k, 'leatherl')
    f.loft([(4.20, 0, .06, .56 * k, .34 * k), (4.10, 0, .055, .82 * k, .42 * k), (3.95, 0, .05, .93 * k, .49 * k), (3.7, 0, .02, .905 * k, .545 * k), (3.3, 0, 0, .75 * k, .505 * k), (2.95, 0, 0, .62 * k, .465 * k), (2.60, 0, 0, .59 * k, .455 * k)], 'redd', U, 22)
    drape(f, [(2.56, .60 * k, .465 * k, 0, 0), (2.2, .73 * k, .55 * k, 0, 1), (1.62, .84 * k, .64 * k, 0, 3)], 293, 607, 24, 'redd', T, .045, 5, lambda i: JAG[i % 12] * .35, .055)
    pick(f, U); line(f, U, [(0, 4.10 - .19 * i) for i in range(8)], .022, 'leatherl', .008)
    for y in (3.95, 3.68, 3.41, 3.14, 2.87):
        for x in (-.13, .13): h = on(f, U, x, y, 0); pick(f, U); f.lathe(h + V((0, 0, .02)), h - V((0, 0, .045)), [(0, .045), (.04, .042), (.065, .015)], 'brass', 'deco', 8)
        pick(f, U); line(f, U, [(-.12, y), (0, y - .012), (.12, y)], .013, 'leatherl', .006, 4)
    beltloop(f, 'leatherd', 2.53, .18, .655 * k, .505 * k); buckle(f, (0, 2.53, -.525 * k), .26, .24, 'brass')
    strap(f, [(222, 4.02), (243, 3.72), (268, 3.36), (292, 3.02), (314, 2.72)], .17, 'leatherl', .055, 7); strap(f, [(136, 4.00), (108, 3.62), (78, 3.2), (48, 2.76)], .17, 'leatherl', .055, 7)
    # jubah: menutup bahu kiri & punggung, bagian badan
    pick(f, U); G = drape(f, [(4.36, .46, .42, .06, 10), (4.27, .92, .56, .08, 6), (4.10, 1.30, .66, .09, 2), (3.80, 1.47, .73, .11, 0), (3.2, 1.55, .80, .15, 0), (2.4, 1.60, .91, .21, 0), (1.50, 1.66, 1.04, .28, 0)], 60, 214, 26, 'red', 'deco', .085, 5, lambda i: JAG[i % 12] * .95)
    for e in (0, -1): pick(f, U); f.tube([r[e] for r in G[:-1]] + [mix(G[-2][e], G[-1][e], .9)], [.035] * 6 + [.02], 'red', 'deco', 5)
    h = f.polar(U, 226, 4.02); c, n_ = h[0] + h[1] * .10, h[1]; pick(f, U); f.lathe(c - n_ * .06, c + n_ * .07, [(0, .11), (.05, .125), (.09, .10), (.13, .03)], 'brass', 'deco', 12); e_ = G[2][-1]; f.tube(smooth([c, (c + e_) / 2 + V((0, -.09, -.05)), e_], 3), .020, 'leatherl', 'deco', 5)   # bros penahan jubah
    # kain wajah berlipat, simpul di belakang
    f.rings([[((a + .013 * math.sin(6 * q + y * 14)) * sgn(math.cos(q), .84), y + yo * max(0, -math.sin(q)) + .02 * math.sin(3 * q), cz + (b + .013 * math.sin(6 * q + y * 14)) * sgn(math.sin(q), .84)) for q in [TAU * i / 26 for i in range(26)]] for y, a, b, cz, yo in ((4.80, .47, .51, -.02, .0), (4.81, .515, .575, -.02, .0), (4.68, .525, .60, -.035, .0), (4.52, .50, .575, -.07, .0), (4.34, .47, .52, -.11, -.02), (4.22, .43, .46, -.12, -.07), (4.24, .36, .40, -.12, -.05))], 'red', H)
    f.tube([(0, 4.80, -.60), (0, 4.74, -.655), (0, 4.68, -.64)], [.03, .055, .02], 'red', H, 6)
    pick(f, H); c = V((.05, 4.68, .59)); f.orb_(c, .085, 'red', H); [(pick(f, H), tail(f, c + V((dx, 0, 0)), l, .16, 'red', V((dx, 0, 1)).normalized(), .05, s)) for dx, l, s in ((-.07, .55, 1), (.09, .42, 3))]
    locks(f, [(22, .50), (42, .66), (60, .78), (120, .78), (138, .66), (158, .50)], 'hair', .19, 5.0, .05); hat(f, 'felt', 'leatherl', .72, 0, .60, .46)
    plume(f, (.56, 5.32, -.12), (-.18, 0, 1), 1.60, 'redl', .30); f.lathe((.55, 5.34, -.16), (.66, 5.36, -.16), [(0, .10), (.06, .11), (.09, .08), (.11, .03)], 'brass', H, 10)
    a_, b_ = V((-.66 * k, 2.46, -.05)), V((-.95, 1.02, .85)); l = (b_ - a_).length; f.lathe(a_, b_, [(0, .07), (.10, .07), (.11, .055), (l - .16, .042), (l - .15, .055), (l, .03)], 'leatherd', T, 8)
def rapier(f):
    p, plate, grip, edge = tools(f); W = 'wpn'
    f.lathe(p(-.44), p(-.24), [(0, .025), (.03, .07), (.09, .088), (.15, .07), (.20, .045)], 'brass', W, 10); grip(-.25, .20, .058, 'black', .08); f.lathe(p(.17), p(.44), [(0, .255), (.015, .285), (.06, .280), (.14, .225), (.21, .13), (.27, .05)], 'steel', W, 16); f.lathe(p(.155), p(.19), [(0, .10), (.035, .10)], 'brass', W, 10)
    f.tube([p(.20, -.52), p(.20, .52)], .030, 'brass', W, 7); [f.orb_(p(.20, b), .058, 'brass', W) for b in (-.53, .53)]; f.tube(smooth([p(-.36, .05), p(-.26, .23), p(-.02, .32), p(.14, .30), p(.20, .22)], 2), .028, 'brass', W, 6)
    f.rings([[p(a, w), p(a, w * .25, t), p(a, -w * .25, t), p(a, -w), p(a, -w * .25, -t), p(a, w * .25, -t)] for a, w, t in ((.38, .056, .026), (1.6, .044, .021), (2.85, .030, .014), (3.10, .004, .003))], 'steel', W)
def dagger(f):
    p, plate, grip, edge = tools(f); W = 'wpn'
    f.lathe(p(-.35), p(-.20), [(0, .025), (.03, .06), (.08, .072), (.15, .045)], 'brass', W, 9); grip(-.21, .19, .054, 'black', .08); f.tube(smooth([p(.36, -.36), p(.26, -.26), p(.215, 0), p(.26, .26), p(.36, .36)], 2), [.022, .032, .036, .042, .046, .042, .036, .032, .022], 'brass', W, 7)
    f.rings([[p(a, w), p(a, 0, t), p(a, -w), p(a, 0, -t)] for a, w, t in ((.22, .072, .030), (.8, .058, .024), (1.12, .040, .016), (1.32, .004, .003))], 'steel', W)
dR, eR = aim((-.06, .03, -1)) if bpy else (0, 0); dL, eL = aim((-.14, .06, -1)) if bpy else (0, 0)
HOLDS['melee'] = dict(rh=(1.18, 2.72, -1.05), d=(.60, -.46, -.62), lh=(-1.02, 3.14, -1.08), ld=(.10, .90, -.42), poles=dict(L=(-1, -.3, .5)))
HOLDS['gun'] = dict(rh=(.68, 3.88, -1.50), d=dR, e=eR, lh=(-.86, 3.16, -1.30), ld=dL, le=eL, poles=dict(R=(1, -.8, .1), L=(-1, -.6, .5)))
run('d3', 6.5, outfit, dict(CorsairRapier=(rapier, 'melee', None, dagger), CorsairPistols=(pistol_weapon, 'gun', None, pistol_weapon)))
