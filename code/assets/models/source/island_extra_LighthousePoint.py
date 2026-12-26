# Bentuk khas Lighthouse Point (tema Birch Meadow): mercusuar tua yang mati, pondok penjaga, kuil api, Boathouse, lonceng kabut, Oil House;
# rev 3: bukit batu 24 stud dengan lorong di bawahnya (cliff_kit.py, balok Overhead).
# Tanpa kemewahan (Tipe 2, user 2026-12-24): plester kusam & mengelupas, kayu pucat, besi. Dijalankan oleh island_model.py. Tanpa tekstur baru.
# Kontrak nama mesh yang digerakkan script (vault World_and_Enemies 2 "Lighthouse Point"): FlameLantern_*, LighthouseLamp_*, FogBell_Bronze. Bahan Ember = bagian yang menyala; di game Neon sewarna BeaconConfig.Color (World/BeaconTint).
CELL=(62,53)
def tex_(n,g):MATS[n]=mat(g,0);MATS[n].name=n
for n_,g_ in(('Metal','ShipTrim'),('Canvas','Cloth'),('Hull','ShipWood'),('Plaster','Plaster'),('Band','Plaster'),('Stone','FortStone'),('Soil','Sand'),('Bronze','ShipTrim'),('Ember','Cloth')):tex_(n_,g_)
EXTRA_SCALE.update(Plaster=9.,Band=9.,Stone=13.,Soil=12.)   # panjang satu ubin tekstur (stud)
THEMES[ID]=dict(Rock='Rock',tint=dict(Rock=(.93,.93,.94),RockDark=(.70,.68,.68),Grass=(1,1,1),Sand=(.96,.95,.95),Bark=(.86,.82,.76),Wood=(.80,.78,.74),Hull=(.78,.75,.70),Canvas=(.80,.80,.80),Plaster=(.93,.91,.86),Band=(.62,.36,.29),Stone=(.92,.89,.83),Soil=(.40,.32,.25),Bronze=(.59,.38,.19),Ember=(.24,.88,.92)))
i_=bpy.data.images.load(f'{TX}AmberGrass_Color.png');i_.colorspace_settings.name='sRGB'
for n_ in MATS['Grass'].node_tree.nodes:
    if n_.type=='TEX_IMAGE' and n_.image.colorspace_settings.name=='sRGB':n_.image=i_
DECOR_LIBS['BirchMeadow']=['Birch%s_Birch%s'%(n,g) for n in('Tall','Clump','Oak','Grass','Flower','Shrub') for g in('Bark','Leaf')]
exec(open(f'{AV[1]}/wood_kit.py',encoding='utf8').read())
exec(open(f'{AV[1]}/camp_kit.py',encoding='utf8').read())
RIM=24.;CLIFF_FROM=13.;CLIFF_BUDGET=int(os.environ.get('BUDGET','10400'));CLIFF_VOXEL=.8;CLIFF_SEED=23;VINES=()
exec(open(f'{AV[1]}/cliff_kit.py',encoding='utf8').read())
HIDDEN_EXTRA|={'Post','ShedRoof','LogPile','CampLog','BellFrame','Hearth','Crates','WarTable','Bunks','BoatRack','FishRack','Dais','Pillar','FirePedestal','RuinWall','LampPost','GardenBed','SpiralStep','TowerFloor','Gallery','Railing','DomePost','LampStand','BellBase','BellPost'}   # sama dengan Core.Hidden; TowerWall, TowerColumn, TowerRoof, Lintel, HallWall, HallRoof punya inti terlihat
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
N_=20
HT,STEP,RISE,TURN,START,LAND=43.2,72,.6,16,50,8   # sama dengan tools/island_lighthouse_point.py
def tower():   # mercusuar yang bisa dinaiki: selubung meruncing, tangga putar batu mengelilingi kolom, balkon & ruang lampu terbuka
    b=first('TowerColumn');o=V(b['Position']);R=rot(b['Yaw']);o.y+=.5;r_=random.Random(3)
    P=lambda a,r,y:o+R@V((math.sin(a)*r,y,-math.cos(a)*r))   # a = 0: arah pintu
    out=lambda a:R@V((math.sin(a),0,-math.cos(a)))
    ang=lambda d:[d+(2*math.pi-2*d)*i/(N_-1) for i in range(N_)]
    AO_,AI=ang(math.asin(3.0/14.7)),ang(math.asin(3.0/10.0));RAD=lambda y:15.0-1.7*max(y,0)/HT
    def band(k,g,r0,r1,y0,y1,A,sign=1,door=False,flat=False):
        for i in range(N_):
            j=(i+1)%N_
            if i==N_-1 and door:continue
            a,c=A[i],A[j]+(2*math.pi if j==0 else 0);m=(a+c)/2;s=SCALE[g];q=max(r0,r1);e=abs(r1-r0) if flat else 0
            k.face(g,[P(a,r0,y0),P(c,r0,y0),P(c,r1,y1),P(a,r1,y1)],[(a*q/s,y0/s),(c*q/s,y0/s),(c*q/s,(y1+e)/s),(a*q/s,(y1+e)/s)],(UP*sign if flat else out(m)*sign))
    k=ks('TowerBase');OUT_=[(-1.2,16.1,'Stone'),(2.7,15.85,'Stone'),(3.1,RAD(3.1),'Stone'),(9.6,RAD(9.6),'Plaster'),(14,RAD(14),'Plaster')]
    for (y0,r0,_),(y1,r1,g) in zip(OUT_,OUT_[1:]):band(k,g,r0,r1,y0,y1,AO_,1,y1<=9.6)
    for y0,y1 in zip((-1.2,9.6,18,27,35),(9.6,18,27,35,HT)):band(ks('TowerBase' if y1<10 else 'TowerInside'),'Stone',10.0,10.0,y0,y1,AI,-1,y1<=9.6)
    for e,i in((1,0),(-1,N_-1)):   # kusen batu
        for (y0,r0,_),(y1,r1,_) in zip(OUT_[:3],OUT_[1:4]):quad(k,'Stone',[P(AO_[i],r0,y0),P(AO_[i],r1,y1),P(AI[i],10.0,y1),P(AI[i],10.0,y0)],R@V((-e,0,0)))
        for y0,y1 in((-.4,2.2),(2.25,4.6),(4.65,7.2),(7.25,9.6)):w=1.5+.5*(round(y0)%2);stone(k,o+R@V((e*(2.84+w/2),(y0+y1)/2,-15.0)),b['Yaw'],(w/2,(y1-y0)/2,.95),.18,'Stone')
    quad(k,'Stone',[P(AO_[0],RAD(9.6),9.6),P(AO_[-1],RAD(9.6),9.6),P(AI[-1],10.0,9.6),P(AI[0],10.0,9.6)],-UP)
    stone(k,o+R@V((0,10.55,-15.0)),b['Yaw'],(5.2,.95,1.05),.2,'Stone');stone(k,o+R@V((0,-.05,-15.7)),b['Yaw'],(3.9,.32,2.0),.1,'Stone')
    quad(k,'Stone',[P(2*math.pi*i/N_+.2,10.3,.14) for i in range(N_)],UP)
    # ---- dalam: kolom, tangga putar, lampu
    k=ks('TowerInside');n=12;C_=[2*math.pi*i/n for i in range(n)]
    for y0,y1 in((-.5,11),(11,22),(22,33),(33,HT+.02)):
        for i in range(n):
            a,c=C_[i],C_[i]+2*math.pi/n;s=SCALE['Stone'];k.face('Stone',[P(a,4.15,y0),P(c,4.15,y0),P(c,4.15,y1),P(a,4.15,y1)],[(a*4.15/s,y0/s),(c*4.15/s,y0/s),(c*4.15/s,y1/s),(a*4.15/s,y1/s)],out((a+c)/2))
    quad(k,'Stone',[P(a,4.15,HT+.02) for a in C_],UP)
    def sector(k,g,a0,a1,r0,r1,y0,y1,nosing=0):   # anak tangga / lantai berbentuk juring
        m=(a0+a1)/2;A=[a0,m,a1];s=SCALE[g];uv=lambda a,r:((math.sin(a)*r)/s,(math.cos(a)*r)/s)
        for (a,c) in zip(A,A[1:]):
            k.face(g,[P(a,r0,y1),P(c,r0,y1),P(c,r1,y1),P(a,r1,y1)],[uv(a,r0),uv(c,r0),uv(c,r1),uv(a,r1)],UP)
            k.face(g,[P(a,r0,y0),P(c,r0,y0),P(c,r1,y0),P(a,r1,y0)],[uv(a,r0),uv(c,r0),uv(c,r1),uv(a,r1)],-UP)
        for a,e in((a0,-1),(a1,1)):k.face(g,[P(a,r0,y0),P(a,r1,y0),P(a,r1,y1),P(a,r0,y1)],[(r0/s,y0/s),(r1/s,y0/s),(r1/s,y1/s),(r0/s,y1/s)],R@V((math.cos(a)*e,0,math.sin(a)*e)))
    rad_=math.radians
    for i in range(1,STEP+1):
        c=START+TURN*(i-1);top=RISE*i;low=top<6.5;sector(ks('TowerStairs'+'ABCD'[(i-1)*4//STEP]),'Stone',rad_(c-8),rad_(c+8),4.12,10.12,-.3 if low else top-1.0,top+.02)
    for i in range(0,LAND,2):c=START+TURN*(STEP+i);sector(ks('TowerTop'),'Stone',rad_(c-8),rad_(c+24),4.12,10.12,HT-1.0,HT+.02)
    for a,y in((95,9.0),(200,22.5),(330,33.5)):   # lentera di dinding, setinggi 8 di atas anak tangganya
        p=P(rad_(a),9.0,y);k=ks('TowerInside');k.beam(P(rad_(a),10.1,y+1.6),P(rad_(a),8.9,y+1.6),.3,.3,IRON,'Metal');lantern(k,p)
    # ---- selubung luar: plester kusam, pita merah pudar, jendela celah
    k=ks('TowerShaft');A=AO_;Y=[14,19,24,30,36,HT-.02]
    for y0,y1 in zip(Y,Y[1:]):band(k,'Band' if 23<y0<33 else 'Plaster',RAD(y0),RAD(y1),y0,y1,A)
    def hoop(k,g,y,r,h,d):
        band(k,g,r+d,r+d,y,y+h,A);band(k,g,r+d,r-.6,y+h,y+h,A,1,False,True);band(k,g,r-.6,r+d,y,y,A,-1,False,True)
    hoop(k,'Stone',13.5,RAD(13.5),1.0,.5);hoop(k,'Stone',38.4,RAD(38.4),.9,.34)
    face=lambda a:min(range(N_-1),key=lambda i:abs((A[i]+A[i+1])/2-a%(2*math.pi)))
    def wall(a,y):i=face(a);m=(A[i]+A[i+1])/2;n=out(m);return m,n,n.cross(UP),o+n*(RAD(y)*math.cos((A[i+1]-A[i])/2))+UP*y
    for a,y in((.9,18.0),(2.5,20.6),(4.2,16.8),(5.3,26.5),(3.3,31.8),(1.7,34.8),(4.8,36.0),(2.9,7.4)):   # plester mengelupas: bata di baliknya
        m,n,t,c=wall(a,y);tilt=(UP-n*.04).normalized();n_=k.r.choice((3,4,5));q_=k.r.uniform(1.4,1.9)
        for e in range(n_):
            v=(e-(n_-1)/2)*.82;half=q_*math.sqrt(max(1-(v/(n_*.5))**2,.12))*k.r.uniform(.8,1.1);u=-half+k.r.uniform(0,.3)
            while u<half-.35:
                ww=min(k.r.uniform(.9,1.6),half-u+.2);stone(k,c+t*(u+ww/2)+tilt*v,-math.degrees(m)+b['Yaw'],(ww/2-.04,.38,.24+.06*((e+int(u*3))%2)),.1,'Stone');u+=ww
    for a,y in((.45,20.5),(3.7,24.6),(5.8,30.5),(2.0,28.0),(3.1,40.6-3.4)):
        m,n,t,c=wall(a,y);tilt=(UP-n*.04).normalized();k.box(c+n*.1,tilt,t,3.4,1.5,.7,IRON,'Metal',ch=.03)
        for s in(-1,1):k.box(c+t*s*1.05+n*.12,tilt,t,4.0,.65,1.3,5,'Wood',ch=.08);stone(k,c+tilt*s*2.15+n*.1,-math.degrees(m)+b['Yaw'],(1.7,.36,.85),.12,'Stone')
    # ---- balkon
    k=ks('Gallery');y=HT;E=[2*math.pi*(i+.5)/20 for i in range(20)]
    for i in range(20):n=out(2*math.pi*i/20);k.beam(o+n*12.6+UP*(y-4.2),o+n*16.6+UP*(y-1.1),1.0,1.05,6,'Wood',ch=.1)
    G=[2*math.pi*(i-.5)/20 for i in range(20)]
    band(k,'Stone',17.6,17.6,y-1.0,y-.1,G);band(k,'Stone',17.6,9.95,y-.1,y-.1,G,1,False,True);band(k,'Stone',12.8,17.6,y-1.0,y-1.0,G,-1,False,True)
    for i in range(20):   # pagar besi; kolisinya balok Railing + penghalang tak terlihat
        p,q=P(G[i],17.0,y),P(G[(i+1)%20],17.0,y);k.beam(p,p+UP*4.35,.34,.34,IRON,'Metal')
        for h in(2.1,4.0):k.beam(p.lerp(q,.02)+UP*h,p.lerp(q,.98)+UP*h,.24,.24,IRON,'Metal')
    # ---- ruang lampu terbuka: tiang & kubah
    D_=[math.radians(36*i+18) for i in range(10)]
    for a in D_:
        p=P(a,11.6,0);k.beam(p+UP*(y-.2),p+UP*(y+11.4),.95,.95,IRON,'Metal',w=out(a));k.box(p+UP*(y+.45),UP,out(a),.9,1.5,1.5,IRON,'Metal',ch=.1)
    for i in range(10):p,q=P(D_[i],11.6,y+11.0),P(D_[(i+1)%10],11.6,y+11.0);k.beam(p.lerp(q,.03),p.lerp(q,.97),.8,.5,IRON,'Metal')
    t1=y+11.4;c=V((o.x,o.y,o.z))
    k.lathe(tuple(c),[(0,t1),(13.6,t1),(13.8,t1+.55),(12.4,t1+1.5),(10.6,t1+3.9),(7.6,t1+6.2),(3.4,t1+7.7),(2.2,t1+7.9),(2.1,t1+9.6),(2.7,t1+9.8),(2.0,t1+11.2),(0,t1+11.7)],20,IRON,smooth=False)
    top=o+UP*(t1+11.4);k.beam(top,top+UP*5.4,.32,.32,IRON,'Metal');X=R@V((1,0,0));q=top+UP*3.6;k.beam(q-X*2.6,q+X*2.6,.26,.26,IRON,'Metal');k.box(q+X*2.8,X,UP,1.6,1.4,.5,IRON,'Metal',ch=.02,taper=.3);k.box(q-X*2.7,X,UP,1.4,1.1,.5,IRON,'Metal',ch=.02)
    # ---- lampu: mangkuk api di atas kolom, padam sampai quest selesai (Ember = bara; script yang menyalakan)
    k=ks('LighthouseLamp');stone(k,o+UP*(y+.5),b['Yaw'],(2.25,.6,2.25),.2,'Stone');stone(k,o+UP*(y+1.9),b['Yaw'],(1.5,.95,1.5),.25,'Stone');z=y+2.8
    k.lathe(tuple(o+UP*z),[(0,0),(1.4,0),(2.4,.7),(2.9,1.8),(3.05,1.9),(2.65,1.9),(2.3,1.4),(0,1.3)],12,IRON,smooth=False)
    for i in range(8):e=out(i*.785);k.beam(o+e*2.8+UP*(z+1.6),o+e*3.1+UP*(z+3.2),.3,.3,IRON,'Metal')
    for i in range(7):a=i*2.4;q=.6*math.sqrt(i);k.box(o+out(a)*q+UP*(z+1.6+.2*(1.6-q)),out(a*1.7)+UP*.2,UP,1.1,.8,.75,6,'Wood',ch=.14)
    PLACES['LampFire']=o+UP*(z+2.0)
PLACES={}
def fogbell():   # lonceng kabut besar di pusat pulau
    b=first('BellBase');W=local(b);o=W(0,0,0);y=.5;R=rot(b['Yaw']);X,Z_=R@V((1,0,0)),R@V((0,0,1));k=ks('FogBellHouse');w=b['Size'][0]
    for i in range(4):
        for j in range(4):c=w/4;stone(k,W(-w/2+c*(i+.5),.42,-w/2+c*(j+.5)),b['Yaw'],(c/2-.05,.88,c/2-.05),.16,'Stone')
    P_=[q for q in BL if q['Name']=='BellPost']
    for q in P_:
        p=V(q['Position']);h=q['Size'][1];k.beam(p+UP*.6,p+UP*(h+.4),1.9,1.9,5,'Wood',w=X,ch=.25);k.box(p+UP*1.6,UP,X,1.7,2.7,2.7,6,'Wood',ch=.25)
        for d in(X if (o-p).dot(X)>0 else -X,Z_ if (o-p).dot(Z_)>0 else -Z_):k.beam(p+UP*(h-4.6)+d*.6,p+UP*(h-.6)+d*4.4,.85,.8,6,'Wood')
    for s in(-1,1):k.beam(W(-7.4,y+15.1,s*6),W(7.4,y+15.1,s*6),1.4,1.4,5,'Wood',w=UP,ch=.15);k.beam(W(s*6,y+13.95,-7.2),W(s*6,y+13.95,7.2),1.3,1.2,6,'Wood',w=UP,ch=.15)
    k.beam(W(-7.0,y+14.0,0),W(7.0,y+14.0,0),1.9,1.9,6,'Wood',w=UP,ch=.3)
    for s in(-1,1):k.box(W(s*1.5,y+13.6,0),UP,X,2.9,.6,2.3,IRON,'Metal',ch=.1)
    q=min(roofs('ShedRoof'),key=lambda q:(q[0]-V((o.x,0,o.z))).length);slope(k,*q,'shingle')
    _,_,_,hx,hz,ye,yr=q;u=V((o.x,0,o.z))
    k.beam(u-X*(hx-.4)+UP*(yr-.55),u+X*(hx-.4)+UP*(yr-.55),.8,.9,6,'Wood')
    k.box(q[0]+UP*(yr+.72),X,Z_,2*hx+1.0,2.4,1.5,6,'Wood',ch=.35)
    for x in(-hx+1.7,hx-1.7):k.beam(u+X*x-Z_*(hz-.9)+UP*(ye+1.0),u+X*x+Z_*(hz-.9)+UP*(ye+1.0),.9,.8,6,'Wood');k.beam(u+X*x+UP*(ye+1.4),u+X*x+UP*(yr-.6),.7,.7,5,'Wood')
    k=ks('FogBell');c=W(0,y+7.4,0)
    k.lathe(tuple(c),[(0,4.4),(1.5,4.2),(2.0,2.6),(2.5,1.0),(3.0,0),(3.35,0),(3.45,.35),(3.0,1.1),(2.6,2.4),(2.35,3.9),(1.9,4.7),(1.0,5.1),(0,5.15)],16,1,'Bronze')
    for yy,rr in((.95,3.12),(3.5,2.48)):k.lathe(tuple(c+UP*yy),[(rr-.35,0),(rr+.12,0),(rr+.12,.34),(rr-.35,.34)],16,1,'Bronze',False)
    k.box(c+UP*5.5,UP,X,1.1,1.3,.7,1,'Bronze',ch=.15)   # tanpa pemukul: BellClapper dicari di quest
    k=ks('FogBellHouse');rope(k,W(4.5,y+13.2,-4.3),W(4.5,y+3.2,-4.3),0,.16);k.box(W(4.5,y+2.8,-4.3),UP,X,1.0,.42,.42,CREAM,'Canvas',ch=.1)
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
    for i in range(11):a=i*2.4;q=.55*math.sqrt(i);k.box(c+V((math.cos(a)*q,1.75+.35*(1.9-q),math.sin(a)*q)),V((math.cos(i),.2,math.sin(i))),UP,1.0,.75,.7,0,'Ember',ch=.14)
    FIRES.append(c+UP*3.0)
    for s in(-1,1):k.beam(W(0,y-.6,s*1.4),W(0,y-.2,s*4.3),.32,.32,IRON,'Metal')
    k=ks('FlameLantern');p=W(0,y-2.2,-4.1);lantern(k,p,False);k.box(p,UP,X,.95,.94,.94,0,'Ember',ch=.05)
# ---------- kawasan ----------
def ruin(k,b):
    W,X,Z_,w,h,d=frame(b);ax=0 if w>d else 1;L,D=max(w,d),min(w,d);masonry(ks('OilHouse'),W,ax,-L/2+.02,L/2-.02,.1,h,-D/2,D/2,b.get('Yaw'),'Stone',2.4,4.6,3.2)
def garden(k,b):
    W,X,Z_,w,h,d=frame(b);k=ks('Garden');r=k.r;yaw=b.get('Yaw')
    for z in(-1,1):
        for i in range(4):stone(k,W(-w/2+w*(i+.5)/4,h/2+.05,z*(d/2-.4)),yaw+r.uniform(-4,4),(w/8-.05,h/2+r.uniform(.0,.08),.5),.18,'Rock')
    for x in(-1,1):stone(k,W(x*(w/2-.4),h/2+.02,0),yaw,(.5,h/2,d/2-1.0),.18,'Rock')
    for i in range(3):stone(k,W(0,h-.42,(i-1)*1.5),yaw,(w/2-.85,.3,.68),.26,'Soil')   # guludan tanah
    for i in range(4):   # labu musim gugur
        c=W(-w/2+2+(w-4)*i/3+r.uniform(-.4,.4),h-.1,r.uniform(-1.4,1.4));s=r.uniform(.6,.95);k.lathe(tuple(c),[(0,.0),(s*.75,.0),(s,s*.55),(s*.72,s*1.1),(0,s*1.0)],8,OCHRE,'Canvas');k.beam(c+UP*s*.95,c+UP*s*1.4,.16,.16,2,'Wood')
def lamppost(k,b):   # tiang lentera padam di jalur pembawa api
    W,X,Z_,w,h,d=frame(b);k=ks('TrailPost');tube(k,[W(0,0,0),W(0,h*.5,0),W(0,h-.1,0)],[.72,.6,.5],7,'Bark',5);k.box(W(0,.75,0),UP,X,.8,1.7,1.7,6,'Wood',ch=.2);k.beam(W(-.7,h-.9,0),W(2.5,h-.9,0),.42,.42,5,'Wood');k.beam(W(.2,h-2.6,0),W(1.7,h-1.0,0),.32,.2,6,'Wood');lantern(k,W(2.0,h-3.0,0),False)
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
    for q in roofs('ShedRoof'):
        if q[3]<12:continue   # atap lonceng: fogbell()
        shed(ks('BoatShed'),q,'shingle',near(q,'Post',20));lantern(ks('BoatShed'),q[0]+UP*(q[5]-3.4))
    k=ks('Trail');G=ground();r=random.Random(8);PATHS=[[(113,79),(108,56),(94,58)],[(64,62),(42.6,43.5),(24.6,23.4)],[(-10.9,-16.0),(-29.0,-34.6),(-38,-46)],[(-44,-66),(-52,-84)],[(50.1,36.8),(76.5,18.3),(93.0,0.8)],[(77.0,-18.5),(57.0,-42.2)],[(34.2,-24.2),(11.9,-5.6),(1.5,5.2)],[(12.9,-10.5),(11.1,-30.4)],[(-9.0,-52.7),(2.1,-61.3)],[(20.8,-79.5),(-6,-86),(-34,-88),(-52,-88)],[(-66,-90),(-86,-96)],[(4.9,34.4),(1.4,20.1)],[(23.6,55.2),(7.2,71.3)]];n=0;last=[]
    for (x0,z0),(x1,z1) in [q for P_ in PATHS for q in zip(P_,P_[1:])]:   # jalan bawah lewat lorong & jalan atas lewat mercusuar
        L=math.dist((x0,z0),(x1,z1));m=int(L/4.9)
        for i in range(m):
            u=(i+.5)/m;x,z=x0+(x1-x0)*u+r.uniform(-.8,.8),z0+(z1-z0)*u+r.uniform(-.8,.8);y=G(x,z,1.9)
            if y is None or any(math.dist((x,z),q)<4.2 for q in last):continue
            last.append((x,z))
            stone(k,(x,y+.02,z),math.degrees(math.atan2(x1-x0,z1-z0))+r.uniform(-20,20),(r.uniform(1.4,2.0),.17+.04*(i%2),r.uniform(1.0,1.4)),.1,'Rock');n+=1
    print('SETAPAK',n);f=lambda Q:[tuple(round(q,1) for q in p) for p in Q];print('ANCHOR lampu',f(LAMPS));print('ANCHOR api',f(FIRES),'lampu mercusuar',f([PLACES['LampFire']]))
_put=put
def put(bm,M,c,dark,lid=1e9):   # bongkah tidak boleh masuk lorong: mulut & dindingnya dipotong serata kolisi, langit-langitnya dibiarkan >= 12 stud
    b=first('Overhead');o=V((b['Position'][0],0,b['Position'][2]));R=rot(b['Yaw']);T=R.transposed();D=b['Size'][2]/2+9
    for v in bm.verts:v.co=T@(M@v.co+c-o)   # ruang lorong: x melintang, z memanjang
    X=[v.co.x for v in bm.verts];Y=[v.co.y for v in bm.verts];Z=[v.co.z for v in bm.verts];w=7.6;i=len(PIECES)
    def cut(p,n):
        g=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=p,plane_no=n,clear_outer=True)['geom_cut'];bmesh.ops.holes_fill(bm,edges=[e for e in g if isinstance(e,bmesh.types.BMEdge)],sides=0);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    if len(bm.verts)>8 and max(Z)>-D and min(Z)<D and max(X)>-w-3 and min(X)<w+3:
        s=1 if (max(X)+min(X))/2>0 else -1
        if min(Y)<10:cut(V((s*w,9,0)),V((-s,-.16-.03*(i%3),.02*(i%3-1))).normalized())
        elif min(X)<w and max(X)>-w and min(Y)<16.8:cut(V((0,16.8+.35*(i%3),0)),V((.03*(i%3-1),-1,.05*(i%4-1.5))).normalized())
    if not bm.verts:bm.free();return
    _put(bm,R,o,dark,lid)
def passage():   # dinding lorong: bongkah yang hampir rata dengan kolisi setinggi pemain dan menjorok di atas kepala; dua lentera
    b=first('Overhead');W=local(b);r=random.Random(12);R=rot(b['Yaw']);D=b['Size'][2]/2;LID[0]=RIM-1.2;y0=1.;fl=4.6-b['Position'][1]
    for s in(-1,1):   # b berpusat di lx -2; dinding di +-8
        z=-D+1
        while z<D:
            hw=r.uniform(4,6.5);lean=r.uniform(3,7);p=W(s*8,0,z);n=R@V((-s,0,0));boulder(r,p.x,p.z,y0,21.,hw,5.,Vector((n.x,n.z)),.35-3.6*math.tan(math.radians(lean)),lean,r.uniform(.1,.4),r.random()<.4);z+=hw*r.uniform(1.2,1.5)
    k=ks('Passage')
    for x,z in((-5.2,-11),(5.0,9)):rope(k,W(x,1.2,z),W(x,-4.6,z),0,.14);lantern(k,W(x,-6.2,z))
def prune():   # muka yang tidak pernah terlihat dibuang: di bawah tanah, terkubur di dalam teras, atau di bawah hamparan rumput puncaknya sendiri
    def box(b):y=math.radians(b.get('Yaw') or 0);return b['Position'][0],b['Position'][2],math.cos(y),math.sin(y),b['Size'][0]/2,b['Size'][2]/2,tops(b)
    def in_(B,P,pad):
        x0,z0,c,s,w,d,_=B
        return all(abs((p.x-x0)*c-(p.z-z0)*s)<w-pad and abs((p.x-x0)*s+(p.z-z0)*c)<d-pad for p in P)
    T=[box(b) for b in BL if b['Name']=='Terrace'];M_=[box(b) for b in BL if massy(b)];n=m=0
    def hid(P,cliff):
        y0,y1=min(p.y for p in P),max(p.y for p in P)
        if y1<-.45 and all(abs(p.x)<GR[0]/2-2 and abs(p.z)<GR[2]/2-2 for p in P):return True
        return any(y1<B[6]-1.5 and in_(B,P,.6) for B in T) or cliff and any(B[6]-2.7<y0 and y1<B[6]-.4 and in_(B,P,1.4) for B in M_)
    for name,k in KS.items():
        if name=='Ground':continue   # ukurannya acuan letak (ANCHOR_CENTER)
        for g in k.f:n+=len(k.f[g]);k.f[g]=[f for f in k.f[g] if not hid(f[0],name.startswith('Cliff'))];m+=len(k.f[g])
    print('MASSA tampak',m,'dari',n)
def bare(k,b):crag(ks('Peak') if b['Name']=='Peak' else k,b,b['Position'][1]+b['Size'][1]+.02,'RockDark' if b['Tone']=='RockDark' else 'Rock',False)
none=lambda k,b:None
for n_ in('Bulge','Post','ShedRoof','HallWall','HallRoof','TowerWall','TowerColumn','TowerRoof','Lintel','SpiralStep','TowerFloor','Gallery','Railing','DomePost','LampStand','BellBase','BellPost'):SPECIAL[n_]=none
SPECIAL.update(Ramp=slip,Peak=bare,Boulder=bare,Hearth=hearth,WarTable=wartable,Bunks=bed,Crates=crates,BoatRack=boatrack,FishRack=fishrack,LogPile=lambda k,b:logpile(ks('Piles'+area(V(b['Position']))),b),CampLog=camplog,Dais=dais,Pillar=pillar,FirePedestal=pedestal,RuinWall=ruin,GardenBed=garden,LampPost=lamppost)
FINISH[:0]=[passage,tower,fogbell,cottage,shrine,works,cliffs,lawns,prune]
VIEWS=[((150, 75, -190), (5, 22, 10), 24), ((72.1, 12, 76.2), (13.2, 12, 10.8), 20), ((26.6, 10, 25.6), (-13.6, 10, -19.0), 14), ((-36.5, 10, -41.4), (6.5, 13, 3.3), 20), ((73.4, 38, -3.1), (-10.9, 34, 10.9), 18), ((-120, 40, 60), (-20, 24, 8), 20), ((-104, 42, -104), (120, 20, 98), 24), ((0, 270, -40), (0, 0, 0), 22), ((160, 30, 150), (20, 20, 30), 20), ((2.8, 32, -33.7), (-16.8, 40, 16.3), 15), ((-98, 20, -6), (-62, 14, 20), 20), ((84, 13, 70), (120, 8, 98), 17), ((-60, 24, -150), (-112, 12, -97), 20), ((10, 60, 170), (8, 16, 0), 20), ((19.9, 30, -89.4), (15.4, 20, -4.7), 18), ((11.9, 10, 9.3), (-20.3, 9, -26.4), 14)]
_shots=shots
def shots(name,cams,**kw):   # CAMS = nomor sudut (heksadesimal)
    for i,p in enumerate(LAMPS):   # perkiraan PointLight di game
        l=bpy.data.lights.new(f'lamp{i}','POINT');l.energy=2600;l.color=(1,.62,.3);l.shadow_soft_size=.4;o=bpy.data.objects.new(l.name,l);o.location=(p.x,-p.z,p.y-1.4);bpy.context.scene.collection.objects.link(o)
    bpy.context.scene.cycles.transparent_max_bounces=64
    pick=os.environ.get('CAMS')
    if name.endswith('_arah'):cams=[cams[int(i)] for i in pick or '01234567'];name+=(pick or 'x')+'_'
    elif not name.endswith('_rock'):cams=[VIEWS[int(i,16)] for i in pick or '01234567'];name+=(pick or 'x')+'_'
    _shots(name,cams,**kw)
