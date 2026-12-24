# Panggung animasi di Blender: badan R15 dengan kendali yang bisa ditarik, senjata asli, kamera pemain, penanda waktu, jejak tebasan.
# Dipakai build.py. 1 unit = 1 stud. Di Blender: X = kanan, Y = depan, Z = atas (Roblox: -Z depan, Y atas).
# Dual Dagger saja: WEAPON_L = belati & tangan kiri sendiri; FLIP = badan + telapak diputar bersama (salto) & diangkat, jadi letak telapak ditulis terhadap BADAN, bukan dunia.
# Kendali: HIPS, CHEST, HEAD, WEAPON (induk kedua tangan), HAND_L (geser di gagang), HAND_L_FREE (tangan kiri lepas), ELBOW_R/L, FOOT_R/L, KNEE_R/L.
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector as V
HERE = os.path.dirname(os.path.abspath(__file__)); ANIM = os.path.dirname(HERE); MODELS = f'{ANIM}/../models'; FPS = 60
sys.path.append(f'{ANIM}/source'); from weapons import GRIP, PAIRED   # genggaman & jumlah senjata: satu tempat, source/weapons.py
S = dict(Head=(1.159, 1.182, 1.161), UpperTorso=(1.943, 1.698, 1.004), LowerTorso=(1.991, .401, 1.004)); HIP_Y = 3.192
J = dict(LowerTorso=('HumanoidRootPart', (0, -1, 0), (0, -.2, 0)), UpperTorso=('LowerTorso', (0, .2, 0), (0, -.849, 0)), Head=('UpperTorso', (0, .849, 0), (0, -.576, 0)))   # sama dengan source/r15.py
for s, x in (('Right', 1), ('Left', -1)):
    S.update({s + 'UpperArm': (1.001, 1.242, 1.002), s + 'LowerArm': (1.001, 1.118, 1.002), s + 'Hand': (.984, .316, 1.028), s + 'UpperLeg': (.993, 1.363, .973), s + 'LowerLeg': (.993, 1.301, .973), s + 'Foot': (1.009, .312, 1.001)})
    J.update({s + 'UpperArm': ('UpperTorso', (.972 * x, .598, 0), (-.501 * x, .419, 0)), s + 'LowerArm': (s + 'UpperArm', (0, -.355, 0), (0, .275, 0)), s + 'Hand': (s + 'LowerArm', (0, -.532, 0), (0, .132, 0)),
              s + 'UpperLeg': ('LowerTorso', (.498 * x, -.2, 0), (0, .471, 0)), s + 'LowerLeg': (s + 'UpperLeg', (0, -.449, 0), (0, .413, 0)), s + 'Foot': (s + 'LowerLeg', (0, -.596, 0), (0, .106, 0))})
C = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))   # Roblox -> Blender
C4 = C.to_4x4(); b = lambda v: C @ V(v)
def mat4(rows): return Matrix((*[list(r) for r in rows], (0, 0, 0, 1)))
to_bl = lambda m: C4 @ m @ C4.inverted(); to_rb = lambda m: C4.inverted() @ m @ C4

def rest_parts(bend=12):   # letak semua bagian saat siku & lutut sedikit menekuk (supaya IK tahu arah tekuk)
    W = {'HumanoidRootPart': Matrix.Translation((0, HIP_Y, 0))}; pivot = {}
    for n, (p, a, c) in J.items():
        r = Matrix.Rotation(math.radians(bend if 'LowerArm' in n else -bend if 'LowerLeg' in n or n.endswith('Hand') else bend if n.endswith('Foot') else 0), 4, 'X')
        piv = W[p] @ Matrix.Translation(a); pivot[n] = C @ piv.translation; W[n] = piv @ r @ Matrix.Translation(-V(c))
    return {n: to_bl(m) for n, m in W.items()}, pivot

def material(name, color, rough=.75, emit=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*color, 1); p.inputs['Roughness'].default_value = rough; m.diffuse_color = (*color, 1)
    if emit: p.inputs['Emission Color'].default_value = (*color, 1); p.inputs['Emission Strength'].default_value = emit
    return m
def coll(name): c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); return c
def move(o, c):
    for k in list(o.users_collection): k.objects.unlink(o)
    c.objects.link(o)

class Rig:
    def __init__(self, tool):
        self.tool = tool; self.dual = tool in PAIRED; self.sc = bpy.context.scene; self.sc.render.fps = FPS; self.body = coll('BADAN'); self.weap = coll('SENJATA'); self.ctl = coll('KENDALI'); self._bones(); self._meshes()
    def _bones(self):
        W, P = rest_parts(); self.rest = W; arm = bpy.data.armatures.new('R15'); o = self.o = bpy.data.objects.new('R15', arm); self.ctl.objects.link(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT'); E = arm.edit_bones
        def bone(n, head, parent=None, tail=None, size=.4):
            e = E.new(n); e.head = head; e.tail = tail if tail is not None else V(head) + V((0, size, 0)); e.parent = E[parent] if parent else None; e.use_connect = False
            if tail is None: e.roll = 0
            else: e.align_roll(V((1, 0, 0)).cross(e.tail - e.head))   # sumbu X bone = engsel siku/lutut
            return e
        bone('ROOT', (0, 0, 0), size=1); self.dual and bone('FLIP', (0, 0, 2.75), 'ROOT', size=.8); bone('HIPS', P['LowerTorso'], 'FLIP' if self.dual else 'ROOT', size=.9); bone('CHEST', P['UpperTorso'], 'HIPS', size=.9); bone('HEAD', P['Head'], 'CHEST', size=.7).use_inherit_rotation = False
        hr = W['RightHand'].translation; bone('WEAPON', hr, 'CHEST', size=1.2); bone('HAND_R', P['RightHand'], 'WEAPON', size=.3); bone('HAND_L', P['RightHand'], 'WEAPON', size=.5); self.dual and bone('WEAPON_L', W['LeftHand'].translation, 'CHEST', size=1.2); bone('HAND_L_FREE', P['LeftHand'], 'WEAPON_L' if self.dual else 'CHEST', size=.5)
        for s, k, x in (('Right', '_R', 1), ('Left', '_L', -1)):
            wrist, ankle = P[s + 'Hand'], P[s + 'Foot']; elbow, knee = P[s + 'LowerArm'], P[s + 'LowerLeg']; sh, hip = P[s + 'UpperArm'], P[s + 'UpperLeg']
            bone(s + 'UpperArm', sh, 'CHEST', elbow); bone(s + 'LowerArm', elbow, s + 'UpperArm', wrist); bone(s + 'Hand', wrist, s + 'LowerArm', size=.3)
            bone(s + 'UpperLeg', hip, 'HIPS', knee); bone(s + 'LowerLeg', knee, s + 'UpperLeg', ankle); bone(s + 'Foot', ankle, s + 'LowerLeg', size=.3)
            def out(a, m, c, l): u = (c - a).normalized(); d = (m - a) - u * (m - a).dot(u); return m + d.normalized() * l
            self.__dict__['pole' + k] = out(sh, elbow, wrist, 1.6), out(hip, knee, ankle, 2.2)
            bone('ELBOW' + k, out(sh, elbow, wrist, 1.6), 'CHEST', size=.3); bone('FOOT' + k, ankle, 'FLIP' if self.dual else None, size=.9); bone('KNEE' + k, out(hip, knee, ankle, 2.2), 'FLIP' if self.dual else 'ROOT', size=.3)
        bpy.ops.object.mode_set(mode='POSE'); pb = self.pb = o.pose.bones
        for n in pb: n.rotation_mode = 'XYZ' if n.name in ('HIPS', 'CHEST', 'HEAD', 'FOOT_R', 'FOOT_L') else 'QUATERNION'
        for n in ('HIPS', 'CHEST', 'HEAD', 'FOOT_R', 'FOOT_L'): pb[n].rotation_mode = 'YXZ' if n == 'HEAD' else 'XYZ'
        c = pb['HAND_L'].constraints.new('COPY_TRANSFORMS'); c.name = 'LEPAS'; c.target = o; c.subtarget = 'HAND_L_FREE'; c.influence = 0
        if self.dual: pb['FLIP'].rotation_mode = 'XYZ'; c = pb['HEAD'].constraints.new('COPY_ROTATION'); c.name = 'SALTO'; c.target = o; c.subtarget = 'FLIP'; c.mix_mode = 'BEFORE'; c.owner_space = c.target_space = 'POSE'   # kepala tidak mewarisi putaran, jadi salto diberikan lewat sini
        for s, k in (('Right', '_R'), ('Left', '_L')):
            for low, end, goal, pole in (('LowerArm', 'Hand', 'HAND', 'ELBOW'), ('LowerLeg', 'Foot', 'FOOT', 'KNEE')):
                b_ = pb[s + low]; b_.lock_ik_y = b_.lock_ik_z = True; q = b_.constraints.new('IK'); q.target = q.pole_target = o; q.subtarget, q.pole_subtarget = goal + k, pole + k; q.chain_count = 2; q.iterations = 400; q.use_stretch = False
                r = pb[s + end].constraints.new('COPY_ROTATION'); r.target = o; r.subtarget = goal + k
        self._pole_angles(); groups = dict(KENDALI=('HIPS', 'CHEST', 'HEAD', 'WEAPON', 'HAND_L', 'HAND_L_FREE', 'ELBOW_R', 'ELBOW_L', 'FOOT_R', 'FOOT_L', 'KNEE_R', 'KNEE_L', 'ROOT') + (('WEAPON_L', 'FLIP') if self.dual else ()))
        a = arm.collections.new('KENDALI'); m = arm.collections.new('MESIN (jangan disentuh)'); m.is_visible = False
        for n in arm.bones: (a if n.name in groups['KENDALI'] else m).assign(n)
        self.controls = groups['KENDALI']; arm.display_type = 'OCTAHEDRAL'; o.show_in_front = True; shapes = {}
        def shape(kind):
            if kind not in shapes:
                bpy.ops.object.mode_set(mode='OBJECT'); {'ring': lambda: bpy.ops.mesh.primitive_circle_add(vertices=32, radius=1), 'box': lambda: bpy.ops.mesh.primitive_cube_add(size=1), 'ball': lambda: bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=6, radius=1)}[kind](); w = bpy.context.object; w.name = 'bentuk_' + kind; move(w, self.ctl); w.hide_render = True; w.hide_set(True); w.display_type = 'WIRE'; shapes[kind] = w
            return shapes[kind]
        for n, kind, size, col in (('HIPS', 'ring', 1.5, 'THEME09'), ('CHEST', 'ring', 1.35, 'THEME09'), ('HEAD', 'ring', .95, 'THEME09'), ('WEAPON', 'ball', .32, 'THEME01'), ('HAND_L', 'ball', .26, 'THEME03'), ('HAND_L_FREE', 'ball', .2, 'THEME03'), ('ELBOW_R', 'ball', .14, 'THEME04'), ('ELBOW_L', 'ball', .14, 'THEME04'), ('KNEE_R', 'ball', .14, 'THEME04'), ('KNEE_L', 'ball', .14, 'THEME04'), ('FOOT_R', 'box', 1.25, 'THEME03'), ('FOOT_L', 'box', 1.25, 'THEME03')) + ((('WEAPON_L', 'ball', .32, 'THEME01'), ('FLIP', 'ring', 1.9, 'THEME09')) if self.dual else ()):
            w = shape(kind); pb = self.pb = o.pose.bones; pb[n].custom_shape = w; pb[n].use_custom_shape_bone_size = False; pb[n].custom_shape_scale_xyz = (size,) * 3; pb[n].color.palette = col; self.o.data.bones[n].show_wire = True
        bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='OBJECT'); self.pb = o.pose.bones
    def _pole_angles(self):   # cari sudut kutub yang membiarkan pose awal tidak berubah
        self.pb['HAND_L'].constraints['LEPAS'].influence = 1
        want = {n.name: n.bone.matrix_local.copy() for n in self.pb}
        for s in ('Right', 'Left'):
            for low in ('LowerArm', 'LowerLeg'):
                q = self.pb[s + low].constraints['IK']
                def err(a): q.pole_angle = math.radians(a); bpy.context.view_layer.update(); return (self.pb[s + low].matrix.translation - want[s + low].translation).length
                best = min(range(-180, 180, 15), key=err)
                for st in (3, .5, .1): best = min((best + st * i for i in range(-5, 6)), key=err)
                q.pole_angle = math.radians(best); bpy.context.view_layer.update()
                if err(best) > .02: print('KUTUB', s + low, round(err(best), 3))
        self.pb['HAND_L'].constraints['LEPAS'].influence = 1 if self.dual else 0
    def _meshes(self):
        skin, shirt, pants, boot = material('Kulit', (.66, .5, .4)), material('Baju', (.62, .63, .68)), material('Celana', (.3, .33, .42)), material('Sepatu', (.12, .12, .15)); self.parts = {}
        for n, z in S.items():
            bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = n; move(o, self.body); o.data.transform(Matrix.Diagonal((z[0], z[2], z[1], 1))); m = o.modifiers.new('b', 'BEVEL'); m.width = .16 if n == 'Head' else .06; m.segments = 3
            o.data.materials.append(skin if n == 'Head' or 'Hand' in n else boot if 'Foot' in n else pants if 'Leg' in n or n == 'LowerTorso' else shirt); src = {'LowerTorso': 'HIPS', 'UpperTorso': 'CHEST', 'Head': 'HEAD'}.get(n, n)
            self._child(o, src, self.rest[n]); o.hide_select = True; self.parts[n] = o
        old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{MODELS}/{self.tool}.glb'); self.weapon = [o for o in bpy.data.objects if o not in old and o.type == 'MESH']; off = Matrix.Translation(b(GRIP[self.tool])); hand = Matrix.Translation(self.rest['RightHand'].translation)
        self.glb = {o.name: o.matrix_world.copy() for o in self.weapon} if self.dual else {}
        for o in self.weapon: w = o.matrix_world.copy(); move(o, self.weap); self._child(o, 'WEAPON', hand @ off @ w); o.hide_select = True
        if self.dual:   # belati kiri = salinan yang ikut tangan kiri (di game: Model OffHand dilas ke LeftHand dengan offset yang sama)
            self.weapon_l = []; hl = self.rest['LeftHand'].translation - self.rest['RightHand'].translation
            for o in self.weapon: c = o.copy(); c.name = o.name + '_Kiri'; self.weap.objects.link(c); self._child(c, 'WEAPON_L', Matrix.Translation(hl) @ hand @ off @ self.glb[o.name]); c.hide_select = True; self.weapon_l.append(c)
        face = bpy.data.meshes.new('Mata'); v = [(x + dx, .595, z) for x in (-.22, .22) for dx, z in ((-.06, .0), (.06, .0), (.06, .2), (-.06, .2))]; face.from_pydata(v, [], [(0, 1, 2, 3), (4, 5, 6, 7)]); e = bpy.data.objects.new('Mata', face); self.body.objects.link(e); face.materials.append(boot); self._child(e, 'HEAD', self.rest['Head']); e.hide_select = True   # tanda arah hadap
    def _child(self, o, bone, world):
        o.parent = self.o; o.parent_type = 'BONE'; o.parent_bone = bone; r = self.o.data.bones[bone]; o.matrix_parent_inverse = Matrix.Identity(4); o.matrix_basis = (r.matrix_local @ Matrix.Translation((0, r.length, 0))).inverted() @ world

    # ---- menaruh kendali ----
    def shoulder(self, s, d): self.pb[s + 'UpperArm'].location = self.o.data.bones[s + 'UpperArm'].matrix_local.to_3x3().inverted() @ V(d)   # geser bahu dari torso (kanan, depan, atas; stud): lengan bisa ke depan dada tanpa masuk ke badan
    def hip(self, s, d): self.pb[s + 'UpperLeg'].location = self.o.data.bones[s + 'UpperLeg'].matrix_local.to_3x3().inverted() @ V(d)   # geser pangkal kaki dari pinggul (kanan, depan, atas; stud): pinggul tidak perlu turun atau miring supaya kaki sampai
    def world(self, n, m): self.pb[n].matrix = m; bpy.context.view_layer.update()
    def from_parts(self, W, two=1):   # W = isi "W" di berkas .json klip (Roblox) -> semua kendali
        W = {n: to_bl(mat4(m if len(m) == 3 else [[*m[0][k], m[1][k]] for k in range(3)])) for n, m in W.items()}; piv = lambda n: W[n] @ b(J[n][2])
        for s in ('Right', 'Left'): n = s + 'UpperArm'; d = W['UpperTorso'].inverted() @ piv(n) - b(J[n][1]); self.shoulder(s, d if d.length > .02 else (0, 0, 0)); n = s + 'UpperLeg'; d = W['LowerTorso'].inverted() @ piv(n) - b(J[n][1]); self.hip(s, d if d.length > .02 else (0, 0, 0))
        at = lambda n, p: Matrix.Translation(p) @ W[n].to_3x3().to_4x4()
        self.world('HIPS', at('LowerTorso', piv('LowerTorso'))); self.world('CHEST', at('UpperTorso', piv('UpperTorso'))); self.world('HEAD', at('Head', piv('Head'))); self.world('WEAPON', W['RightHand'])
        if self.dual: two = 0; self.world('WEAPON_L', W['LeftHand'])
        self.pb['HAND_L'].constraints['LEPAS'].influence = 0; self.world('HAND_L', at('LeftHand', piv('LeftHand'))); self.world('HAND_L_FREE', at('LeftHand', piv('LeftHand'))); self.pb['HAND_L'].constraints['LEPAS'].influence = 1 - two
        for s, k in (('Right', '_R'), ('Left', '_L')):
            self.world('FOOT' + k, at(s + 'Foot', piv(s + 'Foot')))
            for up, lo, end, n, l in (('UpperArm', 'LowerArm', 'Hand', 'ELBOW', 1.6), ('UpperLeg', 'LowerLeg', 'Foot', 'KNEE', 2.2)):
                a, m, c = (piv(s + q) for q in (up, lo, end)); u = (c - a).normalized(); d = (m - a) - u * (m - a).dot(u); self.aim(s + lo, n + k, a, c, m, l)
    def aim(self, low, pole, a, c, joint, l):   # taruh kutub supaya siku/lutut jatuh di `joint`
        u = (c - a).normalized(); flat = lambda v: (v - u * v.dot(u)).normalized(); want = d = flat(joint - a)
        for _ in range(6):
            self.world(pole, Matrix.Translation(joint + d * l)); got = flat(self.pb[low].head - a); e = math.atan2(u.dot(got.cross(want)), got.dot(want))
            if abs(e) < .01: break
            d = Quaternion(u, e) @ d
    def sample(self):   # kendali -> letak tiap bagian (Roblox) untuk diekspor
        dg = bpy.context.evaluated_depsgraph_get(); dg.update(); W = {n: to_rb(o.evaluated_get(dg).matrix_world) for n, o in self.parts.items()}; miss = {}
        pb = self.o.evaluated_get(dg).pose.bones
        for s, k in (('Right', '_R'), ('Left', '_L')): miss['tangan' + k] = (pb[s + 'LowerArm'].tail - pb['HAND' + k].head).length; miss['kaki' + k] = (pb[s + 'LowerLeg'].tail - pb['FOOT' + k].head).length
        return W, miss
