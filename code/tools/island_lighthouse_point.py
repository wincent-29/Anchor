# Denah awal Lighthouse Point (T2_Lighthouse). Dari code/: python tools/island_lighthouse_point.py --write
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
# Bentuk (Island_SOP 2.3 & 7), rev 3 "tebing dan lorong" (user 2026-12-24): api di tenggara, monolith di barat laut, di antaranya bukit
# batu setinggi 24. Bukitnya dua massa: West (mercusuar) & East (lonceng), disatukan atap batu (Overhead) di atas lorong lurus
# tenggara - barat laut. Tiga teras sela (13,5) memberi jalan naik dari barat daya, tenggara, dan barat laut. Pondok di kaki tebing
# barat. Sumbu bukit = hl(lx, lz): +lz ke arah api, +lx ke arah lonceng. Kawasan rendah & tanaman (BirchMeadow) sama dengan rev 2.
import math, sys; sys.path.insert(0,'tools')
from island_floors import Floors, flood, node
ABOVE=('ShedRoof','HallRoof','Lintel','SpiralStep','TowerFloor','Gallery','Railing','DomePost','TowerRoof','LampStand')   # di atas kepala: bukan lantai
class Point(Floors):
    ground=0
    def solid(s): return [b for b in super().solid() if b['Name'] not in ABOVE]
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
# --- bukit. LOW 3,9/4,1 -> MID 13,5 -> TOP 24. Lorong: lx -10..6, lz -22..24, lantai +-4,5, atap 19
TOP,MID=24.0,13.5; UX,UZ,UY=8,2,42; hl=lambda lx,lz: turn(UX,UZ,UY,lx,lz)
def slab(x0,x1,z0,z1,top,name='Terrace',base=-14,label=None,yaw=0): x,z=hl((x0+x1)/2,(z0+z1)/2); return I.add(name,(x1-x0,top-base,z1-z0),(x,base,z),None,UY+yaw,'Grass',label)
A=I.terrace(-13,20,164,140,3.9,-7); A2=I.terrace(30,-22,126,118,4.1,9,"Lighthouse Hill")
B2=I.terrace(-58,24,66,70,7.75,-10,"Keeper's Rest")
WM=slab(-45,-10,-22.5,26,TOP,label='Tower Rock'); EM=slab(6,40,-26,36,TOP,label='Bell Summit')
ROOF=slab(-12,8,-21.5,23.5,TOP,'Overhead',19,'Smuggler\'s Passage')
M1=slab(38,76,-22,34,MID); M2=slab(-50,-10,24,60,MID); M3=slab(6,40,-68,-24,MID)
SX,SZ,SY,F=8,2,-5,TOP; H=lambda lx,lz: turn(SX,SZ,SY,lx,lz)
for lx,lz,w,d,y,a in ((-2,-16,19,15,4.45,4),(-2.4,-1.5,18.6,17,4.6,-5),(-1.6,14,19,16,4.45,3)): x,z=hl(lx,lz); I.pad(x,z,w,d,y,UY+a,'Path')   # lantai batu lorong
# --- kawasan rendah
R=I.terrace(116,96,86,72,3.0,-9,'Fire Shrine')
C=I.terrace(-146,14,46,66,2.6,5,'Boathouse')
L=I.terrace(-104,112,70,46,3.1,10,'Net Yard')
O=I.terrace(134,-76,62,54,2.8,8,'Oil House')
N=I.terrace(24,-124,76,40,2.7,-6,'Birch Grove')
BY=8.6; G=I.terrace(-110,-97,98,80,4.2,-8); G2=I.terrace(-113,-97,64,56,BY,4,'Beacon Point')
M=I.terrace(4,124,60,36,2.5,7)
for b,s,o,w,y in ((A,'-x',26,16,0),(A,'+z',-40,16,0),(A,'+z',30,16,0),(A2,'+x',24,18,0),(A2,'+x',-34,15,0),(A2,'-z',-30,16,0),(A2,'-z',28,16,0),(A,'-x',-34,14,0),(A,'+x',46,18,0),(A,'-z',-38,18,0),
    (B2,'-x',10,14,3.9),(B2,'+z',-6,14,3.9),(B2,'-z',-12,13,3.9),
    (R,'+z',12,16,0),(R,'-z',-10,16,0),(R,'+x',-8,14,0),(R,'-x',8,16,0),(C,'-x',4,24,-1),(C,'+x',-8,14,0),(C,'-z',6,14,0),
    (L,'+z',-12,16,0),(L,'+x',-6,14,0),(L,'-z',10,14,0),(O,'+x',6,14,0),(O,'-z',-8,14,0),(O,'+z',8,14,0),
    (N,'-z',14,16,0),(N,'+x',4,12,0),(N,'+z',-14,14,0),(G,'-z',10,16,0),(G,'-x',-4,16,0),(G,'+x',6,16,0),(G,'+z',-12,16,0),(G,'+z',28,14,0),(G2,'-z',-14,14,4.2),(G2,'-x',8,13,4.2),(G2,'+x',-8,14,4.2),(G2,'+z',10,14,4.2),
    (M,'+z',8,14,0),(M,'+x',2,12,0)): I.ramp(b,s,o,w,y)
HILL=[I.ramp(*q) for q in ((EM,'+x',-7,14,MID),(WM,'+z',3,14,MID),(EM,'-z',1,14,MID),(M1,'+z',7,15,4.1),(M2,'-x',9,14,3.9),(M3,'+x',-3.5,14,4.1))]   # tanjakan utama: membaur jadi bukit
for q in HILL:
    e=I.flank(q,ledge=False)
    if e: print('sisi tanpa bukit',q['Position'],e)
# --- mercusuar: dinding segi sepuluh, satu pintu menghadap lonceng, tangga putar mengelilingi kolom sampai balkon.
# a = sudut dari pintu; balok di sudut a berputar TY-a. Bentuk mesh-nya memakai angka yang sama: TOWER di source/island_extra_LighthousePoint.py
TX,TZ=H(-24,17); LX,LZ=H(17,-9); BX,BZ=-112,-97; TY=round(math.degrees(math.atan2(TX-LX,TZ-LZ)))
STEP,RISE,TURN,START,LAND=72,.6,16,50,8; HT=STEP*RISE
def at_(name,cx,cz,cy,lx,lz,w,h,d,y,yaw=0,tone='RockLight',shape=None): x,z=turn(cx,cz,cy,lx,lz); return I.add(name,(w,h,d),(x,y,z),shape,cy+yaw,tone)
def ring(name,a,rad,w,h,d,y,tone='RockLight'): x,z=turn(TX,TZ,TY-a,0,-rad); return I.add(name,(w,h,d),(x,y,z),None,TY-a,tone)
for i in range(1,10): ring('TowerWall',36*i,11.2,7.93,HT+.5-.13*(i%2),2,F-.5)
for i in range(1,10): ring('Bulge',36*i,13.95,10.4,42.4,3,F-.5)   # kaki mercusuar melebar melewati dindingnya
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
stand('BoatRack',-112,114,20,8,24)
OX,OZ,OY=136,-80,8; ob=I.height(OX,OZ)
def ruin(lx,lz,w,d,h): x,z=turn(OX,OZ,OY,lx,lz); I.add('RuinWall',(w,h+.5,d),(x,ob-.5,z),None,OY,'RockLight')
ruin(0,9,24,2.4,11.5); ruin(-10.8,0,2.4,15.5,10.4); ruin(10.8,2.6,2.4,10.3,9.2); ruin(-8.2,-9,7.6,2.4,8.8)
stand('Crates',*turn(OX,OZ,OY,5,4.2),8,6.4,OY)
stand('FishRack',-80,106,3.6,14,14); stand('LogPile',52,-130,9,14,20,9.1,'Trunk')
for x,z,w,y in ((-65,51,13,-10),(-78,40,13,-10)): b=I.height(x,z); I.rock(x,z,w,6,b+.8,y,'RockDark','GardenBed',b-.5)
# --- tiang lentera di sepanjang jalur pembawa api: dari kuil sampai puncak
TRAIL=[(118,52),(100,24),hl(12,46),hl(74,30),hl(66,-18),hl(37,-20),hl(-14,20),hl(38,-65),(-24,-78),(-86,-62)]   # api -> persimpangan lorong -> teras timur -> puncak -> teras utara -> monolith
for i,(x,z) in enumerate(TRAIL): b=I.height(x,z); I.rock(x,z,1.4,1.4,b+9.6,i*37%90,'Trunk','LampPost',b-.5)
# --- gelondong & batu rendah (dijalani)
for x,z,w,d,y in ((-70,-108,10,2,24),(40,-114,2,10,14),(-124,104,11,2,30),(152,-60,10,2,-22),(-20,120,2,10,16),(86,112,11,2,18)): b=I.height(x,z); I.rock(x,z,w,d,b+.95,y,'Trunk','CampLog',b-.5)
# --- padang di sela kawasan
for x,z,w,d,h,y in ((86,-122,40,32,.7,7),(166,-128,24,30,.6,-9),(-46,-116,36,34,.65,-6),(-158,-74,28,44,.8,6),(-154,-134,34,24,.55,-8),(-160,76,30,38,.7,-7),(-166,134,24,30,.6,9),(-54,100,28,30,.75,8),(-44,142,38,18,.55,-5),(52,102,28,40,.65,-6),(62,142,40,18,.8,5),(166,34,28,44,.7,8),(150,6,34,24,.55,-7),(122,24,26,34,.8,9),(-112,56,34,24,.6,-9),(-118,-42,34,30,.75,8),(168,-32,24,28,.65,-6),(120,-32,22,22,.7,10),(-8,-96,20,18,.8,-7),(-62,-72,26,18,.7,9)): I.pad(x,z,w,d,h,y)
# --- batu alam: tebing lepas bersela, tidak pernah berjajar
for x,z,w,d,t,y,c in ((168,64,12,13,19,18,D),(-172,-46,11,12,17,-20,'Rock'),(-70,140,12,11,18,-16,'Rock'),(170,-108,11,12,20,22,'Rock'),(-168,108,10,10,17,30,D)): I.rock(x,z,w,d,t,y,c,'Peak')
def boulder(x,z,w,d,h,y,tone=D): b=I.height(x,z); I.rock(x,z,w,d,b+h,y,tone,'Boulder',b-.6)
for a in ((96,-44,7,6.5,9.0,18),(58,-80,8,7,9.4,-22),(-76,-6,7,7,9.2,34),(-40,72,7,8,9.0,-26)): boulder(*a)
# --- pohon birch & oak: (jenis, x, z, skala, yaw)
KIND=[]; SIZE=dict(BirchTall=(26,1.9),BirchClump=(20,3.4),BirchOak=(17,3.6)); T,U,K='BirchTall','BirchClump','BirchOak'
for name,x,z,s,y in ((T,2,-134,1.06,20),(U,14,-114,.95,140),(T,44,-138,.93,250),(K,54,-112,1.0,60),(T,30,-132,1.02,95),(U,76,-114,1.0,300),(T,96,-130,1.07,110),(T,70,-130,.92,40),(K,100,-112,.94,200),(T,160,-136,1.0,75),(U,172,-122,.92,10),
    (T,-34,-126,1.04,150),(U,-56,-108,.96,35),(T,-44,-104,.9,270),(K,-148,-104,.92,20),(T,-72,-120,1.05,80),(U,-66,-72,.92,160),(T,-160,-138,1.03,230),(T,-142,-138,.93,310),(T,-164,-88,1.06,55),(U,-164,-62,.95,120),(K,-116,-38,1.02,190),(T,-132,-34,.94,15),
    (T,-162,66,1.05,85),(U,-154,86,.94,205),(T,-104,60,.95,320),(K,-122,50,.9,45),(T,-164,142,1.0,130),(T,-126,126,1.04,260),(U,-84,96,.9,70),(K,-36,106,1.0,155),(T,-48,108,1.06,240),(T,-34,142,.94,330),(U,-54,146,1.0,25),
    (T,-8,130,1.02,100),(K,22,130,.92,180),(U,46,92,.95,290),(T,56,112,1.07,60),(T,70,144,.95,210),(U,52,140,.9,340),(T,146,120,1.04,30),(U,90,130,.96,145),(K,146,74,.92,255),(T,86,96,.9,75),
    (T,160,46,1.05,170),(U,172,24,.93,280),(T,124,34,1.0,50),(K,150,-18,.96,120),(T,170,-26,1.03,310),(U,124,-34,.95,90),(T,164,-44,.9,20),(T,110,-66,1.05,235),(U,152,-94,.93,65),(T,112,-94,.94,350),
    (T,-62,-68,1.0,40),(T,-74,-34,1.03,220),(T,-84,-30,.92,130),(T,-44,78,.95,280),(K,-114,60,.94,70),(T,-34,50,.92,85)):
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
I.points('Container','C',at(hl(-39,17),turn(*CO,7.5,-3.6),hl(12,29),hl(12,-60),(-62,-28),(-44,46),hl(68,-15),(70,56),(-128,6),(-160,-12),(-80,120),(-116,98),(152,-82),(132,-98),(8,-122),(38,-118),(-74,-94),(-136,-80),(92,82),(140,96)))
I.points('Mark','M',at((-162,-68),(92,-116),(162,40),(-46,132),(54,98),(-138,116)))
I.points('Guard','G',at(turn(*CO,.6,-.4),turn(LX,LZ,LY,9,-11)))
I.points('FogSpawn','F',at((106,42),(94,2),(96,-52),(58,98),(18,92),(-70,-52),(-30,-88),(-136,-44)))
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
n_=len(I.decor); I.shrub((GR,FL,GR)); I.decor[:]=[q for q in I.decor if q['Position'][1]>9 or not any(math.dist((q['Position'][0],q['Position'][2]),hl(-2,z))<8 for z in range(-46,62,4))][:258]   # semak di lereng bukit; jumlahnya tidak melebihi rev 2; jalur lorong tetap kosong
def passage():   # dua lantai: tempat aman dari musuh, dan lamanya lorong dibanding lewat puncak
    G=I.grid(); I.memo=None; o=node(G,I.groups['Places']['Arrival']['Position']); 
    for k,v in G.items():   # lantai bawah yang dibuang karena tanpa ruang kepala terbaca -4 (laut) oleh grid(); di daratan persegi itu bukan lantai
        if len(v)>1 and abs(k[0]*2)<W/2-2 and abs(k[1]*2)<Z/2-2 and -4 in v: v.remove(-4)
    bad=I.lost(G,o,('Peak','Flank','Boulder','TreeTrunk','TowerWall','TowerColumn','HallWall','HallRoof','LampPost','Post','BoatRack','Crates','LogPile','FishRack','RuinWall','Pillar','FirePedestal','BellPost','Hearth','WarTable','Bunks'),2)
    walk=lambda a,b,q:b>-3.9 and abs(b-a)<=1.05*q; a,b=node(G,I.groups['Places']['LanternStand']['Position']),node(G,I.groups['Places']['Beacon']['Position']); under=lambda i,j,h:h<9 and any(I.inside(i*2,j*2,q) for q in I.blocks if q['Name']=='Overhead')
    full=flood(G,a,walk).get(b,1e9); shut={k:[h for h in v if not under(*k,h)] for k,v in G.items()}; top=flood(shut,a,walk).get(b,1e9); door=node(G,I.groups['Places']['TowerDoor']['Position']); via=flood(G,a,walk).get(door,1e9)+flood(G,b,walk).get(door,1e9)
    print(f'api -> monolith: tercepat {full:.0f} stud, tanpa lorong {top:.0f}, lewat pintu mercusuar {via:.0f}')
    mid=[k for k,v in G.items() for h in v if under(*k,h)]; print('lantai lorong',len(mid)*4,'stud2')
    if full>=top-8: bad.append('lorong tidak lebih pendek')
    for g,items in I.groups.items():
        for k,v in items.items():
            if under(round(v['Position'][0]/2),round(v['Position'][2]/2),v['Position'][1]): bad.append(f'{g}.{k} di dalam lorong')
    return bad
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
    keep=lambda q:not (q.startswith('sebidang: Terrace') and 'Overhead' in q)   # atap & dindingnya satu kulit batu (cliff_kit)
    bad=[q for q in I.check() if keep(q)]+report()+passage(); print('HASIL', bad or 'BERSIH')
    if '--map' in sys.argv: I.draw(sys.argv[sys.argv.index('--map')+1],26)
    x,z=turn(TX,TZ,TY-(START+TURN*(STEP+4)),0,-14.6); loft['Position']=(round(x,2),round(F+HT,2),round(z,2)); I.groups['Tool']={'T01':loft,**I.groups['Tool']}; I.groups['Places']['LighthouseLamp']=dict(Position=(round(TX,2),round(F+HT+4,2),round(TZ,2)))   # hadiah di balkon mercusuar; dua lantai, jadi diuji di Play
    if '--write' in sys.argv and (not bad or '--force' in sys.argv): I.write('LighthousePoint')
