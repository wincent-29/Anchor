import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from skeleton_kit import *

# Armored Skeleton d2 (5.5 stud): helm lebar berfaset + pelat dada baja UV 2D + pelindung bahu & lengan kiri
# (tangan kanan tulang telanjang) + kain pelaut sobek; IronHalberd & SteelMusket.
def build(b):
    build_skeleton(b, bone='bone', fat=1.02, ribs=False, sternum=False)
    rects = outfit_rects('d2')
    # Pelat dada baja blocky-faceted dengan UV 2D paku keling & tali samping + tulang bahu penghubung ke lengan!
    b.r15_brick(0, 2.52, 3.94, b.tw * 0.94, b.td * 1.02, 'UpperTorso',
                dict(front=rects['chest'], back=rects['back'], side=rects['chest']), (2.52, 3.94), mat='steel', bevel=0.08)
    for sx in (-1, 1):
        b.box((sx * (b.tw * 0.42), 3.82, 0), (sx * (b.shx - 0.02), 3.82, 0), 0.16, 0.16, 'bone', 'UpperTorso', up=(0, 1, 0))
    # Kerah besi & pinggiran bawah zirah
    b.lathe((0, 3.90, 0), (0, 4.08, 0), [(0, 0.44), (0.14, 0.40), (0.18, 0.34)], 'iron', 'UpperTorso', 10)
    # Pelindung bahu kiri (menempel rapat di bahu tulang) + bracer kiri baja
    X = -b.shx
    G_p = [
        [V((X + 0.28, 3.96, -0.32)), V((X + 0.28, 4.00, 0.0)), V((X + 0.28, 3.96, 0.32))],
        [V((X - 0.08, 4.04, -0.40)), V((X - 0.12, 4.08, 0.0)), V((X - 0.08, 4.04, 0.40))],
        [V((X - 0.34, 3.76, -0.38)), V((X - 0.40, 3.76, 0.0)), V((X - 0.34, 3.76, 0.38))],
        [V((X - 0.36, 3.44, -0.32)), V((X - 0.42, 3.42, 0.0)), V((X - 0.36, 3.44, 0.32))],
    ]
    b.sheet(G_p, 'steel', 'LeftUpperArm', solid=0.07)
    b.box((X - 0.36, 3.42, -0.32), (X - 0.36, 3.42, 0.32), 0.10, 0.09, 'iron', 'LeftUpperArm', up=(1, 0, 0))
    b.r15_brick(X, 2.48, 3.08, 0.50, 0.46, 'LeftLowerArm', rects['arm'], (2.48, 3.08), mat='steel', bevel=0.05)

    # Sabuk kulit ketat + kain sobek pinggul
    tattered_skirt(b, y_top=2.28, y_bot=1.20, mat='cloth', part='LowerTorso')
    waist_belt(b, y=2.30, h=0.24, out=0.01, mat='leather', buckle='iron', part='LowerTorso', oval=True)

    # Helm Kettle bertepi lebar berfaset duduk pas di dahi
    N = 12
    rim_lo = [V((0.92 * math.cos(TAU * i / N), 4.86, 0.96 * math.sin(TAU * i / N))) for i in range(N)]
    rim_hi = [V((0.92 * math.cos(TAU * i / N), 4.92, 0.96 * math.sin(TAU * i / N))) for i in range(N)]
    in_lo  = [V((0.60 * math.cos(TAU * i / N), 4.92, 0.62 * math.sin(TAU * i / N))) for i in range(N)]
    in_hi  = [V((0.62 * math.cos(TAU * i / N), 5.00, 0.64 * math.sin(TAU * i / N))) for i in range(N)]
    b.rings([in_lo, rim_lo, rim_hi, in_hi], 'iron', 'Head', caps=(False, False))
    b.lathe((0, 4.96, 0), (0, 5.50, 0), [(0, 0.63), (0.20, 0.60), (0.38, 0.48), (0.50, 0.28), (0.54, 0.12)], 'steel', 'Head', 12)
    b.box((0, 5.50, -0.50), (0, 5.50, 0.50), 0.09, 0.12, 'iron', 'Head', up=(0, 1, 0))

    # --- IronHalberd (pole)
    w = b.weapon('IronHalberd', 'pole', 1.05)
    b.rod((0, 0, 1.45), (0, 0, -2.75), .066, 'wood', w, 6)
    b.lathe((0, 0, 1.38), (0, 0, 1.78), [(0, .085), (.20, .088), (.40, .02)], 'iron', w, 6)
    b.box((0, 0, -2.66), (0, 0, -3.58), .17, .20, 'iron', w, up=(0, 1, 0))
    # Mata tombak puncak
    b.blade([(-3.55, -.08, .08, .055), (-4.05, -.11, .11, .052), (-4.85, -.01, .01, .008)], 'steel', w)
    # Bilah kapak depan tajam berfaset
    b.plate([(0, -.06, -2.86), (0, -.06, -3.46), (0, -.68, -3.72), (0, -.92, -3.38), (0, -.86, -2.92), (0, -.62, -2.68)], .07, 'steel', w)
    # Kait belakang
    b.plate([(0, .06, -2.96), (0, .06, -3.32), (0, .66, -2.92), (0, .70, -2.82), (0, .44, -3.14)], .065, 'iron', w)

    # --- SteelMusket (gun)
    w = b.weapon('SteelMusket', 'gun', 0.72)
    b.box((0, -.20, .94), (0, -.04, .16), .14, .36, 'wood', w, up=(0, 1, 0), w2=.11, h2=.16)
    b.box((0, -.02, .18), (0, .06, -.44), .14, .18, 'wood', w, up=(0, 1, 0), w2=.16, h2=.22)
    b.box((0, .06, -.42), (0, .08, -2.78), .14, .16, 'wood', w, up=(0, 1, 0), w2=.10, h2=.12)
    b.box((0, -.20, 1.00), (0, -.20, .93), .15, .38, 'steel', w, up=(0, 1, 0))
    b.lathe((0, .16, -.24), (0, .16, -3.48), [(0, .072), (.50, .072), (3.12, .054), (3.24, .068), (3.24, .036)], 'steel', w, 8)
    for z in (-1.25, -2.00, -2.72):
        b.box((0, .11, z + .05), (0, .11, z - .05), .17, .24, 'steel', w, up=(0, 1, 0))
    b.box((.10, .10, -.18), (.10, .10, -.64), .05, .14, 'iron', w, up=(0, 1, 0))
    b.box((.12, .22, -.26), (.12, .24, -.44), .05, .12, 'steel', w, up=(0, 1, 0))
    b.tube([(0, -.04, -.06), (0, -.18, -.16), (0, -.18, -.38), (0, -.04, -.48)], .022, 'steel', w, 4)

run('d2', 5.5, build)
