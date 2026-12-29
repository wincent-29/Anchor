# Senjata satu tangan (archetype Blade & Pistol): tangan kiri bebas dan kuda-kuda ringan. Dipakai rancangan di clips/.
import bpy
from mathutils import Matrix, Vector as V
def free(k, f, pos, elbow):   # telapak kiri di `pos`, lengan bawah menuju `elbow` (keduanya ruang dada: kanan, depan, atas)
    r = k.r; bpy.context.scene.frame_set(f); T = r.parts['UpperTorso'].matrix_world; p = V(pos); u = (V(elbow) - p).normalized(); x = V((1, 0, 0)); x = (x - u * x.dot(u)).normalized()
    m = Matrix((x, u.cross(x), u)).transposed().to_4x4(); r.pb['HAND_L_FREE'].matrix = T @ Matrix.Translation(p + u * .29) @ m
    l, q, _ = r.pb['HAND_L_FREE'].matrix_basis.decompose(); k._rot('HAND_L_FREE', f, q); k._put('HAND_L_FREE', f, location=l)
def stand(k, f, fight=True):   # kaki: siaga ringan (kiri depan) atau berdiri santai
    if fight: k.foot('L', f, (-.6, .62, 0), 8); k.foot('R', f, (.66, -.6, 0), -34)
    else: k.foot('L', f, (-.48, .2, 0), 8); k.foot('R', f, (.54, -.2, 0), -20)
