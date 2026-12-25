import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from skeleton_kit import *

# Skeleton d1 (5.0 stud): tulang blocky-faceted terbuka + kain pelaut sobek & selempang diagonal;
# RustyCutlass & OldMusket.
def build(b):
    build_skeleton(b, bone='bone', fat=0.98)
    # Kain pelaut sobek berfaset di pinggul + tambalan navy + sabuk kulit ketat mengikuti rok
    tattered_skirt(b, y_top=2.28, y_bot=1.22, mat='cloth', patch_mat='navy', part='LowerTorso')
    waist_belt(b, y=2.30, h=0.22, out=0.01, mat='leather', buckle='rust', part='LowerTorso', oval=True)
    # Selempang kain sobek menyilang bahu kiri -> pinggul kanan (tidak menutupi seluruh rusuk!)
    hd = b.td / 2 + 0.09
    pts = [(-0.52, 3.88, -hd + 0.04), (0.04, 3.30, -hd - 0.05), (0.72, 2.74, -hd + 0.02),
           (0.84, 2.72, 0.06), (0.62, 2.86, hd + 0.04), (-0.06, 3.42, hd + 0.06), (-0.54, 3.88, hd - 0.02)]
    b.tube(pts + [pts[0]], (0.045, 0.14), 'cloth', 'UpperTorso', 4)
    # Ujung selempang menjuntai di pinggul kanan
    b.box((0.62, 2.70, -hd - 0.04), (0.58, 2.20, -hd - 0.10), 0.18, 0.05, 'cloth', 'UpperTorso', up=(0, 0, -1), w2=0.12)

    # --- RustyCutlass (onehand)
    w = b.weapon('RustyCutlass', 'onehand')
    b.blade([(-.28, -.10, .10, .036), (-1.10, -.04, .16, .034), (-1.90, .06, .24, .030),
             (-2.55, .18, .34, .022), (-2.88, .32, .36, .008)], 'rust', w)
    b.rod((0, 0, .28), (0, 0, -.26), .062, 'leather', w, 6)
    b.box((0, -.04, -.28), (0, -.04, -.34), .34, .46, 'iron', w, up=(0, 1, 0), ch=.22)
    b.tube([(0, -.22, -.28), (0, -.32, -.08), (0, -.26, .20), (0, -.06, .34)], (.038, .024), 'iron', w, 4)
    b.lathe((0, 0, .26), (0, 0, .40), [(0, .06), (.05, .095), (.11, .095), (.14, .05)], 'iron', w, 6)

    # --- OldMusket (gun)
    w = b.weapon('OldMusket', 'gun', 0.72)
    b.box((0, -.18, .92), (0, -.04, .18), .14, .34, 'woodd', w, up=(0, 1, 0), w2=.11, h2=.16)
    b.box((0, -.03, .20), (0, .05, -.42), .14, .18, 'woodd', w, up=(0, 1, 0), w2=.16, h2=.20)
    b.box((0, .06, -.40), (0, .08, -2.55), .15, .16, 'woodd', w, up=(0, 1, 0), w2=.10, h2=.11)
    b.box((0, -.18, .98), (0, -.18, .91), .15, .36, 'iron', w, up=(0, 1, 0))
    b.lathe((0, .16, -.30), (0, .16, -3.35), [(0, .072), (.50, .072), (2.75, .058), (2.96, .085), (3.05, .085), (3.05, .050)], 'rust', w, 8)
    for z in (-1.20, -1.90, -2.48):
        b.box((0, .11, z + .05), (0, .11, z - .05), .17, .24, 'iron', w, up=(0, 1, 0))
    b.box((.10, .10, -.20), (.10, .10, -.64), .05, .14, 'iron', w, up=(0, 1, 0))
    b.box((.12, .22, -.28), (.12, .24, -.44), .05, .12, 'rust', w, up=(0, 1, 0))
    b.tube([(0, -.04, -.08), (0, -.17, -.18), (0, -.17, -.38), (0, -.04, -.48)], .022, 'iron', w, 4)

run('d1', 5.0, build)
