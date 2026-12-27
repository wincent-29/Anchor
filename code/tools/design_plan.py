# Menulis & memperbarui Config/Plans/<Nama>Plan.luau (bentuk dan letak yang digeser user di Workspace.Design Main Game).
# Pakai (dari folder code/): python tools/design_plan.py Fortress < perubahan.json
#   perubahan.json = teks JSON dari DesignTools.pull() di Main Game. Lalu jalankan stylua.
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../assets/models/source'))
import luau_config

HEAD = '''--!strict
-- BENTUK & LETAK {name}. Sumbernya Workspace.Design di Main Game: user menggeser di Studio, lalu tools/design_plan.py menulis file ini.
-- Jangan mengubahnya selagi ada geseran di Workspace.Design yang belum disinkronkan. Cara: vault Rojo_and_MCP_Workflow bagian 5.
-- Position = titik tengah ALAS, relatif pusat permukaan tanah. Satuan studs; Yaw derajat (0 = menghadap -Z).

export type Block = {{
	Name: string,
	Size: Vector3,
	Position: Vector3,
	Shape: string?, -- "Ramp" = tanjakan, tertinggi di +Z; "Corner" = sudut landai, tertinggi di +X -Z (sebelum Yaw)
	Yaw: number?,
	Pitch: number?, -- derajat, + = ujung -Z naik; hanya untuk kabel (tidak dihitung sebagai lantai)
	Tone: string?, -- kunci Tones di LayoutConfig (bawaan "Wall")
	Label: string?, -- tulisan di atas blok
}}
export type Decor = {{ Name: string, Position: Vector3, Yaw: number?, Scale: number? }}

return {{
'''
KEYS = ('Name', 'Shape', 'Size', 'Position', 'Yaw', 'Pitch', 'Scale', 'Tone', 'Label')
LISTS = {'Blocks': 'Block', 'Decor': 'Decor'}

def num(v):
    v = round(float(v), 3)
    return str(int(v)) if v == int(v) else f'{v:g}' if abs(v) < 1000 else str(v)

def value(v):
    if isinstance(v, (list, tuple)): return f'Vector3.new({", ".join(num(c) for c in v)})'
    return json.dumps(v, ensure_ascii=False) if isinstance(v, str) else num(v)

def record(r):
    return '{ ' + ', '.join(f'{k} = {value(r[k])}' for k in KEYS if r.get(k) is not None) + ' }'

def write(name, plan):
    out = [HEAD.format(name=name)]
    for key, entries in plan.items():
        if len(entries) > 1000: out.append('\t-- stylua: ignore\n')   # pulau raksasa: satu baris per balok, karena Studio menolak skrip > 200 ribu huruf
        out.append(f'\t{key} = {{\n')
        if key in LISTS:
            out += [f'\t\t{record(r)},\n' for r in entries]
            out.append(f'\t}} :: {{ {LISTS[key]} }},\n')
        else:
            out += [f'\t\t{i} = {record(r)},\n' for i, r in entries.items()]
            out.append('\t},\n')
    out.append('}\n')
    with open(path(name), 'w', encoding='utf8', newline='\n') as f: f.write(''.join(out))

def path(name): return os.path.join(HERE, f'../src/shared/Config/Plans/{name}Plan.luau')

def patch(plan, change):
    for key, c in change.items():
        if key in LISTS:
            old = plan[key]
            for i, r in (c['Set'] or {}).items(): old[int(i) - 1] = r
            gone = {int(i) - 1 for i in c.get('Del', [])}
            # Salinan disisipkan sesudah benda bernama sama supaya file tetap berkelompok.
            kept = [r for i, r in enumerate(old) if i not in gone]
            for r in c.get('Add', []):
                at = max((i for i, o in enumerate(kept) if o['Name'] == r['Name']), default=len(kept) - 1)
                kept.insert(at + 1, r)
            plan[key] = kept
        else:
            for i, r in (c['Set'] or {}).items(): plan[key].setdefault(i, {}).update(r)
            for i in c['Del']: del plan[key][i]
    return plan

if __name__ == '__main__':
    name = sys.argv[1]
    write(name, patch(luau_config.load(path(name)), json.load(sys.stdin)))
