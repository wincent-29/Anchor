# Pratinjau: blender --background --python cutlass_lunge_preview.py -- <folder hasil> <side|player> [frame uji, dipisah koma]
# VFX di sini hanya gambaran; di game dibuat dengan Trail / ParticleEmitter / Beam.
import bpy, json, math, os, random, sys
from mathutils import Matrix, Vector, noise
HERE = os.path.dirname(os.path.abspath(__file__)); arg = sys.argv[sys.argv.index('--') + 1:]; OUT = arg[0]
D = json.load(open(f'{HERE}/../CutlassLunge.json')); F = D['frames']; B = D['beats']; FPS = D['fps']; random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
fr = lambda t: t * FPS + 1
def mat(name, col, emit=0, alpha=1, rough=.8, metal=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Alpha'].default_value = alpha
    if emit: b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = emit
    return m
def mesh(name, v, f, m):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(m); o = bpy.data.objects.new(name, me); S.collection.objects.link(o); return o
def box(name, s, m, bev=.06):
    x, y, z = (k / 2 for k in s); v = [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    o = mesh(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)
    if bev: k = o.modifiers.new('b', 'BEVEL'); k.width = bev; k.segments = 2
    return o
def key(o, path, f, v, interp=None):
    setattr(o, path, v); o.keyframe_insert(path, frame=f)
skin, shirt, pants, boot = mat('skin', (.72, .46, .3)), mat('shirt', (.78, .74, .64)), mat('pants', (.13, .17, .25)), mat('boot', (.1, .06, .04)); sash = mat('sash', (.45, .05, .05))
pick = lambda n: skin if n in ('Head', 'LeftHand', 'RightHand') else boot if 'Foot' in n or 'LowerLeg' in n else pants if 'Leg' in n else sash if n == 'LowerTorso' else shirt
W = lambda f, n: C @ Matrix((*f['W'][n], (0, 0, 0, 1)))
body = {n: box(n, s, pick(n)) for n, s in D['size'].items()}
for o in body.values(): o.rotation_mode = 'QUATERNION'
# Cutlass greybox: bilah melengkung tipis sepanjang -Z tangan
steel, brass = mat('steel', (.62, .66, .7), rough=.28, metal=.9), mat('brass', (.5, .33, .1), rough=.45, metal=.8)
prof = []
for i in range(13):
    k = i / 12; y = .32 * k * k; w = .2 + .06 * math.sin(k * math.pi) if i < 10 else .2 * (12 - i) / 3 + .01
    prof.append((-.5 - 3.1 * k, y - w, y + w * .7))
v, f = [], []
for z, lo, hi in prof: v += [(0, lo, z), (.06, (lo + hi) / 2 + .05, z), (0, hi, z), (-.06, (lo + hi) / 2 + .05, z)]
for i in range(12):
    for j in range(4): a, b = i * 4 + j, i * 4 + (j + 1) % 4; f.append((a, b, b + 4, a + 4))
blade = mesh('Blade', v, f, steel); guard = box('Guard', (.5, .9, .14), brass, .05); hilt = box('Hilt', (.22, .22, .9), boot, .04)
for o in (blade, guard, hilt): o.rotation_mode = 'QUATERNION'
def put(o, m, f):
    l, r, s = m.decompose(); o.location, o.rotation_quaternion = l, r; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
tips = []
for i, fr_ in enumerate(F):
    for n, o in body.items(): put(o, W(fr_, n), i + 1)
    g = W(fr_, 'RightHand') @ Matrix.Translation((0, -.158, 0)); put(blade, g, i + 1); put(guard, g @ Matrix.Translation((0, 0, -.48)), i + 1); put(hilt, g, i + 1); tips.append((g @ Vector((0, .3, -3.5)), g @ Vector((0, 0, -.6))))
# Panggung + boneka latihan
sand = mat('sand', (.62, .5, .33)); mesh('Ground', [(-60, -40, 0), (60, -40, 0), (60, 60, 0), (-60, 60, 0)], [(0, 1, 2, 3)], sand)
for y in range(-12, 40, 4): box(f'Mark{y}', (6, .02, .12), mat('mk', (.5, .39, .25)), 0).matrix_world = C @ Matrix.Translation((0, .012, -y))
wood, sack, sack2 = mat('wood', (.28, .16, .08)), mat('sack', (.5, .38, .2)), mat('sack2', (.55, .42, .24))
HITS = [(B[k], x) for k, x in (('Hit', 2.3), ('Hit2', -1.9), ('Hit3', -2.3))]; spots = []
for i, (t, x) in enumerate(HITS):  # tiga musuh sebaris, kena berurutan
    f = F[round(t * FPS)]; pos = Vector((x, f['travel'] + (2.6, 3.2, 1.6)[i], 0)); spots.append(pos)
    d = bpy.data.objects.new('Dummy', None); S.collection.objects.link(d); d.location = pos
    for s, p, m in (((.5, 5, .5), (0, 2.5, 0), wood), ((1.7, 2.3, 1.1), (0, 3.2, 0), sack), ((3.2, .35, .35), (0, 4, 0), wood), ((1, 1, 1), (0, 5, 0), sack2)):
        o = box('dm', s, m, .12); o.parent = d; o.matrix_local = C @ Matrix.Translation(p)
    sd = 1 if x > 0 else -1
    for dt, a in ((0, 0), (.02, -.04), (.1, -.5), (.3, .2), (.48, -.1), (.68, 0)): key(d, 'rotation_euler', fr(t + dt), (a, -a * -.7 * sd, 0))
def pop(o, t0, dur, s0, s1, fade=0):  # muncul, membesar, hilang
    key(o, 'scale', fr(t0) - 1, (0, 0, 0)); key(o, 'scale', fr(t0), s0); key(o, 'scale', fr(t0 + dur * .3), s1); key(o, 'scale', fr(t0 + dur), (s1[0] * fade, s1[1] * fade, s1[2] * fade))
white, pale = mat('flash', (.95, .97, 1), 7), mat('streak', (.8, .9, 1), 2.6, .75)
# Busur tebasan: permukaan yang disapu bilah, terang di ujung, menipis dan hilang dari ekor
a, b = int(1.0 * FPS), round(1.31 * FPS); N = 5
def cr(p0, p1, p2, p3, t): return .5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3)
def edge(i, t, k): return cr(*(tips[i + j][1].lerp(tips[i + j][0], k) for j in (-1, 0, 1, 2)), t)
arc = mat('arc', (.82, .9, 1), 1.1, .3)
for i in range(a, b):
    wide = lambda g: math.sin(min(1, g * 1.25 + .05) * math.pi * .5) * (1 if g < .88 else max(0, 1 - (g - .88) * 8))
    for size, m, life in ((.7, arc, 8), (.13, pale, 9)):
        v = []
        for n in range(N + 1): v += [edge(i, n / N, 1 - size * wide((i - a + n / N) / (b - a)))[:], edge(i, n / N, 1.02)[:]]
        o = mesh('arc', v, [(2 * n, 2 * n + 1, 2 * n + 3, 2 * n + 2) for n in range(N)], m)
        for f_, h in ((1, True), (i + 2, False), (i + 2 + life, True)): o.hide_render = h; o.keyframe_insert('hide_render', frame=f_)
for x, z, lag in ((.9, 3.6, 2), (-.8, 4.2, 4), (.6, 1.5, 3)):  # garis angin tipis di sisi badan
    for i in range(a, round(B['DashEnd'] * FPS)):
        y0, y1 = F[i]['travel'] - .8, F[i + 1]['travel'] - .8
        o = mesh('wind', [(x, y0, z), (x, y1, z), (x, y1, z - .05), (x, y0, z - .05)], [(0, 1, 2, 3)], pale)
        for f_, h in ((1, True), (i + 2, False), (i + 5 + lag, True)): o.hide_render = h; o.keyframe_insert('hide_render', frame=f_)
# Debu kaki: saat ancang-ancang, lepas, dan mendarat
dust = mat('dust', (.8, .69, .5), .1, .28)
def puff(t, at, n, r, spread, back):
    for _ in range(n):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1); o = bpy.context.object; o.data.materials.append(dust); bpy.ops.object.shade_smooth()
        for vv in o.data.vertices: vv.co *= 1 + .14 * noise.noise(vv.co * 1.7 + Vector((random.random() * 9,) * 3))
        d = Vector((random.uniform(-spread, spread), -back * random.uniform(.2, 1), random.uniform(.15, .9))); s = r * random.uniform(.5, 1.1); t1 = t + random.uniform(0, .05)
        key(o, 'location', fr(t1), at); key(o, 'location', fr(t1 + .06), at + d * .75); key(o, 'location', fr(t1 + .55), at + d * 1.15 + Vector((0, 0, .2))); pop(o, t1, random.uniform(.35, .6), (s * .3, s * .3, s * .2), (s, s, s * .62))
puff(.34, Vector((.75, -1.5, .1)), 4, .25, .5, .6); puff(.97, Vector((.4, -1.1, .15)), 26, .5, 1.5, 2.2); puff(B['DashEnd'] - .02, Vector((.4, D['dash'] - .2, .1)), 14, .36, 1.6, -1.5)
# Momen kena: garis sayatan miring 3 frame + percikan logam di tiap musuh, makin besar
def star(R_, r_, n):
    p = [(0, math.cos(i * math.pi / n) * (R_ * (1 if i % 4 == 0 else .55) if i % 2 == 0 else r_), math.sin(i * math.pi / n) * (R_ * (1 if i % 4 == 0 else .55) if i % 2 == 0 else r_)) for i in range(n * 2)]; return mesh('Star', p, [tuple(range(n * 2))], white)
spark = mat('spark', (1, .5, .12), 4)
for i, ((t, _), pos) in enumerate(zip(HITS, spots)):
    at = pos + Vector((-.9, -.8, 3.4 - .3 * i)); k = 1 + .18 * i
    st = mesh('Cut', [(0, -2.1 * k, .9 * k), (0, 0, .13), (0, 2.1 * k, -.9 * k), (0, 0, -.13)], [(0, 1, 2, 3)], white); st.location = at; pop(st, t, .085, (1, .5, .5), (1, 1, 1))
    for _ in range(8 + 3 * i):
        o = box('sp', (.045, .045, .5), spark, 0); d = Vector((random.uniform(-.6, 1.1), random.uniform(-.2, 1.2), random.uniform(-.4, 1))).normalized() * random.uniform(2, 4.2); L = random.uniform(.2, .36)
        o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); key(o, 'location', fr(t), at + d * .08); key(o, 'location', fr(t + L * .5), at + d * .75); key(o, 'location', fr(t + L), at + d - Vector((0, 0, .5))); pop(o, t, L, (1, 1, .6), (1, 1, 1))
gl = star(.8, .07, 4); gl.location = tips[int(B['Charged'] * FPS)][0] + Vector((.35, 0, 0)); pop(gl, B['Charged'], .13, (.3,) * 3, (1, 1, 1))  # kilau tanda isian penuh
# Kamera samping-belakang, menyusul dengan jeda, bergetar saat kena
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); S.collection.objects.link(cam); S.camera = cam; cam.rotation_mode = 'QUATERNION'; y = 0.
for i, g in enumerate(F):
    t = g['t']; y += (g['travel'] - y) * .1; sh = sum((.1, .14, .24)[k] * math.exp(-(t - h) * 12) for k, (h, _) in enumerate(HITS) if t >= h); j = Vector((math.sin(t * 190), math.sin(t * 230 + 1), math.cos(t * 210))) * sh
    if arg[1] == 'player': look = Vector((.6, y + 9, 3.2)); cam.location = Vector((2.8, y - 12.5, 9.6)) + j  # kira-kira kamera pemain di Roblox
    else: look = Vector((0, y + 4.2, 2.6)); cam.location = Vector((-13.5, y - 5.5, 9.2)) + j
    cam.rotation_quaternion = (look + j * .5 - cam.location).to_track_quat('-Z', 'Y')
    cam.data.lens = 34 - 5 * max(0, min(1, (t - .95) / .1)) * max(0, 1 - max(0, t - 1.35) / .4); [cam.keyframe_insert(p, frame=i + 1) for p in ('location', 'rotation_quaternion')]; cam.data.keyframe_insert('lens', frame=i + 1)
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); S.collection.objects.link(sun); sun.data.energy = 3.6; sun.data.color = (1, .94, .82); sun.rotation_euler = (math.radians(42), math.radians(28), 0)
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.42, .62, .8, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
S.render.engine = next(e for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT') if e in [x.identifier for x in S.render.bl_rna.properties['engine'].enum_items]); S.eevee.taa_render_samples = 16
S.view_settings.view_transform = 'Standard'; S.render.resolution_x, S.render.resolution_y = 1120, 630; S.render.fps = FPS; S.frame_end = len(F); S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 92
for i in ([int(x) for x in arg[2].split(',')] if len(arg) > 2 else range(1, len(F) + 1)): S.frame_set(i); S.render.filepath = f'{OUT}/f{i:04d}.jpg'; bpy.ops.render.render(write_still=True)
