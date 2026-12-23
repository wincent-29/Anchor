# Memberi kunci `Piece` pada balok plan pulau: balok mana memakai potongan model yang mana (dipakai source/island_model.py).
# Pakai (dari folder code/): python tools/plan_pieces.py ThreePalms   lalu stylua. Kunci yang sudah ada tidak diubah.
import sys
import design_plan as D

name = sys.argv[1]
plan = D.luau_config.load(D.path(name))
blocks = plan['Blocks']
taken = {b['Piece'] for b in blocks if b.get('Piece')}
number, palm = 0, None
for b in blocks:
    if b['Name'].startswith('SmallPalm'): continue   # modelnya tanaman AO dari Decor
    if b['Name'] in ('PalmTrunkTop', 'PalmLeaves'):
        b.setdefault('Piece', palm)
        continue
    if not b.get('Piece'):
        number += 1
        while f'P{number:03d}' in taken: number += 1
        b['Piece'] = f'P{number:03d}'
    if b['Name'] == 'PalmTrunk': palm = b['Piece']
D.write(name, plan)
print(len({b.get('Piece') for b in blocks} - {None}), 'potongan')
