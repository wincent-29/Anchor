# Tenda terbuka Blacksmith & Shipwright di pojok miring halaman Fortress (GM-21, GM-22). Rev 2: low poly ala Arcane Odyssey
# (user 2026-12-31): balok besar tanpa bevel, kain = pelat datar, sedikit barang tetapi besar; detail hanya dari tekstur.
# Koordinat lokal: tengah tenda di lantai y 0, depan (bukaan) = -z, punggung = +z (menghadap tembok miring). 1 unit = 1 stud.
# Jalankan: blender --background --python fort_stalls.py -- <folder keluar> <folder kerja: tex2/> <folder skrip ini> [shot [nomor,..] [ruin]]
#   tex2/ = isi textures_dock, _crew_hall, _island, _ship, _pirate_ship + FortMossStone_* (Normal & Roughness dari Rock).
# Nama mesh = <Tenda>_<Bahan>; awalan Tidy = hanya setelah Beacon menyala, Ruin = hanya saat terbengkalai (World/FortRestore).
# Keluaran FortStalls.json: ukuran mesh, BLOCK (kolisi), LAMP, FIRE.
import sys; AV=sys.argv[sys.argv.index('--')+1:]
for part in('common','parts'):exec(open(f'{AV[2]}/{part}.py',encoding='utf8').read())
MATS.update(FortStone=mat('FortMossStone',0),Iron=mat('ShipTrim',0),Steel=mat('PiShipGear',0))   # Iron & Steel: besi polos lembut, jalur 0
_u=K.uv;K.uv=lambda s,g,u,v,b:(u/8,1-min(max(v,.04),.96)/8) if g=='Steel' else _u(s,g,u,v,b)
SMITH=lambda g,b:'Iron' if g=='Metal' and b==IRON else g   # besi berkarat (DockTrim) diganti besi polos
_b=K.box;K.box=lambda s,c,a,w,L,W,T,band,g='Wood',ch=None,plank=False,taper=1.0:_b(s,c,a,w,L,W,T,band,SMITH(g,band),0,False,taper)   # semua balok 12 segitiga
_l=K.lathe;K.lathe=lambda s,c,prof,n,band,g='Metal',smooth=True,vert=False:_l(s,c,prof,min(n,8),band,SMITH(g,band),smooth,vert)
KS={}
def ks(c):
    if c not in KS:KS[c]=K(c,len(KS)+7)
    return KS[c]
def rot(yaw):return Matrix.Rotation(math.radians(yaw or 0),3,'Y')
exec('def anchor('+open(f'{AV[2]}/fortress_kit.py',encoding='utf8').read().split('def anchor(')[1].split('def banner(')[0])
RX=lambda a:Matrix.Rotation(math.radians(a),3,'X');RZ=lambda a:Matrix.Rotation(math.radians(a),3,'Z');I3=Matrix.Identity(3);NO=(0,0,0)
def mark(k):return {g:len(f) for g,f in k.f.items()}
def move(k,m,M,c=NO):
    for g,a in m.items():k.f[g][a:]=[([M@p+V(c) for p in q],u,s) for q,u,s in k.f[g][a:]]
SLOTS=[];BLOCK=[];FIRE=[];LAMPS=[]
def solid_(n,x0,x1,y0,y1,z0,z1):BLOCK.append([n]+[round(q,2) for q in((x0+x1)/2,(y0+y1)/2,(z0+z1)/2,x1-x0,y1-y0,z1-z0)])
def plate(k,P,d,band,g='Cloth'):   # poligon datar ditebalkan sejauh vektor d
    P=[V(p) for p in P];d=V(d);c=sum(P,V())/len(P);e=(P[1]-P[0]).normalized();f=d.normalized().cross(e);v=[(p-c).dot(f) for p in P];lo,hi=min(v),max(v)
    U=[k.uv(g,(p-c).dot(e),.06+.88*(q-lo)/max(hi-lo,.01),band) for p,q in zip(P,v)];k.face(g,[p+d for p in P],U,d);k.face(g,P,U,-d)
    for a,b in zip(P,P[1:]+P[:1]):k.face(g,[a,b,b+d,a+d],[k.uv(g,(b-a).length*t,q,band) for t,q in((0,.4),(1,.4),(1,.5),(0,.5))],(a+b)/2-c)
def masonry(k,x0,x1,y0,y1,z0,z1,sc=9.):   # balok bertekstur batu bata Fortress
    c=V(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2));h=V(((x1-x0)/2,(y1-y0)/2,(z1-z0)/2))
    for a in range(3):
        b,d=[q for q in range(3) if q!=a]
        for s in(-1,1):
            P=[]
            for i,j in((-1,-1),(1,-1),(1,1),(-1,1)):q=[0,0,0];q[a]=s*h[a];q[b]=i*h[b];q[d]=j*h[d];P.append(V(q)+c)
            n=[0,0,0];n[a]=s;plane(k,'FortStone',P,n,sc)
def keg(k,x,y,z,h,r):   # tong 8 sisi
    k.lathe((x,y,z),[(0,.0),(r*.8,0),(r,h*.5),(r*.8,h),(0,h)],8,2,'Wood',True,True)
    for a in(.14,.72):R=r*(.8+.4*min(a+.07,1-a-.07))+.12;k.lathe((x,y+h*a,z),[(R-.25,0),(R,0),(R,h*.13),(R-.25,h*.13)],8,IRON)
# ---------- tenda ----------
ZF,ZR,ZB,ZA_=-4.6,-2.0,5.0,-7.2          # tiang depan, bubungan, punggung, tepi kanopi
XF,XB=8.0,6.8                             # setengah lebar di tiang depan & belakang
YF,YR,YB,YA_=10.75,11.9,7.0,10.0          # tinggi kain di titik yang sama
def hx(z):return XB+(XF-XB)*min(1,max(0,(ZB-z)/(ZB-ZF)))
def roofy(z):return YR+(YA_-YR)*(ZR-z)/(ZR-ZA_) if z<ZR else YR+(YB-YR)*(z-ZR)/(ZB-ZR)
def tent(n,cols):   # cols = warna lajur atap; satu warna = satu lembar
    k,t,r=ks(n),ks('Tidy'+n),ks('Ruin'+n);U=(0,.26,0)
    for s in(-1,1):   # rangka balok besar
        k.beam((s*XF,-.4,ZF),(s*XF,YF-.1,ZF),.95,.95,5);k.beam((s*XB,-.4,ZB-.4),(s*XB,YB-.25,ZB-.4),.8,.8,5)
        a=[V((s*(hx(z)-.02),roofy(z)-.34,z)) for z in(ZA_+.2,ZR,ZB)];k.beam(a[0],a[1],.5,.6,6);k.beam(a[1],a[2],.5,.6,6)
        k.beam((s*XF,7.4,ZF),(s*(XF-2.4),YF-1.0,ZF),.5,.5,6)
        k.beam((s*(XF+.2),YF-.9,ZF),(s*(XF+2.7),.1,ZF-2.0),.16,.16,ROPE,'Metal');k.beam((s*(XF+2.85),-.2,ZF-2.1),(s*(XF+2.55),1.0,ZF-1.85),.56,.56,5)   # tali & pasak
    k.beam((-XF-.8,YF-.95,ZF),(XF+.8,YF-.95,ZF),.65,.7,5);k.beam((-XB-.6,YB-.8,ZB-.4),(XB+.6,YB-.8,ZB-.4),.55,.55,5)
    m=len(cols);e=.45;at=lambda f,z:V(((f*2-1)*(hx(z)+e),roofy(z),z))
    for i,c in enumerate(cols):
        a,b=i/m,(i+1)/m
        for z0,z1 in((ZA_,ZR),(ZR,ZB+.4)):plate(t,[at(a,z0),at(b,z0),at(b,z1),at(a,z1)],U,c)
        plate(t,[at(a,ZA_)+V((0,.26,0)),at(b,ZA_)+V((0,.26,0)),at(b,ZA_)-V((0,1.0,0)),at(a,ZA_)-V((0,1.0,0))],(0,0,-.2),c)
    Y0=-.1
    plate(t,[(-XB-.15,YB-.05,ZB+.05),(XB+.15,YB-.05,ZB+.05),(XB+.45,Y0,ZB+.35),(-XB-.45,Y0,ZB+.35)],(0,0,.2),CREAM)
    for s in(-1,1):plate(t,[(s*(XB+.42),YB-.15,ZB),(s*(hx(.6)+.42),roofy(.6)-.12,.6),(s*(hx(.6)+1.5),Y0,-.7),(s*(XB+.72),Y0,ZB+.2)],(s*.2,0,0),CREAM)
    # terbengkalai: tiap lajur kain putus di panjang yang berbeda
    f=[0,.22,.45,.74,1]
    for i,(l0,l1,b0,b1) in enumerate(((1,.8,.5,.72),(.35,.6,0,0),(1,.72,.2,.35),(.5,1,1,.85))):
        g=lambda f_,z,w:at(f_,ZR)+(at(f_,z)-at(f_,ZR))*w
        plate(r,[at(f[i],ZR),at(f[i+1],ZR),g(f[i+1],ZA_,l1),g((f[i]+f[i+1])/2,ZA_,min(l0,l1)*.8),g(f[i],ZA_,l0)],U,CREAM)
        if b0:plate(r,[at(f[i],ZR),at(f[i+1],ZR),g(f[i+1],ZB+.4,b1),g(f[i],ZB+.4,b0)],U,CREAM)
    for x0,x1,a,b in((-XB-.15,-3.2,1.6,3.6),(-3.2,.6,3.6,.7),(.6,3.6,3.9,1.4),(3.6,XB+.15,1.4,3.1)):plate(r,[(x0,YB-.05,ZB+.05),(x1,YB-.05,ZB+.05),(x1,b,ZB+.05),(x0,a,ZB+.05)],(0,0,.2),CREAM)
    solid_(n,-XB-.2,XB+.2,0,YB,ZB-.35,ZB+.35)
    for s in(-1,1):solid_(n,*sorted((s*(XB+.1),s*(XF+.7))),0,7,-.2,ZB-.35);solid_(n,s*XF-.5,s*XF+.5,0,10,ZF-.5,ZF+.5)
def signboard(k,draw):   # papan nama di atas tepi kanopi
    z=ZA_+.6;y0=YA_+.9
    for s in(-1,1):k.beam((s*1.5,YA_,z+.2),(s*1.5,y0+1.7,z+.2),.45,.45,5)
    bx(k,-2.3,2.3,y0,y0+2.2,z-.35,z+.02,1);m=mark(k);draw(k);move(k,m,I3,(0,y0+1.1,z-.35))   # lambang: y 0 = tengah papan
def bench(k,x0,x1,z0,z1,y):   # meja: daun tebal, kaki balok, palang
    bx(k,x0,x1,y-.45,y,z0,z1,3)
    for x in(x0+.65,x1-.65):
        for z in(z0+.5,z1-.5):bx(k,x-.3,x+.3,-.1,y-.4,z-.3,z+.3,5)
    bx(k,x0+.3,x1-.3,1.0,1.5,(z0+z1)/2-.15,(z0+z1)/2+.15,6)
def hammer(k,p,a,s=1.0):
    p=V(p);d=V((math.cos(math.radians(a)),0,math.sin(math.radians(a))));k.beam(p,p+d*1.6*s,.22*s,.22*s,4);k.box(p+d*1.6*s,V((-d.z,0,d.x)),d,1.1*s,.52*s,.52*s,IRON,'Metal')
def sword(k,p,d,L):   # pedang pajangan: bilah, pelindung, gagang
    p=V(p);d=V(d).normalized();w=d.cross(V((0,0,1)));k.box(p+d*(L*.5+.1),d,w,L,.42,.12,0,'Steel',taper=.45);k.box(p,w,d,1.15,.3,.5,BRASS,'Metal');k.beam(p,p-d*.95,.24,.24,5)
def bundle(k,x,y,z,r,l,band):   # layar tergulung sepanjang x
    m=mark(k);k.lathe(NO,[(0,-l),(r,-l),(r,l),(0,l)],8,band,'Cloth')
    for u in(-l*.55,l*.55):k.lathe((0,u,0),[(r-.1,-.16),(r+.12,-.16),(r+.12,.16),(r-.1,.16)],8,ROPE)
    move(k,m,RZ(90),(x,y,z))
def lantern_(t,x):   # lentera kotak di balok depan
    y=7.7;t.beam((x,y+.8,ZF),(x,YF-1.2,ZF),.18,.18,IRON,'Metal');bx(t,x-.55,x+.55,y+.62,y+.85,ZF-.55,ZF+.55,IRON,'Metal');bx(t,x-.5,x+.5,y-.85,y-.62,ZF-.5,ZF+.5,IRON,'Metal')
    for a in(-1,1):
        for b in(-1,1):t.beam((x+a*.4,y-.62,ZF+b*.4),(x+a*.4,y+.62,ZF+b*.4),.14,.14,IRON,'Metal')
    LAMP.append([x,y,ZF,.85,1])
# ---------- BLACKSMITH ----------
def blacksmith():
    n='Blacksmith';tent(n,(CREAM,));k,t=ks(n),ks('Tidy'+n)
    def icon(k):   # landasan dari tiga bidang cembung
        plate(k,[(-.9,-.8,0),(.9,-.8,0),(.35,-.35,0),(-.35,-.35,0)],(0,0,-.2),CREAM);plate(k,[(-.35,-.35,0),(.35,-.35,0),(.35,.1,0),(-.35,.1,0)],(0,0,-.2),CREAM);plate(k,[(-.6,.1,0),(.95,.1,0),(.95,.75,0),(-.75,.75,0),(-1.65,.6,0)],(0,0,-.2),CREAM)
    signboard(t,icon)
    # tungku: bak batu, sandaran, arang
    x0,x1,z0,z1=2.4,6.2,.8,4.1
    masonry(k,x0,x1,-.1,2.1,z0,z1)
    for a,b,c,d in((x0-.15,x1+.15,z0-.15,z0+.65),(x0-.15,x0+.65,z0+.65,z1),(x1-.65,x1+.15,z0+.65,z1)):masonry(k,a,b,1.95,2.75,c,d)
    masonry(k,x0-.3,x1+.3,1.8,4.6,z1-.7,z1+.25)
    for a,c,y in((3.7,2.1,0),(4.6,2.6,40),(4.0,2.9,75),(5.0,1.95,20)):k.box((a,2.35,c),rot(y)@V((1,.2,0)),YA,.9,.6,.7,IRON,'Metal')
    FIRE.append([n,(x0+x1)/2,2.3,(z0+z1)/2-.02,x1-x0-1.4,z1-z0-1.5]);solid_(n,x0-.1,x1+.1,0,2.8,z0-.1,z1);solid_(n,x0-.1,x1+.1,0,4.6,z1-.7,z1+.25)
    # puputan: dua papan & kulit merah di atas dudukan
    A=[(-2.0,.22),(-.2,1.0),(1.0,1.0),(1.6,.5)];P=lambda q,y,sl:[V((x*q,y+sl*(x*q+2.0),w*q)) for x,w in A]+[V((x*q,y+sl*(x*q+2.0),-w*q)) for x,w in A[::-1]]
    m=mark(k);plate(k,P(1,0,0),(0,.25,0),1,'Wood');plate(k,P(1,.35,.3),(0,.25,0),3,'Wood')
    B,C=P(.86,.2,0),P(.86,.42,.3)
    for i in range(8):j=(i+1)%8;q=[B[i],B[j],C[j],C[i]];k.face('Cloth',q,[k.uv('Cloth',p.x+p.z,.2+.4*p.y,RED) for p in q],V(((q[0]+q[1]).x/2+.1,0,(q[0]+q[1]).z/2)))
    k.beam((-1.9,.3,0),(-2.9,.3,0),.36,.36,IRON,'Metal');k.beam((1.4,1.5,0),(2.6,1.86,0),.5,.5,4);move(k,m,rot(180),(-.4,1.95,2.4))
    for x in(-1.4,.8):bx(k,x-.25,x+.25,-.1,1.95,1.6,3.2,5)
    solid_(n,-2.6,2.3,0,3.3,1.4,3.4)
    # meja & landasan di atas tunggul
    bench(k,-5.6,.9,-4.0,-1.9,3.15);solid_(n,-5.6,.9,0,3.15,-4.0,-1.9)
    c=V((3.6,1.8,-2.7));k.lathe((c.x,-.1,c.z),[(1.15,0),(.95,1.9),(0,1.9)],8,1,'Wood',True,True)
    m=mark(k);k.box((0,.25,0),XA,ZA,1.7,1.1,.5,IRON,'Metal');k.box((0,.7,0),XA,ZA,.8,.7,.6,IRON,'Metal');k.box((0,1.3,0),XA,ZA,2.2,.95,.7,IRON,'Metal');k.box((1.6,1.4,0),XA,ZA,1.2,.75,.45,IRON,'Metal',taper=.25);move(k,m,rot(-14),c);solid_(n,2.6,4.6,0,3.4,-3.6,-1.8)
    hammer(t,(2.7,3.72,-2.3),-30);hammer(t,(-1.6,3.4,-2.6),160);t.box((-3.7,3.24,-3.2),(1,0,.1),ZA,2.9,.5,.2,IRON,'Metal',taper=.6)
    # tong air & batu asah
    keg(k,6.5,0,-1.2,3.0,1.2);k.lathe((6.5,2.9,-1.2),[(.7,0),(.7,.22),(0,.22)],8,NAVY,'Cloth',False);solid_(n,5.4,7.7,0,3,-2.3,-.1)
    c=V((-5.9,2.0,.3));m=mark(k);k.lathe(NO,[(0,-.3),(1.4,-.3),(1.4,.3),(0,.3)],8,0,'Steel',False);move(k,m,RZ(90),c)
    k.beam(c-V((1.0,0,0)),c+V((1.0,0,0)),.3,.3,IRON,'Metal')
    for s in(-1,1):bx(k,c.x+s*.7-.2,c.x+s*.7+.2,-.1,2.3,c.z-.35,c.z+.35,5);bx(k,c.x+s*.7-.32,c.x+s*.7+.32,-.1,.35,c.z-1.2,c.z+1.2,6)
    solid_(n,-7,-4.8,0,3.4,-1.2,1.7)
    # papan pajangan senjata di dinding belakang
    bx(k,-6.2,-2.4,1.6,6.1,4.1,4.35,1)
    for y in(2.3,5.3):bx(k,-6.4,-2.2,y-.2,y+.2,3.92,4.2,5)
    sword(t,(-5.4,3.1,3.72),(.5,.86,0),3.3);sword(t,(-3.2,3.1,3.45),(-.5,.86,0),3.3);solid_(n,-6.5,-2.1,0,6.2,3.8,4.65)
    # tong senjata di depan: kapak & tombak
    keg(k,-6.9,0,-2.5,2.6,1.05);solid_(n,-7.9,-5.9,0,2.6,-3.5,-1.5)
    t.beam((-6.6,1.8,-2.6),(-6.1,6.7,-2.7),.28,.28,4);plate(t,[(-6.1,6.5,-2.95),(-5.2,6.95,-2.95),(-5.0,5.6,-2.95),(-6.2,5.7,-2.95)],(0,0,.5),0,'Steel')
    t.beam((-7.2,1.8,-2.3),(-7.45,8.0,-2.2),.24,.24,1);t.box((-7.5,8.6,-2.19),(-.04,1,0),XA,1.3,.5,.18,0,'Steel',taper=.15)
    lantern_(t,5.0)
# ---------- SHIPWRIGHT ----------
def shipwright():
    n='Shipwright';tent(n,(CREAM,NAVY,CREAM,NAVY,CREAM));k,t=ks(n),ks('Tidy'+n)
    signboard(t,lambda k:anchor(k,0,-.05,-.12,1.5,CREAM))
    # perahu setengah jadi: lunas, gading-gading, papan bawah sudah terpasang
    zc,by=.9,1.7;St=[(-6.7,.12,.95),(-5.2,1.0,.25),(-3.5,1.5,0),(-1.8,1.5,0),(-.1,1.0,.25),(1.3,.12,.95)]   # x, setengah lebar bibir, naiknya lunas
    pt=lambda q,f,s,o=0:V((q[0],by+q[2]+(0,.55,2.15+q[2]*.25)[f],zc+s*((0,.68,1)[f]*q[1]+o)))
    K0=[V((q[0],by+q[2]-.1,zc)) for q in St]
    for a,b in zip(K0,K0[1:]):k.beam(a,b,.45,.5,5)
    for e in(0,-1):q=St[e];l=-1 if e==0 else 1;k.beam((q[0]-l*.1,by+q[2]-.3,zc),(q[0]+l*.55,by+q[2]+2.9,zc),.5,.7,5)
    for s in(-1,1):
        for i,(a,b) in enumerate(zip(St,St[1:])):
            for f in(0,1):
                if f and s<0 and i>2:continue   # sisi depan belum selesai
                lo=(pt(a,f,s),pt(b,f,s));hi=(pt(a,f+1,s),pt(b,f+1,s))
                if f:hi=tuple(l.lerp(h,.45) for l,h in zip(lo,hi))
                plate(k,[lo[0],lo[1],hi[1],hi[0]],(0,-.16*(1-f),s*(.12+.1*f)),(0,3)[f],'Wood')
            u,v=pt(a,2,s),pt(b,2,s);e=(v-u).normalized()*.06;k.beam(u-e,v+e,.32,.4,6)
        for q in St[1:-1]:k.beam(pt(q,1,s,-.2),pt(q,2,s,-.15),.32,.34,1)
        for a,b in zip(St[1:],St[2:-1]):q=[(u+v)/2 for u,v in zip(a,b)];k.beam(pt(q,1,s,-.2),pt(q,2,s,-.15),.3,.3,3)
    for x in(-5.0,-.4):
        bx(k,x-.35,x+.35,1.1,1.75,zc-1.5,zc+1.5,6)
        for s in(-1,1):bx(k,x-.25,x+.25,-.1,1.15,zc+s*1.1-.3,zc+s*1.1+.3,5)
    solid_(n,-7,1.7,0,4.2,zc-1.6,zc+1.6)
    # meja gambar
    bench(k,2.0,6.8,-4.0,-1.9,3.15);solid_(n,2.0,6.8,0,3.15,-4.0,-1.9)
    c=V((5.0,3.27,-2.95));Q=[(-1.3,-.8),(1.3,-.8),(1.3,.8),(-1.3,.8)];R=rot(6)
    for y,o in((.03,1),(-.03,-1)):t.face('Paper',[c+R@V((a,y,b)) for a,b in Q],[(.77+.21*(.5-a/2.6),.52+.46*(.5-b/1.6)) for a,b in Q],V((0,o,0)))
    hammer(t,(2.4,3.42,-3.3),20,.9)
    # rak dinding: roda kemudi & layar tergulung
    for y in(3.75,6.0):bx(k,-6.4,6.4,y-.22,y+.22,4.1,4.4,6)
    bx(k,.7,1.2,-.1,6.1,3.95,4.55,5)
    w=V((-2.7,5.0,3.6))
    for i in range(8):a,b=[w+V((math.cos(q*math.pi/4),math.sin(q*math.pi/4),0))*1.15 for q in(i,i+1)];k.beam(a,b,.32,.5,3)
    for i in range(4):u=V((math.cos(i*math.pi/4+.39),math.sin(i*math.pi/4+.39),0))*1.75;k.beam(w-u,w+u,.2,.22,1)
    k.box(w,XA,YA,.55,.55,.85,BRASS,'Metal')
    bundle(k,3.9,6.55,3.55,.55,2.4,CREAM);bundle(k,3.9,4.4,3.45,.62,2.5,NAVY)
    for y in(3.35,5.6):
        for x in(2.0,5.8):bx(k,x-.2,x+.2,y,y+.41,2.95,4.2,5)
    # balok kayu, laras meriam, jangkar, tali, ember ter
    for a,b,y,z,c in((1.5,6.4,.25,3.6,0),(1.8,6.2,.25,2.7,1),(1.6,6.3,.95,3.2,3)):bx(k,a,b,y-.35,y+.35,z-.4,z+.4,c)
    solid_(n,1.4,6.6,0,1.3,2.2,4.1);solid_(n,-6.6,6.6,0,6.4,3.7,4.65)
    m=mark(k);k.lathe(NO,[(0,-2.0),(.7,-1.6),(.62,.2),(.46,1.7),(.64,1.75),(.64,2.15),(.3,2.15),(.3,1.6)],8,IRON);move(k,m,RX(-90),(7.0,1.3,.1))
    for z in(-1.1,1.3):bx(k,6.3,7.7,-.1,.8,z-.3,z+.3,5)
    solid_(n,6.2,7.7,0,1.9,-2,2.2)
    m=mark(k);k.box((0,1.9,0),YA,XA,3.6,.42,.42,IRON,'Metal');k.box((0,3.0,0),XA,YA,2.1,.4,.62,3);k.box((0,3.95,0),YA,XA,.6,.8,.2,IRON,'Metal')
    A=[V((x,y,0)) for x,y in((-1.5,1.15),(-.85,.25),(0,-.02),(.85,.25),(1.5,1.15))]
    for a,b in zip(A,A[1:]):k.beam(a,b,.62,.46,IRON,'Metal',w=ZA)
    for s in(-1,1):k.box((s*1.42,1.1,0),(s*.35,1,0),XA,1.0,.95,.3,IRON,'Metal',taper=.25)
    move(k,m,rot(24)@RX(11),(-6.9,.1,-5.6));solid_(n,-8.4,-5.6,0,3.8,-6.0,-5.0)
    for x,z,R_,h in((-5.0,-3.1,.95,.8),(-3.1,-3.4,.75,.5)):k.lathe((x,-.05,z),[(R_*.45,.0),(R_*.45,h),(R_,h),(R_,0)],8,ROPE)
    solid_(n,-6,-4.1,0,.9,-4,-2.2)
    k.lathe((-1.2,0,-2.7),[(.6,0),(.8,1.3),(.6,1.3),(.58,1.0),(0,1.0)],8,2,'Wood',True,True);k.beam((-1.3,.9,-2.7),(-.7,2.6,-2.5),.2,.2,4)
    lantern_(t,5.0)
for f in(blacksmith,shipwright):
    f();f_=f.__name__.title();LAMPS+=[[f_]+[round(q,3) for q in L] for L in LAMP];LAMP.clear()
for k in KS.values():k.done()
ALL=[o for o in bpy.data.objects if o.type=='MESH'];bad=[]
exec(open(f'{AV[2]}/zfight.py',encoding='utf8').read())
if 'list' in AV:   # semua tumpukan, untuk memperbaikinya
    for n in('Blacksmith','Shipwright'):
        for a,b,h,w,q,d in zfind([o for o in ALL if o.name.startswith((n,'Tidy'+n))]):print('Z',a,b,f'{h:.3f} {w:.2f} ({q.x:.2f}, {q.z:.2f}, {-q.y:.2f}) ({d.x:.1f}, {d.z:.1f}, {-d.y:.1f})')
if 'fast' not in AV:
    for n in('Blacksmith','Shipwright'):
        for v in('Tidy','Ruin'):bad+=zcheck([o for o in ALL if o.name.startswith((n,v+n))],[game_box('lantai',(0,-.5,0),(40,1,40))],stop=False)
print('TRIS',{o.name:len(o.data.polygons) for o in ALL},sum(len(o.data.polygons) for o in ALL))
if 'shot' in AV:
    RUIN='ruin' in AV;i=AV.index('shot')
    for o in ALL:o.hide_render=o.name.startswith('Tidy' if RUIN else 'Ruin')
    DX={'Blacksmith':-14,'Shipwright':14}
    for o in ALL:o.location.x=DX['Blacksmith' if 'Blacksmith' in o.name else 'Shipwright']
    MO=f'{AV[2]}/..'
    if not RUIN:
        for s in SLOTS:   # senjata dari .glb-nya; di game disalin dari Assets.Tools
            old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f'{MO}/{s["tool"]}.glb')
            C=Matrix(((1,0,0),(0,0,-1),(0,1,0)));M=Matrix([s['x'],s['y'],s['z']]).transposed();B=(C@M@C.transposed()).to_4x4();B.translation=C@V(s['pos'])+V((DX[s['stall']],0,0))
            for o in set(bpy.data.objects)-old:
                if o.parent is None:o.matrix_world=B@o.matrix_world
        em=bpy.data.materials.new('api');em.use_nodes=True;b=em.node_tree.nodes['Principled BSDF'];b.inputs['Emission Color'].default_value=(1,.28,.04,1);b.inputs['Emission Strength'].default_value=5
        for n,x,y,z,w,d in FIRE:bpy.ops.mesh.primitive_cube_add(size=1,location=(x+DX[n],-z,y-.02));o=bpy.context.object;o.scale=(w,d,.3);o.data.materials.append(em)
        for L in LAMPS:l=bpy.data.lights.new('l','POINT');l.energy=120;l.color=(1,.7,.4);o=bpy.data.objects.new('l',l);o.location=(L[1]+DX[L[0]],-L[3],L[2]);bpy.context.scene.collection.objects.link(o)
        for n,x,y,z,w,d in FIRE:l=bpy.data.lights.new('l','POINT');l.energy=500;l.color=(1,.5,.2);o=bpy.data.objects.new('l',l);o.location=(x+DX[n],-z,y+1.3);bpy.context.scene.collection.objects.link(o)
    bpy.ops.mesh.primitive_plane_add(size=300);g=bpy.data.materials.new('g');g.use_nodes=True;g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.2,.22,.2,1);bpy.context.object.data.materials.append(g)
    b,s=DX['Blacksmith'],DX['Shipwright']
    C=[((b+6,9,-31),(b,5.6,0),36),((s-6,9,-31),(s,5.6,0),36),((b,7,-13),(b+1,3.4,1),26),((s,7,-13),(s,3.4,1),26),((b+19,16,-15),(b,4,0),36),((s-19,16,-15),(s,4,0),36),((b-3,6,-4.5),(b-4.5,3.7,4),24),((b+3,6.5,-5.5),(b+3.2,2.6,2.5),24),((s-3,6.5,-7),(s-3,3,2),24),((s+2.5,6.5,-7),(s+3.8,3.2,2),24),((b+14,14,17),(b,4,0),34)]
    j=[int(q) for q in AV[i+1].split(',')] if len(AV)>i+1 and AV[i+1][0].isdigit() else range(len(C));shots('ruin' if RUIN else 'stall',[C[q] for q in j],sun=(-.75,.35,.2));sys.exit()
if bad:sys.exit('PEMERIKSAAN GAGAL')
print('PEMERIKSAAN LOLOS')
i=info(ALL);json.dump(dict(Meshes=i,Slots=SLOTS,Blockers=BLOCK,Lamps=LAMPS,Fire=FIRE),open(f'{SCR}/FortStalls.json','w'))
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/FortStalls.blend')
for m in bpy.data.materials:   # tekstur dipasang di Studio dari ID yang sudah diunggah
    for n in [n for n in m.node_tree.nodes if n.type in('TEX_IMAGE','NORMAL_MAP')]:m.node_tree.nodes.remove(n)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/FortStalls.glb',export_format='GLB',export_apply=True,export_tangents=False)
