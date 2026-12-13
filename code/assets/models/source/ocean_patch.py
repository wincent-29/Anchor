# Ubin laut Skinned Mesh: blender --background --python ocean_patch.py
# 12x12 sel x 24 stud = 288 stud, 13x13 bone. Tekstur berulang tiap 72 stud (= 3 sel) agar snap ubin tidak terlihat.
import os
import bpy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX = os.path.join(ROOT, "textures_ocean")
CELLS, CELL, REPEAT, UNIT = 12, 24, 72, 0.28  # UNIT: 1 stud = 0.28 m (importir Roblox)
HALF = CELLS * CELL / 2
K = CELLS + 1

bpy.ops.wm.read_factory_settings(use_empty=True)
pos = [(-HALF + i * CELL, -HALF + j * CELL) for j in range(K) for i in range(K)]
me = bpy.data.meshes.new("OceanPatch_Mesh")
me.from_pydata(
    [(x * UNIT, y * UNIT, 0) for x, y in pos],
    [],
    [(j * K + i, j * K + i + 1, (j + 1) * K + i + 1, (j + 1) * K + i) for j in range(CELLS) for i in range(CELLS)],
)
uv = me.uv_layers.new(name="UVMap")
for loop in me.loops:
    x, y = pos[loop.vertex_index]
    uv.data[loop.index].uv = ((x + HALF) / REPEAT, (y + HALF) / REPEAT)
for p in me.polygons:
    p.use_smooth = True
ob = bpy.data.objects.new("OceanPatch", me)
bpy.context.scene.collection.objects.link(ob)

mat = bpy.data.materials.new("Mat_OceanWater")
mat.use_nodes = True
nt = mat.node_tree
bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")


def tex(name, data):
    n = nt.nodes.new("ShaderNodeTexImage")
    n.image = bpy.data.images.load(os.path.join(TEX, name + ".png"))
    if data:
        n.image.colorspace_settings.name = "Non-Color"
    return n


nt.links.new(tex("Water_Color", False).outputs[0], bsdf.inputs["Base Color"])
nt.links.new(tex("Water_Roughness", True).outputs[0], bsdf.inputs["Roughness"])
nm = nt.nodes.new("ShaderNodeNormalMap")
nt.links.new(tex("Water_Normal", True).outputs[0], nm.inputs["Color"])
nt.links.new(nm.outputs[0], bsdf.inputs["Normal"])
bsdf.inputs["Metallic"].default_value = 0
me.materials.append(mat)

arm = bpy.data.armatures.new("OceanRig")
rig = bpy.data.objects.new("OceanRig", arm)
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
for idx, (x, y) in enumerate(pos):
    b = arm.edit_bones.new(f"W_{idx % K}_{idx // K}")
    b.head = (x * UNIT, y * UNIT, 0)
    b.tail = (x * UNIT, y * UNIT, 1)
bpy.ops.object.mode_set(mode="OBJECT")
for idx in range(len(pos)):
    ob.vertex_groups.new(name=f"W_{idx % K}_{idx // K}").add([idx], 1.0, "REPLACE")
ob.parent = rig
ob.modifiers.new("Armature", "ARMATURE").object = rig

bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "OceanPatch.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT, "OceanPatch.glb"), export_format="GLB", export_animations=False)
print("TRIS", sum(len(p.vertices) - 2 for p in me.polygons), "BONES", len(arm.bones))
