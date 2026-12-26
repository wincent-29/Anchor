# Model final kapal Pirate d1-d4. Satu kapal sekali jalan:
#   blender --background --python pirate_ship.py -- <folder .blend/.glb> <folder kerja berisi tex2/> <A|C|G|M> [CHECK]
#   tex2/ = isi textures_dock, textures_island (Rock, Grass, Sand), textures_pirate_ship. Sketsa: pirate_ship_sketch.py; ukuran: skeleton_ship_shape.py (sama untuk semua faksi).
# Mesh: <Bagian>_<Bahan>, bagian khas faksi = Arms. Titik awak, moncong meriam, lentera, jendela -> <nama>_slots.json (y = 0 garis air, haluan -z).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pirate_ship_kit import *
from enemy_ship_finish import finish
KEY = sys.argv[sys.argv.index('--') + 3]; NAME = 'PirateShip_' + dict(A='d1', C='d2', G='d3', M='d4')[KEY]
hu, rg, sa, ar, ca = SK('Hull', 11), SK('Rig', 5), SK('Sails', 21), SK('Arms', 7), SK('Cannons', 3)
if KEY == 'A':   # Deckhand: polos, penuh tambalan
    s = Pirate('A', {}, 1.7, 34); s.mh = {.42: 29}; z = s.z(.42); tiers = (1, 1)
    s.hull(hu); s.deck(hu, s.D, .008, 1); s.window(hu, 5.35, 7.75, .60, 4); s.wheel(hu, .88, .9); s.patch(hu, 1, .36, 1.5, 3, 2.3); s.patch(hu, -1, .60, 1.4, 2, 2.1); s.patch(hu, 1, .84, 3.0, 2, 1.5); s.patch(hu, -1, .22, 2.6, 2, 1.9)
    for t in (.50, .69): s.port(hu, ca, t, s.D + .72, .78)
    s.paintband(ar); s.mast(rg, .42, 29, .62); s.bowsprit(rg, 8.5, 3.4, .8); s.beak(hu, .72, False); s.shroud(rg, .42, 20, .04); s.flag(sa, .42, 26.4, .7); s.lantern(hu, .75); s.anchor(ar, (.17, .55), .85, 1)
    barrel_(hu, 3.4, s.D, s.z(.29), .85); barrel_(hu, 3.7, s.D, s.z(.345), .85); crate_(hu, -3.5, s.D, s.z(.30), 1.); crate_(hu, -3.4, s.D, s.z(.365), .8)
    s.patches = 1; s.square(sa, rg, .42, 26, 5.2, 7.5, 10, 1.3, .2, 0); s.patches = 3; s.square(sa, rg, .42, 20, 9.6, 10.5, 12.5, 2.2, holes=1); s.patches = 1; s.side(sa, rg, (0, 18.6, z + .8), (0, s.D + 5.4, z + .8), (1.2, 23.6, z + 8.6), (2.2, s.D + 6.6, z + 13.6), 1.7, holes=0, spar=True); s.jibs(sa, rg, .42, (22,), 2.2)
    s.slots['Crew'] = [(-1.2, s.D, s.z(.83), 0), (1.7, s.D, s.z(.17), 20)]
if KEY == 'C':   # Marauder: mata kapak, kulit berpaku, kait serbu
    s = Pirate('C', {}, 2.0, 40); s.mh = {.30: 39, .62: 40}; z = s.z(.62); y = s.z(.30); tiers = (2, 1, 1)
    s.hull(hu); s.deck(hu, s.D, .008, s.tq + .02); s.deck(hu, s.QD, s.tq, 1); s.bulkhead(hu); s.window(hu, 9.2, 12.5, .66, 5); s.hatch(hu, .46, 3.4, 3.4); s.wheel(hu, .88); s.patch(hu, -1, .50, 1.4, 2, 2.4)
    for t in (.42, .545, .67): s.port(hu, ca, t, s.D + .86, .9)
    s.paintband(ar); s.cutter(ar, 1.9, 8.3, 1.5)
    for g in (-1, 1):
        for i, (a, b) in enumerate(((.235, .335), (.145, .25), (.05, .16))): s.plate(ar, g, a, b, .60 - .02 * i, .955 + .017 * i, .46 + .20 * i, HIDE, 'Gear', .07, 1.9)
        for t, l in ((.365, 4.2), (.482, 5.2), (.61, 4.6)): s.grapple(ar, g, t, l, 1.05)
        s.gangway(ar, g, .755, .955, .72, 2.6)
    s.mast(rg, .30, 39, .82); s.mast(rg, .62, 40, .82); s.nest(rg, .62, 28.2, 1.5); s.bowsprit(rg, 13, 5.4, 1.05); s.shroud(rg, .30, 27, .03); s.shroud(rg, .62, 28, .026); s.flag(sa, .62, 37.2, .95); s.flag(sa, .30, 36.2, .8); s.lantern(hu, 1.)
    s.patches = 1; s.square(sa, rg, .30, 35.4, 7, 9.5, 12.5, 1.6, .2, 0); s.square(sa, rg, .30, 27.4, 12, 13, 15.5, 2.6, holes=1); s.patches = 0; s.square(sa, rg, .62, 36.6, 6.4, 9.5, 12, 1.6, .2, 1); s.patches = 2; s.side(sa, rg, (0, 26.5, z + .95), (0, s.QD + 5.4, z + .95), (1.2, 32.5, z + 12), (2.6, s.QD + 6.8, z + 18.5), 2., holes=1, spar=True); s.patches = 0; s.jibs(sa, rg, .30, (30, 24), 2.8); s.side(sa, rg, (0, 27, z - 1.1), (0, 15.5, y + 3), (0, 26.6, z - .9), (1.8, 16, z - 2), 1.8)
    s.slots['Crew'] = [(-1.6, s.QD, s.z(.85), 0), (2.6, s.D, s.z(.20), 20), (-2.8, s.D, s.z(.37), -30)]
if KEY == 'G':   # Corsair: burung pemangsa hitam bersayap, tiang haluan berujung mata tombak
    s = Pirate('G', {}, 2.8, 44); s.mh = {.25: 47, .51: 52, .79: 43}; z, y = s.z(.79), s.z(.51); tiers = (3, 1, 2, 1)
    s.hull(hu); s.deck(hu, s.D, .008, s.tq + .02); s.deck(hu, s.QD, s.tq, 1); s.bulkhead(hu); s.window(hu, 12.6, 17.2, .68, 6); s.hatch(hu, .38, 4.2, 4.2); s.wheel(hu, .90, 1.1); s.patch(hu, 1, .47, 1.3, 2, 2.6); s.patch(hu, -1, .60, 1.3, 2, 2.6)
    for t in (.555, .635, .715, .795, .87): s.port(hu, ca, t, s.D - 1.7, .98)
    s.paintband(ar); s.mast(rg, .25, 47, 1.02); s.mast(rg, .51, 52, 1.12); s.mast(rg, .79, 43, .9); s.nest(rg, .51, 30.6, 1.9); s.bowsprit(rg, 17, 7., 1.35); s.lantern(hu, 1.3)
    d = (s.tip - s.nose).normalized(); cyl(rg, s.tip - d * 1.2, s.tip + d * 5.4, [(0, 0), (.56, 0), (.56, .22), (.98, .38), (0, 1)], STEEL, 'Gear', 4, False)
    s.raptor(ar, s.nose.y - 5., 3.1); s.wing(ar, 1); s.wing(ar, -1)
    for t, h, d in ((.25, 33, .024), (.51, 36, .024), (.79, 31, .02)): s.shroud(rg, t, h, d)
    s.flag(sa, .51, 49, 1.2); s.flag(sa, .25, 44.2, 1.); s.flag(sa, .79, 40.4, .9)
    for t, top, q in ((.25, 43.4, .92), (.51, 48, 1.)): s.square(sa, rg, t, top, 6 * q, 9.5 * q, 12 * q, 1.4, .2, 0); s.square(sa, rg, t, top - 7.4 * q, 9.5 * q, 13 * q, 16 * q, 2.2, holes=1); s.patches = 1; s.square(sa, rg, t, top - 18.6 * q, 12.5 * q, 17 * q, 19.5 * q, 2.9, holes=1); s.patches = 0
    s.square(sa, rg, .79, 39.6, 7, 9, 11.5, 1.5, .2, 0); s.patches = 1; s.side(sa, rg, (0, 30.4, z + 1.05), (0, s.QD + 5.6, z + 1.05), (1.4, 36.5, z + 11.5), (2.8, s.QD + 7, z + 18.5), 2.2, holes=1, spar=True); s.patches = 0; s.jibs(sa, rg, .25, (39, 32, 25), 3.2); s.side(sa, rg, (0, 34, z - 1.1), (0, 19.5, y + 3), (0, 33.6, z - .9), (1.8, 20, z - 2), 1.8)
    s.slots['Crew'] = [(-1.8, s.QD, s.z(.875), 0), (3.9, s.D, s.z(.17), 20), (-4.2, s.D, s.z(.33), -30), (4.2, s.D, s.z(.60), 90)]
if KEY == 'M':   # Broadside Captain: banteng, haluan berlapis besi, pancang, bendera rampasan
    s = Pirate('M', {}, 4.4, 48); s.mh = {.21: 56, .43: 63, .65: 57, .85: 41}; z, y = s.z(.85), s.z(.65); tiers = (3, 1, 2, 1, 2, 1)
    s.hull(hu); s.deck(hu, s.D, .008, s.tq + .02); s.deck(hu, s.QD, s.tq, 1); s.bulkhead(hu); s.window(hu, 16.6, 23.2, .70, 7); s.hatch(hu, .32, 5, 5); s.hatch(hu, .54, 5, 5); s.wheel(hu, .925, 1.2); s.patch(hu, 1, .50, 1.6, 3, 3.2); s.patch(hu, -1, .53, 1.6, 3, 3.2)
    for t in (.60, .665, .73, .795): s.port(hu, ca, t, s.D - 4.6, 1.02)
    for t in (.632, .697, .762): s.port(hu, ca, t, s.D - 1.2, .92)
    s.paintband(ar, .27); s.bull(ar, 10.4, 4.1); s.stakes(ar, (.385, .43, .475, .52, .565), .74, 6.6, .62)
    for g in (-1, 1):   # tiga baris pelat, tepi belakangnya tidak rata
        for i, (b0, b1, T) in enumerate(((.80, .975, (.035, .12, .215, .30)), (.60, .785, (.035, .11, .19, .275, .35)), (.40, .585, (.05, .13, .22, .30)))):
            for a, b in zip(T, T[1:]): s.plate(ar, g, a + .002, b - .002, b0, b1, .48 + .12 * (i % 2), IRON, 'Trim', 0, 2.3, rv=.24)
    s.mast(rg, .21, 56, 1.2); s.mast(rg, .43, 63, 1.35); s.mast(rg, .65, 57, 1.2); s.mast(rg, .85, 41, .95); s.nest(rg, .43, 37.4, 2.2); s.nest(rg, .21, 32.4, 1.9); s.bowsprit(rg, 22, 9, 1.65); s.lantern(hu, 1.7)
    for t, h, d in ((.21, 40, .02), (.43, 45, .02), (.65, 41, .017), (.85, 34, .016)): s.shroud(rg, t, h, d)
    s.flag(sa, .43, 59.4, 1.5); s.flag(sa, .21, 52.8, 1.2); s.flag(sa, .65, 53.8, 1.2)
    for t, top, q in ((.21, 52, 1.), (.43, 58.6, 1.12), (.65, 53, 1.)): s.square(sa, rg, t, top, 6.6 * q, 10 * q, 13 * q, 1.6, .2, 0); s.patches = 1; s.square(sa, rg, t, top - 8 * q, 10.4 * q, 14 * q, 17 * q, 2.4, holes=1); s.patches = 0; s.square(sa, rg, t, top - 20.4 * q, (13.4 if t < .6 else 10) * q, 18 * q, 20.5 * q, 3.2, holes=0 if t == .43 else 2, emblem=t == .43)
    s.side(sa, rg, (0, 35, z + 1.05), (0, s.QD + 6.6, z + 1.05), (1.2, 41, z + 9.5), (2.4, s.QD + 8.4, z + 13), 2., holes=1, spar=True, tear=.13); s.jibs(sa, rg, .21, (47, 39, 31), 3.8); s.side(sa, rg, (0, 35, z - 1.1), (0, 25, y + 3.4), (0, 34.6, z - .9), (1.8, 26, z - 2), 1.8)
    for x, l, lean, bands, c in ((-8.4, 13, -.42, (('Trim', RUST), ('Trim', CANVAS)), 1.75), (3.4, 20, .10, (('Gear', BLUE), ('Trim', CANVAS)), 2.), (8.4, 13, .42, (('Trim', CANVAS), ('Gear', BLACK)), 1.75)): s.trophy(sa, rg, x, l, lean, bands, c)
    s.slots['Crew'] = [(-2.2, s.QD, s.z(.90), 0), (4.8, s.D, s.z(.16), 20), (-5, s.D, s.z(.27), -30), (5.2, s.D, s.z(.60), 90), (4, s.QD, s.z(.76), 0), (1.2, 37.9, s.z(.43) - .9, 0)]
finish(s, (hu, rg, sa, ar, ca), NAME, KEY, 'Pirate', tiers)
