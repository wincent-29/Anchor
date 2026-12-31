# Kit bersama MODEL FINAL 10 set komponen kapal. Sketsa terkunci: vault Ref_Ship_Sets. Dipakai ship_sets_{sail,cannon,helm,figurehead}.py lewat ship_set.py.
# Tiap modul: build(name) membuat mesh komponen (Obj "<Bagian>_<Bahan>"), titik asal = titik slotnya, haluan -z, y ke atas, 1 unit = 1 stud.
# Bahan: 'Paint' = tekstur Set_<set> (8 baris; nama warna -> baris lewat band()), 'Flag' = kain layar utama (uv 0..1), 'Jib' = kain side sail (uv 0..1).
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import player_ship_kit
from player_ship_kit import *
from ship_sets_tex import BANDS
SET = sys.argv[sys.argv.index('--') + 3]; TX_SET = os.path.join(HERE, '..', 'textures_ship_sets')
def _mat(tex):
    import shutil
    for s in ('Color', 'Normal', 'Roughness'): shutil.copy(f'{TX_SET}/{tex}_{s}.png', common.TX)
    return mat(tex, 0)
MATS['Paint'] = _mat(f'Set_{SET}'); MATS['Flag'] = _mat(f'Flag_{SET}')
if os.path.exists(f'{TX_SET}/Jib_{SET}_Color.png'): MATS['Jib'] = _mat(f'Jib_{SET}')
def band(c): return BANDS[SET].index(c)
class SK(K):   # K dengan uv untuk 'Paint' (8 baris, 16 stud) + muka bersegi. Semua fungsi K (box, beam, lathe, face) & turned/slab/sweep bisa dipakai dengan g='Paint' dan band=band('blue')
    def uv(s, g, u, v, b):
        if g == 'Paint': return (u / 16, 1 - (b + min(max(v, .02), .98)) / 8)
        return super().uv(g, u, v, b)
    def facet(s, pts, b, out=None, smooth=False):   # poligon bebas: proyeksi datar, tetap di tengah baris (tanpa garis tepi)
        pts = [V(p) for p in pts]; n = V((0, 0, 0))
        for i in range(1, len(pts) - 1): n += (pts[i] - pts[0]).cross(pts[i + 1] - pts[0])
        if n.length < 1e-9: return
        n.normalize(); u = V((0, 0, 1)) - n * n.z; u = u.normalized() if u.length > .2 else V((1, 0, 0)); w = n.cross(u); A = [(p.dot(u), p.dot(w)) for p in pts]
        lo, hi = min(q[1] for q in A), max(q[1] for q in A); f = min(.5, .8 / max(hi - lo, 1e-6)); m = (lo + hi) / 2; s.face('Paint', pts, [s.uv('Paint', a, .5 + (c - m) * f, b) for a, c in A], out, smooth)
    def solid(s, vs, fs, b, smooth=False):   # mesh tertutup: b = satu baris atau fungsi(tengah muka, normal) -> baris
        vs = [V(p) for p in vs]
        for f in fs:
            P = [vs[i] for i in f]
            if callable(b): c = sum(P, V((0, 0, 0))) / len(P); n = (P[1] - P[0]).cross(P[2] - P[0]); q = b(c, n.normalized() if n.length > 1e-9 else n)
            else: q = b
            s.facet(P, q, None, smooth)
def tris(prefix=''): return sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(prefix))
# ---------- pratinjau: enam sudut yang SAMA dengan lembar sketsa + gambar utama. Hasil <SCR>/<slot>_{main,q1,q2,front,back,side,top}.png -> ship_sets_compare.py
FWD = dict(sail=(0, 0, -1), cannon=(0, 0, -1), helm=(0, 0, 1), figurehead=(0, 0, -1))
def six(slot, prefix, main=None, res=(640, 640), extra=()):   # prefix = awalan nama objek yang tampil; main = (posisi, sasaran, lensa); extra = [(nama, posisi, sasaran, lensa)]
    obs = [o for o in bpy.data.objects if o.type == 'MESH']; on = [o for o in obs if o.name.startswith(prefix)]
    for o in obs: o.hide_render = o not in on and not o.name.startswith('Preview')
    P = [o.matrix_world @ v.co for o in on for v in o.data.vertices]; lo = [min(p[i] for p in P) for i in range(3)]; hi = [max(p[i] for p in P) for i in range(3)]; c = V(((lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2, -(lo[1] + hi[1]) / 2)); D = max(hi[i] - lo[i] for i in range(3))
    print(f'UKURAN {slot}: lebar {hi[0] - lo[0]:.2f} tinggi {hi[2] - lo[2]:.2f} panjang {hi[1] - lo[1]:.2f} | y {lo[2]:.2f}..{hi[2]:.2f} z {-hi[1]:.2f}..{-lo[1]:.2f} | tris {tris(prefix)}')
    F = V(FWD[slot]); R = F.cross(V((0, 1, 0))); up = V((0, .45, 0)); far = D * 9; L = 36 * 9 / 1.12
    A = dict(q1=F * .85 + R * .75 + up, q2=-F * .85 + R * .75 + up, front=F, back=-F, side=R, top=V((0, 1, 0)) - F * .001); cams = [(n, c + d.normalized() * far, c, L) for n, d in A.items()]
    if main: cams.insert(0, ('main', *main))
    cams += list(extra); sc = bpy.context.scene
    for i, (n, p, t, f) in enumerate(cams):
        if i == 0 and not sc.camera: shots(f'{slot}_{n}_', [(tuple(p), tuple(t), f)], None, res, (-.75, .6, 0)); os.replace(f'{SCR}/{slot}_{n}_0.png', f'{SCR}/{slot}_{n}.png'); continue
        cam = sc.camera; p, t = [V((q[0], -q[2], q[1])) for q in (p, t)]; cam.location = p; cam.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; sc.render.filepath = f'{SCR}/{slot}_{n}.png'; bpy.ops.render.render(write_still=True)
