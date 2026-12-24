# Bentuk khas Lighthouse Point (tema Birch Meadow): mercusuar tua yang mati, pondok penjaga, kuil api, Boathouse, lonceng kabut, Oil House.
# Tanpa kemewahan (Tipe 2, user 2026-12-24): plester kusam & mengelupas, kayu pucat, besi. Dijalankan oleh island_model.py. Tanpa tekstur baru.
# Kontrak nama mesh yang digerakkan script (vault World_and_Enemies 2 "Lighthouse Point"): FlameLantern_*, LighthouseLamp_Metal, AlarmBell_Metal.
CELL=(62,53)
def tex_(n,g):MATS[n]=mat(g,0);MATS[n].name=n
for n_,g_ in(('Metal','ShipTrim'),('Canvas','Cloth'),('Hull','ShipWood'),('Plaster','Plaster'),('Band','Plaster'),('Stone','FortStone'),('Soil','Sand')):tex_(n_,g_)
EXTRA_SCALE.update(Plaster=9.,Band=9.,Stone=13.,Soil=12.)   # panjang satu ubin tekstur (stud)
THEMES[ID]=dict(Rock='Rock',tint=dict(Rock=(.93,.93,.94),RockDark=(.70,.68,.68),Grass=(1,1,1),Sand=(.96,.95,.95),Bark=(.86,.82,.76),Wood=(.80,.78,.74),Hull=(.78,.75,.70),Canvas=(.80,.80,.80),Plaster=(.93,.91,.86),Band=(.62,.36,.29),Stone=(.92,.89,.83),Soil=(.40,.32,.25)))
i_=bpy.data.images.load(f'{TX}AmberGrass_Color.png');i_.colorspace_settings.name='sRGB'
for n_ in MATS['Grass'].node_tree.nodes:
    if n_.type=='TEX_IMAGE' and n_.image.colorspace_settings.name=='sRGB':n_.image=i_
DECOR_LIBS['BirchMeadow']=['Birch%s_Birch%s'%(n,g) for n in('Tall','Clump','Oak','Grass','Flower','Shrub') for g in('Bark','Leaf')]
exec(open(f'{AV[1]}/wood_kit.py',encoding='utf8').read())
exec(open(f'{AV[1]}/camp_kit.py',encoding='utf8').read())
HIDDEN_EXTRA|={'Post','ShedRoof','LogPile','CampLog','BellFrame','Hearth','Crates','WarTable','Bunks','BoatRack','FishRack','Dais','Pillar','FirePedestal','RuinWall','LampPost','GardenBed'}   # sama dengan Core.Hidden; TowerWall, TowerBody, Lintel, HallWall, HallRoof punya inti terlihat
FIRES=[]   # api native (ParticleEmitter): dicetak, disalin ke FIRES di generators/Island.luau
def first(n):return next(b for b in BL if b['Name']==n)
def masonry(k,W,ax,u0,u1,y0,y1,v0,v1,yaw,g='Stone',course=2.1,wide=4.0,ragged=0):   # tembok batu potong tak seragam; ax=0 sepanjang x lokal
    y=y0;j=0;r=k.r;gone=[]
    while y<y1-.3:
        t=min(course*r.uniform(.88,1.12),y1-y);t=y1-y if y1-y-t<.8 else t;n=max(round((u1-u0)/wide),1);c=[u0]+[u0+(u1-u0)*(i+(.25 if j%2 else -.2)+r.uniform(-.1,.1))/n for i in range(1,n)]+[u1]
        now=[]
        for i,(a,b) in enumerate(zip(c,c[1:])):
            if sum(max(min(b,q)-max(a,p),0) for p,q in gone)>.3*(b-a) or ragged and y>y1-ragged and r.random()<.34+.25*(y>y1-ragged/2):now.append((a,b));continue
            e=.05+.09*((i+j)%2);p=((a+b)/2,y+t/2,(v0+v1)/2);h=((b-a)/2-.04,t/2-.03,(v1-v0)/2+e)
            stone(k,W(*(p if ax==0 else (p[2],p[1],p[0]))),yaw,h if ax==0 else (h[2],h[1],h[0]),.16,g)
        y+=t;j+=1;gone=now
def quad(k,g,P,out,s=None):   # bidang datar, UV menurut arah bidangnya
    s=s or SCALE[g];n=(V(P[1])-V(P[0])).cross(V(P[2])-V(P[0])).normalized();u=UP.cross(n) if abs(n.y)<.9 else V((1,0,0));u=u.normalized();v=n.cross(u);k.face(g,[V(p) for p in P],[(V(p).dot(u)/s,V(p).dot(v)/s) for p in P],out)
def slab(k,g,P,d,s=None):   # poligon datar ditebalkan sejauh d
    P=[V(p) for p in P];Q=[p+d for p in P];c=sum(P,V())/len(P);quad(k,g,P,-d,s);quad(k,g,Q,d,s)
    for a,b,e,f in zip(P,P[1:]+P[:1],Q,Q[1:]+Q[:1]):quad(k,g,[a,b,f,e],(a+b)/2-c,s)
# ---------- mercusuar ----------
N_=16
def tower():
    B_=[b for b in BL if b['Name']=='TowerBody'];b=B_[0];o=V(b['Position']);R=rot(b['Yaw']);fl=next(q for q in BL if q.get('Label')=='Beacon Summit');fl=fl['Position'][1]+fl['Size'][1];o.y=fl
    P=lambda a,r,y:o+R@V((math.sin(a)*r,y,-math.cos(a)*r));k=ks('TowerBase');r_=k.r   # a = 0: arah pintu
    dO,dI=math.asin(3.0/12.4),math.asin(3.0/7.95);ang=lambda d:[d+(2*math.pi-2*d)*i/(N_-1) for i in range(N_)]
    AO_,AI=ang(dO),ang(dI)   # titik 0 = tepi kanan pintu, titik N-1 = tepi kiri
    out=lambda a:R@V((math.sin(a),0,-math.cos(a)))
    def band(k,g,r0,r1,y0,y1,A,sign=1,door=False,flat=False):
        for i in range(N_):
            j=(i+1)%N_
            if i==N_-1 and door:continue
            a,c=A[i],A[j]+(2*math.pi if j==0 else 0);m=(a+c)/2;s=SCALE[g];L0=a*11/s;L1=c*11/s
            k.face(g,[P(a,r0,y0),P(c,r0,y0),P(c,r1,y1),P(a,r1,y1)],[(L0,y0/s),(L1,y0/s),(L1,(y1+abs(r1-r0)*(flat))/s),(L0,(y1+abs(r1-r0)*(flat))/s)],(UP*(1 if sign>0 else -1) if flat else out(m)*sign))
    OUT_=[(-1.2,13.5,'Stone'),(2.7,13.25,'Stone'),(3.1,12.65,'Stone'),(9.6,12.35,'Plaster'),(15,12.05,'Plaster')]
    for (y0,r0,_),(y1,r1,g) in zip(OUT_,OUT_[1:]):band(k,g,r0,r1,y0,y1,AO_,1,y1<=9.6)
    IN_=[(-1.2,7.95),(9.6,7.95),(14.6,7.95)]
    for (y0,r0),(y1,r1) in zip(IN_,IN_[1:]):band(k,'Stone',r0,r1,y0,y1,AI,-1,y1<=9.6)
    for e,i in((1,0),(-1,N_-1)):   # kusen batu di tebal tembok
        for (y0,r0,_),(y1,r1,_) in zip(OUT_[:3],OUT_[1:4]):quad(k,'Stone',[P(AO_[i],r0,y0),P(AO_[i],r1,y1),P(AI[i],7.95,y1),P(AI[i],7.95,y0)],R@V((-e,0,0)))
        for y0,y1 in((-.4,2.2),(2.25,4.6),(4.65,7.2),(7.25,9.6)):w=1.5+.5*(round(y0)%2);stone(k,o+R@V((e*(2.84+w/2),(y0+y1)/2,-12.7)),b['Yaw'],(w/2,(y1-y0)/2,.95),.18,'Stone')
    quad(k,'Stone',[P(AO_[0],12.35,9.6),P(AO_[-1],12.35,9.6),P(AI[-1],7.95,9.6),P(AI[0],7.95,9.6)],-UP)
    stone(k,o+R@V((0,10.55,-12.6)),b['Yaw'],(5.2,.95,1.0),.2,'Stone')
    stone(k,o+R@V((0,-.05,-13.4)),b['Yaw'],(3.9,.32,2.0),.1,'Stone')
    # ruang bawah: lantai batu, langit-langit papan, tangga putar yang runtuh (mulai di atas kepala)
    disc=[P(2*math.pi*i/N_+.2,8.3,.14) for i in range(N_)];quad(k,'Stone',disc,UP)
    k=ks('TowerRoom');n=8
    for i in range(n):
        x=-7.9+15.8*(i+.5)/n;l=2*math.sqrt(max(8.15**2-max(abs(x)-1,0)**2,1));k.box(o+R@V((x,14.55,0)),R@V((0,0,1)),R@V((1,0,0)),l,15.8/n-.06,.4,r_.choice((0,1,5,6)),'Wood',ch=.05)
    for x in(-4,0,4):k.beam(o+R@V((x,13.8,-math.sqrt(63-x*x))),o+R@V((x,13.8,math.sqrt(63-x*x))),1.0,1.1,6,'Wood',ch=.1)
    for i in range(7):   # anak tangga batu yang tersisa
        a=1.5+i*.36;y=8.9+i*.62;p=o+R@V((math.sin(a)*6.4,y,-math.cos(a)*6.4));stone(k,p,b['Yaw']-math.degrees(a),(1.15,.3,1.75-.35*(i==0)),.1,'Stone')
    for a,q in((1.2,.6),(1.55,.45),(1.05,.35)):p=o+R@V((math.sin(a)*6.7,.14+q*.5,-math.cos(a)*6.7));stone(k,p,q*100,(q*1.2,q*.6,q),.12,'Stone')   # bongkah tangga yang jatuh
    lantern(k,o+R@V((0,11.2,0)))
    # badan: plester kusam, satu pita merah pudar (tanda siang hari), kaki & jendela batu
    k=ks('TowerShaft');A=[2*math.pi*i/N_+AO_[0] for i in range(N_)];rad=lambda y:12.05-4.4*((y-15)/35)**.82
    # sambungan ruang bawah -> badan: titiknya sama (AO_ hampir rata), ditutup pita batu
    Y=[15,20,25.5,31,36.5,40,45,50.6]
    for y0,y1 in zip(Y,Y[1:]):band(k,'Band' if 25<y0<36 else 'Plaster',rad(y0),rad(y1),y0,y1,A)
    def hoop(k,g,y,r,h,d):   # pita menonjol
        band(k,g,r+d,r+d,y,y+h,A);band(k,g,r+d,r-.6,y+h,y+h,A,1,False,True);band(k,g,r-.6,r+d,y,y,A,-1,False,True)
    hoop(k,'Stone',14.6,12.05,1.0,.5);hoop(k,'Stone',45.6,rad(46),.9,.32)
    patches=((.9,18.6,1.7,1.5),(2.4,22.3,1.3,1.2),(4.1,17.6,2.0,1.3),(5.2,27.5,1.2,1.6),(3.2,33.6,1.3,1.1),(1.8,38.6,1.2,1.5),(1.0,43.2,1.1,1.1),(4.8,41.2,1.2,1.3),(2.9,7.2,1.5,1.4),(4.6,6.0,1.8,1.6),(1.6,11.6,1.4,1.2))   # plester mengelupas: batu di baliknya
    for a,y,w,h in patches:
        i=round((a-A[0])/(2*math.pi/N_)-.5);m=A[0]+(i+.5)*2*math.pi/N_;R0=rad(y) if y>15 else 12.65-(y-3.1)*.05;q=R0*math.cos(math.pi/N_);n=out(m);t=n.cross(UP);c=o+n*(q+.02)+UP*y;tilt=(UP-n*(.09 if y>15 else .04)).normalized();r=k.r
        n_=k.r.choice((3,4,5));q_=k.r.uniform(1.5,2.1)   # bata tampak di balik plester: baris selang-seling, tepinya tak beraturan
        for e in range(n_):
            v=(e-(n_-1)/2)*.82;half=q_*math.sqrt(max(1-(v/(n_*.5))**2,.12))*k.r.uniform(.8,1.1);u=-half+k.r.uniform(0,.3)
            while u<half-.35:
                ww=min(k.r.uniform(.9,1.6),half-u+.2);stone(k,c+t*(u+ww/2)+tilt*v,-math.degrees(m)+b['Yaw'],(ww/2-.04,.38,.24+.06*((e+int(u*3))%2)),.1,'Stone');u+=ww
    for i,(a,y) in enumerate(((.35,19.5),(3.4,24.2),(5.6,31.2),(1.9,29.6),(0,40.4),(3.7,42.0))):   # jendela celah
        j=round((a-A[0])/(2*math.pi/N_)-.5);m=A[0]+(j+.5)*2*math.pi/N_;q=rad(y)*math.cos(math.pi/N_);n=out(m);t=n.cross(UP);tilt=(UP-n*.1).normalized();c=o+n*q+UP*y
        k.box(c+n*.1,tilt,t,3.4,1.5,.7,IRON,'Metal',ch=.03)
        for s in(-1,1):k.box(c+t*s*1.05+n*.12,tilt,t,4.0,.65,1.3,5,'Wood',ch=.08)
        for s in(-1,1):stone(k,c+tilt*s*2.15+n*.1,-math.degrees(m)+b['Yaw'],(1.7,.36,.85),.12,'Stone')
    # balkon
    k=ks('Gallery');y=50.6
    for i in range(N_):
        a=A[i]+math.pi/N_;n=out(a);k.beam(o+n*7.0+UP*(y-2.7),o+n*10.0+UP*(y-.1),.9,.95,6,'Wood',ch=.1)
    band(k,'Stone',10.9,10.9,y,y+.9,A);band(k,'Stone',10.9,4.6,y+.9,y+.9,A,1,False,True);band(k,'Stone',7.0,10.9,y,y,A,-1,False,True)
    for i in range(N_):   # pagar besi, dua ruas sudah copot
        a,c=A[i],A[(i+1)%N_];p,q=P(a,10.35,y+.8),P(c,10.35,y+.8);k.beam(p,p+UP*3.95,.32,.32,IRON,'Metal')
        if i in(4,5):
            if i==4:k.beam(p+UP*3.4,p.lerp(q,.8)+UP*1.6,.2,.2,IRON,'Metal')
            continue
        for h in(1.9,3.6):k.beam(p.lerp(q,.02)+UP*h,p.lerp(q,.98)+UP*h,.24,.24,IRON,'Metal')
    # ruang lampu: dinding rendah, rangka besi, sebagian kaca hilang, atap kubah
    y=51.5;band(k,'Plaster',5.7,5.6,y-.1,y+2.6,A);band(k,'Stone',5.95,5.95,y+2.6,y+3.1,A);band(k,'Stone',5.95,0.01,y+3.1,y+3.1,A,1,False,True);band(k,'Stone',5.6,5.95,y+2.6,y+2.6,A,-1,False,True)
    G=[A[i] for i in range(0,N_,2)];t0,t1=y+3.0,y+11.2
    for i,a in enumerate(G):
        c=G[(i+1)%8];p,q=P(a,5.35,0),P(c,5.35,0);k.beam(p+UP*t0,p+UP*t1,.46,.46,IRON,'Metal')
        for h in(t0+.35,(t0+t1)/2,t1-.25):k.beam(p.lerp(q,.04)+UP*h,p.lerp(q,.96)+UP*h,.3 if h<t1-1 else .6,.3,IRON,'Metal')
        if i in(1,3,4,6):   # kaca buram yang masih utuh, dua sisi
            n=((p+q)/2-V((o.x,0,o.z)));n.y=0;n=n.normalized();lo,hi=(t0+.4,t1-.4) if i!=3 else (t0+.4,(t0+t1)/2)
            u,w=p.lerp(q,.05),p.lerp(q,.95)
            for e in(-1,1):k.face('Canvas',[v+n*e*.05 for v in(u+UP*lo,w+UP*lo,w+UP*hi,u+UP*hi)],[cuv(BLUE,0,.1),cuv(BLUE,3,.1),cuv(BLUE,3,.9),cuv(BLUE,0,.9)],n*e)
    pr=[(0,t1-.3),(6.7,t1-.3),(6.9,t1+.15),(6.0,t1+.8),(4.9,t1+2.4),(3.2,t1+3.9),(1.2,t1+4.7),(1.1,t1+5.8),(1.5,t1+6.0),(1.2,t1+7.0),(0,t1+7.3)]
    k.lathe(tuple(o),pr,N_,IRON,smooth=False);top=o+UP*(t1+7.0);k.beam(top,top+UP*5,.28,.28,IRON,'Metal');X=(R@V((1,0,0)));k.beam(top+UP*3.4-X*2.2,top+UP*3.4+X*2.2,.24,.24,IRON,'Metal');k.box(top+UP*3.4+X*2.4,X,UP,1.4,1.3,.48,IRON,'Metal',ch=.02,taper=.3);k.box(top+UP*3.4-X*2.3,X,UP,1.2,1.0,.48,IRON,'Metal',ch=.02)
    k=ks('LighthouseLamp');k.lathe(tuple(o+UP*(t0+.05)),[(0,0),(1.5,0),(1.5,.3),(.5,.7),(.45,2.4),(1.7,2.9),(2.2,3.7),(1.9,3.7),(1.4,3.2),(0,3.1)],10,1)
# ---------- pondok penjaga ----------
def cottage():
    H_=[b for b in BL if b['Name']=='HallWall'];o_,X,Z_,hx,hz,ye,yr=roofs('HallRoof')[0];f=ye-13.2;o=V((o_.x,f,o_.z));yaw=H_[0]['Yaw'];W=lambda x,y,z:o+X*x+Z_*z+UP*y;k=ks('Cottage');r=k.r
    S=lambda x,y,z,a,b,c,g='Plaster',ch=.14:stone(k,W(x,y,z),yaw,(a/2,b/2,c/2),ch,g)
    for a,b in((-13.05,-3.6),(3.0,13.05)):S((a+b)/2,6.3,-8,b-a,11.0,2.06);S((a+b)/2,.45,-8,b-a+(.3),2.3,2.7,'Stone')
    S(-.3,11.05,-8,6.7,3.2,2.0);S(0,6.3,8,26.1,11.0,2.06);S(0,.45,8,26.5,2.3,2.7,'Stone')
    for q in(-1,1):S(q*12,6.3,0,2.06,11.0,13.95);S(q*12,.45,0,2.7,2.3,13.3,'Stone')
    for x in(-13,13):   # batu sudut
        for z in(-9,9):
            for j in range(5):w,d=((2.9,1.7) if j%2 else (1.7,2.9));S(x-(w/2-.24)*(1 if x>0 else -1),2.7+1.9*j,z-(d/2-.24)*(1 if z>0 else -1),w,1.8,d,'Stone')
    for s,x in((-1,-3.6),(1,3.0)):k.beam(W(x-s*.15,-.3,-8),W(x-s*.15,9.4,-8),1.0,2.94,5,'Wood',w=X,ch=.14)
    k.beam(W(-5.0,9.75,-8),W(4.4,9.75,-8),1.1,3.2,6,'Wood',w=UP,ch=.16)
    def window(x,z,ax,s,shut):   # ax 0 = dinding depan/belakang, 1 = samping; s = arah luar
        U=X if ax==0 else Z_;N=(Z_ if ax==0 else X)*s;c=W(x,6.6,z)
        for e in((-1,1) if z>0 else (1,)):   # luar & dalam (dua jendela di balik ranjang: luar saja)
            q=c+N*e*1.05;k.box(q+N*e*.08,UP,U,4.0,3.4,.3,IRON,'Metal',ch=.02)
            for t in(-1,1):k.box(q+U*t*1.85+N*e*.14,UP,U,4.7,.6,.56,5,'Wood',ch=.06);k.box(q+UP*t*2.2+N*e*.2,U,UP,4.75,.62,.8,6,'Wood',ch=.06)
            k.box(q+N*e*.28,UP,U,3.8,.26,.24,5,'Wood');k.box(q+N*e*.3,U,UP,3.1,.26,.44,5,'Wood')
        for t in(-1,1):
            if shut=='gone' and t>0:continue
            d=(U*t+N*.18).normalized();k.box(c+N*1.32+U*t*2.2+d*1.0+UP*(-.25 if shut=='hang' and t>0 else 0),(UP+U*(.13 if shut=='hang' and t>0 else 0)).normalized(),d,4.3,1.9,.28,(1,2)[t>0],'Hull',ch=.05)
    window(-8.3,-8,0,-1,'ok');window(1.5,8,0,1,'gone');window(-13+1,-1.5,1,-1,'ok')
    # pintu terbuka ke luar, menempel dinding depan
    d=(X*1.0-Z_*.12).normalized();c=W(3.1,0,-9.35)
    for i in range(4):k.box(c+d*(.75+1.45*i)+UP*4.7,UP,d,8.8,1.4,.36,r.choice((0,1,2)),'Hull',ch=.05)
    for y in(2,7.4):k.box(c+d*2.9+UP*y-Z_*.28,d,UP,5.4,.7,.3,IRON,'Metal',ch=.02)
    # atap sirap kayu; langit-langit & bibir atap menutup inti dari bawah
    slope(ks('CottageRoof'),o_,X,Z_,hx,hz,ye,yr,'shingle');k=ks('CottageRoof');n=12;k.box(o_+UP*(yr+.72),X,Z_,2*hx+2.6,2.4,1.5,6,'Wood',ch=.35)   # papan bubungan
    for i in range(n):k.box(W(-hx+.55+(2*hx-1.1)*(i+.5)/n,11.62,0),Z_,X,2*hz-.1,(2*hx-1.1)/n-.05,.4,r.choice((0,1,2,5)),'Hull',ch=.05)
    for s in(-1,1):k.box(W(0,12.45,s*(hz-.05)),X,UP,2*hx+1.2,2.4,.7,5,'Wood',ch=.1)
    for s in(-1,1):   # dinding segitiga papan tegak
        e=hx-.02;slab(k,'Hull',[W(s*(e-.7),11.7,-hz+.35),W(s*(e-.7),11.7,hz-.35),W(s*(e-.7),13.2,hz-.35),W(s*(e-.7),22.95,0),W(s*(e-.7),13.2,-hz+.35)],X*s*.65,8)
        m=11;w=(2*hz-1.0)/m;top=lambda z:13.05+9.5*(1-abs(z)/hz)
        for i in range(m):
            z0=-hz+.5+w*i+.03;z1=z0+w-.06;t=s*(e+.1+.12*(i%2))
            P=[W(t,11.75,z0),W(t,11.75,z1),W(t,top(z1),z1)]+([W(t,top(0),0)] if z0<0<z1 else [])+[W(t,top(z0),z0)];slab(k,'Hull',P,X*s*.24,8)
        for q in(-1,1):e_=hx+.68;k.beam(W(s*e_,yr-f+.3,0),W(s*e_,ye-f+.1,q*(hz+.25)),1.0+.24*(q>0),.5+.24*(q>0),6,'Wood',w=UP,ch=.08)
    for y0,y1,a in((17.5,24.2,3.6),(24.2,25.1,4.3)):S(7.6,(y0+y1)/2,4.6,a,y1-y0,a-.3,'Stone')
    # dalam: lantai papan, balok, meja kecil
    k=ks('CottageRoom');n=13
    for i in range(n):k.box(W(-10.9+21.8*(i+.5)/n,-.06,0),Z_,X,13.9,21.8/n-.06,.5,r.choice((0,1,2,5)),'Wood',ch=.06,plank=True)
    k.box(W(-.3,.1,-8),X,Z_,6.0,2.5,.5,5,'Wood',ch=.06,plank=True);S_=lambda *a:None
    for x in(-7,0,7):k.beam(W(x,10.95,-6.9),W(x,10.95,6.9),1.1,1.2,6,'Wood',ch=.12)
    lantern(k,W(0,8.4,0));lantern(k,W(-5.4,8.2,-9.9));k.beam(W(-5.4,9.9,-9),W(-5.4,9.9,-10.1),.3,.3,IRON,'Metal')
    ks('CottageStep');stone(ks('CottageStep'),W(-.3,.0,-10.6),yaw,(3.6,.3,1.5),.1,'Stone')
def bed(k,b):   # ranjang susun penjaga: dua tilam jerami
    W,X,Z_,w,h,d=frame(b);k=ks('CottageRoom')
    for a in(-1,1):
        for c in(-1,1):k.beam(W(a*(w/2-.25),.2,c*(d/2-.3)),W(a*(w/2-.25),h-.3,c*(d/2-.3)),.5,.5,5,'Wood')
    for y in(2.0,7.2):
        k.box(W(0,y,0),Z_,X,d-.2,w-.2,.5,1,'Wood',ch=.05);k.box(W(0,y+.55,0),Z_,X,d-.8,w-.6,.62,CREAM,'Canvas',ch=.16);k.box(W(0,y+1.05,-d/2+1.1),X,Z_,w-.9,1.1,.5,CREAM,'Canvas',ch=.14);k.box(W(0,y+.82,.9),Z_,X,d-3.4,w-.35,.3,BLUE,'Canvas',ch=.1)
# ---------- kuil api ----------
def dais(k,b):
    W,X,Z_,w,h,d=frame(b);k=ks('Shrine');n=5;c=w/n;t=h-.5
    for i in range(n):
        for j in range(n):
            x,z=-w/2+c*(i+.5),-d/2+c*(j+.5)
            if t<.9 and abs(abs(x)+abs(z))<w*.66 and not(abs(x)>w*.35 and abs(z)>w*.35):continue   # tertutup lantai atas
            stone(k,W(x,h/2+.02-.2,z),b.get('Yaw'),(c/2-.05,h/2+.2,c/2-.05),.14,'Stone')
def pillar(k,b):   # pilar batu; yang pendek = patah
    W,X,Z_,w,h,d=frame(b);k=ks('Shrine');r=k.r;yaw=b['Yaw'];whole=h>11
    stone(k,W(0,.95,0),yaw,(1.95,1.0,1.95),.2,'Stone');y=1.9;end=h-1.5 if whole else h-1.2;m=3 if whole else 2
    for i in range(m):t=(end-1.9)/m;stone(k,W(r.uniform(-.06,.06),y+t/2,r.uniform(-.06,.06)),yaw+r.uniform(-3,3),(1.5-.05*i,t/2-.02,1.5-.05*i),.26,'Stone');y+=t
    if whole:stone(k,W(0,end+.35,0),yaw,(1.75,.36,1.75),.16,'Stone');stone(k,W(0,end+1.1,0),yaw,(2.05,.4,2.05),.16,'Stone')
    else:   # patahan miring
        s=1.36;P=[W(a*s,end-.1,c*s) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))];T=[W(a*s*.96,end+e,c*s*.96) for a,c,e in((-1,-1,1.5),(1,-1,.5),(1,1,.15),(-1,1,.9))]
        for i in range(4):j=(i+1)%4;quad(k,'Stone',[P[i],P[j],T[j],T[i]],(P[i]+P[j])/2-W(0,end-.1,0))
        for q in((0,1,2),(0,2,3)):quad(k,'Stone',[T[i] for i in q],UP)
def shrine():
    k=ks('Shrine');Q=[b for b in BL if b['Name']=='Pillar'];tip=lambda b:V((b['Position'][0],b['Position'][1]+b['Size'][1],b['Position'][2]))
    for i,j in((3,4),(6,7),(0,1)):   # ambang batu di atas pilar yang masih berpasangan
        a,c=tip(Q[i]),tip(Q[j]);y=max(a.y,c.y);a.y=c.y=y+.98;d=(c-a).normalized();m=(a+c)/2;L=(c-a).length/2+1.5;stone(k,m,-math.degrees(math.atan2(d.z,d.x)),(L-.0,.95,1.35),.24,'Stone')
    r=random.Random(6);b=first('FirePedestal');o=V(b['Position']);y0=first('Dais')['Position'][1]+.5+.95   # serpihan di sekitar pilar patah, <= 0,6 stud
    for i in(2,5):
        p=V(Q[i]['Position'])
        for q in range(4):a=q*1.6+r.uniform(-.5,.5);s=r.uniform(.3,.6);e=p+V((math.cos(a)*r.uniform(2.9,4.4),0,math.sin(a)*3.2));e.y=y0-.95+s*.2;stone(k,e,r.uniform(0,90),(s*1.3,s*.6,s),.12,'Stone')
def pedestal(k,b):   # tungku api abadi: undakan batu, mangkuk besi, bara; lentera pembawa api tergantung di sisi depan
    W,X,Z_,w,h,d=frame(b);k=ks('FireBowl');yaw=b['Yaw'];y=.55
    for a,t in((3.05,.9),(2.45,.8)):stone(k,W(0,y+t/2-.1,0),yaw,(a,t/2+.1,a),.2,'Stone');y+=t
    stone(k,W(0,y+1.5,0),yaw,(1.55,1.55,1.55),.3,'Stone');y+=3.0;stone(k,W(0,y+.3,0),yaw,(2.1,.35,2.1),.16,'Stone');y+=.6
    c=W(0,y,0);k.lathe(tuple(c),[(0,0),(1.5,0),(2.5,.7),(3.0,1.9),(3.15,2.0),(2.75,2.0),(2.4,1.5),(0,1.4)],12,IRON,smooth=False)
    for i in range(8):a=i*.785;e=V((math.cos(a),0,math.sin(a)));k.beam(c+e*2.95+UP*1.7,c+e*3.3+UP*3.4,.3,.3,IRON,'Metal')
    for i in range(11):a=i*2.4;q=.55*math.sqrt(i);k.box(c+V((math.cos(a)*q,1.75+.35*(1.9-q),math.sin(a)*q)),V((math.cos(i),.2,math.sin(i))),UP,1.0,.75,.7,(RED,OCHRE,OCHRE)[i%3],'Canvas',ch=.14)
    LAMPS.append(c+UP*3.4);FIRES.append(c+UP*3.0)
    for s in(-1,1):k.beam(W(0,y-.6,s*1.4),W(0,y-.2,s*4.3),.32,.32,IRON,'Metal')
    k=ks('FlameLantern');p=W(0,y-2.2,-4.1);lantern(k,p,False);k.box(p,UP,X,.8,.9,.9,OCHRE,'Canvas',ch=.05)
# ---------- kawasan ----------
def ruin(k,b):
    W,X,Z_,w,h,d=frame(b);ax=0 if w>d else 1;L,D=max(w,d),min(w,d);masonry(ks('OilHouse'),W,ax,-L/2+.02,L/2-.02,.1,h,-D/2,D/2,b.get('Yaw'),'Stone',2.0,3.6,3.2)
def garden(k,b):
    W,X,Z_,w,h,d=frame(b);k=ks('Garden');r=k.r;yaw=b.get('Yaw')
    for z in(-1,1):
        for i in range(4):stone(k,W(-w/2+w*(i+.5)/4,h/2+.05,z*(d/2-.4)),yaw+r.uniform(-4,4),(w/8-.05,h/2+r.uniform(.0,.08),.5),.18,'Rock')
    for x in(-1,1):stone(k,W(x*(w/2-.4),h/2+.02,0),yaw,(.5,h/2,d/2-1.0),.18,'Rock')
    for i in range(3):stone(k,W(0,h-.42,(i-1)*1.5),yaw,(w/2-.85,.3,.68),.26,'Soil')   # guludan tanah
    for i in range(4):   # labu musim gugur
        c=W(-w/2+2+(w-4)*i/3+r.uniform(-.4,.4),h-.1,r.uniform(-1.4,1.4));s=r.uniform(.6,.95);k.lathe(tuple(c),[(0,.0),(s*.75,.0),(s,s*.55),(s*.72,s*1.1),(0,s*1.0)],8,OCHRE,'Canvas');k.beam(c+UP*s*.95,c+UP*s*1.4,.16,.16,2,'Wood')
def lamppost(k,b):   # tiang lentera padam di jalur pembawa api
    W,X,Z_,w,h,d=frame(b);k=ks('Trail'+area(V(b['Position'])));tube(k,[W(0,0,0),W(0,h*.5,0),W(0,h-.1,0)],[.72,.6,.5],7,'Bark',5);k.box(W(0,.75,0),UP,X,.8,1.7,1.7,6,'Wood',ch=.2);k.beam(W(-.7,h-.9,0),W(2.5,h-.9,0),.42,.42,5,'Wood');k.beam(W(.2,h-2.6,0),W(1.7,h-1.0,0),.32,.2,6,'Wood');lantern(k,W(2.0,h-3.0,0),False)
def slip(k,b):   # tanjakan 24 stud ke laut di Boathouse = peluncur perahu dari papan; lainnya undakan alami
    if b['Size'][0]<23:return incline(k,b)
    W=local(b);w,h,l=b['Size'];n=round(w/2.4);k=ks('Slip');X=rot(b.get('Yaw'))@V((1,0,0))
    for i in range(n):x=-w/2+w*(i+.5)/n;e=k.r.uniform(0,.8);k.beam(W(x,-e*h/l,-l/2-e),W(x,h+.02,l/2+.5),w/n-.08,.6,k.r.choice((0,1,2,5)),'Wood',w=X,ch=.08)
    for x in(-w*.2,w*.2):k.beam(W(x,-.28,-l/2-2),W(x,h+.36,l/2+.6),1.5,.7,6,'Wood',w=X,ch=.12)
def ground():   # tinggi lantai bila seluruh lingkaran jari-jari q datar; None di tanjakan, tepi, atau dekat benda
    T=[(b,rot(b.get('Yaw')).transposed()) for b in BL if b['Name'] in('Terrace','Pad') or b.get('Shape')=='Ramp'];busy=[(b,rot(b.get('Yaw')).transposed()) for b in BL if b['Name'] in('Boulder','Peak','TreeTrunk','LampPost','Pillar','Dais','CampLog','FirePedestal','TowerWall','HallWall')]
    def f(x,z,q):
        H_=[]
        for dx,dz in((0,0),(q,0),(-q,0),(0,q),(0,-q)):
            t=0
            for b,M in T:
                p=M@V((x+dx-b['Position'][0],0,z+dz-b['Position'][2]))
                if abs(p.x)<b['Size'][0]/2 and abs(p.z)<b['Size'][2]/2:t=max(t,99 if b.get('Shape') else b['Position'][1]+b['Size'][1])
            H_.append(t)
        if max(H_)>min(H_)+.01 or max(H_)>50:return None
        for b,M in busy:
            p=M@V((x-b['Position'][0],0,z-b['Position'][2]))
            if abs(p.x)<b['Size'][0]/2+q and abs(p.z)<b['Size'][2]/2+q:return None
        return H_[0]
    return f
def works():   # atap gubuk, jalan setapak kuil -> puncak, api, cetak titik lampu
    for q in roofs('ShedRoof'):shed(ks('BoatShed'),q,'shingle',near(q,'Post',20));lantern(ks('BoatShed'),q[0]+UP*(q[5]-3.4))
    k=ks('Trail');G=ground();r=random.Random(8);P_=[(113,79),(112,46),(106,16),(102,-9),(89,-13),(78,-28),(62,-31),(59,-12),(61,20)];n=0;last=[]
    for (x0,z0),(x1,z1) in zip(P_,P_[1:]):
        L=math.dist((x0,z0),(x1,z1));m=int(L/3.7)
        for i in range(m):
            u=(i+.5)/m;x,z=x0+(x1-x0)*u+r.uniform(-.8,.8),z0+(z1-z0)*u+r.uniform(-.8,.8);y=G(x,z,1.9)
            if y is None or any(math.dist((x,z),q)<3.7 for q in last):continue
            last.append((x,z))
            stone(k,(x,y+.02,z),math.degrees(math.atan2(x1-x0,z1-z0))+r.uniform(-20,20),(r.uniform(1.4,2.0),.17+.04*(i%2),r.uniform(1.0,1.4)),.1,'Rock');n+=1
    print('SETAPAK',n);f=lambda Q:[tuple(round(q,1) for q in p) for p in Q];print('ANCHOR lampu',f(LAMPS));print('ANCHOR api',f(FIRES))
def bare(k,b):crag(ks('Peak') if b['Name']=='Peak' else k,b,b['Position'][1]+b['Size'][1]+.02,'RockDark' if b['Tone']=='RockDark' else 'Rock',False)
none=lambda k,b:None
for n_ in('Post','ShedRoof','HallWall','HallRoof','TowerWall','TowerBody','Lintel'):SPECIAL[n_]=none
SPECIAL.update(Ramp=slip,Peak=bare,Boulder=bare,BellFrame=bell,Hearth=hearth,WarTable=wartable,Bunks=bed,Crates=crates,BoatRack=boatrack,FishRack=fishrack,LogPile=lambda k,b:logpile(ks('Piles'+area(V(b['Position']))),b),CampLog=camplog,Dais=dais,Pillar=pillar,FirePedestal=pedestal,RuinWall=ruin,GardenBed=garden,LampPost=lamppost)
FINISH[:0]=[tower,cottage,shrine,works]
VIEWS=[((150,62,-190),(5,18,10),24),((60,24,-40),(-10,30,12),20),((160,22,150),(110,8,92),20),((84,13,70),(120,8,98),17),((-98,20,-6),(-62,14,20),20),((-20,22,-34),(-22,40,22),18),((-190,22,-20),(-140,8,14),22),((-150,18,150),(-100,8,108),22),
    ((108,20,-124),(138,6,-78),20),((-140,20,-130),(-100,4,-96),20),((-15.5,18.5,18.6),(-26,18,24.5),14),((-60.5,15,11),(-70,12,23),14),((112,16,30),(40,26,0),20),((0,250,-40),(0,0,0),22),((-40,74,-14),(-21,66,22),20),((-190,70,190),(0,14,0),24)]
_shots=shots
def shots(name,cams,**kw):   # CAMS = nomor sudut (heksadesimal)
    for i,p in enumerate(LAMPS):   # perkiraan PointLight di game
        l=bpy.data.lights.new(f'lamp{i}','POINT');l.energy=2600;l.color=(1,.62,.3);l.shadow_soft_size=.4;o=bpy.data.objects.new(l.name,l);o.location=(p.x,-p.z,p.y-1.4);bpy.context.scene.collection.objects.link(o)
    bpy.context.scene.cycles.transparent_max_bounces=64
    pick=os.environ.get('CAMS')
    if name.endswith('_arah'):cams=[cams[int(i)] for i in pick or '01234567'];name+=(pick or 'x')+'_'
    elif not name.endswith('_rock'):cams=[VIEWS[int(i,16)] for i in pick or '01234567'];name+=(pick or 'x')+'_'
    _shots(name,cams,**kw)
