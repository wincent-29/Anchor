# Denah awal Raider Outpost (T2_Outpost). Dari code/: python tools/island_raider_outpost.py --write
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
# Bentuk (Island_SOP 2.3 & 6): markas berpagar di teras tengah (Y 6) = halaman (-z) + pelataran & balai Kapten (+z).
# Barat: Beacon Hill (Y 6 -> 11,6), tersambung jembatan dari gerbang belakang. Timur: Watchtower Hill (Y 3,9 -> 7,8), jembatan ke
# panggung di halaman. Sekelilingnya enam kawasan rendah. Tanaman = set PineForest. Nama titik & balok = kontrak script (World_and_Enemies 2).
import math, sys; sys.path.insert(0,'tools')
from island_kit import Island
OPEN=('ShedRoof','HallRoof','HallCore','ArmoryRoof','TowerDeck')   # di atas kepala: bukan lantai
class Outpost(Island):
    def solid(s): return [b for b in super().solid() if b['Name'] not in OPEN]
W,Z=370,318; I=Outpost(W,Z); D='RockDark'
# --- pantai: 3 tingkat pasir (0, -1, -2), beda 1
LOW,MID=-2.0,-1.0; TILT=(5,-7,8,-4,6,-8,4,-6)
for side in range(4):
    span,edge=((W,Z/2),(Z,W/2))[side%2]; n=round(span/36); q=span/n
    for i in range(n):
        t=-span/2+q*(i+.5)+(-3,4,0,2)[(i+side)%4]; low=(i+side)%2==1; k=TILT[(i*3+side*2)%8]
        def put(out,w,d,top):
            x,z=((t,-(edge+out)),(edge+out,t),(-t,edge+out),(-(edge+out),-t))[side]
            I.shore(x,z,*((w,d) if side%2==0 else (d,w)),top,k)
        far=(4,0,7,2,6)[(i*2+side)%5]; put(far,38,20,MID if low else 0)
        if low: put(far+12,28,14,LOW)
for x,z,w,d,y in ((184,-158,38,28,-38),(183,158,40,26,37),(-184,158,36,30,-44),(-185,-157,40,26,36)): I.rock(x,z,w,d,MID,y,'Sand','Shore',-14.4)
# --- teras
def turn(x,z,y,lx,lz): a=math.radians(y); return x+lx*math.cos(a)+lz*math.sin(a), z-lx*math.sin(a)+lz*math.cos(a)
HX,HZ,HY,F=58,4,-7,6.0                                   # markas: pusat, putaran, lantai
H=lambda lx,lz: turn(HX,HZ,HY,lx,lz)
Q=I.terrace(HX,HZ,98,184,F,HY,'Raider Stronghold')
R=I.terrace(-58,16,86,78,6.15,5); I.terrace(-106,24,32,58,3,-7); I.terrace(-62,-36,60,34,3.2,9)
B=I.terrace(-60,16,52,48,11.6,-4,'Beacon Hill')
S=I.terrace(152,-4,54,94,3.9,4); T=I.terrace(147,-4,46,58,7.8,-3,'Watchtower Hill')
C=I.terrace(-114,-98,74,54,3.1,9,'Timber Camp'); L=I.terrace(-16,-119,58,42,3.4,-7); N=I.terrace(-16,-120,30,24,6.8,4,'Lookout Rise')
U=I.terrace(112,-116,62,44,2.5,-9,'Supply Cove'); K=I.terrace(122,102,68,52,3,8,'Smokehouse')
G=I.terrace(16,130,64,34,2.6,-5,'Pine Grove'); P=I.terrace(-108,106,66,50,2.7,-8,'Beach Post')
W1,S1=I.blocks[-12],I.blocks[-11]                         # teras rendah di barat & selatan Beacon Hill
for b,s,o,w,y in ((Q,'-z',4,18,0),(Q,'-x',-34,11,0),
    (R,'+z',8,16,0),(R,'-z',30,13,0),(R,'-x',26,11,0),(W1,'-x',4,16,0),(W1,'+z',-3,13,0),(S1,'-z',-6,16,0),(S1,'-x',-3,13,0),
    (B,'-z',4,13,6.15),(B,'+z',-4,13,6.15),(B,'+x',2,13,6.15),(B,'-x',-3,13,6.15),
    (S,'-z',-6,14,0),(S,'+z',5,14,0),(S,'+x',2,15,0),(T,'-z',4,12,3.9),(T,'+z',-4,12,3.9),
    (C,'-z',10,14,0),(C,'-x',-6,14,0),(C,'+x',6,14,0),(C,'+z',-10,14,0),
    (L,'-z',10,14,0),(L,'-x',4,12,0),(L,'+x',-4,12,0),(L,'+z',8,14,0),(N,'+x',0,11,3.4),(N,'-x',0,11,3.4),
    (U,'-z',-8,14,0),(U,'+x',4,12,0),(U,'-x',-3,12,0),(U,'+z',10,12,0),(K,'+z',8,14,0),(K,'+x',-6,14,0),(K,'-z',-8,14,0),(K,'-x',5,14,0),
    (G,'+z',6,14,0),(G,'-x',2,12,0),(G,'+x',-2,12,0),(G,'-z',-8,14,0),(P,'+z',-8,16,0),(P,'-x',4,16,0),(P,'-z',9,14,0),(P,'+x',-4,14,0)): I.ramp(b,s,o,w,y)
I.ramp(R,'-z',-8,13,3.2); I.ramp(R,'-x',4,13,3)           # dari teras rendah ke Beacon Hill
# --- pembantu balok di ruang markas: alas tertanam 0,5 di lantai
def hq(name,lx,lz,w,d,h,tone='Trunk',base=None,yaw=0): x,z=H(lx,lz); b0=F if base is None else base; return I.rock(x,z,w,d,b0+h,HY+yaw,tone,name,b0-.5)
def over(name,lx,lz,w,h,d,y,yaw=0,ramp=True,tone='CanvasDark'): x,z=H(lx,lz); return I.add(name,(w,h,d),(x,y,z),'Ramp' if ramp else None,HY+yaw,tone)
E,V=48.1,91.1; PH=10.4                                    # pagar rapat ke bibir teras: tidak ada strip di luarnya
def wall(ax,at,*spans):
    for a,b in spans:
        n=max(round((b-a)/34),1)
        for i in range(n):
            m=a+(b-a)*(i+.5)/n; l=(b-a)/n
            hq('Palisade',*((m,at) if ax=='x' else (at,m)),*((l,2) if ax=='x' else (2,l)),PH+.12*(i%2))
wall('x',-V,(-48.8,-4.5),(12.5,48.8)); wall('x',V,(-48.8,48.8))
wall('z',-E,(-89.8,-39),(-29,22),(38,89.8)); wall('z',E,(-89.8,-20),(-2.9,89.8))
wall('x',-2,(-46.8,-10),(9,46.8))                         # pagar dalam: halaman | pelataran
# --- jembatan
hx,hz=H(-48.4,30); rx=-58+43*math.cos(math.radians(5))+14*math.sin(math.radians(5))
I.add('Bridge',(hx-rx+3.4,.9,13),((hx+rx)/2,F-.55,hz),None,0,'HullDark')                    # gerbang belakang -> Beacon Hill (Y 6,35)
ex,ez=H(47.6,-12.5); I.add('Bridge',(124.6-ex+2.4,.9,12),((124.6+ex)/2,7.05,ez),None,0,'HullDark')   # Watchtower Hill -> panggung (Y 7,95)
pf=hq('Platform',40.6,-11.4,18,17.2,1.8,'HullDark'); I.ramp(pf,'-x',0,14,F)
# --- halaman: bengkel, armory, lonceng, peti
def shed(name_y,lx,lz,w,d,eave,rise,posts):
    for px in (-w/2+1.6,w/2-1.6):
        for pz in (-d/2+1.6,d/2-1.6):
            if (px>0,pz>0) in posts: hq('Post',lx+px,lz+pz,1.8,1.8,eave)
    for q in (-1,1): over('ShedRoof',lx,lz+q*d/4,w,rise,d/2,F+eave,0 if q<0 else 180)
ALL={(a,b) for a in (True,False) for b in (True,False)}
shed('forge',-35.3,-14.3,23,22,12.5,6,ALL)
hq('Hearth',-36,-6.4,8,6.8,9.2,'RockDark'); hq('Workbench',-45.2,-14.5,3.2,9,8.8)
AX,AZ=38.8,-81.8
hq('Armory',AX,AZ-7,16,2,11.5,'HullDark')['Label']='Locked Armory'; hq('Armory',AX,AZ+7,16,2,11.5,'HullDark'); hq('Armory',AX+7,AZ,2,12,11.5,'HullDark')
for q in (-1,1): hq('Armory',AX-7,AZ+q*4.4,2,3.2,11.5,'HullDark')
hq('ArmoryDoor',AX-7,AZ,1,5.6,8.6,'Rock'); over('ArmoryRoof',AX,AZ,17.4,1,17.4,F+11.6,ramp=False)
hq('BellFrame',14.5,-5.6,6,5.2,9.4); hq('LogPile',-38.8,-84.2,16,9.6,9.2); hq('Crates',-31,-60,7.5,7.5,8.9,'HullDark',yaw=14); hq('Crates',30,-42,7,8,8.9,'HullDark',yaw=-20)
for lx,lz,yaw in ((-15,-86.4,0),(21,-86.4,0),(-43.4,-70,90),(43.4,-52,-90),(43.4,54,-90)): hq('Cannon',lx,lz,4.4,7,8.9,'HullDark',yaw=yaw)   # moncong menembus pagar
# --- pelataran: balai Kapten, barak, rak senjata
WH=14
for a,b in ((-26,-7),(7,26)): hq('HallWall',(a+b)/2,57,b-a,2,WH,'Trunk')
for s in (-1,1):
    for a,b in ((58,65.5),(74.5,89.8)): hq('HallWall',s*25,(a+b)/2,2,b-a,WH,'Trunk')
hq('HallWall',0,88.8,48,2,WH,'Trunk')['Label']="Captain's Hall"
for q in (-1,1): over('HallRoof',0,72.8+q*9.5,57,9,19,F+WH+.2,0 if q<0 else 180)
for l,w,h in ((56.2,34.8,4.1),(55.4,26.8,7.3),(54.6,16,9.4)): over('HallCore',0,72.8,l,h,w,F+WH+.2,ramp=False)   # isi pejal lambung: kamera & pemain tidak masuk ke atap
over('HallCore',32.8,72.8,7,6,20,F+WH+.2,ramp=False)   # haluan
hq('GemShrine',0,85.2,7,5.2,9.4,'HullDark'); hq('WarTable',-15.5,84.4,10,6.8,8.8,'HullDark'); hq('Crates',17.5,84.0,12,6.4,8.9,'HullDark')
shed('barrack',36.3,23,21,32,12,6,{(False,True),(False,False)}); hq('Bunks',44,23,5.6,28,8.9,'HullDark')
hq('WeaponRack',-28,.7,16,3.4,8.8); hq('LogPile',-41.6,83.6,10.4,12.4,9.2)
# --- menara & kurungan di kakinya: tiang = sudut kurungan
TX,TZ,TY,TB=153,-6,-12,7.8
def tw(name,lx,lz,w,d,h,tone='Trunk',y=TB): x,z=turn(TX,TZ,TY,lx,lz); return I.rock(x,z,w,d,y+h,TY,tone,name,y-.5)
for a in (-1,1):
    for b in (-1,1): tw('Post',a*7,b*7,2.2,2.2,35)
tw('Cage',7,0,1,11.8,9,'Rock'); tw('Cage',0,7,11.8,1,9,'Rock'); tw('Cage',0,-7,11.8,1,9,'Rock')
for q in (-1,1): tw('Cage',-7,q*4.35,1,3.1,9,'Rock')
tw('CageDoor',-7,0,1,5.6,8.6,'RockDark')
for y,s in ((9.6,17),(33.6,20)): x,z=turn(TX,TZ,TY,0,0); I.add('TowerDeck',(s,1,s),(x,TB+y,z),None,TY,'HullDark')
I.blocks[-1]['Label']='Watchtower'
for q in (-1,1): x,z=turn(TX,TZ,TY,0,q*5.5); I.add('ShedRoof',(22,7,11),(x,TB+44,z),'Ramp',TY+(0 if q<0 else 180),'CanvasDark')
# --- kawasan: tumpukan kayu, peti, rak ikan, perahu, gubuk terbuka
def stand(name,x,z,w,d,y,h=8.9,tone='HullDark'): b=I.height(x,z); return I.rock(x,z,w,d,b+h,y,tone,name,b-.6)
for a in ((-134,-110,20,9,14),(-112,-116,18,9,6),(-90,-84,9,17,12),(-141,-86,9,14,2),(-60,-128,17,8,-24)): stand('LogPile',*a,9.1,'Trunk')
stand('SawRack',-112,-78,13,6,9); stand('Crates',128,-126,9,8,-9); stand('Crates',94,-106,8,10,12); stand('BoatRack',112,-131,20,8,-9)
stand('FishRack',104,112,14,3.6,8); stand('FishRack',134,120,3.6,14,20); stand('Crates',148,90,8,8,-14); stand('Crates',-132,122,9,8,-20)
def hut(x,z,y,w,d,eave,rise):
    b=I.height(x,z)
    for px in (-w/2+1.6,w/2-1.6):
        for pz in (-d/2+1.6,d/2-1.6): X,Y=turn(x,z,y,px,pz); I.rock(X,Y,1.8,1.8,b+eave,y,'Trunk','Post',b-.5)
    for q in (-1,1): X,Y=turn(x,z,y,0,q*d/4); I.add('ShedRoof',(w,rise,d/2),(X,b+eave,Y),'Ramp',y+(0 if q<0 else 180),'CanvasDark')
hut(122,92,8,22,18,11.5,5.5); hut(-112,98,-8,22,16,11,5)
stand('Hearth',122,85.6,7,4.4,8,9,D)
for x,z,w,y in ((-126,84,16,-8),(-88,122,14,14),(-140,112,13,78),(-84,92,12,74)): stand('Palisade',x,z,w,2,y,9.6,'Trunk')   # rintangan Beach Post
for x,z,w,d,y in ((-100,116,11,2,30),(-92,106,2,10,12),(-104,-104,2,11,14),(-124,-92,11,2,-20),(98,96,11,2,34),(112,-104,10,2,24),(24,124,11,2,-30),(4,134,2,10,24),(-24,-108,10,2,8),(-60,-44,12,2,24),(-108,38,2,11,10),(166,30,2,10,12)):
    b=I.height(x,z); I.rock(x,z,w,d,b+.95,y,'Trunk','CampLog',b-.5)
# --- lantai hutan di sela kawasan
for x,z,w,d,h,y in ((-66,-92,30,34,.7,6),(38,-128,40,30,.6,-6),(-150,-42,40,44,.65,-7),(-152,4,32,36,.8,6),(-142,60,42,34,.55,8),(-52,90,44,34,.75,-6),(-38,124,24,26,.5,7),(66,128,34,28,.65,6),
    (160,64,36,30,.7,-8),(128,58,30,22,.55,6),(158,-74,38,30,.6,7),(122,-74,28,24,.75,-6),(-22,-74,34,34,.55,-5),(4,-96,24,16,.8,9),(-26,66,20,22,.6,5),(-160,-130,24,26,.5,-12),(158,-128,26,30,.7,10),(162,134,28,24,.5,-14),(-158,138,26,26,.6,12),(86,142,24,18,.8,-9),(-72,142,34,16,.6,5),(-6,-60,16,20,.8,-9),(-4,-28,15,26,.6,7),(-118,-54,24,22,.85,8),(-6,88,18,24,.65,-7)): I.pad(x,z,w,d,h,y)
# --- batu: puncak lepas dengan sela pandang
for x,z,w,d,t,y,c in ((-164,-50,12,13,19,18,D),(-40,-70,9,10,16,-20,'Rock'),(80,-134,11,10,18,14,D),(168,-114,12,11,20,-16,'Rock'),(166,58,11,12,18,22,D),(-20,101,11,10,17,-12,'Rock'),(-148,40,12,11,17,25,'Rock'),(56,122,9,9,15,-18,D),(-168,-122,10,12,16,10,'Rock'),(126,64,8,9,14,-24,'Rock'),(-88,-52,9,8,15,28,D),(-85,142,9,10,14,8,D)): I.rock(x,z,w,d,t,y,c,'Peak')
for x,z,w,d,y in ((-80,46,8,7,14),(-21,0,7,7,-18),(-92,-12,8,7,12),(-2,-128,6,6,30)): b=I.height(x,z); I.rock(x,z,w,d,b+9.2,y,D,'Boulder',b-.6)
# --- pohon pinus: (x, z, ukuran, jenis)
TT,TW_,TYG='PineTall','PineTwin','PineYoung'; KIND=[]
for i,(x,z,s,kind) in enumerate(((-74,-98,1.05,TT),(-58,-84,.92,TT),(-66,-108,1.0,TYG),(-148,-118,1.08,TT),(-84,-116,.94,TT),(-144,-74,1.0,TW_),(-88,-131,1.1,TYG),(30,-126,1.0,TT),(46,-136,.9,TT),(40,-118,1.05,TYG),(-40,-132,.98,TT),(6,-108,.9,TW_),(-38,-106,1.0,TYG),
    (-160,-34,1.06,TT),(-146,-28,.93,TT),(-140,-52,1.12,TYG),(-162,25,1.0,TT),(-146,-11,.88,TYG),(-114,46,.95,TT),(-113,-3,1.0,TT),(-156,66,1.04,TT),(-134,54,.9,TT),(-128,68,1.05,TYG),(-60,84,1.07,TT),(-44,80,.94,TT),(-64,100,.9,TW_),(-46,104,1.08,TYG),
    (-94,50,.92,TT),(-24,46,.9,TW_),(-92,-24,.96,TT),(-30,-14,1.0,TYG),(-32,-52,.95,TT),(-80,-44,1.05,TYG),(-46,127,1.02,TT),(-10,136,.9,TYG),(38,136,1.05,TT),(-8,122,.93,TT),(28,140,1.0,TYG),(72,134,.97,TT),(62,140,1.1,TYG),(84,146,.9,TT),
    (152,68,1.03,TT),(172,66,.9,TT),(160,76,1.05,TYG),(138,60,.95,TW_),(96,84,.98,TT),(150,118,1.06,TT),(92,122,1.0,TYG),(164,-70,1.0,TT),(148,-80,.92,TT),(128,-72,1.04,TT),(114,-80,1.0,TYG),(172,34,.95,TT),(134,34,1.0,TYG),(136,-42,.9,TT),(174,-44,1.0,TYG),
    (86,-126,1.03,TT),(136,-104,.94,TT),(66,-124,1.05,TYG),(162,-134,1.05,TT),(152,-118,.9,TW_),(166,138,1.0,TT),(154,130,1.08,TYG),(-162,142,1.05,TT),(-150,132,.92,TT),(-164,-136,.96,TT),(-20,-68,1.0,TT),(-30,-84,.9,TT),(-10,-82,1.05,TYG),(-28,72,.95,TT),(-138,-10,.9,TW_),(-134,130,1.0,TYG),(-80,86,.95,TT))):
    b=I.height(x,z); w,h=dict(PineTall=(2.4,33),PineTwin=(3.0,8.6),PineYoung=(1.2,16))[kind]; yaw=(i*137)%360
    I.add('TreeTrunk',(round(w*s,2),max(h*s,8.6)+.5,round(w*s,2)),(x,b-.5,z),None,yaw,'Trunk'); KIND.append((kind,s,yaw,b))
# --- titik isi (urutan = kontrak: World_and_Enemies 2 "Raider Outpost")
def at(*q): return [(round(x,2),round(I.height(round(x,2),round(z,2)),3),round(z,2)) for x,z in q]
one=lambda x,z: dict(Position=at((x,z))[0])
FL=lambda lx,lz: dict(Position=(round(H(lx,lz)[0],2),F,round(H(lx,lz)[1],2)))   # lantai markas, juga di bawah atap
cd=turn(TX,TZ,TY,-10.5,0)
I.groups['Places']={'Beacon':dict(Position=(-60,11.6,16)),'Arrival':one(-30,-148),'GemStand':FL(0,80),'WarTable':FL(-15.5,79),'ArmoryDoor':FL(AX-11,AZ),'ArmoryHammer':FL(AX+3,AZ-3),'ArmoryTool':FL(AX+3,AZ+3),'Bell':FL(14.5,-10.5),'CageDoor':one(*cd),'Flag':one(*turn(TX,TZ,TY,-3,-11.5))}
I.points('Enemy','E',at(*[H(*p) for p in ((-9,-54),(9,-56),(0,-45),(-13,-40),(13,-44),(-5,-65),(5,-34), (0,75),(-9,70),(9,70),(0,64),(-10,44),(10,44),(0,36),(-20,48),(20,48))],
    (137,-14),(138,4),(146,14),(158,14),(145,-26), (-122,-98),(-104,-92),(-114,-106),(-98,-102), (-116,112),(-97,99),(-126,101)))
I.points('Tool','T',at((-16,-120),(-124,-82),(-76,34),(164,-22),(110,98),(120,-114),(-118,118),(22,132),H(-20,30)))
I.points('Container','C',at(H(-40,-52),H(22,-80),H(-4,-78),H(-38,12),H(20,68),H(-38,72),(162,10),(140,-44),(-100,-112),(-134,-98),(-92,98),(-128,96),(102,-120),(124,-104),(136,98),(112,118),(-78,2),(-40,36),(8,126),(-30,-122)))
I.points('Mark','M',at((-152,-20),(-54,92),(66,132),(160,-80),(36,-122),(-144,62)))
I.points('Guard','G',at((TX,TZ),H(-33,-17)))
# --- tanaman bawah: di kaki pohon & batu, lalu di pinggir kawasan
MIX=(('PineBerry','PineGrass','PineGrass'),('PineGrass','PineBerry','PineGrass','PineBerry'),('PineGrass','PineGrass'))
TR=[b for b in I.blocks if b['Name']=='TreeTrunk']
SPOTS=[(b['Position'][0]+u,b['Position'][2]+v,5,3) for i,b in enumerate(TR) if i%4!=3 for u,v in (((6,3),(-4,-6),(3,7))[i%3],)]+[(-136,-118,6,3),(-84,-92,6,3),(-140,-100,5,3),(-40,-116,5,3),(10,-124,5,3),(86,-112,5,3),(136,-122,6,3),(142,-108,5,3),(94,98,6,3),(150,104,6,3),(140,78,5,3),(-12,136,5,3),(40,126,5,3),(-136,92,5,3),(-80,112,6,3),(-114,128,5,3),
    (-98,34,6,3),(-100,-2,5,3),(-88,30,5,3),(-26,30,5,3),(-30,2,5,3),(-84,-10,5,3),(-48,48,5,3),(-74,44,5,3),(-40,-30,5,3),(130,-30,5,3),(166,18,5,3),(128,14,4,2),(174,8,5,3),(172,-20,5,3)]+[(*H(*p),4,2) for p in ((-42,-70),(42,-56),(-20,-86),(44,48),(-42,46),(42,62),(-34,60))]
for x,z,r,n in SPOTS: I.cluster(x,z,r,n,MIX[int(abs(x*5+z*3))%3])
KEEP=[b for b in I.blocks if b['Name'] in ('Peak','Boulder','Palisade','Post','Armory','HallWall','LogPile','CampLog','Crates','Hearth','Workbench','BellFrame','Bunks','WeaponRack','SawRack','BoatRack','FishRack','Bridge','Platform','Cage','Cannon')]
near=lambda x,z:[I.height(x+u,z+v) for u,v in ((2.4,0),(-2.4,0),(0,2.4),(0,-2.4))]
I.decor[:]=[d for d in I.decor for x,y,z in (d['Position'],) if not any(I.inside(x,z,b,1.9) for b in KEEP) and min(near(x,z))>y-.35]
I.decor[:]=[d for d in I.decor if all((d['Position'][0]-b['Position'][0])**2+(d['Position'][2]-b['Position'][2])**2>(2.2 if k[0]==TYG else 3.4)**2 for b,k in zip(TR,KIND))]
for b,(kind,s,yaw,y) in zip(TR,KIND): I.decor.append(dict(Name=kind,Position=(b['Position'][0],round(y-.05,2),b['Position'][2]),Yaw=yaw,Scale=s))
for x,z,yaw,s in ((-60,-100,70,1.0),(-150,-46,130,.95),(-56,96,20,1.05),(168,-66,75,.9),(134,54,150,.9),(70,124,40,1.0)): I.plant('PineLog',x,z,s,yaw)
def report():
    bad=[]; P=lambda g:[(k,v['Position']) for k,v in I.groups[g].items()]; E_=P('Enemy')
    zone=lambda i:next(n for n,k in enumerate((7,16,21,25,28)) if i<k)
    for i,(a,p) in enumerate(E_):
        for j,(b,q) in enumerate(E_):
            d=math.hypot(p[0]-q[0],p[2]-q[2])
            if i<j and zone(i)!=zone(j) and d<60: bad.append(f'{a}-{b}: beda kelompok hanya {d:.0f} stud')
    walk=I.walk_from(-60,16); c=lambda p:walk.get((round(p[0]/2),round(p[2]/2)),1e9)
    print('jalan ke Beacon (detik):',' '.join(f'{k}={c(p)/16:.1f}' for g in ('Places','Tool','Enemy') for k,p in P(g)))
    for name,(x,z),want in (('halaman',H(0,-48),22),('pelataran',H(-4,28),20)):
        r=next((r-1 for r in range(3,60) if any(abs(I.height(x+math.cos(t/24*math.pi)*r,z+math.sin(t/24*math.pi)*r)-F)>.2 for t in range(48))),60); print(name,'kosong sampai jari-jari',r)
        if r<want: bad.append(f'{name}: arena hanya jari-jari {r}')
    print('tanaman',len(I.decor)); print('\n'.join(bad)); return bad
if __name__=='__main__':
    I.far=20   # Tipe 2: pantai -> Beacon 10-18 detik (Island_SOP 3); sisi timur sampai 20 karena memutari markas
    bad=I.check()+report()
    if '--write' in sys.argv and (not bad or '--force' in sys.argv): I.write('RaiderOutpost')
