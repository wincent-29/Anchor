# Dipanggil kit.py di dalam Blender: satu baris per pose, kolom = serong depan kiri, serong depan kanan, samping kanan, belakang, ATAS. Mencetak bagian yang tertembus.
import bpy, json, math, os, sys
from mathutils import Matrix, Vector as V
from mathutils.bvhtree import BVHTree
D = json.load(open(sys.argv[-1])); bpy.ops.wm.open_mainfile(filepath=D['blend']); sc = bpy.context.scene; k = D['k']; C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))); Ci = C.inverted(); S = Matrix.Scale(k, 4)
src = {o.name: o for o in sc.objects if o.type == 'MESH'}; use = [n for n in src if not n.startswith('Wpn_') or n in ['Wpn_' + D['weapon'] + q for q in ('', '_Glow', '_Bolt', '_Bolt_Glow', '_Off')]]
for o in list(sc.objects): sc.collection.objects.unlink(o) if o.name in sc.collection.objects else None
VIEWS = (('serong kiri', 145, 0), ('serong kanan', -145, 0), ('samping', -90, 0), ('belakang', 0, 0), ('atas', 0, 1)); CW, CH = 8.6, 8.4; rows = D['rows']; ink = bpy.data.materials.new('ink'); ink.diffuse_color = (0, 0, 0, 1); ink.use_nodes = True; ink.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.02, .02, .03, 1)
floor = bpy.data.materials.new('floor'); floor.use_nodes = True; floor.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.30, .33, .30, 1); floor.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1
def text(s, x, z, size): c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.size = size; o = bpy.data.objects.new('t', c); o.data.materials.append(ink); o.location = (x, -9, z); o.rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects.link(o)
N = Matrix.Scale(1 / k, 4)   # semua tingkat digambar seukuran
for r, row in enumerate(rows):
    M = {}
    for n in use:
        part = n.replace('_Glow', ''); T = Matrix(row['GL' if n.endswith('_Off') else 'G']) if n.startswith('Wpn_') else Matrix(row['W'][part]); M[n] = C @ T @ Ci @ N   # geometri .blend berskala k -> satuan rig
    trees = {}
    for n in use:
        if n.endswith('_Glow') and not n.startswith('Wpn_'): continue
        me = src[n].data; trees[n] = BVHTree.FromPolygons([M[n] @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons])
    hit = lambda a, b: len(trees[a].overlap(trees[b])); w = 'Wpn_' + D['weapon']; bad = []
    for n in trees:
        if n.startswith('Wpn_') or 'Hand' in n: continue
        q = sum(hit(x, n) for x in trees if x.startswith('Wpn_')); q > 6 and bad.append(f'senjata>{n} {q}')
    for s in ('Right', 'Left'):
        for a in ('Hand', 'LowerArm'):
            for b in ('UpperTorso', 'LowerTorso', 'Head', 'RightUpperLeg', 'LeftUpperLeg'): q = hit(s + a, b); q > 6 and bad.append(f'{s}{a}>{b} {q}')
        for a in ('UpperLeg', 'LowerLeg'):
            q = hit(s + a, 'LowerTorso'); a == 'LowerLeg' and q > 6 and bad.append(f'LIHAT {s}{a}>rok {q}')
    q = hit('RightLowerLeg', 'LeftLowerLeg'); q and bad.append(f'kaki bersilang {q}')
    low = lambda ns: min((M[n] @ v.co).z for n in ns for v in src[n].data.vertices); a = low([x for x in trees if x.startswith('Wpn_')]); a < -.05 and bad.append(f'senjata di bawah tanah {a:.2f}'); f = low([x for x in trees if 'Foot' in x]); f < -.08 and bad.append(f'telapak di bawah tanah {f:.2f}'); f > .15 and bad.append(f'melayang {f:.2f}')
    print('CEK ' + row['name'] + ' tembus: ' + (', '.join(bad) or 'bersih'))
    for c, (label, yaw, top) in enumerate(VIEWS):
        at = Matrix.Translation((c * CW, 0, -r * CH + (3.2 if top else 0))) @ (Matrix.Rotation(math.pi / 2, 4, 'X') if top else Matrix.Rotation(math.radians(-yaw), 4, 'Z'))
        for n in use: o = bpy.data.objects.new(n, src[n].data); o.matrix_world = at @ M[n]; sc.collection.objects.link(o)
        os.environ.get('NOLABEL') or text((row['name'] + '  |  ' if c == 0 else '') + label, c * CW - CW / 2 + .25, -r * CH + 7.35, .42)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(1.5 * CW, 0, -r * CH - .06)); g = bpy.context.object; g.scale = (4 * CW, 9, .1); g.data.materials.append(floor)
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (.66, .73, .82, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = .8
for e, en in (((.75, .3, .35), 2.6), ((1.0, -.4, -.6), .9)): l = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); l.data.energy = en; l.data.use_shadow = False; l.rotation_euler = e; sc.collection.objects.link(l)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; W, H = 5 * CW, len(rows) * CH; cam.data.ortho_scale = max(W, H); cam.data.clip_end = 300
cam.location = (2 * CW, -60, 3.35 - (len(rows) - 1) * CH / 2 + 4.2); cam.rotation_euler = (math.pi / 2 - .07, 0, 0); px = min(380, 2300 / len(rows))
sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_percentage = 100; sc.render.resolution_x, sc.render.resolution_y = int(5 * px), int(len(rows) * px * CH / CW); sc.render.filepath = D['out']; sc.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)
