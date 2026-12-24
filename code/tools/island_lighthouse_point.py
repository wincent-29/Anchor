# Denah awal Lighthouse Point (T2_Lighthouse). Dari code/: python tools/island_lighthouse_point.py --write
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
# Bentuk (Island_SOP 2.3 & 6), revisi user 2026-12-24: api & monolith di dua ujung yang berseberangan. Fire Shrine di tenggara,
# Beacon Point di barat laut, di tengahnya bukit bertingkat (Y 4 -> 8 -> 12,6) dengan lonceng kabut & mercusuar yang bisa dinaiki
# (tangga putar 72 anak, naik 43,2 stud ke balkon). Kawasan lain: Boathouse, Net Yard, Oil House, Birch Grove, kebun di belakang
# pondok. Tanaman = set BirchMeadow.
import math, sys; sys.path.insert(0,'tools')
from island_kit import Island
OPEN=('ShedRoof','HallRoof','Lintel','SpiralStep','TowerFloor','Gallery','Railing','DomePost','TowerRoof','LampStand')   # di atas kepala: bukan lantai
class Point(Island):
    def solid(s): return [b for b in super().solid() if b['Name'] not in OPEN]
W,Z=370,318; I=Point(W,Z); D='RockDark'
def turn(x,z,y,lx,lz): a=math.radians(y); return x+lx*math.cos(a)+lz*math.sin(a), z-lx*math.sin(a)+lz*math.cos(a)
# --- pantai: 3 tingkat pasir (0, -1, -2), beda 1
LOW,MID=-2.0,-1.0; TILT=(-6,7,-4,8,-5,6,-8,4)
for side in range(4):
    span,edge=((W,Z/2),(Z,W/2))[side%2]; n=round(span/36); q=span/n
    for i in range(n):
        t=-span/2+q*(i+.5)+(2,-3,4,0)[(i+side)%4]; low=(i+side)%2==0; k=TILT[(i*3+side*3)%8]
        def put(out,w,d,top):
            x,z=((t,-(edge+out)),(edge+out,t),(-t,edge+out),(-(edge+out),-t))[side]
            I.shore(x,z,*((w,d) if side%2==0 else (d,w)),top,k)
        far=(3,7,0,5,1)[(i*2+side*2)%5]; put(far,38,20,MID if low else 0)
        if low: put(far+12,28,14,LOW)
for x,z,w,d,y in ((184,-158,38,28,-38),(183,158,40,26,42),(-184,158,36,30,-44),(-185,-157,40,26,36)): I.rock(x,z,w,d,MID,y,'Sand','Shore',-14.4)
# --- bukit: tiap tingkat = dua teras yang tidak sejajar, jadi tepinya patah-patah
A=I.terrace(-16,14,170,128,3.9,-7); A2=I.terrace(30,-22,126,118,4.1,9,"Lighthouse Hill")
B=I.terrace(8,0,118,104,8.0,5); B2=I.terrace(-52,24,78,70,7.75,-10,"Keeper's Rest")
S=I.terrace(8,2,92,80,12.6,-5,'Bell Summit')
SX,SZ,SY,F=8,2,-5,12.6; H=lambda lx,lz: turn(SX,SZ,SY,lx,lz)
# --- kawasan rendah
R=I.terrace(116,96,86,72,3.0,-9,'Fire Shrine')
C=I.terrace(-146,14,46,66,2.6,5,'Boathouse')
L=I.terrace(-104,112,70,46,3.1,10,'Net Yard')
O=I.terrace(134,-76,62,54,2.8,8,'Oil House')
N=I.terrace(24,-124,76,40,2.7,-6,'Birch Grove')
BY=8.6; G=I.terrace(-110,-97,98,80,4.2,-8); G2=I.terrace(-113,-97,64,56,BY,4,'Beacon Point')
M=I.terrace(4,124,60,36,2.5,7)
for b,s,o,w,y in ((A,'-x',26,16,0),(A,'+z',-40,16,0),(A,'+z',30,16,0),(A2,'+x',24,18,0),(A2,'+x',-34,15,0),(A2,'-z',-30,16,0),(A2,'-z',28,16,0),(A,'-x',-34,14,0),
    (B,'+x',-26,15,4.1),(B,'-z',22,15,4.1),(B,'+z',28,15,3.9),(B2,'-x',10,14,3.9),(B2,'+z',-6,14,3.9),(B2,'-z',-12,13,3.9),
    (S,'+z',26,14,8),(S,'-z',-24,14,8),(S,'+x',14,14,8),(S,'-x',-20,13,8),
    (R,'+z',12,16,0),(R,'-z',-10,16,0),(R,'+x',-8,14,0),(R,'-x',8,16,0),(C,'-x',4,24,-1),(C,'+x',-8,14,0),(C,'-z',6,14,0),(C,'+z',-4,14,0),
    (L,'+z',-12,16,0),(L,'-x',4,14,0),(L,'+x',-6,14,0),(L,'-z',10,14,0),(O,'+x',6,14,0),(O,'-z',-8,14,0),(O,'-x',4,14,0),(O,'+z',8,14,0),
    (N,'-z',14,16,0),(N,'-x',-2,12,0),(N,'+x',4,12,0),(N,'+z',-14,14,0),(G,'-z',10,16,0),(G,'-x',-4,16,0),(G,'+x',6,16,0),(G,'+z',-12,16,0),(G,'+z',28,14,0),(G2,'-z',-14,14,4.2),(G2,'-x',8,13,4.2),(G2,'+x',-8,14,4.2),(G2,'+z',10,14,4.2),
    (M,'+z',8,14,0),(M,'-x',0,12,0),(M,'+x',2,12,0)): I.ramp(b,s,o,w,y)
# --- mercusuar: dinding segi sepuluh, satu pintu menghadap lonceng, tangga putar mengelilingi kolom sampai balkon.
# a = sudut dari pintu; balok di sudut a berputar TY-a. Bentuk mesh-nya memakai angka yang sama: TOWER di source/island_extra_LighthousePoint.py
TX,TZ=H(-24,17); LX,LZ=H(17,-9); BX,BZ=-112,-97; TY=round(math.degrees(math.atan2(TX-LX,TZ-LZ)))
STEP,RISE,TURN,START,LAND=72,.6,16,50,8; HT=STEP*RISE
def at_(name,cx,cz,cy,lx,lz,w,h,d,y,yaw=0,tone='RockLight',shape=None): x,z=turn(cx,cz,cy,lx,lz); return I.add(name,(w,h,d),(x,y,z),shape,cy+yaw,tone)
def ring(name,a,rad,w,h,d,y,tone='RockLight'): x,z=turn(TX,TZ,TY-a,0,-rad); return I.add(name,(w,h,d),(x,y,z),None,TY-a,tone)
for i in range(1,10): ring('TowerWall',36*i,11.2,7.93,HT+.5-.13*(i%2),2,F-.5)
ring('Lintel',0,11.2,7.0,HT-9.7,1.9,F+9.7)
at_('TowerColumn',TX,TZ,TY,0,0,5.6,HT+.3,5.6,F-.5)['Label']='Old Lighthouse'
for i in range(1,STEP+1):   # anak tangga; yang rendah pejal sampai lantai supaya tidak ada kolong
    top=RISE*i; low=top<6.5; ring('SpiralStep',START+TURN*(i-1),7.1,4.4,top+.4 if low else 1.0,6.2,F-.4 if low else F+top-1.0)
for i in range(LAND): ring('TowerFloor',START+TURN*(STEP+i),7.1,4.4,1.0,6.2,F+HT-1.0)
for i in range(10): ring('Gallery',36*i,14.8,11.3,1.0,5.2,F+HT-1.0); ring('Railing',36*i,17.0,11.0,5.2,.6,F+HT); ring('DomePost',36*i+18,11.6,1.0,11.4,1.0,F+HT)
at_('LampStand',TX,TZ,TY,0,0,4.6,9.2,4.6,F+HT); at_('TowerRoof',TX,TZ,TY,0,0,15,3,15,F+HT+12.4)
# --- lonceng kabut: pusat pulau. Lantai batu serendah langkah, empat tiang, atap; loncengnya di atas kepala
LY=SY+8; I.add('BellBase',(17,1.3,17),(LX,F-.5,LZ),None,LY,'RockLight')
for q in (-1,1):
    for p in (-1,1): at_('BellPost',LX,LZ,LY,q*6,p*6,2,15.5,2,F,tone='Trunk')
for q in (-1,1): at_('ShedRoof',LX,LZ,LY,0,q*4.75,21,6.5,9.5,F+15.2,0 if q<0 else 180,'CanvasDark','Ramp')
I.blocks[-1]['Label']='Fog Bell'
# --- pondok penjaga: satu ruang 22 x 14, pintu di -z, atap pelana pejal
CX,CZ=turn(-52,24,-10,-15,-4); CY=62; CF=7.75; WH=13
def cot(name,lx,lz,w,h,d,y=None,yaw=0,tone='RockLight',shape=None): return at_(name,CX,CZ,CY,lx,lz,w,h,d,CF-.5 if y is None else y,yaw,tone,shape)
for a,b in ((-13,-3.6),(3.0,13)): cot('HallWall',(a+b)/2,-8,b-a,WH+.5,2)
cot('HallWall',0,8,26,WH+.5,2)
for q in (-1,1): cot('HallWall',q*12,0,2,WH+.5,13.9)
for q in (-1,1): cot('HallRoof',0,q*5.5,30,9.5,11,CF+WH+.2,0 if q<0 else 180,'HullDark','Ramp')
I.blocks[-1]['Label']="Keeper's Cottage"
cot('Lintel',-.3,-8,6.5,3.8,1.9,CF+9.4)
cot('Hearth',7.0,4.3,7,9.5,4.6,tone=D); cot('WarTable',-5.4,4.4,9,9.3,4.4,tone='HullDark'); cot('Bunks',-9.4,-3.2,3.0,9.4,7.2,tone='HullDark')
# --- kuil api: lantai dua persegi bersilang, delapan pilar, tungku api di tengah
FX,FZ=turn(116,96,-9,4,2); FY=-9; RF=3.0
for y,h in ((0,.95),(45,.8)): I.add('Dais',(30,h+.5,30),(FX,RF-.5,FZ),None,FY+y,'RockLight')
PIL=(13.4,13.1,8.9,13.2,13.0,9.6,13.3,12.9)
for i,h in enumerate(PIL): x,z=turn(FX,FZ,FY+45*i,0,-17.6); I.add('Pillar',(3,h+.5,3),(x,RF-.5,z),None,FY+45*i,'RockLight')
I.add('FirePedestal',(6,9.9,6),(FX,RF+.4,FZ),None,FY,D,'Eternal Flame')
# --- Boathouse, Fog Bell, Oil House, kebun
def stand(name,x,z,w,d,y,h=8.9,tone='HullDark'): b=I.height(x,z); return I.rock(x,z,w,d,b+h,y,tone,name,b-.5)
def hut(x,z,y,w,d,eave,rise):
    b=I.height(x,z)
    for px in (-w/2+1.6,w/2-1.6):
        for pz in (-d/2+1.6,d/2-1.6): X,Y=turn(x,z,y,px,pz); I.rock(X,Y,1.8,1.8,b+eave,y,'Trunk','Post',b-.5)
    for q in (-1,1): X,Y=turn(x,z,y,0,q*d/4); I.add('ShedRoof',(w,rise,d/2),(X,b+eave,Y),'Ramp',y+(0 if q<0 else 180),'CanvasDark')
hut(-148,10,5,30,22,13,7); stand('BoatRack',*turn(-148,10,5,1,-4.5),20,8,5); stand('Crates',*turn(-148,10,5,-9,6),8,7,5); stand('LogPile',-136,40,16,9,8,9.1,'Trunk')
stand('BoatRack',-112,114,20,8,24); stand('Crates',-92,126,8,8,-14)
OX,OZ,OY=136,-80,8; ob=I.height(OX,OZ)
def ruin(lx,lz,w,d,h): x,z=turn(OX,OZ,OY,lx,lz); I.add('RuinWall',(w,h+.5,d),(x,ob-.5,z),None,OY,'RockLight')
ruin(0,9,24,2.4,11.5); ruin(-10.8,0,2.4,15.5,10.4); ruin(10.8,2.6,2.4,10.3,9.2); ruin(-8.2,-9,7.6,2.4,8.8)
stand('Crates',*turn(OX,OZ,OY,5,4.2),8,6.4,OY)
stand('FishRack',-80,106,3.6,14,14); stand('LogPile',52,-130,9,14,20,9.1,'Trunk')
for x,z,w,y in ((-80,48,13,-10),(-65,51,13,-10),(-78,40,13,-10)): b=I.height(x,z); I.rock(x,z,w,6,b+.8,y,'RockDark','GardenBed',b-.5)
# --- tiang lentera di sepanjang jalur pembawa api: dari kuil sampai puncak
TRAIL=[(118,52),(108,14),(90,-20),(60,-34),(64,6),(*H(41,20),),(*H(-31,-29),),(-68,-34),(-104,-44),(-86,-62)]
for i,(x,z) in enumerate(TRAIL): b=I.height(x,z); I.rock(x,z,1.4,1.4,b+9.6,i*37%90,'Trunk','LampPost',b-.5)
# --- gelondong & batu rendah (dijalani)
for x,z,w,d,y in ((-70,-108,10,2,24),(40,-114,2,10,14),(-124,104,11,2,30),(152,-60,10,2,-22),(-20,120,2,10,16),(86,112,11,2,18),(-64,-24,10,2,-30),(66,34,2,10,20)): b=I.height(x,z); I.rock(x,z,w,d,b+.95,y,'Trunk','CampLog',b-.5)
# --- padang di sela kawasan
for x,z,w,d,h,y in ((86,-122,40,32,.7,7),(166,-128,24,30,.6,-9),(-46,-116,36,34,.65,-6),(-158,-74,28,44,.8,6),(-154,-134,34,24,.55,-8),(-160,76,30,38,.7,-7),(-166,134,24,30,.6,9),(-54,100,28,30,.75,8),(-44,142,38,18,.55,-5),(52,102,28,40,.65,-6),(62,142,40,18,.8,5),(166,34,28,44,.7,8),(150,6,34,24,.55,-7),(122,24,26,34,.8,9),(-112,56,34,24,.6,-9),(-118,-42,34,30,.75,8),(168,-32,24,28,.65,-6),(120,-32,22,22,.7,10),(-8,-96,20,18,.8,-7),(-62,-72,26,18,.7,9),(26,92,20,18,.75,-9),(-24,96,18,20,.55,6)): I.pad(x,z,w,d,h,y)
# --- batu alam: tebing lepas bersela, tidak pernah berjajar
for x,z,w,d,t,y,c in ((168,64,12,13,19,18,D),(-172,-46,11,12,17,-20,'Rock'),(84,-138,11,10,16,14,D),(-70,140,12,11,18,-16,'Rock'),(170,-108,11,12,20,22,'Rock'),(-158,-110,11,10,18,-12,D),(-134,74,11,11,16,25,'Rock'),(34,146,10,9,15,-18,D),(-24,-142,10,11,16,10,'Rock'),(98,-18,9,10,17,-24,D),(-168,108,10,10,17,30,D),(76,76,9,8,14,-14,'Rock')): I.rock(x,z,w,d,t,y,c,'Peak')
def boulder(x,z,w,d,h,y,tone=D): b=I.height(x,z); I.rock(x,z,w,d,b+h,y,tone,'Boulder',b-.6)
for a in ((*H(39,-33),7,6.5,9.0,18),(2,-66,8,7,9.4,-22),(62,-46,7,8,9.2,28),(-94,-14,8,7,9.0,12),(60,44,8,7,9.4,-16),(-76,-6,7,7,9.2,34),(18,66,7,8,9.0,-26),(*H(-40,-18),6,7,9.6,14)): boulder(*a)
# --- pohon birch & oak: (jenis, x, z, skala, yaw)
KIND=[]; SIZE=dict(BirchTall=(26,1.9),BirchClump=(20,3.4),BirchOak=(17,3.6)); T,U,K='BirchTall','BirchClump','BirchOak'
for name,x,z,s,y in ((T,2,-134,1.06,20),(U,14,-114,.95,140),(T,44,-138,.93,250),(K,54,-112,1.0,60),(T,30,-132,1.02,95),(U,76,-114,1.0,300),(T,96,-130,1.07,110),(T,70,-130,.92,40),(K,100,-112,.94,200),(T,160,-136,1.0,75),(U,172,-122,.92,10),
    (T,-34,-126,1.04,150),(U,-56,-108,.96,35),(T,-44,-104,.9,270),(K,-148,-104,.92,20),(T,-72,-120,1.05,80),(U,-66,-72,.92,160),(T,-160,-138,1.03,230),(T,-142,-138,.93,310),(T,-164,-88,1.06,55),(U,-164,-62,.95,120),(K,-116,-38,1.02,190),(T,-132,-34,.94,15),
    (T,-162,66,1.05,85),(U,-154,86,.94,205),(T,-104,60,.95,320),(K,-122,50,.9,45),(T,-164,142,1.0,130),(T,-126,126,1.04,260),(U,-84,96,.9,70),(K,-56,92,1.0,155),(T,-48,108,1.06,240),(T,-34,142,.94,330),(U,-54,146,1.0,25),
    (T,-8,130,1.02,100),(K,22,130,.92,180),(U,46,92,.95,290),(T,56,112,1.07,60),(T,70,144,.95,210),(U,52,140,.9,340),(T,146,120,1.04,30),(U,90,130,.96,145),(K,146,74,.92,255),(T,86,96,.9,75),
    (T,160,46,1.05,170),(U,172,24,.93,280),(T,124,34,1.0,50),(K,150,2,.96,120),(T,116,16,.92,200),(T,170,-26,1.03,310),(U,124,-34,.95,90),(T,164,-44,.9,20),(T,110,-66,1.05,235),(U,152,-94,.93,65),(T,112,-94,.94,350),
    (T,-62,-68,1.0,40),(T,-10,-92,.96,190),(K,74,-58,.9,100),(T,-74,-34,1.03,220),(T,-84,-30,.92,130),(U,82,20,.9,30),(T,-44,78,.95,280),(T,-14,62,1.0,160),(K,-108,42,.94,70),(T,46,68,.94,10),(T,86,-10,1.02,260),(U,-26,-56,.9,310),(T,64,-62,.9,330),(T,-34,50,.92,85)):
    h,t=SIZE[name]; b=I.height(x,z); w=round(dict(BirchTall=1.9,BirchClump=3.4,BirchOak=3.6)[name]*s,2); I.add('TreeTrunk',(w,h*.8*s,w),(x,b-.5,z),None,y,'Trunk'); KIND.append((name,s,y))
# --- titik isi. Musuh: Beacon Point (E01-03), kuil (E04-08), Boathouse (E09-11), Oil House (E12-14)
def at(*q): return [(round(x,2),round(I.height(round(x,2),round(z,2)),3),round(z,2)) for x,z in q]
one=lambda x,z: dict(Position=at((x,z))[0])
fl=lambda c,y,lx,lz: dict(Position=(round(turn(*c,lx,lz)[0],2),y,round(turn(*c,lx,lz)[1],2)))
TA=lambda a: turn(TX,TZ,TY-a,0,-7.2)
CO,TO,SO=(CX,CZ,CY),(TX,TZ,TY),(FX,FZ,FY)
I.groups['Places']={'Beacon':dict(Position=(BX,BY,BZ)),'Arrival':one(-14,-148),'LanternStand':one(*turn(*SO,0,-6.4)),'KeeperDesk':fl(CO,CF,-5.4,.6),'FogBell':fl((LX,LZ,LY),F+.8,0,-4),'BellClapper':one(*turn(OX,OZ,OY,-2,1)),'TowerDoor':fl(TO,F,0,-16.5)}
I.points('Enemy','E',at((-128,-86),(-96,-88),(-112,-117),turn(*SO,-10,-4),turn(*SO,10,-4),turn(*SO,0,12),turn(*SO,-26,-10),turn(*SO,24,12),(-134,-6),(-132,24),(-158,36),(120,-62),(150,-66),(118,-84)))
I.points('Tool','T',at((30,-92),turn(*CO,-4.4,-3.6),turn(-148,10,5,9,5),turn(OX,OZ,OY,-6,4),(-92,106),(28,-120),(-134,-114),turn(*SO,0,22.5)))
I.points('Container','C',at(H(-2,33),turn(*CO,7.5,-3.6),H(38,-22),H(-20,-30),(-46,-34),(-44,46),(48,-52),(70,56),(-128,6),(-160,-12),(-80,120),(-116,98),(152,-82),(132,-98),(8,-122),(38,-118),(-74,-94),(-136,-80),(92,82),(140,96)))
I.points('Mark','M',at((-162,-68),(92,-116),(162,40),(-46,132),(54,98),(-138,116)))
I.points('Guard','G',at(turn(*CO,.6,-.4),turn(LX,LZ,LY,9,-11)))
I.points('FogSpawn','F',at((106,42),(94,2),(96,-52),(64,84),(30,82),(-70,-52),(-30,-88),(-136,-44)))
# --- tanaman bawah
GR,FL,SB='BirchGrass','BirchFlower','BirchShrub'; MIX=((GR,FL,GR),(GR,SB,GR),(FL,GR,GR),(GR,GR,FL,SB))
TR=[b for b in I.blocks if b['Name']=='TreeTrunk']
SPOTS=[(b['Position'][0]+u,b['Position'][2]+v,6,3) for i,b in enumerate(TR) if i%5!=4 for u,v in (((6,3),(-4,-6),(3,7))[i%3],)]+[(*H(*p),6,3) for p in ((40,-20),(-40,2),(-14,36),(36,34),(12,36),(-6,-35),(41,4),(26,-35))]+[(-70,20,6,3),(-76,38,6,3),(-40,52,5,2),(60,20,6,3),(62,-8,6,3),(40,-48,6,3),(-14,-46,6,3),(88,42,6,3),(82,-50,6,3),(-80,-40,6,3),(-92,76,6,3),(4,74,6,3),(110,128,6,3),(148,96,6,3),(84,110,6,3),(-140,-6,5,3),(-128,34,5,3),(-160,44,5,2),(-124,114,6,3),(-80,116,5,3),(116,-56,6,3),(158,-78,6,3),(-76,-86,6,3),(-134,-88,5,3),(12,-108,6,3)]
for x,z,r,n in SPOTS: I.cluster(x,z,r,n,MIX[int(abs(x*5+z*3))%4])
KEEP=[b for b in I.blocks if b['Name'] in ('Peak','Boulder','TowerWall','HallWall','Dais','Pillar','RuinWall','Post','BoatRack','Crates','LogPile','CampLog','BellPost','FishRack','GardenBed','LampPost')]+[b for b in I.blocks if b['Name'] in ('HallRoof','ShedRoof','TowerColumn')]
near=lambda x,z:[I.height(x+u,z+v) for u,v in ((2.4,0),(-2.4,0),(0,2.4),(0,-2.4))]
I.decor[:]=[d for d in I.decor for x,y,z in (d['Position'],) if not any(I.inside(x,z,b,1.9) for b in KEEP) and min(near(x,z))>y-.35 and not (math.dist((x,z),(BX,BZ))<24 or math.dist((x,z),(LX,LZ))<14 or math.dist((x,z),(TX,TZ))<20)]
I.decor[:]=[d for d in I.decor if all(math.dist((d['Position'][0],d['Position'][2]),(b['Position'][0],b['Position'][2]))>(4.2 if k[0]==K else 3.4) for b,k in zip(TR,KIND))]
for b,(kind,s,yaw) in zip(TR,KIND): x,y,z=b['Position']; I.decor.append(dict(Name=kind,Position=(x,round(y+.45,3),z),Yaw=yaw,Scale=s))
def report():
    bad=[]; P=lambda g:[(k,v['Position']) for k,v in I.groups[g].items()]; E_=P('Enemy'); zone=lambda i:next(n for n,k in enumerate((3,8,11,14)) if i<k)
    for i,(a,p) in enumerate(E_):
        for j,(b,q) in enumerate(E_):
            d=math.hypot(p[0]-q[0],p[2]-q[2])
            if i<j and zone(i)!=zone(j) and d<60: bad.append(f'{a}-{b}: beda kelompok hanya {d:.0f} stud')
    walk=I.walk_from(BX,BZ); c=lambda p:walk.get((round(p[0]/2),round(p[2]/2)),1e9)
    print('jalan ke Beacon (detik):',' '.join(f'{k}={c(p)/16:.1f}' for g in ('Places','Tool','Enemy','Guard','FogSpawn') for k,p in P(g)))
    r=next((r-1 for r in range(5,60) if any(abs(I.height(BX+math.cos(t/24*math.pi)*r,BZ+math.sin(t/24*math.pi)*r)-BY)>.2 for t in range(48))),60); print('puncak kosong sampai jari-jari',r)
    if r<22: bad.append(f'puncak: arena hanya jari-jari {r}')
    for i,b in enumerate(TR):
        for q in I.blocks:
            if q is not b and q['Name'] in KEEPN and I.inside(b['Position'][0],b['Position'][2],q,3): bad.append(f'pohon {i} {KIND[i][0]} ({b["Position"][0]}, {b["Position"][2]}) menempel {q["Name"]}')
            if q['Name']=='Ramp' and I.inside(b['Position'][0],b['Position'][2],q,2): bad.append(f'pohon {i} ({b["Position"][0]}, {b["Position"][2]}) di tanjakan')
    print('tanaman',len(I.decor)); print('\n'.join(bad)); return bad
KEEPN=('Peak','Boulder','TowerWall','HallWall','HallRoof','ShedRoof','RuinWall','Pillar','BoatRack','Crates','LogPile','BellPost','FishRack','LampPost','GardenBed')
if __name__=='__main__':
    I.far=34   # user 2026-12-24: monolith di ujung, jadi sisi seberangnya jauh
    I.see=7   # Beacon di balik bukit dari sisi tenggara; penandanya dari sana = mercusuar, lalu pilar cahaya setelah menyala
    loft=I.groups['Tool'].pop('T01')
    bad=I.check()+report()
    x,z=turn(TX,TZ,TY-(START+TURN*(STEP+4)),0,-14.6); loft['Position']=(round(x,2),round(F+HT,2),round(z,2)); I.groups['Tool']={'T01':loft,**I.groups['Tool']}; I.groups['Places']['LighthouseLamp']=dict(Position=(round(TX,2),round(F+HT+4,2),round(TZ,2)))   # hadiah di balkon mercusuar; dua lantai, jadi diuji di Play
    if '--write' in sys.argv and (not bad or '--force' in sys.argv): I.write('LighthousePoint')
