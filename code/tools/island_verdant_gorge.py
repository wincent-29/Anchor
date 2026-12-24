# Denah Verdant Gorge (T1_VerdantGorge). Dari code/: python tools/island_verdant_gorge.py --write
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
# Bentuk (Island_SOP 2.3, tanpa depan & belakang): bukit Beacon (Y 4) di tengah, dipeluk sungai bercabang yang bermuara
# di tiga lembah. Empat potongan tebing pucat berdiri lepas mengapit bukit itu (tinggi & lebarnya berbeda); tiap celah di
# antaranya = lembah lebar dengan pandangan ke Beacon. Di luar tebing: teras hutan rendah (Y 3-3,5) turun ke pantai.
import sys, math; sys.path.insert(0,'tools')
from island_kit import Island, SCALES
I=Island(160,150); D='RockDark'
# --- pantai: 3 tingkat pasir (Island_SOP 2 nomor 1)
LOW,MID=-2.0,-1.0
for x,z,w,d,t,y in (
 (-58,-77,36,18,MID,6),(-24,-80,34,17,0,-5),(10,-79,38,18,MID,4),(44,-78,34,17,0,-7),(66,-74,26,16,MID,8),
 (-40,-90,26,13,LOW,-10),(-4,-91,30,13,LOW,7),(30,-90,26,12,LOW,-6),
 (82,-46,18,34,MID,-6),(84,-12,16,37,0,7),(83,22,18,37,MID,-7),(80,56,20,30,0,8),(94,-30,12,26,LOW,12),(94,12,11,26,LOW,-10),
 (52,80,36,16,MID,-6),(16,80,38,16,0,4),(-20,79,38,17,MID,-6),(-54,80,38,16,0,5),(-34,91,26,12,LOW,8),(30,91,28,12,LOW,-7),(66,89,18,11,LOW,10),
 (-82,-44,18,32,0,6),(-84,-11,16,37,MID,-7),(-83,20,18,35,0,8),(-83,52,16,30,MID,-5),(-94,-28,12,24,LOW,-12),(-95,34,13,26,LOW,9)):
    I.shore(x,z,w,d,t,y)
# --- bukit Beacon (sengaja tidak tepat di tengah) & empat teras hutan yang berbeda ukuran dan putaran
H=I.terrace(5,-3,48,40,4,-7,'Beacon Terrace')
NE=I.terrace(57,-47,40,34,3.5,-9,'North Grove'); SW=I.terrace(-54.5,47,46,38,3.4,8,'South Grove')
NW=I.terrace(-55,-46,32,28,3,11,'West Forest'); SE=I.terrace(54,46,36,36,3.1,-12,'East Forest')
HN=I.terrace(60,-50.5,21,18,6.6,2,'Overlook'); HS=I.terrace(-61,53,22,20,6.5,-3,'High Grove')
I.ramp(H,'-z',4,14,0); I.ramp(H,'+z',10,13,0); I.ramp(H,'+x',2,12,0); I.ramp(H,'-x',4,12,0)
I.ramp(NE,'-z',-9,13,0); I.ramp(NE,'+x',6,12,0); I.ramp(NE,'+z',10,12,0); I.ramp(HN,'-x',0,11,3.5)
I.ramp(SW,'+z',8,13,0); I.ramp(SW,'-x',-8,12,0); I.ramp(SW,'-z',-12,12,0); I.ramp(HS,'+x',0,11,3.4)
I.ramp(NW,'-z',3,13,0); I.ramp(NW,'-x',2,12,0); I.ramp(NW,'+z',-8,12,0)
I.ramp(SE,'+z',-4,13,0); I.ramp(SE,'+x',-4,12,0); I.ramp(SE,'-z',9,12,0)
# --- rumput lantai lembah; sela pasirnya = dasar sungai & jalan
for x,z,w,d,h,y in ((-29,-60,15,24,.6,-5),(11,-61,30,24,.75,6),(64,-13,28,15,.55,6),(57,24,18,9,.7,-8),(-62,-15,28,24,.65,-6),(-57,14,30,15,.5,7),(-13,61,31,27,.7,-6),(27,60,11,24,.55,-5)): I.pad(x,z,w,d,h,y)
for x,z,w,d,b,y in ((-84.5,-44,9,24,0,4),(84,-20,10,16,0,7),(-83,20,10,22,0,8),(83,61,10,15,0,8),(26,80,14,10,0,4),(-20,80,24,10,MID,-6),(-54,81,24,10,0,5),(52,81,26,10,MID,-6),(-58,-78,26,11,MID,6),(43,-80,24,8,0,-7),(84,33,10,11,MID,-7)): I.turf(x,z,w,d,b,y)
# --- sungai: masuk dari utara, memecah di bukit Beacon. Cabang barat berkelok mengitari tiga sisinya lalu keluar di selatan,
# cabang timur menyelip di kaki tebing lalu keluar di timur; sisi tenggara bukit kering (tapal kuda, bukan lingkaran).
# Titik yang sama dipakai river() di island_extra_VerdantGorge.py
RIVER=(([(-24,-97),(-17,-82),(-19,-67),(-9,-55),(-7,-42),(-18,-33),(-26,-23),(-38,-14),(-35,0),(-40,10),(-30,21),(-19,29),(-5,29),(3,39),(15,49),(13,64),(5,75),(9,87),(7,97)],4.4),
       ([(-7,-43),(6,-39),(20,-34),(34.5,-22.5),(44,-9),(43,3),(54,12),(67,8),(79,14),(98,15)],3.6))
def stream(points,w,lift=0):
    for i,((x,z),(u,v)) in enumerate(zip(points,points[1:])):
        L=math.hypot(u-x,v-z); I.add('Stream',(w-.5*(i%2),.14+.12*(i%2)+lift,L+w*.55),((x+u)/2,0,(z+v)/2),None,math.degrees(math.atan2(u-x,v-z)),'Water')
for i,(pt,w) in enumerate(RIVER): stream(pt,w,(0,.24)[i])
# --- empat potongan tebing. arah 0 = -Z, 90 = +X; kolom berjajar melintang arah itu, retakan gelap di sambungannya
def cliff(arah,r,cols,cracks):
    a=math.radians(arah); w0=sum(c[0] for c in cols); u=-w0/2
    def put(t,q,w,d,top,tone,yaw): I.rock((r+q)*math.sin(a)+t*math.cos(a),-(r+q)*math.cos(a)+t*math.sin(a),w,d,top,-arah+yaw,tone,'Peak')
    for i,(w,d,top,q,tone) in enumerate(cols):
        put(u+w/2,q,w+1,d,top,tone,(3,-4,2,-3)[i%4]); u+=w
        if i<len(cracks): put(u,1.2,4.6,min(d,cols[i+1][1])-2.5,cracks[i],D,0)
cliff(53,51,((11,14,30,1.5,'Rock'),(12,17,45,0,'RockLight'),(9,13,36,.6,'Rock')),(27,33))
cliff(229,51,((9,13,25,1,'Rock'),(12,16,39,0,'RockLight'),(10,14,31,1.5,'Rock')),(22,28))
cliff(130,52,((10,13,33,0,'RockLight'),(10,14,24,1,'Rock')),(21,))
cliff(322,50,((10,14,21,1,'Rock'),(10,14,28,0,'RockLight')),(18.5,))
# --- batu lepas di pantai & lembah (sempit, tersebar)
for x,z,w,d,t,y in ((50,-84,11,9,12.5,-9),(-19,83,10,8,11.4,10)): I.rock(x,z,w,d,t,y,D,'Corner')
I.rock(-25,-50,9,7,10.6,-14,D,'BendRock'); I.rock(22,46,7,8,10.2,-10,D,'BendRock')
for x,z,b,w,h,d,y in ((-61,-58,3,7,8.7,6,20),(75,-10,.55,7,9,7,-15),(-54,5,.5,8,9.2,7,-20),(-22,68,.7,7,8.8,6,15),(64,54,3.1,7,8.8,6,-25)): I.rock(x,z,w,d,b+h,y,D,'Boulder',b-.6)
# --- pohon set GorgeForest: (x, z, tinggi balok, tebal, lebar tajuk, putaran, jenis, ukuran, yaw model). Berkelompok di teras, tidak di garis pandang lembah
C,S,V='GorgeCanopy','GorgeSpire','GorgeVine'
def tree(x,z,h,t,c,y,tall=False):
    b=I.height(x,z); I.add('TreeTrunk',(t,h,t),(x,b-.5,z),None,y,'Trunk')
    for k,(w,q,u) in enumerate(((.62,.2,.8),(.42,.15,.97)) if tall else ((1,.24,.72),(.7,.2,.92))): I.add('TreeLeaves',(c*w,h*q,c*w*.88),(x+1.2*k,b+h*u,z-k),None,y+12+28*k,'Leaves')
TREES=((69,-50,24,3,18,10,C,.95,20),(70,-38,34,2.5,19,35,S,1.0,140),(36,-59,25,3,18,60,V,.92,75),
       (-68,47,24,3,18,20,C,.98,200),(-70,37,34,2.5,19,5,S,1.04,310),(-39,59,25,3,18,50,V,.95,95),
       (-66,-47,25,3,18,15,C,.94,30),(-45,-59,34,2.5,19,80,S,.98,250),
       (65,51,25,3,18,25,C,.92,160),(46,60,34,2.5,19,40,S,1.0,265),(58,36,24,3,18,70,V,.88,10),
       (-34,-56,24,3,17,15,V,.86,330),(23,-65,30,2.4,16,30,S,.86,190),(69,-17,24,3,17,55,V,.9,80),(-68,-17,24,3,17,10,C,.86,45),(-66,15,30,2.4,16,45,S,.88,120),(-23,51,24,3,17,20,V,.88,285),(28.5,54,24,3,17,65,C,.82,130),
       (-12,10,22,2.8,15,35,C,.74,350),(24,-13,22,2.8,15,15,V,.72,215))
TOPS=((32.5,-42,C,.62,15),(41,-32,C,.7,100),(47.5,-23,V,.6,220),(-31,39,C,.6,300),(-39,33,V,.62,40),(-46,25,C,.58,170),(43,30,C,.6,75),(36,38,V,.5,10),(-26,-42,C,.58,130),(-35,-37,V,.52,260))   # hutan di puncak tebing
for x,z,h,t,c,y,k,_,_ in TREES: tree(x,z,h,t,c,y,k==S)
for x,z,k,_,y in TOPS: tree(x,z,13,2.4,13,y)
KIND=[a[6:] for a in TREES]+[a[2:] for a in TOPS]
# --- titik isi: enam pertama menjaga Beacon, empat lainnya satu di tiap sisi
at=lambda *q:[(x,round(I.height(x,z),3),z) for x,z in q]
I.groups['Places']={'Beacon':dict(Position=(5,4,-3)),'Arrival':dict(Position=at((3,-66))[0])}
I.points('Enemy','E',at((-6,-7),(16,-6),(1,-14),(11,8),(-4,7),(17,4),(43,-57),(-40,54),(60,45),(-52,-14)))
I.points('Tool','T',at((21,10),(65,-58),(-63,58),(-60,-46),(60,24)))
I.points('Container','C',at((-30,-66),(15,-56),(60,-48),(73,-39),(64,-15),(65,41),(47,57),(27,63),(-12,56),(-61,48),(-66,34),(-60,13),(-61,-39),(-13,-18)))
I.points('Mark','M',at((-6,67),(58,-57),(-49,-52)))
# --- tanaman set GorgeForest (Assets.ThemePlants)
SCALES.update(GorgeTreeFern=(.7,1.1),GorgeTaro=(.6,1.05),GorgeBush=(.7,1.15))
P=(('GorgeTaro','GorgeBush','GorgeTaro'),('GorgeBush','GorgeTreeFern','GorgeBush'),('GorgeTaro','GorgeTreeFern','GorgeBush'),('GorgeBush','GorgeBush','GorgeTaro'))
for x,z,r,n in ((-29,-60,7,5),(14,-62,9,5),(54,-50,12,7),(68,-42,7,3),(62,-15,9,5),(57,24,7,4),(52,48,12,7),(24,58,6,3),(-15,60,10,5),(-54,46,12,7),(-68,40,6,3),(-58,13,9,5),(-60,-15,9,5),(-52,-47,12,7),(62,-52,8,3),(-61,52,8,3),(-12,10,6,3),(23,-13,6,3),(22,9,5,2),(-14,-13,5,2),(-84,-44,8,4),(84,-20,6,3),(-83,20,7,4),(83,61,6,3),(26,80,6,3),(-20,80,8,4),(-54,81,8,4),(52,81,8,4),(-58,-78,8,4),(43,-80,8,4),(84,33,6,3)): I.cluster(x,z,r,n,P[int(abs(x*7+z))%len(P)])
ROCKS=[b for b in I.blocks if b['Name'] in('Peak','Corner','BendRock','Boulder')]   # rumpun yang daunnya masuk ke kaki batu dibuang
I.decor=[d for d in I.decor if not any(I.inside(d['Position'][0],d['Position'][2],b,3.4) for b in ROCKS)]
# pohon jadi berdiri di batang TreeTrunk (urut TREES); kotak daunnya hanya tampil di layout polos. Tujuh terakhir di puncak tebing
TR=[b for b in I.blocks if b['Name']=='TreeTrunk']; assert len(TR)==len(KIND)
for b,(name,scale,yaw) in zip(TR,KIND):
    x,y,z=b['Position']; w=round({C:2.7,S:1.8,V:3.0}[name]*scale,2)
    b['Size']=(w,round(12*min(scale,1),2) if name==V else b['Size'][1],w)   # GorgeVine condong: kolisi tegaknya hanya sampai setinggi pemain
    I.decor=[d for d in I.decor if (d['Position'][0]-x)**2+(d['Position'][2]-z)**2>((5 if name==V else 3.6)*scale)**2]   # tidak tumbuh di dalam akar
    I.decor.append(dict(Name=name,Position=(x,round(y+.45,2),z),Yaw=yaw,Scale=scale))
# semak di puncak & bibir tebing: tidak terjangkau siapa pun, jadi tanpa kolisi
BU,FE='GorgeBush','GorgeTreeFern'
for x,z,n,scale,yaw in ((38,-43,BU,1.25,20),(30,-45,BU,1.1,110),(37,-31,FE,1.05,60),(46,-35,BU,1.3,200),(45,-20,BU,1.1,300),(52,-24,BU,1.15,150),
    (-35,43,BU,1.2,80),(-28,42,BU,1.1,240),(-35,30,FE,1.05,330),(-43,37,BU,1.3,10),(-43,22,BU,1.1,170),(-50,28,BU,1.1,45),
    (46,27,BU,1.15,90),(39,34,FE,.95,210),(34,41,BU,1.1,15),(-25,-38,BU,1.1,260),(-31,-41,BU,1.15,130),(-38,-34,BU,1.05,70)):
    I.plant(n,x,z,scale,yaw); I.decor[-1]['Position']=(x,round(I.decor[-1]['Position'][1]+.7,2),z)   # +0,7: tudung rumput tebing lebih tebal
if __name__=='__main__' and not I.check() and '--write' in sys.argv: I.write('VerdantGorge')
