# Model pulau Main Game dari Config/Plans/<Nama>Plan (dipakai semua pulau; aturan: vault Island_SOP bagian 4).
# Jalankan: blender --background --python island_model.py -- <folder keluar> <folder kerja: *.py + tex2/> <folder Config> <Id prefab> <Nama plan> [shot|check|around] (around = 8 arah dari geladak kapal, Island_SOP 2.3)
# Koordinat = relatif pusat permukaan tanah pulau. Balok plan tetap menjadi kolisi & inti yang terlihat (World/PlanCore);
# mesh membungkusnya. Pasang di Studio: assets/generators/Island.luau.
import sys; AV=sys.argv[sys.argv.index('--')+1:]; sys.path.insert(0,AV[1])
exec(open(f'{AV[1]}/common.py',encoding='utf8').read())
import luau_config
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
CONF,ID,NAME=AV[2:5];MODE=AV[5] if len(AV)>5 else ''
def lib(blend,names):
    with bpy.data.libraries.load(f'{OUT}/{blend}.blend') as (a,b):b.objects=[n for n in a.objects if n in names]
    return {o.name:o for o in b.objects if o}
AO=lib('AO_PalmTall',('Palm_Fronds','Palm_TrunkAndCoconuts'));FROND=AO['Palm_Fronds']
dark=mat('Rock',0);dark.name='RockDark';nt=dark.node_tree;b=nt.nodes['Principled BSDF'];src=b.inputs['Base Color'].links[0].from_socket
mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;mx.inputs[7].default_value=(.72,.72,.70,1);nt.links.new(src,mx.inputs[6]);nt.links.new(mx.outputs[2],b.inputs['Base Color'])
MATS.update(RockDark=dark,Bark=AO['Palm_TrunkAndCoconuts'].data.materials[0])
# tema: tekstur batu pengganti (hanya warnanya) + warna pengali; harus sama dengan THEMES di generators/Island.luau
THEMES=dict(T1_MossyHollow=dict(Rock='FortMossRock',tint=dict(Rock=(.98,1,1),RockDark=(.76,.80,.80),Grass=(.80,.80,.72),Sand=(.84,.82,.78),Bark=(.62,.60,.58))))
THEMES['T1_OldCampsite']=THEMES['T1_MossyHollow']
exec(open(f'{AV[1]}/natural_rock.py',encoding='utf8').read())   # crag(): semua batu yang berdiri
# bentuk khas satu pulau: source/island_extra_<Nama plan>.py (dijalankan di ruang nama ini). SPECIAL[nama balok] = f(k, b);
# FINISH = f() sesudah semua balok; HIDDEN_EXTRA = balok tanpa inti (samakan dengan Core.Hidden di IslandPlansConfig);
# DECOR_LIBS[nama .blend] = nama objek tanaman untuk pratinjau; boleh mengisi THEMES[ID] dan MATS (bahan baru).
import os
SPECIAL={};FINISH=[];HIDDEN_EXTRA=set();DECOR_LIBS={};EXTRA=f'{AV[1]}/island_extra_{NAME}.py'
if os.path.exists(EXTRA):exec(compile(open(EXTRA,encoding='utf8').read(),EXTRA,'exec'))
TH=THEMES.get(ID)
if TH:
    def tex(n):
        i=bpy.data.images.load(f'{TX}{n}.png');i.colorspace_settings.name='sRGB' if n.endswith('Color') else 'Non-Color';return i
    MATS['Bark']=MATS['Rock'].copy();MATS['Bark'].name='Bark'
    for n in MATS['Bark'].node_tree.nodes:
        if n.type=='TEX_IMAGE':n.image=tex(TH.get('Bark','AO_CoastalBark')+'_'+n.image.filepath.replace('\\','/').split('_')[-1][:-4].split('.')[0])
    for g,c in TH['tint'].items():
        m=MATS[g];nt=m.node_tree;b=nt.nodes['Principled BSDF'];l=b.inputs['Base Color'].links[0].from_node
        if g=='RockDark':l.inputs[7].default_value=(*c,1);l=l.inputs[6].links[0].from_node
        else:
            mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;mx.inputs[7].default_value=(*[q**2.2 for q in c],1)
            nt.links.new(l.outputs[0],mx.inputs[6]);nt.links.new(mx.outputs[2],b.inputs['Base Color'])
        if g.startswith('Rock'):l.image=tex(TH['Rock']+'_Color')
PLAN=luau_config.load(f'{CONF}/Plans/{NAME}Plan.luau');BL=PLAN['Blocks'];CFG=luau_config.load(CONF+'/WorldConfig.luau')
GR=next(p['Size'] for pool in CFG['Map']['Prefabs'].values() for p in pool if p['Id']==ID)
BEACON=V(PLAN['Places']['Beacon']['Position'])
KS={};WOODTOP=(TH or {}).get('WoodTop','Grass')   # selimut di punggung kayu raksasa
def ks(c):
    if c not in KS:KS[c]=K(c,sum(map(ord,c)))
    return KS[c]
def rot(y):return Matrix.Rotation(math.radians(y or 0),3,'Y')
SCALE=dict(Rock=26.,RockDark=26.,Grass=14.,Sand=16.)
def stone(k,c,yaw,h,ch=.3,g='Rock'):
    n=len(k.f[g]);block(k,g,-h[0],h[0],-h[1],h[1],-h[2],h[2],0,min(ch,min(h)*.6),SCALE[g]);R=rot(yaw);c=V(c)
    k.f[g][n:]=[([R@p+c for p in q],u,s) for q,u,s in k.f[g][n:]]
def area(p):   # satu mesh per wilayah, supaya yang jauh tidak ikut digambar
    if 'CELL' in globals():   # pulau besar (Tipe 2 ke atas): kisi 3 x 3, batasnya CELL di island_extra
        return ('Front','Mid','Back')[(p.z>-CELL[1])+(p.z>CELL[1])]+('Left','Center','Right')[(p.x>-CELL[0])+(p.x>CELL[0])]
    if abs(p.x)<34 and abs(p.z)<34:return 'Center'
    return ('Back' if p.z>0 else 'Front')+('Right' if p.x>0 else 'Left')
# batu: pelat besar berlapis dengan bevel tebal (Ref_World 03). Lapisan atas tidak boleh lebih kecil dari inti (0,2).
LEVELS={0.}|{round(b['Position'][1]+b['Size'][1],2) for b in BL if b.get('Tone') in('Sand','Grass')}
def strata(k,b,top,g):   # HANYA dinding teras & tepi air; batu yang berdiri wajib crag() (natural_rock.py)
    r=k.r;p=V(b['Position']);W,_,D=b['Size'];yaw=b.get('Yaw') or 0;R=rot(yaw);base=p.y;y1=top;long=max(W,D);ax=0 if W>=D else 2;first=True
    while y1>base+.1:
        t=(r.uniform(2.2,3.6) if first else r.uniform(4.5,8.5)) if top>5.2 else 99   # lapisan tak seragam: batu alam, bukan tembok bata
        y0=y1-t
        while any(abs(y0-l-q)<.15 for l in LEVELS for q in(.02,-1.2)):y0-=.3   # sambungan batu tidak menempel di permukaan pasir
        if y0<max(base,-3.5)+2.2:y0=base
        e=r.uniform(.02,.1) if first else r.uniform(.3,.95)
        n=1 if long<24 else 2;cuts=[0]+sorted((i+r.uniform(-.22,.22))/n for i in range(1,n))+[1]
        for a,q in zip(cuts,cuts[1:]):
            L=(W,D)[ax//2]+2*e;lo,hi=-L/2+L*a+(.05 if a else 0),-L/2+L*q-(.05 if q<1 else 0);o=V((0,0,0));o[ax]=(lo+hi)/2;s=e+r.uniform(-.0,.12)
            h=[W/2+s,(y1-y0)/2,D/2+s];h[ax]=(hi-lo)/2
            stone(k,R@o+V((p.x,(y0+y1)/2,p.z)),yaw,h,.34,g)
        y1=y0;first=False
def grass(k,b,top,thick,out):
    p=V(b['Position']);W,_,D=b['Size'];stone(k,(p.x,top-thick/2,p.z),b.get('Yaw'),(W/2+out,thick/2,D/2+out),.24,b.get('Tone') if b.get('Tone') in('Grass','Sand') else 'Rock')
exec(open(f'{AV[1]}/natural_slope.py',encoding='utf8').read())   # incline(): tanjakan alami, bukan tangga
def merged(rects,out,cut=1.3):   # gabungan persegi (x,z,w,d,yaw) -> garis tepi; sudutnya dipotong sedikit
    co=[];ed=[]
    for x,z,w,d,yaw in rects:
        R=rot(yaw);n=len(co)
        for a,c in((-1,-1),(1,-1),(1,1),(-1,1)):
            q=R@V((a*(w/2+out),0,c*(d/2+out)));co.append(Vector((q.x+x,q.z+z)))
        ed+=[(n+i,n+(i+1)%4) for i in range(4)]
    def inside(p):
        for x,z,w,d,yaw in rects:
            q=rot(yaw).transposed()@V((p.x-x,0,p.y-z))
            if abs(q.x)<w/2+out and abs(q.z)<d/2+out:return True
    P,_,F,*_=delaunay_2d_cdt(co,ed,[],0,1e-4);E={}
    for f in F:
        if not inside(sum((P[i] for i in f),Vector((0,0)))/len(f)):continue
        for a,b in zip(f,f[1:]+f[:1]):
            if (b,a) in E:del E[b,a]
            else:E[a,b]=1
    nxt={};loops=[]
    for a,b in E:nxt.setdefault(a,[]).append(b)
    while nxt:
        s=next(iter(nxt));L=[];c=s
        while c in nxt:
            L.append(P[c]);t=nxt[c].pop()
            if not nxt[c]:del nxt[c]
            c=t
            if c==s:break
        area=sum(a.x*b.y-b.x*a.y for a,b in zip(L,L[1:]+L[:1]))/2
        if abs(area)<14 and area<0:continue   # lubang sempit di antara pelat ditutup
        L=[p for i,p in enumerate(L) if (p-L[i-1]).length>.05]
        L=[p for i,p in enumerate(L) if abs((p-L[i-1]).normalized().cross((L[(i+1)%len(L)]-p).normalized()))>.02]
        R_=[]
        for i,p in enumerate(L):
            for q in(L[i-1],L[(i+1)%len(L)]):d=q-p;R_.append(p+d.normalized()*min(cut,d.length*.4))
        loops.append(R_)
    return loops
def inset(L,e):   # geser garis tepi ke dalam sejauh e (wilayah di kiri arah garis)
    r=[]
    for i,p in enumerate(L):
        a=(p-L[i-1]).normalized();b=(L[(i+1)%len(L)]-p).normalized();n=Vector((-a.y,a.x))+Vector((-b.y,b.x));r.append(p+n*(e*2/max(n.length_squared,1)))
    return r
def sheet(k,g,loops,y0,y1,ch):   # hamparan utuh: atas rata tanpa sambungan, tepi tebal berbevel
    sc=SCALE[g];top=[inset(L,ch) for L in loops]
    def cap(LS,y,n):
        co=[p for L in LS for p in L];ed=[];s=0
        for L in LS:ed+=[(s+i,s+(i+1)%len(L)) for i in range(len(L))];s+=len(L)
        def inside(p):return sum((co[a].y>p.y)!=(co[b].y>p.y) and p.x<(co[b].x-co[a].x)*(p.y-co[a].y)/(co[b].y-co[a].y)+co[a].x for a,b in ed)%2
        P,_,F,*_=delaunay_2d_cdt(co,ed,[],0,1e-4)
        for f in F:
            if inside(sum((P[i] for i in f),Vector((0,0)))/len(f)):k.face(g,[V((P[i].x,y,P[i].y)) for i in f],[(P[i].x/sc,P[i].y/sc) for i in f],V((0,n,0)))
    cap(top,y1,1)
    if y0>-13:cap(loops,y0,-1)
    for L,T in zip(loops,top):
        u=0
        for i in range(len(L)):
            j=(i+1)%len(L);d=L[j]-L[i];n=V((d.y,0,-d.x)).normalized();w=u+d.length
            at=lambda q,y:V((q.x,y,q.y))
            k.face(g,[at(L[i],y0),at(L[j],y0),at(L[j],y1-ch),at(L[i],y1-ch)],[(u/sc,y0/sc),(w/sc,y0/sc),(w/sc,(y1-ch)/sc),(u/sc,(y1-ch)/sc)],n)
            k.face(g,[at(L[i],y1-ch),at(L[j],y1-ch),at(T[j],y1),at(T[i],y1)],[(u/sc,(y1-ch)/sc),(w/sc,(y1-ch)/sc),(w/sc,(y1+ch*.4)/sc),(u/sc,(y1+ch*.4)/sc)],n+V((0,1,0)));u=w
def beach():   # pasir = hamparan seperti rumput (Island_SOP 1): semua balok pasir setinggi sama menyatu, di atas kaki batu
    lv={0.:[(0,0,GR[0],GR[2],0)]}
    for b in BL:
        if b.get('Tone')=='Sand':lv.setdefault(round(b['Position'][1]+b['Size'][1],2),[]).append((b['Position'][0],b['Position'][2],b['Size'][0],b['Size'][2],b.get('Yaw') or 0))
    for y,r in lv.items():
        k=ks('Ground' if y==0 else 'Shore')
        sheet(k,'Sand',merged(r,.5),y-1.2,y+.02,.24);sheet(k,'Rock',merged(r,.06),-14,y-1.1,.1)
    q=[p for f in ks('Ground').f['Sand'] for p in f[0]];print('ANCHOR_CENTER',[round((min(p[i] for p in q)+max(p[i] for p in q))/2,3) for i in range(3)])
def trunk(k,P):   # P = ruas plan; batang palem raksasa bergelang, pangkal melebar
    base=V(P[0]['Position']);pts=[base-V((0,1,0))]+[V(b['Position'])+V((0,b['Size'][1]/2,0)) for b in P];e=P[-1];pts.append(V(e['Position'])+V((0,e['Size'][1]+.4,0)));rad=[b['Size'][0]*.53 for b in P]
    H=pts[-1].y-pts[0].y
    def at(t):   # kurva halus melalui titik ruas
        y=pts[0].y+H*t;i=max(1,next((i for i,p in enumerate(pts) if p.y>=y-1e-6),len(pts)-1));a,b=pts[i-1],pts[i];u=(y-a.y)/(b.y-a.y);u=u*u*(3-2*u)*.5+u*.5;q=a.lerp(b,u);q.y=y;return q
    N=12;m=round(H/1.7);rings=[];phase=k.r.uniform(0,6)
    for i in range(m+1):
        for q in((0,1) if 0<i<m else (0,)):
            t=i/m;h=H*t;rr=rad[0]+(rad[-1]-rad[0])*t;c=at(t);ring=[]
            for s in range(N):
                a=2*math.pi*s/N;fl=math.exp(-h/2.6)*(.55+.4*math.cos(5*a+phase));w=rr*(1.09 if q==0 and i else .93)+rr*max(fl,0)
                ring.append(c+V((math.cos(a)*w,0 if q==0 else .05,math.sin(a)*w)))
            rings.append((ring,h+(0 if q==0 else .05)))
    for (A,a),(B,c) in zip(rings,rings[1:]):
        for s in range(N):
            j=(s+1)%N;q=[A[s],A[j],B[j],B[s]];mid=sum(q,V())/4;cen=(sum(A,V())+sum(B,V()))/(2*N);u0,u1=(s%6)/6*.72+.02,(s%6+1)/6*.72+.02
            k.face('Bark',q,[(u0,a/7+.12),(u1,a/7+.12),(u1,c/7+.12),(u0,c/7+.12)],mid-cen+V((0,.0,0)),c-a>.2)
    return pts[-1]
def crown(name,c,size,yaw):   # tajuk: dua lapis pelepah kit AO
    out=[]
    for i,(s,y,dy) in enumerate(((1,0,0),(.8,33,.9))):
        o=bpy.data.objects.new(f'{name}{"AB"[i]}_Fronds',FROND.data.copy());o.data.name=o.name;bpy.context.scene.collection.objects.link(o);f=size*s
        M=Matrix.Translation((c.x,-c.z,c.y+dy))@Matrix.Rotation(math.radians(yaw+y),4,'Z')@Matrix.Scale(f,4)@Matrix.Translation((-2.5,-.1,-21.2));o.data.transform(M);out.append(o)
    k=ks(name)
    for i in range(5):   # kelapa
        a=2*math.pi*i/5+.4;q=c+V((math.cos(a)*size*.75,-size*.55,math.sin(a)*size*.75));n=8;R=size*.42
        for v in range(4):
            for h in range(n):
                P=[q+V((math.cos(2*math.pi*x/n)*math.sin(math.pi*w/4),-math.cos(math.pi*w/4),math.sin(2*math.pi*x/n)*math.sin(math.pi*w/4)))*R for x,w in((h,v),(h+1,v),(h+1,v+1),(h,v+1))]
                if v==0:P=[P[0],P[2],P[3]]
                if v==3:P=P[:3]
                m=sum(P,V())/len(P)-q;k.face('Bark',P,[(.86+.05*math.sin(j),.75+.05*math.cos(j)) for j in range(len(P))],m,True)
# kayu raksasa (Hutan Berkabut): kolisinya balok, mesh-nya organik; tanpa inti kecuali batang berongga
def skin(k,g,rings,su,closed=True,out=None,smooth=True):   # rings = [(titik, v)], su = panjang satu ubin; out(titik tengah) = arah luar
    for (A,a),(B,c) in zip(rings,rings[1:]):
        n=len(A);u=0
        for s in range(n if closed else n-1):
            j=(s+1)%n;w=max((A[j]-A[s]).length,(B[j]-B[s]).length);q=[A[s],A[j],B[j],B[s]];mid=sum(q,V())/4
            if min((q[i]-q[i-1]).length for i in range(4))>1e-4:k.face(g,q,[(u/su,a/su),((u+w)/su,a/su),((u+w)/su,c/su),(u/su,c/su)],out(mid),smooth)
            u+=w
def resample(P,n):   # titik berjarak rata di sepanjang garis patah
    L=[0]
    for a,b in zip(P,P[1:]):L.append(L[-1]+math.dist(a,b))
    r=[]
    for i in range(n):
        d=L[-1]*i/(n-1);j=max(1,next((q for q,l in enumerate(L) if l>=d-1e-6),len(L)-1));t=(d-L[j-1])/(L[j]-L[j-1]);r.append(tuple(P[j-1][q]+(P[j][q]-P[j-1][q])*t for q in(0,1)))
    return r
def log(walls,roof):   # batang rebah berongga sepanjang sumbu Z
    k=ks('Log');cx=roof['Position'][0];W=walls[0];zc=W['Position'][2];half=W['Size'][2]/2;floor=-1.2
    side=[(10.3,floor),(10.7,4),(10.6,9),(9.95,14.3),(8.1,18.1),(4.2,19.3),(0,19.6)];ins=[(6.25,floor),(6.2,5),(5.9,9.2),(4.7,11.6),(2.5,12.2),(0,12.35)]
    N=45;full=lambda P:resample(P+[(-x,y) for x,y in P[-2::-1]],N);O,I_=full(side),full(ins);r=k.r;ph=[r.uniform(0,6) for _ in range(4)]
    def bump(i,z):return .32+.2*math.sin(i*1.9+ph[0]+.05*z)+.22*math.sin(i*.75+ph[1]-.07*z)+.1*math.sin(z*.4+ph[2]+i*.3)
    end=[[1.2+1.3*math.sin(i*.9+ph[e])+1.1*math.sin(i*2.3+ph[e+1]) for i in range(N)] for e in(0,1)]
    for e in end:
        for i in range(N):e[i]=max(e[i],.35) if abs(i-N//2)<N*.32 else .35+max(e[i],0)*.25
    M=20;OR=[];IR=[]
    for m in range(M+1):
        t=m/M;o=[];q=[]
        for i in range(N):
            z=-half-end[0][i]+(2*half+end[0][i]+end[1][i])*t;x,y=O[i];n=V((x,(y-8)*.9,0)).normalized();b=bump(i,z);o.append(V((cx+x+n.x*b,y+n.y*b*(y>1),zc+z)));x,y=I_[i];q.append(V((cx+x,y-.12*(i%2)*(y>8),zc+z)))
        OR.append((o,t*2*half));IR.append((q,t*2*half))
    c=V((cx,8,0));flat=lambda s:(lambda p:V((p.x-cx,p.y-6,0))*s)
    skin(k,'Bark',OR,9,False,flat(1));skin(k,'Bark',IR,9,False,flat(-1))
    for e,(o,q) in enumerate(((OR[0][0],IR[0][0]),(OR[-1][0],IR[-1][0]))):skin(k,'Bark',[(o,0),(q,3.4)],9,False,lambda p,e=e:V((0,0,(-1,1)[e])),False)
    G=[]   # selimut lumut di punggung batang, tepinya tidak rata
    for m in range(1,M):
        o,v=OR[m];lo=N//2-round(8+2.2*math.sin(m*.8+ph[3])+1.4*math.sin(m*1.9));hi=N//2+round(8+2.4*math.sin(m*.7+ph[1])+1.3*math.sin(m*2.2));row=[]
        for i in range(N//2-13,N//2+14):
            inside=min(i-lo,hi-i);p=o[i];n=V((p.x-cx,(p.y-8)*.9,0)).normalized();row.append(p+n*(.45 if inside>=1 and 1<m<M-1 else -.35))
        G.append((row,v))
    skin(k,WOODTOP,G,14,False,flat(1))
def stump(B):   # tunggul raksasa yang patah
    k=ks('Stump');b=B[0];c=V((b['Position'][0],0,b['Position'][2]));N=36;r=k.r;ph=[r.uniform(0,6) for _ in range(4)];yaw=math.radians(b.get('Yaw') or 0);peaks=[(q['Position'][0]-c.x,q['Position'][2]-c.z,q['Position'][1]+q['Size'][1]) for q in B[2:]]
    A=[2*math.pi*i/N for i in range(N)];low=B[1]['Position'][1]+B[1]['Size'][1]
    def rim(a):
        h=low+1.2*math.sin(5*a+ph[0])+1.4*math.sin(9*a+ph[1])
        for x,z,y in peaks:
            d=abs((a-math.atan2(z,x)+math.pi)%(2*math.pi)-math.pi);h=max(h,low+(y-low+1)*math.exp(-(d/.55)**2)+.8*math.sin(11*a+ph[2]))
        return h
    def rad(a,y):
        s=a+yaw;box=1/(abs(math.cos(s)/10.4)**4+abs(math.sin(s)/9.9)**4)**.25;t=min(max(y/27,0),1);R_=box*(1-t)+9.7*t-max(y-27,0)*.075
        return R_+.45*math.sin(9*a+ph[0]+y*.02)+.3*math.sin(17*a+ph[1])+max(0,1.1+1.3*math.cos(6*a+ph[2]))*math.exp(-max(y,0)/3.4)
    rows=[];M=16
    for m in range(M+1):
        t=(m/M)**1.25;rows.append(([c+V((math.cos(a)*rad(a,y),y,math.sin(a)*rad(a,y))) for a in A for y in [-1.5+(rim(a)+1.5)*t]],(TH or {}).get('StumpV',58)*t))
    ax=lambda s:(lambda p:V((p.x-c.x,0,p.z-c.z))*s)
    skin(k,'Bark',rows,10,True,ax(1))
    top=rows[-1][0];q=[c+V(((p.x-c.x)*.74,p.y-.9,(p.z-c.z)*.74)) for p in top];d=[c+V(((p.x-c.x)*.62,low-7,(p.z-c.z)*.62)) for p in top]
    skin(k,'Bark',[(top,0),(q,2.4)],10,True,lambda p:V((0,1,0)),False);skin(k,'Bark',[(q,0),(d,9)],10,True,ax(-1));k.face(WOODTOP,d,[(p.x/14,p.z/14) for p in d],V((0,1,0)))
    for a,y,L,w in((2.6,31,8,1.7),(5.4,24,6.5,1.5),(1.2,36,5,1.2)):   # pangkal dahan yang patah
        o=c+V((math.cos(a)*7.5,y,math.sin(a)*7.5));dr=V((math.cos(a),.55,math.sin(a))).normalized();s=dr.cross(V((0,1,0))).normalized();u=s.cross(dr);R_=[]
        for i in range(5):
            t=i/4;R_.append(([o+dr*(L*t)+V((0,1.2*t*t,0))+(s*math.cos(2*math.pi*j/9)+u*math.sin(2*math.pi*j/9))*w*(1.25-.6*t+.08*(j%2)) for j in range(9)],L*t))
        cen=[sum(x[0],V())/9 for x in R_];skin(k,'Bark',R_,8,True,lambda p:p-min(cen,key=lambda q:(q-p).length));e=R_[-1][0];k.face('Bark',e,[(p.x/8,p.y/8) for p in e],dr)
def root(k,b):   # akar: melengkung, menipis dan menyelam ke tanah di ujungnya
    W,H,L=b['Size'];R=rot(b.get('Yaw'));p=V(b['Position']);r=k.r
    if W>L:R=R@rot(90);W,L=L,W
    if H<2.5:   # akar rendah: satu untai pipih yang bisa diinjak
        n=9;M=9;ph=r.uniform(0,6);rings=[]
        for m in range(M+1):
            z=-L/2-1.6+(L+3.2)*m/M;f=min(max((L/2+1.6-abs(z))/(1.6+L*.16),0),1);f=f*f*(3-2*f);w=W/2*(.42+.62*f);h=H*(.05+.95*f**.7);P=[]
            for i in range(n):
                a=math.pi*i/(n-1);x,y=math.cos(a),math.sin(a);P.append(R@V((math.copysign(abs(x)**.5,x)*w+math.sin(z*.28+ph)*.12,y**.5*h if y>0 else 0,z))+p)
            rings.append((P,z))
        skin(k,'Bark',rings,8,False,lambda q:q-p-R@V((0,H*.25,(R.transposed()@(q-p)).z)))
        for (A,_),(B,_) in zip(rings,rings[1:]):k.face('Bark',[A[0],A[-1],B[-1],B[0]],[(0,0),(.3,0),(.3,.3),(0,.3)],V((0,-1,0)))   # alas: terlihat bila akarnya melewati bibir teras
        return
    def tube(C,rad,n=8,su=6):   # untai bulat beralur menyusuri titik C
        rings=[];v=0;ph=r.uniform(0,6)
        for i,c in enumerate(C):
            d=(C[min(i+1,len(C)-1)]-C[max(i-1,0)]).normalized();a=d.cross(V((0,1,0)));a=a.normalized() if a.length>.05 else V((1,0,0));b=a.cross(d);v+=(c-C[i-1]).length if i else 0
            rings.append(([c+(a*math.cos(2*math.pi*q/n)+b*math.sin(2*math.pi*q/n))*rad[i]*(1+.09*math.cos(3*2*math.pi*q/n+ph+i*.25)) for q in range(n)],v))
        cs=[(sum(x[0],V())/n) for x in rings];skin(k,'Bark',rings,su,True,lambda q:q-min(cs,key=lambda c:(c-q).length))
        for (Q,_),d in((rings[0],C[0]-C[1]),(rings[-1],C[-1]-C[-2])):k.face('Bark',Q,[(q.x/su,q.z/su) for q in Q],d)
        return rings
    M=13;top=None
    # untai: (geser x, tinggi puncak, jari-jari, panjang ekor, arah ekor, letak puncak)
    S=((0,H-W*.27,W*.31,4.2,.6,-.08),(-W*.27,H*.66,W*.27,5.6,-1.9,.16),(W*.27,H*.72,W*.26,5.2,1.8,-.2),(0,H*.40,W*.36,3.0,-.8,.05),(0,H*.12,W*.42,2.2,.5,0))
    for q,(x0,hy,rr,tail,splay,pk) in enumerate(S):
        ph=r.uniform(0,6);C=[];rad=[]
        for m in range(M+1):
            u=2*m/M-1;z=u*(L/2+tail);e=(u-pk)/(1-pk) if u>pk else (pk-u)/(1+pk)
            y=-1.0+(hy+1.0)*(1-e**(3.4 if q in(0,3) else 6 if q==4 else 2.7));out=max(abs(z)-L*.36,0)/(tail+L*.14)
            x=x0*(1-.25*out)+math.sin(u*3.1+ph)*W*.07+splay*out**1.6*(1 if u>0 else -.8);C.append(R@V((x,y,z))+p);rad.append(rr*(1-.52*e**2.5)*(1+.06*math.sin(u*9+ph)))
        t=tube(C,rad);top=(C,rad) if q==0 else top
    C,rad=top;G=[]   # lumut hanya di punggung untai teratas
    for m in range(3,M-2):
        a=(C[m+1]-C[m-1]).cross(V((0,1,0))).normalized();w=rad[m]*(.62+.2*math.sin(m*1.7));edge=m in(3,M-3);at=C[m].lerp(C[m+(1 if m==3 else -1)],.75) if edge else C[m]
        G.append(([at+a*(w*o)+V((0,math.sqrt(max(rad[m]**2-(w*o)**2,0))+(-.55 if edge or abs(o)==1 else .32),0)) for o in(-1,-.86,-.4,.4,.86,1)],m*1.4))
    skin(k,WOODTOP,G,14,False,lambda q:V((0,1,0)))
# ---------- susun ----------
if any(b['Name']=='LogRoof' for b in BL):log([b for b in BL if b['Name']=='LogWall'],next(b for b in BL if b['Name']=='LogRoof'))
if any(b['Name']=='Stump' for b in BL):stump([b for b in BL if b['Name']=='Stump'])
beach();i=0;palms=0
while i<len(BL):
    b=BL[i];n=b['Name'];p=V(b['Position']);top=p.y+b['Size'][1]+.02;t=b.get('Tone');k=ks(area(p))
    if n in SPECIAL:SPECIAL[n](k,b)
    elif n=='PalmTrunk':
        P=[b]+[q for q in BL[i+1:i+5]];palms+=1;name=f'Palm{palms}';c=trunk(ks(name),P);crown(name,c,1.35+P[0]['Size'][0]*.16,palms*50)
    elif n in('Root','LowRoot'):root(ks('Roots'),b)
    elif b.get('Shape')=='Ramp':incline(k,b)
    elif t=='Sand':pass   # sudah jadi satu di beach()
    elif n=='Pad':grass(k,b,top,b['Size'][1]+.4,.3)
    elif t=='Grass':
        q=dict(b);strata(k,q,top-1.38,'Rock');grass(k,b,top,1.42,.62)
    elif t in('Rock','RockLight','RockDark'):
        tall=n in('Peak','Corner','BendRock','Boulder');q=ks('Peak') if n=='Peak' else k;green=tall and n!='Boulder' and top>5
        g='RockDark' if t=='RockDark' else 'Rock'
        if tall:crag(q,b,top,g,green)
        else:strata(q,b,top,g)
    i+=1
for f in FINISH:f()
# batu pijakan dari ujung tangga ke Beacon
k=ks('Path')
for b in BL:
    if b.get('Shape')!='Ramp' or abs(b['Position'][1]+b['Size'][1]-BEACON.y)>.3:continue
    a=rot(b.get('Yaw'))@V((0,0,b['Size'][2]/2+2.6))+V(b['Position']);a.y=BEACON.y;d=BEACON-a;n=int((d.length-6.5)/3.3)
    for j in range(max(n,0)):
        q=a+d.normalized()*(j*3.3)+V((k.r.uniform(-.5,.5),0,k.r.uniform(-.5,.5)))
        if any(x['Name'] in('Boulder','Root','LowRoot') and math.hypot(x['Position'][0]-q.x,x['Position'][2]-q.z)<5 for x in BL):continue
        stone(k,q+V((0,-.12,0)),math.degrees(math.atan2(d.x,d.z))+k.r.uniform(-12,12),(k.r.uniform(1.5,2.1),.28+.04*(j%2),k.r.uniform(1.1,1.4)),.1)
for k in KS.values():   # alas yang tidak pernah terlihat dibuang
    for g in k.f:k.f[g]=[f for f in k.f[g] if max(p.y for p in f[0])>-13.6]
    k.done()
# ---------- pemeriksaan: mesh + inti (sama dengan World/IslandLayout) ----------
exec(open(f'{AV[1]}/zfight.py',encoding='utf8').read())
C=luau_config.load(CONF+'/IslandPlansConfig.luau')['Core'] if False else dict(Inset=.2,MinSize=1,RampDrop=1.2,Hidden=('Pad','PalmTrunk','PalmTrunkTop','PalmLeaves','SmallPalmTrunk','SmallPalmTrunkTop','SmallPalmLeaves','Root','LowRoot','Stump','TreeTrunk','TreeLeaves','Peak','Corner','BendRock','Boulder',*HIDDEN_EXTRA))
IN=C['Inset'];BOX=[game_box('inti:Ground',(0,-GR[1]/2,0),[q-2*IN for q in GR])]
for b in BL:
    p,q=b['Position'],b['Size'];sh=b.get('Shape')
    if b['Name'] in C['Hidden'] or min(q)<C['MinSize']:continue
    BOX.append(game_box('inti:'+b['Name'],[p[0],p[1]+q[1]/2-(C['RampDrop'] if sh else 0),p[2]],(q[0]-2*IN,q[1],q[2]) if sh else [t-2*IN for t in q],b.get('Yaw'),bool(sh)))
bpy.context.view_layer.update()
hard=[o for o in bpy.data.objects if o.type=='MESH' and o.name in bpy.context.scene.objects and not o.name.endswith('_Fronds') and not (o.name.endswith('_Bark') and o.name.startswith('Palm'))]
if MODE not in('shot','around'):
    bad=zcheck(hard,BOX,stop=False);bad=rock_check() or bad
    exec(open(f'{AV[1]}/see_through.py',encoding='utf8').read());bad=see_through(hard,BOX) or bad
    if bad or MODE=='check':sys.exit('PEMERIKSAAN '+('GAGAL' if bad else 'LOLOS'))
mine=[o for o in bpy.context.scene.objects if o.type=='MESH']
if MODE in('shot','around'):   # pratinjau dengan tanaman, Beacon, dan laut
    def put(objs,p,yaw,s):
        for o in objs:
            c=bpy.data.objects.new('t',o.data);bpy.context.scene.collection.objects.link(c);c.matrix_world=Matrix.Translation((p[0],-p[2],p[1]))@Matrix.Rotation(math.radians(yaw or 0),4,'Z')@Matrix.Scale(s or 1,4)@o.matrix_world
    T={n:[o for o in lib(n,{f for f in ('Palm_Fronds','Palm_TrunkAndCoconuts','Bush_LeavesAndFlowers','Bush_FoliageCore')}).values()] for n in('AO_PalmTall','AO_TropicalBush')};T['PlantFern']=list(lib('Fortress',('PlantFern_Foliage',)).values())
    for o in lib('MistForest',[f'Mist{n}_Mist{g}' for n in('Giant','Stilt','Snag','Fern','Mushroom','Moss') for g in('Bark','Leaf')]).values():T.setdefault(o.name.split('_')[0],[]).append(o)
    for blend,names in DECOR_LIBS.items():
        for o in lib(blend,names).values():T.setdefault(o.name.split('_')[0],[]).append(o)
    for d in PLAN['Decor']:put(T[d['Name']],d['Position'],d.get('Yaw'),d.get('Scale'))
    put(lib('Monolith',('MonolithStone',)).values(),BEACON,0,1)
    print('TRIS',sum(len(o.data.polygons) for o in mine),{o.name:len(o.data.polygons) for o in mine})
    V_=[((-105,48,-150),(0,8,5),24),((-14,6,-66),(-4,12,10),20),((135,60,120),(0,8,15),24),((-22,13,-12),(8,14,34),18),((40,6,-62),(40,7,0),20),((-40,22,34),(6,6,-4),20)]
    if os.environ.get('ROCKS'):   # potret dekat tiap batu: ROCKS=0,3,5
        cam_=[]
        for i in os.environ['ROCKS'].split(','):
            _,b,FL,top,*_f=ROCKS[int(i)];c=V((b['Position'][0],FL,b['Position'][2]));h=top-FL;d=V((-c.x,0,-c.z)).normalized() if c.length>30 else V((.7,0,-.7));d=Matrix.Rotation(.5,3,'Y')@d;q=c+d*(h*1.25+max(b['Size'][0],b['Size'][2])*.9);cam_.append(((q.x,FL+h*.62+1,q.z),(c.x,FL+h*.42,c.z),24))
        globals().get('_shots',shots)(NAME+'_rock',cam_,water=-4,res=(640,420));sys.exit()
    if os.environ.get('RAMPS'):   # potret dekat tiap tanjakan: RAMPS=0,3,5
        cam_=[];Q_=[b for b in BL if b['Name']=='Ramp']
        for i in os.environ['RAMPS'].split(','):
            b=Q_[int(i)];M_=rot(b.get('Yaw'));c=V(b['Position'])+V((0,b['Size'][1]/2,0));q=c+M_@V((b['Size'][0]*.75,0,-b['Size'][2]/2-15));cam_.append(((q.x,c.y+6,q.z),tuple(c),24))
        globals().get('_shots',shots)(NAME+'_ramp',cam_,water=-4,res=(640,400));sys.exit()
    if MODE=='around':   # 0 = -Z, 90 = +X, ...; kamera 12 stud di atas tanah, 55 stud dari tepi
        A_=[]
        for a in range(0,360,45):
            q=math.radians(a);d=V((math.sin(q),0,-math.cos(q)));e=min(GR[0]/2/max(abs(d.x),1e-6),GR[2]/2/max(abs(d.z),1e-6))+20;c=d*(e+55);A_.append(((c.x,12,c.z),(0,12,0),22))
        shots(NAME+'_arah',A_,water=-4,res=(760,360))   # urut 0, 45, ... 315; sekali panggil supaya laut & matahari tidak menumpuk
        sys.exit()
    shots(NAME+'_',V_ if len(AV)<7 else [V_[int(i)] for i in AV[6]],water=-4,res=(760,430));sys.exit()
info_=info(mine);json.dump(info_,open(f'{SCR}/{NAME}.json','w'));print('PULAU',sum(q['tris'] for q in info_.values()),len(info_),{a:b['tris'] for a,b in info_.items()})
for o in list(bpy.data.objects):
    if o not in mine:bpy.data.objects.remove(o)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/Island{NAME}.blend')
for m in bpy.data.materials:   # tekstur dipasang di Studio dari ID yang sudah diunggah, jadi .glb cukup mesh + UV
    if m.use_nodes:
        for n in [n for n in m.node_tree.nodes if n.type in('TEX_IMAGE','NORMAL_MAP')]:m.node_tree.nodes.remove(n)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/Island{NAME}.glb',export_format='GLB',export_apply=True,export_tangents=False)
