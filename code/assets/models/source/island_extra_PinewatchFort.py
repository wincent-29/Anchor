# Bentuk khas Pinewatch Fort (tema Hutan Pinus): benteng batu abu kebiruan yang diduduki Skeleton: tembok bergerigi runtuh, empat menara meriam, menara utama,
# dua gerbang jeruji, tiga baterai, barak, makam batu polos. Dijalankan oleh island_model.py. Kit: town_kit.py. Tanpa tekstur baru.
# Kontrak mesh yang digerakkan script: BeaconGateNorth/South (turun = tertutup), BatteryGun1-9 (1-3 barat, 4-6 timur, 7-9 selatan), TowerGun1-4, AlarmBell.
CELL=(112,96);HOLLOW=NOPATH=True
def tex_(n,g):MATS[n]=mat(g,0);MATS[n].name=n
for n_,g_ in(('Metal','ShipTrim'),('Canvas','Cloth'),('Hull','ShipWood'),('Soil','Sand'),('Signal','Cloth'),('Stone','FortStone'),('StoneDark','FortStone'),('Paving','FortPaving'),('Plaster','Plaster'),('Roof','RoofTile'),('Black','ShipTrim')):tex_(n_,g_)
EXTRA_SCALE.update(Soil=12.,Stone=16.,StoneDark=16.,Paving=16.,Plaster=11.,Roof=11.,Hull=30.)
TINT=dict(Rock=(.66,.79,1.),RockDark=(.52,.63,.82),Grass=(.86,.80,.98),Sand=(.90,.92,.94),Bark=(.86,.80,.74),Wood=(.66,.64,.62),Hull=(.62,.60,.58),Canvas=(.76,.84,.98),Soil=(.66,.60,.52),Signal=(1.,.80,.30),Stone=(.68,.82,1.),StoneDark=(.50,.62,.80),Paving=(.74,.86,1.),Plaster=(.8,.8,.8),Roof=(.30,.74,1.),Black=(.30,.33,.38))
THEMES[ID]=dict(Rock='Rock',tint=dict(TINT,RockDark=tuple(q**2.2 for q in TINT['RockDark'])))
DECOR_LIBS['PineForest']=[f'Pine{n}_Pine{g}' for n in('Tall','Twin','Young','Berry','Grass','Log') for g in('Bark','Leaf')]
RIM=99.;CLIFF_FROM=13.7;CLIFF_BUDGET=int(os.environ.get('BUDGET','26000'));CLIFF_VOXEL=1.;CLIFF_SEED=23;VINES=()
exec(open(f'{AV[1]}/town_kit.py',encoding='utf8').read())
MINE=('RuinWall','Watchtower','Post','ShedRoof','HouseWall','Cannon','Pillar','Portcullis','GateFrame','Crates','LogPile','Flag','BellFrame','GraveMarker')
HIDDEN_EXTRA|=set(MINE)
for n_ in MINE:SPECIAL[n_]=lambda k,b:None
CLEAR=('RuinWall','HouseWall','Watchtower','Pillar','Ramp','Post','Crates','Cannon','GraveMarker')
borrow('SailorsRest','flag','scribble','grave');SLABS=([(-1,0),(-1,.70),(-.74,.91),(-.24,1),(.3,.98),(.78,.87),(1,.64),(1,0)],[(-1,0),(-.96,.97),(-.52,1),(.5,.87),(.96,.70),(1,0)],[(-1,0),(-.92,.55),(-.64,.91),(-.1,1),(.42,.92),(.84,.62),(1,0)],[(-1,0),(-.97,.94),(-.78,1),(.48,.98),(.97,.73),(1,0)]);NG=[0]
SIDES=lambda X,Z_:((-Z_,X),(X,Z_),(Z_,X),(-X,Z_))
yard=lambda p:V((0,0,10))-V((p.x,0,p.z))
def walls():
    for b in named('Watchtower'):W,X,Z_,w,h,d=frame(b);claim([(W(0,0,0),X,Z_,w/2-(.6 if h==8 else 0),d/2-(.6 if h==8 else 0))])
    for b in named('Pillar'):W,X,Z_,w,h,d=frame(b);claim([(W(0,0,0),X,Z_,w/2,d/2),(W(0,0,0),X,Z_,w/2+.35,d/2+.35)])
    for i,b in enumerate(named('RuinWall')):
        w,h,d=b['Size'];stub=min(w,d)>=7.5
        k,at,A,N,s=rampart(b)
        if stub:   # penutup sudut: menara kecil bersudut batu
            W,X,Z_,w,h,d=frame(b);quoins(k,W,X,Z_,w+.2,d+.2,2.4,h-1.6,3.0);merlons(k,W,'z' if w>=d else 'x',min(w,d)-4.5,h,(max(w,d)/2-1.0),X=X,Z_=Z_)
        elif h>16 and i%2==0 and max(w,d)>24:   # lentera biru penjaga di sisi dalam
            D=min(w,d);p=at(0,8.6,-s*(D/2+1.7));k.beam(p+UP*1.6+N*s*1.7,p+UP*1.6-N*s*.3,.42,.42,IRON,'Metal');bluelamp(k,p)
def corbels(k,o,N,A,half,y,n,out=1.0,h=1.6):   # batu penyangga berjajar di bawah lantai atas
    for i in range(n):brick(k,o+N*(half+out*.5)+A*((i-(n-1)/2)*(half*2-1.4)/(n-1))+UP*y,A,N,(.62,h/2,out*.5+.1),'Rock',True)
def towers():
    for b in named('Watchtower'):
        W,X,Z_,w,h,d=frame(b);o=W(0,0,0);keep=w>21 and h!=2.4;big=h>10
        k=ks('Keep' if keep else 'Tower'+area(V(b['Position'])))
        if h==8:   # alas menara meriam: batu miring
            skin4(k,W,X,Z_,w-1.2,d-1.2,-.6,h,'StoneDark',.7,'Paving');quoins(k,W,X,Z_,w-.7,d-.7,1.2,h-.2,2.4);continue
        if h==2.4:   # lantai papan terbuka + pagar rendah
            planking(k,W,X,Z_,w,d,h,.6,1.7,False);[k.beam(W(e*(w/2-.5),h-1.4,-d/2+.2),W(e*(w/2-.5),h-1.4,d/2-.2),1.1,1.5,5,'Wood') for e in(-1,0,1)]
            for e in(-1,1):k.beam(W(-w/2+.2,h-1.3,e*(d/2-.35)),W(w/2-.2,h-1.3,e*(d/2-.35)),.9,1.3,6,'Wood')
            for e in(-1,1):
                k.beam(W(e*(w/2-1.7),h+2.9,-d/2+1.6),W(e*(w/2-1.7),h+2.9,d/2-1.6),.6,.6,6,'Wood');k.beam(W(e*(w/2-1.7),h+1.5,-d/2+1.6),W(e*(w/2-1.7),h+1.5,d/2-1.6),.5,.5,5,'Wood')
            k.beam(W(-w/2+1.6,h+2.9,d/2-1.7),W(w/2-1.6,h+2.9,d/2-1.7),.6,.6,6,'Wood');shot_pile(k,W(4.6,h+.05,2.5),X,Z_);p=W(0,h+7.6,2);k.beam(p+UP*1.6,p+UP*3.2,.42,.42,IRON,'Metal');bluelamp(k,p);continue
        if h==3.4:   # mahkota menara utama
            skin4(k,W,X,Z_,w,d,0,h,'Stone',0,'Paving');quad(k,'StoneDark',[W(a*w/2,0,c*d/2) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))],-UP);ring_course(k,W,X,Z_,w,d,h-.5,1.,.5)
            for ax in('x','z'):[merlons(k,W,ax,w-9.5,h,s*(w/2-1.1),2.0,3.0,5.2,.9,X=X,Z_=Z_) for s in(-1,1)]
            continue
        if keep:   # menara utama dua tingkat
            low=w>30;skin4(k,W,X,Z_,w,d,-.4 if low else -1,h,'Stone',0,'Paving' if low else None)
            if low:skin4(k,W,X,Z_,w+1.2,d+1.2,-.6,5.0,'StoneDark',.9);ring_course(k,W,X,Z_,w+.4,d+.4,5.1,.8,.55);ring_course(k,W,X,Z_,w,d,h-.6,1.2,.6)
            quoins(k,W,X,Z_,w,d,5.6 if low else .3,h-1.4,3.1)
            for j,(N,A) in enumerate(SIDES(X,Z_)):
                if low:
                    for u in(-9.5,9.5):slit(k,o+N*(w/2+.02)+A*u+UP*15,N,A,5.4,1.3)
                    for u in(-1,1):cloth(k,o+N*(w/2+.95)+A*u*5.4*(1 if j%2 else 0)+UP*(h-3.2),A,N,5.6,15.5,2.4) if j%2 or u<0 else None
                    for q in(-1,1):brick(k,o+N*(w/2+.5)+A*q*14.2+UP*(h*.5-1.6),A,N,(1.35,h*.5-1.9,.62),'StoneDark')
                else:
                    corbels(k,o,N,A,w/2,h-1.5,7,2.6,2.2);window(k,o+N*(w/2+.02)+UP*11,N,A,4.2,6.2,False,True);[slit(k,o+N*(w/2+.02)+A*u+UP*11,N,A,5,1.2) for u in(-8,8)]
            if low:
                v=V((BEACON.x,0,BEACON.z))-V((o.x,0,o.z));N,A=max(SIDES(X,Z_),key=lambda q:q[0].dot(v));c=o+N*(w/2+1.25)+UP*.9;door(k,c,N,A,6.4,10.5,True)
                for s in(-1,1):p=c+A*s*6.4+N*1.2+UP*8;k.beam(p+UP*1.6-N*2,p+UP*1.6+N*.3,.42,.42,IRON,'Metal');bluelamp(k,p)
            continue
        skin4(k,W,X,Z_,w,d,-.4,h,'Stone');quoins(k,W,X,Z_,w,d,7.4,h-2.6,3.0);ring_course(k,W,X,Z_,w,d,h*.56,.8,.42)   # badan menara meriam
        for j,(N,A) in enumerate(SIDES(X,Z_)):
            corbels(k,o,N,A,w/2,h-1.0,5,2.2,1.7);slit(k,o+N*(w/2+.02)+UP*(h*.40+1),N,A,4.8,1.2);slit(k,o+N*(w/2+.02)+UP*(h*.76),N,A,4.4,1.2)
            if j%2==0:cloth(k,o+N*(w/2+.5)+A*3.9+UP*(h*.56-1),A,N,3.6,8.5,1.8)
        N,A=max(SIDES(X,Z_),key=lambda q:q[0].dot(yard(o)));door(k,o+N*(19-1.2)/2+N*.55+UP*.5,N,A,4.4,6.6,True)
    for b in named('Post'):
        W,X,Z_,w,h,d=frame(b)
        if w>4:   # menara sudut mahkota
            k=ks('Keep');skin4(k,W,X,Z_,w,d,-3.6,h,'Stone',0,'Paving');quad(k,'StoneDark',[W(a*w/2,-3.6,c*d/2) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))],-UP);ring_course(k,W,X,Z_,w,d,h-.4,.9,.45)
            for a in(-1,1):[brick(k,W(a*1.7,h+1.0,c*1.7),X,Z_,(.85,.95,.85),'Stone') for c in(-1,1)]
        elif h>20:k=ks('Keep');k.beam(W(0,0,0),W(0,h,0),1.2,1.2,5,'Wood',ch=.25);k.lathe(tuple(W(0,h+.4,0)),[(0,-.8),(.8,-.3),(.8,.3),(0,.9)],8,IRON)
    for b in named('Flag'):   # panji polos kumal yang robek
        W,X,Z_,w,h,d=frame(b);k=ks('Keep');n=7;f=lambda x,y:W(-w/2+w*x,h*y+.35*math.sin(x*5)*x-h*.10*x,.62*math.sin(x*7.5)*(.3+x));r=k.r;T_=[r.uniform(0,.2)*(i/n)+(.12 if i%3==2 else 0) for i in range(n+1)]
        for i in range(n):
            a,c=i/n,(i+1)/n
            if i==n-1:F=[f(a,T_[i]),f(1,.42),f(1,1),f(a,1)];flat(k,F,CREAM,Z_);continue
            flat(k,[f(a,T_[i]),f(c,T_[i+1]),f(c,1),f(a,1)],CREAM,Z_)
        for y in(.06,.94):k.beam(W(-w/2-1.2,h*y,0),W(-w/2+.2,h*y,0),.24,.24,6,'Wood')
def gates():
    for b in named('Pillar'):
        W,X,Z_,w,h,d=frame(b);k=ks('GateHouse'+('North' if b['Position'][2]<20 else 'South'));skin4(k,W,X,Z_,w,d,-.4,h,'Stone');skin4(k,W,X,Z_,w+.7,d+.7,-.6,3,'StoneDark',.3);quoins(k,W,X,Z_,w,d,3,h-1.2,2.7);ring_course(k,W,X,Z_,w,d,h-.7,.9,.45)
        N=-Z_ if b['Position'][2]<20 else Z_;p=W(0,9.6,0)+N*(d/2+1.5);k.beam(p+UP*1.6-N*1.7,p+UP*1.6+N*.3,.42,.42,IRON,'Metal');bluelamp(k,p)
    for b in named('GateFrame'):   # rumah derek di atas gerbang: menyembunyikan jeruji yang terangkat
        W,X,Z_,w,h,d=frame(b);n='North' if b['Position'][2]<20 else 'South';k=ks('GateHouse'+n);H=11.4
        for e in(-1,1):k.box(W(0,h/2-.1,e*(d/2-.75)),X,UP,w+.6,h-.4,1.4,5,'Wood',ch=.2)
        for e in(-1,1):skin4(k,lambda x,y,z:W(x,y,z+e*2.35),X,Z_,25,1.7,h-.6,H,'Stone');skin4(k,lambda x,y,z:W(x+e*11.6,y,z),X,Z_,1.9,3.0,h-.6,H,'Stone')
        k.box(W(0,H+.3,0),X,Z_,26.6,8.0,.8,2,'Hull',ch=.1);ring_course(k,W,X,Z_,25,6.4,H-.5,.9,.5)
        for e in(-1,1):merlons(k,W,'x',26,H+.7,e*2.9,1.6,2.2,4.6,.9,X=X,Z_=Z_);[slit(k,W(u,H*.62,e*3.24),Z_*e,X,3.4,1.0) for u in(-7,7)];cloth(k,W(0,H-1.4,e*4.0),X,Z_*e,7,7.2,1.8)
    for b in named('Portcullis'):   # jeruji penuh, terangkat; script menurunkannya 12,4 stud
        W,X,Z_,w,h,d=frame(b);k=ks('BeaconGate'+('North' if b['Position'][2]<20 else 'South'));H=12.6;n=9
        for i in range(n):
            x=(i-(n-1)/2)*(w-1.2)/(n-1);k.box(W(x,H/2+.5,0),UP,X,H-1,.72,.72,IRON,'Metal',ch=.08);k.beam(W(x,1.05,0),W(x,-.1,0),.5,.5,IRON,'Metal',ch=.14)
        for i,y in enumerate((1.7,4.4,7.1,9.8,12.3)):k.box(W(0,y,.3*(-1)**i),X,UP,w-.3,.7,.6,IRON,'Metal',ch=.08)
def guns():
    n=m=0
    for b in named('Cannon'):
        if b['Size'][1]<4:n+=1;gun(f'TowerGun{n}',b,True)
        else:
            m+=1;gun(f'BatteryGun{m}',b);W,X,Z_,w,h,d=frame(b);k=ks('Battery'+area(V(b['Position'])));shot_pile(k,W(4.2,.12,3.4),X,Z_);shot_pile(k,W(-4.3,.12,4.6),X,Z_)
    for b in PADS:
        if b['Tone']!='Trunk':continue
        W,X,Z_,w,h,d=frame(b);k=ks('Battery'+area(V(b['Position'])));planking(k,W,X,Z_,w,d,h+.02,.4,1.8,False);[k.box(W(e*(w/2-.3),h-.12,0),Z_,UP,d+.3,.8,.8,5,'Wood',ch=.1) for e in(-1,1)]
def houses():
    i=0
    for b,q in pair_roofs():
        t=b['Tone'];stone=t in('Rock','RockDark');x,z=b['Position'][0],b['Position'][2];i+=1;y=yard(V(b['Position']));far=abs(x)>225 or z>190
        f=(x+y.x,z+y.z) if not far else (x*.5,z*.5)
        k=house(b,q,'Stone' if stone else 'Hull','tile',f,lit=False if i%2 else None,stoneframe=stone,chimney=b.get('Label') in('Cookhouse','Officers Hall','Barracks'),shut=t!='RockDark',frame_=not stone,moss=0)
        if b.get('Label')=='Prison':   # jendela berjeruji
            W,X,Z_,w,h,d=frame(b)
            for N,A in SIDES(X,Z_):
                L=w if A is X else d;m=max(1,round(L/8.5));D=(d if A is X else w)/2
                for j in range(m):[k.box(W(0,0,0)+N*(D+.62)+A*((j-(m-1)/2)*L/m+e)+UP*(2.7+(h-2.7)*.52),UP,A,3.9,.26,.26,IRON,'Metal',ch=.03) for e in(-1,0,1)] if D*0==0 and not(m//2==j and N.dot(yard(V(b['Position'])))>max(N2.dot(yard(V(b['Position']))) for N2,_ in SIDES(X,Z_))-.01) else None
    sheds(lambda q,i:'shingle' if q[5]>30 else 'cloth')
def stuff():
    for b in named('Crates'):crates(None,b)
    for b in named('LogPile'):logpile(ks('Yard'),b)
    for b in named('BellFrame'):bell(None,b)
    for b in named('GraveMarker'):grave(None,b)
    for p,dx,dz in((PLAN['Places']['Merchant']['Position'],7,3),(PLAN['Places']['WreckBeach']['Position'],-34,18)):campfire(p[0]+dx,p[2]+dz)
FINISH+=[timed(f) for f in(ground,houses,walls,towers,gates,guns,stuff,cliffs,lawns,lampout)]
SOLO=('BeaconGate','BatteryGun','TowerGun','AlarmBell')
