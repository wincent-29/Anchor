# Set tanaman tema Bog (World_Art_Rules 4), acuan user: bioma bog ARK (rimbun, hijau tua, serba berlumut; vault Ref_World_Bog_ARK).
# 3 pohon + 6 tanaman bawah. Pangkal tiap model di (0,0,0).
# Jalankan: blender --background --python bog_plants.py -- <folder keluar> <folder kerja: *.py + tex2/> [shot|views|check] [nomor kamera | nama tanaman]
# Objek: <Nama>_BogBark (kulit gelap & lumut tebal satu atlas) / <Nama>_BogLeaf. Alat dipinjam dari mist_forest.py & birch_meadow.py.
import sys; AV=sys.argv[sys.argv.index('--')+1:]
BS=open(f'{AV[1]}/birch_meadow.py',encoding='utf8').read().replace('Birch','Bog')
exec(BS.split('\n# ---------- 1.')[0])
exec(BS[BS.index('def blades('):BS.index('def grass()')].replace('.42+1.2*','.88+.24*'))   # lebar hampir tetap: lembar yang melebar membuat gambar helainya patah zigzag
LEAF_={'O':px(2,2,338,338),'L':px(343,2,679,338)};CORE={'O':px(4,348,252,596)};HANG=px(690,4,1014,336)
MOSS,PAD=px(260,348,508,596),px(514,346,766,598);STEM,SPIKE=px(772,348,892,468),px(900,348,1020,468);PITCH,PETAL,GOLD=px(770,474,894,598),px(900,476,1020,578),px(900,586,1020,598)
REED,FROND,BUSH=px(4,612,330,1020),px(346,612,658,1020),px(686,612,1016,1020)
_wood=wood
def wood(k,C,rad,n=8,oak=False,su=8,ridge=.05,cap=True,end=None):   # batang tegak = lumut penuh; dahan = lumut di jalur yang menghadap ke atas (per jalur memanjang, supaya tidak jadi petak kotak)
    su=max(2.5,13*sum(rad)/len(rad));m0=len(k.f['BogBark']);_wood(k,C,rad,n,False,su,ridge,cap,end);F=k.f['BogBark'];S_=len(C)-1;up=abs((V(C[-1])-V(C[0])).normalized().y)>.80   # su: kerapatan gambar sama ke dua arah
    for q in range(n):
        N_=V()
        for i in range(S_):P=F[m0+i*n+q][0];N_+=(P[1]-P[0]).cross(P[2]-P[0])
        N_=N_.normalized() if N_.length>1e-6 else UP
        if up or N_.y+N_.x*.25>-.05:
            for i in range(S_):P,uv,s=F[m0+i*n+q];F[m0+i*n+q]=(P,[(u+.5,v) for u,v in uv],s)
def cushion(k,x,z,a,h,c,yaw=0,R=MOSS,seg=11,y=0):   # bantal lumut: kubah rendah yang tepinya masuk ke tanah
    blob(k,V((x,y+h*.30,z)),(a,h*.70,c),R,seg,yaw,.88,((1.22,-1),(1.04,-.42),(.80,.32),(.44,.84)),2.6,.07);f=k.f['BogLeaf'];del f[len(f)-2*seg:len(f)-seg]   # alasnya terkubur: dibuang
def claw(k,n,q,w,seed,h,vary=.25):   # akar menonjol yang melengkung lalu masuk ke tanah
    for i in range(n):
        a=2*math.pi*i/n+seed+k.r.uniform(-.25,.25);l=q*k.r.uniform(1-vary,1+vary);limb(k,[pol(a,q*.08,h),pol(a+.05,l*.38,h*.62),pol(a+.18,l*.72,h*.16),pol(a+.10,l,-.55)],w,w*.38,6,False,2,6)
def drape(k,R,n,L,q=.0,w=2.2,t0=.1,t1=.95):   # tirai lumut di kedua sisi bawah dahan
    r=k.r
    for i in range(n):
        t=(t0+(t1-t0)*(i+.5)/n)*(len(R)-1);j=min(int(t),len(R)-2);p=V(R[j]).lerp(V(R[j+1]),t-j);d=V(R[j+1])-V(R[j]);d.y*=.3;d=d.normalized();s=d.cross(UP).normalized()*(1 if i%2 else -1);l=r.uniform(*L);card(k,p+s*(q+.13*(i%3))-UP*(l*.5-.12),d,UP,w*r.uniform(.85,1.15),l,HANG,s,r.random()<.5)
CEN={}   # gumpalan tajuk tiap pohon: arah cahaya
def foliage(k,L,pts,h,n,s,w,low=-.45,light=.10,m=2):   # gumpalan daun rapat; tiap gumpalan disambung ranting ke dahan terdekat
    r=k.r
    for i,p in enumerate(pts):
        p=V(p);f=r.uniform(.85,1.18);b=min(L,key=lambda q:(q-p).length+max(0,q.y-p.y+.8)*3)
        if (b-p).length>1.1:limb(k,[b,b.lerp(p,.5)-UP*.22+pol(r.uniform(0,6.3),.18),p-UP*h[1]*.2],w,.05,4,m=m)
        tuft(k,p,(h[0]*f,h[1]*r.uniform(.9,1.15),h[2]*f),'O',n,s*r.uniform(.9,1.1),core=.74,low=low,mix=('L',light),sprig=0);CEN.setdefault(k.n,[]).append(p)
def dome(c,RX,RZ,drop,n,seed,r,jit=.35):   # titik tajuk payung: tengah tinggi, tepi merunduk, garis luar tidak bulat rata
    O_=[]
    for i in range(n):
        q=math.sqrt((i+.5)/n);a=seed+i*2.39996;e=1+.13*math.sin(3*a+seed)+.07*math.sin(5*a);O_.append(V((c[0]+math.cos(a)*q*RX*e,c[1]-drop*q**2.3+r.uniform(-jit,jit),c[2]+math.sin(a)*q*RZ*e)))
    return O_
# ---------- 1. pohon payung: bercabang rendah, tajuk lebar rapat (pengisi utama Bog) ----------
def umbrella():
    k=K('BogUmbrella',8);T=spline([(0,-.9,0),(-.1,.9,0),(-.5,2.7,.2),(-.2,4.3,.1)],2);wood(k,T,[1.15,1.0,.88,.80,.76,.74,.62],9,su=6,ridge=.10);claw(k,5,2.5,.46,.3,1.0);L=[]
    for P,w in(([(-.2,4.0,.1),(1.5,5.4,.5),(3.4,6.9,.4),(4.7,8.4,1.0)],.50),([(-.3,4.1,.1),(-1.8,5.6,-.5),(-3.6,6.9,-.9),(-5.0,8.2,-.7)],.50),([(-.2,4.1,0),(-.3,6.0,1.5),(.3,7.4,3.1),(-.2,8.5,4.3)],.42),([(-.2,4.1,.1),(.5,6.2,-1.4),(.3,7.7,-2.9),(1.0,8.7,-4.0)],.42),([(-.2,4.1,.1),(-.6,6.6,.3),(.2,9.0,.1)],.40)):R=limb(k,P,w,.14,6,m=3,su=5);L+=R[4:]
    foliage(k,L,dome((0,11.2,0),7.0,6.2,3.1,21,.4,k.r),(2.15,1.10,2.05),18,1.75,.15);k.done()
# ---------- 2. pohon payung kembar: lebih pendek, dua batang membuka ----------
def twin():
    k=K('BogTwin',15);L=[]
    for P,w,br in(([(.25,-.8,0),(.5,.8,.1),(1.7,2.6,.5),(2.5,4.4,.4),(3.6,6.0,.7)],.62,((5.2,6.9,2.4),(5.4,7.0,-.8),(3.0,7.2,2.6))),([(-.25,-.8,0),(-.5,.8,-.1),(-1.4,2.3,-.7),(-2.7,3.7,-.8),(-3.4,5.0,-1.4)],.56,((-5.2,5.9,-.4),(-3.6,6.1,-3.4),(-2.2,6.4,.4)))):
        R=limb(k,P,w,.26,8,m=3,su=6);L+=R[7:]
        for e in br:L+=limb(k,[R[-3],V(R[-3]).lerp(V(e),.5)+UP*.2,e],.24,.10,5,m=2)[1:]
    claw(k,5,1.9,.36,.9,.75);foliage(k,L,dome((3.7,8.3,.7),4.3,3.9,1.7,10,.2,k.r)+dome((-3.6,7.2,-1.2),4.0,3.6,1.6,9,1.4,k.r),(1.95,1.0,1.85),17,1.65,.13);k.done()
# ---------- 3. pohon tua berlumut: dahan besar berkelok, punggungnya berlumut tebal, tirai lumut menggantung ----------
def elder():
    k=K('BogElder',4);T=spline([(0,-1.0,0),(0,1.2,0),(-.5,4.2,.2),(.1,7.8,.1),(.3,10.6,0)],3);m=len(T);wood(k,T,[2.75-1.35*(i/(m-1))**.55 for i in range(m)],12,su=8,ridge=.12);claw(k,7,5.4,1.0,.2,2.4);L=[]
    for P,w,n in(([(0,8.6,.1),(3.0,10.9,.8),(6.4,10.2,1.5),(9.2,12.4,1.0),(12.4,12.9,2.0)],1.10,7),([(.1,9.2,0),(-2.9,12.4,-1.0),(-6.2,12.3,-1.2),(-8.8,15.0,-2.4),(-11.6,15.4,-1.8)],1.05,6),([(.2,9.8,0),(.8,13.4,-1.9),(-.2,15.4,-5.0),(1.4,18.0,-7.2),(1.0,18.4,-9.6)],.86,4),([(.2,9.6,.1),(1.4,13.2,1.8),(.4,15.8,4.0),(1.6,18.6,6.2),(.8,19.6,8.0)],.82,4),([(.3,10.2,0),(.2,14.6,.4),(1.6,18.0,-.3),(.8,21.2,.3)],.90,0)):
        R=limb(k,P,w,.24,8,m=2,su=7);L+=R[4:]
        if n:drape(k,R,n,(2.6,5.0),w*.45,2.9,.22,.86)
    P=[]
    for c,RX,RZ,n,s in(((11.0,15.0,1.7),5.6,4.8,9,.3),((-10.4,17.4,-1.9),5.6,4.8,9,1.1),((1.0,20.6,-8.0),5.0,4.6,7,2.0),((1.2,21.8,6.6),5.0,4.6,7,.7),((.6,24.2,.2),5.6,5.2,9,1.7)):P+=dome(c,RX,RZ,2.0,n,s,k.r,.3)
    foliage(k,L,P,(2.55,1.15,2.45),9,2.45,.17,m=1)
    for x,z,a,h,c in((2.6,1.9,1.7,.8,1.4),(-2.5,1.7,1.6,.7,1.3),(.5,-2.8,1.8,.75,1.4)):cushion(k,x,z,a,h,c,z)
    k.done()
# ---------- alat tanaman bawah ----------
def frond(k,b,a,L_,e,w,curl=.36,S=5):   # satu pelepah pakis, dua belah membentuk huruf V
    p=V(b);t=V((-math.sin(a),0,math.cos(a)));R=[]
    for j in range(S+1):R.append(p.copy());p=p+(pol(a)*math.cos(e)+UP*math.sin(e))*L_/S;e-=curl
    for j in range(S):
        for sg in(-1,1):o=t*w*sg+UP*.25*w;k.face('BogLeaf',[R[j],R[j+1],R[j+1]+o,R[j]+o],[at(FROND,.5,1-j/S),at(FROND,.5,1-(j+1)/S),at(FROND,.5+.5*sg,1-(j+1)/S),at(FROND,.5+.5*sg,1-j/S)],UP-pol(a)*.4)
def fern(k,c,n,L_,w,seed=0):
    for i in range(n):inn=i%3==0;frond(k,V(c)+pol(seed+2.4*i,.10),seed+2.4*i+k.r.uniform(-.2,.2),L_*k.r.uniform(.85,1.12)*(.75 if inn else 1),1.35 if inn else k.r.uniform(.80,1.10),w*k.r.uniform(.9,1.1))
def stalk(k,b,e,w,R=STEM):   # tangkai segitiga; penampangnya diputar per tangkai supaya tidak sejajar lembar daun
    m=b.lerp(e,.55)-V((e.x-b.x,0,e.z-b.z))*.10
    for A,B,w0,w1 in((b,m,w,w*.85),(m,e,w*.85,w*.7)):
        x=(B-A).cross(pol(b.x*37+b.z*53)).normalized();y=(B-A).cross(x).normalized();P=lambda c,q,j:c+(x*math.cos(2.094*j)+y*math.sin(2.094*j))*q
        for j in range(3):X=[P(A,w0,j),P(A,w0,j+1),P(B,w1,j+1),P(B,w1,j)];k.face('BogLeaf',X,[at(R,.2,.9),at(R,.5,.9),at(R,.5,.1),at(R,.2,.1)],sum(X,V())/4-(A+B)/2)
    return (e-m).normalized()
# ---------- 4. kayu tumbang melengkung berlumut ----------
def log():
    k=K('BogLog',1);R=spline([(-5.6,-.7,.6),(-4.4,1.5,.4),(-2.2,3.5,0),(.6,3.5,-.5),(3.0,1.9,-.4),(5.2,.8,.2),(7.0,.35,.5)],3);n=len(R);wood(k,R,[(1.35-.55*(i/(n-1)))*(1+.06*math.sin(i*1.3)) for i in range(n)],10,su=6,ridge=.16)
    for P,w in(([(-4.2,1.7,.4),(-5.4,3.2,1.0),(-5.6,4.6,.7)],.50),([(-.2,3.6,-.4),(.5,5.0,-1.2),(.2,6.0,-1.9)],.36),([(3.6,1.6,-.3),(4.6,2.6,.8),(5.8,3.0,1.2)],.30)):limb(k,P,w,.08,6)
    drape(k,R,7,(1.1,2.1),.75,1.9,.22,.62)
    for x,z,a,h,c in((-4.9,.9,2.0,.95,1.7),(4.2,.3,1.9,.8,1.5),(-3.4,-1.0,1.4,.6,1.1),(6.4,.9,1.3,.55,1.1)):cushion(k,x,z,a,h,c,x)
    fern(k,(-3.0,3.9,.1),7,1.7,.42,.4);fern(k,(-5.9,.55,1.7),8,2.3,.52,1.0);fern(k,(4.3,1.0,1.6),8,2.1,.50,2.0);k.done()
# ---------- 5. semak pakis lebat ----------
def bush():
    k=K('BogFern',1)
    for c,h in((V((.2,1.25,0)),(1.45,1.35,1.35)),(V((1.75,.85,.75)),(1.15,1.0,1.1)),(V((-1.15,.90,-1.05)),(1.2,1.05,1.15))):
        tuft(k,c,h,'O',17,1.45,core=.74,low=-.55,mix=('L',.25),sprig=0)
        for i in range(7):a=c.x+.898*i+k.r.uniform(-.25,.25);o=pol(a);t=pol(a+1.5708+k.r.uniform(-.35,.35));l=h[1]*k.r.uniform(1.0,1.75);b=V((c.x,-.1,c.z))+o*h[0]*k.r.uniform(.62,.86);u=(UP+o*k.r.uniform(.35,.75)).normalized();k.face('BogLeaf',[b-t*.6,b+t*.6,b+t*.85+u*l,b-t*.85+u*l],[at(BUSH,0,1),at(BUSH,1,1),at(BUSH,1,.25),at(BUSH,0,.25)],o)
    fern(k,(-1.7,-.05,1.4),11,3.1,.66,.2);fern(k,(1.3,-.05,-1.7),10,2.8,.60,1.3);fern(k,(2.9,-.05,1.9),8,2.2,.50,2.3);k.done()
# ---------- 6. alang-alang rapat ----------
def reed():
    k=K('BogReed',63)
    for c,n,h,q in((V((0,0,0)),12,4.7,.85),(V((1.9,0,.6)),9,4.0,.65),(V((-1.8,0,.7)),9,3.8,.65),(V((.4,0,-1.5)),8,3.6,.6)):blades(k,n,h,REED,1.75,q,.52,c0=c,seed=c.x,var=(.68,1.12))
    for x,z,h,a in((.1,.2,5.6,.4),(-.55,-.35,4.9,3.6),(1.8,.9,4.7,.7),(-1.7,1.0,4.3,2.6),(.6,-1.5,4.2,5.0)):b=V((x,-.3,z));e=b+pol(a,h*.12)+UP*h;d=stalk(k,b,e,.055);p=e-d*1.2;tube(k,[p,p+d*.10,p+d*.84,p+d*.94],(.06,.14,.14,.06),7,g='BogLeaf',R=SPIKE,ridge=0)
    k.done()
# ---------- 7. teratai (untuk genangan; tinggi 0 = permukaan air) ----------
def lily():
    k=K('BogLily',71);r=k.r
    for i,(x,z,q) in enumerate(((0,0,1.45),(2.35,.75,1.0),(-2.2,1.0,1.15),(.65,2.45,.95),(-.95,-2.25,1.05),(1.95,-1.55,1.2),(-3.3,-1.1,.8),(3.7,-.5,.65),(-1.55,2.95,.65))):
        c=V((x,.10+.012*i,z));f=i*1.9;E=[(c+pol(f+a,q)+UP*(.07 if j%2 else .03),at(PAD,.5+.5*math.cos(a),.5+.5*math.sin(a))) for j,a in enumerate([2*math.pi*j/12 for j in range(13)])]
        for A,B in zip(E,E[1:]):k.face('BogLeaf',[A[0],B[0],c],[A[1],B[1],at(PAD,.5,.5)],UP)
    for x,z,s in((1.25,1.35,.62),(-1.2,-.95,.52),(3.1,-1.35,.42)):
        c=V((x,.12,z))
        for lay,(n,e,l) in enumerate(((8,.35,1.0),(7,.80,.86),(5,1.20,.62))):
            for i in range(n):
                a=2*math.pi*(i+lay*.5)/n;o=pol(a);t=pol(a+1.5708);u=o*math.cos(e)+UP*math.sin(e);b=c+o*.04+UP*.05*lay;m=b+u*s*l*.55;p=b+(u*.92+UP*.20)*s*l;w=s*.17;N_=(UP*math.cos(e)-o*math.sin(e))
                k.face('BogLeaf',[b,m+t*w,p],[at(PETAL,.5,1),at(PETAL,.9,.5),at(PETAL,.5,0)],N_);k.face('BogLeaf',[b,p,m-t*w],[at(PETAL,.5,1),at(PETAL,.5,0),at(PETAL,.1,.5)],N_)
        tube(k,[c+UP*.08,c+UP*.24,c+UP*.32],(.10,.12,.04),6,g='BogLeaf',R=GOLD,ridge=0)
    k.done()
# ---------- 8. kantong semar rawa: aksen jingga ----------
def pitcher():
    k=K('BogPitcher',83);r=k.r;blades(k,9,1.5,REED,1.3,.9,1.1,2)
    for i,(x,z,h,a) in enumerate(((0,0,3.2,.6),(.95,.40,2.4,.2),(-.85,.50,2.7,2.4),(.25,-.95,2.1,4.6),(-1.05,-.65,1.7,3.8),(1.45,-.6,1.5,5.7),(-.1,1.25,1.9,1.6))):
        o=pol(a);t=pol(a+1.5708);b=V((x,-.2,z));C=spline([b,b+UP*h*.34-o*h*.03,b+UP*h*.72+o*h*.02,b+UP*h+o*h*.14],2);w=h*.125;R_=[w*q for q in(.34,.42,.60,.86,1.08,1.16,1.36)];n=8;rows=[]
        for j,c in enumerate(C):
            d=(C[min(j+1,6)]-C[max(j-1,0)]).normalized();s=d.cross(t).normalized();rows.append([c+(t*math.cos(2*math.pi*q/n)+s*math.sin(2*math.pi*q/n))*R_[j]+(UP*(1.25*w*-(s*math.sin(2*math.pi*q/n)).dot(o)) if j==6 else V()) for q in range(n)])   # bibir miring: belakang lebih tinggi
        for j in range(6):
            for q in range(n):P=[rows[j][q],rows[j][(q+1)%n],rows[j+1][(q+1)%n],rows[j+1][q]];k.face('BogLeaf',P,[at(PITCH,q/n,1-j/6),at(PITCH,(q+1)/n,1-j/6),at(PITCH,(q+1)/n,1-(j+1)/6),at(PITCH,q/n,1-(j+1)/6)],sum(P,V())/4-(C[j]+C[j+1])/2,True)
    k.done()
# ---------- 9. hamparan lumut ----------
def carpet():
    k=K('BogMoss',84);P=[(0,0,1.75,.95,1.5),(1.8,.8,1.45,.72,1.2),(-1.7,.6,1.45,.70,1.25),(.4,-1.6,1.35,.62,1.1),(-1.3,-1.3,1.15,.55,1.0),(.3,1.9,1.2,.56,1.0),(3.05,-.2,1.05,.48,.9),(2.0,-1.3,1.0,.50,.9),(-3.0,.0,1.05,.44,.9),(-1.6,2.1,1.0,.42,.9)]
    for i,(x,z,a,h,c) in enumerate(P):cushion(k,x,z,a,h,c,i*.7)
    for x,z in((1.0,-.7),(-.9,1.4),(1.4,1.9),(-2.4,-.9),(2.9,.6)):blades(k,6,.95,REED,.95,.45,1.3,2,V((x,.12,z)),x,.25)
    fern(k,(-.3,.75,.1),7,1.5,.36,.3);fern(k,(1.9,.55,.7),6,1.2,.30,1.4);k.done()
umbrella();twin();elder();log();bush();reed();lily();pitcher();carpet()
exec(SRC[SRC.index('def shade('):SRC.index('for o in bpy.data.objects:\n')])   # arah cahaya
flat=lambda p:(V((p.x,0,p.z)).normalized()*.7+UP*.7).normalized()
def lit(L):   # tajuk: arah keluar dari gumpalan terdekat, condong ke atas; tirai lumut & bantal ikut arah luarnya
    def f(p):c=min(L,key=lambda q:(q-p).length_squared);d=p-c;d.y=d.y*1.4+.9;return (d.normalized()*.6+UP*.4+V((p.x,0,p.z))*.02).normalized()
    return f
for o in bpy.data.objects:
    n=o.name.split('_')[0]
    if not o.name.endswith('_BogLeaf') or n=='BogPitcher':continue
    if n in CEN:shade(o,lambda p,g_=lit(CEN[n]):g_(p) if p.y>1.6 else flat(p))
    elif n=='BogMoss':shade(o,lambda p:(V((p.x,0,p.z))*.10+UP).normalized() if p.y>.75 else flat(p))
    elif n=='BogLily':shade(o,lambda p:UP)
    elif n=='BogLog':shade(o,lambda p:(UP+V((0,0,p.z))*.25).normalized())
    else:shade(o,flat)
O={};[O.setdefault(o.name.split('_')[0],[]).append(o) for o in bpy.context.scene.objects if o.type=='MESH']
print('TRIS',{n:sum(len(o.data.polygons) for o in q) for n,q in O.items()});i_=info([o for q in O.values() for o in q]);print('UKURAN',{n:(q['size'],q['center']) for n,q in i_.items()})
if MODE in('shot','views','mood'):
    exec('if 1:\n'+SRC[SRC.index("    def put("):SRC.index("    put('BogGiant'")])
    def tint(m,c):   # tanah tema: warna rumput dikalikan, seperti SurfaceAppearance.Color di game
        nt=m.node_tree;b=nt.nodes['Principled BSDF'].inputs['Base Color'];s=b.links[0].from_socket;x=nt.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;x.inputs[7].default_value=(*c,1);nt.links.new(s,x.inputs[6]);nt.links.new(x.outputs[2],b)
    def pond(w,x,z,a,c,rr):
        bpy.ops.mesh.primitive_circle_add(vertices=36,radius=1,fill_type='NGON',location=(x,-z,.05));o=bpy.context.object;o.data.materials.append(w)
        for i,v in enumerate(o.data.vertices):q=1+.10*math.sin(i*.52+x)+rr.uniform(-.03,.03);v.co.x*=a*q;v.co.y*=c*q
    w=bpy.data.materials.new('Genangan');w.use_nodes=True;b=w.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.012,.040,.036,1);b.inputs['Roughness'].default_value=.08
    tint(MATS['Grass'],(.95,.62,.62));bpy.context.scene.cycles.transparent_max_bounces=64;pick=lambda C:[C[int(i)] for i in AV[3].split(',')] if len(AV)>3 else C
if MODE in('shot','views'):
    put('BogUmbrella',-25,0,.2);put('BogElder',1,4,.0);put('BogTwin',25,0,.1);man(-13,-8);man(14,-8)
    rr=random.Random(4);pond(w,-7.6,-83,4.2,3.0,rr);put('BogLily',-7.6,-83,.3)
    for n,x,z,y in(('BogLog',10.5,-68,.2),('BogFern',-1.2,-70,0),('BogReed',-9.5,-68,0),('BogPitcher',1.4,-81,0),('BogMoss',9,-81,.4)):put(n,x,z,y)
    man(3.6,-72)
    if MODE=='views':shots('view_',pick([((-28,5,-26),(-25,7.5,0),30),((25,5,-24),(25,5,0),30),((4,7,-42),(1,12,4),27),((-25,27,-22),(-25,8,0),32),((10.5,4.5,-83),(10.5,2,-68),30),((-1.2,4,-79),(-1.2,1.3,-70),32),((-7.6,3.6,-90),(-7.6,.2,-83),30),((1.4,2.6,-87),(1.4,1.6,-81),32),((0,12,78),(0,10,0),30),((-9.5,4,-78),(-9.5,2.3,-68),32),((-20,3,-5),(-25,9,0),20),((9,4,-89),(9,.4,-81),32)]),res=(1100,620),sun=(.75,-.35,3.3));sys.exit()
    shots('bog_',[((0,12,-84),(0,11.5,0),35),((0,8.5,-102),(0,1.5,-74),35)],res=(1100,620),sun=(.75,-.35,3.3));sys.exit()
if MODE=='mood':   # susunan contoh, bukan pulau: kolam teratai dikelilingi pohon payung, pohon tua di belakang, kabut hijau kebiruan
    rr=random.Random(11);pond(w,2,-14,20,11,rr);busy=[(2,-14,23)]
    def free(x,z,q):return all(math.hypot(x-a,(z-b)*(1.7 if c==23 else 1))>q+c for a,b,c in busy)
    for n,x,z,y,s in(('BogElder',-15,24,.3,1.15),('BogElder',34,46,2.4,1.25),('BogElder',-52,62,1.2,1.3),('BogUmbrella',-26,-12,.5,1.0),('BogUmbrella',28,-12,2.1,1.05),('BogTwin',21,8,.4,1.05),('BogUmbrella',6,16,3.1,.95),('BogUmbrella',-34,8,1.7,1.1),('BogTwin',44,14,2.0,1.1),('BogUmbrella',18,28,.9,1.1),('BogUmbrella',-2,42,2.6,1.1),('BogTwin',-30,38,.9,1.15),('BogUmbrella',56,34,1.4,1.1),('BogUmbrella',14,62,.3,1.15),('BogUmbrella',-22,66,2.2,1.1),('BogTwin',-62,28,2.8,1.1)):put(n,x,z,y,s);busy.append((x,z,1.5))
    for n,x,z,y,s in(('BogLog',-17,-19,.35,1.0),('BogLily',-4,-19,.4,1.1),('BogLily',9,-20,2.0,1.0),('BogLily',2,-11,1.2,1.1),('BogLily',14,-12,3.0,.95),('BogLily',-9,-11,4.0,.9),('BogPitcher',-5,-1.5,.2,1.15),('BogPitcher',8,-1.2,1.4,1.0),('BogPitcher',22,-20,2.2,1.05),('BogReed',17,-23,.3,1.0),('BogReed',21,-24,1.7,.9),('BogReed',-19,-8,.9,1.05),('BogReed',-15,-4,2.4,1.0),('BogReed',-10,-2,.2,.9),('BogReed',13,-1.5,1.1,1.05),('BogReed',18,-4,2.9,1.0),('BogReed',2,-1.5,2.0,.85)):put(n,x,z,y,s)
    for i in range(210):
        x,z=rr.uniform(-60,60),rr.uniform(-34,60);n=rr.choice(('BogFern','BogMoss','BogFern','BogMoss','BogFern','BogReed'));q=2.0
        if free(x,z,q) and (z>-30 or abs(x)>15) and abs(x)<20+(z+52)*.7:put(n,x,z,rr.uniform(0,6.3),rr.uniform(.75,1.15));busy.append((x,z,q))
    man(-1,.8);FOG=(.105,.300,.300)
    bpy.ops.mesh.primitive_plane_add(size=3000,location=(0,-190,0),rotation=(math.pi/2,0,0));o=bpy.context.object;o.data.materials.append(w);o.visible_shadow=False
    for m in bpy.data.materials:   # kabut menurut jarak kamera, seperti Atmosphere
        if not m.use_nodes or not m.node_tree.nodes.get('Material Output'):continue
        nt=m.node_tree;u=nt.nodes['Material Output'].inputs['Surface']
        if not u.links:continue
        s=u.links[0].from_socket;cd=nt.nodes.new('ShaderNodeCameraData');mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs['From Min'].default_value=18;mr.inputs['From Max'].default_value=135;mr.inputs['To Max'].default_value=.97;e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*FOG,1);tr=nt.nodes.new('ShaderNodeBsdfTransparent');mx=nt.nodes.new('ShaderNodeMixShader');a=nt.nodes['Principled BSDF'].inputs['Alpha']
        nt.links.new(cd.outputs['View Distance'],mr.inputs[0]);nt.links.new(mr.outputs[0],mx.inputs[0]);nt.links.new(s,mx.inputs[1]);nt.links.new(e.outputs[0],mx.inputs[2])
        if a.links:ma=nt.nodes.new('ShaderNodeMixShader');nt.links.new(a.links[0].from_socket,ma.inputs[0]);nt.links.new(tr.outputs[0],ma.inputs[1]);nt.links.new(mx.outputs[0],ma.inputs[2]);nt.links.new(ma.outputs[0],u)
        else:nt.links.new(mx.outputs[0],u)
    CM=open(f'{AV[1]}/common.py',encoding='utf8').read();exec(CM[CM.index('def shots('):].replace('l.energy=3.4','l.energy=1.9').replace('(.42,.66,.95,1)','(.30,.66,.66,1)').replace('default_value=.95','default_value=.75'))   # cahaya teduh
    shots('mood_',pick([((0,6.0,-46),(0,8.2,0),25),((9,5.0,-33),(-17,8.5,20),25),((-6,4.5,4),(-15,10,26),22)]),res=(1400,790),sun=(.75,-.35,3.3));sys.exit()
exec(compile(open(f'{AV[1]}/zfight.py',encoding='utf8').read(),'zfight.py','exec'),globals())
if MODE=='check':
    for n,q in O.items():
        if len(AV)<4 or n==AV[3]:print(n);zcheck(q,stop=False)
    sys.exit()
for n,q in O.items():print(n);zcheck(q)   # berhenti sebelum ekspor bila ada permukaan bertumpuk
for n,q in O.items():
    for o in q:o.data.name=o.name
export('BogPlants')
