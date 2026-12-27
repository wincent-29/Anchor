# Bentuk khas Floodgate Valley (tema Ngarai Hijau): desa batu & plester yang lama terendam, menara jam, dua pintu air raksasa, dinding kanal, kincir.
# Dijalankan oleh island_model.py. Kit: town_kit.py. Tanpa tekstur baru. Air (Lake, Falls, Runoff) tetap Part yang digerakkan World/Floodgates.
# Kontrak mesh yang digerakkan script: FloodgateWest/East, SluiceWest/East (naik), WheelFloodWest/East, WheelSluiceWest/East (berputar), TownVault, StrandedBoat,
# LiftCarWest/East & LiftWeightWest/East (lift katrol, digerakkan World/CargoLifts; talinya dibuat script).
CELL=(112,96);HOLLOW=NOPATH=True
def tex_(n,g):MATS[n]=mat(g,0);MATS[n].name=n
for n_,g_ in(('Metal','ShipTrim'),('Canvas','Cloth'),('Hull','ShipWood'),('Soil','Sand'),('Signal','Cloth'),('Stone','FortMossStone'),('StoneDark','FortMossStone'),('Paving','FortMossPaving'),('Plaster','Plaster'),('Roof','RoofTile'),('Mud','Sand'),('Kelp','Sand')):tex_(n_,g_)
def tmat(n,tex,alpha=False):
    m=mat(tex,0);m.name=n;t=m.node_tree;i=next(q for q in t.nodes if q.type=='TEX_IMAGE' and q.image.colorspace_settings.name=='sRGB');g=t.nodes.new('ShaderNodeMath');g.operation='GREATER_THAN';g.inputs[1].default_value=.5
    t.links.new(i.outputs['Alpha'],g.inputs[0]);t.links.new(g.outputs[0],t.nodes['Principled BSDF'].inputs['Alpha']);return m
MATS['GorgeLeaf']=tmat('GorgeLeaf','GorgeLeaf',True)
EXTRA_SCALE.update(Soil=12.,Mud=18.,Kelp=9.,Stone=16.,StoneDark=16.,Paving=16.,Plaster=11.,Roof=11.,Hull=30.)
TINT=dict(Rock=(.94,.94,.88),RockDark=(.76,.73,.68),Grass=(1,1,.86),Sand=(.93,.93,.96),Wood=(.72,.68,.63),Hull=(.74,.70,.66),Canvas=(.82,.88,.98),Soil=(.62,.52,.40),Signal=(1.,.80,.30),Stone=(1,1,1),StoneDark=(.78,.82,.80),Paving=(1,1,1),Plaster=(.90,.90,.80),Roof=(.86,.80,.74),Mud=(.56,.54,.42),Kelp=(.30,.42,.22))
THEMES[ID]=dict(Rock='GorgeCliff',tint=dict(TINT,RockDark=tuple(q**2.2 for q in TINT['RockDark'])))
DECOR_LIBS['GorgeForest']=['Gorge%s_Gorge%s'%(n,g) for n in('Canopy','Spire','Vine','TreeFern','Taro','Bush') for g in('Bark','Leaf')]
CLEARWAY=('LiftCar','LiftWeight','Stair');RIM=99.;CLIFF_FROM=19.;CLIFF_BUDGET=int(os.environ.get('BUDGET','19500'));CLIFF_VOXEL=1.;CLIFF_SEED=41;VINES=()
exec(open(f'{AV[1]}/town_kit.py',encoding='utf8').read())
MINE=('Post','ShedRoof','HouseWall','ClockTower','GateFrame','Pillar','Bridge','Canal','Lake','Falls','Runoff','Floodgate','Sluice','Boat','Crates','Awning','LogPile','Switch','Chest','Prop','Stair','StairWall','LiftPost','LiftFrame','LiftCar','LiftWeight','Culvert')
HIDDEN_EXTRA|=set(MINE)
for n_ in MINE:SPECIAL[n_]=lambda k,b:None
CLEAR=('HouseWall','Pillar','Floodgate','Falls','Bridge','Sluice','Canal','Ramp','Switch','Crates','Post','Prop','Stair','StairWall','LiftPost','LiftWeight','Culvert')
in_lake=lambda b:(b['Position'][0]/172)**2+(b['Position'][2]/140)**2<.75
PAVED=lambda b:b['Tone'] in('Rock','RockLight') or b['Tone']=='Path' and in_lake(b)
DEEP_FLOOR=lambda b:in_lake(b) and tops(b)<26 and b.get('Tone')=='Grass'
side=lambda b:'West' if b['Position'][0]<0 else 'East'
def timber_room(b,q):   # ruang katrol di atas dua menara: papan tegak, genteng
    house(b,q,'Hull','tile',None,'GateTower'+side(b),plinth=False,moss=2)
def towers():
    for b in named('Pillar'):
        W,X,Z_,w,h,d=frame(b);big=h>24;k=ks(('GateTower' if big else 'SluiceTower')+side(b));skin4(k,W,X,Z_,w,d,-.3,h+(.1 if big else 0),'Stone',0,None if big else 'Paving');skin4(k,W,X,Z_,w+.8,d+.8,-.6,3.2 if big else 2.2,'StoneDark',.4)
        quoins(k,W,X,Z_,w,d,3.2 if big else 2.2,h-(1.3 if big else 1.4),3.1 if big else 2.4)
        ring_course(k,W,X,Z_,w,d,h-.8,1.0,.55)
        if big:
            ring_course(k,W,X,Z_,w,d,h*.52,.8,.4)
            for s in(-1,1):   # penopang siku ke ruang katrol
                for e in(-1,1):k.beam(W(s*2.2,h-5.5,e*(d/2+.2)),W(s*2.2,h-.2,e*(d/2+2.6)),.8,.8,5,'Wood')
            if b['Position'][0]*b['Position'][2]>0:ivy(k,W(0,h*.5,-d/2),-Z_,X,5,11)
            ivy(k,W(w/2 if b['Position'][0]>0 else -w/2,h*.8,0),X*(1 if b['Position'][0]>0 else -1),Z_,5,14)
        else:brick(k,W(0,h+.35,0),X,Z_,(w/2+.5,.4,d/2+.5),'Rock',True)
def floodgates():
    G=[b for b in named('GateFrame')]
    for b in G:
        W,X,Z_,w,h,d=frame(b);n=side(b);s=1 if b['Position'][0]>0 else -1
        if d>40:   # balok raksasa di antara menara, lengan derek ke arah danau
            k=ks('GateCrane'+n);k.box(W(0,h/2,0),Z_,UP,d,h,w-.4,5,'Wood',ch=.35);[k.box(W(0,h/2,z),Z_,UP,1.0,h+.5,w+.1,IRON,'Metal',ch=.08) for z in(-12.5,-4,4,12.5)]
            for z in(-8,8):
                k.beam(W(s*3,h*.55,z),W(-s*19.6,h*.55,z),1.7,1.5,6,'Wood',ch=.18);k.beam(W(-s*2.2,-5,z),W(-s*12,h*.55-.6,z),1.1,1.1,5,'Wood')
                c=W(-s*18.4,h*.55-.2,z)
                for e in(-1,1):k.box(c+Z_*e*1.25,X,UP,3.4,3.6,.4,IRON,'Metal',ch=.1)
                wheel_disc(k,c-Z_*.55,Z_,1.9,1.1,'Hull');iron(k,[c-Z_*1.9,c+Z_*1.9],[.4,.4],8)
            k.beam(W(-s*19.2,h*.55,-10),W(-s*19.2,h*.55,10),1.1,1.2,5,'Wood')
        elif w<5 and h==3:   # palang pintu air kecil: kuda-kuda & tromol
            k=ks('SluiceTower'+n);k.box(W(0,h/2,0),Z_,UP,d,h-.4,w-.3,5,'Wood',ch=.25);[k.box(W(0,h/2,z),Z_,UP,.8,h,w,IRON,'Metal',ch=.06) for z in(-9.5,9.5)]
            for z in(-6,6):wheel_disc(k,W(-.5,h+1.1,z),X,1.6,1.,'Hull');[k.box(W(e*.85,h+.8,z),UP,Z_,2.6,1.,.3,5,'Wood',ch=.05) for e in(-1,1)]
            k.beam(W(0,h+1.1,-7.5),W(0,h+1.1,7.5),.5,.5,IRON,'Metal')
    for b in named('Floodgate'):   # daun pintu: papan tegak tebal, sabuk besi, rantai sampai ke derek
        W,X,Z_,w,h,d=frame(b);s=1 if b['Position'][0]>0 else -1;k=ks('Floodgate'+side(b));n=12
        for i in range(n):k.box(W(.05*(i%2),h/2,(i-(n-1)/2)*d/n),UP,Z_,h,d/n-.06,w-1.0,(5,6,5,7)[i%4],'Hull',ch=.12)
        for y in(1.3,h/2,h-1.2):k.box(W(0,y,0),Z_,UP,d+.1,1.3,w,IRON,'Metal',ch=.1)
        for z in(-d*.42,0,d*.42):[k.box(W(e*(w/2-.1),h/2,z),UP,Z_,h-.6,1.0,.55,5,'Wood',ch=.08) for e in(-1,1)]
        for z in(-8,8):
            hoop(k,W(0,h+.5,z),Z_,1.0,.34);T_=60.5-b['Position'][1];m=int((T_-h)/1.7)
            for i in range(m):k.box(W(0,h+1.4+(T_-h-1.4)*(i+.5)/m,z),UP,Z_ if i%2 else X,1.75,.95,.36,IRON,'Metal',ch=.05)
    for b in named('Sluice'):
        W,X,Z_,w,h,d=frame(b);k=ks('Sluice'+side(b));n=8
        for i in range(n):k.box(W(0,h/2,(i-(n-1)/2)*d/n),UP,Z_,h,d/n-.06,w-1.1,(5,7,6,5)[i%4],'Hull',ch=.1)
        for y in(1.2,h/2,h-1.0):k.box(W(0,y,0),Z_,UP,d,1.0,w-.2,IRON,'Metal',ch=.08)
        for z in(-6,6):k.beam(W(0,h-.5,z),W(0,h+8.2,z),.5,.42,IRON,'Metal')
    for b in named('Bridge'):
        W,X,Z_,w,h,d=frame(b);k=ks('GateBridge'+side(b));planking(k,W,X,Z_,w,d,h+.32,.6,2.4,False)
        for z in(-11,-4,4,11):k.box(W(0,h-1.6,z),X,UP,w-.4,1.7,1.5,5,'Wood',ch=.15)
        for e in(-1,1):k.box(W(e*(w/2-.4),h+.62,0),Z_,UP,d-.5,.6,.7,6,'Wood',ch=.08)
    for b in named('Switch'):   # tiang & roda kuning
        W,X,Z_,w,h,d=frame(b);big=w>d;n=side(b);ax=Z_ if big else X;sd=X if big else Z_;k=ks('GateCrane'+n if big else 'SluiceTower'+n);c=W(0,2.9,0)
        for s in(-1,1):k.beam(W(0,-.2,0)+sd*s*1.9-ax*.95,c-ax*.95+sd*s*.3+UP*.6,.7,.7,5,'Wood')
        k.box(c-ax*.95,ax,UP,.9,1.4,1.4,IRON,'Metal',ch=.12);brick(k,W(0,.25,0),X,Z_,(w/2+.4,.4,d/2+.4),'Rock');handwheel(ks(('WheelFlood' if big else 'WheelSluice')+n),c+ax*.12,ax,1.95)
def canals():
    for b in named('Canal'):
        W,X,Z_,w,h,d=frame(b);k=ks('Canal'+area(V(b['Position'])));skin4(k,W,X,Z_,w,d-.6,-.4,h-1.0,'Stone',.0);skin4(k,W,X,Z_,w+.7,d-1.2,-.4,4.6,'StoneDark',.35);n=round(d/6)
        for i in range(n):brick(k,W(0,h-.52,(i-(n-1)/2)*d/n),X,Z_,(w/2+.55,.56,d/n/2-.05),'Rock',True)
        m=round(d/15)
        for i in range(m+1):
            z=(i/m-.5)*(d-3.4)
            for e in(-1,1):brick(k,W(e*(w/2+.42),h*.42,z),X,Z_,(.55,h*.42+.3,1.3),'StoneDark')
            if i<m:
                z+=d/m/2
                for e in(-1,1):
                    if k.r.random()<.55:ivy(k,W(e*w/2,h-1.1,z),X*e,Z_,k.r.uniform(6,9),k.r.uniform(6,13))
def clock():
    B=named('ClockTower');k=ks('ClockTower');b=B[0];W,X,Z_,w,h,d=frame(b);b0=b['Position'][1];y=lambda i:B[i]['Position'][1]-b0
    skin4(k,W,X,Z_,w,d,-.4,h,'Stone');skin4(k,W,X,Z_,w+1.,d+1.,-.4,4.2,'StoneDark',.7);quoins(k,W,X,Z_,w,d,4.2,h-.6,3.0);ring_course(k,W,X,Z_,w,d,h+.1,1.2,.6)
    w2=B[1]['Size'][0];y1=y(1)+B[1]['Size'][1];skin4(k,W,X,Z_,w2,w2,h-.5,y1,'Stone');quoins(k,W,X,Z_,w2,w2,h+.8,y1-.6,3.0);ring_course(k,W,X,Z_,w2,w2,h+13,.8,.4)
    w3=B[2]['Size'][0];y2=y(2);skin4(k,W,X,Z_,w3,w3,y2,y2+3,'StoneDark',0,'Paving');quad(k,'StoneDark',[W(a*w3/2,y2+.0,c*w3/2) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))],-UP);ring_course(k,W,X,Z_,w3,w3,y2+2.6,1.,.5)
    for N,A in((-Z_,X),(X,Z_),(Z_,X),(-X,Z_)):
        o=W(0,0,0)
        for u in(-5.4,-1.8,1.8,5.4):brick(k,o+N*(w2/2+.62)+A*u+UP*(y2-.9),A,N,(.6,.95,.7),'Rock')   # penyangga lis
        for q in((12,1.6),(24,1.6),(36,1.6),(h+7,1.4),(h+20,1.4)):slit(k,o+N*((w if q[0]<h else w2)/2+.04)+UP*q[0],N,A,5,q[1])
        ivy(k,o+N*(w2/2)+A*k.r.uniform(-3,3)+UP*(y1-1),N,A,7,16);ivy(k,o+N*(w/2+.6)+A*k.r.uniform(-4,4)+UP*(h+.3),N,A,8,15)
    f=min(((-Z_,X),(X,Z_),(Z_,X),(-X,Z_)),key=lambda q:(q[0]-Z_).length);door(k,W(0,.4,0)+f[0]*(w/2+.55),f[0],f[1],5,8.6,True)
    b=B[3];w4=b['Size'][0];y3=y(3);y4=y3+b['Size'][1];skin4(k,W,X,Z_,w4,w4,y3-.3,y4,'Plaster')
    for a in(-1,1):
        for c in(-1,1):k.beam(W(a*w4/2,y3-.2,c*w4/2),W(a*w4/2,y4,c*w4/2),1.5,1.5,5,'Wood',ch=.15)
    for s in(-1,1):k.box(W(0,y4-.5,s*(w4/2+.1)),X,UP,w4+1.2,1.1,1.2,5,'Wood',ch=.12);k.box(W(s*(w4/2+.1),y4-.55,0),Z_,UP,w4+1.0,1.1,1.3,5,'Wood',ch=.12)
    for N,A in((-Z_,X),(X,Z_),(Z_,X),(-X,Z_)):   # muka jam berhenti di 3:40
        c=W(0,(y3+y4)/2-.3,0)+N*(w4/2+.1);n=16
        for R_,o,g,band in((4.3,.25,'Wood',5),(3.7,.42,'Canvas',CREAM)):
            P=[c+N*o+(A*math.cos(6.2832*i/n)+UP*math.sin(6.2832*i/n))*R_ for i in range(n)];k.face(g,P,[k.uv(g,math.cos(6.28*i/n)*2,.5+.4*math.sin(6.28*i/n),band) for i in range(n)],N)
            for i in range(n):j=(i+1)%n;k.face(g,[P[i],P[j],P[j]-N*(o+.2),P[i]-N*(o+.2)],[k.uv(g,i,.1,band),k.uv(g,i+1,.1,band),k.uv(g,i+1,.4,band),k.uv(g,i,.4,band)],(P[i]+P[j])/2-c)
        rt=A if A.cross(UP).dot(N)>0 else -A
        for i in range(12):a=i*.5236;p=rt*math.sin(a)+UP*math.cos(a);k.box(c+N*.48+p*3.1,p,N.cross(p),.9 if i%3==0 else .55,.3,.12,IRON,'Metal',ch=.02)
        for a,l,o in((math.radians(110),2.0,.66),(math.radians(240),2.9,.82)):p=rt*math.sin(a)+UP*math.cos(a);k.box(c+N*o+p*l*.42,p,N.cross(p),l*1.2,.36,.14,IRON,'Metal',ch=.03)
    e=w4/2+2.0;top=W(0,y4+17,0);n=6   # puncak limas berlapis genteng
    for i in range(n):
        a,c=i/n,(i+1)/n;f=lambda t:(1-t)**1.12
        for m,(N,A) in enumerate(((-Z_,X),(X,Z_),(Z_,X),(-X,Z_))):
            pt=lambda t,s,o=0:W(0,0,0)+N*(e*f(t)+o)+A*s*(e*f(t)+o)+UP*(y4+17*t)
            P=[pt(a,-1,.18),pt(a,1,.18),pt(c,1),pt(c,-1)];x=e*f(a);P=P if f(c)>.01 else P[:3];k.face('Roof',P,[(-x/11,.02+.5*(i%2)),(x/11,.02+.5*(i%2)),(e*f(c)/11,.48+.5*(i%2)),(-e*f(c)/11,.48+.5*(i%2))][:len(P)],N+UP*.5)
            L=[pt(a,-1,-.1),pt(a,1,-.1)];quad(k,'Roof',[P[0],P[1],L[1]-UP*.3,L[0]-UP*.3],N,11)
    k.face('Wood',[W(a*(e+.18),y4,c*(e+.18)) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))],[k.uv('Wood',u,v,6) for u,v in((0,.1),(6,.1),(6,.9),(0,.9))],-UP);iron(k,[top-UP*1.2,top+UP*4.6],[.4,.16],7);k.lathe(tuple(top+UP*1.6),[(0,-.9),(.75,-.4),(.75,.4),(0,.9)],8,BRASS)
    V_=[W(0,y3-6,w2/2+1.6),W(0,y3-6,-w2/2-1.6)];BLUES.extend(V_)
OWNED=[]
def houses():
    R=pair_roofs();i=0
    for b,q in R:
        if b['Name']=='GateFrame':timber_room(b,q);continue
        if b['Name']=='ClockTower':continue
        x,z=b['Position'][0],b['Position'][2];lake=in_lake(b);i+=1
        if b.get('Label')=='Old Mill':house(b,q,'Stone','tile',(x*.6,z*.6),'Mill',lit=True,stoneframe=True,frame_=False,ivy_=1,moss=2,chimney=True);continue
        if lake:
            t=(0,0) if abs(x)<60 else ((-108,4) if x<0 else (110,4));low=b['Size'][1]<8
            house(b,q,('Plaster','Stone','Plaster')[i%3] if not low else ('Plaster','Stone')[i%2],'tile',t,lit=False,ivy_=1,moss=3,chimney=i%3!=1,shut=i%2==0)
        else:house(b,q,'Plaster' if i%2 else 'Hull','tile' if i%2 else 'shingle',(x*1.4,z*1.4),lit=True,chimney=True,moss=1)
    sheds(lambda q,i:'cloth' if q[0].x>100 and q[0].z<0 else 'shingle')
def mill():   # kincir air yang sudah berhenti, menempel dinding penggilingan
    for b in named('Prop'):
        W,X,Z_,w,h,d=frame(b);k=ks('MillWheel');R_=h/2-.2;c=W(0,h/2+.1,0);ax,sd=(X,Z_) if w<d else (Z_,X);T_=min(w,d);n=14;P=[sd*math.cos(6.2832*i/n)+UP*math.sin(6.2832*i/n) for i in range(n)]
        for e in(-1,1):
            for i in range(n):k.beam(c+ax*e*T_*.36+P[i]*R_*.9,c+ax*e*T_*.36+P[(i+1)%n]*R_*.9,1.1,.45+.12*(i%2),5,'Hull',w=ax,ch=.06)
            for i in range(0,n//2,2):q=c+ax*e*(T_*.36-.35-.06*i);k.beam(q-P[i]*R_*.83,q+P[i]*R_*.83,.6,.3,6,'Wood',w=ax,ch=.05)
        for i in range(n):k.box(c+P[i]*R_*.9,ax,P[i],T_*.96,1.7,.3,(5,6,7)[i%3],'Hull',ch=.05)
        k.beam(c-ax*(T_*.5+.9),c+ax*(T_*.5+.9),1.2,1.2,IRON,'Metal',ch=.2)
def stuff():
    for b in named('Boat'):
        if b.get('Label'):skiff('StrandedBoat',b,5,9)
        else:
            skiff('BoatYard',b,0,0,False);W,X,Z_,w,h,d=frame(b);k=ks('BoatYard')
            for z in(-d*.26,d*.26):
                k.box(W(0,-.5,z),X,UP,w*.62,.9,1.1,5,'Wood',ch=.1)
                for s in(-1,1):k.beam(W(s*w*.36,-1.7,z),W(s*w*.44,1.5,z),.7,.7,6,'Wood')
    for b in named('Crates'):crates(None,b)
    for b in named('Awning'):table_awning(ks('Shed'+area(V(b['Position']))),b)
    for b in named('LogPile'):logpile(ks('Yard'),b)
    for b in named('Chest'):strongbox('TownVault',b,(PLAN['Places']['TownVault']['Position'][0],PLAN['Places']['TownVault']['Position'][2]))
def stairways():   # tangga batu tua menempel dinding danau: anak tangga aus, retak dua, bibirnya sebagian hilang
    WALL=named('StairWall');r_=random.Random(17)
    for b in WALL:
        W,X,Z_,w,h,d=frame(b);k=ks('Stair'+area(V(b['Position'])));tp=tops(b);S_=[]
        for a,c,L in((0,-1,w),(1,0,d),(0,1,w),(-1,0,d)):   # sisi yang seluruhnya tertutup batu lain tidak digambar
            hid=0
            for t in(-.45,-.2,0,.2,.45):q=W(a*(w/2+.7)+(t*w if c else 0),0,c*(d/2+.7)+(t*d if a else 0));hid+=any(o is not b and o['Name'] in('StairWall','Terrace') and tops(o)>=tp-.2 and within(o,q.x,q.z,0) for o in BL)
            S_.append(0 if hid==5 else 1)
        lid=not any(o['Name']=='Stair' and within(o,*(lambda q:(q.x,q.z))(W(0,0,0)),0) and abs(o['Position'][1]-tp)<.3 for o in BL)
        skin4(k,W,X,Z_,w-.02,d-.02,1.,h,'Stone',0,'Paving' if lid else None,tuple(S_))
        for i,(a,c,L) in enumerate(((0,-1,w),(1,0,d),(0,1,w),(-1,0,d))):   # lis batu di tepi bordes yang terbuka
            if not S_[i] or not lid:continue
            n=max(1,round(L/3.4))
            for j in range(n):
                t=(j+.5)/n-.5;q=W(a*(w/2-.3)+(t*L if c else 0),h+.06,c*(d/2-.3)+(t*L if a else 0));o_=W(a*(w/2+1.4)+(t*L if c else 0),0,c*(d/2+1.4)+(t*L if a else 0))
                if any(within(o,o_.x,o_.z,.3) and o['Name']=='Stair' for o in BL) or floor(o_.x,o_.z)>tp-1.6:continue
                brick(k,q,X if c else Z_,Z_ if c else X,(L/n/2-.05,.30+.07*(j%2),.62),'Rock')
            if h>9 and i%2==0 and r_.random()<.6:ivy(k,W(a*w/2+(r_.uniform(-.25,.25)*w if c else 0),h-.6,c*d/2+(r_.uniform(-.25,.25)*d if a else 0)),X*a+Z_*c,X if c else Z_,r_.uniform(4,6.5),r_.uniform(5,10))
    for b in named('Stair'):
        W,X,Z_,w,h,d=frame(b);k=ks('Stair'+area(V(b['Position'])));n=max(6,round(h/.85));y0=b['Position'][1]
        for e in(-1,1):   # badan segitiga di bawah anak tangga
            P=[W(e*(w/2-.03),-.11,-d/2),W(e*(w/2-.03),-.11,d/2),W(e*(w/2-.03),h-.2,d/2)];k.face('Stone',P,[(-d/32,(y0-.11)/16),(d/32,(y0-.11)/16),(d/32,(y0+h)/16)],X*e)
        for i in range(n):
            z=((i+.5)/n-.5)*d;y=h*(i+.62)/n+(.14 if i==0 else 0);sd=w/2+(.12 if i%2 else .25);m=r_.uniform(-.24,.24)*w;gap=.05
            for x0,x1 in((-sd,m-gap),(m+gap,sd)):
                o=r_.uniform(-.09,.07);f=r_.uniform(-.05,.16);brick(k,W((x0+x1)/2,y-.55+o,z-f),X,Z_,((x1-x0)/2,.55,d/n/2+.22),('Paving','Paving','Stone','Paving','Paving','Stone','Rock')[r_.randrange(7)],False)
        for e in(-1,1):   # bibir batu di sisi yang terbuka
            m=round(d/3.2)
            for i in range(m):
                z=((i+.5)/m-.5)*d;q=W(e*(w/2+1.3),0,z);y=h*(i+.5)/m
                if floor(q.x,q.z)>y0+y-2.2 or r_.random()<.2:continue
                p=W(e*(w/2-.03),y+.42,z);A=(Z_*d+UP*h).normalized();N=A.cross(X).normalized();N=N if N.y>0 else -N;k.box(p,A,N,d/m*1.05,.9+.12*(i%2),.9,3,'Rock',ch=.12)
def lifts():   # derek katrol, papan angkut bersling, batu pemberat
    for b in named('LiftPost'):W,X,Z_,w,h,d=frame(b);k=ks('Lift'+side(b));k.beam(W(0,-.4,0),W(0,h,0),1.7,1.7,5,'Wood',ch=.16);brick(k,W(0,.7,0),X,Z_,(1.35,.6,1.35),'Rock');k.beam(W(0,h-5.5,-.6),W(0,h-.2,-6.8),1.0,.9,6,'Wood',ch=.1)
    for b in named('LiftFrame'):
        W,X,Z_,w,h,d=frame(b);k=ks('Lift'+side(b));A,B=(W(-w/2,h/2,0),W(w/2,h/2,0)) if w>d else (W(0,h/2,-d/2),W(0,h/2,d/2));k.beam(A,B,1.6,1.5,5,'Wood',ch=.16)
        if w>d:
            for x in(0,8.2 if within(b,*(lambda q:(q.x,q.z))(W(7.5,0,0)),1) else 0):   # roda katrol di atas tali papan & tali pemberat
                c=W(x,h/2-.2,0)
                if x>w/2-.4:k.beam(W(w/2-1,h/2,0),W(x+1,h/2,0),1.2,1.1,5,'Wood',ch=.1)
                wheel_disc(k,c-Z_*1.35,Z_,1.35,.5,'Hull');iron(k,[c-Z_*1.7,c+Z_*.9],[.22,.22],6)
    for b in named('LiftCar'):
        W,X,Z_,w,h,d=frame(b);n=side(b);k=ks('LiftCar'+n);planking(k,W,X,Z_,w,d,h+.0,.45,1.6,False)
        for z in(-d/2+.7,0,d/2-.7):k.box(W(0,h-.85,z),X,UP,w-.3,.8,.9,5,'Wood',ch=.1)
        for x in(-w/2+.35,w/2-.35):k.box(W(x,h-.80,0),Z_,UP,d-.1,.7,.6,6,'Wood',ch=.08)
        T_=W(0,h+6.5,0)
        for a in(-1,1):
            for c in(-1,1):p=W(a*(w/2-.45),h-.1,c*(d/2-.45));iron(k,[p-UP*.3,p+UP*.7],[.2,.2],6);k.beam(p+UP*.5,T_-UP*.3,.26,.26,4,'Canvas',ch=.0) if 0 else k.beam(p+UP*.5,T_-UP*.3,.24,.24,7,'Wood',ch=.02)
        hoop(k,T_,X,.55,.2)
        k=ks('Lift'+n);   # rel kayu di dinding & tuas pemanggil
        for x in(-5.7,5.7):k.beam(W(x,h+1.5,d/2+.36),W(x,h-25.2,d/2+.36),.7,.5,5,'Wood',ch=.06)
        for q in('Top','Bottom'):p=V(PLAN['Places'][n+'Lift'+q]['Position']);k.beam(p-UP*.4,p+UP*2.6,.7,.7,5,'Wood',ch=.08);wheel_disc(k,p+UP*2.5+X*.35,X,.95,.35,'Hull');iron(k,[p+UP*2.5-X*.5,p+UP*2.5+X*1.1],[.2,.2],6)
    for b in named('LiftWeight'):
        W,X,Z_,w,h,d=frame(b);k=ks('LiftWeight'+side(b));k.box(W(0,h/2,0),X,UP,w,h-.4,d,3,'Stone',ch=.35);[k.box(W(0,y,0),X,UP,w+.2,.55,d+.2,IRON,'Metal',ch=.06) for y in(h*.28,h*.74)];hoop(k,W(0,h+.05,0),Z_,.5,.2)
def culverts():   # mulut terowongan pembuangan: lengkung batu, lubang gelap, jeruji besi
    for b in named('Culvert'):
        W,X,Z_,w,h,d=frame(b);x_=b['Position'][0];g=1 if x_>0 else -1;g=g if abs(x_)>100 else -g;k=ks('Culvert'+side(b));N=X*g;o=W(0,0,0)+N*(w/2);R_=d/2-1.5;H=h-R_-1.2;n=9
        skin4(k,W,X,Z_,w,d,-.6,h,'StoneDark',0,'Paving')
        P=[o+N*.13+Z_*-R_,o+N*.13+Z_*R_]+[o+N*.13+UP*(H+R_*math.sin(math.pi*i/8))+Z_*R_*math.cos(math.pi*i/8) for i in range(9)]
        k.face('Metal',P,[k.uv('Metal',.02*i,.5,IRON) for i in range(len(P))],N)
        for i in range(n):a=math.pi*(i+.5)/n;q=Z_*math.cos(a)+UP*math.sin(a);k.box(o+N*.3+UP*H+q*(R_+.55),q,N,1.3,1.35,.9,3,'Rock',ch=.08)
        for s in(-1,1):brick(k,o+N*.3+Z_*s*(R_+.55)+UP*(H/2-.2),Z_,N,(.62,H/2+.2,.5),'Rock')
        for i in range(-2,3):z=i*R_/2.6;k.beam(o+N*.42+Z_*z-UP*.2,o+N*.42+Z_*z+UP*(H+math.sqrt(max(.1,R_*R_-z*z))+.1),.3,.3,IRON,'Metal')
        k.beam(o+N*.62+Z_*-R_+UP*H,o+N*.62+Z_*R_+UP*H,.3,.35,IRON,'Metal')
def camp():
    p=PLAN['Places'].get('Merchant',{}).get('Position');campfire(p[0]+7,p[2]+3)
def lakebed():   # batu bulat & tiang lapuk di dasar danau dan tepi sungai kering; semuanya <= 0,9 stud
    r=random.Random(8);k=ks('Pebbles');n=0
    for b in named('Runoff'):
        W,X,Z_,w,h,d=frame(b)
        for _ in range(7):s=r.choice((-1,1));x,z=s*(w/2+r.uniform(.3,3)),r.uniform(-d/2,d/2);p=W(x,0,z);u=r.uniform(.6,1.5);cobble(k,V((p.x,floor(p.x,p.z)+.05,p.z)),u,u*.55,r,r.choice(('Rock','RockDark')))
    k=ks('Kelp');P=[v['Position'] for g in('Enemy','Container','Tool','Places') for v in PLAN[g].values()];hard=[b for b in BL if b['Name'] in('HouseWall','ClockTower','Canal','Pillar','Crates','Ramp','Flank','Boat','Chest','Switch','Stair','StairWall','LiftWeight') or b['Name']=='Terrace' and tops(b)>16]
    while n<120:
        x,z=r.uniform(-140,140),r.uniform(-120,120);y=floor(x,z)
        if not 1<y<16 or any(within(b,x,z,1) for b in hard) or any(within(b,x,z,.6) for b in PADS):continue
        if n<34 and any(math.hypot(x-p[0],z-p[2])<4 for p in P):continue
        n+=1
        if n%4==0:u=r.uniform(.7,1.7);cobble(k,V((x,y+.02,z)),u,u*.5,r,r.choice(('Rock','StoneDark','StoneDark')))
        else:
            for _ in range(r.choice((1,2,3))):kelp(k,V((x+r.uniform(-1.6,1.6),y,z+r.uniform(-1.6,1.6))),r.uniform(1.2,3.4))
def cliffvines():
    global VINES;T_=[]
    for t in sorted({round(tops(b),2) for b in BL if massy(b) and b.get('Tone')=='Grass'}):
        if not T_ or t-T_[-1]>.7:T_.append(t)
    VINES=tuple((t,.42 if t>30 else .3) for t in T_);vines()
def water():   # hanya pratinjau
    if MODE not in('shot','around') or os.environ.get('DRY'):return
    m=bpy.data.materials.new('air');m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'];q.inputs['Base Color'].default_value=(.05,.22,.25,1);q.inputs['Alpha'].default_value=.6;q.inputs['Roughness'].default_value=.15
    for b in named('Lake'):
        x,y,z=b['Position'];w,h,d=b['Size'];bpy.ops.mesh.primitive_plane_add(size=1,location=(x,-z,y+h));o=bpy.context.object;o.name='Air';o.scale=(w,d,1);o.data.materials.append(m)
FINISH+=[timed(f) for f in(ground,houses,towers,floodgates,canals,stairways,lifts,culverts,clock,mill,stuff,camp,lakebed,cliffs,cliffvines,lawns,water,lampout)]
SOLO=('Floodgate','Sluice','WheelFlood','WheelSluice','LiftCar','LiftWeight','TownVault','StrandedBoat');SOLO=tuple(s+q for s in SOLO[:6] for q in('West','East'))+SOLO[6:]
