# Langkah akhir semua kapal musuh: mesh -> periksa tumpang tindih & lubang -> ekspor -> render pratinjau. Dipakai skeleton_ship.py & drowned_ship.py.
#   argumen: ... <A|C|G|M> [CHECK = jangan ekspor, laporkan saja] [nama render ...]
from skeleton_ship_kit import *
HERE = os.path.dirname(os.path.abspath(__file__))
for f in ('zfight', 'see_through'): exec(open(f'{HERE}/{f}.py', encoding='utf8').read())
def finish(s, kits, NAME, KEY, race, tiers):   # race + tiers = model awak patung untuk pratinjau, urutannya = slots['Crew']
    for k in kits: k.done()
    for o in list(bpy.data.objects):   # sisa kepala yang dipinjam
        if o.name.split('.')[0] in ('Head', 'Head_Glow'): bpy.data.objects.remove(o)
    obs = [o for o in bpy.data.objects if o.type == 'MESH']; bpy.data.orphans_purge(do_recursive=True)
    print('TRIS', KEY, sum(len(o.data.polygons) for o in obs), {o.name: len(o.data.polygons) for o in obs})
    TRY = 'CHECK' in sys.argv; zcheck(obs, stop=not TRY); hole = see_through(obs, groups=('Hull', 'Trim', 'Sea', 'Gear'), rays=60000)
    if hole and not TRY: sys.exit('GAGAL: ada bagian yang tembus pandang.')
    if not TRY: export(NAME); json.dump(s.slots, open(f'{OUT}/{NAME}_slots.json', 'w'))
    # pratinjau (tidak ikut diekspor)
    for (x, y, z, ry), n in zip(s.slots['Crew'], tiers):
        with bpy.data.libraries.load(f'{HERE}/../{race}_d{n}.blend') as (a, b): b.objects = [o for o in a.objects if not o.startswith('Wpn')]
        for o in b.objects:
            if o and o.type == 'MESH': o.matrix_world = Matrix.Translation((x, -z, y)) @ Matrix.Rotation(math.radians(-ry), 4, 'Z') @ o.matrix_world; bpy.context.scene.collection.objects.link(o)
    q = s.L / 48; h = max(s.mh.values()) / 2 - 2
    V_ = dict(chin=((26 * q, 1.2 * q, -20 * q), (0, 5 * q, -27 * q), 50, (1200, 900)), hero=((60 * q, 15 * q, -66 * q), (0, h - 1, -10 * q), 38, (1500, 1250)), side=((150 * q, h + 3, -3 * q), (0, h, -4 * q), 62, (1600, 1200)), back=((44 * q, 17 * q, 74 * q), (0, h - 2, 1 * q), 44, (1400, 1200)), bow=((22 * q, 9 * q, -52 * q), (0, 6 * q, -24 * q), 50, (1200, 900)), stern=((12 * q, 11 * q, 60 * q), (0, 8 * q, 22 * q), 52, (1200, 900)), top=((0, 95 * q, 1), (0, 0, -6 * q), 50, (900, 1200)), front=((0, 12 * q, -95 * q), (0, h - 1, 0), 45, (1000, 1200)), deck=((26 * q, 26 * q, 30 * q), (0, 6 * q, 2 * q), 42, (1200, 900)), face=((5 * q, 7 * q, -62 * q), (0, 6.5 * q, -26 * q), 55, (1200, 900)), prow=((48 * q, 8 * q, -30 * q), (0, 6 * q, -27 * q), 62, (1200, 900)), waist=((34 * q, 6 * q, -12 * q), (3 * q, 4 * q, -5 * q), 46, (1200, 900)))
    only = [a for a in sys.argv if a in V_] or list(V_)
    for i, n in enumerate(only):
        p, t, f, res = V_[n]
        if i == 0: shots(f'{NAME}_{n}_', [(p, t, f)], 0, res, (-.85, .62, 0))
        else:
            sc = bpy.context.scene; cam = sc.camera; P, Q = V((p[0], -p[2], p[1])), V((t[0], -t[2], t[1])); cam.location = P; cam.rotation_euler = (Q - P).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = f'{SCR}/{NAME}_{n}_0.png'; bpy.ops.render.render(write_still=True)
