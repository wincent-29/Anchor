# Busur silang Skeleton d1 & d2 (d3 = NavalArbalest di skeleton_d3.py). Anak panah = bagian 'W:<Senjata>_Bolt' yang terpisah:
# di game disembunyikan setelah menembak, muncul lagi sesudah mengisi.  -z = arah tembak, titik nol = genggaman kanan.
def sec(x, y, z, a, b): return [(x + i * a, y + j * b, z) for i, j in ((-.6, -1), (.6, -1), (1, -.6), (1, .6), (.6, 1), (-.6, 1), (-1, .6), (-1, -.6))]
def bolt(m, w, y, z0, z1, shaft, head, vane):   # z0 = pangkal (di kunci tali), z1 = ujung mata
    b = w + '_Bolt'; m.rod((0, y, z0), (0, y, z1 + .30), .022, shaft, b, 6)
    m.mesh([(.075, y, z1 + .30), (0, y + .04, z1 + .33), (-.075, y, z1 + .30), (0, y - .04, z1 + .33), (0, y, z1), (0, y, z1 + .40)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], head, b)
    for x in (-1, 1): m.plate([(x * .018, y, z0 - .06), (x * .07, y, z0 - .04), (x * .07, y, z0 - .24), (x * .018, y, z0 - .32)], .018, vane, b)
def crossbow(m, name, wood, limb, metal, steel):   # steel = busur baja (d2); tanpa itu busur kayu tebal berikat tali (d1)
    w = m.weapon(name, 'gun', .85)
    m.rings([sec(*r) for r in ((.05, -.22, .90, .066, .175), (.045, -.19, .58, .062, .130), (.02, -.08, .26, .054, .075), (0, 0, .10, .050, .068), (0, 0, -.13, .052, .072), (0, .045, -.32, .072, .112), (0, .045, -.66, .070, .108), (0, .055, -1.05, .058, .085), (0, .055, -1.92, .064, .090))], wood, w)   # popor + gelagar
    m.rings([sec(.05, -.222, .885, .078, .190), sec(.052, -.225, .955, .070, .178)], metal, w)   # pelat popor
    T = .055; Z = -1.78   # pusat busur
    if steel:
        path = [(0, 0), (.26, -.01), (.56, .06), (.82, .20), (1.0, .42)]; size = [(.046, .078), (.046, .078), (.040, .064), (.033, .048), (.026, .036)]
    else:
        path = [(0, 0), (.26, .0), (.55, .07), (.79, .20), (.95, .38)]; size = [(.072, .088), (.070, .084), (.060, .070), (.046, .052), (.034, .038)]
    for x in (-1, 1):
        m.tube([(x * a, T, Z + b) for a, b in path], size, limb, w, 6)
        a, b = path[-1]; m.rod((x * (a - .05), T, Z + b - .055), (x * (a + .015), T, Z + b + .02), .052 if steel else .058, metal if steel else 'boneo', w, 6)   # sepatu tali di ujung
        m.tube([(x * (a - .015), T + .03, Z + b), (0, .176, -.68)], .014, 'boneo', w, 4)   # tali tertarik ke kunci
        if not steel:   # ikatan tali tambang silang di tengah busur
            m.tube([(x * .085, -.055, Z + .13), (x * .10, .05, Z + .10), (x * .085, .165, Z - .12)], .022, 'boneo', w, 5); m.tube([(x * .10, -.055, Z - .13), (x * .118, .06, Z - .09), (x * .10, .165, Z + .13)], .022, 'boneo', w, 5)
    if steel:
        m.rings([sec(0, .062, Z + .13, .092, .118), sec(0, .062, Z - .11, .092, .118)], metal, w)   # sepatu busur
        for z in (-.92, -1.32): m.rings([sec(0, .052, z + .035, .074, .104), sec(0, .052, z - .035, .074, .104)], metal, w)
        for x in (-1, 1): m.plate([(x * .078, -.03, -.36), (x * .078, .10, -.34), (x * .078, .10, -.60), (x * .078, .0, -.62)], .022, metal, w)   # pelat kunci
    else:
        for y in (-.055, .165): m.rod((-.088, y, Z), (.088, y, Z), .026, 'boneo', w, 5)
        m.rings([sec(0, .050, -.98, .073, .101), sec(0, .050, -1.04, .073, .101)], metal, w)
    m.box((0, .160, -.72), (0, .160, -1.90), .052, .040, metal if steel else wood, w, ch=.1)   # alur anak panah
    m.box((0, .165, -.50), (0, .165, -.67), .085, .105, metal, w, ch=.25)   # kunci tali
    r = .026 if steel else .024; e = -1.90
    m.tube([(.050, .03, e + .03), (.135, .01, e - .13), (.140, 0, e - .30), (.075, -.01, e - .42), (-.075, -.01, e - .42), (-.140, 0, e - .30), (-.135, .01, e - .13), (-.050, .03, e + .03)], r, metal, w, 5)   # sanggurdi pijakan
    m.tube([(0, -.035, -.44), (0, -.15, -.40), (0, -.25, -.26), (0, -.275, .0), (0, -.315, .18), (0, -.375, .27)], (.024, .020), metal, w, 5)   # tuas picu
    bolt(m, w, .206, -.74, -2.42, 'boneo' if steel else wood, metal, 'cloth')
