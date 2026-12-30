# Panggung animasi: rancangan (clips/<Archetype>/<Klip>.py) atau klip lama (<Klip>.json) -> blend/<Archetype>/<Klip>.blend yang bisa diputar & diubah di Blender.
#   bash stage/run.sh <Klip>            buat .blend + ekspor + video preview + pemeriksaan
#   bash stage/run.sh --export <Klip>   sesudah .blend diubah tangan: ekspor lagi TANPA membuat ulang (ubahan user aman)
import importlib.util, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from rig import *
from weapons import TRAIL, blend, design, tool_of
def way(yaw, pitch): y, p = math.radians(yaw), math.radians(pitch); return V((-math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), math.sin(p)))   # yaw + = kiri, pitch + = naik
def curves(idb):
    a = idb.animation_data; return [f for l in a.action.layers for st in l.strips for cb in st.channelbags if cb.slot == a.action_slot for f in cb.fcurves]

class Keys:   # menulis kunci. t = bingkai (60 fps). Tiap kendali boleh punya waktu sendiri: badan dulu, senjata menyusul.
    def __init__(self, rig, end): self.r, self.end, self.q = rig, end, {}; self.wf = []; self.hands, self.gr, self.kept = {}, {}, []
    def _put(self, n, f, **v):
        p = self.r.pb[n]
        for k, x in v.items(): setattr(p, k, x); p.keyframe_insert(k, frame=f, group=n)
    def idle(self, frames):   # semua kendali = pose diam yang sekarang terpasang
        r = self.r; self.home = {n: r.pb[n].matrix_basis.copy() for n in r.controls}; self.home_chest = r.parts['UpperTorso'].matrix_world.inverted() @ r.pb['WEAPON'].matrix; self.home_rot = r.pb['WEAPON'].matrix.to_3x3().normalized()
        self.home_sh = {s: r.pb[s + 'UpperArm'].location.copy() for s in ('Right', 'Left')}; self.home_hip = {s: r.pb[s + 'UpperLeg'].location.copy() for s in ('Right', 'Left')}; self.sh = getattr(self, 'sh', False) or any(v.length > .02 for v in (*self.home_sh.values(), *self.home_hip.values()))
        for f in frames: self.rest(f)
    def rest(self, f, only=None, shift=(0, 0, 0)):
        for n in only or self.r.controls:
            if n in ('ROOT', 'FLIP'): continue
            l, q, _ = self.home[n].decompose(); l = l + V(shift) if n[:4] == 'FOOT' else l; self._rot(n, f, q); self._put(n, f, location=l)
        if self.sh and not only:
            for s, l in self.home_sh.items(): self._put(s + 'UpperArm', f, location=l)
            for s, l in self.home_hip.items(): self._put(s + 'UpperLeg', f, location=l)
    def shoulder(self, f, right, left): self.r.shoulder('Right', right); self.r.shoulder('Left', left); [self._put(s + 'UpperArm', f, location=self.r.pb[s + 'UpperArm'].location.copy()) for s in ('Right', 'Left')]   # geser bahu (kanan, depan, atas), maks +-0,4 stud
    def loose(self, end, arm=.47, leg=.34, every=4, home=None):
        # Limb lepas (user 2026-12-24): pangkal lengan & kaki bergeser MENUJU tangan / telapaknya, jadi torso tidak ditarik miring. Panggil paling akhir. Lengan & bahu dicari led.py (pengganti asisten pose untuk klip ini).
        sc = bpy.context.scene; r = self.r; pb = r.pb; J_ = r.o.data.bones; out = []
        for f in sorted({*range(0, end + 1, every), *self.wf, end}):
            sc.frame_set(f); w = 1 if home is None else max(0, min(1, (home - f) / 12)); w = w * w * (3 - 2 * w)
            for s, k, x in (('Right', '_R', 1), ('Left', '_L', -1)):
                H_ = pb['HIPS'].matrix; at = lambda M, holder, n: M @ (J_[holder].matrix_local.inverted() @ J_[n].matrix_local.translation)
                g = H_.to_3x3().inverted() @ (pb['FOOT' + k].matrix.translation - at(H_, 'HIPS', s + 'UpperLeg')); q = V((g.x, g.y, 0)) * .55; q = q * (leg / q.length) if q.length > leg else q
                out.append((s, f, q, w))
        for s, f, q, w in out: n = s + 'UpperLeg'; self._put(n, f, location=(J_[n].matrix_local.to_3x3().inverted() @ q) * w + self.home_hip[s] * (1 - w))
        self.arm = arm; self.sh = True
        for f in (0, end):
            sc.frame_set(f)
            for s in ('Right', 'Left'): n = s + 'UpperArm'; self._put(n, f, location=pb[n].location.copy() if f == 0 or home else (0, 0, 0))
    def _rot(self, n, f, q):
        p = self.r.pb[n]
        if p.rotation_mode == 'QUATERNION':
            if n in self.q and self.q[n].dot(q) < 0: q = -q
            self.q[n] = q.copy(); self._put(n, f, rotation_quaternion=q)
        else: self._put(n, f, rotation_euler=q.to_euler(p.rotation_mode))
    def body(self, n, f, rot=None, loc=None):   # rot = (pitch, yaw, roll) derajat; loc = (kanan, depan, atas) dari berdiri tegak
        if rot: self._put(n, f, rotation_euler=[math.radians(x) for x in (rot[0], rot[2], rot[1])])
        if loc: self._put(n, f, location=loc)
    def foot(self, side, f, pos, yaw=0, pitch=0):   # letak telapak di DUNIA (tidak ikut terbawa saat badan melaju)
        n = 'FOOT_' + side; h = self.r.o.data.bones[n].matrix_local.translation; a = math.radians(abs(pitch)); up = .262 * math.cos(a) + .5 * math.sin(a) - .262
        self._put(n, f, location=(pos[0] - h.x, pos[1] - h.y, pos[2] + up), rotation_euler=(math.radians(pitch), 0, math.radians(yaw)))
    def travel(self, a, b_, dist, power=2):   # laju badan = Motion di Config (dikerjakan kode game, tidak ikut diekspor)
        for f in range(a, b_ + 1): self._put('ROOT', f, location=(0, dist * (1 - (1 - (f - a) / (b_ - a)) ** power), 0))
    def weapon(self, f, hand, dir, edge=None, plane=None, roll=0, n='WEAPON'):   # hand = letak tangan kanan dari pusat dada; dir = (yaw, pitch) DUNIA; mata bilah menghadap arah maju di bidang ayunan `plane`
        self.wf.append((f, n) if self.r.dual else f); self.hands[f] = hand; bpy.context.scene.frame_set(f); r = self.r; T = r.parts['UpperTorso'].matrix_world; y = way(*dir); e = plane.cross(y) if plane else V(edge); e = (e - y * e.dot(y)).normalized(); z = -e; x = y.cross(z)
        m = Matrix((x, y, z)).transposed() @ Matrix.Rotation(math.radians(roll), 3, 'Y'); m = r.pb['FLIP'].matrix.to_3x3() @ m if r.dual else m; r.pb[n].matrix = Matrix.Translation(T @ V(hand)) @ m.to_4x4(); l, q, _ = r.pb[n].matrix_basis.decompose(); self._rot(n, f, q); self._put(n, f, location=l)
    def carry(self, f, hand, dir):   # jalan pulang: genggaman sudah seperti pose diam, hanya arahnya yang belum (tidak ada putaran percuma di gagang)
        self.wf.append(f); bpy.context.scene.frame_set(f); r = self.r; T = r.parts['UpperTorso'].matrix_world; m = self.home_rot.col[1].rotation_difference(way(*dir)).to_matrix() @ self.home_rot; r.pb['WEAPON'].matrix = Matrix.Translation(T @ V(hand)) @ m.to_4x4(); l, q, _ = r.pb['WEAPON'].matrix_basis.decompose(); self._rot('WEAPON', f, q); self._put('WEAPON', f, location=l)
    def glide(self, f, hand): self.hands[f] = hand   # klip limb lepas: hanya letak tangan; arah kapak mengalir lewat putaran terpendek ke pose kunci berikutnya (jalan pulang tanpa berputar-putar)
    def over(self, f, hand, deg, yaw=0):   # jalan pulang lewat ATAS kepala: pose diam diputar maju `deg` derajat di bidang tegak (0 = di bahu, 180 = kebalikannya), lalu `yaw` (+ = kiri)
        self.wf.append(f); bpy.context.scene.frame_set(f); r = self.r; T = r.parts['UpperTorso'].matrix_world; m = Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(-deg), 3, 'X') @ self.home_rot; r.pb['WEAPON'].matrix = Matrix.Translation(T @ V(hand)) @ m.to_4x4(); l, q, _ = r.pb['WEAPON'].matrix_basis.decompose(); self._rot('WEAPON', f, q); self._put('WEAPON', f, location=l)
    def left(self, f, hand, dir, **kw): self.weapon(f, hand, dir, n='WEAPON_L', **kw)   # Dual Dagger: belati kiri; arah = terhadap badan tegak (ikut salto)
    def flip(self, f, deg, up=0, fwd=0): self._put('FLIP', f, rotation_euler=(math.radians(deg), 0, 0), location=(0, fwd, up))   # Dual Dagger: salto (+ = ke belakang) & tinggi lompatan
    def knee(self, side, f, pos): n = 'KNEE_' + side; self._put(n, f, location=V(pos) - self.r.o.data.bones[n].matrix_local.translation)   # lutut mengarah ke titik ini
    def keep(self, f):   # senjata & lengan tetap seperti di bingkai 0 terhadap dada (sambungan combo: hanya badan yang mengumpul tenaga)
        self.kept.append(f); bpy.context.scene.frame_set(0)
        for s in ('Right', 'Left') if self.sh else (): self._put(s + 'UpperArm', f, location=self.r.pb[s + 'UpperArm'].location.copy())
        for n in ('WEAPON', 'HAND_L', 'ELBOW_R', 'ELBOW_L') + (('WEAPON_L',) if self.r.dual else ()): l, q, _ = self.r.pb[n].matrix_basis.decompose(); self._rot(n, f, q); self._put(n, f, location=l)
    def grips(self, f): k = sorted(self.gr) or [0]; return float(np.interp(f, k, [self.gr.get(i, .8) for i in k]))
    def grip(self, f, back): self.gr[f] = back; l = self.home['HAND_L'].translation; self._put('HAND_L', f, location=(l.x, -back, l.z))   # tangan kiri bergeser di gagang
    def elbow(self, side, f, pos): n = 'ELBOW_' + side; h = self.r.o.data.bones[n].matrix_local.translation - self.r.rest['UpperTorso'].translation; self._put(n, f, location=V(pos) - h)   # siku mengarah ke titik ini (ruang dada)
    def left_free(self, f, on): c = self.r.pb['HAND_L'].constraints['LEPAS']; c.influence = on; c.keyframe_insert('influence', frame=f)
    def finish(self):
        for c in curves(self.r.o):
            for k in c.keyframe_points: k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
            if 'ROOT' in c.data_path:
                for k in c.keyframe_points: k.interpolation = 'LINEAR'
            c.update()
def plane(a, b_, c): n = (way(*a).cross(way(*b_)).normalized() + way(*b_).cross(way(*c)).normalized()); return n.normalized()

def look(name, pos, at, lens, col): c = bpy.data.objects.new(name, bpy.data.cameras.new(name)); col.objects.link(c); c.location = pos; c.rotation_euler = (V(at) - V(pos)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; return c
def scene(rig, end, beats):
    sc = rig.sc; k = coll('PANGGUNG'); sc.frame_start, sc.frame_end = 0, end; sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = 640, 480
    bpy.ops.mesh.primitive_plane_add(size=80); g = bpy.context.object; g.name = 'Lantai'; move(g, k); g.data.materials.append(material('Lantai', (.13, .15, .17), .9)); g.hide_select = True; gm = material('Garis', (.2, .225, .25), .9)
    for i in range(-10, 11, 2):
        for ax in (0, 1): bpy.ops.mesh.primitive_plane_add(size=1, location=(i, 0, .004) if ax else (0, i, .004)); o = bpy.context.object; o.scale = (.03, 20, 1) if ax else (20, .03, 1); move(o, k); o.data.materials.append(gm); o.hide_select = True; o.name = 'Garis'
    w = bpy.data.worlds.new('Langit'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.17, .19, .22, 1)
    for n, e, r, c in (('Matahari', 3, (.7, .25, .5), (1, .96, .9)), ('Tepi', 2.2, (-1.0, .2, -.5), (.7, .8, 1))): l = bpy.data.objects.new(n, bpy.data.lights.new(n, 'SUN')); l.data.energy = e; l.data.color = c; l.rotation_euler = r; k.objects.link(l); l.hide_select = True
    cams = [look('KameraPemain', (2.6, -9.5, 6.3), (.3, 3.5, 2.7), 30, k), look('KameraSamping', (12, 1.6, 3.6), (0, 1.2, 3.1), 30, k), look('KameraSerong', (-6.5, 9.8, 4.8), (0, 1.0, 3.0), 30, k)]; sc.camera = cams[0]
    ikut = bpy.data.objects.new('IkutBadan', None); k.objects.link(ikut); ikut.hide_select = True; c = ikut.constraints.new('COPY_LOCATION'); c.target = rig.o; c.subtarget = 'ROOT'   # kamera ikut maju seperti di game
    for q in cams: q.parent = ikut
    for n, f in beats.items(): sc.timeline_markers.new(n, frame=f)
    return cams

def trail(rig, beats, life=9, side=''):   # jejak tebasan untuk PREVIEW saja; di game tetap Trail/Partikel Roblox
    if rig.dual and not side: trail(rig, beats, life, 'L')   # belati kiri: penanda SwishL & OffL
    on, off = ('Swish' + side, 'Off' + side)
    if rig.tool not in TRAIL or on not in beats: return
    sc = rig.sc; k = bpy.data.collections.get('VFX_PREVIEW') or coll('VFX_PREVIEW'); a, b_ = map(V, TRAIL[rig.tool]); step = .125; n = round((beats[off] - beats[on]) / step) + 1; vs, uv = [], []; hand = 'WEAPON_L' if side else 'WEAPON'; hc = Matrix.Translation(rig.rest['LeftHand' if side else 'RightHand'].translation)
    bone = rig.o.data.bones[hand].matrix_local.inverted() @ hc
    for i in range(n):
        f = beats[on] + i * step; sc.frame_set(int(f), subframe=f % 1); M = rig.pb[hand].matrix @ bone
        for j in range(7): vs.append(M @ a.lerp(b_, j / 6)); uv.append((f, j / 6))
    m = bpy.data.meshes.new('Jejak'); m.from_pydata(vs, [], [(i * 7 + j, i * 7 + j + 1, i * 7 + j + 8, i * 7 + j + 7) for i in range(n - 1) for j in range(6)]); l = m.uv_layers.new(name='UVMap')
    for p in m.polygons:
        for q in p.loop_indices: l.data[q].uv = uv[m.loops[q].vertex_index]
    o = bpy.data.objects.new('Jejak', m); k.objects.link(o); o.hide_select = True; o.visible_shadow = False
    t = bpy.data.materials.new('Jejak'); t.use_nodes = True; t.surface_render_method = 'BLENDED'; t.use_backface_culling = False; nt = t.node_tree; nt.nodes.clear(); m.materials.append(t); N = lambda typ, **kw: [x := nt.nodes.new(typ), [setattr(x, q, v) for q, v in kw.items()]][0]; L = nt.links.new
    def op(o_, *xs, clamp=False):
        x = N('ShaderNodeMath', operation=o_, use_clamp=clamp)
        for i, y in enumerate(xs):
            if hasattr(y, 'links'): L(y, x.inputs[i])
            else: x.inputs[i].default_value = y
        return x.outputs[0]
    now = N('ShaderNodeValue'); now.name = 'Sekarang'; now.outputs[0].default_value = 0; now.outputs[0].keyframe_insert('default_value', frame=0); now.outputs[0].default_value = sc.frame_end; now.outputs[0].keyframe_insert('default_value', frame=sc.frame_end)
    for c in curves(nt):
        for q in c.keyframe_points: q.interpolation = 'LINEAR'
    s = N('ShaderNodeSeparateXYZ'); L(N('ShaderNodeUVMap').outputs[0], s.inputs[0]); u, v = s.outputs[0], s.outputs[1]; age = op('DIVIDE', op('SUBTRACT', now.outputs[0], u), life); born = op('GREATER_THAN', age, 0)
    co = N('ShaderNodeCombineXYZ'); L(op('MULTIPLY', u, .16), co.inputs[0]); L(op('MULTIPLY', v, 5), co.inputs[1]); z = N('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = 1.6; L(co.outputs[0], z.inputs['Vector'])
    keep = op('MULTIPLY', op('SUBTRACT', op('ADD', op('MULTIPLY', v, .8), op('MULTIPLY', z.outputs[0], .7)), op('MULTIPLY', age, 1.25)), 5, clamp=True)   # terkikis dari sisi dalam, bukan memudar serempak
    alpha = op('MULTIPLY', op('MULTIPLY', keep, born), op('SUBTRACT', 1.0, age, clamp=True), clamp=True); ramp = N('ShaderNodeValToRGB'); L(v, ramp.inputs[0]); ramp.color_ramp.elements[0].color = (.32, .4, .5, 1); ramp.color_ramp.elements[1].color = (1, .97, .9, 1)
    em, tr, mix, out = N('ShaderNodeEmission'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'), N('ShaderNodeOutputMaterial'); em.inputs[1].default_value = 1.6; L(ramp.outputs[0], em.inputs[0]); L(op('MULTIPLY', alpha, .85), mix.inputs[0]); L(tr.outputs[0], mix.inputs[1]); L(em.outputs[0], mix.inputs[2]); L(mix.outputs[0], out.inputs[0])

NOTE = '''CARA PAKAI (panel ini hanya catatan)
- SPASI = putar / jeda.  Panah kiri/kanan = maju mundur 1 bingkai.
- Tab Layout = satu tampilan bebas (putar: tombol tengah tetikus, dekat/jauh: roda).
- Tab Animation = kiri kamera pemain, kanan bebas.
- Mengubah pose: tab Animation, klik lingkaran/bola berwarna pada badan, G = geser, R = putar, I = simpan kunci.
  Kuning/merah: WEAPON membawa kedua tangan. HAND_L menggeser tangan kiri di gagang. FOOT = telapak. Bola kecil = arah siku & lutut.
- Koleksi VFX_PREVIEW bisa dimatikan (ikon mata) untuk menilai gerakan tanpa efek.
- Sesudah mengubah: Ctrl+S, lalu minta Claude "ekspor klip ini".  JANGAN minta "buat ulang", itu menimpa ubahanmu.
'''
def layout(rig):   # buka file (klik dua kali) = langsung siap ditonton. Ruang kerja aktif tidak bisa diganti tanpa jendela, jadi Layout dan Animation sama-sama disiapkan
    bpy.data.texts.new('BACA DULU').write(NOTE); bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = rig.o; rig.o.select_set(True)
    for name in ('Layout', 'Animation'):
        s = bpy.data.screens.get(name)
        for i, a in enumerate(sorted([a for a in s.areas if a.type == 'VIEW_3D'], key=lambda a: a.x) if s else []):
            sp = a.spaces[0]; sp.shading.type = 'MATERIAL'; sp.shading.use_scene_lights = sp.shading.use_scene_world = True; sp.lens = 45; o = sp.overlay; o.show_floor = o.show_axis_x = o.show_axis_y = o.show_cursor = o.show_extras = o.show_relationship_lines = False; o.show_bones = name == 'Animation'; o.show_outline_selected = False; r = sp.region_3d
            if name == 'Animation' and i == 0: r.view_perspective = 'CAMERA'; o.show_overlays = False
            else: r.view_perspective = 'PERSP'; r.view_location = (0, 1.6, 2.5); r.view_distance = 17; r.view_rotation = (V((8, 7, 3.2))).to_track_quat('Z', 'Y')
        for a in s.areas if s else ():
            if a.type == 'DOPESHEET_EDITOR': a.spaces[0].dopesheet.show_only_selected = False

def export(rig_o, name):   # .blend -> .json (pose_check, pose_sheet) dan .rbxmx (diunggah), format sama dengan pose_kit
    sc = bpy.context.scene; F = []; worst = {}; P = {n: bpy.data.objects[n] for n in S}
    for f in range(sc.frame_start, sc.frame_end + 1):
        sc.frame_set(f); root = Matrix.Translation(rig_o.pose.bones['ROOT'].matrix.translation).inverted(); W = {n: to_rb(root @ o.matrix_world) for n, o in P.items()}; pb = rig_o.pose.bones; R0 = {n: m.to_3x3().normalized() for n, m in W.items()}
        for s, k in (('Right', '_R'), ('Left', '_L')):
            for q, d in (('tangan' + k, (pb[s + 'LowerArm'].tail - pb['HAND' + k].matrix.translation).length), ('kaki' + k, (pb[s + 'LowerLeg'].tail - pb['FOOT' + k].matrix.translation).length)): worst[q] = max(worst.get(q, (0, 0)), (round(d, 3), f))
        piv = W['LowerTorso'] @ V((0, -.2, 0)); pel = piv - V((0, HIP_Y - 1, 0)); T = {n: (R0[J[n][0]].transposed() if J[n][0] in R0 else Matrix.Identity(3)) @ R0[n] for n in S}
        F.append(dict(t=round(f / FPS, 4), pelvis=[round(x, 4) for x in pel], T={n: np.array(m) for n, m in T.items()}, W={n: (np.array(R0[n]), np.array(W[n].translation)) for n in S}, two=round(1 - pb['HAND_L'].constraints['LEPAS'].influence, 3)))
    sys.path.insert(0, f'{ANIM}/source'); from clip_io import save; print('EKSPOR', name, len(F), 'bingkai; tangan/kaki tidak sampai (stud, bingkai):', {k: v for k, v in worst.items() if v[0] > .03} or 'tidak ada'); save(name, F, bool(sc.get('loop')), size=S)

def render(out, cam, step):   # satu kamera per proses (run.sh menjalankan ketiganya bersamaan)
    sc = bpy.context.scene; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92; sc.eevee.taa_render_samples = 8; sc.frame_step = int(step); sc.camera = bpy.data.objects['Kamera' + cam]; sc.render.filepath = f'{out}/{cam}_'; bpy.ops.render.render(animation=True)

if __name__ == '__main__':
    mode, name, *rest = sys.argv[sys.argv.index('--') + 1:]; path = blend(name)
    if mode == 'build':
        bpy.ops.wm.read_factory_settings(use_empty=False)
        for o in list(bpy.data.objects): bpy.data.objects.remove(o)
        for c in list(bpy.data.collections): bpy.data.collections.remove(c)
        src = design(name)
        if os.path.exists(src):
            sp = importlib.util.spec_from_file_location('klip', src); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); r = Rig(m.TOOL); K = Keys(r, m.END); r.from_parts(json.load(open(f'{ANIM}/{getattr(m, 'HOME', m.TOOL + 'Idle')}.json'))['frames'][0]['W']); K.idle(()); home, rot, hsh, hhip = K.home, K.home_rot, K.home_sh, K.home_hip
            if getattr(m, 'START', None):   # sambungan combo: mulai dari pose klip sebelumnya di detik CancelAt-nya
                F = json.load(open(f'{ANIM}/{m.START[0]}.json'))['frames']; r.from_parts(min(F, key=lambda f: abs(f['t'] - m.START[1]))['W'])
            K.idle((0,)); K.home, K.home_rot, K.home_sh, K.home_hip = home, rot, hsh, hhip; K.start = {n: tuple(x) for n, x in (('R', r.pb['FOOT_R'].matrix.translation), ('L', r.pb['FOOT_L'].matrix.translation))}; m.motion(K); K.finish(); from relax import Relax, RelaxDual; led = getattr(K, 'arm', 0); from led import Led; Led(r, m.END, led, getattr(m, 'GROUND', .08), getattr(m, 'MARGIN', 0), getattr(m, 'SPAN', None)).run([(f, K.hands[f], K.grips(f)) for f in sorted(K.hands)], getattr(m, 'ANCHOR', None), gap=getattr(m, 'GAP', 7), kept=() if 'Idle' in name else sorted({0, m.END, *K.kept})) if led else (RelaxDual if r.dual else Relax)(r, getattr(m, 'GROUND', .08)).run(K.wf, m.END, **(dict(exact=m.EXACT) if hasattr(m, 'EXACT') else {}), **(dict(extra=m.EXTRA) if hasattr(m, 'EXTRA') else {})); beats, end = m.BEATS, m.END
        else:   # klip lama: ditonton apa adanya (satu kunci per bingkai)
            d = json.load(open(f'{ANIM}/{name}.json')); tool = tool_of(name); r = Rig(tool); K = Keys(r, len(d['frames']) - 1); end = K.end; beats = {}
            for f, fr in enumerate(d['frames']): r.from_parts(fr['W'], fr.get('two', 1)); K.home = {n: r.pb[n].matrix_basis.copy() for n in r.controls}; K.rest(f); K.left_free(f, 1 - fr.get('two', 1))
            K.finish()
        scene(r, end, beats); trail(r, beats); layout(r); r.sc.frame_set(0); os.makedirs(os.path.dirname(path), exist_ok=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=path)
        if os.path.exists(src): export(r.o, name)
    else:
        bpy.ops.wm.open_mainfile(filepath=path)
        if mode == 'export': export(bpy.data.objects['R15'], name)
        if mode == 'render': render(*rest)
