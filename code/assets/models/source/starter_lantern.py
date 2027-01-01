# Lentera haluan kapal awal (StarterShip), kit terpisah supaya tetap ada saat Livery mengganti mesh lambung: BowLantern_ShipTrim & BowLantern_Metal.
#   blender --background --python starter_lantern.py -- <folder .blend/.glb> <folder kerja berisi tex2/> [nama set ... = pratinjau bersama patung haluannya]
# Koordinat relatif Part "Hull" (haluan = -z). Kaca yang menyala = Part Neon di generators/StarterLantern.luau (GLOW), bukan mesh.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from player_ship_kit import *
g = 'ShipTrim'; TOP = 9.36; ZP = -22.35; S = .85; GLOW = V((0, 11.15, -23.95))   # puncak linggi, tengah linggi, besar lentera, pusat kaca. Patung tertinggi (Marlin) = 9,62
def build():
    k = K('BowLantern', 21)
    k.box((0, TOP + .08, ZP), (1, 0, 0), (0, 0, 1), 1.62, 1.45, .3, ST_IRON, g, ch=.06)   # topi besi di puncak linggi
    for s in (-1, 1): k.box((s * .6, TOP - .55, ZP), (0, 1, 0), (0, 0, 1), 1.3, .42, .2, ST_IRON, g, ch=.04); k.box((s * .72, TOP - .8, ZP), (0, 1, 0), (0, 0, 1), .22, .22, .2, ST_IRON, g, ch=.05)   # pelat penjepit & baut
    c = GLOW.y + 1.55; r = ZP - GLOW.z; arc = [(0, c + r * .42 * math.sin(t), ZP - r * .5 + r * .5 * math.cos(t)) for t in [math.pi * i / 7 for i in range(8)]]
    sweep(k, [(0, TOP + .1, ZP), (0, (TOP + c) / 2, ZP)] + arc + [(0, c - .32, GLOW.z)], .26, .26, ST_IRON, g, ch=.05, side=(1, 0, 0))   # tiang besi melengkung ke depan
    k.box((0, TOP + .45, ZP), (0, 1, 0), (1, 0, 0), .5, .52, .52, ST_IRON, g, ch=.1)   # kaki tiang
    k.beam((0, c - .2, GLOW.z), (0, GLOW.y + .8 * S, GLOW.z), .12, .12, ST_IRON, g, w=(1, 0, 0)); cage(k, *GLOW, S); k.done()
if __name__ == '__main__':
    build(); checks(('BowLantern',)); export('StarterLanternKit'); print('GLOW', tuple(GLOW), 'ukuran', [round(q * S, 3) for q in (.78, 1.16, .78)])
    sets = sys.argv[sys.argv.index('--') + 3:]
    if sets:
        from mathutils.bvhtree import BVHTree
        mine = [o for o in bpy.data.objects if o.type == 'MESH']; m = bpy.data.materials.new('Glow'); b = m.node_tree.nodes['Principled BSDF'] if m.node_tree else None
        if not b: m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Emission Color'].default_value = (1, .55, .2, 1); b.inputs['Emission Strength'].default_value = 2.5; bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -GLOW.z, GLOW.y)); q = bpy.context.object; q.scale = (.78 * S, .78 * S, 1.16 * S); q.data.materials.append(m)
        def load(f, keep, at=(0, 0, 0)):
            old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); new = [o for o in bpy.data.objects if o not in old]
            for o in new:
                if o.type == 'MESH' and o.name.startswith(keep): o.location.x += at[0]; o.location.y -= at[2]; o.location.z += at[1]
                else: o.hide_render = True
            return [o for o in new if o.type == 'MESH' and o.name.startswith(keep)]
        load(f'{OUT}/StarterShipKit.glb', ('Hull',)); first = True
        for s in sets:
            fig = [] if s == 'none' else load(f'{OUT}/ShipSet_{s}.glb', ('Figurehead', 'ScrollS'), (0, 5.2, -22.9)); bpy.context.view_layer.update()
            tree = lambda o: BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons]); hit = [(a.name, b_.name) for a in mine for b_ in fig if tree(a).overlap(tree(b_))]
            near = min([(a.matrix_world @ v.co - b_.matrix_world @ w.co).length for a in mine for v in list(a.data.vertices)[::3] for b_ in fig for w in b_.data.vertices if (b_.matrix_world @ w.co).z > 7.5] or [99]); print('PATUNG', s, 'menembus' if hit else 'bersih', hit, 'jarak terdekat', round(near, 2))
            if first: shots(f'lantern_{s}_', [((-11, 13, -33), (0, 9.6, -22.6), 42), ((7, 9.5, -12), (0, 9.5, -23), 30)], -1.8, (900, 760), (-.75, .6, 0)); first = False
            else:
                sc = bpy.context.scene; cam = sc.camera; P, Q = V((-11, 33, 13)), V((0, 22.6, 9.6)); cam.location = P; cam.rotation_euler = (Q - P).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 42; sc.render.filepath = f'{SCR}/lantern_{s}_0.png'; bpy.ops.render.render(write_still=True)
            for o in fig: o.hide_render = True
