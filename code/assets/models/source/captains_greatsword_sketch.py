# Sketsa bentuk Captain's Greatsword.  python captains_greatsword_sketch.py  -> ../sketches/CaptainsGreatsword_1_Shape.png (memanggil Blender sendiri)
# Ruang model = tangan kanan: titik asal = pusat genggaman, bilah ke -Z, lebar bilah di sumbu Y, tebal di sumbu X. 1 unit = 1 stud.
import json, os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.normpath(f'{HERE}/../../animations/source')]
COLORS = dict(steel=(.60, .65, .70), edge=(.86, .89, .92), leather=(.36, .045, .035), brass=(.78, .52, .16), skin=(.80, .60, .42), boot=(.17, .10, .06), armR=(.30, .46, .60), man=(.62, .72, .80), pants=(.30, .27, .25), eye=(.03, .03, .03))
GRIP = (-.62, 1.62)            # gagang: dari pelindung sampai pangkal pommel; cukup untuk dua tangan R15 (masing-masing ±1 stud)
ROWS = [(-.80, .34), (-1.25, .36), (-4.10, .54), (-4.42, .52), (-5.20, 0)]   # bilah: (z, setengah lebar)
CORE = [(-.80, .15), (-1.25, .16), (-3.90, .22), (-4.15, .20), (-5.20, 0)]   # bidang tengah yang rata
T = .13                        # setengah tebal bilah
PARTS = ('Blade', 'Guard', 'Grip', 'Pommel')
def sword(m=((1, 0, 0, 0), (0, 1, 0, .158), (0, 0, 1, 0)), parts=PARTS, gap=0):   # m = matriks RightHand; gap = jarak antar bagian (gambar terpisah)
    from sketch_kit import mesh, lathe
    def at(dz): return lambda x, y, z: [m[i][0] * x + m[i][1] * (y - .158) + m[i][2] * (z + dz) + m[i][3] for i in range(3)]
    def box(f, y0, y1, z0, z1, h, c): mesh([f(a, b, d) for a in (-h, h) for b in (y0, y1) for d in (z0, z1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], c)
    if 'Blade' in parts:
        f = at(-2 * gap)
        for sx in (1, -1):
            for sy in (1, -1):   # serong mata bilah
                n = len(ROWS); v = [f(0, sy * w, z) for z, w in ROWS] + [f(sx * T * (0 if i == n - 1 else 1), sy * w, z) for i, (z, w) in enumerate(CORE)]
                mesh(v, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], 'edge')
            n = len(CORE); v = [f(sx * T * (0 if i == n - 1 else 1), s * w, z) for s in (1, -1) for i, (z, w) in enumerate(CORE)]; mesh(v, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], 'steel')
    if 'Guard' in parts:
        f = at(-gap)
        for s in (1, -1):   # lengan pelindung menekuk ke arah bilah, ujungnya bola
            pr = [(0, -.62, -.90), (.55, -.62, -.90), (1.02, -.86, -1.10), (1.12, -.98, -1.16)]
            v = [f(x, s * y, z) for y, a, c in pr for x, z in ((-.15, a), (.15, a), (.15, c), (-.15, c))]
            mesh(v, [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(3) for j in range(4)] + [(0, 1, 2, 3), (12, 13, 14, 15)], 'brass')
            lathe(f(0, s * 1.0, -1.05), f(0, s * 1.36, -1.13), [(0, .10), (.08, .19), (.26, .19), (.36, .08)], 'brass', 10)
        for s in (1, -1):   # medali kompas di kedua sisi
            lathe(f(s * .10, 0, -.80), f(s * .26, 0, -.80), [(0, .42), (.12, .42), (.16, .36)], 'brass', 16)
            import math
            v = [f(s * .28, math.sin(i * math.pi / 4) * (.31 if i % 2 == 0 else .10), -.80 - math.cos(i * math.pi / 4) * (.31 if i % 2 == 0 else .10)) for i in range(8)]; mesh(v + [f(s * .33, 0, -.80)], [(i, (i + 1) % 8, 8) for i in range(8)], 'leather')
    if 'Grip' in parts:
        f = at(0); a, b = GRIP; L = b - a; lathe(f(0, 0, a), f(0, 0, b), [(0, .15), (L * .5, .17), (L, .14)], 'leather', 10)
        for z in (a + .06, .51, b - .06): lathe(f(0, 0, z - .06), f(0, 0, z + .06), [(0, .205), (.12, .205)], 'brass', 10)
    if 'Pommel' in parts:
        f = at(gap); lathe(f(0, 0, 1.60), f(0, 0, 2.10), [(0, .13), (.08, .24), (.20, .31), (.34, .29), (.46, .16), (.50, .05)], 'brass', 12)
def cutlass(dy):   # pembanding: Cutlass greybox di ToolFactory
    from sketch_kit import mesh
    for (h, y0, y1, z0, z1, c) in ((.06, -.25, .25, -3.5, -.6, 'steel'), (.25, -.45, .45, -.60, -.44, 'brass'), (.12, -.12, .12, -.44, .45, 'boot')):
        mesh([(a, dy + b, d) for a in (-h, h) for b in (y0, y1) for d in (z0, z1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], c)

def blender_pass():
    import sketch_kit as K, captains_greatsword_moves as M
    D = json.load(open(f'{K.OUT}/poses.json')); K.COL.update(COLORS)
    K.grp('sword'); sword(); K.grp('flat'); sword(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 1, 0))) ; K.grp('cut'); cutlass(0); K.grp('split'); sword(gap=.75)
    for n in ('carry', 'ready'): K.grp(n); M.draw_body(D[n]['W'], D['size']); sword(D[n]['W']['RightHand'])
    P = dict(tip=(0, 0, -5.2), guard=(0, 0, -.8), blade=(0, .3, -3), wideT=(0, .54, -4.1), wideB=(0, -.54, -4.1), end=(0, 0, 2.1), o=(0, 0, 0), lh=(0, 0, 1.02), gT=(0, 1.36, -1.1), gB=(0, -1.36, -1.1), ball=(0, 1.2, -1.1), pom=(0, -.2, 1.85), ctip=(0, 0, -3.5), cend=(0, 0, .45),
             tL=(-.33, 0, 0), tR=(.33, 0, 0), sBlade=(0, -.3, -4.5), sGuard=(0, -1.2, -1.85), sGrip=(0, -.15, .4), sPom=(0, -.3, 2.6), g0=(0, 0, 0), top=(0, 5.45, 0))
    for n in ('carry', 'ready'): P[n + 'Tip'] = D[n]['tip']; P[n + 'R'] = [q[3] for q in D[n]['W']['RightHand']]; P[n + 'L'] = [q[3] for q in D[n]['W']['LeftHand']]
    K.studio(P); c = -1.55
    K.run(dict(side=(['sword'], (40, 0, c), (0, 0, c), (1680, 680), 8.2), flat=(['flat'], (40, 0, c), (0, 0, c), (1680, 200), 8.2), cut=(['cut'], (40, 0, c), (0, 0, c), (1680, 230), 8.2),
               front=(['sword'], (0, 0, -40), (0, 0, 0), (620, 700), 3.6), persp=(['sword'], (7.5, 5.2, -7.2), (0, -.1, -1.7), (1000, 720), None, 50), split=(['split'], (40, 0, -2), (0, 0, -2), (1600, 520), 11.4),
               carryS=(['carry'], (40, 4.2, 0), (0, 4.2, .5), (700, 800), 9.4), carryB=(['carry'], (2.5, 9.5, 15), (.3, 3.7, -2), (700, 800), None, 62), readyS=(['ready'], (30, 9, -26), (0, 3.2, -1.6), (800, 700), 9)))

def sheet(folder, dst, info):
    sys.argv = ['', folder, dst]; from sketch_sheet import Sheet, INK, RED, MUTE, SM, T as F, H2
    s = Sheet(2600, 2560, "Sketsa 1 · Captain's Greatsword", 'Pedang besar dua tangan milik kapten kapal. Semua tampak dari satu bentuk berskala; boneka = pemain R15 setinggi ±5 stud.')
    def vdim(x, a, b, t, right=True):
        s.d.line([(x, a), (x, b)], fill=MUTE, width=2); [s.d.line([(x - 10, y), (x + 10, y)], fill=MUTE, width=2) for y in (a, b)]; s.d.text((x + (14 if right else -14), (a + b) / 2), t, MUTE, SM, anchor='lm' if right else 'rm')
    o = s.pic('side', 40, 200, 1680); X = lambda k: s.pt(k, o)[0]; Y = lambda k: s.pt(k, o)[1]
    s.cap(60, 170, 'Samping'); s.dim(X('end'), X('tip'), 'panjang total 7,3 stud', 880); s.dim(X('guard'), X('tip'), 'bilah 4,4', 828); s.dim(X('end'), X('guard'), 'gagang + pommel 2,9', 828)
    vdim(X('wideT') + 250, Y('wideT'), Y('wideB'), 'lebar\n1,08'); s.d.line([(X('wideT'), Y('wideT')), (X('wideT') + 250, Y('wideT'))], fill=(205, 190, 165), width=2); s.d.line([(X('wideB'), Y('wideB')), (X('wideB') + 250, Y('wideB'))], fill=(205, 190, 165), width=2)
    s.lab('o', X('o'), 340, 'Tangan kanan\n(titik asal, "Handle")', 'mm', o=o); s.lab('lh', X('lh') - 60, 700, 'Tangan kiri\n1,02 stud di belakang', 'mm', o=o); s.lab('ball', X('ball') + 130, 270, 'Pelindung tangan kuningan', 'lm', o=o); s.lab('blade', X('blade') + 40, 360, 'Bilah lurus, melebar ke ujung', 'lm', o=o); s.lab('pom', X('pom') + 0, 620, 'Pommel', 'mm', o=o)
    o = s.pic('flat', 40, 940, 1680); s.cap(60, 925, 'Atas'); s.d.text((X('tip') + 20, Y('tip')), 'tebal\n0,26', MUTE, SM, anchor='lm')
    o = s.pic('cut', 40, 1130, 1680); s.cap(60, 1120, 'Pembanding: Cutlass'); s.d.multiline_text((X('ctip') + 24, Y('ctip')), 'panjang 4,0 stud, skala gambar sama', MUTE, SM, anchor='lm')
    o = s.pic('front', 1860, 200, 620); s.cap(1800, 170, 'Depan (dari ujung bilah)'); vdim(2350, Y('gT'), Y('gB'), 'pelindung\n2,7 stud')
    s.pic('persp', 1700, 860, 870); s.cap(1800, 880, 'Perspektif')
    s.d.line([(60, 1390), (2540, 1390)], fill=(205, 190, 165), width=3)
    o = s.pic('split', 30, 1420, 1330); s.cap(60, 1410, 'Bagian terpisah')
    for k, t, dx in (('sPom', 'Pommel\nkuningan', 0), ('sGrip', 'Gagang\nkulit merah', 0), ('sGuard', 'Pelindung +\nmedali kompas', 0), ('sBlade', 'Bilah baja,\nmata lebih terang', 0)): s.lab(k, s.pt(k, o)[0] + dx, 1880, t, 'mm', o=o)
    s.cap(60, 1970, 'Yang membuatnya beda'); L = ['Bilah lurus dan makin lebar ke ujung; Cutlass tipis dan pendek (gambar = greybox).', 'Panjangnya hampir dua kali Cutlass, jadi siluetnya langsung terbaca di HP.', 'Merah marun + kuningan = tanda kapten. Tanpa sihir, tanpa cahaya.', 'Medali kompas ada di kedua sisi, jadi terlihat dari kiri dan kanan.', f"Saat dibawa, pedang bersandar di bahu: ujungnya {info['carry']} stud\ndi atas tanah, jadi tidak pernah menyapu lantai.", 'Gagang 2,2 stud, pas untuk dua tangan R15 tanpa bertumpuk.']
    y = 2030
    for i, t in enumerate(L): s.d.text((62, y), f'{i + 1}.', RED, F); s.d.multiline_text((102, y), t, INK, F, spacing=8); y += 50 + 38 * t.count('\n')
    s.cap(1400, 1410, 'Dibawa berjalan (satu tangan)'); o = s.pic('carryS', 1370, 1420, 560); g = s.pt('g0', o)[1]; s.d.line([(1390, g), (1920, g)], fill=MUTE, width=3)
    s.cap(1980, 1410, 'Dari kamera pemain'); s.pic('carryB', 1960, 1420, 560)
    o = s.pic('readyS', 1380, 2040, 560); s.cap(1990, 2150, 'Siap menebas', 'Kedua tangan menggenggam gagang.\nLengan kanan (biru tua) di dekat\npelindung, tangan kiri di belakangnya.')
    s.im.save(f'{dst}/CaptainsGreatsword_1_Shape.png')

if __name__ == '__main__':
    if 'bpy' in sys.modules: blender_pass()
    else:
        import captains_greatsword_moves as M
        ready = M.P(pelvis=(0, -.3, 0), hip=(-4, -20, 0), waist=(-4, -14, 0), rh=(.4, -.45, -1.5), blade=(-8, 38, 0), rf=(.8, 0, .7, 0, -40), lf=(-.7, 0, -.7, 0, 0))
        D = {n: M.solve(p)[0] for n, p in (('carry', M.carry), ('ready', ready))}; D['size'] = M.SIZE; print({n: (D[n]['miss'], D[n]['axis'], D[n]['tip'], D[n]['pierce']) for n in ('carry', 'ready')})
        with tempfile.TemporaryDirectory() as tmp:
            json.dump(D, open(f'{tmp}/poses.json', 'w')); M.run_blender(os.path.abspath(__file__), tmp); sheet(tmp, os.path.normpath(f'{HERE}/../sketches'), dict(carry=f"{D['carry']['tip'][1]:.1f}".replace('.', ',')))
