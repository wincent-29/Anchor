# Pratinjau dek bawah saja (tanpa layar & meriam), diterangi lenteranya sendiri:
#   HULL=3..7 blender --background --python lowerdeck_hold_preview.py -- <keluaran> <folder kerja berisi tex2/> [CHECK] [NOSHOT] [nama tampak ...]
# Fungsi gambar diambil dari lowerdeck_ship.py (sampai sebelum merakit). Tampak: fwd aft mid cut plan ...
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); __file__ = f'{HERE}/lowerdeck_ship.py'
exec(open(__file__, encoding='utf8').read().split('\nbuild_hull();')[0])
import lowerdeck_hold_plan as L
if L.HULL == 5 and 'FY' not in globals(): FY = DECK
k = K('HoldRoom', 12); lower_deck(k); k.done(); build_barrel(); i = info([o for o in bpy.data.objects if o.name.startswith('HoldRoom')]); print(ID, 'HoldRoom', {a: b['tris'] for a, b in i.items()})
ZR, _ = checks(('HoldRoom',), stop=False); seen = []
for q in ZR:
    a = (round(q[4].x), round(q[4].z), round(-q[4].y))
    if a not in seen and len(seen) < 50: seen.append(a); print('Z', f'{q[2]:.3f} luas {q[3]:.2f} di ({q[4].x:.2f}, {q[4].z:.2f}, {-q[4].y:.2f}) arah ({q[5].x:.1f}, {q[5].z:.1f}, {-q[5].y:.1f})')
# tidak ada titik interior yang menembus kulit luar lambung (di bawah langit-langit)
@functools.lru_cache(None)
def hullring(y): return [(p[0], p[2]) for p in (skin(BOW + (STERN - BOW) * i / 160, y) for i in range(161))]
def outside(x, y, z):
    R_ = hullring(round(y, 2)); w = max([a + (b - a) * (z - p) / max(q - p, 1e-9) for (a, p), (b, q) in zip(R_, R_[1:]) if p <= z <= q] or [0]); return abs(x) - w
OUTV = [(round(outside(v.co.x, v.co.z, -v.co.y), 2), tuple(round(c, 1) for c in (v.co.x, v.co.z, -v.co.y))) for o in bpy.data.objects if o.name.startswith('HoldRoom') for v in o.data.vertices if v.co.z < CEIL]; BAD = sorted([q for q in OUTV if q[0] > -.05], reverse=True); print('KULIT titik menembus lambung:', len(BAD), BAD[:8], 'paling dekat', max(OUTV)[0])
if 'NOSHOT' in sys.argv: sys.exit()
src = [o for o in bpy.data.objects if o.name.startswith('Barrel')]
for x, y, z in [b for b in BARRELS if b[1] == FLOOR]:
    for o in src: d = bpy.data.objects.new('view', o.data); d.location = (x, -z, y + 1.8); bpy.context.scene.collection.objects.link(d)
for o in src: o.hide_render = True
b = K('PreviewMan', 1); man(b, -3.4, FLOOR, L.bay(2) if HULL < 4 else L.bay(3)); man(b, 3.2, L.PLAT, L.F0 - 3.4); man(b, 3.4, FLOOR, L.bay(NB_ := L.NB - 2)); man(b, -3.0, L.PLAT, L.F1 + 2.6); b.done()
m = bpy.data.materials.new('Glow'); m.use_nodes = True; e = m.node_tree.nodes['Principled BSDF']; e.inputs['Emission Color'].default_value = (1, .55, .2, 1); e.inputs['Emission Strength'].default_value = 3
POW = float(os.environ.get('LAMP', '380'))
for x, y, z, s in L.LAMPS:
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, -z, y)); o = bpy.context.object; o.scale = (.78 * s, .78 * s, 1.16 * s); o.data.materials.append(m); o.visible_shadow = False
    l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'POINT')); l.data.energy = POW; l.data.color = (1, .66, .36); l.data.shadow_soft_size = .3; l.location = (x, -z, y); bpy.context.scene.collection.objects.link(l)
sc = bpy.context.scene; w_ = bpy.data.worlds.new('W'); sc.world = w_; w_.use_nodes = True; g = w_.node_tree.nodes['Background']
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .3; cam.data.clip_end = 900; sc.render.engine = 'CYCLES'; gpu(sc); sc.cycles.samples = int(os.environ.get('SPP', '24')); sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'
E_ = 4.6; mid = (L.F0 + L.F1) / 2; X = ROOM['x']
VIEW = dict(fwd=((-H['x'] - 2.2, FLOOR + E_, H['z1'] + 1), (1.5, FLOOR + 3.2, ROOM['z0']), 20, 0), aft=((H['x'] + 2.2, FLOOR + E_, H['z0'] - 1), (-1.5, FLOOR + 3.4, ROOM['z1']), 20, 0),
    bow=((-3.2, FLOOR + E_, L.F0 + 8.5), (1.5, L.PLAT + 1.6, ROOM['z0']), 18, 0), stern=((1.5, FLOOR + E_, L.F1 - 7.5), (-.5, L.PLAT + 2.2, ROOM['z1']), 20, 0), frombow=((1.6, L.PLAT + E_, {3: -26, 4: -34.5, 5: -40.5, 6: -44, 7: -46.5}[HULL]), (-1, FLOOR + 3, 0), 18, 0), fromstern=((-2.2 if HULL < 7 else -6, L.PLAT + E_, {3: 21, 4: 27, 5: 31.5, 6: 33, 7: 36}[HULL]), (1, FLOOR + 3, 0), 18, 0),
    stairs2=((-7.5, L.PLAT + E_, L.F1 + .8), (1.5, L.PLAT + 4, L.F1 + 9), 18, 0), steps=((-6, FLOOR + E_ + 1, L.F1 - 13), (0, FLOOR + 2.5, L.F1 + 2), 18, 0),
    port=((X * .55, FLOOR + E_, L.bay(3)), (-X, FLOOR + 3.4, L.bay(5)), 18, 0), star=((-X * .55, FLOOR + E_, L.bay(2)), (X, FLOOR + 3.4, L.bay(5)), 18, 0),
    cut=((-95, FLOOR + 14, mid - 4), (0, 0, mid - 4), 48 if HULL == 3 else 40 if HULL == 4 else 35 if HULL == 5 else 32 if HULL == 6 else 30, 1), plan=((0, 120, mid - 3.5), (0, 0, mid - 3.49), 62 if HULL == 3 else 51 if HULL == 4 else 44 if HULL == 5 else 40 if HULL == 6 else 37, 2))
room = [o for o in bpy.data.objects if o.name.startswith('HoldRoom')]
for n in [a for a in sys.argv if a in VIEW] or VIEW:
    p, t, f, mode = VIEW[n]; P, Q = V((p[0], -p[2], p[1])), V((t[0], -t[2], t[1])); cam.location = P; cam.rotation_euler = (Q - P).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f
    g.inputs[0].default_value = (.55, .65, .85, 1); g.inputs[1].default_value = .9 if mode else float(os.environ.get('AMB', '.05'))
    kept = [(o, o.data) for o in room]
    if mode:   # potongan: buang yang menghadap / menutupi kamera (separuh port, atau langit-langit)
        for o in room:
            bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(-.02, 0, 0) if mode == 1 else (0, 0, CEIL - 1.1), plane_no=(1, 0, 0) if mode == 1 else (0, 0, 1)); bad = [f_ for f_ in bm.faces if (f_.calc_center_median().x < -.021 if mode == 1 else f_.calc_center_median().z > CEIL - 1.11)]; bmesh.ops.delete(bm, geom=bad, context='FACES'); me = o.data.copy(); bm.to_mesh(me); bm.free(); o.data = me
        if n == 'plan': cam.rotation_euler = (0, 0, math.pi / 2)
    sc.render.resolution_x, sc.render.resolution_y = (1500, 620) if mode else (1300, 850); sc.render.film_transparent = False; sc.render.filepath = f'{SCR}/hold{HULL}_{n}.png'; bpy.ops.render.render(write_still=True)
    for o, d in kept: o.data = d
