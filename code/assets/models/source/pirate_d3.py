import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pirate_kit import *

# Corsair (d3): pendekar pedang ramping & elegan ala Arcane Odyssey (TANPA pauldron zirah!);
# mantel duelist terbuka depan berkerah tinggi + lapel tajam, jubah pendek asimetris di bahu kiri saja,
# masker kain merah, topi cavalier miring berbulu tajam, rapier + belati penangkis.
def outfit(b):
    build_body(b, 'skin3')
    open_coat(b, 'redd', 'red', collar_h=0.34, hem_y=1.18, flare=0.22, lapel_trim='gold', use_coat_uv=True)
    half_cape(b, 'red', trim='gold')
    belt_block(b, 2.24, 0.22, 0.115, 'leatherd', 'LowerTorso', buckle_mat='gold')
    diagonal_strap(b, 'leatherl', out=0.115, w=0.14, dir_sign=1)
    for side in ('Right', 'Left'):
        limb_cuff(b, side, False, 2.38, 2.66, 0.050, 'black', trim='gold')
        limb_cuff(b, side, True, 0.88, 1.04, 0.034, 'black', trim='leatherl')
    # Sarung pedang (scabbard) miring di pinggul kiri
    a_, b_ = V((-b.tw / 2 - 0.16, 2.20, 0.08)), V((-b.tw / 2 - 0.36, 0.92, 0.88))
    L = (b_ - a_).length
    b.lathe(a_, b_, [(0, .065), (.12, .072), (.14, .058), (L - .16, .045), (L - .14, .058), (L, .025)], 'leatherd', 'LowerTorso', 8)
    face_mask(b, 'red')
    stylized_hair(b, 'hair', back_len=0.60, bangs=True, sideburns=True, y_top=5.02, has_cap=True, back_out=0.068)
    M_hat, _ = pirate_hat(b, 'felt', 'gold', 'red', brim_r=0.70, style='cavalier', tilt_z=-8, tilt_x=5, y=5.06)
    feather_sharp(b, M_hat, (0.58, 5.26, -0.06), (-0.18, 0, 1), 1.48, 'redl', w=0.21)
    b.orb(M_hat @ V((0.60, 5.28, -0.08)), 0.09, 'gold', 'Head', 8)

def rapier(b):
    p, grip, edge, W = weapon_tools(b)
    b.lathe(p(-.44), p(-.24), [(0, .025), (.03, .068), (.09, .086), (.15, .068), (.20, .044)], 'gold', W, 10)
    grip(-.25, .20, .056, 'black', .08)
    b.lathe(p(.17), p(.44), [(0, .245), (.015, .275), (.06, .270), (.14, .215), (.21, .125), (.27, .048)], 'steel', W, 14)
    b.lathe(p(.155), p(.19), [(0, .098), (.035, .098)], 'gold', W, 10)
    b.tube([p(.20, -.50), p(.20, .50)], .028, 'gold', W, 7)
    for q in (-.51, .51): b.orb(p(.20, q), .055, 'gold', W, 8)
    b.tube(smooth([p(-.36, .05), p(-.26, .23), p(-.02, .31), p(.14, .29), p(.20, .21)], 2), .026, 'gold', W, 6)
    b.rings([[p(a, w), p(a, w * .25, t), p(a, -w * .25, t), p(a, -w), p(a, -w * .25, -t), p(a, w * .25, -t)] for a, w, t in ((.38, .054, .025), (1.6, .042, .020), (2.85, .028, .013), (3.10, .004, .003))], 'steel', W, smooth_angle=25)

def dagger(b):
    p, grip, edge, W = weapon_tools(b)
    b.lathe(p(-.35), p(-.20), [(0, .025), (.03, .058), (.08, .070), (.15, .044)], 'gold', W, 9)
    grip(-.21, .19, .052, 'black', .08)
    b.tube(smooth([p(.36, -.34), p(.26, -.25), p(.215, 0), p(.26, .25), p(.36, .34)], 2), [.020, .030, .034, .040, .044, .040, .034, .030, .020], 'gold', W, 7)
    b.rings([[p(a, w), p(a, 0, t), p(a, -w), p(a, 0, -t)] for a, w, t in ((.22, .070, .028), (.8, .056, .022), (1.12, .038, .015), (1.32, .004, .003))], 'steel', W, smooth_angle=25)

dR, eR = aim((-.06, .03, -1)) if bpy else (0, 0)
dL, eL = aim((-.14, .06, -1)) if bpy else (0, 0)
HOLDS['melee'] = dict(rh=(1.44, 2.58, -.88), d=(.52, -.42, -.74), lh=(-1.32, 2.86, -.96), ld=(.14, .88, -.46), poles=dict(R=(.8, -.2, .9), L=(-1, -.3, .6)))
HOLDS['gun'] = dict(rh=(1.05, 3.55, -1.25), d=dR, e=eR, lh=(-1.12, 2.98, -1.16), ld=dL, le=eL, poles=dict(R=(1, -.6, .2), L=(-1, -.5, .5)))
run('d3', 6.5, outfit, dict(CorsairRapier=(rapier, 'melee', None, dagger), CorsairPistols=(pistol_weapon, 'gun', None, pistol_weapon)))
