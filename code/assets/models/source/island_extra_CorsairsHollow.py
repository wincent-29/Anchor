# Bentuk khas Corsair's Hollow (dibaca island_model.py): tebing laguna yang condong ke dalam, lengkungan batu, atap batu di atas pantai,
# kapal setengah jadi, derek berpanggung gantung, air terjun, sulur. Acuan rasa: vault Ref_World_Hidden_Lagoon. Tema Tropis Cerah.
# MASSA: semua balok setinggi >= MID + bongkah pahat besar di sepanjang tepinya DISATUKAN (boolean), jadi satu kulit batu tanpa
# sambungan, tanpa muka tersembunyi, dan tanpa permukaan bertumpuk. Kolisinya tetap balok Plan.
from mathutils.bvhtree import BVHTree
from mathutils import noise as _N
CELL=(75,70);HOLLOW=True;HIDDEN_EXTRA|={'Hull','Platform','Crane'}
def tmat(n,tex_,alpha=False):
    m=mat(tex_,0);m.name=n
    if alpha:
        t=m.node_tree;i=next(q for q in t.nodes if q.type=='TEX_IMAGE' and q.image.colorspace_settings.name=='sRGB');g=t.nodes.new('ShaderNodeMath');g.operation='GREATER_THAN';g.inputs[1].default_value=.5
        t.links.new(i.outputs['Alpha'],g.inputs[0]);t.links.new(g.outputs[0],t.nodes['Principled BSDF'].inputs['Alpha'])
    return m
MATS.update(Metal=tmat('Metal','ShipTrim'),Canvas=tmat('Canvas','Cloth'),Hull=tmat('Hull','ShipWood'),Water=tmat('Water','Water'),Foliage=tmat('Foliage','FortFoliage',True))
EXTRA_SCALE.update(Hull=16.,Water=9.)
exec(open(f'{AV[1]}/wood_kit.py',encoding='utf8').read())
BUDGET=int(os.environ.get("BUDGET","30000"))   # segitiga kulit batu
VOXEL=.8
RIM,UPPER,MIDH,TOPH=42.,29.5,17.,58.
tops=lambda b:b['Position'][1]+b['Size'][1]
massy=lambda b:b['Name'] in('Terrace','Overhead') and tops(b)>=MIDH-.1
SPECIAL['Overhead']=lambda k,b:None
PEAKS=[]
def _peak(k,b):
    if b['Position'][1]>MIDH-5:PEAKS.append(b)
    else:crag(ks('Peak'),b,tops(b)+.02,'RockDark' if b.get('Tone')=='RockDark' else 'Rock',tops(b)>5)
SPECIAL['Peak']=_peak
def _terrace(k,b):
    if not massy(b):strata(k,b,tops(b)+.02-1.38,'Rock')   # teras rendah: dinding berlapis seperti pulau lain; rumputnya menyatu di lawns()
SPECIAL['Terrace']=_terrace
rect=lambda b:(b['Position'][0],b['Position'][2],b['Size'][0],b['Size'][2],b.get('Yaw') or 0)
def within(b,x,z,pad=0):q=rot(b.get('Yaw')).transposed()@V((x-b['Position'][0],0,z-b['Position'][2]));return abs(q.x)<b['Size'][0]/2+pad and abs(q.z)<b['Size'][2]/2+pad
def floor(x,z,over=False):return max([-99]+[tops(b) for b in BL if b['Name'] in('Terrace','Shore') and within(b,x,z)]+([tops(b) for b in BL if b['Name']=='Overhead' and within(b,x,z)] if over else []))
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
    r=random.Random(41);R_=[b for b in BL if massy(b)];solid_=[b for b in R_ if b['Name']=='Terrace'];over=[b for b in R_ if b['Name']=='Overhead']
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
                        y1=T-r.uniform(1.6,7);h=min(H*r.uniform(.28,.5),19);boulder(r,p.x+d.x*r.uniform(-4,4),p.y+d.y*r.uniform(-4,4),max(y1-h,fl+9),y1,r.uniform(8,15),8,n,r.uniform(2,5.5)+H*.055,r.uniform(-3,8),r.uniform(.3,.7),r.random()<.3)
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
    import hashlib,pickle;print('MASSA',len(PIECES),'bongkah');key=hashlib.md5(repr((BUDGET,VOXEL,[[tuple(round(c,2) for c in v.co) for v in o.data.vertices] for o in PIECES])).encode()).hexdigest();CF=f'{SCR}/massa_{key}.pkl'   # satu penyatuan = +-20 detik, jadi disimpan
    if os.path.exists(CF):co,fa,mi=pickle.load(open(CF,'rb'));n0=0
    else:
        # boolean + susut melipat permukaan (terukur 26%); remesh voxel dari semua bongkah = satu kulit bersih, baru disusutkan
        bm=bmesh.new();own=[]
        for o in PIECES:n_=len(bm.faces);bm.from_mesh(o.data);own+=[o.data.polygons[0].material_index]*(len(bm.faces)-n_)
        bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3]) if False else None
        near=BVHTree.FromBMesh(bm);me=bpy.data.meshes.new('gabung');bm.to_mesh(me);bm.free();n0=len(me.polygons)
        q=bpy.data.objects.new('gabung',me);bpy.context.scene.collection.objects.link(q)
        m=q.modifiers.new('v','REMESH');m.mode='VOXEL';m.voxel_size=VOXEL;m.adaptivity=0
        me=bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get()));bpy.data.objects.remove(q);print('MASSA voxel',len(me.polygons))
        q=bpy.data.objects.new('kulit',me);bpy.context.scene.collection.objects.link(q);d=q.modifiers.new('d','DECIMATE');d.ratio=min(1,BUDGET/(2*len(me.polygons)));d.use_collapse_triangulate=True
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
    for T,ch in((RIM,.62),(UPPER,.4),(TOPH,.5)):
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
# ---------- kapal setengah jadi di atas penyangga ----------
def shipyard():
    H=[b for b in BL if b['Name']=='Hull'];o=sum((V((b['Position'][0],0,b['Position'][2])) for b in H),V())/len(H);R=rot(H[0].get('Yaw'));k=ks('Ship');r=k.r
    W=lambda t,y,s:R@V((t,y,s))+o;HL=26.;KEEL=2.6
    def half(t):a=(t+HL)/(2*HL);return 7.*(max(math.sin(math.pi*min(max(a*.93+.06,0),1)),0)**.62)   # haluan runcing di -t, buritan lebih lebar
    def rail(t):return 11.6+3.2*(t/HL)**2+(1.4 if t>16 else 0)
    def sect(t,f,s,out=0):   # f = 0 lunas .. 1 pagar
        w=half(t)+out;x=w*(f**.42)*(1-.10*max(f-.75,0)*4);y=KEEL+2.1*max(0,(-t-14)/12)**2*(1-f)+(rail(t)-KEEL)*f**1.25;return W(t,y,s*x)
    T=[-25,-22,-18.5,-15,-11,-7,-3,1,5,9,13,17,21,24.5]
    for t in T[1:-1]:   # gading
        for s in(-1,1):
            P=[sect(t,f,s,-.78) for f in(.02,.12,.28,.48,.7,.88,1.06)]
            for a,b in zip(P,P[1:]):k.beam(a,b,.62,.7,r.choice((3,5)),'Wood',w=R@V((1,0,0)))
        k.beam(sect(t,.55,-1,-.5),sect(t,.55,1,-.5),.34,.34,5,'Wood')
    N=11;gone=lambda i,j,s:(i>=8 and r.random()<.62) or (i==7 and r.random()<.35) or (s>0 and 5<=i and 7<=j<=9)   # papan atas belum selesai
    for s in(-1,1):
        for i in range(N):
            f0,f1=i/N+.004,(i+1)/N-.004;start=None;miss=[gone(i,j,s) for j in range(len(T)-1)]
            for j in range(len(T)-1):
                if miss[j]:continue
                A,B,C,D=sect(T[j],f0,s),sect(T[j+1],f0,s),sect(T[j+1],f1,s),sect(T[j],f1,s);n=R@V((0,-.2+.2*i/N*2,s));th=n*.32;b_=(i*3+j//3)%5
                O=[p+th*.5 for p in(A,B,C,D)];I_=[p-th*.5 for p in(A,B,C,D)];uv=[k.uv('Hull',T[j]/2,.06,b_),k.uv('Hull',T[j+1]/2,.06,b_),k.uv('Hull',T[j+1]/2,.94,b_),k.uv('Hull',T[j]/2,.94,b_)]
                k.face('Hull',O,uv,n);k.face('Hull',I_,uv,-n)
                for a,b in((0,1),(1,2),(2,3),(3,0)):m=(O[a]+O[b])/2-sum(O,V())/4;k.face('Hull',[O[a],O[b],I_[b],I_[a]],[uv[a],uv[b],uv[b],uv[a]],m)
    P=[W(-29,rail(-25)+3.5,0),W(-26.4,9,0),W(-24.5,5,0),W(-21,KEEL-.1,0),W(24.6,KEEL-.4,0),W(25.4,rail(25)-1,0)]   # linggi & lunas
    for i,(a,b) in enumerate(zip(P,P[1:])):k.beam(a,b,1.0+.24*(i%2),1.2+.24*(i%2),5,'Wood',w=R@V((0,0,1)))
    k.beam(W(-25,rail(-25)+.4,0),W(-39,rail(-25)+6.5,0),.8,.8,3,'Wood')   # cucur
    for t in(-9,7,19):   # balok geladak & papan geladak sebagian
        k.beam(W(t,8.2,-half(t)+.4),W(t,8.2,half(t)-.4),.7,.7,5,'Wood')
    for i in range(9):
        if i in(2,6):continue
        s=-5.2+i*1.3;k.box(W(3.4+.27*i,8.75,s),R@V((1,0,0)),R@V((0,0,1)),r.uniform(20.5,25),1.2,.36,r.randrange(5),'Wood',ch=.07,plank=True)
    for t in(-18,-9,0,9,18):   # penyangga: balok melintang + tiang miring
        k.box(W(t,1.15,0),R@V((0,0,1)),V((0,1,0)),9.5,1.5,1.5,5,'Wood')
        for s in(-1,1):g=sect(t,.62,s,.2);k.beam(W(t+r.uniform(-1,1),-.5,s*(half(t)+4.4)),g,.75,.75,r.choice((3,5)),'Wood')
    q=8.6   # perancah di sisi laut
    for t in(-20,-10,0,10,20):
        for e in(q,q+3.4):k.beam(W(t,-.8,-e),W(t+r.uniform(-.2,.2),9.6 if e==q else 8.2+r.uniform(-.4,2),-e),.55,.55,3,'Wood')
        k.beam(W(t,6.7,-q+.3),W(t,6.7,-q-3.8),.3,.5,5,'Wood')
    for i in range(3):k.box(W(r.uniform(-1,1),7.27,-q-.5-1.15*i),R@V((1,0,0)),R@V((0,0,1)),43+r.uniform(-2,2),1.08,.3,r.randrange(5),'Wood',ch=.06,plank=True)
    for a,b in((-20,-10),(0,10),(10,20)):k.beam(W(a,.2,-q-3.4),W(b,6.6,-q-3.4),.35,.45,3,'Wood')
    k=ks('Yard')   # barang galangan
    for t,s,n in((-14,11.5,1),(12,11.8,0),(27.5,5,1)):
        c=W(t,0,s)
        if floor(c.x,c.z)<-.2:continue
        if n:crate(k,c.x,0,c.z,2.6)
        else:barrel(k,(c.x,1.8,c.z),0)
    for i in range(5):
        c=W(29.5+1.4*(i%3)+.3*(i//3),.36+.55*(i//3),-6)
        if floor(c.x,c.z)>-.2:k.box(c,R@V((.05,0,1)),R@V((1,0,-.05)),9+.4*(i%3),1.1,.4,r.randrange(5),'Wood',ch=.07,plank=True)
# ---------- dermaga kecil, derek, panggung gantung ----------
def timber():
    b=next(b for b in BL if b['Name']=='Platform');R=rot(b.get('Yaw'));o=V(b['Position']);y=tops(b);W,_,D=b['Size'];k=ks('Pier');n=round(D/1.5)
    for i in range(n):k.box(R@V((k.r.uniform(-.1,.1),y-o.y-.23,-D/2+(i+.5)*D/n))+o,R@V((1,0,0)),R@V((0,0,1)),W+.5,D/n-.06,.46,k.r.randrange(5),ch=.08,plank=True)
    for z in(-D/2+1.5,0,D/2-1.5):
        for s in(-1,1):p=R@V((s*(W/2+.2),0,z))+o;bpost(k,p.x,p.z,y+1.9,1.5,-13)
    for s in(-1,1):k.box(R@V((s*(W/2-.3),y-o.y-1.25,0))+o,R@V((0,0,1)),V((0,1,0)),D,.8,.6,5)
    b=next(b for b in BL if b['Name']=='Crane');R=rot(b.get('Yaw'));o=V(b['Position']);k=ks('Winch');P=lambda x,y,z:R@V((x,y,z))+V((o.x,RIM,o.z))   # -z = ke luar pulau, +z = ke laguna
    c0=RIM;k.beam(P(0,-1.5,0),P(0,10.6,0),1.8,1.8,5);k.beam(P(0,9.4,-7),P(0,11.6,17),1.3,1.4,3);k.beam(P(0,2.5,.2),P(0,10.2,9),.9,.9,5);k.beam(P(0,-.8,-7),P(0,9.3,-6.6),1.0,1.0,5)
    for s in(-1,1):k.beam(P(s*3.4,-.8,0),P(0,6.5,0),.8,.8,3)
    k.lathe(P(0,1.2,-6.6)-V((0,0,0)),[(0,0),(1.1,0),(1.1,.3),(.75,.4),(.75,1.9),(1.1,2.),(1.1,2.3),(0,2.3)],10,3,'Wood',True,True)
    deck=-19.5;q=16.4;tie=P(0,-10.,q);rope(k,P(0,11.4,q),tie,0,.16);rope(k,P(0,10.4,-6),P(0,3,-6.6),0,.14)
    for x in(-4.6,4.6):
        for z in(-3.6,3.6):rope(k,tie,P(x,deck+.5,q+z),0,.12)
    for i in range(7):k.box(P(k.r.uniform(-.3,.3),deck,q-4.1+i*1.37),R@V((1,0,0)),R@V((0,.02*(i%2),1)),10.6+k.r.uniform(-.8,.8),1.2,.34,k.r.randrange(5),ch=.07,plank=True)
    for x in(-3.6,3.6):k.box(P(x,deck-.5,q),R@V((0,0,1)),V((0,1,0)),9.6,.6,.6,5)
    p=P(1.6,deck+.2,q-.6);crate(k,p.x,p.y,p.z,2.4)
# ---------- air terjun dari bibir utara ke laguna ----------
def waterfall():
    b=min((b for b in BL if b['Name']=='Terrace' and abs(tops(b)-RIM)<.1 and b['Position'][2]<0),key=lambda b:abs(b['Position'][0]+8));R=rot(b.get('Yaw'));o=V(b['Position']);n3=R@V((0,0,1));n=Vector((n3.x,n3.z));s3=R@V((1,0,0));e=o+n3*(b['Size'][2]/2);k=ks('Falls')
    x0=9.;w=8.;N=6;rows=[]
    for t in(9,6,3,0):rows.append([V((0,RIM+.16,0))+V((e.x,0,e.z))-n3*t+s3*(x0+(j/N-.5)*w*(1-.03*t)) for j in range(N+1)])
    m=[1.2]*(N+1)
    for i in range(15):
        y=RIM-.5-i*(RIM+4.6)/14;row=[]
        for j in range(N+1):
            c=e+s3*(x0+(j/N-.5)*w*(1+.018*i));f=[face_at(c.x,c.z,n,y+q) for q in(0,1.2,-1.2)];f=max([q for q in f if q is not None] or [0]);m[j]=max(f+.45,m[j]+.12);row.append((c,y,m[j]))
        rows.append([V((c.x,y,c.z))+n3*(max(q[2] for q in row[max(j-1,0):j+2])+.22*math.sin(j*2.3+i*.5)) for j,(c,y,_) in enumerate(row)])
    v=0
    for A,B in zip(rows,rows[1:]):
        l=(A[3]-B[3]).length
        for j in range(N):k.face('Water',[A[j],A[j+1],B[j+1],B[j]],[(j*w/N/7,v/22),((j+1)*w/N/7,v/22),((j+1)*w/N/7,(v+l)/22),(j*w/N/7,(v+l)/22)],V((n3.x,.5,n3.z)),True)
        v+=l
    c=rows[-1][3];print('ANCHOR air terjun',[round(q,1) for q in c]);r=k.r
FINISH+=[cliffs,lawns,vines,shipyard,timber,waterfall]
# ---------- sudut pandang ----------
_shots=shots
def shots(pre,v,**kw):
    W=[((40,120,330),(0,10,0),24),((-22,14,6),(70,14,14),16),((5,8,205),(0,24,0),20),((-250,40,-190),(-20,22,-10),22),((8,14,40),(-6,34,-90),17),((40,16,-30),(-70,18,50),17),((0,520,1),(0,0,0),26),((30,50,40),(84,30,24),16),((250,30,-200),(30,24,-20),22),((-190,8,150),(-60,24,30),20),((210,8,60),(110,16,20),20),((60,8,-46),(76,14,40),16)]
    pick=[int(c,16) for c in AV[6]] if len(AV)>6 and not pre.endswith('_arah') else None
    _shots(pre+(AV[6]+'_' if pick else ''),v if pre.endswith('_arah') else [W[i] for i in pick] if pick else W,**kw)
