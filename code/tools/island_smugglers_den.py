# Denah awal Smuggler's Den (T2_SmugglersDen). Dari code/: python tools/island_smugglers_den.py --write [--map peta.png]
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
# Bentuk (Island_SOP 2.3 & 6): bukit hutan di tengah pulau (tebing atas 13-19,5) dibelah satu ngarai berkelok. Mulutnya di pantai barat,
# ujung buntunya di tengah-timur, jadi semua sisi luar tetap teras yang turun ke pantai. Dari mulut ke ujung: River Landing (arena
# pertama) -> leher ngarai di bawah lambung kapal -> The Hideout (arena utama) & gudang Gem. Tiga jalan ke arena utama:
# dasar sungai (barat), jalan tebing batu di dinding utara, jembatan kapal + balkon kayu di dinding selatan.
# User 2026-12-27: lembahnya kurang tinggi; tebing atas, kapal, dan teras tengah naik (UP, MIDUP).
# Musuh tidak pernah di atas / di bawah jembatan. Tiga gudang quest "Double Cross" + kemah guard ada di empat penjuru luar.
import math, random, re, sys; sys.path.insert(0,'tools')
from island_floors import Floors, flood, node
from island_kit import SCALES
ABOVE=('ShedRoof','HallRoof','HallCore','Yard','Sail')   # di atas kepala: bukan lantai
SHIP=('Bridge','Keel','HullRib','Mast')                    # kapal di atas ngarai: ada lantai lain di bawahnya
class Den(Floors):
    ground=0; open=SHIP
    def solid(s): return [b for b in super().solid() if b['Name'] not in ABOVE]
    def unreachable(s): return [q for q in super().unreachable() if not covered(q)]
    cells=None
    def _height(s,x,z):   # sama dengan Island._height, tetapi hanya balok di petak 16 stud itu yang dihitung (3x lebih cepat)
        key=(len(s.blocks),s.upper)
        if s.cells is None or s.cells[0]!=key:
            grid={}
            for b in s.solid():
                r=math.hypot(b['Size'][0],b['Size'][2])/2; q=b['Position']
                for i in range(math.floor((q[0]-r)/16),math.floor((q[0]+r)/16)+1):
                    for j in range(math.floor((q[2]-r)/16),math.floor((q[2]+r)/16)+1): grid.setdefault((i,j),[]).append(b)
            s.cells=(key,grid)
        top=0 if abs(x)<s.w/2 and abs(z)<s.d/2 else -99
        for b in s.cells[1].get((math.floor(x/16),math.floor(z/16)),()):
            if s.inside(x,z,b): top=max(top,s.surface(b,x,z))
        return top
W,Z=370,318; I=Den(W,Z); D='RockDark'
def turn(x,z,y,lx,lz): a=math.radians(y); return x+lx*math.cos(a)+lz*math.sin(a), z-lx*math.sin(a)+lz*math.cos(a)
# --- pantai: 3 tingkat pasir (0, -1, -2), beda 1
LOW,MID=-2.0,-1.0; TILT=(7,-5,4,-8,6,-4,8,-6)
for side in range(4):
    span,edge=((W,Z/2),(Z,W/2))[side%2]; n=round(span/36); q=span/n
    for i in range(n):
        t=-span/2+q*(i+.5)+(4,-2,0,-4)[(i+side)%4]; low=(i+side)%2==0; k=TILT[(i*3+side*5)%8]
        def put(out,w,d,top):
            x,z=((t,-(edge+out)),(edge+out,t),(-t,edge+out),(-(edge+out),-t))[side]
            I.shore(x,z,*((w,d) if side%2==0 else (d,w)),top,k)
        far=(6,1,4,0,7)[(i*2+side*3)%5]; put(far,38,20,MID if low else 0)
        if low: put(far+12,28,14,LOW)
for x,z,w,d,y in ((184,-158,38,28,-38),(183,158,40,26,37),(-184,158,36,30,-44),(-185,-157,40,26,36)): I.rock(x,z,w,d,MID,y,'Sand','Shore',-14.4)
# --- tebing atas: utara barat (Beacon), utara timur, timur (penutup ujung ngarai), selatan timur, selatan barat
UP,MIDUP=7,3.5   # kenaikan tebing atas + kapal, dan teras tengah (stud); samakan UP dengan LIFT di island_extra_SmugglersDen.py
NW=I.terrace(-54.6,-27,96,74,16+UP,15); BH=I.terrace(-65.5,-35.5,50,46,19.4+UP+1,13,'Beacon Hill')
NE=I.terrace(46,-65,128,62,13+UP,-3); EE=I.terrace(118.5,10,41,122,13.9+UP,5); SE=I.terrace(60,72,112,52,13.3+UP,-5)
SW=I.terrace(-19.3,57.6,80,56,15.5+UP,18,'South Rim')
SP=I.terrace(122,-6,26,40,18.2+UP-2.8,-6,'Spring Rock')
NB=I.terrace(4,-24,24,26,13.2+UP,6)                          # pangkal jalan tebing
# --- teras tengah & rendah di sekeliling bukit
NWW=I.terrace(-114,-6,50,48,9+MIDUP,8); SWW=I.terrace(-84,98,72,42,9.4+MIDUP,9)
NM=I.terrace(-64,-82,84,52,9.6+MIDUP,11); I.terrace(-20,-76,42,38,4.8,-6); NA=I.terrace(36,-107,120,54,3.9,-4,'North Slope')
EA=I.terrace(146,8,62,108,3.8,7,'East Slope'); SA=I.terrace(16,107,142,66,3.7,5,'South Slope')
# --- kawasan luar: tiga gudang & kemah guard, ukuran dan letaknya sengaja tidak seimbang
S1=I.terrace(-122,-112,72,58,3.2,-9,'Cloth Stash'); S2=I.terrace(138,-98,64,60,2.8,10,'Timber Stash')
S3=I.terrace(112,124,72,50,3.0,-7,"Fisher's Stash"); G=I.terrace(-150,112,50,48,2.4,8,"Turncoat's Camp")
# --- jalan tebing utara: teras batu di dinding ngarai (LEDGE)
LEDGE,BALC=9.0,12.0   # jalan tebing & balkon
LN=I.terrace(31,-28,40,15.4,LEDGE,-3,'Ledge Road')
R=[]
for b,s,o,w,y in ((NW,'-x',-10,14,9+MIDUP),(NW,'-z',8,14,9.6+MIDUP),(NW,'+x',-14,13,13+UP),(BH,'+x',-9,13,16+UP),(BH,'-z',-6,13,16+UP),(BH,'+z',8,12,16+UP),
    (NE,'-z',-12,16,3.9),(NE,'-z',28,14,3.9),(EE,'+x',8,15,3.8),(EE,'+x',-32,14,3.8),(SE,'+z',12,16,3.7),(SE,'+x',4,14,0),(SW,'+z',-2,15,3.7),(SW,'+x',12,12,13.3+UP),(SP,'+z',0,11,13.9+UP),(SP,'-z',0,11,13.9+UP),
    (NWW,'-x',4,16,0),(NWW,'-z',-6,14,0),(SWW,'-x',2,16,0),(SWW,'+z',-14,15,0),(SW,'-x',14,13,9.4+MIDUP),
    (NM,'-z',14,15,0),(NM,'-x',-2,13,3.2),(NA,'-z',-34,16,0),(NA,'-z',20,16,0),(NA,'+x',-6,13,2.8),
    (EA,'+x',-26,16,0),(EA,'+x',24,16,0),(EA,'-z',4,13,2.8),(EA,'+z',4,13,3.0),(SA,'+z',-36,16,0),(SA,'+z',14,16,0),(SA,'-x',6,13,0),
    (S1,'-z',-10,16,0),(S1,'-x',6,16,0),(S1,'+z',-16,14,0),(S1,'+x',-14,13,0),(S2,'-z',8,16,0),(S2,'+x',-6,16,0),(S2,'-x',-14,13,0),
    (S3,'+z',-8,16,0),(S3,'+x',4,16,0),(S3,'-x',12,13,0),(G,'-x',-4,16,0),(G,'+z',6,15,0),(G,'-z',8,15,0),(G,'+x',6,13,0),
    (NB,'+x',-2,16.4,LEDGE),(LN,'+x',0,14,0)): R.append(I.ramp(b,s,o,w,y))
# --- balkon kayu di dinding selatan (BALC), pejal sampai tanah; tanjakannya papan
wood=lambda x,z,w,d,top,y,name='Platform',tone='HullDark',label=None: I.add(name,(w,top+2,d),(x,-2,z),None,y,tone,label)
GAL=wood(33,37,50,18,BALC,-5,label='Balcony'); I.ramp(SW,'+x',-6,12,BALC,'HullDark'); I.ramp(GAL,'+x',0,14,0,'HullDark')
NEST=wood(-77,21.5,24,11,7.0,15,label="Lookout Shelf"); I.ramp(NEST,'-x',0,11,0,'HullDark')   # rak kayu di dinding utara River Landing
for q in R:
    if q['Position'][0]>12 and -36<q['Position'][2]<-18 and q['Position'][0]<62: e=I.flank(q,.4,.6,False) if q['Position'][1]==0 else None   # di arena utama: bukit tipis
    elif 116<q['Position'][0]<142 and 60<q['Position'][2]<95: e=I.flank(q,.5,.8,False)   # di belakangnya gudang ketiga
    else: e=I.flank(q,ledge=False)
    if e and '-v' in sys.argv: print('sisi tanpa bukit',q['Position'],e)
# --- kapal melintang: geladak = jembatan. Sumbu kapal = +lz (utara -> selatan), tegak lurus leher ngarai
SX,SZ,SY,DK=-24,15.6,16.5,16.4+UP; S=lambda lx,lz: turn(SX,SZ,SY,lx,lz)
def ship(name,lx,lz,w,h,d,y,yaw=0,tone='HullDark',shape=None): x,z=S(lx,lz); return I.add(name,(w,h,d),(x,y,z),shape,SY+yaw,tone)
ship('Bridge',0,0,19,1.4,45,DK-1.4,tone='Hull')['Label']='Shipwreck Bridge'
ship('Keel',0,0,17,3.6,27,DK-5.05); ship('Keel',0,0,11,2.6,26.6,DK-7.6)
for lz,l in ((-14.5,16),(9.5,25)): ship('HullRib',-9.2,lz,1.6,9.8+(lz>0)*.5,l,DK-.6)     # lambung barat masih utuh, satu celah untuk mengintip
for lz in (-13,-4,5,14): ship('HullRib',9.0,lz,1.4,9.4+(lz*7%3),1.8,DK-.6)               # sisi timur jebol: gading-gading, pandangan ke The Hideout
for s in (-1,1):   # buritan tinggi (utara) berpintu lebar, haluan meruncing (selatan); keduanya di atas tebing
    ship('HullWall',s*9.6,-31,1.8,13.8+s*.4,17,15.4+UP); ship('HullWall',s*7.7,-40,5.6,18.4+s*.3,1.8,15.4+UP,tone='Hull')
ship('Yard',0,-40,9.8,7.6,1.6,DK+10,tone='Hull')
ship('HullWall',-6.0,31,1.8,10.4,19,15.0+UP,-19); ship('HullWall',4.0,37.5,1.8,9.8,7.5,15.0+UP,24); ship('HullWall',-1.6,41,2.4,17,3,15.0+UP,tone='Trunk')   # sisi timur haluan bolong = jalan keluar
ship('Yard',-1.6,50,1.6,1.6,21,DK+11.5,tone='Trunk')                                      # cucur
ship('Mast',0,-9,2.8,66,2.8,DK-.6,tone='Trunk'); ship('Mast',0,10,2.2,36,2.2,DK-.6,tone='Trunk')
ship('Yard',0,-9,34,1.6,1.6,DK+56,tone='Trunk'); ship('Sail',-1.5,-7.3,27,24,.6,DK+32,tone='Canvas')
ship('Yard',0,10,24,1.2,1.2,DK+29,8,'Trunk'); ship('Sail',2,11.4,15,13,.5,DK+16,8,'Canvas')
# --- bangunan: dinding papan bekas kapal, muka di -lz terbuka lebar
def house(x,z,y,w,d,h,door,rise,label=None,roof='CanvasDark',name='ShedRoof'):
    b=I.height(x,z); p=lambda n,lx,lz,a,c,t: (lambda q: I.rock(q[0],q[1],a,c,b+t,y,'HullDark',n,b-.5))(turn(x,z,y,lx,lz))
    p('HallWall',0,d/2-1,w,2,h+.3)
    for s in (-1,1): p('HallWall',s*(w/2-1),-1,2,d-2,h); k=(w-door)/2; p('HallWall',s*(w/2-k/2),-d/2+1,k,2,h+.15) if k>2.2 else None
    for s in (-1,1): X,Y=turn(x,z,y,0,s*(d/4+.75)); I.add(name,(w+4,rise,d/2+1.5),(X,b+h+.2,Y),'Ramp',y+(0 if s<0 else 180),roof)
    if label: I.blocks[-1]['Label']=label
    return b
def stand(name,x,z,w,d,y,h=8.9,tone='HullDark'): b=I.height(x,z); return I.rock(x,z,w,d,b+h,y,tone,name,b-.5)
def hut(x,z,y,w,d,eave,rise,roof='CanvasDark'):
    b=I.height(x,z)
    for px in (-w/2+1.4,w/2-1.4):
        for pz in (-d/2+1.4,d/2-1.4): X,Y=turn(x,z,y,px,pz); I.rock(X,Y,1.6,1.6,b+eave,y,'Trunk','Post',b-.5)
    for q in (-1,1): X,Y=turn(x,z,y,0,q*d/4); I.add('ShedRoof',(w,rise,d/2),(X,b+eave,Y),'Ramp',y+(0 if q<0 else 180),roof)
HX,HZ,HY=86,5,87; H=lambda lx,lz: turn(HX,HZ,HY,lx,lz)     # gudang Gem: muka ke barat, punggung rapat ke tebing timur
house(HX,HZ,HY,36,26,14,18,8,'Gem Warehouse','HullDark','HallRoof')
stand('GemShrine',*H(0,8.6),7,4.6,HY); stand('Crates',*H(-12.4,7.6),7,6.4,HY); stand('Crates',*H(12.6,7.8),6.6,6,HY)
C1,C2,C3=(-125,-107,38),(126,-90,-44),(108,117,-158)   # muka terbuka ke laut: isinya terlihat dari kapal
house(*C1,24,20,12,13,6,None,'Canvas'); house(*C2,22,18,11.5,13,7); house(*C3,26,18,11,16,5.5,None,'HullDark')
CP=(-156,116,8+200); hut(*CP,18,14,10.5,5,'Canvas')
# --- isi arena, semuanya di pinggir
hut(-107,72.5,9,20,11,11,5); stand('Crates',-84,74.5,8,7,9); stand('LogPile',-125,28,13,8,8,9.1,'Trunk'); stand('BoatRack',-130,70,18,7,9)
hut(46,41,-5,16,8,10,3.5); hut(-71,22.6,15,11,7.4,9.5,3.5,'Canvas')   # gubuk di balkon & rak: markas menempel di dua dinding
stand('WeaponRack',84,25.4,14,3.2,-3); stand('Crates',89,44,8,8,-5); stand('LogPile',80,-27.2,10,8,-3,9.1,'Trunk')
stand('Crates',-104,-124,8,7,12); stand('LogPile',-98,-127,15,8,20,9.1,'Trunk'); stand('LogPile',122,-118,17,8,24,9.1,'Trunk'); stand('SawRack',163,-82,12,5,100)
stand('FishRack',86,130,3.6,14,-20); stand('Crates',-130,122,7,7,30); stand('Crates',-13,-127,8,7,6)
for x,z,w,d,y in ((-140,-104,10,2,24),(-138,110,2,9,14),(156,-116,2,10,-20),(134,108,10,2,18),(-14,-112,11,2,14),(-34,116,2,11,30),(173.5,22,2,10,16),(-129,6,10,2,-24),(60,76,10,2,12),(-30,-104,2,9,18)):
    b=I.height(x,z); I.rock(x,z,w,d,b+.95,y,'Trunk','CampLog',b-.5)
# --- lantai hutan & rumput dasar ngarai; sela pasirnya = sungai & jalan
for x,z,w,d,h,y in ((-150,32,34,20,.6,6),(-150,78,36,22,.7,-7),(-100,30,30,15,.55,9),(-94,55,40,14,.65,-8),(-44,33,24,9,.6,18),(-6,2,26,9,.7,14),(34,-8,44,16,.6,-4),(42,20,40,12,.75,5),(80,-23,20,12,.55,4),(80,33,26,14,.7,-6),
    (-164,-20,30,46,.65,6),(-160,-66,34,34,.8,-8),(-170,-124,24,40,.55,7),(-66,-134,46,34,.7,5),(-14,-138,44,26,.6,-6),(44,-142,48,24,.75,4),(94,-138,38,28,.55,-9),(170,-134,24,34,.7,10),
    (174,-52,20,34,.6,-6),(172,0,20,42,.8,5),(168,62,30,40,.65,-9),(166,118,26,38,.55,8),(58,146,46,20,.7,-5),(-4,146,42,18,.6,6),(-54,136,46,30,.8,-7),(-104,134,40,30,.65,8),(-160,150,30,16,.75,5),(-128,-58,24,34,.6,10),(84,-104,22,22,.65,8)): I.pad(x,z,w,d,h,y)
# --- sungai dangkal: mata air di Spring Rock -> tepi utara arena utama -> leher ngarai -> mulut barat. Hanya tampilan
RIVER=[(97,-23),(76,-14),(58,-11),(34,-13),(16,-5),(-2,8),(-24,15),(-46,25),(-66,38),(-88,43),(-112,42),(-134,50),(-156,56),(-178,55),(-202,60)]
for i,((x,z),(u,v)) in enumerate(zip(RIVER,RIVER[1:])):
    L=math.hypot(u-x,v-z); I.add('Stream',(6.4-.6*(i%2)+i*.12,.86+.12*(i%2),L+3.4),((x+u)/2,0,(z+v)/2),None,math.degrees(math.atan2(u-x,v-z)),'Water')
I.add('Stream',(7,14.4+UP,1.2),(99.2,.3,-23),None,95,'Water')   # air terjun di dinding ujung
# --- batu: pilar lepas di bibir tebing (sela pandang di antaranya) + batu pelindung di arena
for x,z,w,d,t,y,c in ((-92,13,11,12,25,20,'Rock'),(-61,54,11,11,27,8,'Rock'),(102,-38,14,13,29,12,'RockLight'),(101,43,12,14,25,-18,'Rock'),(110,-26,10,11,34,-8,'Rock'),
    (-18,-58,11,12,28,16,'RockLight'),(38,-88,11,10,23,-12,'Rock'),(134,46,11,11,23,20,'Rock'),(28,95,12,10,20,10,'RockLight'),(-52,84,10,11,25,-16,'Rock'),(-134,-24,10,11,19,14,'Rock'),
    (-116,-62,11,10,17,-20,D),(160,-60,10,12,15,18,D),(78,142,10,10,14,-22,D),(-118,108,11,10,18,26,D),(-172,-86,10,9,13,12,D)): I.rock(x,z,w,d,t+(UP if t>=20 else MIDUP if t>=17 else 0),y,c,'Peak')
def boulder(x,z,w,d,h,y,tone=D): b=I.height(x,z); I.rock(x,z,w,d,b+h,y,tone,'Boulder',b-.6)
for a in ((20,19,8,7,9.6,20),(74,-16,7,7,9.2,-24),(-116,26,8,7,9.4,14),(-72,50,7,7,9.8,-18),(-160,-104,7,7,9.0,30),(142,138,7,8,9.1,18),(-134,132,8,7,9.2,-12)): boulder(*a)
# --- titik isi. Musuh: E01-09 The Hideout (E08-09 di jalan tebing & balkon), E10-14 River Landing, E15-18 Cloth, E19-22 Timber, E23-26 Fisher's Stash
def at(*q): return [(round(x,2),round(I.height(round(x,2),round(z,2)),3),round(z,2)) for x,z in q]
one=lambda x,z: dict(Position=at((x,z))[0])
BX,BZ=-65,-36
I.groups['Places']={'Beacon':dict(Position=(BX,19.4+UP+1,BZ)),'Arrival':one(-172,70),'GemStand':one(*H(0,3.4)),'Stash1':one(*turn(*C1,0,3)),'Stash2':one(*turn(*C2,0,3)),'Stash3':one(*turn(*C3,0,3)),'BridgeView':one(*S(5,1))}
front=lambda c,*q: [turn(*c,lx,lz) for lx,lz in q]
I.points('Enemy','E',at(H(0,-4),(66,-4),(66,14),(50,3),(40,-6),(38,8),(54,18),(46,-26),(43,31.5), (-104,48),(-114,38),(-86,38),(-94,58),(-82,48),
    *front(C1,(-6,-15),(7,-17),(-10,-23),(3,-27)),*front(C2,(-6,-14),(7,-16),(-9,-25),(5,-27)),*front(C3,(-7,-15),(3,-17),(-3,-26),(11,-22))))
I.points('Tool','T',at(S(-5,3),turn(*C1,5.5,2),turn(*C2,-5,1.6),turn(*C3,7.5,2.4),H(-5,1.5),(46,41),(122,-6),(-122,8)))
I.points('Container','C',at(H(11,-1),(88,36),(46,-31),(-107,72),(-83,24.4),turn(*C1,-6,4),(-150,-110),turn(*C2,5,1.6),(152,-76),turn(*C3,-6.8,1.6),(130,128),(-162,100),(-36,60),(62,82),(-8,-108),(74,-70),(172,84),(-60,-96),(-92,96),(-50,0)))
I.points('Mark','M',at((-156,-48),(-20,136),(174,72),(84,-140),(-34,-90),(136,24)))
I.points('Guard','G',at(turn(*CP,0,-1)))
# --- pohon set GorgeForest: rumpun (x, z, jari-jari, jumlah); arena, jalan, & pandangan ke Beacon dan kapal tetap terbuka
rng=random.Random(11); C,P_,V='GorgeCanopy','GorgeSpire','GorgeVine'; KIND=[]; TR=[]
SPOT=[v['Position'] for g in I.groups.values() for v in g.values()]
KEEP=[b for b in I.blocks if b['Name'] in ('Peak','Boulder','Post','HallWall','LogPile','CampLog','Crates','WeaponRack','SawRack','BoatRack','FishRack','Bridge','HullWall','HullRib','Mast','Platform','GemShrine','HallRoof','ShedRoof')]
def grass(x,z): on=[b for b in I.solid() if I.inside(x,z,b)]; return bool(on) and max(on,key=lambda b:I.surface(b,x,z)).get('Tone')=='Grass'
def free(x,z,r): h=I.height(x,z); return h>0 and grass(x,z) and all(abs(I.height(x+r*math.cos(t*math.pi/4),z+r*math.sin(t*math.pi/4))-h)<.9 for t in range(8))
def shades(x,z,top):   # pohon tidak menutup Beacon dari 12 arah laut (garis yang sama dengan around())
    for k in range(12):
        a=math.radians(30*k); dx,dz=math.sin(a),-math.cos(a); r=310
        while r>20 and I.height(dx*r,dz*r)<-50: r-=.5
        ex,ez=dx*(r+45),dz*(r+45); L2=(BX-ex)**2+(BZ-ez)**2; u=((x-ex)*(BX-ex)+(z-ez)*(BZ-ez))/L2
        if 0<u<1 and math.dist((x,z),(ex+(BX-ex)*u,ez+(BZ-ez)*u))<3.4 and top>12+(21.6+UP)*u-1: return True
    mx,mz=S(0,-9)
    for k in range(16):   # landmark (layar tiang utama) terlihat dari semua arah: tajuk selebar 10 tidak memotong garisnya
        a=math.radians(22.5*k); dx,dz=math.sin(a),-math.cos(a); r=min(W/2/max(abs(dx),1e-6),Z/2/max(abs(dz),1e-6))+70; ex,ez=dx*r,dz*r
        u=((x-ex)*(mx-ex)+(z-ez)*(mz-ez))/((mx-ex)**2+(mz-ez)**2)
        if 0<u<1 and math.dist((x,z),(ex+(mx-ex)*u,ez+(mz-ez)*u))<10 and top*1.0+6>12+(40+UP)*u: return True
    return False
SIZE={C:(24,2.7),P_:(34,1.8),V:(12,3.0)}
def grove(x,z,r,n,kinds):
    done=0
    for _ in range(260):
        if done==n: return
        a,q=rng.uniform(0,2*math.pi),r*math.sqrt(rng.random()); px,pz=round(x+q*math.cos(a),1),round(z+q*math.sin(a),1); k=kinds[done%len(kinds)]
        if not free(px,pz,3) or any(b.get('Shape') and I.inside(px,pz,b,3) for b in I.blocks) or any(I.inside(px,pz,b,4) for b in KEEP) or any(math.dist((px,pz),(v[0],v[2]))<8 for v in SPOT): continue
        if any(math.dist((px,pz),(b['Position'][0],b['Position'][2]))<9.5 for b in TR) or math.dist((px,pz),(BX,BZ))<27: continue
        s=round(rng.uniform(.84,1.08),2); yaw=rng.randrange(360); h,t=SIZE[k]; b=I.height(px,pz)
        if shades(px,pz,b+h*min(s,1)): continue
        TR.append(I.add('TreeTrunk',(round(t*s,2),round(h*min(s,1),2),round(t*s,2)),(px,b-.5,pz),None,yaw,'Trunk')); KIND.append((k,s,yaw)); done+=1
    print('rumpun kurang',(x,z),done,'dari',n)
for q in ((-96,-14,14,2,(V,C)),(-126,2,12,2,(C,V)),(-28,-50,14,2,(C,V)),(-38,-94,16,2,(P_,C)),(-90,-84,14,2,(C,P_)),(70,-80,20,4,(C,P_,V,C)),(24,-76,14,2,(V,C)),(100,-66,14,2,(P_,C)),
    (118,34,16,2,(C,V)),(94,74,16,3,(C,P_,V)),(52,80,18,2,(V,C)),(-10,72,16,3,(C,P_,V)),(-32,46,10,1,(V,)),(-98,96,14,2,(C,P_)),(-60,96,12,1,(V,)),
    (-10,-100,18,3,(C,V,P_)),(70,-110,18,2,(P_,C)),(-66,-134,18,2,(C,V)),(44,-142,18,2,(V,C)),(-154,-94,14,2,(C,P_)),(-98,-126,16,2,(P_,V)),(-160,-60,18,3,(C,P_,V)),(-164,-18,16,2,(V,C)),
    (156,-122,14,2,(P_,C)),(116,-80,14,1,(C,)),(172,-52,14,2,(C,V)),(148,48,16,2,(P_,C)),(168,62,14,2,(V,C)),(166,118,14,2,(C,P_)),(90,140,16,2,(V,C)),(10,122,22,3,(C,P_,V)),(-44,112,16,2,(C,V)),(58,112,14,2,(P_,V)),(-54,138,18,2,(C,V)),(-104,134,16,2,(P_,C)),(-162,132,14,2,(C,V)),(-146,78,14,1,(V,)),(-152,32,14,1,(C,)),(4,-124,18,2,(C,V)),(168,14,12,2,(V,C)),(38,130,14,2,(C,P_)),(-30,126,12,1,(V,)),(110,-118,8,1,(C,))): grove(*q)
# --- tanaman bawah
SCALES.update(GorgeTreeFern=(.7,1.1),GorgeTaro=(.6,1.05),GorgeBush=(.7,1.15)); TA,BU,FE='GorgeTaro','GorgeBush','GorgeTreeFern'; MIX=((TA,BU,TA),(BU,FE,BU),(TA,FE,BU),(BU,BU,TA))
SPOTS=[(b['Position'][0]+u,b['Position'][2]+v,6,3) for i,b in enumerate(TR) for u,v in (((6,3),(-4,-6),(3,7))[i%3],)]+[(-150,32,9,4),(-150,78,9,4),(-100,28,8,3),(-44,33,6,3),(-6,1,6,3),(80,34,6,3),(28,-9,6,2),(-90,-20,6,3),(-34,-60,6,3),(-84,-52,6,3),(36,74,7,3),(110,12,6,3),(-62,72,6,3),(-14,-138,8,4),(94,-138,8,4),(174,-52,7,3),(172,2,7,4),(-4,146,7,4),(-170,-124,7,4),(-160,150,6,3)]
for x,z,r,n in SPOTS: I.cluster(x,z,r,n,MIX[int(abs(x*5+z*3))%4])
near=lambda x,z:[I.height(x+u,z+v) for u,v in ((2.4,0),(-2.4,0),(0,2.4),(0,-2.4))]
I.decor[:]=[d for d in I.decor for x,y,z in (d['Position'],) if not any(I.inside(x,z,b,2) for b in KEEP) and min(near(x,z))>y-.35 and math.dist((x,z),(BX,BZ))>22 and all(math.dist((x,z),(b['Position'][0],b['Position'][2]))>4*k[1] for b,k in zip(TR,KIND))]
for b,(kind,s,yaw) in zip(TR,KIND): x,y,z=b['Position']; I.decor.append(dict(Name=kind,Position=(x,round(y+.45,3),z),Yaw=yaw,Scale=s))
n_=len(I.decor); I.shrub((BU,TA,BU))
for d in I.decor[n_:]: d['Scale']=round(d['Scale']*.7,2)
# --- pemeriksaan khusus pulau ini
ZONES=(('The Hideout',9),('River Landing',14),('Cloth Stash',18),('Timber Stash',22),("Fisher's Stash",26))
def report():
    bad=[]; P=lambda g:[(k,v['Position']) for k,v in I.groups[g].items()]; E=P('Enemy'); zone=lambda i:next(n for n,(_,k) in enumerate(ZONES) if i<k); flat=lambda p,q:math.hypot(p[0]-q[0],p[2]-q[2])
    pairs=[(flat(p,q),a,b) for i,(a,p) in enumerate(E) for j,(b,q) in enumerate(E) if i<j and zone(i)!=zone(j)]; print('jarak antar kelompok terdekat %.0f (%s-%s)'%min(pairs)); bad+=[f'{a}-{b}: beda kelompok hanya {d:.0f} stud' for d,a,b in pairs if d<60]
    ends=[S(lx,lz) for lx in (-9,0,9) for lz in range(-22,23,4)]; d,a=min((math.dist((p[0],p[2]),e),a) for a,p in E for e in ends); print(f'musuh terdekat ke geladak jembatan: {a} {d:.0f} stud')
    if d<44: bad.append(f'{a} hanya {d:.0f} stud dari jembatan (jarak lihat 42)')
    for k,p in P('Places'):
        if k in ('Beacon','Arrival') or k=='BridgeView':
            d,a=min((flat(p,q),a) for a,q in E)
            if d<44: bad.append(f'{k}: {a} hanya {d:.0f} stud')
    d,a=min((flat(P('Guard')[0][1],q),a) for a,q in E); print(f'guard ke musuh terdekat {a} {d:.0f}')
    walk=I.walk_from(BX,BZ); c=lambda p:walk.get((round(p[0]/2),round(p[2]/2)),1e9)
    print('jalan ke Beacon (detik):',' '.join(f'{k}={c(p)/16:.1f}' for g in ('Places','Tool','Guard') for k,p in P(g)))
    for name,(x,z),want in (('The Hideout',(48,5.5),21),('River Landing',(-101,49),17),('Beacon Hill',(BX,BZ),20)):
        h=I.height(x,z); r=next((r-1 for r in range(3,60) if any(abs(I.height(x+math.cos(t/24*math.pi)*r,z+math.sin(t/24*math.pi)*r)-h)>1.05 for t in range(48))),60); print(name,'lapang sampai jari-jari',r)
        if r<want: bad.append(f'{name}: lapang hanya jari-jari {r}')
    return bad
def blockers():   # balok yang menutup Beacon dari laut (garis yang sama dengan around())
    for k in range(12):
        a=math.radians(30*k); dx,dz=math.sin(a),-math.cos(a); r=310
        while r>20 and I.height(dx*r,dz*r)<-50: r-=.5
        ex,ez=dx*(r+45),dz*(r+45); hit={}
        for i in range(1,156):
            u=i/160; x,z=ex+(BX-ex)*u,ez+(BZ-ez)*u; h=I.height(x,z)
            if h>12+(21.6+UP)*u: b=max((b for b in I.solid() if I.inside(x,z,b)),key=lambda b:I.surface(b,x,z)); hit[(b['Name'],b['Position'][0],b['Position'][2],round(h,1))]=round(12+(21.6+UP)*u,1)
        if hit: print('Beacon tertutup dari',30*k,hit)
def routes():   # dua lantai: tempat aman dari musuh, dan tiga jalan masuk ke arena utama yang benar-benar terpisah
    G=I.grid(); I.memo=None
    for k,v in G.items():
        if len(v)>1 and abs(k[0]*2)<W/2-2 and abs(k[1]*2)<Z/2-2 and -4 in v: v.remove(-4)
    o=node(G,I.groups['Places']['Arrival']['Position']); sealed=SEALED
    bad=I.lost(G,o,sealed,2); walk=lambda a,b,q:b>-3.9 and abs(b-a)<=1.05*q; goal=node(G,I.groups['Enemy']['E04']['Position'])
    bed=lambda k,h:-30<k[0]*2<-18 and 0<k[1]*2<32 and h<6; ledge=lambda k,h:28<k[0]*2<34 and -38<k[1]*2<-16; balcony=lambda k,h:30<k[0]*2<36 and 26<k[1]*2<48 and h<BALC+1
    gates=dict(sungai=bed,tebing=ledge,balkon=balcony); starts=dict(sungai=(-172,70),tebing=(40,-150),balkon=(-20,-32))
    for n,(x,z) in starts.items():
        shut={k:[h for h in v if not any(g(k,h) for m,g in gates.items() if m!=n)] for k,v in G.items()}
        d=flood(shut,node(G,(x,I.height(x,z),z)),walk).get(goal,1e9); print(f'jalan masuk {n}: {d:.0f} stud ({d/16:.0f} detik)')
        if d>900: bad.append(f'jalan masuk {n} putus')
    near=flood(G,node(G,I.groups['Places']['GemStand']['Position']),walk,True); b=node(G,I.groups['Places']['Beacon']['Position']); print(f'GemStand -> Beacon {near.get(b,1e9):.0f} stud')
    noship={k:[h for h in v if not (h>14+UP and I.inside(k[0]*2,k[1]*2,DECK))] for k,v in G.items()}; print(f'  tanpa jembatan {flood(noship,node(G,I.groups["Places"]["GemStand"]["Position"]),walk).get(b,1e9):.0f} stud')
    for g,items in I.groups.items():
        for k,v in items.items():
            if node(G,v['Position']) not in near: bad.append(f'{g}.{k} tidak tersambung jalur musuh')
    return bad
def covered(line):   # bukan tempat aman: di bawah atap gudang (tidak bisa dijatuhi dari tebing) atau puncak berpenghalang (NoStand)
    m=re.search(r'sekitar \((-?\d+), (-?\d+)\)',line); x,z=float(m[1]),float(m[2])
    if any(I.inside(x,z,b) for b in I.blocks if b['Name'] in ('HallRoof','ShedRoof')): return True
    on=[b for b in I.solid() if I.inside(x,z,b,.5)]
    return bool(on) and max(on,key=lambda b:I.surface(b,x,z))['Name'] in SEALED
SEALED=('Peak','Flank','TreeTrunk','Boulder','HallWall','Post','HullWall','HullRib','Mast','LogPile','Crates','WeaponRack','SawRack','BoatRack','FishRack','GemShrine')
DECK=next(b for b in I.blocks if b['Name']=='Bridge')
def perched():   # benda yang berdiri di atas lereng tanjakan / bukit (alasnya datar, jadi melayang sebelah)
    out=[]
    for b in I.blocks:
        if b['Name'] in ('Crates','LogPile','CampLog','BoatRack','FishRack','SawRack','WeaponRack','Boulder','TreeTrunk','Post','HallWall'):
            x,_,z=b['Position']; w,_,d=b['Size']; pts=[turn(x,z,b.get('Yaw',0),p*w/2,q*d/2) for p in (-1,0,1) for q in (-1,0,1)]
            if any(I.surface(f,*p)>b['Position'][1]+1.7 for f in I.blocks if f['Name'] in ('Ramp','Flank') for p in pts if I.inside(*p,f)): out.append(f"{b['Name']} ({x}, {z}) berdiri di lereng")
    return out
if __name__=='__main__':
    I.far=20   # sama dengan Raider Outpost: Tipe 2, monolith di atas bukit
    more=I.check(),report()+perched(),routes(); blockers(); print('\n'.join(more[1]+more[2])); bad=sum(more,[]); print('balok',len(I.blocks),'pohon',len(TR),'tanaman',len(I.decor)); print('HASIL',f'{len(bad)} temuan' if bad else 'BERSIH')
    if '--map' in sys.argv: I.draw(sys.argv[sys.argv.index('--map')+1],26)
    if '--write' in sys.argv and (not bad or '--force' in sys.argv): I.write('SmugglersDen')
    sys.exit(1 if bad else 0)
