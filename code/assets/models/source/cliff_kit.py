# Tebing utuh dari bongkah condong, rumput setingkat, atap batu/lorong, sulur (vault Island_SOP 7.2-7.4). Dipisah dari Corsair's Hollow.
# Dibaca island_extra_<Nama>.py lewat exec SESUDAH mengisi angka di bawah; lalu FINISH+=[cliffs,lawns] (vines hanya tema tropis).
#   CLIFF_FROM   = balok Terrace/Overhead setinggi ini ke atas menjadi satu kulit batu; yang lebih rendah tetap dinding berlapis
#   RIM          = tinggi rumput di atas atap batu (Overhead) dan dinding penyangganya
#   CLIFF_BUDGET = segitiga seluruh kulit batu; CLIFF_VOXEL = ketelitian penyatuan (0,8)
#   CLIFF_SEED   = undian bentuk; VINES = ((tinggi, peluang), ...) atau ()
# Kolisinya tetap balok Plan. FINISH dipakai supaya semua balok sudah terbaca; SPECIAL Terrace/Overhead/Peak diisi di sini.
from mathutils.bvhtree import BVHTree
from mathutils import noise as _N
tops=lambda b:b['Position'][1]+b['Size'][1]
massy=lambda b:b['Name'] in('Terrace','Overhead') and tops(b)>=CLIFF_FROM-.1
SPECIAL['Overhead']=lambda k,b:None
PEAKS=[]
def _peak(k,b):
    if b['Position'][1]>CLIFF_FROM-5:PEAKS.append(b)
    else:crag(ks('Peak'),b,tops(b)+.02,'RockDark' if b.get('Tone')=='RockDark' else 'Rock',tops(b)>5)
SPECIAL['Peak']=_peak
def _terrace(k,b):
    if not massy(b):strata(k,b,tops(b)+.02-1.38,'Rock')   # teras rendah: dinding berlapis seperti pulau lain; rumputnya menyatu di lawns()
SPECIAL['Terrace']=_terrace
rect=lambda b:(b['Position'][0],b['Position'][2],b['Size'][0],b['Size'][2],b.get('Yaw') or 0)
def within(b,x,z,pad=0):q=rot(b.get('Yaw')).transposed()@V((x-b['Position'][0],0,z-b['Position'][2]));return abs(q.x)<b['Size'][0]/2+pad and abs(q.z)<b['Size'][2]/2+pad
def floor(x,z,over=False):return max([0 if not HOLLOW and abs(x)<GR[0]/2 and abs(z)<GR[2]/2 else -99]+[tops(b) for b in BL if b['Name'] in('Terrace','Shore') and within(b,x,z)]+([tops(b) for b in BL if b['Name']=='Overhead' and within(b,x,z)] if over else []))
def hill(m,x,z):q=rot(m.get('Yaw')).transposed()@V((x-m['Position'][0],0,z-m['Position'][2]));return m['Position'][1]+m['Size'][1]*min(q.x/m['Size'][0]+.5,.5-q.z/m['Size'][2])
def lawns():   # rumput setingkat = satu hamparan bertepi patah
    lv={}
    for b in BL:
        if b['Name'] in('Terrace','Overhead') and b.get('Tone')=='Grass':lv.setdefault(round(tops(b),2),[]).append(rect(b))
    for y,r in lv.items():
        k=ks('Lawn%d'%round(y));sheet(k,'Grass',merged(r,.62),y-1.4,y+.02,.24)
# ---------- bongkah ----------
def chunk_bm(r,hw,hh,hd,top_slope,seed,rough=1.,crown=False):   # massa cembung: x = sepanjang tebing, y = tinggi, -z = keluar
    P=[];w=lambda a,b:r.uniform(a,b)
    for s in(-1,1):   # muka depan dua bidang, sisi, belakang
        P.append((V((s*w(.10,.34),w(-.10,.12),-1)),V((s*hw*.45,0,-hd))));P.append((V((s,w(-.16,.16),w(-.3,.3))),V((s*hw*w(.86,1.),0,0))))
        P.append((V((s,w(-.1,.1),-w(.7,1.2))),V((s*hw*w(.72,.86),0,-hd*w(.72,.86)))))
        P.append((V((s*w(.2,.6),w(.6,1.1),-w(.5,1.1))),V((s*hw*.5,hh*w(.55,.8),-hd*w(.6,.85)))))
        P.append((V((s*w(.2,.5),-w(.7,1.2),-w(.6,1.))),V((s*hw*.5,-hh*w(.72,.92),-hd*w(.6,.85)))))
    P.append((V((0,0,1)),V((0,0,hd))));P.append((V((w(-.1,.1),1,-top_slope)),V((0,hh,0))));P.append((V((w(-.15,.15),-1,-w(0,.2))),V((0,-hh,0))))
    a=w(0,6.28);P.append((V((math.cos(a),w(.5,.9),-abs(math.sin(a)))),V((math.cos(a)*hw*.62,hh*.62,-abs(math.sin(a))*hd*.62))))
    if crown:   # puncak: bahu terpotong ke segala arah, tidak pernah kubus
        a=w(0,6.28)
        for i in range(5):b=a+i*1.257+w(-.35,.35);P.append((V((math.cos(b),w(.55,1.1),math.sin(b))),V((math.cos(b)*hw*.8,hh*w(.1,.62),math.sin(b)*hd*.8))))
    bm=carve([(n.normalized(),p) for n,p in P],80);S_=V((seed*1.7%97,seed*2.3%89,seed*.9%83))
    bmesh.ops.triangulate(bm,faces=bm.faces[:]);E=max(hw,hh)*.6+3
    for _ in range(4):
        L=[e for e in bm.edges if e.calc_length()>E]
        if not L:break
        bmesh.ops.subdivide_edges(bm,edges=L,cuts=1);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    bm.normal_update()
    for v,n in [(v,v.normal.copy()) for v in bm.verts]:v.co+=n*(_N.noise(v.co*.13+S_)*.9+_N.noise(v.co*.4+S_)*.35)*rough
    return bm
PIECES=[];LID=[1e9]
def put(bm,M,c,dark,lid=1e9):   # ke ruang pulau, lalu jadi objek Blender (x,-z,y)
    me=bpy.data.meshes.new('bongkah')
    for v in bm.verts:p=M@v.co+c;v.co=(p.x,-p.z,p.y)
    if max(v.co.z for v in bm.verts)>lid:   # dipotong rapi, supaya tetap pejal untuk penyatuan
        lid-=(len(PIECES)%7)*.05;cut=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,lid),plane_no=(.004*(len(PIECES)%5-2),.003*(len(PIECES)%3-1),1),clear_outer=True)['geom_cut'];bmesh.ops.holes_fill(bm,edges=[e for e in cut if isinstance(e,bmesh.types.BMEdge)],sides=0);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    for f in bm.faces:f.material_index=int(dark)
    bm.to_mesh(me);bm.free();me.materials.append(MATS['Rock']);me.materials.append(MATS['RockDark']);PIECES.append(bpy.data.objects.new('bongkah',me))
def facing(n):return Matrix.Rotation(math.atan2(-n.x,-n.y),3,'Y')   # -z lokal menghadap n (x, z)
def boulder(r,x,z,y0,y1,hw,hd,n,out,lean=0,slope=.15,dark=False,rough=1.):   # LID = batas atas: batu tidak menyembul di rumput   # muka depannya menonjol `out` dari titik (x,z) ke arah n
    hh=(y1-y0)/2;bm=chunk_bm(r,hw,hh,hd,slope,r.uniform(0,900),rough);M=facing(n)@Matrix.Rotation(math.radians(-lean),3,'X')@Matrix.Rotation(math.radians(r.uniform(-3,3)),3,'Z')
    c=V((x,y0+hh,z))+V((n.x,0,n.y))*(out-hd+math.tan(math.radians(lean))*hh);put(bm,M,c,dark,LID[0])
def cliffs():
    r=random.Random(CLIFF_SEED);R_=[b for b in BL if massy(b)];solid_=[b for b in R_ if b['Name']=='Terrace'];over=[b for b in R_ if b['Name']=='Overhead']
    ramps=[b for b in BL if b.get('Shape')=='Ramp']
    for b in R_:   # inti: balok kolisinya sendiri, jadi mesh tidak pernah lebih kecil daripada kolisi
        bm=bmesh.new();bmesh.ops.create_cube(bm,size=2);w,h,d=b['Size'];o=V(b['Position']);y0=o.y;y1=tops(b)-1.2-.13*(len(PIECES)%8)
        for v in bm.verts:v.co=(v.co.x*w/2,v.co.y*(y1-y0)/2,v.co.z*d/2)
        put(bm,rot(b.get('Yaw')),V((o.x,(y0+y1)/2,o.z)),False)
    for T in sorted({round(tops(b),2) for b in R_}):
        LID[0]=T-1.2
        for loop in merged([rect(b) for b in R_ if abs(tops(b)-T)<.1],0,2.5):
            s=0;L=[(b-a).length for a,b in zip(loop,loop[1:]+loop[:1])];tot=sum(L);at=r.uniform(0,8)
            while at<tot-3:
                i=0;u=at
                while u>L[i]:u-=L[i];i+=1
                a,b=loop[i],loop[(i+1)%len(loop)];d=(b-a).normalized();n=Vector((d.y,-d.x));p=a+d*u;hw=r.uniform(8,14.5) if T>30 else r.uniform(6,10);step=hw*r.uniform(1.05,1.35)
                q=p+n*4;fl=max([floor(q.x,q.y,T<RIM-.1)]+[hill(m,q.x,q.y) for m in BL if m['Name']=='Flank' and within(m,q.x,q.y)]);back=p-n*3
                if fl>=T-2 or any(within(m,q.x,q.y,1) and tops(m)>T-3 for m in ramps):at+=4;continue   # ada tanjakan / tertutup massa lain
                roof=[m for m in over if within(m,back.x,back.y,.5) and abs(tops(m)-T)<.1] if not any(within(m,back.x,back.y,.5) and abs(tops(m)-T)<.1 for m in solid_) else []
                sea=fl<-3;dark=r.random()<.3
                if roof:   # sisi lengkungan / atap: gantung, tepi bawahnya tidak rata
                    m=roof[0];far=min([math.hypot(max(abs((rot(z.get('Yaw')).transposed()@V((p.x-z['Position'][0],0,p.y-z['Position'][2]))).x)-z['Size'][0]/2,0),max(abs((rot(z.get('Yaw')).transposed()@V((p.x-z['Position'][0],0,p.y-z['Position'][2]))).z)-z['Size'][2]/2,0)) for z in solid_ if abs(tops(z)-RIM)<.1])
                    y0=m['Position'][1]-(r.uniform(-1.5,.8)+27*max(0,1-far/30)**1.9 if m['Size'][0]>60 else r.uniform(-1.5,4));hw=min(hw,7.5) if m['Size'][0]>60 else hw;step=min(step,8) if m['Size'][0]>60 else step;boulder(r,p.x,p.y,y0,T-1.3,hw,7,n,r.uniform(1.,3.4),r.uniform(-6,8),r.uniform(.25,.5),dark)
                else:
                    base=-13 if sea or fl<4 else fl-3;H=T-max(fl,-4);lean=r.uniform(4,9.5) if H>34 else r.uniform(1,4)
                    boulder(r,p.x,p.y,base,T-r.uniform(1.4,3.2),hw,7.5,n,.5-(max(fl,-4)-base)*math.tan(math.radians(lean)),lean,r.uniform(.15,.4),dark)
                    if H>15:   # alis: bongkah besar yang menonjol di atas kepala
                        y1=T-r.uniform(1.6,7);h=min(H*r.uniform(.28,.5),19);bx,bz,bw,bo,bl,bs,bd=p.x+d.x*r.uniform(-4,4),p.y+d.y*r.uniform(-4,4),r.uniform(8,15),r.uniform(2,5.5)+H*.055,r.uniform(-3,8),r.uniform(.3,.7),r.random()<.3
                        way=[m for m in BL if m['Name'] in globals().get('CLEARWAY',())]   # jalur yang harus lega (lift, tangga): tidak ada bongkah yang menonjol di atasnya
                        if not any(within(m,bx+d.x*bw*t/4+n.x*o_,bz+d.y*bw*t/4+n.y*o_,4) for m in way for t in range(-4,5) for o_ in(3,8,13)):boulder(r,bx,bz,max(y1-h,fl+9),y1,bw,8,n,bo,bl,bs,bd)
                    if sea and r.random()<.6:   # kaki tebing di air
                        boulder(r,p.x+d.x*r.uniform(-5,5),p.y+d.y*r.uniform(-5,5),-13,r.uniform(-1.5,8),r.uniform(5,9),7,n,r.uniform(2,5),r.uniform(-14,-5),r.uniform(.2,.5),r.random()<.5)
                at+=step
    for b in PEAKS:   # puncak batu: satu massa condong + satu pendamping, bukan pilar kembar
        w,_,d=b['Size'];M=rot(b.get('Yaw'));o=V(b['Position']);t=tops(b);y0=o.y-2;dk=b.get('Tone')=='RockDark'
        put(chunk_bm(r,w/2*1.12,(t-y0)/2,d/2*1.14,r.uniform(-.25,.25),r.uniform(0,900),.8,True),M@Matrix.Rotation(math.radians(r.uniform(-4,4)),3,'X')@Matrix.Rotation(math.radians(r.uniform(-4,4)),3,'Z'),V((o.x,(y0+t)/2,o.z)),dk)
        a=r.uniform(0,6.28);h=(t-o.y)*r.uniform(.4,.62)+2;q=V((math.cos(a)*w*.36,0,math.sin(a)*d*.36));put(chunk_bm(r,w*.34,h/2,d*.34,r.uniform(.2,.7),r.uniform(0,900),.8,True),M@rot(r.uniform(0,360)),M@q+V((o.x,y0+h/2,o.z)),not dk)
    for b in over:   # langit-langit: bongkah menggantung, makin tebal ke arah dinding penyangga
        W,h,D=b['Size'];M=rot(b.get('Yaw'));o=V(b['Position']);nx,nz=max(round(W/(11 if W>60 else 15)),2),max(round(D/13),1);arch=W>60
        for i in range(nx):
            for j in range(nz):
                c=M@V(((i+.5)/nx*W-W/2+r.uniform(-2,2),0,(j+.5)/nz*D-D/2+r.uniform(-1.5,1.5)))+o
                near=min([max(abs((rot(m.get('Yaw')).transposed()@(c-V(m['Position']))).x)-m['Size'][0]/2,abs((rot(m.get('Yaw')).transposed()@(c-V(m['Position']))).z)-m['Size'][2]/2,0) for m in solid_ if abs(tops(m)-RIM)<.1])
                t=max(0,1-near/20)**2;low=(o.y<20);dip=(r.uniform(-.8,.6) if arch or low else r.uniform(.5,3.2))+(28*max(0,1-near/30)**2. if arch else t*(1 if low else 8))
                bm=chunk_bm(r,W/nx*.62+1.5,(dip+7)/2,D/nz*.62+1.5,0,r.uniform(0,900));put(bm,M,V((c.x,o.y-dip+(dip+7)/2,c.z)),r.random()<.45,RIM-1.2)
    # batu laut yang berdiri sendiri: penanda di mulut celah, bukan pijakan
    import hashlib,pickle;print('MASSA',len(PIECES),'bongkah');key=hashlib.md5(repr((CLIFF_BUDGET,CLIFF_VOXEL,[[tuple(round(c,2) for c in v.co) for v in o.data.vertices] for o in PIECES])).encode()).hexdigest();CF=f'{SCR}/massa_{key}.pkl'   # satu penyatuan = +-20 detik, jadi disimpan
    if os.path.exists(CF):co,fa,mi=pickle.load(open(CF,'rb'));n0=0
    else:
        # boolean + susut melipat permukaan (terukur 26%); remesh voxel dari semua bongkah = satu kulit bersih, baru disusutkan
        bm=bmesh.new();own=[]
        for o in PIECES:n_=len(bm.faces);bm.from_mesh(o.data);own+=[o.data.polygons[0].material_index]*(len(bm.faces)-n_)
        bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]) if False else None
        near=BVHTree.FromBMesh(bm);me=bpy.data.meshes.new('gabung');bm.to_mesh(me);bm.free();n0=len(me.polygons)
        q=bpy.data.objects.new('gabung',me);bpy.context.scene.collection.objects.link(q)
        m=q.modifiers.new('v','REMESH');m.mode='VOXEL';m.voxel_size=CLIFF_VOXEL;m.adaptivity=0
        me=bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(q);print('MASSA voxel',len(me.polygons))
        q=bpy.data.objects.new('kulit',me);bpy.context.scene.collection.objects.link(q);d=q.modifiers.new('d','DECIMATE');d.ratio=min(1,CLIFF_BUDGET/(2*len(me.polygons)));d.use_collapse_triangulate=True
        me=bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(q);print('MASSA susut',len(me.polygons))
        for f in me.polygons:h=near.find_nearest(f.center);f.material_index=own[h[2]] if h[0] else 0
        co=[tuple(v.co) for v in me.vertices];fa=[tuple(f.vertices) for f in me.polygons];mi=[f.material_index for f in me.polygons];pickle.dump((co,fa,mi),open(CF,'wb'))
    me=bpy.data.meshes.new('kulit2');me.from_pydata(co,[],fa);bm=bmesh.new();bm.from_mesh(me);bm.faces.ensure_lookup_table()
    for f,i in zip(bm.faces,mi):f.material_index=i
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]);bm.normal_update()
    vs=[];ps=[];names=0;memo={}
    def LOWER(c):   # batu yang hampir setinggi rumput diturunkan ke bawahnya
        k=(c.x,c.y,c.z)
        if k not in memo:
            y=c.z
            for m in R_:
                if -.45<y-tops(m)<.4 and within(m,c.x,-c.y,1.2):y=tops(m)-.7
            memo[k]=y
        return memo[k]
    for f in bm.faces:
        P=[V((v.co.x,LOWER(v.co),-v.co.y)) for v in f.verts];n=V((f.normal.x,f.normal.z,-f.normal.y));c=sum(P,V())/len(P)
        if f.calc_area()<1e-4 or max(p.y for p in P)<-12.5:continue
        ps.append(range(len(vs),len(vs)+len(P)));vs+=P;g='RockDark' if f.material_index else 'Rock';s=SCALE['Rock'];names+=1
        a=max(range(3),key=lambda i:abs(n[i])*(1.15 if i==1 else 1));u,v=((2,1),(0,2),(0,1))[a]
        ks('Cliff'+area(c)).face(g,P,[(p[u]/s,p[v]/s) for p in P],n)
    bm.free()
    for o in PIECES:bpy.data.objects.remove(o)
    global SKIN;SKIN=BVHTree.FromPolygons(vs,ps);print('MASSA kulit',names,'muka dari',n0)
# ---------- sulur di bibir tebing: lembar mengikuti batu di bawahnya ----------
def face_at(x,z,n,y,far=16):   # titik batu terluar di depan garis tebing pada tinggi y
    h=SKIN.ray_cast(V((x+n.x*far,y,z+n.y*far)),V((-n.x,0,-n.y)),far+6);return far-h[3] if h[0] else None
def vines():
    r=random.Random(5);U=(.005,.497,.01,.925);cnt=0
    for T,ch in VINES:
        R_=[b for b in BL if massy(b) and abs(tops(b)-T)<.1]
        for loop in merged([rect(b) for b in R_],0,2.5):
            for a,b in zip(loop,loop[1:]+loop[:1]):
                d=b-a;L=d.length
                if L<6:continue
                d.normalize();n=Vector((d.y,-d.x));u=r.uniform(1,5)
                while u<L-5:
                    w=r.uniform(6,9.5);p=a+d*u;q=p+n*5;fl=floor(q.x,q.y,T<RIM)
                    if r.random()<ch and T-max(fl,-4)>11 and u+w<L:
                        ln=min(r.uniform(6,15),(T-max(fl,-4))*.55);M=5;W=2;fp=r.random()<.5;grid=[]
                        for i in range(M+1):
                            y=T-.9-ln*i/M;row=[]
                            for j in range(W+1):
                                c=p+d*(w*j/W);e=[face_at(c.x,c.y,n,y+k) for k in(0,.8,-.8)];e=max([q_ for q_ in e if q_ is not None] or [0]);row.append((c,e,y))
                            grid.append(row)
                        for j in range(W+1):   # tirai tidak masuk kembali di bawah tonjolan
                            m=.62
                            for i in range(M+1):c,e,y=grid[i][j];m=max(e+.66,m-1.1 if i else .95);z=c+n*m;grid[i][j]=V((z.x,y,z.y))
                        k=ks('Vine'+area(V((p.x,0,p.y))))
                        for i in range(M):
                            for j in range(W):
                                uv=lambda i_,j_:(U[0]+(U[1]-U[0])*((1-j_/W) if fp else j_/W),1-(U[2]+(U[3]-U[2])*i_/M))
                                k.face('Foliage',[grid[i][j],grid[i][j+1],grid[i+1][j+1],grid[i+1][j]],[uv(i,j),uv(i,j+1),uv(i+1,j+1),uv(i+1,j)],V((n.x,.15,n.y)),True)
                        cnt+=1
                    u+=w+r.uniform(.5,6)
    print('MASSA sulur',cnt)
