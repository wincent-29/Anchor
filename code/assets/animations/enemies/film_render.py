import bpy, json, math, sys
import numpy as np
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
D = json.load(open(sys.argv[-1])); bpy.ops.wm.open_mainfile(filepath=D['blend']); sc = bpy.context.scene; C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))); Ci = C.inverted(); N = Matrix.Scale(1 / D['k'], 4)
src = {o.name: o for o in sc.objects if o.type == 'MESH'}; w = 'Wpn_' + D['weapon']; use = [n for n in src if not n.startswith('Wpn_') or n in (w, w + '_Glow', w + '_Off')]
for o in list(sc.objects): sc.collection.objects.unlink(o) if o.name in sc.collection.objects else None
def place(f): return {n: C @ (Matrix(f['GL' if n.endswith('_Off') else 'G']) if n.startswith('Wpn_') else Matrix(f['W'][n.replace('_Glow', '')])) @ Ci @ N for n in use}
body = [n for n in use if not n.endswith('_Glow') and not n.startswith('Wpn_')]; geo = {n: (np.array([v.co for v in src[n].data.vertices]), [p.vertices[:] for p in src[n].data.polygons]) for n in use}
def points(n, M): M = np.array(M); return geo[n][0] @ M[:3, :3].T + M[:3, 3]
PAIRS = [(a, b) for a in ('RightHand', 'RightLowerArm', 'LeftHand', 'LeftLowerArm') for b in ('UpperTorso', 'Head', 'LowerTorso')]
for clip in D['clips']:
    worst = {}
    for f in clip['frames']:
        M = place(f); P = {n: points(n, M[n]) for n in use}; T = {n: BVHTree.FromPolygons(P[n].tolist(), geo[n][1]) for n in use if n in body or n.startswith('Wpn_')}
        def note(k, v, lim):
            if v > lim: a = worst.setdefault(k, [0, 0, 0]); a[0], a[1], a[2] = (v, f['t'], a[2] + 1) if v > a[0] else (a[0], a[1], a[2] + 1)
        for n in body:
            if 'Hand' not in n: note('senjata>' + n, sum(len(T[x].overlap(T[n])) for x in T if x.startswith('Wpn_')), 25)
        for a, b in PAIRS: note(a + '>' + b, len(T[a].overlap(T[b])), 30)
        for n in use: note('tanah ' + n, round(-float(P[n][:, 2].min()), 2), .1)
        low = min(float(P[n][:, 2].min()) for n in body); note('melayang', round(low, 2), .12 if clip['name'] != 'Chase' else .4)
    print('CEK ' + clip['name'] + ': ' + (', '.join(f'{k} {v[0]}@{v[1]:.2f} ({v[2]}f)' for k, v in worst.items()) or 'bersih'))
if D['out'] == '-': sys.exit()
CW, CH = 6.6, 8.6; cols = D['cols']
for r, clip in enumerate(D['clips']):
    F = clip['frames']
    for c in range(cols):
        M = place(F[round(c * (len(F) - 1) / (cols - 1))]); at = Matrix.Translation((c * CW, 0, -r * CH)) @ Matrix.Rotation(math.radians(-D['yaw']), 4, 'Z')
        for n in use: o = bpy.data.objects.new(n, src[n].data); o.matrix_world = at @ M[n]; sc.collection.objects.link(o)
    bpy.ops.mesh.primitive_cube_add(size=1, location=((cols - 1) * CW / 2, 0, -r * CH - .06)); g = bpy.context.object; g.scale = (cols * CW, 9, .1)
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (.66, .73, .82, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = .8
l = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); l.data.energy = 3; l.data.use_shadow = False; l.rotation_euler = (.75, .3, .35); sc.collection.objects.link(l)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; W, H = cols * CW, len(D['clips']) * CH; cam.data.ortho_scale = max(W, H); cam.data.clip_end = 300
cam.location = ((cols - 1) * CW / 2, -60, 3.6 - (len(D['clips']) - 1) * CH / 2 + 4.2); cam.rotation_euler = (math.pi / 2 - .07, 0, 0); px = min(1900 / cols, 2000 / len(D['clips']) * CW / CH)
sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_percentage = 100; sc.render.resolution_x, sc.render.resolution_y = int(cols * px), int(len(D['clips']) * px * CH / CW); sc.render.filepath = D['out']; sc.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)
