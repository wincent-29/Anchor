# Render ikon UI dari StarterShipKit.blend:  blender --background StarterShipKit.blend --python render_icons.py -- <folder output> [Ship Hull ...]
import bpy, math, sys
from mathutils import Vector, Matrix
OUT = sys.argv[sys.argv.index('--')+1]
DECK, CZ, MAST, HELM = 3.5, 5.0, -2.0, 11.0; BARREL = (3.5, -10)
sc = bpy.context.scene
src = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
# outline material (inverted hull)
ol = bpy.data.materials.new('Outline'); ol.use_nodes = True
nt = ol.node_tree; nt.nodes.clear(); em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (0.03, 0.015, 0.006, 1); o_ = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], o_.inputs[0])
ol.use_backface_culling = True
for o in src.values(): o.hide_render = True
def place(prefix, at, ry=0, coll=None):
    made = []
    for n, o in src.items():
        if n.startswith(prefix):
            d = bpy.data.objects.new(prefix+'_view', o.data); d.matrix_world = Matrix.Translation((at[0], -at[2], at[1])) @ Matrix.Rotation(ry, 4, 'Z'); sc.collection.objects.link(d); made.append(d)
    return made
def outline(objs, size):
    for o in objs:
        me = o.data
        if 'Outline' not in [m.name for m in me.materials if m]: me.materials.append(ol)
        idx = [m.name if m else '' for m in me.materials].index('Outline')
        m = o.modifiers.new('OL', 'SOLIDIFY'); m.thickness = -size * 0.012; m.offset = 1; m.use_flip_normals = True; m.material_offset = idx; m.use_rim = False
groups = {
 'Ship': lambda: place('Hull',(0,0,0)) + place('Helm',(0,DECK,HELM)) + place('Sail',(0,DECK,MAST)) + place('Cannon',(3.85,DECK,CZ),-math.pi/2) + place('Cannon',(-3.85,DECK,CZ),math.pi/2) + place('Barrel',(BARREL[0],DECK+1.8,BARREL[1])),
 'Hull': lambda: place('Hull',(0,0,0)),
 'Helm': lambda: place('Helm',(0,0,0)),
 'Sail': lambda: place('Sail',(0,0,0)),
 'Cannon': lambda: place('Cannon',(0,0,0)),
 'Barrel': lambda: place('Barrel',(0,0,0)),
}
views = {'Ship': (Vector((1.0, 0.85, 0.42)), (1600, 1000)), 'Hull': (Vector((1.0, -0.8, 0.5)), (1024, 1024)), 'Helm': (Vector((0.6, 1.0, 0.45)), (1024, 1024)), 'Sail': (Vector((0.5, -1.0, 0.35)), (1024, 1024)), 'Cannon': (Vector((1.0, 0.7, 0.6)), (1024, 1024)), 'Barrel': (Vector((1.0, -0.6, 0.6)), (1024, 1024))}
# render settings
sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
w = bpy.data.worlds.new('W'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1.0, 0.93, 0.82, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.9; sc.world = w
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 3.2; sun.data.color = (1, 0.92, 0.8); sun.data.angle = math.radians(8); sun.rotation_euler = (math.radians(50), math.radians(10), math.radians(-35)); sc.collection.objects.link(sun)
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); cam.data.type = 'ORTHO'; sc.collection.objects.link(cam); sc.camera = cam
ONLY=set(sys.argv[sys.argv.index('--')+2:]) or set(groups)
for name, build in groups.items():
    if name not in ONLY: continue
    objs = build()
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))); hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    ctr = (lo + hi) / 2; size = (hi - lo).length
    outline(objs, size)
    d, res = views[name]; d = d.normalized()
    cam.location = ctr + d * size * 2; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    # fit ortho scale to projected bbox
    inv = cam.matrix_world.inverted() if False else None
    bpy.context.view_layer.update(); M = cam.matrix_world.inverted()
    pp = [M @ p for p in pts]; wx = max(p.x for p in pp) - min(p.x for p in pp); wy = max(p.y for p in pp) - min(p.y for p in pp)
    cx = (max(p.x for p in pp) + min(p.x for p in pp)) / 2; cy = (max(p.y for p in pp) + min(p.y for p in pp)) / 2
    cam.location = cam.matrix_world @ Vector((cx, cy, 0)); bpy.context.view_layer.update()
    sc.render.resolution_x, sc.render.resolution_y = res; asp = res[0] / res[1]
    cam.data.ortho_scale = max(wx, wy * asp) * 1.12 if asp >= 1 else max(wx / asp, wy) * 1.12
    sc.render.filepath = f'{OUT}/{name}.png'; bpy.ops.render.render(write_still=True)
    for o in objs: bpy.data.objects.remove(o)
    print('RENDERED', name)
