# Bentuk khas Raider Outpost (tema Pine Forest): markas berpagar pancang, balai Kapten, menara & kurungan, armory, bengkel, kamp.
# Dijalankan oleh island_model.py. Tanpa tekstur baru: kulit kayu, DockWood, ShipTrim (besi), Cloth. Kontrak nama mesh yang digerakkan
# script (vault World_and_Enemies 2 "Raider Outpost"): CageDoor_Metal, ArmoryDoor_Metal, OutpostFlag_Canvas, AlarmBell_Metal.
CELL=(62,53)
MATS['Metal']=mat('ShipTrim',0);MATS['Metal'].name='Metal';MATS['Canvas']=mat('Cloth',0);MATS['Canvas'].name='Canvas'
TINT=dict(Rock=(.66,.79,1.),RockDark=(.52,.63,.82),Grass=(.86,.80,.98),Sand=(.90,.92,.94),Bark=(.86,.80,.74),Wood=(.80,.76,.72),Canvas=(.86,.80,.76))
THEMES[ID]=dict(Rock='Rock',tint=dict(TINT,RockDark=tuple(q**2.2 for q in TINT['RockDark'])))
DECOR_LIBS['PineForest']=[f'Pine{n}_Pine{g}' for n in('Tall','Twin','Young','Berry','Grass','Log') for g in('Bark','Leaf')]
exec(open(f'{AV[1]}/wood_kit.py',encoding='utf8').read())
MINE=('Post','ShedRoof','Palisade','Armory','ArmoryRoof','ArmoryDoor','LogPile','CampLog','Bridge','Platform','TowerDeck','Cage','CageDoor','BellFrame','Hearth','Workbench','Crates','GemShrine','WarTable','Bunks','WeaponRack','SawRack','BoatRack','FishRack')
HIDDEN_EXTRA|=set(MINE)                          # sama dengan Core.Hidden; HallWall & HallRoof punya inti terlihat (kamera di dalam balai)
_kuv=K.uv;K.uv=lambda s,g,u,v,band:cuv(band%4,u,min(max(v,.02),.98)) if g=='Canvas' else _kuv(s,g,u,v,band)
BROWN,GREY=(0,1,2),(5,6)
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
def emblem(k,c,x,y,n,s):   # lambang Raiders: dua pedang bersilang di dalam cincin (tanpa tengkorak)
    for i,q in enumerate((-1,1)):
        d=(x*q*.72+y*.7).normalized();o=c+n*(.12+.3*i);k.beam(o-d*s*.8,o+d*s*.95,s*.17,.1,CREAM,'Canvas',w=x);w=d.cross(n);k.box(o-d*s*.45,w,d,s*.62,s*.13,.3,CREAM,'Canvas',ch=.02)
def banner(k,top,x,n,w,h,band=RED,mark=True):   # kain menjuntai berujung dua lancip
    y=-UP;a,b=top-x*w/2,top+x*w/2;m=top+y*h*.82;c,d=a+y*h,b+y*h
    for P_ in((a,top,m,c),(top,b,d,m)):flat(k,P_,band,n,[cuv(band,0,.05),cuv(band,2,.05),cuv(band,2,.95),cuv(band,0,.95)])
    k.box(top,x,UP,w+.9,.42,.42,5,'Wood',ch=.08)
    if mark:
        for e in(-1,1):emblem(k,top+y*h*.42,x,UP,n*e,w*.36)
# ---------- pagar pancang ----------
def spike(k,p,t,r,n=6):
    a0=k.r.uniform(0,1);q=k.r.uniform(-.12,.12);R_=lambda y,f:[p+V((math.cos(a0+a*6.2832/n)*r*f+q*y/t,y,math.sin(a0+a*6.2832/n)*r*f)) for a in range(n)];A,B=R_(0,1.04),R_(t,.96);tip=p+UP*(t+1.9)+V((q,0,0));u0=k.r.uniform(0,1)
    for a in range(n):
        j=(a+1)%n;o=A[a]+A[j]-p*2;u=u0+a*.2;k.face('Bark',[A[a],A[j],B[j],B[a]],[(u,0),(u+.2,0),(u+.2,t/5),(u,t/5)],V((o.x,0,o.z)),True)
        o=B[a]+B[j]-p*2;k.face('Wood',[B[a],B[j],tip],[k.uv('Wood',0,.1,3),k.uv('Wood',.8,.3,3),k.uv('Wood',.4,.6,3)],V((o.x,.6,o.z)))
def palisade(k,b):
    W,X,Z_,w,h,d=frame(b);ax=w>d;L=max(w,d);n=max(round(L/2.05),1);k=ks('Post'+area(V(b['Position'])));at=lambda u,y,v:W(u,y,v) if ax else W(v,y,u)
    for i in range(n):spike(k,at(-L/2+L*(i+.5)/n,0,0),h+k.r.uniform(-.5,.5)-.6,L/n*.55)
    U=X if ax else Z_
    for y in(3.6,7.9):
        for e in(-1,1):k.beam(at(-L/2+.15,y+.12*e,e*1.12),at(L/2-.15,y+.12*e,e*1.12),.75,.42,5,'Wood',ch=.08)
def gate(lx,lz,ax,w,h,mark,out):   # gapura di atas bukaan: dua tiang besar, palang, panji. out = arah luar (lokal)
    k=ks('Gate'+str(len([n for n in KS if n.startswith('Gate')])));at=lambda u,y,v:HQ(lx+u,y,lz+v) if ax else HQ(lx+v,y,lz+u);X=HX_ if ax else HZ_;N=(HZ_ if ax else HX_)*out
    for s in(-1,1):
        p=at(s*(w/2+.75),0,0);tube(k,[p-UP*.6,p+UP*h*.5,p+UP*(h+1.4)],[1.35,1.2,1.05],9,'Bark',6)
        for y in((1.2,h-2.2) if mark else (h-2.2,)):k.box(p+UP*y,UP,X,.7,2.95,2.95,IRON,'Metal',ch=.5)
        k.beam(p+UP*(h-4.4)-X*s*.4,p+UP*(h-.5)-X*s*3.6,.8,.8,5,'Wood')
    a,b=at(-w/2-2.6,h,0),at(w/2+2.6,h,0);k.beam(a,b,1.5,1.7,6,'Wood',ch=.25);k.beam(a+UP*1.7+X*1.2,b+UP*1.7-X*1.2,1.0,1.0,5,'Wood',ch=.15)
    if mark:
        for s in(-1,1):banner(k,at(s*(w/2-2.6),h-.6,0)+N*1.2,X,N,2.9,6.2,RED,False)
        c=at(0,h+.5,0);k.box(c+N*1.05,X,UP,5.6,3.4,.4,2,'Wood',ch=.15);emblem(k,c+N*1.25,X,UP,N,1.5)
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
    if style=='cloth':   # kain bergaris di atas kasau
        n=max(round(2*hx/3.2),4);w=2*hx/n
        for s in(-1,1):
            for i in range(n):
                x0,x1=-hx+w*i,-hx+w*(i+1);T=(0,.36,.7,1.03);dip=(0,-.16,-.18,0);nrm=(UP*hz+Z_*s*(yr-ye)).normalized();band=RED if i%2 else CREAM
                for (t0,d0),(t1,d1) in zip(zip(T,dip),list(zip(T,dip))[1:]):flat(k,[at(x0,t0,s,.42+d0),at(x1,t0,s,.42+d0),at(x1,t1,s,.42+d1),at(x0,t1,s,.42+d1)],band,nrm,[cuv(band,0,.1+.27*t0),cuv(band,3,.1+.27*t0),cuv(band,3,.1+.27*t1),cuv(band,0,.1+.27*t1)])
                p=[at(x0,1.03,s,.42),at(x1,1.03,s,.42),at((x0+x1)/2,1.03,s,-1.2)];nz=Z_*s
                for e in(-1,1):k.face('Canvas',[q+nz*e*.07 for q in p],[cuv(band,0,.1),cuv(band,3,.1),cuv(band,1.5,.6)],nz*e)
    else:   # sirap kayu: tiga lapis bertindih
        n=max(round(2*hx/2.6),4);w=2*hx/n
        for s in(-1,1):
            for j,(a,c) in enumerate(((0,.40),(.33,.73),(.66,1.06))):
                for i in range(n):
                    x=-hx+w*(i+.5)+.14*(j-1);e=r.uniform(-.018,.018);y=.72-.2*j;k.beam(at(x,a,s,y-.02*(i%2)),at(x,c+e,s,y+.1-.02*(i%2)),w-.09,.34,r.choice((5,6,6,0)),'Wood',w=X,ch=.05,plank=True)
        k.beam(at(-hx-.4,0,1,.98),at(hx+.4,0,1,.98),1.7,.55,6,'Wood',w=Z_)
def shed(k,q,style,posts):   # rangka atap di atas tiang
    o,X,Z_,hx,hz,ye,yr=q;slope(k,o,X,Z_,hx,hz,ye,yr,style)
    for s in(-1,1):k.beam(o+X*(-hx+.3)+Z_*s*(hz-1.6)+UP*(ye+.55),o+X*(hx-.3)+Z_*s*(hz-1.6)+UP*(ye+.55),1.0,1.1,5,'Wood')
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
def hall():   # balai Kapten: dinding gelondong, atap sirap, langit-langit papan, lantai papan
    k=ks('HallWall');r=k.r;o,X,Z_,hx,hz,ye,yr=roofs('HallRoof')[0];h=14
    for b in(b for b in BL if b['Name']=='HallWall'):
        W,BX_,BZ_,w,H_,d=frame(b);ax=w>d;L=max(w,d);n=7;t=h/n;at=lambda u,y,v=0:W(u,y+.5,v) if ax else W(v,y+.5,u)
        for i in range(n):
            e0,e1=[.9+.35*((i+ax)%2)]*2;y=t*(i+.5)
            if not ax and b['Position'][2]>HO.z+72:e1=.45
            tube(k,[at(-L/2-.05-(e0-.9),y),at(L/2+.05+(e1-.9),y)],[1.13+.05*(i%2)]*2,8,'Bark',5)
        k.box(at(0,.35 if ax else .5),BX_ if ax else BZ_,UP,L+.5,1.5,3.1,0,'Wood',ch=.25)
    J=lambda x,z,hh:k.beam(HQ(x,-.4,z),HQ(x,hh,z),2.75,2.75,6,'Wood',w=HX_,ch=.25)
    for x in(-7,7):J(x,57,10.6)
    for s in(-1,1):
        for z in(65.5,74.5):J(s*25,z,9.8)
        k.beam(HQ(s*25,10.3,64),HQ(s*25,10.3,76),1.5,2.95,5,'Wood',ch=.2);tube(k,[HQ(s*25,12.4,65.95),HQ(s*25,12.4,74.05)],[1.5]*2,8,'Bark',5)
        J(s*26,57,13.9)
    k.beam(HQ(-9,11.2,57),HQ(9,11.2,57),1.6,2.95,5,'Wood',ch=.25);tube(k,[HQ(-6.5,13.3,57),HQ(6.5,13.3,57)],[1.3]*2,8,'Bark',5)
    k=ks('HallRoof');slope(k,o,X,Z_,hx,hz,ye,yr,'shingle')
    for s in(-1,1):   # segitiga ujung atap dari papan tegak + lis
        n=13
        for i in range(n):
            z=-hz+2*hz*(i+.5)/n;top=yr-(yr-ye)*abs(z)/hz-.1
            if top-ye<.8 and abs(z)>hz-1.6:top=ye+.5
            k.box(o+X*s*(hx-.02+.05*(i%2))+Z_*z+UP*((top+ye-1.75)/2),UP,Z_,top-ye+1.75,2*hz/n-.08,.6,r.choice((0,1,2)),'Wood',ch=.07)
        for e in(-1,1):k.beam(o+X*s*(hx+.55+.07*e)+UP*(yr+.35),o+X*s*(hx+.55+.07*e)+Z_*e*(hz+.7)+UP*(ye+.05),1.3,.5,5,'Wood',w=UP,ch=.1)
        k.box(o+X*s*(hx+.45)+UP*(ye+3.4),Z_,UP,4.6,4.6,.5,6,'Wood',ch=.2);emblem(k,o+X*s*(hx+.68)+UP*(ye+3.4),Z_,UP,X*s,1.9)
    n=14   # langit-langit & balok
    for i in range(n):k.box(o+X*(-hx+.4+(2*hx-.8)*(i+.5)/n)+UP*(ye-1.6),Z_,X,2*hz-.2,(2*hx-.8)/n-.08,.4,r.choice((0,1,2,2)),'Wood',ch=.06)
    for x in(-18,-6,6,18):k.beam(HQ(x,11.65,58.2),HQ(x,11.65,87.6),1.2,1.3,6,'Wood',ch=.15)
    k=ks('HallFloor');n=18
    for i in range(n):k.box(HQ(-23.7+47.4*(i+.5)/n,-.04,72.4),HZ_,HX_,30.6,47.4/n-.07,.5,r.choice((0,1,2,5)),'Wood',ch=.06,plank=True)
    k.box(HQ(0,.1,69),HZ_,HX_,16,8,.5,RED,'Canvas',ch=.05)   # permadani
    for s in(-1,1):k.box(HQ(s*3.4,.24,69),HZ_,HX_,15.2,.5,.5,OCHRE,'Canvas',ch=.04)
    k=ks('HallTrim')
    for x in(-16.5,16.5):banner(k,HQ(x,12.2,55.2),HX_,-HZ_,5.4,9.4)
    for x in(-9.6,9.6):lantern(k,HQ(x,8.6,54.9));k.beam(HQ(x,10.3,55.9),HQ(x,10.3,54.6),.3,.3,IRON,'Metal')
    for x in(-12,0,12):lantern(k,HQ(x,9.2,70));
    for x in(-10,10):banner(k,HQ(x*.72,10.6,87.2),HX_,-HZ_,4,7.4,BLUE if x<0 else RED)
def shrine(k,b):   # tempat Beacon Gem: ceruk bertiang dengan alas; Gem melayang di atas alas (3,6 stud dari lantai)
    W,X,Z_,w,h,d=frame(b);k=ks('GemShrine')
    k.box(W(0,1.15,0),X,Z_,w+.3,d+.3,1.2,5,'Wood',ch=.2);k.box(W(0,2.2,.0),X,Z_,3.6,3.0,1.3,6,'Wood',ch=.25);k.box(W(0,3.05,0),X,Z_,2.6,2.2,.42,OCHRE,'Canvas',ch=.08)
    for a in(-1,1):
        for c in(-1,1):k.beam(W(a*(w/2-.55),1.4,c*(d/2-.55)),W(a*(w/2-.55),h-.8,c*(d/2-.55)),.95,.95,6,'Wood',ch=.15)
        k.box(W(a*(w/2-.55),2.6,-d/2+.55),UP,X,.6,1.5,1.5,IRON,'Metal',ch=.1)
    k.box(W(0,h-.5,0),X,Z_,w+.7,d+.7,.8,5,'Wood',ch=.2);k.box(W(0,h+.15,0),X,Z_,w-1,d-1,.7,6,'Wood',ch=.25);k.box(W(0,5.2,d/2-.5),X,UP,w-1.6,6.6,.3,RED,'Canvas',ch=.03);emblem(k,W(0,6.6,d/2-.66),X,UP,-Z_,1.4)
def wartable(k,b):   # meja peta + papan peta besar di belakangnya
    W,X,Z_,w,h,d=frame(b);k=ks('WarTable');r=k.r
    for a in(-1,1):
        for c in(-1,1):k.beam(W(a*(w/2-.8),.3,-d/2+.8+(c>0)*(d-2.6)),W(a*(w/2-.8),3.2,-d/2+.8+(c>0)*(d-2.6)),.7,.7,6,'Wood')
    k.box(W(0,3.45,-.5),X,Z_,w-.2,d-1.2,.5,5,'Wood',ch=.1);k.box(W(-.4,3.72,-.5),X,Z_,w-2.2,d-2.4,.22,CREAM,'Canvas',ch=.02)
    for x,z,s,q in((-2.6,-1.1,1.5,BLUE),(.6,.2,1.9,OCHRE),(2.2,-1.5,1.2,BLUE),(-1.0,-1.6,.8,OCHRE)):k.box(W(x,3.86,z),X,Z_,s,s*.7,.2,q,'Canvas',ch=.03)
    for x,z,q in((-3,-.2,RED),(1.4,-.9,RED),(3,.4,BLUE)):k.beam(W(x,3.8,z),W(x,4.8,z),.16,.16,IRON,'Metal');k.box(W(x+.32,4.55,z),X,UP,.7,.46,.12,q,'Canvas',ch=.02)
    k.box(W(0,6.4,d/2-.6),X,UP,w-.4,4.8,.5,2,'Wood',ch=.12);k.box(W(0,6.4,d/2-.95),X,UP,w-1.6,3.8,.16,CREAM,'Canvas',ch=.02)
    for i,(x,y,s) in enumerate(((-2.8,7.1,1.6),(-.4,5.8,1.2),(1.7,7.0,1.4),(3.1,5.6,1.0))):k.box(W(x,y,d/2-1.12),X,UP,s,s*.65,.12,(OCHRE,BLUE,OCHRE,RED)[i],'Canvas',ch=.02)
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
    k=ks('AlarmBell');c=W(0,h-4.6,0);k.lathe(tuple(c),[(0,3.4),(.5,3.4),(.95,3.0),(1.2,1.6),(1.45,.6),(1.95,0),(1.7,0),(1.1,1.0),(0,2.4)],12,BRASS);k.lathe(tuple(c),[(0,-.5),(.4,-.3),(.4,.1),(.12,.3),(.12,2.4)],6,IRON)
def crates(k,b):   # peti bertumpuk rapat, sebagian ditutup terpal
    W,X,Z_,w,h,d=frame(b);k=ks('Stores'+area(V(b['Position'])));r=k.r;nx,nz=max(round(w/4.2),1),max(round(d/4.2),1);cx,cz=w/nx,d/nz;g=.55;cy=(h-g)/2
    for j in range(2):
        for i in range(nx):
            for m in range(nz):
                s=.16+.1*((i+m+j)%2);c=W(-w/2+cx*(i+.5),g+cy*(j+.5),-d/2+cz*(m+.5));a,e,t=cx-s*2,cz-s*2,cy-.12;k.box(c,X,Z_,a-.3,e-.3,t-.5,r.choice(BROWN),'Wood',ch=.05)
                for y in(-1,1):
                    for q in(-1,1):k.box(c+UP*y*(t/2-.35)+Z_*q*(e/2-.12),X,UP,a,.62,.36,5,'Wood',ch=.06);k.box(c+UP*y*(t/2-.35)+X*q*(a/2-.12),Z_,UP,e-.64,.62,.36,5,'Wood',ch=.06)
                for q in(-1,1):k.beam(c+X*(a/2-.35)*q-UP*(t/2-.7)+Z_*(e/2+.01)*(-1),c+X*(a/2-.35)*q+UP*(t/2-.7)-Z_*(e/2+.01),.6,.3,6,'Wood')
    if nx*nz>2 or r.random()<.5:
        band=r.choice((RED,BLUE,CREAM));k.box(W(0,h+.16,0),X,Z_,w+.2,d+.2,.34,band,'Canvas',ch=.1)
        for q in(-1,1):k.box(W(0,h-.85,q*(d/2+.14)),X,UP,w*.96,2.0,.24,band,'Canvas',ch=.05)
def bunks(k,b):   # ranjang susun
    W,X,Z_,w,h,d=frame(b);k=ks('Barrack');n=3;L=d/n
    for i in range(n+1):
        for a in(-1,1):k.beam(W(a*(w/2-.4),.2,-d/2+.4+(d-.8)*i/n),W(a*(w/2-.4),h,-d/2+.4+(d-.8)*i/n),.75,.75,6,'Wood')
    for i in range(n):
        z=-d/2+L*(i+.5)
        for j,y in enumerate((2.2,6.4)):
            k.box(W(0,y,z),Z_,X,L-.6,w-.5,.5,k.r.choice(BROWN),'Wood',ch=.08);k.box(W(0,y+.55,z),Z_,X,L-1.2,w-1.3,.62,CREAM,'Canvas',ch=.15);k.box(W(0,y+.72,z+L*.12),Z_,X,L*.55,w-1.05,.56,(RED,BLUE,OCHRE)[(i+j)%3],'Canvas',ch=.15);k.box(W(0,y+1.0,z-L*.34),X,Z_,w-2.2,1.4,.5,CREAM,'Canvas',ch=.18)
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
            for j,yy in enumerate((2.1,3.75)):k.box(f(0,y2+yy),U,UP,L,1.35,.42,(1,2)[j],'Wood',ch=.08)
            for u in(-h+.6,-3,3,h-.6):k.beam(f(u,y2+.9),f(u,y2+4.8),.62,.8,6,'Wood',w=U)
            if s<0 or ax==0:banner(ks('TowerTrim'),f(0,y2+4.3)+(Z_ if ax==0 else X)*s*1.3,U,(Z_ if ax==0 else X)*s,6.4,9.5)
    q=min(roofs('ShedRoof'),key=lambda q:(q[0]-o).length);slope(k,*q,'shingle');_,RX,RZ,hx,hz,ye,yr=q
    for s in(-1,1):
        k.beam(at(-hx+.5,ye+.2,s*7),at(hx-.5,ye+.2,s*7),1.1,1.2,5,'Wood');n=7
        for i in range(n):z=-hz+2*hz*(i+.5)/n;t=yr-(yr-ye)*abs(z)/hz-.25;k.box(at(s*(hx-1.4),(t+ye+.1)/2,z),UP,Z_,max(t-ye-.1,.5),2*hz/n-.08,.4,r.choice(BROWN),'Wood',ch=.05)
    for i in range(20):k.beam(at(-8.25,fl+10.9+i*1.2,-1.3),at(-8.25,fl+10.9+i*1.2,1.3),.36,.36,5,'Wood')   # tangga menggantung, tidak bisa dicapai
    for e in(-1,1):k.beam(at(-8.25,fl+10.2,e*1.35),at(-8.25,y2+1.4,e*1.35),.5,.5,6,'Wood')
    lantern(k,at(0,y2+7.6,0));tube(k,[at(0,yr-.6,0),at(0,yr+7,0),at(0,yr+14,0)],[.5,.42,.3],8,'Bark',5)
    k.lathe(tuple(at(0,yr+14,0)),[(0,0),(.6,.1),(.7,.6),(.3,1.0),(0,1.1)],8,BRASS)
    k=ks('OutpostFlag');n=6;P_=[]   # bendera: mesh terpisah
    for i in range(n+1):x=.35+10.5*i/n;z=.65*math.sin(i*1.05)*i/n;P_.append((at(x,yr+13.4-.05*i,z),at(x-(.0 if i<n else 2.2),yr+7.6+.35*i/n,z)))
    for (a,c),(e,f) in zip(P_,P_[1:]):
        i=P_.index((a,c));N=(e-a).cross(c-a).normalized()
        for s in(-1,1):k.face('Canvas',[p+N*s*.06 for p in(a,e,f,c)],[cuv(RED,i*1.6,.05),cuv(RED,i*1.6+1.6,.05),cuv(RED,i*1.6+1.6,.95),cuv(RED,i*1.6,.95)],N*s,True)
    c=(P_[2][0]+P_[3][0]+P_[2][1]+P_[3][1])/4
    for s in(-1,1):
        for e in(-1,1):N=(P_[3][0]-P_[2][0]).cross(P_[2][1]-P_[2][0]).normalized()*e;U=(P_[3][0]-P_[2][0]).normalized();k.beam(c+N*(.2+.13*(s>0))-(U*s+UP).normalized()*1.7,c+N*(.2+.13*(s>0))+(U*s+UP).normalized()*1.9,.42,.1,CREAM,'Canvas',w=U)
def cage(k,b):
    W,X,Z_,w,h,d=frame(b);k=ks('Cage');ax=w>d;L=max(w,d);at=lambda u,y,v=0:W(u,y,v) if ax else W(v,y,u);U=X if ax else Z_;n=max(round(L/1.35),2)
    for y in(.95,h*.5,h-.9):k.box(at(0,y),U,UP,L+(1.0 if L>8 else .1),.7,.7,6,'Wood',ch=.1)
    for i in range(n):u=-L/2+L*(i+.5)/n;k.beam(at(u,.6),at(u,h-.2),.36,.36,IRON,'Metal')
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
        c=o+X*x+Z_*z+UP*2.78;k.box(c,X,Z_,3.0,1.6,.3,CREAM,'Canvas',ch=.08) if yaw else k.box(c,Z_,X,3.0,1.6,.3,BLUE,'Canvas',ch=.08)
    gate(4,-91.1,True,17,14.5,True,-1);gate(-48.1,30,False,16,13.5,True,-1);gate(48.1,-12.5,False,15,14.5,False,1);gate(-.5,-2,True,19,13.5,True,-1)
    k=ks('Breach')   # celah pagar: pancang patah & rebah di kedua sisi bukaan, di atas tanah luar
    for lz,t in((-38.6,3.4),(-29.4,4.6)):spike(k,HQ(-47.6,-.4,lz),t,.95)
    campfire(-122,106.5);campfire(-103,-103)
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
none=lambda k,b:None
for n_ in('Post','ShedRoof','HallWall','HallRoof','TowerDeck'):SPECIAL[n_]=none
SPECIAL.update(Peak=bare,Boulder=bare,Palisade=palisade,Armory=armory,ArmoryRoof=armoryroof,ArmoryDoor=irondoor('ArmoryDoor'),CageDoor=irondoor('CageDoor'),Cage=cage,GemShrine=shrine,WarTable=wartable,Workbench=workbench,WeaponRack=weaponrack,BellFrame=bell,Crates=crates,Bunks=bunks,Platform=platform,Bridge=bridge,Hearth=hearth,BoatRack=boatrack,FishRack=fishrack,SawRack=sawrack,LogPile=lambda k,b:logpile(ks('Piles'+area(V(b['Position']))),b),CampLog=camplog)
FINISH+=[hall,forge,tower,camps,roads]
_h=lambda x,y,z:tuple(HQ(x,y,z))
VIEWS=[(_h(6,34,-150),_h(0,4,-20),24),(_h(0,13,-84),_h(0,5,0),18),(_h(-24,16,4),_h(2,7,60),17),(_h(3,8,58.5),_h(-3,4,88),13),((116,22,-52),(153,24,-6),17),((-104,30,-30),(-40,10,20),20),((-150,24,-140),(-112,6,-94),20),((-150,24,140),(-108,5,102),20),
    ((70,26,-150),(114,6,-116),22),((160,28,146),(122,6,98),22),(_h(-20,12,-40),_h(-40,5,-10),16),(_h(16,12,-60),_h(40,5,-82),18),((153,12,-34),(152,11,-6),18),(_h(-120,70,110),_h(0,5,30),24),((-30,30,46),(-58,14,16),18),((290,140,-260),(0,0,10),26)]
_shots=shots
def shots(name,cams,**kw):   # CAMS = nomor sudut (heksadesimal)
    for i,p in enumerate(LAMPS):   # perkiraan PointLight di game
        l=bpy.data.lights.new(f'lamp{i}','POINT');l.energy=2600;l.color=(1,.62,.3);l.shadow_soft_size=.4;o=bpy.data.objects.new(l.name,l);o.location=(p.x,-p.z,p.y-1.4);bpy.context.scene.collection.objects.link(o)
    pick=os.environ.get('CAMS')
    if name.endswith('_arah'):cams=[cams[int(i)] for i in pick or '01234567'];name+=(pick or 'x')+'_'
    elif not name.endswith('_rock'):cams=[VIEWS[int(i,16)] for i in pick or '01234567'];name+=(pick or 'x')+'_'
    _shots(name,cams,**kw)
