# Bentuk khas Amber Meadow (dibaca island_model.py): tema Birch Meadow musim gugur & batu kepiting yang dipahat jadi satu massa.
# Tekstur AmberGrass_Color (512, berulang mulus, dari Grass_Color; Normal & Roughness tetap milik Grass) dibuat dengan:
#   python island_extra_AmberMeadow.py, dari folder berisi tex2/.
try:import bpy
except ImportError:
    import numpy as np
    from PIL import Image
    g=np.array(Image.open('tex2/Grass_Color.png').convert('RGB').resize((512,512),Image.LANCZOS))/255.;l=g@[.3,.59,.11];l=(l-l.mean())/l.std()
    R=np.random.default_rng(3);f=np.fft.fftfreq(512);b=np.fft.ifft2(np.fft.fft2(R.standard_normal((512,512)))*np.exp(-2*np.pi**2*30**2*(f[:,None]**2+f[None]**2))).real;b=np.clip((b-b.mean())/b.std(),-1.5,1.5)[...,None]
    t=np.clip(l,-2.4,2.4)[...,None];C=np.array([.71,.58,.27])*(1+.07*t+.010*b)+np.array([.004,.001,-.004])*b+np.array([.008,.006,.012])*t
    Image.fromarray(np.uint8(np.clip(C,0,1)*255+.5)).save('tex2/AmberGrass_Color.png');raise SystemExit
THEMES[ID]=dict(Rock='Rock',tint=dict(Rock=(.93,.93,.94),RockDark=(.70,.68,.68),Grass=(1,1,1),Sand=(.96,.95,.95)))
i_=bpy.data.images.load(f'{TX}AmberGrass_Color.png');i_.colorspace_settings.name='sRGB'
for n_ in MATS['Grass'].node_tree.nodes:
    if n_.type=='TEX_IMAGE' and n_.image.colorspace_settings.name=='sRGB':n_.image=i_
DECOR_LIBS['BirchMeadow']=['Birch%s_Birch%s'%(n,g) for n in('Tall','Clump','Oak','Grass','Flower','Shrub') for g in('Bark','Leaf')]
# ---------- batu kepiting ----------
# Koordinat setempat: depan = -Z, y 0 = lantai bahu. Bagian-bagiannya bongkah cembung, lalu dilebur jadi satu batu
# (remesh), dipecah derau, dan disederhanakan. Setinggi pemain menempel pada balok Peak; bentuk besarnya di atas kepala.
CRAB=[];CRAB_BVH=[]
def crab_parts():
    r=random.Random(5);H=[]
    def hull(P):H.append(P)
    def ring(c,rx,ry,rz,n=9,j=.07):   # elipsoid kasar
        c=V(c);P=[]
        for v,a in((-.92,.38),(-.45,.89),(.1,1),(.6,.80),(.94,.34)):
            o=r.uniform(0,1)
            for i in range(n):t=2*math.pi*(i+o)/n;q=1+r.uniform(-j,j);P.append(c+V((math.cos(t)*rx*a*q,v*ry,math.sin(t)*rz*a*q)))
        return P
    def cap(a,b,w0,w1,n=6,flat=1):   # ruas anggota badan
        a,b=V(a),V(b);d=(b-a).normalized();s=d.cross(V((0,0,1)) if abs(d.z)<.8 else V((0,1,0))).normalized();u=s.cross(d);P=[]
        for c,w,e in((a-d*w0*.5,w0*.6,0),(a,w0,0),(b,w1,0),(b+d*w1*.5,w1*.55,0)):
            o=r.uniform(0,1)
            for i in range(n):t=2*math.pi*(i+o)/n;P.append(c+s*math.cos(t)*w*r.uniform(.94,1.06)+u*math.sin(t)*w*flat*r.uniform(.94,1.06))
        return P
    # perut & tempurung cembung lebar: bibirnya menjorok di atas perut, ujung depan-samping runcing
    hull([V((math.cos(t)*rx,y,math.sin(t)*rz)) for y,rx,rz in((-1.2,10.4,6.9),(4.6,9.9,6.5)) for t in[2*math.pi*(i+.3)/12 for i in range(12)]])
    P=[]
    for y,rx,rz,dz in((4.0,10.2,6.3,0),(5.6,12.0,7.3,0),(7.4,11.0,6.3,.2),(9.2,8.2,4.6,.4),(10.6,4.4,2.6,.6)):
        for i in range(14):
            t=2*math.pi*i/14;c,s=math.cos(t),math.sin(t);q=1+r.uniform(-.035,.035);P.append(V((math.copysign(abs(c)**.8,c)*rx*q,y+r.uniform(-.2,.2),math.copysign(abs(s)**.9,s)*rz*q+dz)))
    hull(P)
    for s in(-1,1):   # duri tempurung
        hull(cap((s*9.5,6.0,-2.6),(s*13.1,6.7,-3.6),1.5,.55))
    for x,h in((-3.1,12.7),(3.3,12.2)):   # mata bertangkai pendek
        hull(cap((x*.9,7.5,-3.9),(x,h-1.0,-4.9),1.9,1.35));hull(ring((x*1.03,h,-5.1),1.65,1.5,1.7,7))
    for s in(-1,1):
        hull([V((s*x,y,z)) for x,y,z in((8,-1.2,-3.6),(8,-1.2,6.8),(14.0,-1.2,-3.2),(13.9,-1.2,6.6),(8,7.0,-3),(8,7.0,6.0),(12.7,4.4,-2.4),(12.6,4.4,5.4))])   # batu di sela kaki
        for z0,z1,k in((-.9,-2.0,1.0),(2.1,2.3,1.06),(4.9,6.6,.95)):   # tiga kaki berlutut
            a=(s*7.5,5.2,z0);b=(s*12.3*k,8.0,(z0+z1)/2);c=(s*14.4,-1.3,z1);hull(cap(a,b,1.25,1.5));hull(cap(b,c,1.55,1.15))
    def claw(s,x,z,k,h,yaw,base):   # capit terangkat: kaki batu, lengan, telapak, dua jari melengkung yang terbelah
        R=rot(yaw);c=V((x,0,z));w=base
        hull([c+rot(-s*28)@V((math.copysign(abs(math.cos(t))**.75,math.cos(t))*w[0]*q,y,math.copysign(abs(math.sin(t))**.75,math.sin(t))*w[1]*q)) for y,q in((-1.2,1.05),(3,1.0),(7.5,.86),(9.6,.62)) for t in[2*math.pi*(i+.4)/10 for i in range(10)]])
        hull(cap((s*7.5,6.2,-4.6),(x,7.6,z),2.3,2.7*k))
        o=c+V((0,h,0));at=lambda u,v,d=0:o+R@V((s*u*k,v*k,d*k))
        hull(cap(c+V((0,6.4,0)),at(.2,-2.6),2.5*k+.5,2.7*k))
        hull([R@(p-o)+o for p in ring(o,5.3*k,4.6*k,3.3*k,10)])
        for P in(((2.8,1.8),(4.9,5.4),(4.7,9.0),(1.7,12.6)),((-2.9,2.0),(-4.6,4.9),(-4.1,7.6),(-1.5,10.0))):   # jari luar (panjang) & jari dalam
            W=(3.0,2.6,1.95,.5)
            for i in range(3):hull(cap(at(*P[i]),at(*P[i+1]),W[i]*k,W[i+1]*k,7,1.05))
    claw(1,11.6,-6.4,1.05,12.4,-20,(3.95,4.2));claw(-1,-11.4,-6.0,.76,11.0,22,(3.45,3.7))
    return H
def crab_build():
    b0=next(b for b in CRAB if b['Size'][0]==20);o=V(b0['Position']);o.y=next(b['Position'][1]+b['Size'][1] for b in BL if b.get('Label')=='Crab Shoulder');R=rot(b0['Yaw'])
    bm=bmesh.new()
    for P in crab_parts():
        v=[bm.verts.new(p) for p in P];g=bmesh.ops.convex_hull(bm,input=v)
        bmesh.ops.delete(bm,geom=[e for e in set(g['geom_interior']+g['geom_unused']) if isinstance(e,bmesh.types.BMVert)],context='VERTS')
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);me=bpy.data.meshes.new('t');bm.to_mesh(me);bm.free();t=bpy.data.objects.new('t',me);bpy.context.scene.collection.objects.link(t)
    def apply():
        bpy.context.view_layer.update();n=bpy.data.meshes.new_from_object(t.evaluated_get(bpy.context.evaluated_depsgraph_get()));t.modifiers.clear();t.data=n
    m=t.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=.36;apply()
    m=t.modifiers.new('s','SMOOTH');m.factor=.5;m.iterations=2;apply()
    for v,n in[(v,v.normal.copy()) for v in t.data.vertices]:   # lapuk: gelombang besar, pecahan kecil, alur aus mendatar yang tidak rata
        p=v.co;q=p*.33+V((3.1,7.7,1.9));lay=NOISE.noise(V((p.x*.05,p.y*.62+.5*NOISE.noise(p*.12),p.z*.05)))
        v.co=p+n*(NOISE.noise(q)*.36+NOISE.noise(p*.95)*.10+lay*.26)
    m=t.modifiers.new('d','DECIMATE');m.ratio=min(1,3600/max(1,sum(len(p.vertices)-2 for p in t.data.polygons)));apply()
    k=ks('Peak');T=[]
    for p in t.data.polygons:
        q=[t.data.vertices[i].co.copy() for i in p.vertices]
        if max(v.y for v in q)<-.75 or p.area<1e-4:continue
        W_=[R@v+o for v in q];n=(R@p.normal).normalized();s=SCALE['Rock']
        if abs(n.y)>.8:uv=[(v.x/s,v.z/s) for v in W_]
        else:u=V((0,1,0)).cross(V((round(n.x*1.5),0,round(n.z*1.5))) if abs(n.x)+abs(n.z)>.6 else n).normalized();uv=[(v.dot(u)/s,v.y/s) for v in W_]
        k.face('Rock',W_,uv,n);T.append(W_)
    bpy.data.objects.remove(t);from mathutils.bvhtree import BVHTree
    vs=[v for q in T for v in q];i=0;ps=[]
    for q in T:ps.append(range(i,i+len(q)));i+=len(q)
    CRAB_BVH.append(BVHTree.FromPolygons(vs,ps));print('KEPITING tris',sum(len(q)-2 for q in T))
def crab_check():   # setinggi pemain mesh harus dekat dengan gabungan baloknya; puncak mesh dilaporkan
    T=CRAB_BVH[0];out=gap=0;fl=CRAB[0]['Position'][1]+1;where={}
    inn=lambda p,b,e=0:(lambda q:abs(q.x)<b['Size'][0]/2-e and abs(q.z)<b['Size'][2]/2-e)(rot(b['Yaw']).transposed()@(p-V(b['Position'])))
    for b in CRAB:
        R=rot(b['Yaw']);w,_,d=b['Size'];c=V(b['Position'])
        for ax,s in((0,1),(0,-1),(2,1),(2,-1)):
            L=d if ax==0 else w;n=V((0,0,0));n[ax]=s;t=V((0,0,1)) if ax==0 else V((1,0,0));N=round(L/.8)
            for i in range(N+1):
                e=n*((w if ax==0 else d)/2)+t*(L*(i/N-.5)*.92);p=R@e+c;nn=R@n
                if any(inn(p+nn*.3,q) for q in CRAB if q is not b):continue
                for y in(1.2,3,5):
                    p.y=fl+y;h=T.ray_cast(p+nn*6,-nn,14);v=6-h[3] if h[0] else -8
                    if any(inn(p+nn*max(v,0),q) for q in CRAB if q is not b):v=min(v,0)   # tonjolan yang sudah di dalam balok sebelah
                    if v<0:v=-min(-v,T.find_nearest(p)[3])   # celah = jarak terdekat ke batu (sudut balok tidak dihitung menyusur)
                    if v>out:out=v;where['menonjol']=(y,[round(q,1) for q in p])
                    if -v>gap:gap=-v;where['celah']=(y,[round(q,1) for q in p])
    print(f'KEPITING menonjol {out:.2f} celah {gap:.2f}',where);return out>OUTMAX or gap>GAPMAX
SPECIAL['Peak']=lambda k,b:CRAB.append(b)
FINISH.append(crab_build)
rock_check_=rock_check
def rock_check():
    a=rock_check_();b=crab_check()
    if b:print('KEPITING gagal')
    return a+b
