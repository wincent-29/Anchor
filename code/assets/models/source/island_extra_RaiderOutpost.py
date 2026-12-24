# Bentuk khas Raider Outpost (tema Pine Forest). Gaya: markas kumuh dari bangkai kapal (vault Ref_World_Pirate_Outpost): atap balai =
# lambung kapal terbalik, pagar tambal sulam, atap layar bekas, meriam, jangkar. DILARANG panji/bendera merah, karpet, & kemewahan apa pun; kain = putih kotor (user 2026-12-24).
# Dijalankan oleh island_model.py. Tanpa tekstur baru: kulit kayu, DockWood, ShipTrim (besi), Cloth. Kontrak nama mesh yang digerakkan
# script (vault World_and_Enemies 2 "Raider Outpost"): CageDoor_Metal, ArmoryDoor_Metal, OutpostFlag_Black, AlarmBell_Metal.
CELL=(62,53)
MATS['Metal']=mat('ShipTrim',0);MATS['Metal'].name='Metal';MATS['Canvas']=mat('Cloth',0);MATS['Canvas'].name='Canvas';MATS['Black']=mat('Cloth',0);MATS['Black'].name='Black';MATS['Hull']=mat('ShipWood',0);MATS['Hull'].name='Hull'
TINT=dict(Rock=(.66,.79,1.),RockDark=(.52,.63,.82),Grass=(.86,.80,.98),Sand=(.90,.92,.94),Bark=(.86,.80,.74),Wood=(.74,.72,.70),Hull=(.70,.68,.66),Canvas=(.74,.77,.88),Black=(.20,.20,.23))
THEMES[ID]=dict(Rock='Rock',tint=dict(TINT,RockDark=tuple(q**2.2 for q in TINT['RockDark'])))
DECOR_LIBS['PineForest']=[f'Pine{n}_Pine{g}' for n in('Tall','Twin','Young','Berry','Grass','Log') for g in('Bark','Leaf')]
exec(open(f'{AV[1]}/wood_kit.py',encoding='utf8').read())
MINE=('Post','ShedRoof','Palisade','Armory','ArmoryRoof','ArmoryDoor','LogPile','CampLog','Bridge','Platform','TowerDeck','Cage','CageDoor','BellFrame','Hearth','Workbench','Crates','GemShrine','WarTable','Bunks','WeaponRack','SawRack','BoatRack','FishRack','Cannon')
HIDDEN_EXTRA|=set(MINE)                          # sama dengan Core.Hidden; HallWall & HallRoof punya inti terlihat (kamera di dalam balai)
_kuv=K.uv;K.uv=lambda s,g,u,v,band:cuv(band%4,u,min(max(v,.02),.98)) if g in('Canvas','Black') else _kuv(s,'Wood' if g=='Hull' else g,u,v,band)
LOG_END=True;BROWN,GREY=(0,1,2),(5,6);SALVAGE=(0,1,2,2,3,5,6)   # papan bekas dari kapal yang berbeda-beda
_box=K.box
def lean(s,c,a,w,L,W,T,band,g='Wood',ch=None,plank=False,taper=1.0):   # batang tipis & isi peti tanpa bevel: 12 segitiga, bukan 28
    if plank or taper!=1 or not(min(W,T)<.75 or ch==.05):return _box(s,c,a,w,L,W,T,band,g,ch,plank,taper)
    c=V(c);a=V(a).normalized();w=V(w);w=(w-a*w.dot(a)).normalized();t=a.cross(w);u0=s.r.uniform(0,16)
    for n,b,x,h,big in((w,t,W,T,T),(-w,t,W,T,T),(t,w,T,W,W),(-t,w,T,W,W)):
        q=lambda i,j:c+n*x/2+a*i*L/2+b*j*h/2;v=.96 if big>.5 else .4;s.face(g,[q(-1,-1),q(1,-1),q(1,1),q(-1,1)],[s.uv(g,u0,.04,band),s.uv(g,u0+L,.04,band),s.uv(g,u0+L,v,band),s.uv(g,u0,v,band)],n)
    for e in(-1,1):s.face(g,[c+a*e*L/2+w*i*W/2+t*j*T/2 for i,j in((-1,-1),(1,-1),(1,1),(-1,1))],[s.uv(g,u0+i*W*.3,.5+j*.35,band) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))],a*e)
K.box=lean
LAMPS=[]   # titik cahaya: dicetak saat ekspor, disalin ke LIGHTS di generators/Island.luau
def frame(b):   # sumbu balok: W(x,y,z) dari alas; X & Z = arah samping; g = lantai (alas tertanam 0,5-0,6)
    R=rot(b.get('Yaw'));return local(b),R@V((1,0,0)),R@V((0,0,1)),*b['Size']
def flat(k,pts,band,n,uvs=None):   # lembar kain dua sisi
    for e in(-1,1):k.face('Canvas',[p+n*e*.07 for p in pts],uvs or [cuv(band,0,.05),cuv(band,4,.05),cuv(band,4,.95),cuv(band,0,.95)],n*e)
def lash(k,c,ax,rad,n=3):   # lilitan tali pengikat di sekeliling sumbu ax
    for i in range(n):q=c+ax*(i-(n-1)/2)*.36;tube(k,[q-ax*.15,q+ax*.15],[rad,rad],8,'Canvas',cap=True,band=CREAM)
def iron(k,C,rad,n=8,band=IRON):   # batang besi bulat
    m=len(k.f['Metal']);tube(k,C,rad,n,'Metal',4,cap=False);k.f['Metal'][m:]=[(q,[k.uv('Metal',u,.15+.7*(v%1),band) for u,v in uv],s) for q,uv,s in k.f['Metal'][m:]]
    for c,R_,d in((C[0],rad[0],C[0]-C[1]),(C[-1],rad[-1],C[-1]-C[-2])):
        d=d.normalized();a=d.cross(UP);a=a.normalized() if a.length>.05 else V((1,0,0));b=a.cross(d);k.face('Metal',[c+(a*math.cos(6.2832*q/n)+b*math.sin(6.2832*q/n))*R_ for q in range(n)],[k.uv('Metal',.2*math.cos(q),.5+.2*math.sin(q),band) for q in range(n)],d)
def anchor(k,c,X,s):   # jangkar kapal, tergantung dari cincinnya di c
    N=X.cross(UP);at=lambda x,y,z=0:c+X*x*s+UP*y*s+N*z*s
    iron(k,[at(0,-.5),at(0,-4.6)],[.24*s,.3*s],6);k.box(at(0,-1.2,.02),X,UP,3.6*s,.42*s,.46*s,5,'Wood',ch=.06)
    P_=[(-1.9,-3.1),(-1.5,-4.0),(-.8,-4.6),(0,-4.85),(.8,-4.6),(1.5,-4.0),(1.9,-3.1)]
    iron(k,[at(*q) for q in P_],[.12*s,.24*s,.3*s,.34*s,.3*s,.24*s,.12*s],6)
    for e in(-1,1):k.box(at(e*1.85,-3.25),(X*e*.35+UP).normalized(),X,1.1*s,.8*s,.3*s,IRON,'Metal',ch=.04)
    R_=[at(.42*math.cos(a*.785),-.2+.42*math.sin(a*.785)) for a in range(9)];iron(k,R_,[.1*s]*9,5)
def shipwheel(k,c,X,N,s):   # roda kemudi di dinding
    for i in range(8):
        a,b=[X*math.cos(q*.7854)+UP*math.sin(q*.7854) for q in(i,i+1)];k.beam(c+a*s,c+b*s,.42,.4+.12*(i%2),5,'Hull',w=N);k.beam(c+a*s*.2,c+a*s*1.42,.2,.24,2,'Hull',w=N)
    k.box(c+N*.06,X,UP,s*.42,s*.42,.62,IRON,'Metal',ch=.1)
# ---------- pagar pancang ----------
def spike(k,p,t,r,n=6):
    a0=k.r.uniform(0,1);q=k.r.uniform(-.12,.12);R_=lambda y,f:[p+V((math.cos(a0+a*6.2832/n)*r*f+q*y/t,y,math.sin(a0+a*6.2832/n)*r*f)) for a in range(n)];A,B=R_(0,1.04),R_(t,.96);tip=p+UP*(t+1.9)+V((q,0,0));u0=k.r.uniform(0,1);k.face('Wood',A,[k.uv('Wood',.3*a,.3,6) for a in range(n)],-UP)
    for a in range(n):
        j=(a+1)%n;o=A[a]+A[j]-p*2;u=u0+a*.2;k.face('Bark',[A[a],A[j],B[j],B[a]],[(u,0),(u+.2,0),(u+.2,t/5),(u,t/5)],V((o.x,0,o.z)),True)
        o=B[a]+B[j]-p*2;k.face('Wood',[B[a],B[j],tip],[k.uv('Wood',0,.1,3),k.uv('Wood',.8,.3,3),k.uv('Wood',.4,.6,3)],V((o.x,.6,o.z)))
def palisade(k,b):   # pagar tambal sulam: ruas pancang, papan lambung mendatar (kadang berlubang meriam), dan papan tegak bekas
    W,X,Z_,w,h,d=frame(b);ax=w>d;L=max(w,d);k=ks('Post'+area(V(b['Position'])));r=k.r;at=lambda u,y,v=0:W(u,y,v) if ax else W(v,y,u);U=X if ax else Z_;N=Z_ if ax else X;h-=.5
    n=max(round(L/7.5),1);cuts=[-L/2]+[-L/2+L*(i+r.uniform(-.2,.2))/n for i in range(1,n)]+[L/2];last=''
    for a,c in zip(cuts,cuts[1:]):
        l=c-a;kind=r.choice([q for q in('stake','stake','hull','hull','plank') if q!=last]);last=kind
        if kind=='stake':
            m=max(round(l/2.05),1)
            for i in range(m):spike(k,at(a+l*(i+.5)/m,0,r.uniform(-.12,.12)),h+r.uniform(-1.5,.9),l/m*r.uniform(.5,.57))
            for e in(-1,1):y=r.uniform(6.2,7.4);k.beam(at(a+.1,y,e*1.14),at(c-.1,y+r.uniform(-.5,.5),e*1.14),.7,.4,5,'Wood')
        elif kind=='hull':
            y=.1;j=0;port=l>6 and r.random()<.6
            while y<h-.6:
                t_=min(2.05,h+.3-y);cut=r.uniform(0,1.5) if y>h-3 else 0
                for lo,hi in(((a+.05,(a+c)/2-1.5),((a+c)/2+1.5,c-.05)) if port and j==2 else ((a+.05+cut*(j%2),c-.05-cut*(1-j%2)),)):k.box(at((lo+hi)/2,y+t_/2,0),U,UP,hi-lo,t_-.05,1.5+.22*(j%2),r.choice(SALVAGE),'Hull',ch=.05)
                y+=t_;j+=1
            for u in(a+.8,c-.8):
                for e in(-1,1):k.beam(at(u,0,e*1.1),at(u,h+r.uniform(.2,1.2),e*1.1),1.0,.55,6,'Wood',ch=.08)
            if port:
                for e in(-1,1):k.box(at((a+c)/2,6.55,e*1.12),U,UP,3.5,.5,.46,6,'Wood');k.box(at((a+c)/2+e*.1,7.9,e*1.35),U,(UP*.9+N*e*.45).normalized(),2.9,2.3,.3,1,'Hull',ch=.05)
        else:
            m=max(round(l/1.7),1)
            for i in range(m):k.box(at(a+l*(i+.5)/m,(h+r.uniform(-1.6,.8))/2,0),(UP+U*r.uniform(-.03,.03)).normalized(),U,h+r.uniform(-1.4,.9),l/m-.07,1.0+.24*(i%2),r.choice(SALVAGE),'Hull',ch=.05)
            for e in(-1,1):k.beam(at(a+.1,2.6,e*1.0),at(c-.1,h-2.4,e*1.0),.8,.5,5,'Wood')
def gate(lx,lz,ax,w,h,mark,out):   # gapura di atas bukaan: dua tiang besar, palang, panji. out = arah luar (lokal)
    k=ks('Gate'+str(len([n for n in KS if n.startswith('Gate')])));at=lambda u,y,v:HQ(lx+u,y,lz+v) if ax else HQ(lx+v,y,lz+u);X=HX_ if ax else HZ_;N=(HZ_ if ax else HX_)*out
    for s in(-1,1):   # tiang = potongan tiang kapal, diikat tali
        p=at(s*(w/2+.75),0,0);y=h+1.4+(s>0)*1.6;tube(k,[p-UP*.6,p+UP*h*.5,p+UP*y],[1.35,1.2,1.0],9,'Bark',6);lash(k,p+UP*h,UP,1.42);k.beam(p+UP*(h-4.4)-X*s*.4,p+UP*(h-.5)-X*s*3.6,.8,.8,5,'Wood')
    a,b=at(-w/2-3.4,h-.3,0),at(w/2+3,h+.5,0);tube(k,[a,(a+b)/2,b],[.62,.86,.58],8,'Bark',5)
    if mark:
        c=at(0,h,0);lash(k,c,X,1.14,2);anchor(k,c-UP*.9,X,1.0) if lz<-50 else None
        for s in(-1,1):rope(k,at(s*(w/2+.75),h+1.6+(s>0)*1.6,0),c+UP*.6,.5,.14)
def lantern(k,p):   # lentera gantung; titik cahayanya dipasang di game
    LAMPS.append(p-UP*.2)
    k.box(p+UP*.72,(1,0,0),(0,0,1),1.0,1.0,.16,IRON,'Metal',ch=.03);k.box(p-UP*.72,(1,0,0),(0,0,1),1.0,1.0,.16,IRON,'Metal',ch=.03);k.box(p,UP,(1,0,0),1.28,.72,.72,OCHRE,'Canvas',ch=.05);k.beam(p+UP*.7,p+UP*1.7,.14,.14,IRON,'Metal')
    for a in(-1,1):
        for c in(-1,1):k.beam(p+V((a*.43,-.66,c*.43)),p+V((a*.43,.66,c*.43)),.12,.12,IRON,'Metal')
# ---------- atap ----------
def roofs(name):   # pasangan baji berurutan -> (o, X, Z, setengah lebar, lebar satu sisi, y talang, y bubungan)
    q=[b for b in BL if b['Name']==name];r=[]
    for a,b in zip(q[::2],q[1::2]):
        o=(V(a['Position'])+V(b['Position']))/2;R=rot(a['Yaw']);r.append((V((o.x,0,o.z)),R@V((1,0,0)),R@V((0,0,1)),a['Size'][0]/2,a['Size'][2],o.y,o.y+a['Size'][1]))
    return r
def slope(k,o,X,Z_,hx,hz,ye,yr,style,lift=0):
    at=lambda x,t,s,y:o+X*x+Z_*(s*hz*t)+UP*(yr-(yr-ye)*t+y+lift);r=k.r
    if style=='cloth':   # layar kapal bekas: lembar tak sama lebar, melendut, tepinya robek, ditambal
        for s in(-1,1):
            nrm=(UP*hz+Z_*s*(yr-ye)).normalized();n=max(round(2*hx/5),3);C_=[-hx]+[-hx+2*hx*(i+r.uniform(-.25,.25))/n for i in range(1,n)]+[hx];T=(0,.33,.66,1.0);dip=(0,-.34,-.38,0)
            for x0,x1 in zip(C_,C_[1:]):
                for (t0,d0),(t1,d1) in zip(zip(T,dip),list(zip(T,dip))[1:]):flat(k,[at(x0,t0,s,.5+d0),at(x1,t0,s,.5+d0),at(x1,t1,s,.5+d1),at(x0,t1,s,.5+d1)],CREAM,nrm,[cuv(CREAM,x0,.1+.27*t0),cuv(CREAM,x1,.1+.27*t0),cuv(CREAM,x1,.1+.27*t1),cuv(CREAM,x0,.1+.27*t1)])
                m=4;Y=[-r.uniform(.3,1.7) for _ in range(m+1)]   # tepi robek
                for i in range(m):
                    p,q=x0+(x1-x0)*i/m,x0+(x1-x0)*(i+1)/m;F=[at(p,1.0,s,.5),at(q,1.0,s,.5),at(q,1.02,s,.5+Y[i+1]),at(p,1.02,s,.5+Y[i])]
                    for e in(-1,1):k.face('Canvas',[v+Z_*s*e*.07 for v in F],[cuv(CREAM,p,.1),cuv(CREAM,q,.1),cuv(CREAM,q,.5),cuv(CREAM,p,.5)],Z_*s*e)
                rope(k,at(x1 if x1<hx else hx-.2,0,s,.72),at(x1 if x1<hx else hx-.2,1.0,s,.72),.22,.11)
            for _ in range(1):   # tambalan
                x,t0=r.uniform(-hx+2.5,hx-2.5),r.uniform(.12,.3);F=[at(x+u,t0+v,s,.72-.12*v*3) for u,v in((-1.3,0),(1.2,.02),(1.4,.24),(-1.1,.22))];flat(k,F,CREAM,nrm,[cuv(CREAM,1,.1),cuv(CREAM,1.6,.1),cuv(CREAM,1.6,.3),cuv(CREAM,1,.3)])
    else:   # papan bekas: tiga lapis bertindih, warna campur, beberapa ditambal melintang
        n=max(round(2*hx/2.6),4);w=2*hx/n
        for s in(-1,1):
            for j,(a,c) in enumerate(((0,.40),(.33,.73),(.66,1.06))):
                for i in range(n):
                    x=-hx+w*(i+.5)+.17*(j-1);e=r.uniform(-.05,.05);y=.72-.2*j;k.beam(at(x,a,s,y-.02*(i%2)),at(x+r.uniform(-.03,.03),c+e,s,y+.1-.02*(i%2)),w-.12,.34,r.choice(SALVAGE),'Hull',w=X,ch=.05,plank=True)
            for _ in range(1):x,q=r.uniform(-hx+3,hx-3),r.uniform(.3,.8);k.beam(at(x-2.2,q,s,1.12),at(x+2.0,q+.05,s,1.12),1.3,.3,3,'Hull',w=Z_*s*hz-UP*(yr-ye))
        k.beam(at(-hx-.4,0,1,.98),at(hx+.4,0,1,.98),1.7,.55,6,'Wood',w=Z_)
def shed(k,q,style,posts):   # rangka atap di atas tiang
    o,X,Z_,hx,hz,ye,yr=q;slope(k,o,X,Z_,hx,hz,ye,yr,style)
    for s in(-1,1):k.beam(o+X*(-hx+.6)+Z_*s*(hz-1.6)+UP*(ye+.55),o+X*(hx-.6)+Z_*s*(hz-1.6)+UP*(ye+.55),1.0,1.1,5,'Wood')
    k.beam(o-X*(hx-.4)+UP*(yr-.55),o+X*(hx-.4)+UP*(yr-.55),.8,.9,6,'Wood')
    for x in(-hx+1.6,hx-1.6):
        k.beam(o+X*x-Z_*(hz-.9)+UP*(ye+1.5),o+X*x+Z_*(hz-.9)+UP*(ye+1.5),.9,.8,6,'Wood');k.beam(o+X*x+UP*(ye+1.5),o+X*x+UP*(yr-.6),.7,.7,5,'Wood')
    for b in posts:
        W,PX,PZ,w,h,d=frame(b);p=W(0,0,0);k.beam(p,V((p.x,ye+.9,p.z)),1.75,1.75,5,'Wood',ch=.2);k.box(p+UP*.95,UP,PX,1.0,2.4,2.4,6,'Wood',ch=.2)
        for d_ in(X if (o-p).dot(X)>0 else -X,Z_ if (o-p).dot(Z_)>0 else -Z_):k.beam(V((p.x,ye-3.4,p.z))+d_*.5,V((p.x,ye+.2,p.z))+d_*3.7,.6,.6,6,'Wood')
def near(q,name,r):o=q[0];return [b for b in BL if b['Name']==name and math.hypot(b['Position'][0]-o.x,b['Position'][2]-o.z)<r]
# ---------- markas ----------
Q_=next(b for b in luau_config.load(f'{CONF}/Plans/{NAME}Plan.luau')['Blocks'] if b.get('Label')=='Raider Stronghold');HR=Matrix.Rotation(math.radians(Q_['Yaw']),3,'Y');HO=V((Q_['Position'][0],Q_['Position'][1]+Q_['Size'][1],Q_['Position'][2]));HX_,HZ_=HR@V((1,0,0)),HR@V((0,0,1))
def HQ(x,y,z):return HO+HX_*x+HZ_*z+UP*y
def hall():   # balai Kapten: dinding papan lambung, atap = lambung kapal terbalik, haluannya menonjol ke +x
    k=ks('HallWall');r=k.r;o,X,Z_,hx,hz,ye,yr=roofs('HallRoof')[0];h=14
    for b in(b for b in BL if b['Name']=='HallWall'):
        W,BX_,BZ_,w,H_,d=frame(b);ax=w>d;L=max(w,d);n=7;t=h/n;at=lambda u,y,v=0:W(u,y+.5,v) if ax else W(v,y+.5,u)
        for i in range(n):
            u=r.uniform(-.22,.22)*L;hi=L/2-(.4 if not ax and b['Position'][2]>HO.z+72 else -.05)
            for lo,up in((-L/2-.05,u-.03),(u+.03,hi)):k.box(at((lo+up)/2,t*(i+.5)+(0 if ax else .16)),BX_ if ax else BZ_,UP,up-lo,t-.05,2.1+.24*(i%2)+(0 if ax else .1),r.choice(SALVAGE),'Hull',ch=.12)
        k.box(at(0,.35 if ax else .5),BX_ if ax else BZ_,UP,L+.5,1.5,3.1,6,'Wood',ch=.25)
    J=lambda x,z,hh:k.beam(HQ(x,-.4,z),HQ(x,hh,z),2.78,2.78,6,'Wood',w=HX_,ch=.25)
    for x in(-7,7):J(x,57,10.6)
    for s in(-1,1):
        for z in(65.5,74.5):J(s*25,z,9.8)
        k.beam(HQ(s*25,10.3,64),HQ(s*25,10.3,76),1.5,2.98,5,'Wood',ch=.2);k.beam(HQ(s*25,12.5,65.95),HQ(s*25,12.5,74.05),2.7,1.9,2,'Hull',ch=.15);J(s*26,57,13.9)
    k.beam(HQ(-9,11.0,57),HQ(9,11.0,57),1.6,2.98,5,'Wood',ch=.25);k.beam(HQ(-6.5,13.2,57),HQ(6.5,13.2,57),2.3,1.9,1,'Hull',ch=.15)
    for x in(-17,17):   # lubang meriam bertutup di dinding depan
        k.box(HQ(x,6.4,55.6),HX_,UP,4.4,4.2,.6,6,'Wood',ch=.1);k.box(HQ(x,6.4,55.2),HX_,UP,3.2,3.0,.4,1,'Hull',ch=.08);k.box(HQ(x,8.2,55.0),HX_,UP,2.6,.4,.36,IRON,'Metal')
    # lambung terbalik
    # Kulitnya DUA SISI (luar + dalam) dan menjorok melewati papan buritan: tidak ada sudut yang tembus pandang (user 2026-12-24)
    k=ks('HallRoof');H=yr-ye+3.2;y0=ye-1.3;n=16;S_=[-hx-2.1,-hx+14,-hx+29,-hx+43,hx]+[hx+15*u for u in(.22,.42,.6,.76,.9,1)];IN_=-.3
    def P_(x,j,lift=0):
        q=math.pi*j/n;u=max((x-hx)/15,0);f=max(1-u**2.1,0)**.8;z=-math.cos(q);y=math.sin(q)**.86;return o+X*(x-3.2*u*u*y)+Z_*(z*f*(hz+.35+lift)+(.25*(1 if z>0 else -1) if f<.02 else 0))+UP*(y0+y*(H+lift))
    for j in range(n):
        up=j<n/2;u0=r.uniform(0,16);bands=[r.choice(SALVAGE) for _ in S_]
        for i,(a,b) in enumerate(zip(S_,S_[1:])):   # tiap papan menindih papan di bawahnya
            lo,hi=(j,j+1) if up else (j+1,j);A=[P_(a,lo,.42),P_(b,lo,.42),P_(b,hi,.1),P_(a,hi,.1)];c=o+X*(a+b)/2+UP*y0;g=bands[i//2*2];uv=lambda v,q=g:[k.uv('Hull',u0+a,v[0],q),k.uv('Hull',u0+b,v[0],q),k.uv('Hull',u0+b,v[1],q),k.uv('Hull',u0+a,v[1],q)]
            k.face('Hull',A,uv((.05,.95)),sum(A,V())/4-c)
            if j not in(0,n-1):k.face('Hull',[A[0],A[1],P_(b,lo,.02),P_(a,lo,.02)],uv((0,.1),5),-UP)
            I_=[P_(a,lo,IN_),P_(b,lo,IN_),P_(b,hi,IN_),P_(a,hi,IN_)];k.face('Hull',I_,uv((.05,.95),6),c-sum(I_,V())/4)
            if i==0:k.face('Hull',[A[0],A[3],I_[3],I_[0]],[k.uv('Hull',0,.1,5),k.uv('Hull',2,.1,5),k.uv('Hull',2,.3,5),k.uv('Hull',0,.3,5)],-X)   # bibir tebal di buritan
            if j in(0,n-1) and a<hx-1:e=0 if j==0 else n;k.face('Hull',[P_(a,e,.42),P_(b,e,.42),P_(b,e,IN_),P_(a,e,IN_)],uv((0,.2),5),-UP)   # bibir talang
    for a,b in zip(S_[4:],S_[5:]):F=[P_(a,0,.42),P_(b,0,.42),P_(b,n,.42),P_(a,n,.42)];k.face('Hull',F,[k.uv('Hull',a,.1,6),k.uv('Hull',b,.1,6),k.uv('Hull',b,.9,6),k.uv('Hull',a,.9,6)],-UP);k.face('Hull',[q+UP*.75 for q in F],[k.uv('Hull',a,.1,6),k.uv('Hull',b,.1,6),k.uv('Hull',b,.9,6),k.uv('Hull',a,.9,6)],UP)   # alas haluan, dua sisi
    for s in(-1,1):k.beam(o+X*(-hx-1.0)+Z_*s*(hz-.35)+UP*(ye-1.55),o+X*(hx+.5)+Z_*s*(hz-.35)+UP*(ye-1.55),1.5,1.1,5,'Wood',ch=.12)   # balok talang: menutup sela dinding-lambung
    for x in(-hx-.35,hx+.1):k.box(o+X*x+UP*(ye-1.62),Z_,UP,2*hz-1.8,1.2,1.3,5,'Wood',ch=.12)
    K_=[P_(x,n/2,.5) for x in(-hx-2.8,-hx+20,hx,hx+6.5,hx+11.5)]+[P_(hx+15,j,.5) for j in(6,4,2,0)]   # lunas & linggi haluan
    for i,(a,b) in enumerate(zip(K_,K_[1:])):k.beam(a-(b-a).normalized()*.1,b+(b-a).normalized()*.35,1.5+.24*(i%2),1.6+.24*(i%2),6,'Wood',w=Z_ if i<5 else Z_,ch=.2)
    for x,j,l in((-14,5,7),(8,11,8),(16,4,6),(-3,12,5)):   # tambalan papan
        a,b=P_(x,j,.62),P_(x+l,j+.35,.62);k.beam(a,b,1.7,.3,3,'Hull',w=P_(x,j+1)-P_(x,j))
    # papan buritan: tiap ujung atas dipotong mengikuti lengkung lambung, di depan alas pejal yang menutup seluruh penampang
    rim=lambda z:y0+(max(1-(z/(hz+.35))**2,0)**.5)**.86*H-.02
    B_=[P_(-hx-.45,j,-.12) for j in range(n+1)]
    for e in(-1,1):
        for j in range(1,n):F=[B_[0],B_[j],B_[j+1]];F=[q+X*(.0 if e<0 else .3) for q in F];k.face('Hull',F,[k.uv('Hull',q.z*.5,.1+.8*((q.y-y0)/H),6) for q in F],X*e)
    m=15;w=2*(hz-.1)/m
    for i in range(m):
        z0,z1=-hz+.1+w*i+.035,-hz+.1+w*(i+1)-.035;x0=-hx-.62;x1=x0-.55-.14*(i%2);g=r.choice(SALVAGE);yb=y0-.55;u0=r.uniform(0,9);zs=[z0,(z0+z1)/2,z1];T=[max(rim(z)-.35,yb+.6) for z in zs];at=lambda x,z,y:o+X*x+Z_*z+UP*y;W_=lambda y,f:k.uv('Hull',u0+y,.06+.88*f,g)
        F=[at(x1,z0,yb),at(x1,z1,yb),at(x1,z1,T[2]),at(x1,zs[1],T[1]),at(x1,z0,T[0])];k.face('Hull',F,[W_(yb,0),W_(yb,1),W_(T[2],1),W_(T[1],.5),W_(T[0],0)],-X)
        for z,y,s in((z0,T[0],-1),(z1,T[2],1)):k.face('Hull',[at(x0,z,yb),at(x1,z,yb),at(x1,z,y),at(x0,z,y)],[W_(yb,0),W_(yb,.2),W_(y,.2),W_(y,0)],Z_*s)
        k.face('Hull',[at(x0,z0,yb),at(x0,z1,yb),at(x1,z1,yb),at(x1,z0,yb)],[W_(0,0),W_(0,1),W_(.6,1),W_(.6,0)],-UP)
        for (za,ya),(zb,yb_) in(((z0,T[0]),(zs[1],T[1])),((zs[1],T[1]),(z1,T[2]))):k.face('Hull',[at(x0,za,ya),at(x0,zb,yb_),at(x1,zb,yb_),at(x1,za,ya)],[W_(0,0),W_(0,.5),W_(.6,.5),W_(.6,0)],UP)
    for z in(-6.2,0,6.2):
        c=o+X*(-hx-1.5)+Z_*z+UP*(ye+3.4);k.box(c,UP,Z_,4.4,3.8,.7,6,'Wood',ch=.12);k.box(c-X*.36,UP,Z_,3.4,2.8,.24,IRON,'Metal');k.box(c-X*.5,UP,Z_,3.8,.3,.3,5,'Wood');k.box(c-X*.62,Z_,UP,2.9,.3,.3,5,'Wood')
    k.box(o+X*(-hx-1.6)+UP*(ye+.2),Z_,UP,2*hz-5,.9,1.0,5,'Wood',ch=.15)
    n=14   # langit-langit = geladak & baloknya
    for i in range(n):k.box(o+X*(-hx+.55+(2*hx-1.1)*(i+.5)/n)+UP*(ye-1.6),Z_,X,2*hz-.2,(2*hx-1.1)/n-.08,.4,r.choice(SALVAGE),'Hull',ch=.06)
    for x in(-18,-6,6,18):k.beam(HQ(x,11.65,58.2),HQ(x,11.65,87.6),1.2,1.3,6,'Wood',ch=.15)
    k=ks('HallFloor');n=18
    for i in range(n):k.box(HQ(-23.7+47.4*(i+.5)/n,-.04+.0*i,72.4),HZ_,HX_,30.6,47.4/n-.07,.5,r.choice((0,1,2,5,6)),'Hull',ch=.06,plank=True)
    k=ks('HallTrim')
    for x in(9.6,):lantern(k,HQ(x,8.6,54.6));k.beam(HQ(x,10.3,55.9),HQ(x,10.3,54.3),.3,.3,IRON,'Metal')
    for x in(-11,11):lantern(k,HQ(x,9.2,70))
    shipwheel(k,HQ(0,7.6,87.0),HX_,-HZ_,1.9)
    for s in(-1,1):   # dayung bersilang di dinding
        a,b=HQ(7.4-s*2.6,3.2,87.25+.2*s),HQ(7.4+s*2.6,10.4,87.25+.2*s);k.beam(a,b,.3,.3,3,'Wood');d=(b-a).normalized();k.box(a+d*.9,d,HX_,2.2,.85,.1,3,'Wood')
    N_=[[HQ(-23.4,10.6-1.5*j-(.5*math.sin(i*1.1) if j else 0),76.2+1.7*i) for i in range(7)] for j in range(5)]   # jaring di dinding kiri
    for row in N_:tube(k,row,[.09]*7,4,'Canvas',cap=False,band=CREAM)
    for i in range(7):tube(k,[row[i] for row in N_],[.09]*5,4,'Canvas',cap=False,band=CREAM)
def shrine(k,b):   # tempat Beacon Gem: peti laut besar terbuka di atas alas peti; Gem melayang di atasnya (4,2 stud dari lantai)
    W,X,Z_,w,h,d=frame(b);k=ks('GemShrine');r=k.r
    for i in range(4):k.box(W(-w/2+.95+(w-1.9)*i/3,.95,0),Z_,X,d+.2,(w-1.9)/3-.08,.95,r.choice(SALVAGE),'Hull',ch=.12)
    k.box(W(0,1.9,-.5),X,Z_,5.0,3.1,.36,6,'Wood',ch=.06)
    for s in(-1,1):
        for j in range(2):k.box(W(0,2.35+.85*j,-.5+s*1.45),X,UP,5.0,.8,.34,(1,2)[j],'Wood');k.box(W(s*2.5,2.35+.85*j,-.5),Z_,UP,2.6,.8,.36,(2,1)[j],'Wood')
        for z in(-1.45,1.45):k.box(W(s*2.42,2.75,-.5+z*1.06),UP,X,2.45,.6,.72,IRON,'Metal')
    for i in range(5):a=.25+.33*i;k.box(W(0,3.9+1.7*math.sin(a),1.15+1.0*math.cos(a)),X,(Z_*-math.sin(a)+UP*math.cos(a)).normalized(),5.14+.24*(i%2),.78,.34,(1,2,1,2,1)[i],'Wood')   # tutup terbuka ke belakang
def wartable(k,b):   # meja peta + papan peta besar di belakangnya
    W,X,Z_,w,h,d=frame(b);k=ks('WarTable');r=k.r
    for a in(-1,1):
        for c in(-1,1):k.beam(W(a*(w/2-.8),.3,-d/2+.8+(c>0)*(d-2.6)),W(a*(w/2-.8),3.2,-d/2+.8+(c>0)*(d-2.6)),.7,.7,6,'Wood')
    k.box(W(0,3.45,-.5),X,Z_,w-.2,d-1.2,.5,5,'Wood',ch=.1);k.box(W(-.4,3.72,-.5),X,Z_,w-2.2,d-2.4,.22,CREAM,'Canvas',ch=.02)
    for x,z,s,q in((-2.6,-1.1,1.5,BLUE),(.6,.2,1.9,OCHRE),(2.2,-1.5,1.2,BLUE),(-1.0,-1.6,.8,OCHRE)):k.box(W(x,3.86,z),X,Z_,s,s*.7,.2,q,'Canvas',ch=.03)
    for x,z,q in((-3,-.2,RED),(1.4,-.9,RED),(3,.4,BLUE)):k.beam(W(x,3.8,z),W(x,4.8,z),.16,.16,IRON,'Metal');k.box(W(x+.32,4.55,z),X,UP,.7,.46,.12,OCHRE,'Canvas',ch=.02)
    k.box(W(0,6.4,d/2-.6),X,UP,w-.4,4.8,.5,2,'Wood',ch=.12);k.box(W(0,6.4,d/2-.95),X,UP,w-1.6,3.8,.16,CREAM,'Canvas',ch=.02)
    for i,(x,y,s) in enumerate(((-2.8,7.1,1.6),(-.4,5.8,1.2),(1.7,7.0,1.4),(3.1,5.6,1.0))):k.box(W(x,y,d/2-1.12),X,UP,s,s*.65,.12,(OCHRE,BLUE,OCHRE,BLUE)[i],'Canvas',ch=.02)
    for a in(-1,1):k.beam(W(a*(w/2-.4),.3,d/2-.55),W(a*(w/2-.4),h,d/2-.55),.8,.8,6,'Wood')
def armory(k,b):   # tiap balok dinding = papan tegak; dinding samping berjeruji supaya isinya terlihat
    W,X,Z_,w,h,d=frame(b);k=ks('Armory');r=k.r;ax=w>d;L=max(w,d);U=X if ax else Z_;N=Z_ if ax else X;at=lambda u,y,v=0:W(u,y,v) if ax else W(v,y,u);window=ax and L>10 or (not ax and L>10);n=max(round(L/2.1),1)
    for i in range(n):
        u=-L/2+L*(i+.5)/n;gap=window and abs(u)<L/2-3.4
        for lo,hi in(((.3,4.6),(8.2,h-.1)) if gap else ((.3,h-.1),)):k.box(at(u,(lo+hi)/2),UP,U,hi-lo,L/n-.07,1.85-.12*(i%2),r.choice((5,6,0)),'Wood',ch=.1)
    if window:
        q=L/2-3.0
        for y in(4.5,8.3):k.box(at(0,y),U,UP,2*q+1.2,.7,2.2,6,'Wood',ch=.1)
        for i in range(5):u=(i-2)*q*.42;k.beam(at(u,4.6),at(u,8.2),.3,.3,IRON,'Metal')
    for y in(1.3,10.4):k.box(at(0,y),U,UP,L-.3,.8,2.35,IRON,'Metal',ch=.08)
def armoryroof(k,b):
    W,X,Z_,w,h,d=frame(b);k=ks('Armory')
    for i in range(8):k.box(W(-w/2+w*(i+.5)/8,.45+.12*(i%2),0),Z_,X,d+.8,w/8-.07,.6,k.r.choice((5,6,0)),'Wood',ch=.09)
    for z in(-1,1):k.box(W(0,1.0,z*(d/2-1.6)),X,Z_,w+.6,1.0,.62,IRON,'Metal',ch=.08)
    for i in range(3):k.box(W(-7.0,-1.5,(i-1)*1.9),UP,Z_,2.7,1.8,1.7-.12*(i%2),k.r.choice(GREY),'Wood',ch=.1)   # ambang di atas pintu
def irondoor(name):
    def f(k,b):   # daun pintu besi: satu mesh terpisah, digerakkan script
        W,X,Z_,w,h,d=frame(b);k=ks(name);g='Metal';n=6
        for y in(.95,h*.5,h-.6):k.box(W(0,y,0),Z_,UP,d-.1,.62,.62,IRON,g,ch=.08)
        for i in range(n):z=-d/2+.35+(d-.7)*i/(n-1);k.beam(W(0,.75,z),W(0,h-.48,z),.34,.34,IRON,g)
        k.box(W(0,h*.5-.05,-d*.27),Z_,UP,1.3,1.6,.95,1,g,ch=.12)
    return f
def forge():   # bengkel: tungku, rak perkakas, landasan
    q=roofs('ShedRoof')[0];shed(ks('Forge'),q,'shingle',near(q,'Post',18))
    k=ks('Forge');c=HQ(-33,0,-12.2);tube(k,[c,c+UP*1.7],[1.15,1.05],9,'Bark',5);k.box(c+UP*1.95,HX_,HZ_,1.5,.9,.55,IRON,'Metal',ch=.1);k.box(c+UP*2.5,HX_,HZ_,2.7,1.25,.6,IRON,'Metal',ch=.12)
def hearth(k,b):   # tungku batu bercerobong
    W,X,Z_,w,h,d=frame(b);k=ks('Hearth'+area(V(b['Position'])));yaw=b.get('Yaw');S=lambda x,y,z,a,c,e,g='RockDark':stone(k,W(x,y,z),yaw,(a/2,c/2,e/2),.22,g)
    S(0,1.4,0,w+.3,2.4,d+.3);T=h-1.2
    for s in(-1,1):S(s*(w/2-1.0),2.5+T*.3,0,2.2,T*.62,d-.1,'Rock')
    S(0,2.4+T*.3,d/2-.8,w-3.6,T*.58,1.5);S(0,3.1+T*.62,0,w-.3,2.0,d-.4);S(0,h+1.2,.4,w*.5,5.4,d*.55,'Rock');S(0,h+4.2,.4,w*.62,1.0,d*.66)
    for i in range(5):a=i*1.25;tube(k,[W(math.cos(a)*1.1,2.8,math.sin(a)*.8-.3),W(-math.cos(a)*1.0,3.2+.12*i,-math.sin(a)*.7-.3)],[.28,.24],6,'Bark',4)
    LAMPS.append(W(0,4.2,-d/2-.6))
    for i in range(6):k.box(W(-1.1+.45*i,2.75,-.9+.35*(i%3)),X,Z_,.5,.45,.4,RED if i%2 else OCHRE,'Canvas',ch=.08)
def tools_on(k,c,U,N,kinds):   # perkakas tergantung: c = pusat baris, N = arah luar
    for i,q in enumerate(kinds):
        p=c+U*(i-(len(kinds)-1)/2)*1.5+N*.3
        if q=='sword':k.beam(p-UP*1.6,p+UP*1.3,.4,.13,1,'Metal',w=U);k.box(p+UP*1.35,U,UP,1.1,.22,.36,OCHRE,'Canvas',ch=.04);k.beam(p+UP*1.4,p+UP*2.2,.26,.26,5,'Wood')
        elif q=='axe':k.beam(p-UP*1.8,p+UP*1.8,.24,.24,2,'Wood');k.box(p+UP*1.2+U*.42,UP,U,1.1,.85,.2,1,'Metal',ch=.05)
        else:k.beam(p-UP*1.5,p+UP*1.2,.24,.24,2,'Wood');k.box(p+UP*1.3,U,UP,1.2,.55,.5,IRON,'Metal',ch=.08)
def workbench(k,b):
    W,X,Z_,w,h,d=frame(b);k=ks('Forge');k.box(W(.2,3.3,0),Z_,X,d-.1,w-.3,.55,2,'Wood',ch=.1)
    for z in(-1,1):k.beam(W(w/2-.7,.3,z*(d/2-.8)),W(w/2-.7,3.1,z*(d/2-.8)),.7,.7,6,'Wood')
    for i in range(4):k.box(W(-w/2+.35,4.4+1.25*i,0),Z_,UP,d-.3,1.16,.42,k.r.choice(BROWN),'Wood',ch=.07)
    tools_on(k,W(-w/2+.6,6.4,0),Z_,X,('hammer','axe','sword','hammer','sword'));k.box(W(.3,3.85,-2.4),Z_,X,1.8,1.0,.5,IRON,'Metal',ch=.1)
def weaponrack(k,b):
    W,X,Z_,w,h,d=frame(b);k=ks('Racks')
    for x in(-w/2+.5,0,w/2-.5):k.beam(W(x,.2,-.2),W(x,h,-.2),.8,.8,6,'Wood')
    for y in(2.6,6.6):k.box(W(0,y,.35),X,UP,w-.2,.8,.45,5,'Wood',ch=.08)
    tools_on(k,W(0,4.9,.62),X,Z_,('sword','axe','sword','sword','hammer','axe','sword','axe','sword','sword'))
def bell(k,b):   # rangka lonceng; loncengnya mesh terpisah
    W,X,Z_,w,h,d=frame(b);k=ks('BellFrame')
    for a in(-1,1):
        k.beam(W(a*(w/2-.6),.2,0),W(a*(w/2-.6),h,0),1.1,1.1,5,'Wood',ch=.15)
        for c in(-1,1):k.beam(W(a*(w/2-.6),.4,c*(d/2-.4)),W(a*(w/2-.6),4.4,c*.4),.7,.7,6,'Wood')
    k.beam(W(-w/2-.7,h-.2,0),W(w/2+.7,h-.2,0),1.3,1.2,6,'Wood',ch=.2)
    for s in(-1,1):
        for i in range(4):k.beam(W(-w/2-.6+(w+1.2)*(i+.5)/4,h+2.1,0),W(-w/2-.6+(w+1.2)*(i+.5)/4,h+.6,s*2.7),(w+1.2)/4-.07,.3,k.r.choice(GREY),'Wood',w=X,ch=.05)
    k=ks('AlarmBell');c=W(0,h-4.6,0);k.lathe(tuple(c),[(0,2.4),(1.1,1.0),(1.7,0),(1.95,0),(1.45,.6),(1.2,1.6),(.95,3.0),(.5,3.4),(0,3.4)],12,IRON);k.lathe(tuple(c),[(0,-.5),(.4,-.3),(.4,.1),(.12,.3),(.12,2.4)],6,IRON)
def crates(k,b):   # peti bertumpuk rapat, sebagian ditutup terpal
    W,X,Z_,w,h,d=frame(b);k=ks('Stores'+area(V(b['Position'])));r=k.r;nx,nz=max(round(w/4.2),1),max(round(d/4.2),1);cx,cz=w/nx,d/nz;g=.55;cy=(h-g)/2
    for j in range(2):
        for i in range(nx):
            for m in range(nz):
                s=.16+.1*((i+m+j)%2);c=W(-w/2+cx*(i+.5),g+cy*(j+.5),-d/2+cz*(m+.5));a,e,t=cx-s*2,cz-s*2,cy-.12;k.box(c,X,Z_,a-.3,e-.3,t-.5,r.choice(SALVAGE),'Hull',ch=.05)
                for y in(-1,1):
                    for q in(-1,1):k.box(c+UP*y*(t/2-.35)+Z_*q*(e/2-.12),X,UP,a,.62,.36,5,'Wood',ch=.06);k.box(c+UP*y*(t/2-.35)+X*q*(a/2-.12),Z_,UP,e-.64,.62,.36,5,'Wood',ch=.06)
                for q in(-1,1):k.beam(c+X*(a/2-.35)*q-UP*(t/2-.7)+Z_*(e/2+.01)*(-1),c+X*(a/2-.35)*q+UP*(t/2-.7)-Z_*(e/2+.01),.6,.3,6,'Wood')
    if r.random()<.5:
        band=CREAM;k.box(W(0,h+.16,0),X,Z_,w+.2,d+.2,.34,band,'Canvas',ch=.1)
        for q in(-1,1):k.box(W(0,h-.85,q*(d/2+.14)),X,UP,w*.96,2.0,.24,band,'Canvas',ch=.05)
def bunks(k,b):   # hammock dua tingkat di antara tiang
    W,X,Z_,w,h,d=frame(b);k=ks('Barrack');n=3;L=d/n
    for i in range(n+1):
        z=-d/2+.4+(d-.8)*i/n;tube(k,[W(0,.1,z),W(0,h,z)],[.55,.48],7,'Bark',5)
        if i<n:k.beam(W(0,h-.6,z),W(0,h-.6,z+(d-.8)/n),.6,.6,5,'Wood')
    for i in range(n):
        for y,x in((3.9,-1.2),(7.2,1.2)):
            z0,z1=-d/2+.4+(d-.8)*i/n,-d/2+.4+(d-.8)*(i+1)/n;M=6;row=[]
            for m in range(M+1):q=m/M;s=1-(2*q-1)**2;row.append([W(x*s+e*1.25*s**.6,y-1.7*s+.75*abs(e)*s**.6,z0+(z1-z0)*q) for e in(-1,-.45,.45,1)])
            for A,B in zip(row,row[1:]):
                for e in range(3):
                    F=[A[e],A[e+1],B[e+1],B[e]]
                    if min((F[v]-F[v-1]).length for v in range(4))<.02:F=[p for v,p in enumerate(F) if (p-F[v-1]).length>.02]
                    if len(F)<3:continue
                    N=(F[1]-F[0]).cross(F[-1]-F[0]).normalized()
                    for g in(-1,1):k.face('Canvas',[p+N*g*.07 for p in F],[cuv(CREAM,p.z*.5+p.x*.5,.1+.25*((v in(1,2)))) for v,p in enumerate(F)],N*g,True)
def platform(k,b):   # panggung di ujung jembatan
    W,X,Z_,w,h,d=frame(b);k=ks('Bridges');n=round(w/2.3)
    for i in range(n):k.box(W(-w/2+w*(i+.5)/n,h-.18,0),Z_,X,d+.1,w/n-.07,.52,k.r.choice((0,1,2,5)),'Wood',ch=.07,plank=True)
    for q in(-1,1):k.box(W(0,h-1.0,q*(d/2-.25)),X,UP,w-.3,1.1,.6,6,'Wood',ch=.1)
def bridge(k,b):
    W,X,Z_,w,h,d=frame(b);k=ks('Bridges');n=round(w/1.9);r=k.r
    for i in range(n):k.box(W(-w/2+w*(i+.5)/n,h-.16+.03*(i%2),0),Z_,X,d+r.uniform(-.3,.5),w/n-.08,.5,r.choice((0,1,2,5)),'Wood',ch=.07,plank=True)
    for q in(-1,1):
        k.beam(W(-w/2+.2,h-.93,q*(d/2-1.3)),W(w/2-.2,h-.93,q*(d/2-1.3)),1.0,.8,6,'Wood',ch=.12)
        P_=[W(x,0,q*(d/2+.35)) for x in(-w/2+1.6,0,w/2-1.6)]
        for i,p in enumerate(P_):
            k.beam(V((p.x,-2 if i==1 else p.y-1.2,p.z)),p+UP*4.4,.9,.9,5,'Wood',ch=.12)
        for a,c in zip(P_,P_[1:]):rope(k,a+UP*4.0,c+UP*4.0,.45,.16);rope(k,a+UP*2.3,c+UP*2.3,.35,.12)
# ---------- menara ----------
def tower():
    D_=[b for b in BL if b['Name']=='TowerDeck'];lo,hi=D_;W,X,Z_,w,_,_=frame(hi);o=V((hi['Position'][0],0,hi['Position'][2]));legs=[b for b in BL if b['Name']=='Post' and math.hypot(b['Position'][0]-o.x,b['Position'][2]-o.z)<11];k=ks('Tower');r=k.r;fl=legs[0]['Position'][1]+.5;y2=hi['Position'][1];y1=lo['Position'][1]
    at=lambda x,y,z:o+X*x+Z_*z+UP*y
    for a in(-1,1):
        for c in(-1,1):tube(k,[at(a*7,fl-1,c*7),at(a*7,(fl+y2)/2,c*7),at(a*7,y2+10.6,c*7)],[1.32,1.18,.92],9,'Bark',6);k.box(at(a*7,fl+.7,c*7),UP,X,1.5,3.1,3.1,6,'Wood',ch=.3)
    for (y,b) in((y1,lo),(y2,hi)):
        s=b['Size'][0];n=round(s/2.1)
        for i in range(n):k.box(at(-s/2+s*(i+.5)/n,y+.75,0),Z_,X,s+r.uniform(-.2,.3),s/n-.07,.5,r.choice((0,1,2,5)),'Wood',ch=.07)
        for q in(-1,1):k.beam(at(-s/2,y-.1,q*7.05),at(s/2,y-.1,q*7.05),1.2,1.2,5,'Wood',ch=.15);k.beam(at(q*7.05,y-1.15,-s/2+.3),at(q*7.05,y-1.15,s/2-.3),1.1,1.0,6,'Wood',ch=.15)
    m=(y1+y2)/2+.4;H_=[y1+1.8,m,y2-2.0]   # penguat silang
    for a,c in zip(H_,H_[1:]):
        for s in(-1,1):
            for e in(-1,1):k.beam(at(-6.6*e,a+.5,s*(7.1+.42*e)),at(6.6*e,c-.5,s*(7.1+.42*e)),.8,.55,5,'Wood',w=Z_);k.beam(at(s*(7.1+.42*e),a+.5,-6.6*e),at(s*(7.1+.42*e),c-.5,6.6*e),.8,.55,5,'Wood',w=X)
    for s in(-1,1):k.beam(at(-7.8,m,s*7.05),at(7.8,m,s*7.05),1.15,1.0,6,'Wood');k.beam(at(s*7.05,m-1.15,-7.8),at(s*7.05,m-1.15,7.8),1.0,1.15,6,'Wood')
    h=w/2-.75   # pagar pos atas dari papan
    for ax in(0,1):
        for s in(-1,1):
            f=(lambda u,y:at(u,y,s*h)) if ax==0 else (lambda u,y:at(s*h,y,u));U=X if ax==0 else Z_;L=2*h-(0 if ax==0 else .9)
            for j,yy in enumerate((2.1,3.75)):k.box(f(0,y2+yy+r.uniform(-.12,.12)),U,UP,L,1.3,.42,r.choice(SALVAGE),'Hull',ch=.08)
            for u in(-h+.6,-3,3,h-.6):k.beam(f(u,y2+.9),f(u,y2+4.8),.62,.8,6,'Wood',w=U)
    q=min(roofs('ShedRoof'),key=lambda q:(q[0]-o).length);slope(k,*q,'cloth');_,RX,RZ,hx,hz,ye,yr=q
    for s in(-1,1):
        k.beam(at(-hx+.5,ye+.2,s*7),at(hx-.5,ye+.2,s*7),1.1,1.2,5,'Wood');k.beam(at(s*(hx-1.4),ye+1.2,-hz+.5),at(s*(hx-1.4),ye+1.2,hz-.5),.8,.8,6,'Wood');k.beam(at(s*(hx-1.4),ye+1.2,0),at(s*(hx-1.4),yr-.2,0),.7,.7,6,'Wood')
    for i in range(20):k.beam(at(-8.25,fl+10.9+i*1.2,-1.3),at(-8.25,fl+10.9+i*1.2,1.3),.36,.36,5,'Wood')   # tangga menggantung, tidak bisa dicapai
    for e in(-1,1):k.beam(at(-8.25,fl+10.2,e*1.35),at(-8.25,y2+1.4,e*1.35),.5,.5,6,'Wood')
    k.beam(at(-hx+.6,yr-.3,0),at(hx-.6,yr-.3,0),.8,.8,6,'Wood');lantern(k,at(0,y2+7.6,0));tube(k,[at(0,yr-.6,0),at(0,yr+7,0),at(0,yr+14,0)],[.62,.5,.34],8,'Bark',5)   # tiang kapal di puncak
    c=at(0,yr+5.2,0);tube(k,[c-X*7+UP*.9,c,c+X*7-UP*.9],[.3,.46,.3],7,'Bark',5);lash(k,c,UP,.72,2);S=[c+X*(-6+12*i/8)-UP*(.75+.2*math.sin(i*2.1)-.0)-UP*(-6+12*i/8)*.129 for i in range(9)];tube(k,S,[.25]+[.62+.14*math.sin(i*1.7) for i in range(7)]+[.22],7,'Canvas',band=CREAM)   # layar tergulung
    for s in(-1,1):
        for e in(-1,1):rope(k,at(0,yr+10.5,0),at(s*(h-.4),y2+4.6,e*(h-.4)),.35,.13)
    k=ks('OutpostFlag');n=6;P_=[];low=(7.4,7.1,7.9,7.3,8.4,8.0,9.6)   # bendera hitam polos yang robek: mesh terpisah, tanpa lambang
    for i in range(n+1):x=.4+9.4*i/n;z=.6*math.sin(i*1.05)*i/n;P_.append((at(x-(.9 if i==n else 0),yr+13.3-.05*i,z),at(x,yr+low[i],z)))
    for i,((a,c),(e,f)) in enumerate(zip(P_,P_[1:])):
        N=(e-a).cross(c-a).normalized()
        for s in(-1,1):k.face('Black',[p+N*s*.06 for p in(a,e,f,c)],[cuv(CREAM,i*1.6,.05),cuv(CREAM,i*1.6+1.6,.05),cuv(CREAM,i*1.6+1.6,.95),cuv(CREAM,i*1.6,.95)],N*s,True)
def cage(k,b):
    W,X,Z_,w,h,d=frame(b);k=ks('Cage');ax=w>d;L=max(w,d);at=lambda u,y,v=0:W(u,y,v) if ax else W(v,y,u);U=X if ax else Z_;n=max(round(L/1.35),2)
    for y in(.95,h*.5,h-.9):k.box(at(0,y),U,UP,L+(1.0 if L>8 else .1),.7,.7,6,'Wood',ch=.1)
    for i in range(n):u=-L/2+L*(i+.5)/n;k.beam(at(u,.6),at(u,h-.2),.36,.36,IRON,'Metal')
def cannon(k,b):   # meriam kapal di kereta kayu, moncongnya menembus pagar ke arah -z lokal
    W,X,Z_,w,h,d=frame(b);k=ks('Cannons');g=.5
    iron(k,[W(0,g+3.1,z) for z in(3.0,2.5,2.3,.6,.4,-3.2,-3.4,-4.2)],[.25,.4,.92,.86,.78,.6,.84,.8],10)
    for s in(-1,1):
        k.box(W(s*1.15,g+1.75,.4),Z_,UP,5.2,1.5,.5,5,'Hull',ch=.08);k.box(W(s*1.15,g+2.75,1.2),Z_,UP,2.6,.6,.8,6,'Hull')
        for z in(-1.4,2.2):iron(k,[W(s*1.5,g+.75,z),W(s*2.0,g+.75,z)],[.75,.75],8)
    for z in(-1.4,2.2):k.box(W(0,g+.95,z),X,UP,3.3,.62,.7,6,'Wood')
# ---------- kawasan ----------
def boatrack(k,b):   # dua sekoci telungkup di atas kuda-kuda
    W,X,Z_,w,h,d=frame(b);k=ks('Cove');r=k.r
    for x in(-w*.3,w*.3):
        for z in(-1,1):k.beam(W(x,.2,z*(d/2-.5)),W(x,4.6,z*(d/2-1.3)),.9,.9,5,'Wood')
        k.beam(W(x,4.3,-d/2+.2),W(x,4.3,d/2-.2),1.1,1.1,6,'Wood',ch=.15);k.beam(W(x,1.7,-d/2+.6),W(x,1.7,d/2-.6),.7,.7,6,'Wood')
    M=10;S_=9;half=lambda t:(d/2-.35)*max(1-abs(t)**2.6,0)**.8+.25;top=lambda t:h-.5-1.5*abs(t)**2.4;rings=[]
    for m in range(M+1):
        t=2*m/M-1;x=t*(w/2-.2);ring=[]
        for s in range(S_):a=math.pi*s/(S_-1);ring.append(W(x,4.95+(top(t)-4.95)*math.sin(a)**.62,-math.cos(a)*half(t)))
        rings.append(ring)
    for m,(A,B) in enumerate(zip(rings,rings[1:])):
        for s in range(S_-1):
            q=[A[s],A[s+1],B[s+1],B[s]];c=sum(q,V())/4-W(0,5,0);band=(5,2,1,2,2,1,2,5)[s];k.face('Wood',q,[k.uv('Wood',m*2.,.05,band),k.uv('Wood',m*2.,.95,band),k.uv('Wood',m*2+2.,.95,band),k.uv('Wood',m*2+2.,.05,band)],c)
        k.face('Wood',[A[0],B[0],B[-1],A[-1]],[k.uv('Wood',0,.1,6),k.uv('Wood',2,.1,6),k.uv('Wood',2,.9,6),k.uv('Wood',0,.9,6)],-UP)
    for q,s in((rings[0],-1),(rings[-1],1)):k.face('Wood',q,[k.uv('Wood',p.y*.5,.5+.3*math.sin(i),6) for i,p in enumerate(q)],X*s)   # linggi tertutup
    k.beam(W(-w/2+1.6,h-.75,0),W(w/2-1.6,h-.75,0),.7,.9,6,'Wood',ch=.12)
def fishrack(k,b):
    W,X,Z_,w,h,d=frame(b);k=ks('Smoke');ax=w>d;L,D=max(w,d),min(w,d);at=lambda u,y,v=0:W(u,y,v) if ax else W(v,y,u);U=X if ax else Z_;N=Z_ if ax else X
    for u in(-L/2+.7,0,L/2-.7):
        for s in(-1,1):k.beam(at(u,.2,s*(D/2-.2)),at(u,h+.3,-s*.35),.6,.6,5,'Wood')
    for j,(y,v) in enumerate(((h-.6,0),(5.3,.75),(5.3,-.75))):
        k.beam(at(-L/2,y,v),at(L/2,y,v),.45,.45,6,'Wood');n=round(L/1.45)
        for i in range(n):
            if (i+j*2)%5==4:continue
            u=-L/2+1.0+(L-2)*i/(n-1);c=at(u,y-1.35,v);k.box(c,UP,U,1.7,.75,.42,(BLUE,CREAM)[(i+j)%2],'Canvas',ch=.12);k.box(c-UP*1.05,UP,U,.5,.95,.16,(BLUE,CREAM)[(i+j)%2],'Canvas',ch=.05)
def sawrack(k,b):   # kuda-kuda gergaji dengan batang yang sedang dibelah
    W,X,Z_,w,h,d=frame(b);k=ks('Timber')
    for x in(-w*.32,w*.32):
        for s in(-1,1):k.beam(W(x+.3*s,.1,s*(d/2-.3)),W(x+.3*s,6.4,-s*1.6),1.0,1.0,5,'Wood',ch=.15)
        k.beam(W(x,2.2,-d/2+1),W(x,2.2,d/2-1),.8,.8,6,'Wood')
    tube(k,[W(-w/2-.4,6.9,0),W(0,7.0,0),W(w/2+.4,6.9,0)],[1.9,1.8,1.75],10,'Bark',6);k.box(W(w*.1,7.6,0),UP,Z_,5.2,1.1,.16,1,'Metal',ch=.02)
    for y in(5.0,10.2):k.beam(W(w*.1,y,-1.2),W(w*.1,y,1.2),.45,.45,5,'Wood')
    for i in range(4):k.box(W(-w*.2+.4*i,.75+.4*i,d/2-1.2),X,Z_,w*.55,1.5,.36,k.r.choice((3,4,1)),'Wood',ch=.06)
def campfire(x,z):   # lingkar batu & kayu; tanpa kolisi, <= 0,9 stud
    y=max([0]+[b['Position'][1]+b['Size'][1] for b in BL if b['Name']=='Terrace' and all(abs(q)<s/2 for q,s in zip((lambda p:(p.x,p.z))(rot(b.get('Yaw')).transposed()@V((x-b['Position'][0],0,z-b['Position'][2]))),(b['Size'][0],b['Size'][2])))]);k=ks('Fire');o=V((x,y,z))
    for i in range(9):a=i*.698;stone(k,o+V((math.cos(a)*2.1,.2,math.sin(a)*2.1)),k.r.uniform(0,90),(k.r.uniform(.45,.62),.55,k.r.uniform(.38,.5)),.14,'RockDark')
    LAMPS.append(o+UP*2.2)
    for i in range(5):a=i*1.257;d=V((math.cos(a),0,math.sin(a)));tube(k,[o+d*1.5+UP*.25,o-d*.1+UP*1.1],[.27,.2],6,'Bark',4)
def camps():
    LAMPS.extend([HQ(36,9,23)])
    R_=roofs('ShedRoof')
    shed(ks('Barrack'),R_[1],'cloth',near(R_[1],'Post',20))
    for q in R_[3:]:cold=q[0].x<0;shed(ks('BeachHut' if cold else 'Smoke'),q,'cloth' if cold else 'shingle',near(q,'Post',15))
    k=ks('BeachHut');o,X,Z_,hx,hz,ye,yr=next(q for q in R_[3:] if q[0].x<0)
    for x,z,yaw in((-7.4,-4.6,0),(6.6,4.4,90)):   # tikar tidur
        c=o+X*x+Z_*z+UP*2.78;k.box(c,X,Z_,3.0,1.6,.3,CREAM,'Canvas',ch=.08) if yaw else k.box(c,Z_,X,3.0,1.6,.3,CREAM,'Canvas',ch=.08)
    gate(4,-91.1,True,17,14.5,True,-1);gate(-48.1,30,False,16,13.5,True,-1);gate(48.1,-12.5,False,15,14.5,False,1);gate(-.5,-2,True,19,13.5,True,-1)
    k=ks('Breach')   # celah pagar: pancang patah & rebah di kedua sisi bukaan, di atas tanah luar
    for lz,t in((-38.6,3.4),(-29.4,4.6)):spike(k,HQ(-47.6,-.4,lz),t,.95)
    campfire(-122,106.5);campfire(-103,-103)
def gangway(k,b):   # tanjakan ke panggung kayu = titian papan; selain itu lereng alami
    if b['Size'][1]>2.2:return incline(k,b)
    W,X,Z_,w,h,l=frame(b);k=ks('Bridges');n=round(w/1.8);r=k.r
    for i in range(n):
        x=-w/2+w*(i+.5)/n;e=r.uniform(0,.5);k.beam(W(x,-e*h/l+.02,-l/2-e),W(x,h-.1,l/2-.1),w/n-.09,.42,r.choice(SALVAGE),'Hull',w=X,ch=.07,plank=True)
def roads():   # jalan papan di dalam markas: gerbang depan -> gerbang dalam -> balai, bercabang ke armory, bengkel, gerbang belakang
    k=ks('Roads');r=k.r
    def lane(P_,w,step=1.95):
        for (x0,z0),(x1,z1) in zip(P_,P_[1:]):
            a,b=HQ(x0,0,z0),HQ(x1,0,z1);d=(b-a).normalized();s=d.cross(UP);n=int((b-a).length/step)
            for i in range(n):
                if r.random()<.07:continue
                k.box(a+d*(step*(i+.5))+s*r.uniform(-.25,.25)+UP*(.03+.0*i),Matrix.Rotation(r.uniform(-.05,.05),3,'Y')@s,d,w+r.uniform(-.7,.7),step-.28,.42,r.choice((0,1,2,2,5)),'Wood',ch=.07,plank=True)
    lane(((4,-89),(2,-46)),7.4);lane(((1.6,-44.6),(-.4,-1)),7.4);lane(((-.4,1),(0,55)),7.4)
    lane(((7.4,-81.8),(26.5,-81.8)),4.4);lane(((-4.2,-30),(-21,-30)),4.4);lane(((-5,30),(-44.5,30)),5.2);lane(((5.4,-11.5),(26.6,-11.5)),4.4)
    print('ANCHOR lampu',[tuple(round(q,1) for q in p) for p in LAMPS])
def bare(k,b):   # batu telanjang tanpa tutup rumput, sama dengan Misty Pines
    crag(ks('Peak') if b['Name']=='Peak' else k,b,b['Position'][1]+b['Size'][1]+.02,'RockDark' if b['Tone']=='RockDark' else 'Rock',False)
none=lambda k,b:None;SPECIAL['HallCore']=none
for n_ in('Post','ShedRoof','HallWall','HallRoof','TowerDeck'):SPECIAL[n_]=none
SPECIAL.update(Cannon=cannon,Ramp=gangway,Peak=bare,Boulder=bare,Palisade=palisade,Armory=armory,ArmoryRoof=armoryroof,ArmoryDoor=irondoor('ArmoryDoor'),CageDoor=irondoor('CageDoor'),Cage=cage,GemShrine=shrine,WarTable=wartable,Workbench=workbench,WeaponRack=weaponrack,BellFrame=bell,Crates=crates,Bunks=bunks,Platform=platform,Bridge=bridge,Hearth=hearth,BoatRack=boatrack,FishRack=fishrack,SawRack=sawrack,LogPile=lambda k,b:logpile(ks('Piles'+area(V(b['Position']))),b),CampLog=camplog)
FINISH+=[hall,forge,tower,camps,roads]
_h=lambda x,y,z:tuple(HQ(x,y,z))
VIEWS=[(_h(6,34,-150),_h(0,4,-20),24),(_h(0,13,-84),_h(0,5,0),18),(_h(-24,16,4),_h(2,7,60),17),(_h(3,8,58.5),_h(-3,4,88),13),((116,22,-52),(153,24,-6),17),((-104,30,-30),(-40,10,20),20),((-150,24,-140),(-112,6,-94),20),((-150,24,140),(-108,5,102),20),
    ((70,26,-150),(114,6,-116),22),((160,28,146),(122,6,98),22),(_h(-20,12,-40),_h(-40,5,-10),16),(_h(16,12,-60),_h(40,5,-82),18),((153,12,-34),(152,11,-6),18),(_h(-120,70,110),_h(0,5,30),24),((-30,30,46),(-58,14,16),18),(_h(-44,24,40),_h(-24,20,70),20)]
_shots=shots
def shots(name,cams,**kw):   # CAMS = nomor sudut (heksadesimal)
    for i,p in enumerate(LAMPS):   # perkiraan PointLight di game
        l=bpy.data.lights.new(f'lamp{i}','POINT');l.energy=2600;l.color=(1,.62,.3);l.shadow_soft_size=.4;o=bpy.data.objects.new(l.name,l);o.location=(p.x,-p.z,p.y-1.4);bpy.context.scene.collection.objects.link(o)
    pick=os.environ.get('CAMS')
    if name.endswith('_arah'):cams=[cams[int(i)] for i in pick or '01234567'];name+=(pick or 'x')+'_'
    elif not name.endswith('_rock'):cams=[VIEWS[int(i,16)] for i in pick or '01234567'];name+=(pick or 'x')+'_'
    _shots(name,cams,**kw)
