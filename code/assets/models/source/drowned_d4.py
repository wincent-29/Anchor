import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drowned_kit import *

# Tide Warden (d4, miniboss 8 stud): blocky R15 gagah; mantel laksamana A-line terbuka berkerah tinggi,
# bahu cangkang berduri tajam (gaya Arcane Odyssey), mahkota karang berfaset, jenggot rumput laut,
# tiang kapal patah berlentera menyala (UpperTorso_Glow), SawfishGreatsword (pilihan user).
def coral_branch(b, pos, d, L, r, mat, depth=2, part='Head'):
    p, d = V(pos), V(d).normalized()
    side = d.cross(V((0, 0, 1)) if abs(d.z) < 0.8 else V((1, 0, 0))).normalized()
    q = p + d * L
    b.lathe(p - d * 0.04, q, [(0, r), (L * 0.65, r * 0.78), (L + 0.04, r * 0.36)], mat, part, 6)
    if depth > 1:
        coral_branch(b, p + d * L * 0.58, d + side * 0.58, L * 0.62, r * 0.66, mat, depth - 1, part)
        coral_branch(b, p + d * L * 0.72, d - side * 0.54, L * 0.58, r * 0.62, mat, depth - 1, part)

def shell_shoulder(b, side):
    # Pelindung bahu cangkang berduri tajam berfaset (gaya shoulder armor Arcane Odyssey, bukan tempurung bulat!)
    sx = 1 if side == 'Right' else -1
    X = sx * b.shx; h = b.lw / 2 + 0.07; part = side + 'UpperArm'
    G = [[V((X + sx * (xo - 0.04 * t * t * (1 if xo > 0 else 0)), y - 0.05 * t * t, h * zs * t)) for t in (-1, -0.5, 0, 0.5, 1)]
         for xo, y, zs in ((-0.34, 4.12, 0.90), (0.14, 4.18, 1.08), (h + 0.20, 3.96, 1.12), (h + 0.24, 3.60, 1.06), (h + 0.14, 3.30, 0.94))]
    b.sheet(G, 'shell', part, solid=0.075, smooth_angle=26)
    # 4 duri cangkang tajam mencuat ke atas-luar
    for dz, dy, L, r in ((-0.30, 0.02, 0.42, 0.085), (0.0, 0.08, 0.56, 0.105), (0.30, 0.02, 0.42, 0.085), (0.0, -0.26, 0.38, 0.085)):
        p = V((X + sx * (h + 0.20), 3.90 + dy, dz))
        u = V((sx * 0.85, 0.50, dz * 0.6)).normalized()
        b.lathe(p - u * 0.05, p + u * L, [(0, r), (L * 0.6, r * 0.55), (L + 0.05, 0.014)], 'corall', part, 5)

def outfit(b):
    build_body(b, 'skin', ear_fins=True, arm_fins=True)
    hw, hd = b.tw / 2, b.td / 2
    open_coat(b, 'coat', collar_h=0.42, hem_y=0.78, flare=0.28)
    for side in ('Right', 'Left'):
        shell_shoulder(b, side)
    # Sabuk kulit lebar + gesper kuningan kotak tajam
    hb, db = hw + 0.125, hd + 0.125; k = 0.07
    ring = [(-hb + k, -db), (hb - k, -db), (hb, -db + k), (hb, db - k), (hb - k, db), (-hb + k, db), (-hb, db - k), (-hb, -db + k)]
    b.rings([[(x, 2.10, z) for x, z in ring], [(x, 2.38, z) for x, z in ring]], 'woodd', 'LowerTorso', smooth_angle=25)
    b.box((-0.18, 2.24, -db - 0.05), (0.18, 2.24, -db - 0.05), 0.34, 0.08, 'brass', 'LowerTorso', up=(0, 0, -1))
    b.box((-0.09, 2.24, -db - 0.095), (0.09, 2.24, -db - 0.095), 0.18, 0.05, 'woodd', 'LowerTorso', up=(0, 0, -1))
    # Kain layar sobek menggantung di tengah depan
    G_tab = [[V((mix(-0.42, 0.42, i / 4), y + ((0.0, 0.16, 0.04, 0.20, 0.02)[i] if j == 2 else 0), -hd - 0.10 - 0.06 * j)) for i in range(5)] for j, y in enumerate((2.16, 1.56, 0.96))]
    b.sheet(G_tab, 'sail', 'LowerTorso', solid=0.045, smooth_angle=24)

    # Tiang kapal patah + palang + layar tergulung + lentera menyala (UpperTorso_Glow) di punggung
    c0, c1 = V((-0.56, 2.66, hd + 0.34)), V((-0.96, 6.20, hd + 0.24))
    w = (c1 - c0).normalized(); L = (c1 - c0).length
    b.lathe(c0, c1, [(0, .15), (.06, .19), (L * .5, .17), (L, .14)], 'wood', 'UpperTorso', 8)
    for q in (.12, .62): v = c0 + w * L * q; b.lathe(v - w * .07, v + w * .07, [(0, .19), (.03, .22), (.11, .22), (.14, .19)], 'iron', 'UpperTorso', 8)
    # Tali pengikat tiang ke badan
    diagonal_strap(b, 'rope', out=0.13, w=0.14, dir_sign=-1)
    # Palang atas + lentera di ujung kiri atas
    y0 = c0 + w * L * 0.88
    a_, b_ = y0 + V((1.55, 0.22, 0.26)), y0 + V((-0.95, 0.04, -0.78))
    b.rod(a_, b_, 0.085, 'woodd', 'UpperTorso', 8, 0.065)
    # Layar tergulung di sisi kanan palang
    u = (b_ - a_).normalized()
    b.rod(a_ + u * 0.12 - V((0, 0.16, 0)), a_ + u * 1.45 - V((0, 0.16, 0)), 0.14, 'sail', 'UpperTorso', 7, 0.12)
    # Lentera menyala (UpperTorso_Glow) menggantung lurus dari ujung b_
    o = b_ - V((0, 0.30, 0))
    b.rod(b_, o, 0.035, 'iron', 'UpperTorso', 5)
    b.lathe(o, o - V((0, 0.24, 0)), [(0, 0.05), (0.08, 0.22), (0.20, 0.26), (0.24, 0.20)], 'brass', 'UpperTorso', 8)
    b.lathe(o - V((0, 0.22, 0)), o - V((0, 0.64, 0)), [(0, 0.14), (0.12, 0.18), (0.32, 0.18), (0.42, 0.14)], 'glow', 'UpperTorso', 8)
    b.lathe(o - V((0, 0.62, 0)), o - V((0, 0.74, 0)), [(0, 0.22), (0.04, 0.26), (0.12, 0.16)], 'brass', 'UpperTorso', 8)

    # Kepala: mahkota karang berfaset di gelang kuningan + rambut & jenggot rumput laut
    kelp_hair(b, back_len=0.66, bangs=False, has_cap=True)
    kelp_beard(b, length=0.88)
    R_cr = HR + 0.065
    b.rings([[V((-R_cr * math.sin(TAU * i / 18), y, -R_cr * math.cos(TAU * i / 18))) for i in range(18)] for y in (5.04, 5.18)], 'brass', 'Head', smooth_angle=25)
    for deg, Lc, r, m in ((0, 0.34, 0.08, 'corall'), (-35, 0.44, 0.095, 'coral'), (35, 0.44, 0.095, 'coral'), (-75, 0.48, 0.10, 'coral'), (75, 0.48, 0.10, 'coral'), (-130, 0.36, 0.085, 'corall'), (130, 0.36, 0.085, 'corall'), (180, 0.32, 0.08, 'coral')):
        a = math.radians(deg)
        ux, uz = -math.sin(a), -math.cos(a)
        coral_branch(b, (ux * (HR + 0.04), 5.16, uz * (HR + 0.04)), (ux * 0.32, 1.0, uz * 0.32), Lc, r, m, depth=2, part='Head')

def melee(b):
    # SawfishGreatsword (pilihan user): pedang moncong hiu gergaji + pelindung capit kepiting + alur biru menyala
    p, coil, plate2d, d, e, s, W = weapon_tools(b)
    b.lathe(p(-1.40), p(-1.10), [(0, .07), (.04, .16), (.14, .21), (.24, .18), (.30, .15)], 'brass', W, 8)
    b.rod(p(-1.14), p(.50), .112, 'woodd', W, 6)
    coil(-1.08, .38, .155, 8)
    b.lathe(p(.36), p(.70), [(0, .17), (.06, .22), (.22, .20), (.30, .24), (.34, .20)], 'brass', W, 8)
    # Bilah moncong tulang pipih
    rows = [(.60, .23, .115), (.95, .265, .12), (2.5, .21, .095), (4.2, .16, .072), (4.60, .125, .058), (4.80, .04, .028)]
    b.rings([[p(a, q * u, h * v) for u, v in ((-1, .25), (-.45, 1), (.45, 1), (1, .25), (1, -.25), (.45, -1), (-.45, -1), (-1, -.25))] for a, q, h in rows], 'barn', W, smooth_angle=25)
    # 10 pasang gigi gergaji tajam
    for i in range(10):
        for c in (-1, 1):
            a = 1.06 + i * .375 + (.07 if c > 0 else 0)
            q = mix(.265, .16, (a - .95) / 3.25); h_t = .33 - .015 * i
            R = lambda a_, b_, u_, t_: [p(a_ - u_, c * b_, 0), p(a_, c * b_, t_), p(a_ + u_, c * b_, 0), p(a_, c * b_, -t_)]
            b.rings([R(a, q - .05, .08, .052), R(a + .025, q + h_t * .45, .052, .034), R(a + .085, q + h_t, .008, .006)], 'tooth', W, smooth_angle=25)
    # Alur kabut menyala (Wpn_SawfishGreatsword_Glow) di kedua sisi bilah
    for c in (-1, 1):
        for a0, a1 in ((1.08, 1.80), (1.90, 2.52), (2.62, 3.20), (3.30, 3.84)):
            m_ = (a0 + a1) / 2; z_ = mix(.125, .078, (m_ - .95) / 3.25) + .022
            b.plate([p(a0, 0, c * z_), p(m_, -.032, c * z_), p(a1, 0, c * z_), p(m_, .032, c * z_)], .022, 'glow', W)
    # Pelindung capit kepiting kiri & kanan
    for c in (-1, 1):
        b.tube(smooth([p(.52, c * .10), p(.50, c * .36), p(.66, c * .66), p(.94, c * .84), p(1.26, c * .72)], 2), [.11, .12, .14, .15, .13, .10, .07, .04, .015], 'shell', W, 6)
        b.tube(smooth([p(.66, c * .58), p(.90, c * .56), p(1.12, c * .66)], 2), [.08, .07, .05, .03, .012], 'corall', W, 5)

HOLDS['melee'] = dict(rh=(.78, 2.72, -1.24), d=(.84, -.24, -.24), e=(-.24, -.86, 0), poles=dict(R=(1, -.2, .7), L=(-1, -.2, .4)))
run('d4', 8.0, outfit, dict(SawfishGreatsword=(melee, 'melee', -.76)))
