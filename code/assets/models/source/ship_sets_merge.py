# Gabungkan layar, sulur, & Livery satu set untuk kapal berdek bawah (T = Tradewind, V = Sovereign) menjadi satu .glb, supaya cukup sekali unggah.
#   blender --background --python ship_sets_merge.py -- <folder models> <folder kerja berisi tex2/> <set> <folder berisi SetLD_*.blend & Livery_*.blend>
# Hasil: LowerDeckSet_<set>.{blend,glb,json}. Perakit: generators/LowerDeckSets.luau
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
A = sys.argv[sys.argv.index('--') + 1:]; NAME, SRC = A[2], A[3]
from common import *
import shutil
for w, ship in (('T', 'Tradewind'), ('V', 'Sovereign')):
    for f, names in ((f'SetLD_{NAME}_{w}', None), (f'Livery_{NAME}_{ship}', {'LiveryHull': f'Livery{w}_Hull', 'LiveryTrim': f'Livery{w}_Trim'})):
        with bpy.data.libraries.load(f'{SRC}/{f}.blend') as (a, b): b.objects = [n for n in a.objects if names is None or n in names]
        for o in b.objects:
            if o.type != 'MESH': continue
            bpy.context.scene.collection.objects.link(o); o.name = o.data.name = (names or {}).get(o.name, o.name)
seen = {}   # satu bahan per nama tekstur: gambar yang sama cukup sekali di dalam .glb
for o in bpy.data.objects:
    m = o.data.materials[0]; key = m.name.split('.')[0]; o.data.materials[0] = seen.setdefault(key, m)
bpy.context.view_layer.update(); bpy.ops.outliner.orphans_purge(do_recursive=True); export(f'LowerDeckSet_{NAME}'); shutil.copy(f'{SCR}/LowerDeckSet_{NAME}.json', f'{OUT}/LowerDeckSet_{NAME}.json')
