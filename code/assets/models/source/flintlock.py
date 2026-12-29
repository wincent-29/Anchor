# Model Flintlock (pistol bajak laut satu tangan, 2,2 stud).  python flintlock.py
# -> ../Flintlock.blend + .glb, ../textures_tools/Flintlock_*.png, ../previews/Flintlock.png, ../../ui/tools/Flintlock.png
# SUMBU = ruang Handle Roblox: asal = pusat genggaman tangan kanan, moncong ke -Z, atas +Y, kunci batu api di sisi kanan (+X).
import math, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); MODELS = os.path.normpath(f'{HERE}/..'); NAME = 'Flintlock'
AXIS = .37; TIP = -1.74; MUZZLE = (0, AXIS, TIP)
# kayu, dari ujung laras ke pantat gagang: (z, y, miring derajat, setengah tinggi, setengah lebar)
STOCK = [(-1.30, .288, 0, .068, .104), (-1.05, .275, 0, .082, .112), (-.80, .255, 0, .108, .122), (-.55, .235, 0, .130, .130), (-.34, .215, 5, .142, .128), (-.16, .160, 20, .136, .118), (.0, .085, 33, .124, .108),
         (.14, -.025, 45, .116, .102), (.25, -.150, 54, .114, .100), (.335, -.280, 60, .122, .106), (.39, -.385, 63, .138, .118)]
BARREL = [(-.36, .10), (-.38, .125), (-.86, .118), (-.88, .131), (-.92, .131), (-.94, .110), (-1.60, .092), (-1.62, .106), (-1.67, .112), (-1.72, .110), (TIP, .100)]; BORE = [(TIP, .068), (-1.70, .064), (-1.5, .062)]

def in_blender(tmp):
    sys.path.insert(0, HERE); import bpy; from mathutils import Matrix; import gun_kit as G
    from gun_kit import B, loft, turned, plate, smooth, ribbon, screw, material, made, sc
    ns = {}; exec(compile(open(f'{HERE}/zfight.py', encoding='utf8').read(), 'zfight.py', 'exec'), ns)
    material('wood', (74, 46, 30), (112, 73, 46), .56, 0, (12, .9, 12), .45, .35); material('steel', (76, 76, 77), (92, 92, 92), .46, 1, (4, 3, 4), .7, .08)
    material('brass', (100, 78, 46), (134, 106, 64), .42, 1, (4, 3, 4), .75, .10); material('dark', (30, 28, 27), (44, 41, 39), .8, 0, (5, 5, 5), .3, .3)
    def ring(z, y, tilt, h, w, grow=0, n=14, e=2.5):   # penampang tegak lurus garis tengah gagang
        f = lambda v: math.copysign(abs(v) ** (2 / e), v); c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)); o = []
        for i in range(n): a = 2 * math.pi * (i + .5) / n; u = (h + grow) * f(math.sin(a)); o.append(((w + grow) * f(math.cos(a)), y + u * c, z + u * s))
        return o
    fine = smooth(STOCK, 3, False); loft([ring(*p) for p in fine], 'wood', sharp=60)
    turned(BARREL + [(TIP, .068)], 'steel', 24, y=AXIS, oct_to=-.87, caps=(True, False), sharp=30); turned(BORE, 'dark', 24, y=AXIS, caps=(False, True))
    ribbon([(-.375, .425, .05, .045), (-.33, .378, .048, .03), (-.25, .334, .042, .02), (-.15, .283, .034, .016), (-.05, .222, .018, .012)], 'steel')   # ekor pangkal laras
    # pantat kuningan menggembung, tutup ujung kayu, tongkat pengisi, pelindung pelatuk, pelat kiri
    z, y, t, h, w = STOCK[-1]; d = (math.sin(math.radians(90 - t)), -math.sin(math.radians(t))); at = lambda s, g: ring(z + d[0] * s, y + d[1] * s, t, h, w, g)
    loft([at(-.05, .010), at(-.03, .022), at(.02, .034), at(.055, .022), at(.085, -.02), at(.10, -.07)], 'brass', sharp=50)
    f = STOCK[0]; loft([ring(-1.22, .284, 0, .072, .1065, .010), ring(-1.30, f[1], 0, f[3], f[4], .012), ring(-1.33, f[1], 0, f[3], f[4], .002), ring(-1.337, f[1], 0, f[3], f[4], -.02)], 'brass')
    turned([(-1.30, .028), (-1.60, .025), (-1.61, .036), (-1.67, .038), (-1.69, .026)], 'wood', 10, y=.228); turned([(-1.46, .042), (-1.475, .048), (-1.54, .048), (-1.555, .042)], 'brass', 12, y=.23)
    guard = smooth([(-.16, .02), (-.24, -.02), (-.30, -.105), (-.40, -.155), (-.53, -.15), (-.62, -.09), (-.67, .03), (-.75, .115), (-.88, .150)], 2, False); ribbon([(a, b, .045, .013) for a, b in guard], 'brass')
    plate(smooth([(-.44, .24), (-.52, .30), (-.64, .275), (-.76, .30), (-.88, .24), (-.76, .21), (-.64, .235), (-.52, .20)], 3), -.10, -.152, 'brass', .008)
    for q in (-.52, -.79): screw(q, .25, -.14, -.166, .02)
    ribbon([(-.40, .09, .016, .016), (-.415, .03, .016, .016), (-.40, -.03, .018, .013), (-.36, -.08, .019, .01)], 'steel')
    # kunci batu api: bentuk Blunderbuss, dikecilkan
    a = len(made); plate(smooth([(-.2, .1), (-.28, .185), (-.44, .215), (-.7, .225), (-.95, .215), (-1.03, .13), (-.95, .045), (-.7, .02), (-.44, .015), (-.28, .04)], 3), .10, .215, 'steel', .014)
    loft([[(.235 + .062 * w * math.cos(2 * math.pi * i / 12), .2 + h, -.71 + .085 * w * math.sin(2 * math.pi * i / 12)) for i in range(12)] for h, w in ((-.045, .55), (0, .95), (.04, 1.05), (.05, .95))], 'brass')
    plate([(-.67, .265), (-.80, .262), (-.845, .285), (-.835, .36), (-.80, .46), (-.785, .535), (-.76, .54), (-.765, .46), (-.79, .37), (-.795, .305), (-.67, .295)], .19, .29, 'steel', .008)
    ribbon([(-.99, .13, .025, .014), (-.92, .19, .025, .014), (-.86, .235, .025, .014), (-.82, .25, .025, .014)], 'steel', x=.238)
    for q, r in ((-.3, .11), (-.93, .12)): screw(q, r, .2, .234, .03)
    def shrink(objs):
        for o in objs:
            for v in o.data.vertices: x, y, z = v.co.x, v.co.z, -v.co.y; v.co = B(((x - .215) * .85 + .165, (y - .12) * .74 + .245, (z + .62) * .74 - .66))
    shrink(made[a:]); body = list(made); made.clear()
    plate(smooth([(-.50, .085), (-.42, .075), (-.385, .13), (-.40, .2), (-.35, .27), (-.335, .35), (-.37, .43), (-.43, .47), (-.44, .52), (-.40, .60), (-.445, .60), (-.49, .53), (-.60, .515), (-.61, .47), (-.49, .45), (-.44, .41), (-.415, .35), (-.43, .29), (-.49, .22), (-.525, .15)], 2), .222, .292, 'steel', .012)
    screw(-.455, .135, .285, .318, .036); plate([(-.47, .505), (-.60, .5), (-.615, .535), (-.6, .565), (-.47, .565)], .215, .3, 'steel', .01); plate([(-.5, .478), (-.645, .482), (-.665, .492), (-.645, .506), (-.5, .51)], .225, .289, 'dark', .003)
    loft([[(.257 + r * math.cos(2 * math.pi * i / 8), y, -.545 + r * math.sin(2 * math.pi * i / 8)) for i in range(8)] for y, r in ((.55, .022), (.6, .022), (.605, .038), (.635, .038), (.64, .025))], 'steel')
    shrink(made); hammer = list(made); ns['zcheck'](body + hammer, gap=.015)
    P = [G.join(body, 'FlintlockBody'), G.join(hammer, 'FlintlockHammer')]; G.finish(P, NAME)
    # gambar cek + ikon
    sc.render.film_transparent = True; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'; W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; bg = W.node_tree.nodes['Background']; bg.inputs[0].default_value = (.62, .74, .9, 1); bg.inputs[1].default_value = .9
    for e, r, col in ((3.6, (.7, .35, .5), (1, .94, .84)), (1.6, (1.1, -.4, 2.9), (.8, .88, 1))): l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = col; l.angle = .15; q = bpy.data.objects.new('s', l); q.rotation_euler = r; sc.collection.objects.link(q)
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
    def shot(n, pos, tgt, size, ortho=None, lens=50, roll=0):
        a, t = B(pos), B(tgt); cam.location = a; cam.rotation_euler = ((t - a).to_track_quat('-Z', 'Y').to_matrix() @ Matrix.Rotation(roll, 3, 'Z')).to_euler(); cam.data.type = 'ORTHO' if ortho else 'PERSP'; cam.data.lens = lens
        if ortho: cam.data.ortho_scale = ortho
        sc.render.resolution_x, sc.render.resolution_y = size; sc.render.filepath = f'{tmp}/{n}.png'; bpy.ops.render.render(write_still=True)
    c = (0, .08, -.65); shot('right', (20, .08, -.65), c, (1300, 620), 2.5); shot('left', (-20, .08, -.65), c, (1300, 620), 2.5); shot('lock', (1.9, 1.2, -1.3), (.05, .25, -.6), (650, 520), None, 62); shot('hero', (1.9, 1.1, -3.4), (0, .1, -.7), (650, 520), None, 58); shot('icon', (12, 5, -7.5), c, (512, 512), 2.6, roll=math.radians(-38))

def compose(tmp):
    from PIL import Image
    S = Image.new('RGB', (1300, 1760), (206, 211, 214)); I = lambda n: Image.open(f'{tmp}/{n}.png').convert('RGBA')
    for n, p in (('right', (0, 0)), ('left', (0, 610)), ('lock', (0, 1230)), ('hero', (650, 1230))): im = I(n); S.paste(im, p, im)
    S.save(f'{MODELS}/previews/{NAME}.png'); a = I('icon'); a = a.crop(a.getbbox()); s = max(a.size) + 12; q = Image.new('RGBA', (s, s)); q.paste(a, ((s - a.width) // 2, (s - a.height) // 2)); q.resize((256, 256), Image.LANCZOS).save(f'{MODELS}/../ui/tools/{NAME}.png')
if __name__ == '__main__':
    if '--background' in sys.argv: in_blender(sys.argv[-1])
    else:
        with tempfile.TemporaryDirectory() as tmp:
            r = subprocess.run([r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe', '--background', '--python-exit-code', '1', '--python', os.path.abspath(__file__), '--', tmp], capture_output=True, text=True, errors='replace')
            print('\n'.join(l for l in r.stdout.splitlines() if l.startswith(('MESH', 'ZFIGHT', '   ', 'GAGAL')))[:3000]); r.returncode and sys.exit(r.stdout[-1200:] + r.stderr[-2500:]); compose(tmp)
