# Ekspor ulang SEMUA aset kapal ke-5 sekali jalan: Ship5Kit, kesembilan Ship5Set_<set>, & blok DATA5 di generators/LowerDeckSets.luau.
# Jalankan lagi setiap kali bentuk Ship5 atau interior dek bawahnya (lowerdeck_hold.py) berubah.
#   python ship5_export.py <folder kerja berisi tex2/> [LAXHOLD] [KIT | LUAU | nama set ...]
# Tanpa nama = semuanya. KIT = hanya Ship5Kit. LUAU = hanya menulis blok DATA5. LAXHOLD: lihat lowerdeck_ship.py.
import sys, os, json, subprocess
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); MODELS = os.path.normpath(f'{HERE}/..'); BLENDER = os.environ.get('BLENDER', r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe')
SETS = ('ironbound', 'navalbrass', 'gilded', 'marlin', 'turtle', 'ram', 'shark', 'eagle', 'lion'); WORK = sys.argv[1].replace('\\', '/'); ARGS = sys.argv[2:]; ONLY = [a for a in ARGS if a != 'LAXHOLD']
def run(script, *args):   # Blender tetap berakhir kode 0 saat skripnya gagal, jadi lognya diperiksa
    r = subprocess.run([BLENDER, '--background', '--python-exit-code', '1', '--python', f'{HERE}/{script}', '--', *args], env={**os.environ, 'HULL': '5'}, capture_output=True, text=True, encoding='utf8', errors='replace'); log = r.stdout + r.stderr
    open(f'{WORK}/{script[:-3]}_{args[2] if len(args) > 2 else ""}.log', 'w', encoding='utf8').write(log)
    if r.returncode or 'Traceback' in log or 'GAGAL' in log and 'LAXHOLD' not in args: sys.exit(f'GAGAL {script} {args[2:]}\n' + log[-3000:])
    return log
def one(s):
    a = run('ship_sets_lowerdeck.py', WORK, WORK, s)
    if 'ZFIGHT TOTAL 0' not in a: sys.exit(f'GAGAL: permukaan bertumpuk di layar {s}')
    run('ship_livery.py', WORK, WORK, s, 'F', 'EXPORT'); b = run('ship_sets_merge.py', MODELS, WORK, s, WORK, 'F'); print(next(l for l in b.splitlines() if l.startswith('Ship5Set_')), flush=True)
def luau():
    n = lambda v: '0' if abs(v) < 5e-4 else f'{v:.3f}'.rstrip('0').rstrip('.'); out = '-- <DATA5> (ditulis source/ship5_export.py, jangan diubah tangan)\nlocal CENTERS5 = {\n'
    for s in SETS:
        d = json.load(open(f'{MODELS}/Ship5Set_{s}.json')); out += f'\t{s} = {{\n' + ''.join(f'\t\t{k} = Vector3.new({", ".join(n(q) for q in v["center"])}),\n' for k, v in d.items()) + '\t},\n'
    p = f'{HERE}/../../generators/LowerDeckSets.luau'; t = open(p, encoding='utf8').read(); i, j = t.index('-- <DATA5>'), t.index('-- </DATA5>'); open(p, 'w', encoding='utf8', newline='\n').write(t[:i] + out + '}\n' + t[j:])
if not ONLY or 'KIT' in ONLY: print(next(l for l in run('lowerdeck_ship.py', MODELS, WORK, 'NOSHOT', *(['LAXHOLD'] if 'LAXHOLD' in ARGS else [])).splitlines() if l.startswith('Ship5Kit')), flush=True)
todo = [s for s in SETS if s in ONLY or not ONLY]
with ThreadPoolExecutor(3) as ex: list(ex.map(one, todo))
if todo or 'LUAU' in ONLY: luau()
