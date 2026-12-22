# Pratinjau: model asli + dipegang karakter di pose asli animasinya. blender --background --python dual_dagger_preview.py
# Hasil: ../previews/DualDagger.png
import bpy, json, math, os
from mathutils import Matrix, Vector as V
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.normpath(f'{HERE}/..')
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=f'{OUT}/DualDagger.glb'); src = [o for o in bpy.data.objects if o.type == 'MESH'][0]; src.hide_render = True
C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))   # ruang Roblox -> Blender (mesh impor sudah di ruang Blender)
def mat(c): m = bpy.data.materials.new('m'); m.diffuse_color = (*c, 1); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .85; return m
SK, SH, PA, BO = mat((.6, .42, .3)), mat((.62, .6, .54)), mat((.13, .17, .24)), mat((.12, .08, .06))
def box(M_, s, m):
    v = [(a * s[0] / 2, b * s[1] / 2, c * s[2] / 2) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]; me = bpy.data.meshes.new('b'); me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); me.materials.append(m)
    o = bpy.data.objects.new('b', me); o.matrix_world = M_; k = o.modifiers.new('b', 'BEVEL'); k.width = .06; k.segments = 2; S.collection.objects.link(o)
def dagger(M_): o = src.copy(); o.hide_render = False; S.collection.objects.link(o); o.matrix_world = C @ M_ @ C.inverted() @ src.matrix_world
def man(clip, t, x, yaw):
    d = json.load(open(f'{OUT}/../animations/DualDagger{clip}.json')); f = d['frames'][round(t * 60)]; A = Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(math.radians(yaw), 4, 'Y')
    for n, m in f['W'].items(): box(C @ A @ Matrix((*m, (0, 0, 0, 1))), d['size'][n], SK if n in ('Head', 'LeftHand', 'RightHand') else BO if 'Foot' in n or 'LowerLeg' in n else PA if 'Leg' in n or n == 'LowerTorso' else SH)
    for s in ('Right', 'Left'): dagger(A @ Matrix((*f['W'][s + 'Hand'], (0, 0, 0, 1))) @ Matrix.Translation((0, -.158, 0)))
for a in (('Idle', 0, -13.5, 200), ('Idle', 0, -4.5, 20), ('CrosscutVault', .36, 3.7, 200), ('CrosscutVault', 1.1, 12.8, 20)): man(*a)
for x, r in ((-6.5, 0), (4.5, 90)): dagger(Matrix.Translation((x, 9.6, 0)) @ Matrix.Rotation(math.radians(90), 4, 'Y') @ Matrix.Rotation(math.radians(r * .5), 4, 'Z') @ Matrix.Scale(2.1, 4))
me = bpy.data.meshes.new('g'); me.from_pydata([(-60, -40, 0), (60, -40, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); me.materials.append(mat((.5, .44, .33))); S.collection.objects.link(bpy.data.objects.new('g', me))
l = bpy.data.lights.new('s', 'SUN'); l.energy = 3.2; l.color = (1, .94, .84); l.angle = .05; o = bpy.data.objects.new('s', l); o.rotation_euler = (math.radians(40), math.radians(22), 0); S.collection.objects.link(o)
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .63, .74, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(c); S.camera = c; c.location = (0, -40, 12); c.rotation_euler = (V((0, 0, 5.2)) - c.location).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = 40
S.render.engine = 'BLENDER_EEVEE'; S.eevee.taa_render_samples = 48; S.view_settings.view_transform = 'Standard'; S.render.resolution_x, S.render.resolution_y = 1800, 900; os.makedirs(f'{OUT}/previews', exist_ok=True); S.render.filepath = f'{OUT}/previews/DualDagger.png'; bpy.ops.render.render(write_still=True)
