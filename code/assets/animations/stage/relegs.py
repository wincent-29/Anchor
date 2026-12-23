# Mengganti KAKI & letak pinggul klip yang sudah jadi; badan atas, lengan, dan senjata tetap persis sama (semuanya menempel di dada).
#   blender --background --python stage/relegs.py -- <Klip>     lalu: bash stage/run.sh --export <Klip>
# Rancangan clips/<Klip>.py: BASE = klip asal (blend/<BASE>.blend), motion(k) hanya menulis k.foot dan k.body('HIPS', f, None, letak).
import importlib.util, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from build import BLEND, HERE, Keys, curves, export
name = sys.argv[-1]; sp = importlib.util.spec_from_file_location('klip', f'{HERE}/clips/{name}.py'); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
bpy.ops.wm.open_mainfile(filepath=f'{BLEND}/{m.BASE}.blend'); o = bpy.data.objects['R15']; sc = bpy.context.scene
class R: pb = o.pose.bones
R.o = o; k = Keys(R, sc.frame_end); sc.frame_set(0)
P = {n: (R.pb[n].location.copy(), R.pb[n].rotation_euler.copy()) for n in ('FOOT_L', 'FOOT_R', 'HIPS')}; sc.frame_set(sc.frame_end); Q = {n: (R.pb[n].location.copy(), R.pb[n].rotation_euler.copy()) for n in P}
prev = getattr(m, 'START', None)
if prev:   # sambungan combo: letak pinggul & kaki dari klip sebelumnya di detik CancelAt-nya
    bpy.ops.wm.open_mainfile(filepath=f'{BLEND}/{prev[0]}.blend'); a = bpy.data.objects['R15'].pose.bones; bpy.context.scene.frame_set(round(prev[1] * 60)); root = a['ROOT'].location.copy(); P = {n: (a[n].location - (root if n[:4] == 'FOOT' else root * 0), a[n].rotation_euler.copy()) for n in P}
    bpy.ops.wm.open_mainfile(filepath=f'{BLEND}/{m.BASE}.blend'); o = R.o = bpy.data.objects['R15']; R.pb = o.pose.bones; sc = bpy.context.scene
for l in o.animation_data.action.layers:
    for st in l.strips:
        for cb in st.channelbags:
            for c in list(cb.fcurves):
                if 'FOOT_' in c.data_path or '"HIPS"' in c.data_path and c.data_path.endswith('location'): cb.fcurves.remove(c)
for D, f in ((P, 0), (Q, sc.frame_end)):
    for n, (l, r) in D.items(): k._put(n, f, location=l, **({} if n == 'HIPS' else dict(rotation_euler=r)))
m.motion(k); k.finish(); sc.frame_set(0); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f'{BLEND}/{name}.blend'); export(o, name)
