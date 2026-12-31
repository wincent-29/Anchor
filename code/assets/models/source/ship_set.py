# Satu set komponen kapal: jalankan modul slotnya, periksa, ekspor satu .glb, pratinjau.
#   blender --background --python ship_set.py -- <folder .blend/.glb> <folder kerja berisi tex2/> <set> [sail cannon helm figurehead] [EXPORT] [NOSHOT]
# Tanpa nama slot = semua. EXPORT hanya bila keempatnya lolos. Banding dengan sketsa: python ship_sets_compare.py <set> <slot> <folder kerja>
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ship_sets_kit import *
import importlib
ALL = ('sail', 'cannon', 'helm', 'figurehead'); OPT = ALL + ('cannonball',)
want = [a for a in sys.argv if a in OPT] or ALL; EXPORT = 'EXPORT' in sys.argv; mods = {}
for s in want: mods[s] = importlib.import_module(f'ship_sets_{s}'); mods[s].build(SET); bpy.context.view_layer.update()
bad = 0
for s in want:
    for group in mods[s].CHECK: r, _ = checks((group,), stop=False); bad += len(r)   # CHECK = awalan nama objek yang bertitik asal sama
print('ZFIGHT TOTAL', bad)
for o in bpy.data.objects:
    if o.type == 'MESH': print('MESH', o.name, len(o.data.polygons))
if EXPORT:
    if bad: sys.exit('GAGAL: masih ada permukaan bertumpuk')
    export(f'ShipSet_{SET}')
    import shutil; shutil.copy(f'{SCR}/ShipSet_{SET}.json', f'{OUT}/ShipSet_{SET}.json')
if 'NOSHOT' not in sys.argv:
    for s in want: mods[s].preview(SET)
