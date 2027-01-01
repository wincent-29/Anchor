# Ekspor ulang SEMUA aset kapal ke-5, ke-6, atau ke-7 sekali jalan: Ship<n>Kit, kesembilan Ship<n>Set_<set>, & blok DATA<n> di generators/LowerDeckSets.luau.
# Jalankan lagi setiap kali bentuk kapal itu atau interior dek bawahnya (lowerdeck_hold.py) berubah.
# Satu kapal pada satu waktu per folder kerja: dua ekspor bersamaan berebut menyalin tekstur set yang sama.
# 3 / 4 = Tradewind / Sovereign: setnya satu berkas bersama (LowerDeckSet_<set>), digabung dengan `34 <nama set ...>` sesudah kedua kapal selesai.
#   python ship_export.py <folder kerja berisi tex2/> <3|4|5|6|7|34> [LAXHOLD] [KIT | LUAU | nama set ...]
# Tanpa nama = semuanya. KIT = hanya Ship<n>Kit. LUAU = hanya menulis blok DATA<n>. LAXHOLD: lihat lowerdeck_ship.py.
import sys, os, ast, json, shutil, subprocess
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); MODELS = os.path.normpath(f'{HERE}/..'); BLENDER = os.environ.get('BLENDER', r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe')
SETS = ('ironbound', 'navalbrass', 'gilded', 'marlin', 'turtle', 'ram', 'shark', 'eagle', 'lion', 'bull', 'lantern'); WORK = sys.argv[1].replace('\\', '/'); N = sys.argv[2]; ARGS = sys.argv[3:]; ONLY = [a for a in ARGS if a != 'LAXHOLD']; ID = {'3': 'Tradewind', '4': 'Sovereign'}.get(N, f'Ship{N}'); W = {'3': 'T', '4': 'V', '34': '', '5': 'F', '6': 'G', '7': 'H'}[N]
bad = [a for a in ONLY if a not in SETS + ('KIT', 'LUAU')]
if bad: sys.exit(f'Argumen tidak dikenal: {bad}')
def run(script, *args):   # Blender tetap berakhir kode 0 saat skripnya gagal, jadi lognya diperiksa
    r = subprocess.run([BLENDER, '--background', '--python-exit-code', '1', '--python', f'{HERE}/{script}', '--', *args], env={**os.environ, 'HULL': N}, capture_output=True, text=True, encoding='utf8', errors='replace'); log = r.stdout + r.stderr
    open(f'{WORK}/{script[:-3]}_{args[2] if len(args) > 2 else ""}_{W}.log', 'w', encoding='utf8').write(log)
    if r.returncode or 'Traceback' in log or 'GAGAL' in log and 'LAXHOLD' not in args: sys.exit(f'GAGAL {script} {args[2:]}\n' + log[-3000:])
    return log
def one(s):
    if N == '34': print(next(l for l in run('ship_sets_merge.py', MODELS, WORK, s, WORK).splitlines() if l.startswith('LowerDeckSet_')), flush=True); return
    a = run('ship_sets_lowerdeck.py', WORK, WORK, s)
    if 'ZFIGHT TOTAL 0' not in a: sys.exit(f'GAGAL: permukaan bertumpuk di layar {s}')
    run('ship_livery.py', WORK, WORK, s, W, 'EXPORT')
    if N in '34': print(s, W, 'selesai', flush=True); return
    b = run('ship_sets_merge.py', MODELS, WORK, s, WORK, W); l = next(l for l in b.splitlines() if l.startswith(f'{ID}Set_')); print(l, flush=True); big = {k: v for k, v in ast.literal_eval(l[l.index('{'):]).items() if v >= 20000}
    if big: sys.exit(f'GAGAL: {s} punya mesh >= 20.000 segitiga (batas Roblox): {big}. LiveryHull = Hull_Wood di kit: pindahkan bagian tak dicat ke HullTop_Wood')
def luau():
    n = lambda v: '0' if abs(v) < 5e-4 else f'{v:.3f}'.rstrip('0').rstrip('.'); out = f'-- <DATA{N}> (ditulis source/ship_export.py, jangan diubah tangan)\nlocal CENTERS{N} = {{\n'
    for s in SETS:
        d = json.load(open(f'{MODELS}/{ID}Set_{s}.json')); out += f'\t{s} = {{\n' + ''.join(f'\t\t{k} = Vector3.new({", ".join(n(q) for q in v["center"])}),\n' for k, v in d.items()) + '\t},\n'
    p = f'{HERE}/../../generators/LowerDeckSets.luau'; t = open(p, encoding='utf8').read(); i, j = t.index(f'-- <DATA{N}>'), t.index(f'-- </DATA{N}>'); open(p, 'w', encoding='utf8', newline='\n').write(t[:i] + out + '}\n' + t[j:])
if N != '34' and (not ONLY or 'KIT' in ONLY):
    print(next(l for l in run('lowerdeck_ship.py', MODELS, WORK, 'NOSHOT', *(['LAXHOLD'] if 'LAXHOLD' in ARGS else [])).splitlines() if l.startswith(f'{ID}Kit')), flush=True); j = f'{WORK}/{ID}Kit.json'
    if os.path.exists(j): shutil.copy(j, MODELS)
todo = [s for s in SETS if s in ONLY or not ONLY]
with ThreadPoolExecutor(3) as ex: list(ex.map(one, todo))
if N > '4' and (todo and all(os.path.exists(f'{MODELS}/{ID}Set_{s}.json') for s in SETS) or 'LUAU' in ONLY): luau()
