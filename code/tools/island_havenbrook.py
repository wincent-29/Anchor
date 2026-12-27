# Denah awal Havenbrook (DS2_Havenbrook, pulau 2 cerita Distress Signal). Dari code/: python tools/island_havenbrook.py --write
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
# Bentuk (vault Content_Lists/Distress_Signal): balai desa di bukit tengah (Y 12,5), dikelilingi tembok dalam lalu tembok luar. Tiga pantai
# pendaratan Raiders berjarak 120 derajat (utara = Beacon, tenggara, barat daya), masing-masing menghadap satu gerbang luar. Gerbang
# dalam bergeser 60 derajat dari gerbang luar, jadi penyerang harus memutar di antara dua tembok. Tiga bukit luar di sela pantai.
import math, sys; sys.path.insert(0,'tools')
from island_big import Big, turn, on, seg
W,Z=740,636; HILL,HALL=6,12.5
Big.skip=('ShedRoof','GateFrame','GateOuter','GateInner','Awning','Flag')
Big.nostand=('WallOuter','WallInner','WallTower','HouseWall','TownHall','Peak','Boulder','TreeTrunk','Post','Crates','LogPile','Watchtower')
I=Big(W,Z,((.022,3,.5),(.026,5,2.0),(.016,7,.9)),41); R=I.r; T=I.terrace
I.beach(); I.groups['Places']={'Arrival':dict(Position=(I.pol(33,.9)[0],0,I.pol(33,.9)[1]))}
OUT,INN=(200,154),(116,92)                       # setengah sumbu tembok luar & dalam
LAND=(0,122,238); INGATE=(60,180,300)            # arah pantai pendaratan = gerbang luar; arah gerbang dalam
ell=lambda e,az: (e[0]*math.sin(math.radians(az)),-e[1]*math.cos(math.radians(az)))
facing=lambda e,az: math.degrees(math.atan2(-e[0]*math.cos(math.radians(az)),-e[1]*math.sin(math.radians(az))))   # Yaw: sumbu X balok menyusuri tembok
def tangent(e,az): (x1,z1),(x2,z2)=ell(e,az-.5),ell(e,az+.5); return -math.degrees(math.atan2(z2-z1,x2-x1))
# --- bukit balai desa
H1=T(0,2,120,92,HILL,4,'Town Hill'); H2=T(0,4,78,60,HALL,-3)
for b,s,o,w,y in ((H1,'-z',-6,20,0),(H1,'+z',8,20,0),(H1,'+x',4,18,0),(H1,'-x',-6,18,0),(H2,'-z',8,18,HILL),(H2,'+x',-4,16,HILL),(H2,'-x',5,16,HILL)): I.ramp(b,s,o,w,y)
# --- tiga bukit luar di sela pantai pendaratan: tempat melihat medan, ladang, penggilingan
G=dict(NE=T(250,-114,96,70,4.2,24,'Orchard Rise'),S=T(8,232,128,58,4.0,-4,'Mill Hill'),NW=T(-250,-110,94,72,4.3,-22,'Farm Rise'))
U=dict(NE=T(254,-116,52,40,7.8,20),S=T(4,233,64,36,7.6,-7),NW=T(-254,-112,50,42,7.9,-17))
for n,b in G.items():
    for s,o,w in (('-z',-14,18),('+z',12,18),('-x',4,16),('+x',-4,16)): I.ramp(b,s,o,w,0)
for n,b in U.items(): I.ramp(b,'-z',-6,13,G[n]['Position'][1]+G[n]['Size'][1]); I.ramp(b,'+z',6,13,G[n]['Position'][1]+G[n]['Size'][1])
I.patch(); RAMPS=[b for b in I.blocks if b['Name']=='Ramp']; STUCK=[f for b in RAMPS for f in [I.flank(b,ledge=False)] if f]
# --- lantai: rumput di luar, jalan tanah, tanah lapang di tiap pantai pendaratan
BEACH=[I.pol(a,.70) for a in LAND]; LANDING=[I.pol(a,.84) for a in LAND]
near_wall=lambda x,z: any(abs(math.hypot(x/e[0],z/e[1])-1)*min(e)<4 for e in (OUT,INN))
I.meadow(lambda x,z: min(math.dist((x,z),p) for p in LANDING)>62)
# --- tembok: ruas lurus antar menara kecil; gerbang = daun pintu tembus (kodenya belum ada) di antara dua menara
GATES={}
def ring(e,gates,name,gate,h,tone,n):
    per=360/n; edge=[]; half=lambda az: math.degrees(12.5/math.hypot(*(b-a for a,b in zip(ell(e,az-.5),ell(e,az+.5)))))*math.pi/180   # setengah lebar gerbang dalam derajat
    for i,g in enumerate(gates):
        x,z=ell(e,g); yaw=tangent(e,g); y=I.height(x,z); k=half(g); GATES[name[4:]+str(i+1)]=(x,z,yaw)
        I.add(gate,(17,12.5,3),(x,y-.5,z),None,yaw,'HullDark',('Outer Gate ' if e is OUT else 'Inner Gate ')+'ABC'[i]); I.add('GateFrame',(26,3,6),(x,y+13,z),None,yaw,'Trunk')
        nxt=gates[(i+1)%len(gates)]+(360 if i==len(gates)-1 else 0); a,b=g+k,nxt-half(nxt%360); m=max(1,round((b-a)/per))
        pts=[a+(b-a)*j/m for j in range(m+1)]
        for j,p in enumerate(pts):
            px,pz=ell(e,p); edge.append((px,pz)); end=j in (0,m); w=9 if end else 7.5
            I.stand('WallTower',px,pz,w,w,h+(6 if end else 2.6)+.3*(j%2),tangent(e,p),'RockDark',sink=2)
        for j,(p,q) in enumerate(zip(pts,pts[1:])):
            (x1,z1),(x2,z2)=ell(e,p),ell(e,q); L=math.dist((x1,z1),(x2,z2))-4.5; I.stand(name,(x1+x2)/2,(z1+z2)/2,L,4.6,h+(0,.7,-.5)[j%3],-math.degrees(math.atan2(z2-z1,x2-x1)),tone,sink=2)
ring(OUT,LAND,'WallOuter','GateOuter',14,'Rock',30); ring(INN,INGATE,'WallInner','GateInner',16,'RockLight',21)
WALLS=[b for b in I.blocks if b['Name'] in ('WallOuter','WallInner','WallTower')]
# --- balai desa = landmark: aula + menara lonceng, terlihat dari semua arah laut
hx,hz=on(H2,0,8); I.add('TownHall',(42,19,24),(hx,HALL-.5,hz),None,-3,'Canvas','Town Hall'); I.roof(hx,hz,-3,42,28,HALL+18.5,10)
bx,bz=on(H2,0,-6)
for w,h,b,t in ((14,52,HALL-.5,'Rock'),(18,2.4,HALL+51.5,'RockDark')): I.add('TownHall',(w,h,w),(bx,b,bz),None,-3,t)
for u in (-6,6):
    for v in (-6,6): X,Y=turn(bx,bz,-3,u,v); I.add('Post',(1.8,9,1.8),(X,HALL+53.9,Y),None,-3,'Trunk')
I.roof(bx,bz,-3,18,20,HALL+62.5,9)
# --- rumah: deret di antara dua tembok (di sela gerbang) dan di kaki bukit; jalan lingkar tetap lebar
HOUSES=[]
MID=((OUT[0]+INN[0])/2,(OUT[1]+INN[1])/2)
def homes(e,azs,out,w,d,h):
    for i,a in enumerate(azs):
        x,z=ell(e,a); n=math.hypot(x,z); x+=x/n*out; z+=z/n*out; yaw=tangent(e,a); q=(0,3,-2,4)[i%4]
        if any(I.inside(x,z,b,max(w,d)/2+1) for b in WALLS+RAMPS): print('rumah dilewati',round(a)); continue
        I.house(x,z,yaw+q,w+q*.5,d,h+(i%3)*.8,5+(i%2),('Canvas','Hull','Canvas','HullDark')[i%4],'Barn' if i==7 and e is MID else None); HOUSES.append((x,z))
homes(MID,(15,27,39,81,95,107,137,149,161,199,211,223,253,267,281,319,331,343),12,23,16,10)
homes((97,74),(28,92,148,212,268,332),0,18,12,9)
WELL=[ell(MID,g) for g in INGATE]
for i,(x,z) in enumerate(WELL):
    I.stand('Crates',x+(15,17,-15)[i],z+(12,-7,12)[i],6,6,8.6,20*i)
# --- pantai pendaratan: Beacon di pantai utara, dermaga nelayan di dua lainnya, barang jarahan & rintangan di pinggir
BX,BZ=0,-246; b=I.height(BX,BZ); I.pad(BX,BZ,28,28,b+.9,8,'RockLight'); I.pad(BX,BZ,18,18,b+1.8,8,'Rock',None)
DOCK=[]
for i in (1,2):
    x,z=I.pol(LAND[i],.95); n=math.hypot(x,z); ux,uz=x/n,z/n; yaw=math.degrees(math.atan2(ux,uz)); I.add('Dock',(13,3,74),(x+ux*18,-2.35,z+uz*18),None,yaw,'Hull'); DOCK.append((x,z))
    for q in (-6,18,42,52):
        for e in (-1,1): X,Y=turn(x+ux*q,z+uz*q,yaw,e*7.2,0); I.add('Post',(1.6,14,1.6),(X,-11,Y),None,yaw,'Trunk')
SPOTS_L=[]
for i,a in enumerate(LAND):
    x,z=I.pol(a,.85); n=math.hypot(x,z); ux,uz=-x/n,-z/n; yaw=math.degrees(math.atan2(-ux,-uz)); SPOTS_L.append((x,z,yaw))
    for lx,lz,nme,s in ((-40,8,'Crates',(7,7,8.6)),(41,4,'Crates',(7,6,8.6)),(-44,-24,'LogPile',(7,16,8.4)),(46,-22,'LogPile',(7,15,8.4))):
        X,Y=turn(x,z,yaw,lx,lz); I.stand(nme,X,Y,*s[:2],s[2],yaw+lx,'Trunk')
    # perahu pendarat terdampar: tempat bala bantuan muncul
    for lx in (-27,27):
        X,Y=turn(*I.pol(a,.93),yaw,lx,0); h=I.height(X,Y); I.add('Boat',(8,1,20),(X,h-.4,Y),None,yaw+lx*.4,'HullDark','Landing Boat' if lx>0 else None)
# --- isi bukit luar
x,z=on(U['S'],8,2); I.stand('Watchtower',x,z,15,15,24,-7,'Canvas','Windmill'); I.roof(x,z,-7,17,19,7.6+24,9); FAN=turn(x,z,-7,0,9.5); I.add('Flag',(34,3,.8),(FAN[0],28,FAN[1]),None,-7,'Hull'); I.add('Flag',(3,34,.8),(FAN[0],12.6,FAN[1]-.9),None,-7,'Hull')
for n,lx,lz in (('NW',-12,-6),('NE',12,-4)): x,z=on(U[n],lx,lz); I.house(x,z,U[n]['Yaw'],20,15,10,5,'Hull')
for n,q in (('NW',1),('NE',-1)):
    for j in (-1,0,1): x,z=on(G[n],q*34,j*17); I.stand('Pad',x,z,20,8,.5,G[n]['Yaw'],'Path',sink=.4)
# --- jalan
road=lambda pts,w=12: I.trail(pts,w)
LOOP=[I.pol(a,.80+.015*math.sin(math.radians(a*3))) for a in range(0,361,12)]; road(LOOP)
for i,a in enumerate(LAND): road([I.pol(a,.86),ell((OUT[0]+12,OUT[1]+12),a)],14); road([ell((OUT[0]-10,OUT[1]-10),a),ell(MID,a)],14)
road([ell((MID[0]-6,MID[1]-6),a) for a in range(4,365,12)],14)
for a in INGATE: road([ell((MID[0]-8,MID[1]-8),a),ell((INN[0]-8,INN[1]-8),a)],14)
for a in (33,92,150,208,268,330): road([I.pol(a,.9),I.pol(a,.82)])
# --- batu berkelompok di sela pantai pendaratan & bukit: pelindung dari tembakan kapal
for a,f,cols in ((27,.80,((0,0,16,14,20),(12,5,12,11,14))),(94,.80,((0,0,17,15,22),(-6,14,12,12,15))),(150,.83,((0,0,15,14,18),(13,-4,12,11,13))),(209,.83,((0,0,16,13,19),(-12,6,12,11,14))),(266,.80,((0,0,17,14,21),(5,-14,12,12,15))),(334,.80,((0,0,15,14,20),(-12,5,11,11,14)))):
    x,z=I.pol(a,f)
    for i,(u,v,w,d,h) in enumerate(cols): I.rock(x+u,z+v,w,d,h,(a*7+i*37)%50-25,('RockLight','Rock')[i],'Peak')
# --- titik isi
one=lambda x,z: dict(Position=I.at((x,z))[0]); fit=lambda q,r=4: I.at(*(I.snap(x,z,r) for x,z in q))
PL={'Beacon':one(BX,BZ),'Arrival':one(*I.pol(33,.9)),'Chief':one(*on(H2,17,-19)),'Merchant':dict(Position=fit([on(H1,-48,-34)])[0])}
for k,(e,az) in {'OuterA':(OUT,LAND[0]),'OuterB':(OUT,LAND[1]),'OuterC':(OUT,LAND[2]),'InnerA':(INN,INGATE[0]),'InnerB':(INN,INGATE[1]),'InnerC':(INN,INGATE[2])}.items(): PL[k]=one(*ell((e[0]+9,e[1]+9),az))   # tempat Raiders memukul gerbang
for i,(lx,lz) in enumerate(((-24,8),(24,8),(-13,-10))): PL['Hall'+'ABC'[i]]=one(*on(H2,lx,lz))
I.groups['Places']=PL
E=[]
for i,(x,z,yaw) in enumerate(SPOTS_L): E+=[turn(x,z,yaw,lx,lz) for lx,lz in (((0,-22),(-14,-14),(14,-14),(-22,-28),(22,-28),(-9,-34),(9,-34)) if i==0 else ((0,-6),(-13,0),(13,0),(-20,-16),(20,-16),(0,-22)))]   # E01 kapten di pantai Beacon, 02-07 pengawalnya; E08-13 tenggara; E14-19 barat daya
I.points('Enemy','E',fit(E)); I.points('Landing','L',fit([turn(*I.pol(a,.885),yaw,lx,0) for a,(_,_,yaw) in zip(LAND,SPOTS_L) for lx in (-15,15)]))
I.points('Tool','T',fit([on(U['NE'],-10,10),on(U['S'],-20,2),on(U['NW'],12,10),on(G['NE'],-36,20),on(G['NW'],36,22),on(G['S'],50,8),ell(MID,20),ell(MID,140),ell(MID,220),ell(MID,348),on(H1,48,30),on(H1,-48,28)],3))
C=[on(b,q*b['Size'][0]*.36,v*b['Size'][2]*.32) for b in G.values() for q,v in ((-1,-1),(1,-1),(1,1),(-1,1))]+[ell(MID,a) for a in (33,88,155,205,274,325,143,217)]+[I.pol(a,.76) for a in (32,88,156,204,272,328)]+[on(H1,-48,8),on(H1,48,-20)]
I.points('Container','C',fit(C,3)); I.points('Mark','M',fit([I.pol(a,.86) for a in (38,80,158,202,280,322)]))
# --- pohon: di luar tembok & sedikit di dalam; tanah lapang pendaratan & jalur ke gerbang tetap kosong
SPOT=[(v['Position'][0],v['Position'][2]) for g in I.groups.values() for v in g.values()]
LANES=[(I.pol(a,1.3),ell(INN,a),44) for a in LAND]
def clear(x,z,c):
    r=math.hypot(x/OUT[0],z/OUT[1])
    if near_wall(x,z) or abs(r-1)*150<13+c*.5 or math.hypot(x/INN[0],z/INN[1])<1.12: return False
    if r<1 and R.random()<.8: return False
    return not any(seg((x,z),a,b)<w+c*.5 for a,b,w in LANES)
I.forest(dict(AO_PalmTall=(2.0,24,6.5)),(('AO_PalmTall',16,(1.6,2.2)),('AO_PalmTall',54,(.9,1.5))),SPOT,RAMPS,('HouseWall','Post','Peak','Crates','LogPile','Watchtower','WallOuter','WallInner','WallTower','ShedRoof','Boat'),clear,(.1,.8))
# --- dua wujud desa (user 2026-12-27): isi Plan ini = yang tetap ada (tembok, badan rumah, jalan). Atap, tambalan, & puing ada di
# HavenbrookRuinPlan (saat datang & bertempur) dan HavenbrookRebuiltPlan (sesudah Beacon menyala). Semuanya hiasan tanpa tabrakan
# (World/IslandDress), jadi pertukarannya tidak pernah menjebak pemain atau mengubah jalur musuh.
RUIN,NEW=[],[]; Q=__import__('random').Random(7)
def put(L,name,size,pos,yaw=0,tone='Hull',shape=None,pitch=None):
    b=dict(Name=name,Size=tuple(round(v,1) for v in size),Position=(round(pos[0],1),round(pos[1],2),round(pos[2],1)),Yaw=round(yaw%360,1),Tone=tone)
    if shape: b['Shape']=shape
    if pitch: b['Pitch']=pitch
    L.append(b)
def strip(L,r,u,w,lift,tone):                       # pita selebar w di atap r, bergeser u dari tengahnya, naik `lift`
    x,z=on(r,u,0); put(L,'DressRoof',(w,r['Size'][1],r['Size'][2]),(x,r['Position'][1]+lift,z),r.get('Yaw',0),tone,'Ramp')
def rubble(x,z,yaw,n,spread):
    for i in range(n):
        X,Z=turn(x,z,yaw,Q.uniform(-spread,spread),Q.uniform(-1.5,3)); s=Q.uniform(1.6,3.6); put(RUIN,'Rubble',(s*1.6,s*.5,s),(X,I.height(X,Z)-.25,Z),Q.uniform(0,180),('RockDark','Canvas','HullDark')[i%3],None,Q.choice((-14,-8,9,15)))
def scar(b,k):                                      # bekas ledakan di sisi luar balok tembok; versi baru = papan tambalan di tempat yang sama
    x,z=b['Position'][0],b['Position'][2]; w,h,d=b['Size']; yaw=b.get('Yaw',0); s=max((-1,1),key=lambda q:math.hypot(*turn(x,z,yaw,0,q*3))); u=Q.uniform(-.25,.25)*w; y=b['Position'][1]+h*Q.uniform(.42,.68); m=min(w*.4,Q.uniform(5,8))
    X,Z=turn(x,z,yaw,u,s*(d/2)); put(RUIN,'Scar',(m,m*.7,.5),(X,y-m*.35,Z),yaw,'Char'); X2,Z2=turn(x,z,yaw,u+m*.4,s*(d/2+.05)); put(RUIN,'Scar',(m*.5,m*.45,.6),(X2,y+m*.12,Z2),yaw,'Char')
    X,Z=turn(x,z,yaw,u,s*(d/2+.2))
    for i in range(3): put(NEW,'Patch',(m*1.25,m*.26,.7+.1*i),(X,y-m*.42+i*m*.3,Z),yaw,('Hull','HullDark','Trunk')[(i+k)%3])
    if k%2: put(NEW,'Patch',(1.1,m*1.15,.5),(*turn(x,z,yaw,u-m*.45,s*(d/2+.75))[:1],y-m*.55,turn(x,z,yaw,u-m*.45,s*(d/2+.75))[1]),yaw,'HullDark')
    if s*0==0 and k%3==0: rubble(*turn(x,z,yaw,u,s*(d/2+2.5)),yaw,2,4)
B=I.blocks; HOME=[(b,B[i+1],B[i+2]) for i,b in enumerate(B[:-2]) if b['Name']=='HouseWall' or b.get('Label')=='Town Hall']
top=[b for b in B if b['Name']=='ShedRoof' and b['Position'][1]>HALL+60]
for i,(h,r1,r2) in enumerate(HOME):
    w,hh,d=h['Size']; x,_,z=h['Position']; y=h['Position'][1]+hh; yaw=h.get('Yaw',0); big=h['Name']=='TownHall'
    # rusak: isi rumah terlihat gelap dari lubang atap, balok atap telanjang, sisa genting
    put(RUIN,'Scar',(w-1.6,.3,d-1.6),(x,y,z),yaw,'Char')
    rise=r1['Size'][1]
    for u in (-.38,-.1,.2,.42): X,Z=turn(x,z,yaw,u*w,0); put(RUIN,'Beam',(.9,.9,d-1),(X,y+.3+.05*(i%3),Z),yaw,'Char' if i%3==1 else 'Trunk')
    k=1 if big else i%4
    if k==0: strip(RUIN,r1,-w*.05,w*.9,0,'CanvasDark'); strip(RUIN,r2,w*.3,w*.36,0,'CanvasDark')
    elif k==1: strip(RUIN,r1,-w*.27,w*.46,0,'CanvasDark'); strip(RUIN,r2,w*.24,w*.5,0,'CanvasDark'); strip(RUIN,r2,-w*.38,w*.18,-.6,'Char')
    elif k==2: strip(RUIN,r1,w*.36,w*.26,-.3,'Char')
    else: strip(RUIN,r1,w*.2,w*.6,0,'Char'); strip(RUIN,r2,-w*.2,w*.6,0,'CanvasDark')
    put(RUIN,'Beam',(w*(.95 if k!=2 else .5),.9,.9),(*turn(x,z,yaw,-w*.02 if k!=2 else w*.22,0)[:1],y+rise-.8,turn(x,z,yaw,-w*.02 if k!=2 else w*.22,0)[1]),yaw,'Trunk')
    for s in (-1,1): 
        if (i+s)%3: X,Z=turn(x,z,yaw,s*w*.22,s*(d/2)); put(RUIN,'Scar',(w*.24,hh*.45,.5),(X,h['Position'][1]+hh*.5,Z),yaw,'Char')
    rubble(*turn(x,z,yaw,0,d/2+1.5),yaw,2+i%2,w*.4)
    # dibangun lagi: atap utuh lagi, tetapi tambalannya jelas
    strip(NEW,r1,0,w+3,0,'CanvasDark'); strip(NEW,r2,0,w+3,0,'CanvasDark'); strip(NEW,(r1,r2)[i%2],(-.24,.18,.3)[i%3]*w,w*(.2,.28,.16)[i%3],.28,('Hull','Canvas','Trunk')[i%3])
    if i%2: strip(NEW,(r2,r1)[i%2],-.3*w,w*.14,.24,'HullDark')
    if (i%3)!=1:
        X,Z=turn(x,z,yaw,(-1)**i*w*.22,(-1)**i*(d/2+.2))
        for q in range(3): put(NEW,'Patch',(w*.3,hh*.13,.6+.1*q),(X,h['Position'][1]+hh*(.42+.15*q),Z),yaw,('Hull','Trunk')[q%2])
for r in top: strip(NEW,r,0,r['Size'][0],0,'CanvasDark')
strip(NEW,top[0],-4,5,.28,'Hull'); strip(RUIN,top[0],6,6,-.4,'Char')
drop=[id(r) for h in HOME for r in h[1:]]+[id(r) for r in top]; I.blocks=[b for b in I.blocks if id(b) not in drop]; I.bins=None
for i,b in enumerate(b for b in I.blocks if b['Name'] in ('WallOuter','WallInner')):
    if i%5 in (0,2,3): scar(b,i)
# gerobak terguling, perancah menara lonceng, lapak, jemuran, & kain di antara rumah
for i,a in enumerate((20,100,172,226,290,336)):
    x,z=ell(MID,a); x*=1.0; y=I.height(x,z); put(RUIN,'Cart',(5,3.4,9),(x+4,y-.4,z+4),a*3,'HullDark',None,24 if i%2 else -20); put(RUIN,'Cart',(.8,4,4),(x+8,y-.2,z+5),a*3+20,'Trunk')
for s in (-1,1):
    X,Z=turn(bx,bz,-3,s*9.2,-3)
    for v in (-5,5): P=turn(X,Z,-3,0,v); put(NEW,'Scaffold',(.9,40,.9),(P[0],HALL,P[1]),-3,'Trunk')
    for q in range(1,5): put(NEW,'Scaffold',(2.6,.6,12),(X,HALL+q*9.2,Z),-3,'Hull')
for i,a in enumerate((52,128,176,246,304,352)):
    x,z=ell(MID,a); y=I.height(x,z); yw=tangent(MID,a); n=math.hypot(x,z); x-=x/n*7; z-=z/n*7; y=I.height(x,z)
    put(NEW,'Stall',(9,3.2,3.6),(x,y-.2,z),yw,'Hull')
    for u in (-4.2,4.2): P=turn(x,z,yw,u,0); put(NEW,'Stall',(.7,9,.7),(P[0],y-.2,P[1]),yw,'Trunk')
    put(NEW,'Stall',(10.5,1.8,6),(x,y+8.4,z),yw,('Canvas','CanvasDark')[i%2],'Ramp')
VILL={}
for i,(job,p) in enumerate((('Carpenter',ell(MID,46)),('Trader',ell(MID,124)),('Sweeper',on(H1,20,-34)),('Lookout',on(H2,28,-18)),('Mason',ell(MID,186)),('Weaver',ell(MID,250)),('Cook',ell(MID,308)),('Carpenter',on(H1,-46,20)),('Farmer',ell(MID,350)),('Fisher',ell(MID,166)))):
    x,z=I.snap(*p,2); VILL[f'V{i+1:02d}']=dict(Position=I.at((x,z))[0],Yaw=round(math.degrees(math.atan2(x,z))+20*(i%3))%360,Label=job)
I.tidy()
def under():
    I.memo=None
    for i,t in enumerate(I.trees): I.cluster(t[1],t[2],7,2+i%2,('AO_TropicalBush','PlantFern') if i%2 else ('PlantFern','AO_TropicalBush'))
    for _ in range(80): x,z=I.pol(R.uniform(0,360),math.sqrt(R.uniform(.05,.74))); I.cluster(x,z,9,2)
    I.shrub(); HARD=[b for b in I.blocks if b['Name'] in ('Crates','HouseWall','LogPile','WallOuter','WallInner','WallTower','Boat')]
    I.decor[:]=[d for d in I.decor if d['Name'].startswith('AO_Palm') or not any(I.inside(d['Position'][0],d['Position'][2],b,1.2) for b in HARD)]
def report():
    bad=[]
    for i,(x,z,_) in enumerate(SPOTS_L):
        x,z=(x+LANDING[i][0])/2,(z+LANDING[i][1])/2; n=math.hypot(x,z); x-=x/n*26; z-=z/n*26; y=I.height(x,z); r=next((r-1 for r in range(3,60) if any(abs(I.height(x+math.cos(q/24*math.pi)*r,z+math.sin(q/24*math.pi)*r)-y)>1.7 for q in range(48))),60); print('pantai',i+1,'kosong sampai jari-jari',r)
        if r<24: bad.append(f'pantai {i+1}: arena hanya jari-jari {r}')
    walk=I.walk_from(*ell(MID,0)); c=lambda p:walk.get((round(p[0]/2),round(p[2]/2)),1e9)/16
    for g,v in I.groups.items():
        far=[k for k,q in v.items() if c(q['Position'])>200]
        if far: bad.append(f'tidak tersambung jalan: {g} {far}')
    P=PL; way=lambda a,b: I.walk_from(P[a]['Position'][0],P[a]['Position'][2]).get((round(P[b]['Position'][0]/2),round(P[b]['Position'][2]/2)),1e9)/16
    print('detik jalan: pantai utara -> gerbang luar A',round(way('OuterA','Beacon')),'| gerbang luar A -> gerbang dalam A',round(way('OuterA','InnerA')),'| gerbang dalam A -> balai',round(way('InnerA','HallB')))
    # tembok benar-benar rapat: gerbang ditutup, dari luar tidak boleh sampai ke dalam
    Big.skip=tuple(s for s in Big.skip if not s.startswith('GateO') and not s.startswith('GateI')); I.bins=None; I.raster(); shut=I.walk_from(*I.pol(33,.88),2,7.4); Big.skip+=('GateOuter','GateInner'); I.bins=None; I.raster()
    leak=[a for a in range(0,360,3) if (round(ell(MID,a)[0]/2),round(ell(MID,a)[1]/2)) in shut]; print('bocor saat gerbang tertutup:',leak or 'tidak')
    if leak: bad.append(f'tembok luar bisa dilewati ({len(leak)} titik)')
    return bad
if __name__=='__main__':
    print('hiasan: rusak',len(RUIN),'dibangun lagi',len(NEW))
    I.far=60; I.see=4; under(); I.raster()
    bad=[b for b in I.check() if not b.endswith((', 4 stud persegi',', 8 stud persegi'))]+report(); print('TEMUAN',len(bad)); print('\n'.join(bad[:40])); print('samping tanjakan tidak muat',len(STUCK))
    # di laut (bukan lantai): tempat kapal Raiders bersandar, dua per pantai, & arah kapal sekutu datang
    B={}
    for i,a in enumerate(LAND):
        for j,d in enumerate((-15,15)): x,z=I.pol(a+d,1.0); n=math.hypot(x,z); B[f'R{i*2+j+1:02d}']=dict(Position=(round(x+x/n*58,1),-4,round(z+z/n*58,1)),Yaw=round((90-a-d)%360))
    I.groups['Berth']=B
    if '--write' in sys.argv and (not bad or '--force' in sys.argv): I.write('Havenbrook'); import design_plan; design_plan.write('HavenbrookRuin',dict(Blocks=RUIN)); design_plan.write('HavenbrookRebuilt',dict(Blocks=NEW,Villagers=VILL))
