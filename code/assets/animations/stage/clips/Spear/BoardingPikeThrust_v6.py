# Tusukan: kuda-kuda menyamping terkunci, tombak meluncur di SATU garis lurus menembus sasaran; tenaganya dari pinggul yang pindah ke kaki depan.
# Config/Moves/BoardingPike.Thrust: laju 0,36-0,52 (1,5 stud); Hit 0,45-0,55; lanjut menusuk lagi di 0,85.
import math
import bpy
from mathutils import Matrix, Vector as V
from build import way
TOOL, END = 'BoardingPike', 69
BEATS = dict(Tahan=8, Lepas=22, Swish=23, KENA=28, Off=33, Tarik=42, Lanjut=51)

class Pose:   # semua angka = letak & arah terhadap badan yang melaju (kanan, depan, atas), jadi garis tombak bisa ditulis langsung. Dipakai juga oleh Charge
    def __init__(s, k): s.k, s.pb = k, k.r.pb
    def root(s, f): i = int(f); bpy.context.scene.frame_set(i, subframe=f - i); return s.pb['ROOT'].matrix.translation.y
    def rot(s, yaw, lean, side): r = math.radians; return Matrix.Rotation(-r(lean), 3, 'X') @ Matrix.Rotation(r(side), 3, 'Y') @ Matrix.Rotation(r(yaw), 3, 'Z')   # yaw + = kiri, lean + = condong ke sasaran, side + = miring ke kanan
    def hips(s, f, yaw, lean, loc, side=0): s.k._put('HIPS', f, rotation_euler=s.rot(yaw, lean, side).to_euler('XYZ'), location=loc)
    def chest(s, f, yaw, lean, side=0): s.root(f); h = s.pb['HIPS'].matrix.to_3x3(); s.k._put('CHEST', f, rotation_euler=(h.inverted() @ s.rot(yaw, lean, side)).to_euler('XYZ'))   # arah dada di dunia, bukan terhadap pinggul
    def foot(s, side, f, pos, yaw=0, pitch=0): s.k.foot(side, f, (pos[0], pos[1] + s.root(f), pos[2]), yaw, pitch)
    def pike(s, f, hand, dir, grip): y = s.root(f); s.k.weapon(f, s.k.r.parts['UpperTorso'].matrix_world.inverted() @ (V(hand) + V((0, y, 0))), dir, edge=(0, 0, -1)); s.k.grip(f, -grip)

def motion(k):
    D = 1.5; k.travel(22, 31, D, 1.5); p = Pose(k); H = lambda f, rot: k.body('HEAD', f, rot); ARMS = ('WEAPON', 'HAND_L', 'ELBOW_R', 'ELBOW_L')
    # Pinggul: mundur ke kaki belakang, lalu melontarkan badan ke kaki depan. (yaw, condong, (kanan, depan, atas))
    B = p.hips; B(5, -40, 0, (-.15, -.2, -.5)); B(20, -58, -7, (-.28, -.55, -.62)); B(22, -56, -5, (-.3, -.45, -.66)); B(26, -32, 9, (-.4, .36, -.78)); B(29, -23, 15, (-.42, .55, -.84)); B(41, -25, 14, (-.42, .49, -.81)); B(51, -40, 3, (-.24, 0, -.62)); B(60, -16, 0, (-.04, -.05, -.24))
    C = p.chest; C(6, -60, -1); C(21, -84, -9); C(23, -81, -5); C(27, -66, 15); C(30, -63, 20); C(42, -64, 19); C(52, -62, 4); C(61, -38, 1)
    H(9, (0, -14, 0)); H(21, (2, -20, 0)); H(28, (-9, -10, 0)); H(42, (-7, -10, 0)); H(53, (0, -12, 0)); H(63, (0, -2, 0))
    # Kaki: kuda-kuda di 0,13 dtk lalu terkunci; hanya kaki depan melangkah pendek ke arah tusukan
    L, R = (-.75, 1.0), (.5, -1.25)
    p.foot('L', 3, (-.62, .7, .14), 4, 4); p.foot('L', 7, (*L, 0), 8); p.foot('L', 22, (*L, 0), 8); p.foot('L', 25, (L[0], 1.4, .16), 8, 10); p.foot('L', 28, (L[0], 1.65, 0), 8); p.foot('L', 31, (L[0], 1.65, 0), 8); p.foot('L', 53, (L[0], 1.65, 0), 8); p.foot('L', 59, (-.6, .9, .15), 4, -8); p.foot('L', 65, (-.48, .28, 0), 0)
    p.foot('R', 3, (.54, -.85, .1), -36, -14); p.foot('R', 7, (*R, 0), -52)
    for f in range(22, 32): u = min(1, max(0, (f - 23) / 6)); p.foot('R', f, (*R, 0), -52 + 14 * u, -20 * u)
    p.foot('R', 43, (*R, 0), -38, -20); p.foot('R', 52, (*R, 0), -48, -4); p.foot('R', 58, (.54, -.8, .13), -36, -10); p.foot('R', 64, (.56, -.3, 0), -24)
    # Tombak: genggaman diam sudah menunjuk ke depan begitu dada menyamping, jadi mulai & pulangnya cukup putaran dada.
    # Saat menusuk ia meluncur di SATU garis lurus: tangan kanan mendorong, tangan kiri menjadi rel
    W = lambda f, x, y, z, grip: p.pike(f, (x, y, z), (5, 0), grip)
    k.rest(6, only=ARMS)
    W(14, 1.3, -.95, 2.8, 1.93); W(21, 1.3, -1.2, 2.86, 2.08); W(23, 1.34, -1.06, 2.84, 2.04); W(25, 1.31, -.17, 2.76, 1.58); W(27, 1.2, .98, 2.68, 1.05); W(29, 1.1, 1.38, 2.64, 1.0); W(31, 1.1, 1.36, 2.62, 1.0); W(41, 1.1, 1.28, 2.62, 1.03); W(46, 1.12, .45, 2.5, 1.44)
    k.rest(52, only=ARMS)
    for f in (29, 41): k.elbow('R', f, (2.75, .56, -.7)); k.elbow('L', f, (-1.4, 1.6, -1.4))
    k.rest(END, shift=(0, D, 0))
