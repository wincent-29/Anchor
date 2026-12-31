# Model final kapal Drowned d1-d4. Satu kapal sekali jalan:
#   blender --background --python drowned_ship.py -- <folder .blend/.glb> <folder kerja berisi tex2/> <A|C|G|M> [CHECK]
#   tex2/ = isi textures_dock, textures_island (Rock, Grass, Sand), textures_drowned_ship. Sketsa: drowned_ship_sketch.py; ukuran: skeleton_ship_shape.py (sama untuk semua faksi).
# Mesh: <Bagian>_<Bahan>, bagian khas faksi = Growth. Titik awak, moncong meriam, lentera, jendela -> <nama>_slots.json (y = 0 garis air, haluan -z).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drowned_ship_kit import *
from enemy_ship_finish import finish
KEY = sys.argv[sys.argv.index('--') + 3]; NAME = 'DrownedShip_' + dict(A='d1', C='d2', G='d3', M='d4')[KEY]
hu, rg, sa, gr, ca = SK('Hull', 11), SK('Rig', 5), SK('Sails', 21), SK('Growth', 7), SK('Cannons', 3)
if KEY == 'A':   # Drowned: rambut rumput laut, jangkar
    s = Drown('A', {1: [(7, .60, .68), (8, .58, .66)], -1: [(7, .26, .36), (8, .28, .39)]}, 1.7, 34); s.mh = {.42: 29}; z = s.z(.42); tiers = (1, 1)
    s.hull(hu); s.deck(hu, s.D, .008, 1); s.window(hu, 5.35, 7.75, .60, 4); s.hatch(hu, .27, 2.6, 2.6); s.wheel(hu, .88, .9); s.patch(hu, 1, .40, 2.1, 2, 1.8)
    for t in (.50, .69): s.port(hu, ca, t, s.D + .72, .78)
    s.mast(rg, .42, 29, .62); s.bowsprit(rg, 8.5, 3.4, .8); s.beak(hu, .72, False); s.shroud(rg, .42, 20, .04); s.flag(sa, .42, 26.4, .7)
    s.square(sa, rg, .42, 26, 5.2, 7.5, 10, 1.3, .25, 1); s.square(sa, rg, .42, 20, 9.6, 10.5, 12.5, 2.2); s.side(sa, rg, (0, 18.6, z + .8), (0, s.D + 5.4, z + .8), (1.2, 23.6, z + 8.6), (2.2, s.D + 6.6, z + 13.6), 1.7, holes=1, spar=True); s.jibs(sa, rg, .42, (22,), 2.2); s.lantern(hu, .75)
    s.slime(gr, .8, .7); s.anchor(gr, (.17, .55), .92, 1)
    for t, b, w in ((.27, .60, 1.), (.315, .45, 1.3), (.355, .66, .9), (.595, .72, .9), (.79, .55, 1.2), (.835, .68, .9)): s.drape(gr, t, 1, b, w); s.drape(gr, 1.06 - t, -1, b, w)
    s.cluster(gr, .75, .46, 1, 9, 1.7, 1., .40); s.cluster(gr, .19, .48, -1, 9, 1.7, 1., .40)
    for f, l in ((.25, 3.4), (.36, 2.2), (.60, 2.6)): s.strand(gr, s.nose.lerp(s.tip, f), l, .5)
    for u, l in ((-1, 3.4), (1, 4.2)): s.strand(gr, s.yard(.42, 20, 10.5, u * .95), l, .6)
    s.slots['Crew'] = [(-1.2, s.D, s.z(.83), 0), (1.7, s.D, s.z(.17), 20)]
if KEY == 'C':   # Barnacled Drowned: bongkah teritip di kanan, jenggot rumput laut
    s = Drown('C', {1: [(6, .49, .55), (7, .47, .58)], -1: [(7, .52, .62), (8, .50, .58)]}, 2.0, 40); s.mh = {.30: 39, .62: 40}; z = s.z(.62); tiers = (2, 1, 1)
    s.hull(hu); s.deck(hu, s.D, .008, s.tq + .02); s.deck(hu, s.QD, s.tq, 1); s.bulkhead(hu); s.window(hu, 9.2, 12.5, .66, 5); s.hatch(hu, .46, 3.4, 3.4); s.wheel(hu, .88); s.patch(hu, -1, .30, 3.2, 2, 2.4)
    for t in (.42, .545, .67): s.port(hu, ca, t, s.D + .86, .9)
    s.mast(rg, .30, 39, .82); s.mast(rg, .62, 40, .82); s.nest(rg, .62, 28.2, 1.5); s.bowsprit(rg, 13, 5.4, 1.05); s.beak(hu, 1.02, False); s.shroud(rg, .30, 27, .03); s.shroud(rg, .62, 28, .026); s.flag(sa, .62, 37.2, .95); s.flag(sa, .30, 36.2, .8)
    s.square(sa, rg, .30, 35.4, 7, 9.5, 12.5, 1.6, .24); s.square(sa, rg, .30, 27.4, 12, 13, 15.5, 2.6); s.square(sa, rg, .62, 36.6, 6.4, 9.5, 12, 1.6, .24, 1); s.side(sa, rg, (0, s.H(26.5), z + .95), (0, s.QD + s.H(5.4), z + .95), (1.2, s.H(32.5), z + s.Z(12)), (2.6, s.QD + s.H(6.8), z + s.Z(18.5)), 2., holes=2, spar=True); s.jibs(sa, rg, .30, (30, 24), 2.8); y = s.z(.30); s.side(sa, rg, (0, s.H(27), z - 1.1), (0, s.H(15.5), y + 3), (0, s.H(26.6), z - .9), (1.8, s.H(16), z - 2), 1.8); s.lantern(hu, 1.)
    s.slime(gr, 1.1, .9); s.cluster(gr, .205, .66, 1, 46, 5.2, 3.1, 1.3); s.cluster(gr, .33, .42, 1, 11, 2.8, 1.2, .62); s.cluster(gr, .70, .42, 1, 11, 2.8, 1.1, .62); s.cluster(gr, .12, .45, -1, 10, 2.4, 1.3, .62); s.cluster(gr, .70, .42, -1, 13, 3.4, 1.3, .66)
    s.net(gr, .765, .95, 1, .52, 10); s.net(gr, .335, .475, -1, .56, 8)
    b = s.stem(s.top(0) - 3 * 1.02, 1.5 * 1.02)
    for i in range(9): f = i / 8; o = b + V((((i % 3) - 1) * .62, .5 + 2.1 * f, -.4 - 1.85 * f)); s.strand(gr, o, 6.2 - 1.0 * abs(i - 4) * .7, 1.1)   # jenggot
    for t, b, w in ((.335, .60, 1.3), (.37, .72, 1.1), (.605, .62, 1.3), (.735, .62, 1.2)): s.drape(gr, t, 1, b, w)
    for t, b, w in ((.14, .60, 1.4), (.20, .72, 1.1), (.25, .55, 1.4), (.605, .66, 1.3), (.72, .6, 1.4)): s.drape(gr, t, -1, b, w)
    for d in (.2, .5, .85): s.strand(gr, (2.6 * d, s.QD + 5. + 1.4 * d - .15, z + .95 + 17.5 * d), 2.2 + d, .8)
    for u, l in ((-1, 4.6), (1, 5.4)): s.strand(gr, s.yard(.30, 27.4, 13, u * .95), l, .8)
    s.slots['Crew'] = [(-1.6 * s.k['x'], s.QD, s.z(.85), 0), (2.6 * s.k['x'], s.D, s.z(.20), 20), (-2.8 * s.k['x'], s.D, s.z(.37), -30)]
if KEY == 'G':   # Abyssal Drowned: ikan laut dalam berumpan
    s = Drown('G', {}, 2.8, 44); s.mh = {.25: 47, .51: 52, .79: 43}; z, y = s.z(.79), s.z(.51); tiers = (3, 1, 2, 1)
    s.hull(hu); s.deck(hu, s.D, .008, s.tq + .02); s.deck(hu, s.QD, s.tq, 1); s.bulkhead(hu); s.window(hu, 12.6, 17.2, .68, 6); s.hatch(hu, .38, 4.2, 4.2); s.wheel(hu, .90, 1.1)
    for t in (.555, .635, .715, .795, .87): s.port(hu, ca, t, s.D - 1.7, .98)
    s.mast(rg, .25, 47, 1.02); s.mast(rg, .51, 52, 1.12); s.mast(rg, .79, 43, .9); s.nest(rg, .51, 30.6, 1.9); s.bowsprit(rg, 17, 7., 1.35)
    for t, h, d in ((.25, 33, .024), (.51, 36, .024), (.79, 31, .02)): s.shroud(rg, t, h, d)
    s.flag(sa, .51, 49, 1.2); s.flag(sa, .25, 44.2, 1.); s.flag(sa, .79, 40.4, .9)
    for t, top, q in ((.25, 43.4, .92), (.51, 48, 1.)): s.square(sa, rg, t, top, 6 * q, 9.5 * q, 12 * q, 1.4, .24, 1); s.square(sa, rg, t, top - 7.4 * q, 9.5 * q, 13 * q, 16 * q, 2.2); s.square(sa, rg, t, top - 18.6 * q, 12.5 * q, 17 * q, 19.5 * q, 2.9, holes=3)
    s.square(sa, rg, .79, 39.6, 7, 9, 11.5, 1.5, .24, 1); s.fan(sa, rg, (0, s.QD + 5., z + 1.3), 12, 84, (15, 19.5, 21.5, 21, 18.5), 2.2); s.jibs(sa, rg, .25, (39, 32, 25), 3.2); s.side(sa, rg, (0, s.H(34), z - 1.1), (0, s.H(19.5), y + 3), (0, s.H(33.6), z - .9), (1.8, s.H(20), z - 2), 1.8)
    s.angler(gr, s.nose.y - 5.2 * s.k['c'], 4.1); s.crest(gr, (.80, .85, .90, .95, .995), (3.2, 4.6, 5.4, 5., 3.6)); s.dots(gr, [.13 + i * .043 for i in range(9)], lambda i: .595 + .03 * math.sin(i * .8), .54, .30)
    s.slime(gr, 1.4, 1.1); s.net(gr, .17, .28, 1, .74, 6); s.cluster(gr, .60, .36, 1, 14, 4.4, 1.4, .75); s.cluster(gr, .40, .36, -1, 14, 4.4, 1.4, .75)
    for t, b, w in ((.30, .74, 1.5), (.35, .66, 1.8), (.40, .76, 1.4), (.48, .70, 1.5)):
        for g in (-1, 1): s.drape(gr, t + .01 * g, g, b, w)
    for t, h, w in ((.25, 26.3, 15.6), (.51, 29.4, 17)):
        for u, l in ((-1, 5.6), (1, 6.4)): s.strand(gr, s.yard(t, h, w, u * .95), l, .95)
    s.slots['Crew'] = [(-1.8 * s.k['x'], s.QD, s.z(.875), 0), (3.9 * s.k['x'], s.D, s.z(.17), 20), (-4.2 * s.k['x'], s.D, s.z(.33), -30), (4.2 * s.k['x'], s.D, s.z(.60), 90)]
if KEY == 'M':   # Tide Warden: mahkota karang, cangkang berduri, tanduk hiu gergaji, tiang patah berlentera
    H = [(7, .37, .46), (8, .35, .50), (9, .38, .47)]; s = Drown('M', {1: H, -1: H}, 4.4, 48); s.mh = {.21: 56, .43: 63, .65: 57, .85: 41}; z, y = s.z(.85), s.z(.65); tiers = (3, 1, 2, 1, 2, 1)
    s.hull(hu); s.deck(hu, s.D, .008, s.tq + .02); s.deck(hu, s.QD, s.tq, 1); s.bulkhead(hu); s.window(hu, 16.6, 23.2, .70, 7); s.hatch(hu, .32, 5, 5); s.hatch(hu, .54, 5, 5); s.wheel(hu, .925, 1.2)
    for t in (.60, .665, .73, .795): s.port(hu, ca, t, s.D - 4.6, 1.02)
    for t in (.632, .697, .762): s.port(hu, ca, t, s.D - 1.2, .92)
    s.mast(rg, .21, 56, 1.2); s.mast(rg, .43, 63, 1.35); s.mast(rg, .65, 57, 1.2); s.mast(rg, .85, 41, .95, True); s.nest(rg, .43, 37.4, 2.2); s.nest(rg, .21, 32.4, 1.9); s.bowsprit(rg, 22, 9, 1.65)
    for t, h, d in ((.21, 40, .02), (.43, 45, .02), (.65, 41, .017), (.85, 34, .016)): s.shroud(rg, t, h, d)
    s.flag(sa, .43, 59.4, 1.5); s.flag(sa, .21, 52.8, 1.2); s.flag(sa, .65, 53.8, 1.2)
    for t, top, q in ((.21, 52, 1.), (.43, 58.6, 1.12), (.65, 53, 1.)): s.square(sa, rg, t, top, 6.6 * q, 10 * q, 13 * q, 1.6, .24, 1); s.square(sa, rg, t, top - 8 * q, 10.4 * q, 14 * q, 17 * q, 2.4); s.square(sa, rg, t, top - 20.4 * q, (13.4 if t < .6 else 10) * q, 18 * q, 20.5 * q, 3.2, holes=2, emblem=t == .43)
    s.side(sa, rg, (0, s.H(35), z + 1.05), (0, s.QD + s.H(6.6), z + 1.05), (1.6, s.H(42.5), z + s.Z(13)), (3.2, s.QD + s.H(9.4), z + s.Z(20.5)), 2.6, holes=2, spar=True, tear=.13); s.jibs(sa, rg, .21, (47, 39, 31), 3.8); s.side(sa, rg, (0, s.H(35), z - 1.1), (0, s.H(25), y + 3.4), (0, s.H(34.6), z - .9), (1.8, s.H(26), z - 2), 1.8)
    s.gallows(rg, 38, 1.8); s.saw(gr, 6.6 * 1.17, 19, 1.2); s.slime(gr, 1.7, 1.3)
    for g in (-1, 1):
        s.plates(gr, g, (.026, .052, .09, .14, .20, .27), .46, 1.)
        for t, l in ((.386, 3.), (.42, 3.8), (.456, 2.8)): s.branch(gr, s.Q(t, .50, g, -2.2), s.N(t, .5, g) + UP * .5 + V((0, 0, (t - .41) * 14)), l + 1.6, .58, CORAL if t == .42 else CORALL)
        for t, l in ((.80, 2.2), (.86, 2.9), (.92, 3.5), (.975, 4.2)): s.branch(gr, V(s.C(t, 1, g)) + V((-g * .2, -.3, 0)), (g * .35, 1, .30), l, .62, CORAL if t in (.86, .975) else CORALL)
        s.cluster(gr, .545, .36, g, 16, 4.6, 1.6, .95)
        for t, b, w in ((.325, .64, 2.), (.36, .74, 1.6), (.50, .72, 1.8), (.54, .62, 2.1), (.575, .74, 1.5)): s.drape(gr, t, g, b, w)
    for x, l in ((-.5, 4.4), (0, 5.2), (.5, 4.4)): s.branch(gr, V(s.S(x * s.sw(s.rows[-1][1]), s.rows[-1][1], -.1)) - UP * .2, (x * .5, 1, .35), l, .70, CORAL if x == 0 else CORALL)
    for t, h, w in ((.21, 31.6, 18), (.43, 35.8, 20.2), (.65, 32.6, 18)):
        for u, l in ((-1, 6.4), (1, 7.4)): s.strand(gr, s.yard(t, h, w, u * .95), l, 1.1)
    s.slots['Crew'] = [(-2.2 * s.k['x'], s.QD, s.z(.90), 0), (4.8 * s.k['x'], s.D, s.z(.16), 20), (-5 * s.k['x'], s.D, s.z(.27), -30), (5.2 * s.k['x'], s.D, s.z(.60), 90), (4 * s.k['x'], s.QD, s.z(.76), 0), (1.2, s.H(37.4) + .5, s.z(.43) - 1.1, 0)]
finish(s, (hu, rg, sa, gr, ca), NAME, KEY, 'Drowned', tiers)
