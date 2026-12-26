# Model final kapal Skeleton d1-d4. Satu kapal sekali jalan:
#   blender --background --python skeleton_ship.py -- <folder .blend/.glb> <folder kerja berisi tex2/> <A|C|G|M> [CHECK]
#   tex2/ = isi textures_dock, textures_island (Rock, Grass, Sand), textures_skeleton_ship. Sketsa & ukuran: skeleton_ship_sketch.py, skeleton_ship_shape.py.
# Mesh: <Bagian>_<Bahan>. Titik awak, moncong meriam, lentera, jendela, inti -> <nama>_slots.json (y = 0 garis air, haluan -z).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from skeleton_ship_kit import *
HERE = os.path.dirname(os.path.abspath(__file__)); KEY = sys.argv[sys.argv.index('--') + 3]; NAME = dict(A='SkeletonShip_d1', C='SkeletonShip_d2', G='SkeletonShip_d3', M='SkeletonShip_d4')[KEY]
hu, rg, sa, bo, ca = SK('Hull', 11), SK('Rig', 5), SK('Sails', 21), SK('Bones', 7), SK('Cannons', 3)
both = lambda L: {1: L, -1: L}
if KEY == 'A':
    s = Model('A', {1: [(6, .29, .37), (7, .27, .42), (8, .31, .40)], -1: [(7, .56, .66), (8, .54, .62)]}, 1.7, 34); s.mh = {.42: 29}
    s.hull(hu); s.deck(hu, s.D, .008, 1); s.window(hu, 5.35, 7.75, .60, 4); s.hatch(hu, .27, 2.6, 2.6); s.wheel(hu, .88, .9); s.patch(hu, 1, .60, 1.0, 2, 1.8); s.patch(hu, -1, .40, 1.2, 2, 1.8)
    for t in (.50, .69): s.port(hu, ca, t, s.D + .72, .78)
    for sd, T in ((1, (.30, .345, .39)), (-1, (.58, .625))):
        for t in T: s.rib(bo, t, sd, .30, .42, 0, -1.0, .62, BONED)
    s.mast(rg, .42, 29, .62); s.bowsprit(rg, 8.5, 3.4, .8); s.beak(hu, .72, False); s.shroud(rg, .42, 20, .04); s.flag(sa, .42, 26.4, .7)
    s.square(sa, rg, .42, 26, 5.2, 7.5, 10, 1.3, .25, 1); s.square(sa, rg, .42, 20, 9.6, 10.5, 12.5, 2.2); z = s.z(.42); s.side(sa, rg, (0, 18.6, z + .8), (0, s.D + 5.4, z + .8), (1.2, 23.6, z + 8.6), (2.2, s.D + 6.6, z + 13.6), 1.7, holes=1, spar=True); s.jibs(sa, rg, .42, (22,), 2.2); s.lantern(hu, .75)
    s.slots['Crew'] = [(-1.2, s.D, s.z(.86), 0), (1.7, s.D, s.z(.17), 20)]
if KEY == 'C':
    s = Model('C', {1: [(6, .51, .56), (7, .48, .60), (8, .50, .57)], -1: [(7, .52, .62), (8, .50, .58)]}, 2.0, 40); s.mh = {.30: 39, .62: 40}; z = s.z(.62)
    s.hull(hu); s.deck(hu, s.D, .008, s.tq + .02); s.deck(hu, s.QD, s.tq, 1); s.bulkhead(hu); s.window(hu, 9.2, 12.5, .66, 5); s.hatch(hu, .46, 3.4, 3.4); s.wheel(hu, .88); s.patch(hu, 1, .82, 3.2, 2, 2.4); s.patch(hu, -1, .39, 1.4, 2, 2.2)
    for t in (.42, .545, .67): s.port(hu, ca, t, s.D + .86, .9)
    for sd, T in ((1, (.51, .55, .59)), (-1, (.53, .57, .61))):
        for t in T: s.rib(bo, t, sd, .34, .5, 0, -1.1, .60, BONED)
    for t, h in ((.17, 1.6), (.235, 1.9), (.30, 1.6)):
        for sd in (-1, 1): s.rib(bo, t, sd, .10, .72, h)
    s.mast(rg, .30, 39, .82); s.mast(rg, .62, 40, .82); s.nest(rg, .62, 28.2, 1.5); s.bowsprit(rg, 13, 5.4, 1.05); s.beak(bo, 1.02, True); s.shroud(rg, .30, 27, .03); s.shroud(rg, .62, 28, .026); s.flag(sa, .62, 37.2, .95); s.flag(sa, .30, 36.2, .8)
    s.square(sa, rg, .30, 35.4, 7, 9.5, 12.5, 1.6, .26); s.square(sa, rg, .30, 27.4, 12, 13, 15.5, 2.6); s.square(sa, rg, .62, 36.6, 6.4, 9.5, 12, 1.6, .26, 1); s.side(sa, rg, (0, 26.5, z + .95), (0, s.QD + 5.4, z + .95), (1.2, 32.5, z + 12), (2.6, s.QD + 6.8, z + 18.5), 2., holes=2, spar=True); s.jibs(sa, rg, .30, (30, 24), 2.8); y = s.z(.30); s.side(sa, rg, (0, 27, z - 1.1), (0, 15.5, y + 3), (0, 26.6, z - .9), (1.8, 16, z - 2), 1.8); s.lantern(hu, 1.)
    s.slots['Crew'] = [(-1.6, s.QD, s.z(.86), 0), (2.6, s.D, s.z(.20), 20), (-2.8, s.D, s.z(.37), -30)]
if KEY == 'G':
    s = Model('G', {1: [(6, .325, .385), (7, .31, .425), (8, .345, .41)], -1: [(6, .355, .415), (7, .315, .41), (8, .305, .375)]}, 2.8, 44); s.mh = {.25: 47, .51: 52, .79: 43}; z, y = s.z(.79), s.z(.51)
    s.hull(hu); s.deck(hu, s.D, .008, s.tq + .02); s.deck(hu, s.QD, s.tq, 1); s.bulkhead(hu); s.window(hu, 12.6, 17.2, .68, 6); s.hatch(hu, .38, 4.2, 4.2); s.wheel(hu, .90, 1.1); s.patch(hu, 1, .76, 1.7, 2, 2.4); s.patch(hu, -1, .63, 1.6, 3, 2.6)
    for t in (.555, .635, .715, .795, .87): s.port(hu, ca, t, s.D - 1.7, .98)
    for t, h in ((.16, 1.8), (.22, 2.2), (.28, 2.4), (.34, 2.2), (.40, 1.8)):
        for sd in (-1, 1): s.rib(bo, t, sd, .08, .88, h)
    for sd in (-1, 1):   # inti kabut kecil & redup
        s.core(bo, sd, .367, 1., .52, 'Aura', 5)
        s.slots['Core'].append((sd * (s.P(.367, .5, 1)[0] - 1.), 2., s.z(.367)))
    s.mast(rg, .25, 47, 1.02); s.mast(rg, .51, 52, 1.12); s.mast(rg, .79, 43, .9); s.nest(rg, .51, 30.6, 1.9); s.bowsprit(rg, 17, 7., 1.35)
    y = s.nose.y - 4.7; at = s.stem(y, .05); figurehead(bo, s, 1, at, 5.7, -14); s.neck(bo, 1.28, s.keel(0) + .5, y - .7); y = s.z(.51)
    for t, h, d in ((.25, 33, .024), (.51, 36, .024), (.79, 31, .02)): s.shroud(rg, t, h, d)
    s.flag(sa, .51, 49, 1.2); s.flag(sa, .25, 44.2, 1.); s.flag(sa, .79, 40.4, .9)
    for t, top, q in ((.25, 43.4, .92), (.51, 48, 1.)): s.square(sa, rg, t, top, 6 * q, 9.5 * q, 12 * q, 1.4, .28, 1); s.square(sa, rg, t, top - 7.4 * q, 9.5 * q, 13 * q, 16 * q, 2.2); s.square(sa, rg, t, top - 18.6 * q, 12.5 * q, 17 * q, 19.5 * q, 2.9, holes=3)
    s.square(sa, rg, .79, 39.6, 7, 9, 11.5, 1.5, .26, 1); s.side(sa, rg, (0, 30.4, z + 1.05), (0, s.QD + 5.6, z + 1.05), (1.4, 36.5, z + 11.5), (2.8, s.QD + 7, z + 18.5), 2.2, holes=2, spar=True); s.jibs(sa, rg, .25, (39, 32, 25), 3.2); s.side(sa, rg, (0, 34, z - 1.1), (0, 19.5, y + 3), (0, 33.6, z - .9), (1.8, 20, z - 2), 1.8); s.lantern(hu, 1.35)
    s.slots['Crew'] = [(-1.8, s.QD, s.z(.885), 0), (3.9, s.D, s.z(.17), 20), (-4.2, s.D, s.z(.33), -30), (4.2, s.D, s.z(.60), 90)]
if KEY == 'M':
    s = Model('M', {1: [(6, .355, .47), (7, .285, .52), (8, .30, .55), (9, .275, .50), (10, .33, .44)], -1: [(6, .33, .45), (7, .29, .535), (8, .275, .51), (9, .31, .55), (10, .38, .48)]}, 4.4, 48); s.mh = {.21: 56, .43: 63, .65: 57, .85: 41}; z, y = s.z(.85), s.z(.65)
    s.hull(hu); s.deck(hu, s.D, .008, s.tq + .02); s.deck(hu, s.QD, s.tq, 1); s.bulkhead(hu); s.window(hu, 16.6, 23.2, .70, 7); s.hatch(hu, .32, 5, 5); s.hatch(hu, .54, 5, 5); s.wheel(hu, .925, 1.2); s.patch(hu, 1, .88, 5.6, 3, 3); s.patch(hu, -1, .62, 1.4, 2, 3)
    for t in (.60, .665, .73, .795): s.port(hu, ca, t, s.D - 4.6, 1.02)
    for t in (.632, .697, .762): s.port(hu, ca, t, s.D - 1.2, .92)
    for t, h in ((.29, 2.2), (.335, 2.6), (.38, 2.9), (.425, 3.), (.47, 2.9), (.515, 2.6), (.56, 2.2)):
        for sd in (-1, 1): s.rib(bo, t, sd, .07, 1.05, h, .42)
    for sd in (-1, 1):   # inti kabut: gugusan kristal menyala di rongga dada
        s.core(bo, sd, .405, .9, 1.12, 'Core', 7)
        s.slots['Core'].append((sd * (s.P(.40, .5, 1)[0] - 1.2), 4., s.z(.40)))
    s.mast(rg, .21, 56, 1.2); s.mast(rg, .43, 63, 1.35); s.mast(rg, .65, 57, 1.2); s.mast(rg, .85, 41, .95, True); s.nest(rg, .43, 37.4, 2.2); s.nest(rg, .21, 32.4, 1.9); s.bowsprit(rg, 22, 9, 1.65)
    y = s.nose.y - 6.6; at = s.stem(y, .05); figurehead(bo, s, 1, at, 6.9, -14); s.neck(bo, 1.75, s.keel(0) + .6, y - 2.1); y = s.z(.65)
    for t, h, d in ((.21, 40, .02), (.43, 45, .02), (.65, 41, .017), (.85, 34, .016)): s.shroud(rg, t, h, d)
    s.flag(sa, .43, 59.4, 1.5); s.flag(sa, .21, 52.8, 1.2); s.flag(sa, .65, 53.8, 1.2)
    for t, top, q in ((.21, 52, 1.), (.43, 58.6, 1.12), (.65, 53, 1.)): s.square(sa, rg, t, top, 6.6 * q, 10 * q, 13 * q, 1.6, .28, 1); s.square(sa, rg, t, top - 8 * q, 10.4 * q, 14 * q, 17 * q, 2.4); s.square(sa, rg, t, top - 20.4 * q, (13.4 if t < .6 else 10) * q, 18 * q, 20.5 * q, 3.2, holes=2, emblem=t == .43)
    s.side(sa, rg, (0, 36, z + 1.05), (0, s.QD + 6.6, z + 1.05), (1.6, 43.5, z + 13), (3.2, s.QD + 9.4, z + 20.5), 2.6, holes=2, spar=True, tear=.13); s.jibs(sa, rg, .21, (47, 39, 31), 3.8); s.side(sa, rg, (0, 37, z - 1.1), (0, 25, y + 3.4), (0, 36.6, z - .9), (1.8, 26, z - 2), 1.8); s.lantern(hu, 1.8)
    s.slots['Crew'] = [(-2.2, s.QD, s.z(.91), 0), (4.8, s.D, s.z(.16), 20), (-5, s.D, s.z(.27), -30), (5.2, s.D, s.z(.60), 90), (4, s.QD, s.z(.76), 0), (1.2, 37.9, s.z(.43) - .9, 0)]
for k in (hu, rg, sa, bo, ca): k.done()
obs = [o for o in bpy.data.objects if o.type == 'MESH']
for o in list(bpy.data.objects):   # sisa kepala yang dipinjam
    if o.name.split('.')[0] in ('Head', 'Head_Glow'): bpy.data.objects.remove(o)
obs = [o for o in bpy.data.objects if o.type == 'MESH']; bpy.data.orphans_purge(do_recursive=True)
print('TRIS', KEY, sum(len(o.data.polygons) for o in obs), {o.name: len(o.data.polygons) for o in obs})
for f in ('zfight', 'see_through'): exec(open(f'{HERE}/{f}.py', encoding='utf8').read())
TRY = 'CHECK' in sys.argv; zcheck(obs, stop=not TRY); hole = see_through(obs, groups=('Hull', 'Trim'), rays=60000)
if hole and not TRY: sys.exit('GAGAL: ada bagian yang tembus pandang.')
if not TRY: export(NAME)
json.dump(s.slots, open(f'{OUT}/{NAME}_slots.json', 'w'))

# ---------- pratinjau (tidak ikut diekspor): awak = model Skeleton asli, boneka krem = pemain 5 stud
def crew(n, at, ry):
    with bpy.data.libraries.load(f'{HERE}/../Skeleton_d{n}.blend') as (a, b): b.objects = [o for o in a.objects if not o.startswith('Wpn')]
    for o in b.objects:
        if o and o.type == 'MESH': o.matrix_world = Matrix.Translation((at[0], -at[2], at[1])) @ Matrix.Rotation(math.radians(ry), 4, 'Z') @ o.matrix_world; bpy.context.scene.collection.objects.link(o)
for i, c in enumerate(s.slots['Crew']): crew(3 if i == 0 and KEY != 'A' else 2 if i % 2 and KEY in 'GM' else 1, c, -c[3])
q = s.L / 48; h = max(s.mh.values()) / 2 - 2
V_ = dict(hero=((60 * q, 15 * q, -66 * q), (0, h - 1, -10 * q), 38, (1500, 1250)), side=((150 * q, h + 3, -3 * q), (0, h, -4 * q), 62, (1600, 1200)), back=((44 * q, 17 * q, 74 * q), (0, h - 2, 1 * q), 44, (1400, 1200)), bow=((22 * q, 9 * q, -52 * q), (0, 6 * q, -24 * q), 50, (1200, 900)), stern=((12 * q, 11 * q, 60 * q), (0, 8 * q, 22 * q), 52, (1200, 900)), top=((0, 95 * q, 1), (0, 0, -6 * q), 50, (900, 1200)), front=((0, 12 * q, -95 * q), (0, h - 1, 0), 45, (1000, 1200)), deck=((26 * q, 26 * q, 30 * q), (0, 6 * q, 2 * q), 42, (1200, 900)), face=((5 * q, 7 * q, -62 * q), (0, 6.5 * q, -26 * q), 55, (1200, 900)), prow=((48 * q, 8 * q, -30 * q), (0, 6 * q, -27 * q), 62, (1200, 900)), waist=((34 * q, 6 * q, -12 * q), (3 * q, 4 * q, -5 * q), 46, (1200, 900)))
only = [a for a in sys.argv if a in V_] or list(V_)
for i, n in enumerate(only):
    p, t, f, res = V_[n]
    if i == 0: shots(f'{NAME}_{n}_', [(p, t, f)], 0, res, (-.85, .62, 0))
    else:
        sc = bpy.context.scene; cam = sc.camera; P, Q = V((p[0], -p[2], p[1])), V((t[0], -t[2], t[1])); cam.location = P; cam.rotation_euler = (Q - P).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = f; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = f'{SCR}/{NAME}_{n}_0.png'; bpy.ops.render.render(write_still=True)
