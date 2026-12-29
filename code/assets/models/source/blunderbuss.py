# Model Blunderbuss (senapan corong bajak laut dua tangan, 5,2 stud; revisi 2026-12-30).  python blunderbuss.py
# -> ../Blunderbuss.blend + .glb, ../textures_tools/Blunderbuss_*.png, ../previews/Blunderbuss.png, ../../ui/tools/Blunderbuss.png
# SUMBU = ruang Handle Roblox: asal = pusat genggaman tangan kanan, moncong ke -Z, atas +Y, kunci batu api di sisi kanan (+X).
import math, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); MODELS = os.path.normpath(f'{HERE}/..'); NAME = 'Blunderbuss'
AXIS = .34; TIP = -3.94; MUZZLE = (0, AXIS, TIP); BUTT = 1.28; NOSE = -2.05
# kayu: (z, atas, bawah, setengah lebar)
STOCK = [(1.28, .02, -.58, .125), (1.1, .045, -.53, .13), (.85, .08, -.42, .127), (.58, .12, -.30, .12), (.33, .15, -.205, .112), (.1, .165, -.15, .11), (-.1, .18, -.14, .122), (-.26, .23, -.135, .148),
         (-.42, .30, -.13, .163), (-.7, .33, -.115, .167), (-1.0, .33, -.09, .165), (-1.35, .325, -.045, .156), (-1.7, .32, .0, .146), (NOSE, .315, .045, .138)]
# laras: (z, jari-jari). Bersegi delapan sampai OCT, lalu bulat; corongnya baru melebar di sepertiga ujung (2,1x laras)
BARREL = [(-.5, .135), (-.53, .158), (-1.12, .148), (-1.14, .166), (-1.2, .166), (-1.22, .142), (-1.8, .132), (-2.4, .126), (-2.43, .142), (-2.49, .142), (-2.52, .126), (-2.9, .128), (-3.2, .137), (-3.45, .156), (-3.65, .187), (-3.8, .225), (-3.86, .252), (-3.91, .264), (TIP, .254)]; OCT = -1.13
MOUTH = [(TIP, .222), (-3.86, .205), (-3.72, .165), (-3.5, .125), (-3.3, .105)]   # dinding dalam corong; lubangnya ditutup gelap di -3,3

def in_blender(tmp):
    sys.path.insert(0, HERE); import bpy; from mathutils import Matrix; import gun_kit as G
    from gun_kit import B, loft, oval, curve, turned, plate, smooth, ribbon, screw, material, made, sc
    ns = {}; exec(compile(open(f'{HERE}/zfight.py', encoding='utf8').read(), 'zfight.py', 'exec'), ns)
    material('bronze', (88, 73, 53), (107, 89, 64), .64, 1, (3, 1.2, 3), .45, .08)   # laras perunggu tua yang kusam
    material('brass', (100, 78, 46), (134, 106, 64), .42, 1, (4, 3, 4), .75, .10); material('dark', (30, 28, 27), (44, 41, 39), .8, 0, (5, 5, 5), .3, .3)
    S = lambda z, g=0: oval(z, *curve(STOCK, z), grow=g)
    # kayu: popor, pinggang, kayu depan
    loft([S(z) for z in (1.28, 1.15, 1.0, .85, .7, .55, .4, .25, .1, -.05, -.18, -.3, -.42, -.58, -.85, -1.2, -1.6, NOSE)], 'wood', sharp=60)
    # laras + corong; bagian dalamnya gelap supaya tidak pernah tembus pandang dari depan
    turned(BARREL + [MOUTH[0]], 'bronze', 28, y=AXIS, oct_to=OCT, caps=(True, False), sharp=30); turned(MOUTH, 'dark', 28, y=AXIS, caps=(False, True))
    ribbon([(-.505, AXIS + .125, .05, .045), (-.44, .36, .05, .03), (-.32, .275, .044, .02), (-.18, .222, .034, .016), (-.07, .188, .018, .012)], 'steel')   # ekor pangkal laras
    loft([[(x, y, z) for x, y in ((-.02, AXIS + .11), (-.014, AXIS + .175), (.014, AXIS + .175), (.02, AXIS + .11))] for z in (-2.445, -2.475)], 'bronze')   # pisir kecil di gelang
    # kuningan: pelat popor, tutup ujung kayu, gelang tongkat pengisi, pelindung pelatuk, pelat kiri
    loft([S(1.265, .010), S(1.28, .014), [(x, y, 1.305) for x, y, _ in S(1.28, .006)], [(x, y, 1.312) for x, y, _ in S(1.28, -.04)]], 'brass')
    ribbon([(1.275, .034, .042, .015), (1.12, .055, .038, .015), (1.0, .072, .026, .014), (.94, .079, .01, .01)], 'brass')
    loft([S(NOSE + .11, .011), S(NOSE, .013), [(x, y, NOSE - .04) for x, y, _ in S(NOSE, 0)], [(x, y, NOSE - .047) for x, y, _ in S(NOSE, -.025)]], 'brass')
    turned([(NOSE, .032), (-2.78, .028), (-2.79, .04), (-2.87, .043), (-2.9, .03)], 'wood', 10, y=.155); turned([(-2.40, .047), (-2.415, .054), (-2.505, .054), (-2.52, .047)], 'brass', 12, y=.157)
    guard = smooth([(.12, -.152), (-.02, -.152), (-.11, -.185), (-.18, -.29), (-.30, -.345), (-.47, -.345), (-.59, -.275), (-.65, -.165), (-.75, -.12), (-.92, -.094)], 2, False); ribbon([(z, y, .05 if -.67 < z < -.10 else .04, .014) for z, y in guard], 'brass')
    plate(smooth([(-.38, .10), (-.47, .16), (-.62, .135), (-.77, .16), (-.90, .10), (-.77, .06), (-.62, .085), (-.47, .055)], 3), -.145, -.182, 'brass', .008)
    for z in (-.46, -.78): screw(z, .108, -.17, -.196, .022)
    ribbon([(-.36, -.115, .018, .018), (-.38, -.18, .018, .018), (-.36, -.245, .02, .014), (-.315, -.30, .021, .011)], 'steel')   # pelatuk jari
    # kunci batu api: bentuk sekeluarga dengan Flintlock, sedikit dikecilkan
    a = len(made); plate(smooth([(-.2, .1), (-.28, .185), (-.44, .215), (-.7, .225), (-.95, .215), (-1.03, .13), (-.95, .045), (-.7, .02), (-.44, .015), (-.28, .04)], 3), .10, .215, 'steel', .014)
    loft([[(.235 + .062 * w * math.cos(2 * math.pi * i / 12), .2 + h, -.71 + .085 * w * math.sin(2 * math.pi * i / 12)) for i in range(12)] for h, w in ((-.045, .55), (0, .95), (.04, 1.05), (.05, .95))], 'brass')
    plate([(-.67, .265), (-.80, .262), (-.845, .285), (-.835, .36), (-.80, .46), (-.785, .535), (-.76, .54), (-.765, .46), (-.79, .37), (-.795, .305), (-.67, .295)], .19, .29, 'steel', .008)
    ribbon([(-.99, .13, .025, .014), (-.92, .19, .025, .014), (-.86, .235, .025, .014), (-.82, .25, .025, .014)], 'steel', x=.238)
    for q, r in ((-.3, .11), (-.93, .12)): screw(q, r, .2, .234, .03)
    def shrink(objs):
        for o in objs:
            for v in o.data.vertices: x, y, z = v.co.x, v.co.z, -v.co.y; v.co = B(((x - .215) * .92 + .19, (y - .12) * .9 + .125, (z + .62) * .9 - .62))
    shrink(made[a:]); body = list(made); made.clear()
    plate(smooth([(-.50, .085), (-.42, .075), (-.385, .13), (-.40, .2), (-.35, .27), (-.335, .35), (-.37, .43), (-.43, .47), (-.44, .52), (-.40, .60), (-.445, .60), (-.49, .53), (-.60, .515), (-.61, .47), (-.49, .45), (-.44, .41), (-.415, .35), (-.43, .29), (-.49, .22), (-.525, .15)], 2), .222, .292, 'steel', .012)
    screw(-.455, .135, .285, .318, .036); plate([(-.47, .505), (-.60, .5), (-.615, .535), (-.6, .565), (-.47, .565)], .215, .3, 'steel', .01); plate([(-.5, .478), (-.645, .482), (-.665, .492), (-.645, .506), (-.5, .51)], .225, .289, 'dark', .003)
    loft([[(.257 + r * math.cos(2 * math.pi * i / 8), y, -.545 + r * math.sin(2 * math.pi * i / 8)) for i in range(8)] for y, r in ((.55, .022), (.6, .022), (.605, .038), (.635, .038), (.64, .025))], 'steel')
    shrink(made); hammer = list(made); ns['zcheck'](body + hammer, gap=.015)
    P = [G.join(body, 'BlunderbussBody'), G.join(hammer, 'BlunderbussHammer')]; G.finish(P, NAME)
    # gambar cek + ikon
    sc.render.film_transparent = True; sc.cycles.samples = 40; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'; W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; bg = W.node_tree.nodes['Background']; bg.inputs[0].default_value = (.62, .74, .9, 1); bg.inputs[1].default_value = .9
    for e, r, col in ((3.6, (.7, .35, .5), (1, .94, .84)), (1.6, (1.1, -.4, 2.9), (.8, .88, 1))): l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = col; l.angle = .15; q = bpy.data.objects.new('s', l); q.rotation_euler = r; sc.collection.objects.link(q)
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
    def shot(n, pos, tgt, size, ortho=None, lens=50, roll=0):
        a, t = B(pos), B(tgt); cam.location = a; cam.rotation_euler = ((t - a).to_track_quat('-Z', 'Y').to_matrix() @ Matrix.Rotation(roll, 3, 'Z')).to_euler(); cam.data.type = 'ORTHO' if ortho else 'PERSP'; cam.data.lens = lens
        if ortho: cam.data.ortho_scale = ortho
        sc.render.resolution_x, sc.render.resolution_y = size; sc.render.filepath = f'{tmp}/{n}.png'; bpy.ops.render.render(write_still=True)
    c = (0, .05, -1.32); shot('right', (20, .05, -1.32), c, (1500, 440), 5.5); shot('left', (-20, .05, -1.32), c, (1500, 440), 5.5); shot('lock', (2.5, 1.5, -1.7), (.1, .12, -.55), (750, 540), None, 62); shot('hero', (3.2, 1.7, -6.3), (0, .05, -1.7), (750, 540), None, 60); shot('mouth', (.5, .75, -7.2), (0, .3, -3.4), (750, 540), None, 90); shot('icon', (12, 5, -7.5), (0, 0, -1.32), (512, 512), 4.7, roll=math.radians(-38))

def compose(tmp):
    from PIL import Image
    S = Image.new('RGB', (1500, 1960), (206, 211, 214)); I = lambda n: Image.open(f'{tmp}/{n}.png').convert('RGBA')
    for n, p in (('right', (0, 0)), ('left', (0, 430)), ('lock', (0, 880)), ('hero', (750, 880)), ('mouth', (0, 1420))): im = I(n); S.paste(im, p, im)
    a = I('icon'); a = a.crop(a.getbbox()); s = max(a.size) + 12; q = Image.new('RGBA', (s, s)); q.paste(a, ((s - a.width) // 2, (s - a.height) // 2)); q.resize((256, 256), Image.LANCZOS).save(f'{MODELS}/../ui/tools/{NAME}.png'); S.paste(a, (900, 1480), a); S.save(f'{MODELS}/previews/{NAME}.png')
if __name__ == '__main__':
    if '--background' in sys.argv: in_blender(sys.argv[-1])
    else:
        with tempfile.TemporaryDirectory() as tmp:
            r = subprocess.run([r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe', '--background', '--python-exit-code', '1', '--python', os.path.abspath(__file__), '--', tmp], capture_output=True, text=True, errors='replace')
            print('\n'.join(l for l in r.stdout.splitlines() if l.startswith(('MESH', 'ZFIGHT', '   ', 'GAGAL')))[:3000]); r.returncode and sys.exit(r.stdout[-1200:] + r.stderr[-2500:]); compose(tmp)
