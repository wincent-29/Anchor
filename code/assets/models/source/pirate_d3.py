import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pirate_kit import *
# Corsair (d3): pendekar pedang; topi lebar berbulu, kain wajah, jaket merah tua bergaris, pelindung bahu berlapis di kedua sisi, jubah. Senjata: CorsairRapier (+ belati kiri), CorsairPistols (sepasang).
def outfit(f, t):
    J = body(f, t, 'skin3', 'linen', 'hair', torso='black', arm='pantsd', fore='pantsd', hand='black', puff=.06, mouth=False); k = f.fat
    for n in 'RL': shin(f, J, n, 'black', .33); boot(f, J, n, 'black', 1.16, 'leatherl', straps=(.62,)); cuff(f, J, n, 2.34, 2.98, .32, .43, 'black', 'leatherl'); pauldron(f, J, n, 'redd', 'leatherl', 3, .42)
    for i, y in enumerate((2.80, 3.02, 3.24, 3.46, 3.68, 3.90)): ring(f, y, .205, .035, 'pantsd', U, .03 * (-1) ** i, .035)
    shell(f, [4.25, 4.18, 4.08, 3.9, 3.6, 3.2, 2.9, 2.62], 304, 596, .085, 'redd', U, 24, .07, trim='leatherl'); shell(f, [2.60, 2.4, 2.1, 1.7, 1.30], 306, 594, .085, 'redd', T, 24, .07, .10, .02, 4, trim='leatherl')
    for a, x in ((306, 1), (234, -1)): [button(f, a + x * 5, y, .045, 'brass', .12) for y in (3.80, 3.50, 3.20, 2.90)]
    ring(f, 2.52, .22, .16, 'leatherd', T); buckle(f, 2.52, .32, .28, 'brass', .16); strap(f, [(309, 3.98), (289, 3.68), (268, 3.30), (246, 2.92), (232, 2.72)], .20, 'leatherl', .15)
    cape(f, 4.24, 1.10, .92, 1.42, .52, .98, 'red', 'redd', 'leatherl'); [button(f, a, 4.02, .10, 'brass', .13, U, .07) for a in (312, 228)]
    f.rings([[((HR + o) * math.cos(q), y + dy * max(0, -math.sin(q)), (HR + o) * math.sin(q)) for q in [TAU * i / 26 for i in range(26)]] for y, o, dy in sm([(4.70, -.02, .02), (4.72, .04, .02), (4.60, .055, 0), (4.42, .045, -.02), (4.26, -.01, -.06), (4.24, -.10, -.06)], 3)], 'red', H)
    c = V((0, 4.62, HR + .06)); orb(f, c, .10, 'red', H); [ribbon(f, smooth([c + V((dx * q, -l * q, .05)) for q in (0, .35, .7, 1)], 2), (0, 0, 1), [.05, .08, .10, .105, .105, .10, .05], .035, 'red', H) for dx, l in ((-.16, .46), (.16, .38))]
    [lock(f, a, 5.06, l, .105, 'hair') for a, l in ((16, .46), (42, .56), (68, .60), (112, .60), (138, .56), (164, .46))]; hat(f, 'felt', 'leatherl', .66, 0, .60, .44, 5.24, 'red'); plume(f, (.60, 5.42, -.10), (-.20, 0, 1), 1.55, 'redl', .19); orb(f, (.62, 5.44, -.12), .10, 'brass', H)
    a_, b_ = tp(f, 184, 2.42, .22), V((-1.12, 1.05, .80)); l = (b_ - a_).length; f.lathe(a_, b_, [(0, .07), (.12, .075), (.13, .060), (l - .16, .048), (l - .15, .060), (l, .03)], 'leatherd', T, 10)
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
