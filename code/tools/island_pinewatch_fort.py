# Denah awal Pinewatch Fort (T3_PinewatchFort). Dari code/: python tools/island_pinewatch_fort.py --write
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
# Bentuk (vault World_and_Enemies 2 "Pinewatch Fort"): benteng bertingkat di tengah hutan pinus. Lereng luar (0 -> 4) -> halaman
# benteng bertembok (10) -> dua tingkat dalam (15) -> halaman Beacon (24, dua gerbang jeruji). Tiga baterai meriam (14) menonjol ke
# barat, timur, selatan; empat menara meriam di sudut tembok; pantai utara lapang = tempat kapal terakhir kandas & duel Bone Warden.
import math, sys; sys.path.insert(0,'tools')
from island_big import Big, turn, on, seg
from island_kit import SCALES
W,Z=740,636; YARD,TIER,COURT,BAT=10,15,24,14
Big.skip=('ShedRoof','GateFrame','Portcullis','Awning','Flag')
Big.nostand=('RuinWall','HouseWall','Watchtower','Peak','Boulder','TreeTrunk','Post','Crates','LogPile','Pillar','Cannon','BellFrame','GraveMarker')
I=Big(W,Z,((.03,3,.9),(.028,5,2.2),(.018,7,.4)),23); R=I.r
I.beach(); I.groups['Places']={'Arrival':dict(Position=(I.pol(48,.9)[0],0,I.pol(48,.9)[1]))}
# --- halaman benteng: empat petak miring yang saling menindih, jadi garis temboknya tidak persegi
MAIN=I.terrace(0,-24,236,162,YARD,4,'Parade Ground'); WEST=I.terrace(-146,14,118,146,YARD+.3,-9,'West Ward')
EAST=I.terrace(140,-6,122,138,YARD-.25,10,'East Ward'); SOUTH=I.terrace(18,112,196,104,YARD+.15,-5,'South Ward')
# --- tingkat dalam & halaman Beacon
BARR=I.terrace(-86,28,64,92,TIER,-6,'Barracks Row'); ARMS=I.terrace(88,38,58,74,TIER-.4,8,'Armory Row')
KEEP=I.terrace(0,24,104,88,COURT,3,'Beacon Court')
# --- tembok luar: (petak, sisi, awal, akhir) di sepanjang sisi; celah = gerbang & bagian yang runtuh
TH=6; WALLS=[]
def wall(b,side,u0,u1,h=17,tone='Rock'):
    n=max(1,round((u1-u0)/34)); L=(u1-u0)/n; hx,hz=b['Size'][0]/2,b['Size'][2]/2; top=b['Position'][1]+b['Size'][1]
    for i in range(n):
        u=u0+L*(i+.5); lx,lz,w,d={'-z':(u,-hz+TH/2-.1,L,TH),'+z':(u,hz-TH/2+.1,L,TH),'-x':(-hx+TH/2-.1,u,TH,L),'+x':(hx-TH/2+.1,u,TH,L)}[side]
        x,z=on(b,lx,lz); k=(0,1.3,-.9,.5,2.1)[(i+len(WALLS))%5]; WALLS.append(I.add('RuinWall',(w,h+k+1,d),(x,top-1,z),None,b['Yaw'] if 'Yaw' in b else 0,tone if i%3 else 'RockLight'))
wall(MAIN,'-z',-112,-24); wall(MAIN,'-z',12,84)
wall(WEST,'-x',-70,-16); wall(WEST,'-x',20,70); wall(WEST,'-z',-56,-18); wall(WEST,'+z',-56,-4)
wall(EAST,'+x',-66,-8); wall(EAST,'+x',28,66); wall(EAST,'-z',14,58); wall(EAST,'+z',2,58)
wall(SOUTH,'+z',-94,-58); wall(SOUTH,'+z',22,94); wall(SOUTH,'-x',4,48); wall(SOUTH,'+x',10,50)
# --- baterai meriam: bastion di luar tembok, dekat laut
BW=I.terrace(-250,0,84,104,BAT,-5,'West Battery'); BE=I.terrace(252,20,86,98,BAT+.3,8,'East Battery'); BS=I.terrace(-30,211,118,68,BAT-.3,-3,'South Battery')
LINK=[I.terrace(-206,12,40,58,YARD+.55,-7),I.terrace(206,14,36,56,YARD+.1,9),I.terrace(-26,170,54,34,YARD+.6,-4)]   # leher ke halaman benteng
inward=I.inward
inward(BW,'+x',(-200,10),26,YARD+.55); inward(BE,'-x',(200,14),26,YARD+.1); inward(BS,'-z',(-26,170),30,YARD+.6)
# --- lereng luar: teras rendah tak seragam (Y ±4), kaki semua tanjakan
T=I.terrace; G=dict(
 N=T(4,-134,120,54,4,5,'Gatehouse Slope'),NW=T(-148,-108,92,74,4.35,-14,'Old Palisade'),NE=T(140,-118,104,68,3.8,12,'Pine Shoulder'),
 E1=T(254,-62,80,58,4.2,-10,'Woodcutters'),E2=T(228,104,86,66,3.9,16,'Quarry'),SE=T(120,186,96,56,4.3,-12,'Mess Tents'),
 SW=T(-146,148,104,78,3.9,15,'Graveyard'),W1=T(-262,-82,76,52,4.15,14,'Wreckers'),W2=T(-262,92,70,60,4.45,-12,'Fishing Camp'))
for x,z,w,d,top,y in ((126,-78,42,26,3.45,10),(-134,-68,30,30,3.6,-9),(179,-88,30,26,3.3,10),(-26,-106,16,16,3.6,4),(217,-48,56,84,3.75,-3),(-128,95,34,24,3.5,-6)): T(x,z,w,d,top,y)   # sela sempit antara tembok & lereng
inward(MAIN,'-z',(-6,-140),32,4)                                   # gerbang utama, menghadap pantai kapal kandas
inward(MAIN,'-z',(98,-120),20,3.8); inward(WEST,'-z',(-150,-110),22,4.35); inward(WEST,'+z',(-150,120),24,3.9)
inward(EAST,'-z',(150,-110),20,3.8); inward(SOUTH,'+x',(140,100),22,3.9); inward(SOUTH,'-x',(-110,96),20,3.9)
inward(BW,'-z',(-262,-60),20,4.15); inward(BW,'+z',(-262,60),20,4.45); inward(BE,'-z',(254,-40),20,4.2); inward(BE,'+z',(240,80),20,3.9)
inward(BS,'-x',(-110,205),20,0); inward(BS,'+x',(60,205),20,0)
FACE=dict(N='-z',NW='-z',NE='-z',E1='+x',E2='+x',SE='+z',SW='+z',W1='-x',W2='-x')
for n,b in G.items():
    for s_,o in ((FACE[n],R.uniform(-.25,.25)),('+x' if FACE[n][1]=='z' else '+z',.1),('-x' if FACE[n][1]=='z' else '-z',-.1)):
        I.ramp(b,s_,o*b['Size'][0 if s_[1]=='z' else 2],18,0)
# --- tanjakan dalam; dua gerbang jeruji ke halaman Beacon (sayapnya tinggi supaya tidak bisa dilompati)
inward(BARR,'-z',(-84,-30),22,YARD); inward(BARR,'+z',(-84,90),20,YARD+.15); inward(ARMS,'-z',(92,-10),22,YARD-.25); inward(ARMS,'+z',(90,90),18,YARD+.15)
GATES=[]
for side,p,bot in (('-z',(-14,-60),YARD),('+z',(10,100),YARD+.15)):
    r=inward(KEEP,side,p,20,bot); q=-1 if side=='-z' else 1; GATES.append(r); yaw=KEEP['Yaw']; g=on(r,0,r['Size'][2]/2+3); top=COURT
    for e in (-1,1):
        X,Y=turn(*g,yaw,e*13,0); I.add('Pillar',(6,17,6.4),(X,top-1,Y),None,yaw,'RockLight'); X,Y=turn(*g,yaw,e*22,0); I.add('RuinWall',(12.4,12,5),(X,top-1,Y),None,yaw,'Rock')
    X,Y=turn(*g,yaw,0,0); I.add('Portcullis',(20,3.4,2),(X,top+12.4,Y),None,yaw,'Metal','Beacon Gate'); I.add('GateFrame',(32,3,7),(X,top+16,Y),None,yaw,'Trunk')
RAMPS=[b for b in I.blocks if b['Name']=='Ramp']; INNER=GATES
I.patch()
STUCK=[f for b in RAMPS if b not in INNER for f in [I.flank(b,ledge=False)] if f]
# --- empat menara meriam: badan batu, lantai papan terbuka, meriam menghadap laut
TOWERS=[]
def tower(x,z,yaw,h,name):
    b=I.height(x,z); I.add('Watchtower',(19,8,19),(x,b-1,z),None,yaw,'RockDark'); I.add('Watchtower',(15,h,15),(x,b,z),None,yaw,'Rock'); I.add('Watchtower',(20,2.4,20),(x,b+h,z),None,yaw,'HullDark',name)
    for u in (-8,8):
        for v in (-8,8): X,Y=turn(x,z,yaw,u,v); I.add('Post',(1.8,10.5,1.8),(X,b+h+2,Y),None,yaw,'Trunk')
    I.roof(x,z,yaw,21,24,b+h+12.3,7); X,Y=turn(x,z,yaw,0,-6); I.add('Cannon',(3.4,3.6,10),(X,b+h+2.4,Y),None,yaw,'Metal'); TOWERS.append((x,z,yaw))
tower(*on(WEST,-44,-58),40,38,'Northwest Tower'); tower(*on(EAST,46,-54),-42,42,'Northeast Tower'); tower(*on(EAST,46,54),-128,36,'Southeast Tower'); tower(*on(SOUTH,-82,36),146,40,'Southwest Tower')
# --- baterai: tiga meriam menghadap laut, tumpukan peluru, gubuk mesiu, bibir rendah
CAN=[]
def battery(b,out,n):
    hx,hz=b['Size'][0]/2,b['Size'][2]/2
    for u in (-28,0,28):
        lx,lz,a={'-x':(-hx+9,u,90),'+x':(hx-9,u,-90),'+z':(u,hz-9,180)}[out]; x,z=on(b,lx,lz); y=I.height(x,z)
        I.add('Pad',(11,y+.5,13),(x,0,z),None,b['Yaw']+a,'Trunk'); I.add('Cannon',(3.6,5.4,10),(x,y+.4,z),None,b['Yaw']+a,'Metal',n if u==0 else None); CAN.append(on(b,*( (lx+(14 if out=='-x' else -14),lz) if out[1]=='x' else (lx,lz-14))))
    for u in (-14,14):
        lx,lz,w,d={'-x':(-hx+2.4,u,5,15),'+x':(hx-2.4,u,5,15),'+z':(u,hz-2.4,15,5)}[out]; x,z=on(b,lx,lz); y=I.height(x,z); I.add('RuinWall',(w,10.5,d),(x,y-1,z),None,b['Yaw'],'Rock')
        lx,lz={'-x':(-hx+8.5,u),'+x':(hx-8.5,u),'+z':(u,hz-8.5)}[out]; x,z=on(b,lx,lz); I.stand('Crates',x,z,5,5,8,b['Yaw'])
    e=(hz if out[1]=='x' else hx)
    for q in (-1,1):
        k=(q*(28+e)/2+q*3); L=e-34; lx,lz,w,d={'-x':(-hx+2.4,k,5,L),'+x':(hx-2.4,k,5,L),'+z':(k,hz-2.4,L,5)}[out]; x,z=on(b,lx,lz); y=I.height(x,z); I.add('RuinWall',(w,12.5,d),(x,y-1,z),None,b['Yaw'],'RockLight')
battery(BW,'-x','West Battery Guns'); battery(BE,'+x','East Battery Guns'); battery(BS,'+z','South Battery Guns')
for b,lx,lz in ((BW,26,-34),(BE,-26,34),(BS,-44,-18)): x,z=on(b,lx,lz); I.house(x,z,b['Yaw'],18,14,9,5,'HullDark')
# sudut di balik menara & ujung tembok: ditutup batu, kalau tidak jadi tempat aman dari musuh
for x,z,w,d,y in ((-107,-99,13,9,4),(-197,-50,10,10,-9),(56,167,10,9,-5),(113,167,10,10,-5),(182,-85,10,10,10),(197,-43,9,10,10),(212,42,20,9,9),(302,60,8,15,8)):
    h=I.height(x,z); h=h if h<20 else min(I.height(x+u,z+v) for u in (-9,0,9) for v in (-9,0,9))   # bertumpu di tanah, bukan di atas tembok
    I.add('RuinWall',(w,16,d),(x,h-3,z),None,y,'RockLight')
# --- halaman Beacon: menara utama = landmark, Beacon di sebelahnya
kx,kz=on(KEEP,30,18)
for w,h,b,t in ((34,30,COURT-1,'Rock'),(28,26,COURT+28,'RockLight'),(34,3.4,COURT+53,'RockDark')): I.add('Watchtower',(w,h,w),(kx,b,kz),None,3,t,'Keep' if w==28 else None)
for u in (-14,14):
    for v in (-14,14): X,Y=turn(kx,kz,3,u,v); I.add('Post',(5,6,5),(X,COURT+56,Y),None,3,'Rock')
I.add('Post',(1.6,26,1.6),(kx,COURT+56,kz),None,3,'Trunk'); X,Y=turn(kx,kz,3,7.5,0); I.add('Flag',(14,8,.5),(X,COURT+72,Y),None,3,'Canvas')
BX,BZ=on(KEEP,-18,-4); bt=COURT; I.pad(BX,BZ,26,26,bt+.95,12,'RockLight'); I.pad(BX,BZ,18,18,bt+1.85,12,'Rock')
# --- jalan & lantai batu
I.pad(*on(KEEP,-12,0),76,80,COURT+.42,3,'Rock')
def lane(x,z,w,d,yaw=0,tone='Path',lift=.35): h=I.height(x,z); return I.add('Pad',(w,round(lift+.5,2),d),(x,h-.5,z),None,yaw,tone)
lane(-8,-68,110,54,4,'Rock'); lane(44,108,84,50,-5,'Rock'); lane(-6,-98,22,14,4,lift=.55); lane(146,-8,20,84,10); lane(-156,20,18,88,-9); lane(-26,140,18,40,-4)
# --- bangunan: barak, gudang senjata, gudang mesiu, dapur, penjara
for b,lx,lz,y,w,d,h,r,t,l in ((BARR,-16,-24,90,30,19,10,6,'Hull','Barracks'),(BARR,-16,20,90,30,19,10,6,'Hull',None),(ARMS,14,-14,90,26,18,10,6,'HullDark','Armory'),(ARMS,14,20,90,22,18,10,6,'Rock',None),
    (WEST,-34,-10,90,30,20,11,6,'Rock','Powder Store'),(EAST,34,26,0,28,20,11,6,'Hull','Cookhouse'),(SOUTH,-50,8,0,32,20,11,6,'RockDark','Prison'),(SOUTH,76,-22,90,26,18,10,6,'Hull',None),(MAIN,92,-30,90,28,18,10,6,'Hull',None),(MAIN,-88,-40,90,30,19,11,6,'Hull','Officers Hall')):
    x,z=on(b,lx,lz); I.house(x,z,b['Yaw']+y,w,d,h,r,t,l)
for x,z,y in (on(WEST,30,40)+(10,),on(EAST,-14,-40)+(40,),on(SOUTH,20,30)+(15,),on(MAIN,40,-60)+(25,),on(BARR,18,0)+(5,)): I.stand('Crates',x,z,6,6,8,y)
# --- isi lereng luar: tenda, kayu, makam, lapak
for n,lx,lz,y in (('SE',-24,4,8),('SE',4,-8,-12),('SE',30,6,20),('W2',-6,4,5),('NW',22,8,-10)): x,z=on(G[n],lx,lz); I.shed(x,z,G[n]['Yaw']+y,17,14,9,5)
for n,lx,lz,y in (('E1',14,8,12),('E1',22,-10,-10),('W1',-14,4,80),('E2',18,6,40)): x,z=on(G[n],lx,lz); I.stand('LogPile',x,z,7,19,8,G[n]['Yaw']+y)
MER=on(G['SE'],-8,16)
# --- batu tegak di sela lereng
for x,z,cols in ((-206,-84,((0,0,20,17,24),(14,6,14,12,17))),(206,-96,((0,0,18,16,22),(-13,5,13,12,16))),(184,146,((0,0,22,17,25),(14,-7,14,13,18))),(-206,140,((0,0,18,15,21),(12,9,13,12,15))),(62,226,((0,0,17,15,20),)),(-104,190,((0,0,16,14,19),(-11,-5,12,11,14))),
    (74,-150,((0,0,15,13,20),(11,5,12,11,14))),(-84,-160,((0,0,16,14,19),)),(300,84,((0,0,16,14,17),)),(-306,44,((0,0,14,13,16),))):
    for i,(u,v,w,d,h) in enumerate(cols): I.rock(x+u,z+v,w,d,h,(x*7+i*37)%50-25,('RockLight','Rock','RockDark')[i],'Peak')
# --- pantai duel tetap pasir lapang; hutan & jalan di sekelilingnya
DX,DZ=-4,-222; I.meadow(lambda x,z: math.dist((x,z),(DX,DZ))>78)
LOOP=[I.pol(a,.80+.02*math.sin(math.radians(a*3))) for a in range(25,336,15)]; I.trail(LOOP)
for a in (48,92,128,172,212,262,300): I.trail([I.pol(a,.9),I.pol(a,.8)])
I.trail([(-6,-196),(-6,-172)],14)
# --- titik isi
one=lambda x,z: dict(Position=I.at((x,z))[0]); foot=lambda r: on(r,0,-r['Size'][2]/2-6)
I.groups['Places']={'Beacon':one(BX,BZ),'Arrival':one(*I.pol(48,.9)),'Merchant':one(*MER),'WreckBeach':one(DX,DZ),'WestBattery':one(*on(BW,8,0)),'EastBattery':one(*on(BE,-8,0)),'SouthBattery':one(*on(BS,0,-10)),
    'NorthGate':one(*foot(GATES[0])),'SouthGate':one(*foot(GATES[1])),'AlarmBell':one(22,-74)}
E=[(DX,DZ),(DX-16,DZ+14),(DX+16,DZ+14),(DX-24,DZ-6),(DX+24,DZ-6)]                                   # E01 Bone Warden, 02-05 pengawal
for b,s in ((BW,1),(BE,-1)): E+=[on(b,s*u,v) for u,v in ((-14,-14),(-14,14),(2,-26),(4,2),(2,26),(20,-6))]   # E06-11 barat, E12-17 timur
E+=[on(BS,u,v) for u,v in ((-14,2),(14,2),(-28,-6),(0,-10),(28,-6),(44,-14))]                          # E18-23 selatan
E+=[(-8,-70),(-26,-60),(10,-60),(-22,-82),(8,-82),(28,-68)]                                            # E24-29 lapangan utara
E+=[(52,108),(36,98),(68,98),(38,122),(66,122),(52,88)]                                                # E30-35 halaman selatan
fit=lambda q,r=4: I.at(*(I.snap(x,z,r) for x,z in q))
I.points('Enemy','E',fit(E)); I.points('Guard','G',fit((on(SOUTH,-58,34),on(SOUTH,-50,-10))))          # G01 penembak tua di kaki menara barat daya, G02 tawanan di depan penjara
I.points('Tool','T',fit((on(BARR,12,-34),on(ARMS,-14,30),on(WEST,-10,-34),on(EAST,10,-44),on(SOUTH,84,20),on(BW,24,30),on(BE,-26,-30),on(BS,46,10),on(G['NW'],-26,-14),on(G['E2'],-20,-16),on(G['SW'],24,-20),on(G['W1'],20,-10))))
C=[on(BARR,14,28),on(BARR,14,-12),on(ARMS,-14,-22),on(ARMS,-14,4),on(WEST,-6,26),on(WEST,20,-50),on(WEST,-40,44),on(EAST,-20,30),on(EAST,14,4),on(EAST,-34,-20),on(SOUTH,-20,30),on(SOUTH,-76,-14),on(SOUTH,60,34),on(MAIN,-60,-64),on(MAIN,74,-60),on(KEEP,-38,-30),on(KEEP,-36,30),
   on(BW,24,-14),on(BE,-24,10),on(BS,-24,-24)]+[on(b,-b['Size'][0]*.3,b['Size'][2]*.22) for b in G.values()]+[on(b,b['Size'][0]*.28,-b['Size'][2]*.25) for b in G.values()]
I.points('Container','C',fit(C)); I.points('Mark','M',fit([I.pol(a,.87) for a in (28,72,112,150,196,238,284,326)]))
# --- hutan pinus di luar tembok; jalur pandang menara, baterai, dan pantai duel dibiarkan terbuka
SPOT=[(v['Position'][0],v['Position'][2]) for g in I.groups.values() for v in g.values()]
LANES=[((x,z),turn(x,z,y,0,-260),16) for x,z,y in TOWERS]+[((-250,0),(-420,0),44),((252,20),(420,30),44),((-30,211),(-34,360),48),((DX,-140),(DX,-330),50)]
def clear(x,z,c):
    if math.dist((x,z),(44,108))<50 or math.dist((x,z),(-8,-68))<58: return False   # dua halaman bertarung kosong
    if I.height(x,z)>9.4 and R.random()<.93: return False   # di dalam tembok hanya sedikit pohon
    return not any(seg((x,z),a,b)<w+c*.7 for a,b,w in LANES)
KIND=dict(PineTall=(2.4,33,5),PineTwin=(3.0,8.6,6),PineYoung=(1.2,16,4))
I.forest(KIND,(('PineTall',14,(1.6,2.2)),('PineTall',40,(1,1.5)),('PineTwin',22,(1,1.5)),('PineYoung',40,(.8,1.4))),SPOT,RAMPS,('HouseWall','Post','Peak','Boulder','Crates','LogPile','Pillar','RuinWall','Watchtower','Cannon','ShedRoof'),clear,(.16,.82))
for a,s in ((66,1),(118,.9),(205,1),(250,.95),(318,1)): I.plant('PineLog',*I.pol(a,.72),s,a)
# --- di dalam tembok: sedikit pinus dikelilingi tunggul bekas tebangan (keputusan user: tunggul lebih banyak daripada pinus, totalnya di bawah 30)
Q=__import__('random').Random(9); WARDS=((MAIN,2,4),(WEST,2,4),(EAST,2,4),(SOUTH,1,3),(BARR,1,1)); INSIDE=[]; HARD=[b for b in I.blocks if b['Name'] in ('HouseWall','Post','Peak','Boulder','Crates','LogPile','Pillar','RuinWall','Watchtower','Cannon','ShedRoof','Portcullis')]+RAMPS
def ward(b,kind,w,h,c,k,near=None):
    """Satu tanaman di petak `b`: rata, jauh dari bangunan, jalan, titik isi, dan dua halaman bertarung; `near` = dekat pinus ini."""
    top=b['Position'][1]+b['Size'][1]; w,c=w*k,c*k; hx,hz=b['Size'][0]/2-9,b['Size'][2]/2-9
    for _ in range(20000):
        x,z=on(b,Q.uniform(-hx,hx),Q.uniform(-hz,hz)) if near is None else (near[0]+Q.uniform(-24,24),near[1]+Q.uniform(-24,24)); r=w/2+1.6
        if any(abs(I.height(x+r*math.cos(q),z+r*math.sin(q))-top)>.9 for q in range(7)) or math.dist((x,z),(44,108))<40 or math.dist((x,z),(-8,-68))<44: continue
        if any(math.dist((x,z),p)<w+5.5 for p in SPOT) or any(math.dist((x,z),t)<w*.6+7 for t in I.track) or any(math.dist((x,z),t[1:3])<max(8.5,(c+t[5])*.62) for t in I.trees): continue
        if any(I.inside(x,z,q,w/2+(5 if h>4 else 3.4)) for q in HARD) or h>4 and any(seg((x,z),a,b_)<d+c*.7 for a,b_,d in LANES): continue
        i=len(I.trees); a=(i*137)%360; y=I.height(x,z); I.add('TreeTrunk',(w,h*k+.5,w),(x,y-.5,z),None,a,'Trunk'); I.decor.append(dict(Name=kind,Position=(round(x,2),round(y-.05,2),round(z,2)),Yaw=a,Scale=round(k,2)))
        I.trees.append((kind,x,z,k,w,c,y)); INSIDE.append(kind); return x,z
    print('tanpa tempat:',kind,b.get('Label'))
for b,n,m in WARDS:
    for i in range(n):
        kind=('PineTall','PineTwin','PineYoung')[sum(q[:5]=='PineT' or q=='PineYoung' for q in INSIDE)%3]; w,h,c=KIND[kind]; p=ward(b,kind,w,h,c,(1.9,1.0,1.35,1.15,2.1,1.25)[len(INSIDE)%6])
        for j in range(m//n+(i<m%n)): ward(b,('PineStump','PineStump','PineStumpOld')[(len(INSIDE))%3],3.0,2.2,2.2,(1.0,1.35,.85,1.6,1.15)[len(INSIDE)%5],p if j<3 else None)
for b in (WEST,SOUTH):   # dua batang tumbang (kolisi memanjang)
    if ward(b,'PineLog',9,2,4.5,1): I.blocks[-1]['Size']=(9,2.6,2.2)
print('di dalam tembok:',{k:INSIDE.count(k) for k in set(INSIDE)})
# --- lonceng alarm di lapangan utara & nisan batu polos rapat di Graveyard (kolisi kecil; ditaruh setelah hutan supaya undian pohon tidak berubah)
I.stand('BellFrame',28.5,-84,6,5.2,9.4,4,'Trunk')
GRAVES=[]
for row in range(6):
    for j in range(11):
        lx,lz=-40+j*7.6+(row%2)*2.6,-27+row*10.6; x,z=on(G['SW'],lx,lz)
        if abs(lx)>47 or abs(lz)>34 or any(math.dist((x,z),t[1:3])<t[4]+3.4 for t in I.trees) or any(math.dist((x,z),q)<5 for q in SPOT) or any(I.inside(x,z,b,3) for b in RAMPS) or any(I.inside(x,z,b,2.4) for b in I.blocks if (b['Name'] in ('Peak','Flank','RuinWall','Terrace','Crates','HouseWall') or b['Name']=='Pad' and b['Tone']=='Path') and b is not G['SW'] and (b['Name']!='Terrace' or b['Position'][1]+b['Size'][1]>4.4)): continue
        I.stand('GraveMarker',x,z,2.7+.5*(j%3),1.1,4.7+.45*((j+row)%3),G['SW']['Yaw']+(-7,4,9,-3)[(j+row*3)%4],'RockDark'); GRAVES.append((x,z))
print('nisan',len(GRAVES))
I.tidy()
def under():
    I.memo=None; MIX=(('PineBerry','PineGrass','PineGrass'),('PineGrass','PineBerry'))
    for i,(kind,x,z,k,w,c,y) in enumerate(I.trees): I.cluster(x,z,w+6,2+i%2,MIX[i%2])
    for _ in range(80): x,z=I.pol(R.uniform(0,360),math.sqrt(R.uniform(.08,.74))); I.cluster(x,z,9,2,MIX[_%2])
    I.shrub(('PineBerry','PineGrass')); HARD=[b for b in I.blocks if b['Name'] in ('Crates','Cannon','RuinWall','HouseWall','LogPile','Pillar')]
    I.decor[:]=[d for d in I.decor if d['Name'] not in ('PineBerry','PineGrass') or not any(I.inside(d['Position'][0],d['Position'][2],b,.8) for b in HARD)]
def report():
    bad=[]; P=[v['Position'] for v in I.groups['Enemy'].values()]; zone=lambda i: next(n for n,k in enumerate((5,11,17,23,29,35)) if i<k)
    for i,p in enumerate(P):
        for j,q in enumerate(P[:i]):
            if zone(i)!=zone(j) and math.dist(p,q)<45: bad.append(f'E{j+1:02d}-E{i+1:02d}: beda kelompok hanya {math.dist(p,q):.0f} stud')
    for n,(cx,cz),want in (('pantai duel',(DX,DZ),30),('lapangan utara',(-8,-68),22),('halaman selatan',(52,108),22),('baterai barat',on(BW,6,0),16),('baterai timur',on(BE,-6,0),16),('baterai selatan',on(BS,4,-8),16)):
        y=I.height(cx,cz); r=next((r-1 for r in range(3,70) if any(abs(I.height(cx+math.cos(q/24*math.pi)*r,cz+math.sin(q/24*math.pi)*r)-y)>1.05 for q in range(48))),70); print(n,'kosong sampai jari-jari',r)
        if r<want: bad.append(f'{n}: arena hanya jari-jari {r}')
    walk=I.walk_from(BX,BZ); c=lambda p:walk.get((round(p[0]/2),round(p[2]/2)),1e9)/16
    for g,v in I.groups.items():
        far=[k for k,q in v.items() if c(q['Position'])>200]
        if far: bad.append(f'tidak tersambung jalan: {g} {far}')
    print('ke Beacon (detik jalan):',' '.join(f'{k}={c(v["Position"]):.0f}' for k,v in I.groups['Places'].items()),'| samping tanjakan tidak muat',len(STUCK)); return bad
if __name__=='__main__':
    I.far=40; I.see=6   # Beacon terkurung di halaman dalam; yang terlihat dari segala arah = menara utama & empat menara meriam
    I.patch(); under(); I.raster()
    if '--draft' in sys.argv: I.write('PinewatchFort'); print('balok',len(I.blocks),'tanaman',len(I.decor)); sys.exit()
    bad=[b for b in I.check() if not b.endswith((', 4 stud persegi',', 8 stud persegi'))]+report(); print('TEMUAN',len(bad)); print('\n'.join(bad[-40:]))
    from collections import Counter; print(Counter(b['Name'] for b in I.blocks).most_common())
    if '--write' in sys.argv and (not bad or '--force' in sys.argv): I.write('PinewatchFort')
