# Gambar layout polos (greybox) sebuah pulau dari Config/Plans, tanpa Studio: warna temanya, orang-orangan 5 stud, tanaman sederhana.
# Dari code/: python tools/plan_shot.py <Nama plan> <Id prefab> <folder keluar> [around] [top] [eye=views.json]
#   around = 8 arah dari geladak kapal (Island_SOP 2.3) · top = dari atas + miring · eye = {"nama": [[x,y,z], [x,y,z] sasaran]}
# Model jadi memakai assets/models/source/island_model.py; alat ini hanya untuk menilai denah sebelum disetujui user.
import json, math, os, re, subprocess, sys
HERE=os.path.dirname(os.path.abspath(__file__)); CONF=os.path.join(HERE,'../src/shared/Config')
BLENDER=r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
def tones(prefab):
    text=open(os.path.join(CONF,'IslandPlansConfig.luau'),encoding='utf8').read(); rgb=lambda s:{k:tuple(int(c) for c in v.split(',')) for k,v in re.findall(r'(\w+) = Color3\.fromRGB\(([\d, ]+)\)',s)}
    out=dict(Wall=(150,150,150)); out.update({k:tuple(int(c) for c in v.split(',')) for k,v in re.findall(r'tones\.(\w+) = Color3\.fromRGB\(([\d, ]+)\)',text)})
    named={k:rgb(v) for k,v in re.findall(r'local (\w+) = themed\(\{(.*?)\n\}\)',text,re.S)}
    m=re.search(r'\t\t'+prefab+r' = (?:themed\(\{(.*?)\}\)|([A-Z_]+)),',text[text.index('IslandTones = {'):],re.S)
    if m: out.update(rgb(m[1]) if m[1] else named[m[2]])
    return out
def main():
    name,prefab,out=sys.argv[1:4]; os.makedirs(out,exist_ok=True); sys.path.insert(0,os.path.join(HERE,'../assets/models/source')); import luau_config
    size=re.search(prefab+r'",\s*Size = Vector3\.new\((\d+), \d+, (\d+)\)',open(os.path.join(CONF,'WorldConfig.luau'),encoding='utf8').read())
    eye=next((json.load(open(a[4:],encoding='utf8')) for a in sys.argv if a.startswith('eye=')),{})
    data=dict(plan=luau_config.load(os.path.join(CONF,f'Plans/{name}Plan.luau')),tones=tones(prefab),size=[int(size[1]),int(size[2])],around='around' in sys.argv,top='top' in sys.argv,hollow=prefab+' = true' in re.search(r'Hollow = \{.*?\}',open(os.path.join(CONF,'IslandPlansConfig.luau'),encoding='utf8').read(),re.S)[0],eye=eye,out=out.replace('\\','/'),models=os.path.join(HERE,'../assets/models').replace('\\','/'))
    job=os.path.join(out,'job.json'); json.dump(data,open(job,'w'))
    r=subprocess.run([BLENDER,'--background','--factory-startup','--python-exit-code','1','--python',os.path.abspath(__file__),'--',job],capture_output=True,text=True)
    if r.returncode or 'Traceback' in r.stderr: sys.exit(r.stdout[-1500:]+r.stderr[-3000:])
    print(*[l for l in r.stdout.splitlines() if l.startswith('TANAMAN')])
    from PIL import Image, ImageDraw
    def sheet(names,file,cols):
        ims=[Image.open(f'{out}/{n}.png').convert('RGB') for n in names]; w,h=ims[0].size; q=Image.new('RGB',(w*cols,h*math.ceil(len(ims)/cols)))
        for i,(n,im) in enumerate(zip(names,ims)): ImageDraw.Draw(im).text((8,6),n,fill=(0,0,0)); q.paste(im,(w*(i%cols),h*(i//cols)))
        q.save(f'{out}/{file}.png')
    if data['around']: sheet([f'arah_{45*k:03d}' for k in range(8)],'around',2)
    if eye: sheet(list(eye),'eye',2)
def blender():
    import bpy
    from mathutils import Matrix, Vector
    J=json.load(open(sys.argv[sys.argv.index('--')+1])); P=J['plan']; sc=bpy.context.scene
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    to=lambda x,y,z: Vector((x,-z,y)); MAT={}
    def mat(key,rgb):
        if key not in MAT:
            m=bpy.data.materials.new(key); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*[(c/255)**2.2 for c in rgb],1); b.inputs['Roughness'].default_value=.95; MAT[key]=m
        return MAT[key]
    tone=lambda t: mat(t,J['tones'].get(t,(255,0,255)))
    SHAPE={None:([(-1,0,-1),(1,0,-1),(1,0,1),(-1,0,1),(-1,1,-1),(1,1,-1),(1,1,1),(-1,1,1)],[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]),
        'Ramp':([(-1,0,-1),(1,0,-1),(1,0,1),(-1,0,1),(1,1,1),(-1,1,1)],[(0,1,2,3),(0,5,4,1),(3,2,4,5),(1,4,2),(0,3,5)]),
        'Corner':([(-1,0,-1),(1,0,-1),(1,0,1),(-1,0,1),(1,1,-1)],[(0,1,2,3),(0,4,1),(1,4,2),(2,4,3),(3,4,0)])}
    def solid(size,pos,yaw,m,shape=None,pitch=0):
        V,F=SHAPE[shape]; a=math.radians(yaw or 0); pts=[]
        for u,v,w in V: lx,lz=u*size[0]/2,w*size[2]/2; ly=(v-.5)*size[1]; q=math.radians(pitch or 0); ly,lz=ly*math.cos(q)-lz*math.sin(q),ly*math.sin(q)+lz*math.cos(q); pts.append(to(pos[0]+lx*math.cos(a)+lz*math.sin(a),pos[1]+size[1]/2+ly,pos[2]-lx*math.sin(a)+lz*math.cos(a)))
        me=bpy.data.meshes.new('b'); me.from_pydata(pts,[],F); me.validate(); me.materials.append(m); o=bpy.data.objects.new('b',me); sc.collection.objects.link(o); return o
    if not J['hollow']: solid((J['size'][0],14,J['size'][1]),(0,-14,0),0,tone('Sand'))
    solid((4000,1,4000),(0,-5,0),0,mat('Sea',(92,168,190)))
    for b in P['Blocks']:
        if b['Name']=='Lake' and os.environ.get('DRY'): continue   # DRY=1: danau Floodgate Valley sudah surut
        t=b.get('Tone') or 'Wall'; s,p=b['Size'],b['Position']
        if t=='Grass' and s[1]>2 and not b.get('Shape'):   # sama dengan IslandLayout.addCap
            solid((s[0],s[1]-1.4,s[2]),p,b.get('Yaw'),tone('Rock')); solid((s[0]+1.1,1.4,s[2]+1.1),(p[0],p[1]+s[1]-1.4,p[2]),b.get('Yaw'),tone('Grass'))
        else: solid(s,p,b.get('Yaw'),tone(t),b.get('Shape'),b.get('Pitch'))
    def ball(m,size,pos,yaw=0):
        if m.name not in ball.kit: bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); o=bpy.context.object; me=o.data; me.materials.append(m); bpy.data.objects.remove(o); ball.kit[m.name]=me
        o=bpy.data.objects.new('p',ball.kit[m.name]); o.matrix_world=Matrix.Translation(to(*pos))@Matrix.Rotation(math.radians(yaw),4,'Z')@Matrix.Diagonal((size[0],size[2],size[1],1)); sc.collection.objects.link(o)
    ball.kit={}; L=J['tones']['Leaves']; leaf=[mat(f'leaf{i}',[c*k for c in L]) for i,k in enumerate((1,.86,.74))]
    TREE=dict(GorgeCanopy=(24,10,4.4),GorgeSpire=(34,5.5,8),GorgeVine=(15,8,3.6),PineTall=(34,5,13),PineTwin=(28,6,10),PineYoung=(15,4,6),BirchTall=(26,6,8),BirchClump=(20,7,6),BirchOak=(17,9,5))
    REAL={}   # tanaman asli bila .blend-nya ada; selain itu bola-bola sederhana
    for blend,pat in (('GorgeForest',r'Gorge'),('MistForest',r'Mist'),('PineForest',r'Pine'),('BirchMeadow',r'Birch')):
        f=f"{J['models']}/{blend}.blend"
        if not os.path.exists(f) or not any(re.match(pat,d['Name']) for d in P['Decor']): continue
        used={d['Name'] for d in P['Decor']}
        with bpy.data.libraries.load(f) as (a,b): b.objects=[n for n in a.objects if n.split('_')[0] in used]
        for o in b.objects: REAL.setdefault(o.name.split('_')[0],[]).append(o)
    print('TANAMAN ASLI',{k:[o.name for o in v] for k,v in REAL.items()})
    for i,d in enumerate(P['Decor']):
        x,y,z=d['Position']; s=d.get('Scale',1); yaw=d.get('Yaw',0)
        if d['Name'] in REAL:
            for o in REAL[d['Name']]: c=bpy.data.objects.new('t',o.data); sc.collection.objects.link(c); c.matrix_world=Matrix.Translation(to(x,y,z))@Matrix.Rotation(math.radians(yaw),4,'Z')@Matrix.Scale(s,4)@o.matrix_world
        elif d['Name'] in TREE: h,r,v=TREE[d['Name']]; a=math.radians(yaw); ball(leaf[i%3],(r*s,v*s,r*.9*s),(x,y+h*s,z),yaw); ball(leaf[(i+1)%3],(r*.62*s,v*.8*s,r*.6*s),(x+r*.45*s*math.cos(a),y+(h+v*.6)*s,z+r*.45*s*math.sin(a)),yaw)
        else: ball(leaf[i%3],(1.9*s,1.5*s,1.8*s),(x,y+.9*s,z),yaw)
    COLOR=dict(Enemy=(230,60,50),Guard=(60,200,90),Tool=(60,120,255),Container=(130,80,40),Mark=(255,220,40),FogSpawn=(235,235,245),Places=(200,60,230))
    for g,c in COLOR.items():
        for k,v in P.get(g,{}).items():
            x,y,z=v['Position']; m=mat('mark'+g,c)
            if g in ('Enemy','Guard'): solid((2,5,1.2),(x,y,z),0,m)
            elif g=='Container': solid((3,3.4,3),(x,y,z),20,m)
            elif k=='Beacon': solid((7,1.4,7),(x,y,z),0,mat('Stone',(120,125,130))); solid((4,22,4),(x,y,z),45,mat('Beacon',(90,220,230)))
            elif k!='Arrival': solid((.8,6,.8) if J['eye'] or J['around'] else (3,6,3),(x,y,z),0,m)
    sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN')); sun.data.energy=3.4; sun.data.angle=.03; sun.data.color=(1,.95,.86); sun.rotation_euler=(math.radians(42),0,math.radians(35)); sc.collection.objects.link(sun)
    sc.world=bpy.data.worlds.new('w'); bg=sc.world.node_tree.nodes.get('Background') if sc.world.node_tree else None
    if bg: bg.inputs[0].default_value=(.45,.66,.9,1); bg.inputs[1].default_value=.75
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); cam.data.clip_end=5000; sc.collection.objects.link(cam); sc.camera=cam
    sc.render.engine='BLENDER_EEVEE'; sc.eevee.taa_render_samples=12; sc.view_settings.view_transform='Standard'
    def shot(name,a,b,fov=70,w=960,h=540,ortho=None):
        a,b=to(*a),to(*b); cam.location=a; cam.rotation_euler=(b-a).to_track_quat('-Z','Y').to_euler(); cam.data.type='ORTHO' if ortho else 'PERSP'; cam.data.angle=math.radians(fov)
        if ortho: cam.data.ortho_scale=ortho; cam.rotation_euler=(0,0,0)
        sc.render.resolution_x,sc.render.resolution_y=w,h; sc.render.filepath=f"{J['out']}/{name}.png"; bpy.ops.render.render(write_still=True)
    W,Z=J['size']
    if J['around']:   # 0 = -Z, 90 = +X; kamera 12 stud di atas tanah, 55 stud dari tepi
        for k in range(8):
            a=math.radians(45*k); dx,dz=math.sin(a),-math.cos(a); r=min(W/2/max(abs(dx),1e-6),Z/2/max(abs(dz),1e-6))+70; shot(f'arah_{45*k:03d}',(dx*r,12,dz*r),(0,14,0),75)
    if J['top']: k=max(1,W/560); shot('atas',(0,400*k,0),(0,0,0),w=1500,h=1300,ortho=W+60); shot('miring',(-300*k,210*k,250*k),(5,0,8),50,1500,900); shot('miring2',(300*k,210*k,-250*k),(5,0,8),50,1500,900)
    for n,(a,b) in J['eye'].items(): shot(n,a,b)
if 'bpy' in sys.modules or '--background' in sys.argv: blender()
elif __name__=='__main__': main()
