# Tembakan Blunderbuss: hentakannya mendorong badan ke kuda-kuda (kaki kanan terdorong ke belakang), tahan, lalu isi ulang di badan atas.
# Config: Hit 0,06-0,10; kaki terkunci s/d 0,45, netral lagi 0,63 (LegsFreeAt 0,5); isi ulang s/d 1,40.
# Bingkai 72 (1,20 dtk) = pose membidik: pinggul seperti Idle, laras lurus ke depan. Sumber yang benar untuk BlunderbussAim (AIM_AT = 1.2).
import math
import bpy
from mathutils import Matrix, Vector as V
from build import way
TOOL, END = 'Blunderbuss', 90
BEATS = dict(TEMBAK=4, Hentak=8, Tahan=16, Lepas=26, Kantong=37, Moncong=51, Tekan=59, Tangkap=70, Siap=74)
MUZZLE = V((0, 3.75, .18))   # dari titik genggam kanan, ruang senapan: kanan, depan, atas

def lean(yaw, a, side=0, total=None):   # condong `a` derajat ke depan DUNIA walau badan menyerong; total = putaran dada terhadap dunia
    p = math.radians(yaw if total is None else total); return (-a * math.cos(p) + side * math.sin(p), yaw, a * math.sin(p) + side * math.cos(p))
def gun(k, f, hand, d): k.weapon(f, hand, d, edge=(0, 0, -1))
def lgrip(k, f, fwd, up):   # tangan kiri memegang laras `fwd` stud di depan tangan kanan; up = arah lengan bawah (ruang senapan)
    r = k.r; bpy.context.scene.frame_set(f); u = V(up).normalized(); y = V((0, 1, 0)); y = (y - u * y.dot(u)).normalized(); m = Matrix((y.cross(u), y, u)).transposed().to_4x4()
    at = V((-.13 if u.x < 0 else .13, fwd, -.05)) ; w = r.pb['WEAPON'].matrix; p = r.pb['HAND_L']; inf = p.constraints['LEPAS'].influence
    p.matrix = w @ Matrix.Translation(at + u * .13) @ m; l, q, _ = p.matrix_basis.decompose(); k._rot('HAND_L', f, q); k._put('HAND_L', f, location=l)
def free(k, f, pos, elbow, on_gun=False):   # tangan kiri lepas: telapak di `pos` (ruang dada, atau ruang senapan), lengan bawah menuju `elbow` (ruang dada)
    r = k.r; bpy.context.scene.frame_set(f); T = r.parts['UpperTorso'].matrix_world; p = T.inverted() @ r.pb['WEAPON'].matrix @ V(pos) if on_gun else V(pos)
    u = (V(elbow) - p).normalized(); x = V((1, 0, 0)); x = (x - u * x.dot(u)).normalized(); m = Matrix((x, u.cross(x), u)).transposed().to_4x4()   # sumbu X telapak tetap: lengan bawah berayun tanpa berpuntir
    r.pb['HAND_L_FREE'].matrix = T @ Matrix.Translation(p + u * .29) @ m; l, q, _ = r.pb['HAND_L_FREE'].matrix_basis.decompose(); k._rot('HAND_L_FREE', f, q); k._put('HAND_L_FREE', f, location=l)
def release(k, f):   # titik lepas: kendali bebas mulai tepat di tangan kiri yang masih memegang
    r = k.r; bpy.context.scene.frame_set(f); r.pb['HAND_L_FREE'].matrix = r.pb['HAND_L'].matrix.copy(); l, q, _ = r.pb['HAND_L_FREE'].matrix_basis.decompose(); k._rot('HAND_L_FREE', f, q); k._put('HAND_L_FREE', f, location=l)

def motion(k):
    B, H = (lambda f, rot, loc: k.body('HIPS', f, rot, loc)), (lambda f, rot: k.body('HEAD', f, rot)); C = lambda f, rot: k.body('CHEST', f, rot)
    # Pinggul: terdorong mundur oleh hentakan, jatuh ke kuda-kuda, ditahan, lalu berdiri netral untuk isi ulang
    B(0, lean(-32, 3), (0, .02, -.34)); B(4, lean(-34, 4), (.01, .04, -.42)); B(8, lean(-38, -5), (.03, -.36, -.62)); B(15, lean(-36, 4), (.03, -.02, -.76)); B(27, lean(-35, 5), (.03, .04, -.68)); B(38, (-3, -12, 0), (.04, 0, -.16)); B(52, (-2, -10, 0), (.03, 0, -.14)); B(59, (-4, -9, 0), (.03, .03, -.3)); B(64, (-2, -9, 0), (.03, 0, -.15)); B(72, (-2, -10, 0), (.04, 0, -.14))
    C(0, lean(-39, 3, total=-71)); C(4, lean(-38, 5, total=-72)); C(8, lean(-40, -17, total=-78)); C(16, lean(-32, 6, total=-68)); C(27, lean(-36, 8, total=-71)); C(38, (-8, -30, 4)); C(52, (-5, -36, 0)); C(59, (-14, -33, 0)); C(64, (-3, -38, 0)); C(72, (-1, -60, 0))
    H(0, (-1, -4, 0)); H(5, (-1, -4, 0)); H(9, (9, -8, 0)); H(17, (-3, -4, 0)); H(28, (-2, -2, 0)); H(38, (-20, 10, 0)); H(52, (-2, 6, 0)); H(59, (-14, 6, 0)); H(65, (-2, 2, 0)); H(74, (0, -2, 0))
    k.foot('L', 5, (-.55, 1.1, 0), 6, 0); k.foot('L', 33, (-.55, 1.1, 0), 6, 0); k.foot('L', 36, (-.52, .7, .1), 6, -6); k.foot('L', 40, (-.48, .28, 0), 6, 0)
    k.foot('R', 4, (.6, -.6, .1), -34, -16); k.foot('R', 8, (.68, -1.65, 0), -52, 0); k.foot('R', 27, (.68, -1.65, 0), -52, 0); k.foot('R', 31, (.62, -.85, .14), -36, -14); k.foot('R', 35, (.56, -.3, 0), -20, 0)
    G = lambda f, h, d: gun(k, f, h, d)
    G(0, (1.48, 1.04, .19), (0, 0)); G(4, (1.48, 1.04, .19), (0, 0)); G(9, (1.35, 1.3, .25), (0, 34)); G(17, (1.22, 1.12, .02), (0, 6)); G(27, (1.24, 1.03, .02), (0, 2))
    G(38, (1.36, .75, -.8), (24, 54)); G(51, (1.42, .82, -.7), (28, 43)); G(59, (1.43, .8, -.72), (26, 40)); G(72, (1.48, 1.03, .19), (0, -6)); G(77, (1.34, 1.1, .08), (12, 4))
    for f in (0, 27, 70): lgrip(k, f, 1.7, (-.8, .05, -.6))
    k.left_free(0, 0); k.left_free(27, 0); k.left_free(30, 1); k.left_free(65, 1); k.left_free(69, 0)
    release(k, 27); free(k, 32, (-1.55, 1.2, -.6), (-1.9, .3, 0)); free(k, 38, (-1.35, .4, -1.15), (-1.7, -.35, -.1)); free(k, 42, (-1.35, .4, -1.2), (-1.7, -.35, -.1)); free(k, 46, (-1.75, 1.35, .3), (-2.0, .5, -.3))
    m = lambda f, d: free(k, f, MUZZLE + V((.2, d, 0)), (-2.0, .7, .3), True); m(51, .18); m(54, .2); m(59, .02); m(62, .2); release(k, 69)
    k.elbow('R', 0, (1.8, .4, 1.1)); k.elbow('R', 27, (2.2, .4, 1.0)); k.elbow('R', 38, (2.4, .4, .3)); k.elbow('R', 59, (2.5, .5, .4)); k.elbow('R', 72, (1.8, .4, 1.1)); k.elbow('L', 0, (-2.4, 1.4, -.4)); k.elbow('L', 27, (-2.4, 1.2, -.45)); k.elbow('L', 38, (-2.4, -.8, -.1)); k.elbow('L', 45, (-2.5, .3, -.7)); k.elbow('L', 51, (-2.2, .7, -.6)); k.elbow('L', 62, (-2.2, .7, -.6)); k.elbow('L', 72, (-2.6, 1.0, -.3))
    k.rest(END)
