# Lembar cek pose dengan model senjata asli: python pose_sheet.py <keluaran.png> <Tool> <yaw> <Klip>[:t1,t2,...] ...
# yaw kamera: 0 = dari belakang (kamera pemain), 60 = belakang-kanan, 90 = samping kanan, 180 = depan. Satu baris per klip.
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); BLENDER = r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
if 'bpy' not in sys.modules and not any('blender' in a.lower() for a in sys.argv[:1]):
    try: import bpy
    except ImportError:
        if os.environ.get('RIG') == 'avatar':   # RIG=avatar python pose_sheet.py ... : badan avatar pemain, seperti yang terlihat di game
            import tempfile; from rigs import retarget; D = tempfile.mkdtemp(); os.environ['CLIPDIR'] = D
            for n in {a.partition(':')[0] for a in sys.argv[4:]}: json.dump(retarget(json.load(open(f'{HERE}/../{n}.json'))), open(f'{D}/{n}.json', 'w'))
        r = subprocess.run([BLENDER, '--background', '--python-exit-code', '1', '--python', os.path.abspath(__file__), '--', *sys.argv[1:]], capture_output=True, text=True); sys.exit(r.returncode and r.stderr[-1500:] or 0)
sys.path.insert(0, HERE); from weapons import GRIP, PAIRED, PALM
import bpy, math
from mathutils import Matrix, Vector as V
dest, tool, yaw, *rows = sys.argv[sys.argv.index('--') + 1:]; C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
fm = lambda M: C @ Matrix((*M, (0, 0, 0, 1))) @ C.inverted()
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; tool == 'Bare' or bpy.ops.import_scene.gltf(filepath=f'{HERE}/../../models/{tool}.glb'); gun = [o for o in bpy.data.objects if o.type == 'MESH']; base = [o.matrix_world.copy() for o in gun]
def mat(c): m = bpy.data.materials.new('m'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (*c, 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .8; return m
M = dict(R=mat((.75, .72, .62)), L=mat((.42, .55, .42)), leg=mat((.12, .2, .42)), lleg=mat((.2, .32, .55)), skin=mat((.75, .48, .32)), boot=mat((.09, .06, .04)), body=mat((.62, .3, .24))); cube = {}
off = V(GRIP.get(tool, PALM)); cw, ch = 8.2, 8.6; cols = 0
rot = Matrix.Rotation(math.radians(-float(yaw)), 4, 'Z'); f_ = bpy.data.curves
for r, a in enumerate(rows):
    n, _, ts = a.partition(':'); d = json.load(open(f"{os.environ.get('CLIPDIR', HERE + '/..')}/{n}.json")); F = d['frames']; ts = [float(x) for x in ts.split(',')] if ts else [F[-1]['t'] * i / 9 for i in range(10)]; cols = max(cols, len(ts))
    for c, t in enumerate(ts):
        f = min(F, key=lambda f: abs(f['t'] - t)); P = Matrix.Translation((c * cw, 0, -r * ch)) @ rot
        for p, m in f['W'].items():
            m = m if len(m) == 3 else [[*m[0][k], m[1][k]] for k in range(3)]
            if p.startswith('Weapon'): continue
            if p not in cube:
                bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; s = d['size'][p]; o.data.transform(Matrix.Diagonal((s[0], s[2], s[1], 1))); b = o.modifiers.new('b', 'BEVEL'); b.width = .07; b.segments = 2
                o.data.materials.append(M['skin' if p == 'Head' or 'Hand' in p else 'boot' if 'Foot' in p else ('leg' if 'Right' in p else 'lleg') if 'Leg' in p else 'body' if 'Torso' in p else p[0]]); cube[p] = o; o.location = (0, 0, 999)
            o = cube[p].copy(); sc.collection.objects.link(o); o.matrix_world = P @ fm(m)
            if p == 'RightHand' or p == 'LeftHand' and tool in PAIRED:
                for g, b0 in zip(gun, base): k = g.copy(); sc.collection.objects.link(k); k.matrix_world = P @ fm(f['W'].get('Weapon' if p == 'RightHand' else 'WeaponLeft', m)) @ C @ Matrix.Translation(off) @ C.inverted() @ b0
        bpy.ops.object.text_add(location=(c * cw - 3.4, -6, -r * ch + 6.9), rotation=(math.pi / 2, 0, 0)); x = bpy.context.object; x.data.body = '' if os.environ.get('LABEL') == '0' else f'{n if c == 0 else ""} {t:.2f}'; x.data.size = .62; x.data.materials.append(M['boot'])
    bpy.ops.mesh.primitive_cube_add(size=1, location=((len(ts) - 1) * cw / 2, 0, -r * ch - .05)); g = bpy.context.object; g.scale = (len(ts) * cw, 5, .1); g.data.materials.append(M['L'])
for g in gun: g.location = (0, 0, 999)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.72, .78, .84, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
l = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); l.data.energy = 2.6; l.rotation_euler = (.75, .35, -.3); sc.collection.objects.link(l)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; W, H = cols * cw, len(rows) * ch; cam.data.ortho_scale = max(W, H)
cam.location = (W / 2 - cw / 2, -60, 3.4 - (len(rows) - 1) * ch / 2 + 9); cam.rotation_euler = (math.pi / 2 - .15, 0, 0); px = min(int(os.environ.get('PX', 205)), 2000 / cols)
sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = int(cols * px), int(len(rows) * px * ch / cw); sc.render.filepath = os.path.abspath(dest); bpy.ops.render.render(write_still=True)
