# Kit Fishbone Dock. Koordinat lokal = Roblox (x,y,z), y=0 = permukaan lantai dermaga, 1 unit = 1 stud.
import bpy, bmesh, math, random, json, sys
from mathutils import Vector as V, Matrix
OUT,SCR=sys.argv[sys.argv.index('--')+1:][:2]; TX=SCR+'/tex2/'
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.unit_settings.scale_length=1.0
def mat(n,metal):
    m=bpy.data.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    def t(s,nc):
        i=nt.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(TX+n+'_'+s+'.png')
        if nc:i.image.colorspace_settings.name='Non-Color'
        return i
    nt.links.new(t('Color',0).outputs[0],b.inputs['Base Color']); nt.links.new(t('Roughness',1).outputs[0],b.inputs['Roughness'])
    nm=nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t('Normal',1).outputs[0],nm.inputs['Color']); nt.links.new(nm.outputs[0],b.inputs['Normal'])
    b.inputs['Metallic'].default_value=metal; return m
MW,MT=mat('DockWood',0),mat('DockTrim',0); MATS={'Wood':MW,'Metal':MT,'Rock':mat('Rock',0),'Grass':mat('Grass',0),'Sand':mat('Sand',0)}
DARK=(5,6); WET=7; IRON,ROPE,CANVAS,BRASS=0,1,2,3
class K:
    def __init__(s,name,seed):
        s.n=name; s.r=random.Random(seed); s.f={g:[] for g in MATS}
    def face(s,g,pts,uv,out=None,smooth=False):
        if out is not None:
            n=V((0,0,0))
            for i in range(1,len(pts)-1): n+=(pts[i]-pts[0]).cross(pts[i+1]-pts[0])
            if n.dot(out)<0: pts=pts[::-1]; uv=uv[::-1]
        s.f[g].append((pts,uv,smooth))
    def uv(s,g,u,v,band):
        n,l=(8,16.) if g=='Wood' else (4,8.)
        return (u/l, 1-(band+min(max(v,.02),.98))/n)
    # balok: c pusat, a arah serat, w arah lebar; plank=True hanya bevel sisi atas
    def box(s,c,a,w,L,W,T,band,g='Wood',ch=None,plank=False,taper=1.0):
        c=V(c);a=V(a).normalized();w=V(w);w=(w-a*w.dot(a)).normalized();t=a.cross(w)
        if t.y<0:t=-t
        ch=min(W,T)*.14 if ch is None else ch
        x,y=W/2,T/2
        P=[(-x,-y),(x,-y),(x,y-ch),(x-ch,y),(-x+ch,y),(-x,y-ch)] if plank else [(-x+ch,-y),(x-ch,-y),(x,-y+ch),(x,y-ch),(x-ch,y),(-x+ch,y),(-x,y-ch),(-x,-y+ch)]
        n=len(P);u0=s.r.uniform(0,16)
        e=[[c+a*(q*L/2)+(w*p[0]+t*p[1])*(taper if q>0 else 1) for p in P] for q in(-1,1)]
        for i in range(n):
            j=(i+1)%n; seg=math.dist(P[i],P[j]); big=seg>ch*1.6
            if plank: v0,v1={3:(.04,.96),0:(.1,.9)}.get(i,(.0,.12) if i in(1,2) else (.88,1.))
            else: v0,v1=(.04,.96) if big else (.0,.06)
            m=(w*(P[i][0]+P[j][0])+t*(P[i][1]+P[j][1]))
            s.face(g,[e[0][i],e[0][j],e[1][j],e[1][i]],[s.uv(g,u0,v0,band),s.uv(g,u0,v1,band),s.uv(g,u0+L,v1,band),s.uv(g,u0+L,v0,band)],m)
        for k,q in((0,-1),(1,1)):
            s.face(g,e[k],[s.uv(g,u0+p[0]*.3,.5+p[1]/max(T,W)*.8,band) for p in P],a*q)
    def beam(s,p,q,W,T,band=None,g='Wood',w=(0,1,0),**k):
        p,q=V(p),V(q); d=q-p
        if abs(d.normalized().dot(V(w)))>.95:w=(1,0,0)
        s.box((p+q)/2,d,w,d.length,W,T,s.r.choice(DARK) if band is None else band,g,**k)
    def pile(s,x,z,top,bot=-17,W=1.3):  # bagian bawah berlumut mulai sedikit di atas garis air (y=-4)
        m=-2.6+s.r.uniform(-.3,.3)
        if top>m:s.beam((x,m,z),(x,top,z),W,W)
        s.beam((x,bot,z),(x,m,z),W*1.04,W*1.04,WET)
    def lathe(s,c,prof,n,band,g='Metal',smooth=True,vert=False):
        c=V(c);L=0
        for k in range(len(prof)-1):
            (r0,y0),(r1,y1)=prof[k],prof[k+1]; d=math.hypot(r1-r0,y1-y0)
            for i in range(n):
                t0,t1=[2*math.pi*(q+(.5 if n==4 else 0))/n for q in(i,i+1)]; p=lambda r,y,t:c+V((r*math.cos(t),y,r*math.sin(t)))
                P=[p(r0,y0,t0),p(r1,y1,t0),p(r1,y1,t1),p(r0,y0,t1)]
                if vert: U=[s.uv(g,L,.03+.94*((i*.25)%1),band),s.uv(g,L+d,.03+.94*((i*.25)%1),band),s.uv(g,L+d,.03+.94*((i*.25)%1+.25),band),s.uv(g,L,.03+.94*((i*.25)%1+.25),band)]
                else:
                    a=max(r0,r1)*2*math.pi/n; v=lambda q:.05+.9*((q/2)%1 if d<2 else q/(2*d))
                    U=[s.uv(g,i*a,.05,band),s.uv(g,i*a,.05+min(.9,d/2),band),s.uv(g,(i+1)*a,.05+min(.9,d/2),band),s.uv(g,(i+1)*a,.05,band)]
                q=[0,1,2,3]
                if r0<1e-5:q=[0,1,2]
                if r1<1e-5:q=[0,1,3]
                s.face(g,[P[j] for j in q],[U[j] for j in q],None,smooth)
            L+=d
    def rope(s,pts,r=.13,n=5):
        pts=[V(p) for p in pts];L=0;rings=[]
        for i,p in enumerate(pts):
            d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized(); a=d.cross(V((0,1,0)) if abs(d.y)<.9 else V((1,0,0))).normalized(); b=d.cross(a)
            if i:L+=(p-pts[i-1]).length
            rings.append((p,[p+(a*math.cos(2*math.pi*k/n)+b*math.sin(2*math.pi*k/n))*r for k in range(n)],L))
        for (c0,A,u0),(c1,B,u1) in zip(rings,rings[1:]):
            for k in range(n):
                j=(k+1)%n; s.face('Metal',[A[k],A[j],B[j],B[k]],[s.uv('Metal',u0*1.2,k/n,ROPE),s.uv('Metal',u0*1.2,(k+1)/n,ROPE),s.uv('Metal',u1*1.2,(k+1)/n,ROPE),s.uv('Metal',u1*1.2,k/n,ROPE)],(A[k]+A[j])/2-c0,True)
    def sag(s,p,q,d,n=7,r=.13):
        p,q=V(p),V(q); s.rope([p.lerp(q,i/n)-V((0,4*d*(i/n)*(1-i/n),0)) for i in range(n+1)],r)
    def wrap(s,x,y,z,W,turn=3,r=.13):  # lilitan tali di tiang persegi
        for k in range(turn):
            h=W/2+r*.6;c=h*.75; y1=y+k*r*1.9
            s.rope([(x+a,y1,z+b) for a,b in((h,-c),(h,c),(c,h),(-c,h),(-h,c),(-h,-c),(-c,-h),(c,-h),(h,-c))],r,4)
    def post(s,x,z,h,W=1.0,bot=-1.5):
        s.beam((x,bot,z),(x,h,z),W,W); s.box((x,h+.12,z),(1,0,0),(0,0,1),W*1.3,W*1.3,.24,s.r.choice(DARK),ch=.06)
        t=h+.24; b=W*.5
        for i in range(4):
            q=[(b,b),(b,-b),(-b,-b),(-b,b)]; A,B=q[i],q[(i+1)%4]
            s.face('Wood',[V((x+A[0],t,z+A[1])),V((x+B[0],t,z+B[1])),V((x,t+W*.45,z))],[s.uv('Wood',0,.1,5),s.uv('Wood',W,.1,5),s.uv('Wood',W/2,.6,5)],V((A[0]+B[0],.4,A[1]+B[1])))
    def deck(s,x0,x1,z0,z1,along,w=1.62,joins=None,jit=.55,yj=.035,over=.35):
        A=along=='x'; lo,hi=(z0,z1) if A else (x0,x1); n=round((hi-lo)/w); w=(hi-lo)/n
        for i in range(n):
            m=lo+w*(i+.5); cuts=[(x0 if A else z0)-over-s.r.uniform(-.2,.25)]+([c+0 for c in s.r.choice(joins)] if joins else [])+[(x1 if A else z1)+over+s.r.uniform(-.2,.25)]
            for a,b in zip(cuts,cuts[1:]):
                L=b-a-(.06 if joins else 0); g=math.radians(s.r.uniform(-jit,jit)); band=s.r.choices(range(6),[4,4,3,3,4,.35])[0]
                c=(a+b)/2; y=-.18+s.r.uniform(-yj,yj)
                d=(math.cos(g),0,math.sin(g)) if A else (math.sin(g),0,math.cos(g))
                s.box((c,y,m) if A else (m,y,c),d,(0,0,1) if A else (1,0,0),L,w-.11,.36,band,ch=.07,plank=True)
    def done(s):
        for g,fs in s.f.items():
            if not fs: continue
            bm=bmesh.new(); ul=bm.loops.layers.uv.new('UVMap')
            for pts,uv,sm in fs:
                f=bm.faces.new([bm.verts.new((p.x,-p.z,p.y)) for p in pts]); f.smooth=sm
                for l,q in zip(f.loops,uv): l[ul].uv=q
            bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4)
            bmesh.ops.triangulate(bm,faces=bm.faces)
            me=bpy.data.meshes.new(f'{s.n}_{g}'); bm.to_mesh(me); bm.free()
            me.materials.append(MATS[g])
            o=bpy.data.objects.new(f'{s.n}_{g}',me); bpy.context.scene.collection.objects.link(o)


import os
def block(k,g,x0,x1,y0,y1,z0,z1,ry=0,ch=.25,sc=None):
    sc=sc or {'Rock':26.,'Grass':14.,'Sand':16.}[g]; c=V(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)); h=V(((x1-x0)/2,(y1-y0)/2,(z1-z0)/2)); R=Matrix.Rotation(ry,3,'Y'); o=V((k.r.uniform(0,9),k.r.uniform(0,9)))
    i=[h.x-ch,h.y-ch,h.z-ch]; import itertools
    def f(p,n):
        a=max(range(3),key=lambda q:abs(n[q])); u,v=[(2,1),(0,2),(0,1)][a]
        k.face(g,[R@V(q)+c for q in p],[((q[u])/sc+o.x,(q[v])/sc+o.y) for q in p],R@V(n))
    for a in range(3):
        b,d=[q for q in range(3) if q!=a]
        for sg in(-1,1):
            def P(sb,sd):
                q=[0,0,0];q[a]=sg*h[a];q[b]=sb*i[b];q[d]=sd*i[d];return q
            n=[0,0,0];n[a]=sg;f([P(-1,-1),P(1,-1),P(1,1),P(-1,1)],n)
    for a in range(3):
        b,d=[q for q in range(3) if q!=a]
        for sb in(-1,1):
            for sd in(-1,1):
                def Q(sa,m):
                    q=[0,0,0];q[a]=sa*i[a];q[b]=sb*(h[b] if m else i[b]);q[d]=sd*(i[d] if m else h[d]);return q
                n=[0,0,0];n[b]=sb*1.01;n[d]=sd;f([Q(-1,0),Q(1,0),Q(1,1),Q(-1,1)],n)
    for sx in(-1,1):
        for sy in(-1,1):
            for sz in(-1,1):f([(sx*h.x,sy*i[1],sz*i[2]),(sx*i[0],sy*h.y,sz*i[2]),(sx*i[0],sy*i[1],sz*h.z)],(sx*1.01,sy,sz))
def terr(k,x0,x1,top,z0,z1,ry=0,grass=True,bot=-9):
    block(k,'Rock',x0,x1,bot,top-(1.1 if grass else 0),z0,z1,ry)
    if grass:block(k,'Grass',x0-.55,x1+.55,top-1.3,top,z0-.55,z1+.55,ry,.18)
# dermaga baru: papan seragam rapat, tiang balok besar menembus lantai, rel bawah
def planks(k,x0,x1,z0,z1,along,w=1.5):
    A=along=='x'; lo,hi=(z0,z1) if A else (x0,x1); n=round((hi-lo)/w); w=(hi-lo)/n
    for i in range(n):
        m=lo+w*(i+.5); L=(x1-x0) if A else (z1-z0); j=k.r.uniform(-.06,.06)
        k.box(((x0+x1)/2+j,-.25,m) if A else (m,-.25,(z0+z1)/2+j),(1,0,0) if A else (0,0,1),(0,0,1) if A else (1,0,0),L,w-.05,.5,k.r.randrange(5),ch=.09,plank=True)
def bpost(k,x,z,h=1.7,W=2.1,bot=-13): k.box((x,(h+bot)/2,z),(0,1,0),(1,0,0),h-bot,W,W,k.r.choice((0,3,5)),ch=.12)
def run(k,x0,x1,z0,z1,along,step=12.5,first=3):
    planks(k,x0,x1,z0,z1,'z' if along=='x' else 'x')
    A=along=='x'
    a0,a1=(x0,x1) if A else (z0,z1); b0,b1=(z0,z1) if A else (x0,x1)
    q=a0+first; P=[]
    while q<=a1-1: P.append(q); q+=step
    for p in P:
        for b in(b0-.35,b1+.35):bpost(k,*( (p,b) if A else (b,p)))
        mid=((p,-1.4,(b0+b1)/2) if A else ((b0+b1)/2,-1.4,p)); k.box(mid,(0,0,1) if A else (1,0,0),(0,1,0),b1-b0,1.3,1.1,5)
    for b in(b0-.1,b1+.1):
        for y,h in((-1.0,1.0),(-3.1,.9)):
            c=(a0+a1)/2; k.box((c,y,b) if A else (b,y,c),(1,0,0) if A else (0,0,1),(0,1,0),a1-a0,h,.6,5 if y>-2 else 6)
def barrel(k,c,ax,h=3.6,r=1.35):
    n=len(k.f['Wood']),len(k.f['Metal']); k.lathe((0,-h/2,0),[(0,.1),(r*.74,.1),(r*.74,0),(r*.82,0),(r*.95,h*.25),(r,h*.5),(r*.95,h*.75),(r*.82,h),(r*.74,h),(r*.74,h-.1),(0,h-.1)],14,2,'Wood',True,True)
    for y,q in((.06,.85),(.3,.975),(.64,.975),(.88,.85)):k.lathe((0,h*(y-.5),0),[(r*q+.0,0),(r*q+.05,0),(r*q+.05,.24),(r*q,.24)],14,IRON)
    M=Matrix.Rotation(math.pi/2,3,'X') if ax else Matrix.Identity(3)
    for g,m in zip(('Wood','Metal'),n):k.f[g][m:]=[([M@p+V(c) for p in pts],uv,s) for pts,uv,s in k.f[g][m:]]
def crate(k,x,y,z,s):
    k.box((x,y+s/2,z),(1,0,0),(0,0,1),s-.2,s-.2,s-.2,1,ch=.02)
    for a in(-1,1):
        for b in(-1,1):
            for ax,v in(((0,1,0),(a*s/2,s/2,b*s/2)),((1,0,0),(0,s/2+a*s/2,b*s/2)),((0,0,1),(a*s/2,s/2+b*s/2,0))):k.box((x+v[0],y+v[1],z+v[2]),ax,(1,0,0) if ax!=(1,0,0) else (0,1,0),s+.45 if ax[1] else s-.45,.45,.45,5,ch=.04)
    for q in(-1,1):k.beam((x-s*.42,y+s*.08,z+q*s/2),(x+s*.42,y+s*.92,z+q*s/2),.4,.2,6)
def cage(k,x,y,z,s):  # lentera: pusat kaca (x,y,z), tinggi kaca 1.2*s
    b=.5*s
    k.box((x,y-.68*s,z),(1,0,0),(0,0,1),1.25*s,1.25*s,.18*s,IRON,'Metal'); k.box((x,y+.68*s,z),(1,0,0),(0,0,1),1.2*s,1.2*s,.14*s,IRON,'Metal')
    for i in(-1,1):
        for j in(-1,1):k.beam((x+i*b,y-.62*s,z+j*b),(x+i*b,y+.62*s,z+j*b),.12*s,.12*s,IRON,'Metal')
    k.lathe((x,y+.75*s,z),[(1.12*s,0),(.42*s,.42*s),(.3*s,.6*s),(.0,.66*s)],4,IRON,smooth=False)

def info(objs):
    r={}
    for o in objs:
        c=[(v.co.x,v.co.z,-v.co.y) for v in o.data.vertices]; lo=[min(p[i] for p in c) for i in range(3)]; hi=[max(p[i] for p in c) for i in range(3)]
        r[o.name]=dict(size=[round(hi[i]-lo[i],4) for i in range(3)],center=[round((hi[i]+lo[i])/2,4) for i in range(3)],tris=len(o.data.polygons))
    return r
def export(name):
    i=info([o for o in bpy.data.objects if o.type=='MESH']); json.dump(i,open(f'{SCR}/{name}.json','w')); print(name,sum(q['tris'] for q in i.values()),{a:b['tris'] for a,b in i.items()})
    bpy.ops.file.pack_all(); bpy.ops.export_scene.gltf(filepath=f'{OUT}/{name}.glb',export_format='GLB',export_apply=True,export_tangents=False)
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/{name}.blend')
def gpu(sc):   # render di kartu grafis; tanpa ini Cycles memakai CPU dan jauh lebih lama. GPU=0 = paksa CPU
    if __import__('os').environ.get('GPU')=='0':return
    p=bpy.context.preferences.addons['cycles'].preferences
    for kind in('OPTIX','CUDA','HIP','ONEAPI','METAL'):
        try:p.compute_device_type=kind;p.get_devices()
        except Exception:continue
        on=[d for d in p.devices if d.type==kind]
        if on:
            for d in p.devices:d.use=d.type==kind
            sc.cycles.device='GPU';sc.render.use_persistent_data=True;print('RENDER',kind,on[0].name);return
    print('RENDER CPU')

def shots(name,cams,water=None,res=(1300,720),sun=(.75,-.35,.5)):
    sc=bpy.context.scene
    if water is not None:
        bpy.ops.mesh.primitive_plane_add(size=3000,location=(0,0,water));w=bpy.context.object;m=bpy.data.materials.new('w');m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.02,.13,.28,1);b.inputs['Roughness'].default_value=.25;w.data.materials.append(m)
    W=bpy.data.worlds.new('W');sc.world=W;W.use_nodes=True;g=W.node_tree.nodes['Background'];g.inputs[0].default_value=(.42,.66,.95,1);g.inputs[1].default_value=.95
    l=bpy.data.lights.new('s','SUN');l.energy=3.4;l.angle=.01;l.color=(1,.96,.88);lo=bpy.data.objects.new('s',l);lo.rotation_euler=sun;sc.collection.objects.link(lo)
    cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.clip_end=4000
    sc.render.engine='CYCLES';gpu(sc);sc.cycles.samples=int(__import__("os").environ.get("SPP","16"));sc.cycles.use_denoising=True;sc.cycles.denoising_use_gpu=sc.cycles.device=="GPU";sc.render.resolution_x,sc.render.resolution_y=res;sc.view_settings.view_transform='Standard'
    for i,(p,t,f) in enumerate(cams):
        P=V((p[0],-p[2],p[1]));Q=V((t[0],-t[2],t[1]));cam.location=P;cam.rotation_euler=(Q-P).to_track_quat('-Z','Y').to_euler();cam.data.lens=f;sc.render.filepath=f'{SCR}/{name}{i}.png';bpy.ops.render.render(write_still=True)
