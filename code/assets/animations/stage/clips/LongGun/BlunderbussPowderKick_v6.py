# Skill Powder Kick: kuda-kuda rendah, tahan, tembakan besar; badan terlempar mundur 12 stud sambil MELUNCUR di kuda-kuda terkunci lalu mengerem.
# Config: tembak 0,34; Motion 0,34-0,94 mundur 12 (Ease 2); CancelAt 1,10. Kaki tidak pernah melangkah sebelum 1,10.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from BlunderbussShoot_v6 import lean, gun, lgrip
TOOL, END = 'Blunderbuss', 81
BEATS = dict(Kuda=7, Tahan=14, TEMBAK=20, Hentak=24, Meluncur=31, Berhenti=56, Lepas=66)

def motion(k):
    D, A, Z = -12.0, 20, 56; k.travel(A, Z, D); go = lambda f: D * (1 - (1 - min(max((f - A) / (Z - A), 0), 1)) ** 2)
    B, H = (lambda f, rot, loc: k.body('HIPS', f, rot, loc)), (lambda f, rot: k.body('HEAD', f, rot)); C = lambda f, a, yaw=-36, tot=-72: k.body('CHEST', f, lean(yaw, a, total=tot))
    # Pinggul: jatuh ke kuda-kuda, menekan maju, terlempar mundur, lalu rendah melawan arah luncur
    B(0, lean(-32, 3), (0, .02, -.34)); B(8, lean(-36, 5), (.03, .1, -.85)); B(15, lean(-36, 7), (.03, .22, -1.0)); B(20, lean(-36, 7), (.03, .24, -1.02)); B(24, lean(-40, -9), (.04, -.5, -.72)); B(32, lean(-36, 10), (.03, 0, -1.16)); B(50, lean(-36, 11), (.03, .22, -1.1)); B(57, lean(-37, 1), (.03, -.18, -.98)); B(66, lean(-36, 4), (.03, 0, -.9)); B(77, (-2, -14, 0), (.04, 0, -.16))
    C(0, 3); C(9, 7); C(16, 13); C(20, 14); C(24, -22, -42, -82); C(33, 20); C(50, 24); C(58, 1); C(66, 7); C(78, 1, -14, -28)
    H(0, (-1, -4, 0)); H(16, (-3, -4, 0)); H(20, (-3, -4, 0)); H(25, (12, -8, 0)); H(34, (-6, -4, 0)); H(50, (-6, -4, 0)); H(59, (2, -4, 0)); H(67, (-1, -4, 0))
    L, R = (-.6, 1.35), (.74, -1.65)
    k.foot('L', 6, (*L, 0), 8, 0); k.foot('R', 3, (.62, -.8, .1), -36, -12); k.foot('R', 7, (*R, 0), -62, 0)
    for f in range(A, Z + 1): t = min(1, (f - A) / 5, (Z - f) / 8); k.foot('L', f, (L[0], L[1] + go(f), 0), 8, 11 * max(t, 0)); k.foot('R', f, (R[0], R[1] + go(f), 0), -62, 0)   # terseret bersama badan, ujung kaki depan terangkat
    k.foot('R', 66, (R[0], R[1] + D, 0), -62, 0); k.foot('R', 70, (.64, D - .9, .14), -40, -14); k.foot('R', 74, (.56, D - .3, 0), -20, 0); k.foot('L', 71, (L[0], L[1] + D, 0), 8, 0); k.foot('L', 75, (-.53, D + .8, .1), 7, -6); k.foot('L', 79, (-.48, D + .28, 0), 6, 0)
    G = lambda f, h, d: gun(k, f, h, d)
    G(0, (1.32, 1.02, .18), (0, 0)); G(9, (1.32, 1.0, -.05), (0, -3)); G(16, (1.36, .92, -.15), (0, -5)); G(20, (1.36, .92, -.15), (0, -4)); G(25, (1.42, 1.3, .3), (0, 46)); G(34, (1.34, 1.1, .1), (0, 14)); G(50, (1.32, 1.02, .05), (0, 5)); G(58, (1.34, 1.08, .1), (0, 12)); G(66, (1.32, 1.02, .08), (1, 3))
    for f in (0, 66): lgrip(k, f, 1.7, (-.8, .05, -.6))
    k.elbow('R', 0, (1.8, .4, 1.1)); k.elbow('R', 20, (2.2, .4, .9)); k.elbow('R', 66, (2.2, .4, .9)); k.elbow('L', 0, (-2.4, 1.4, -.4)); k.elbow('L', 20, (-2.4, 1.2, -.5)); k.elbow('L', 66, (-2.6, 1.0, -.3))
    k.rest(END, shift=(0, D, 0))
