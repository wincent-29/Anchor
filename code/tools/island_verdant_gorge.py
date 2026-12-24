# Denah awal Verdant Gorge (T1_VerdantGorge). Dari code/: python tools/island_verdant_gorge.py --write
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
# Bentuk (foto ngarai dari user): dasar sungai pucat (Y 0) masuk dari laut, bercabang mengitari teras Beacon (Y 4), diapit
# teras hutan di barat (Y 6 -> 12) dan timur (Y 5 -> 9); dinding tebing pucat bercelah tegak di belakang = landmark.
import sys, math; sys.path.insert(0,'tools')
from island_kit import Island, SCALES
I=Island(160,150); D='RockDark'
# --- pantai: 4 tingkat pasir (Island_SOP 2 nomor 1)
LOW,MID,BACK=-2.0,-1.0,1.1
for x,z,w,d,t,y in (
 (-58,-77,36,18,MID,6),(-24,-80,34,17,LOW,-5),(10,-79,38,18,MID,4),(44,-78,34,17,LOW,-7),(66,-74,26,16,MID,8),
 (-40,-90,22,12,LOW,-10),(-4,-91,28,12,LOW,7),(28,-90,22,11,LOW,-6),
 (82,-46,18,34,MID,-6),(84,-12,16,34,0,7),(83,22,18,32,MID,-7),(80,56,20,30,0,8),(94,-30,12,22,LOW,12),(94,12,11,22,LOW,-10),
 (52,80,36,16,MID,-6),(16,80,38,16,0,4),(-20,79,34,17,MID,-6),(-54,80,34,16,0,5),(-34,91,22,11,LOW,8),(30,91,24,11,LOW,-7),(66,89,18,11,LOW,10),
 (-82,-44,18,32,0,6),(-84,-12,16,32,MID,-7),(-83,20,18,30,0,8),(-83,52,16,30,MID,-5),(-94,-28,12,22,LOW,-12),(-95,34,13,24,LOW,9)):
    I.shore(x,z,w,d,t,y)
for x,z,w,d,t,y in ((-79,-69,16,15,10.4,-18),(80,-67,15,14,9.2,15),(-79,71,15,14,11.6,20),(79,74,14,13,9.8,-14)): I.rock(x,z,w,d,t,y,D,'Corner')
# --- teras
H=I.terrace(2,14,50,42,4,3,'Beacon Terrace')
W1=I.terrace(-57,-17,36,50,6,-4,'West Forest'); W2=I.terrace(-56,27,38,40,12,4,'Overlook')
E1=I.terrace(60,4,36,42,5,5,'East Forest'); E2=I.terrace(57,38,38,30,9,-4,'High Grove')
I.ramp(H,'-z',-13,14,0); I.ramp(H,'+x',-8,11,0); I.ramp(H,'-x',10,11,0)
I.ramp(W1,'-z',4,13,0); I.ramp(W1,'+x',-8,11,0); I.ramp(W2,'-z',3,12,6); I.ramp(W2,'+z',4,12,0)
I.ramp(E1,'-z',-4,13,0); I.ramp(E1,'-x',-8,11,0); I.ramp(E2,'-z',2,12,5); I.ramp(E2,'+z',-6,12,0)
# --- rumput lantai lembah: menyisakan dasar sungai yang bercabang sebagai satu hamparan
for x,z,w,d,h,y in ((-51,-57,46,26,.55,5),(-27,-43,18,34,.7,-9),(47,-52,46,30,.6,-6),(30,-33,20,22,.75,12),(0,-50,13,24,.42,-14)): I.pad(x,z,w,d,h,y)
for x,z,w,d,b,y in ((-82,-44,11,24,0,6),(84,-12,10,26,0,7),(-83,20,10,22,0,8),(80,56,12,22,0,8),(16,80,29,10,0,4),(-20,80,24,10,MID,-6),(-54,81,24,10,0,5),(52,81,26,10,MID,-6),(-58,-78,26,11,MID,6),(43,-76,24,9,LOW,-7),(83,22,10,22,MID,-7),(66,-75,17,9,MID,8)): I.turf(x,z,w,d,b,y)
# --- aliran air dangkal di dasar sungai (hanya tampilan; tinggi selang-seling supaya tidak sebidang)
def stream(points,w,lift=0):
    for i,((x,z),(u,v)) in enumerate(zip(points,points[1:])):
        L=math.hypot(u-x,v-z); I.add('Stream',(w-.5*(i%2),.14+.12*(i%2)+lift,L+w*.55),((x+u)/2,0,(z+v)/2),None,math.degrees(math.atan2(u-x,v-z)),'Water')
stream([(14,-71),(17,-55),(13,-41),(17,-27),(35,-16),(35.5,2),(33.5,22),(28,42)],4.2)
stream([(-13,-71),(-14,-54),(-11,-36),(-8,-24),(-26,-15),(-32,2),(-32,18)],3.4,.24)
# --- dinding tebing menerus: kolom pucat maju-mundur, puncaknya hampir rata & berhutan; celah gelap = retakan tegak pada foto
WALL=((-37.5,57,13,20,27,8,'Rock'),(-24,60,14,17,35,4,'RockLight'),(-9,61.5,15,18,41,-3,'Rock'),(7,62,15,18,46,2,'RockLight'),(22.5,60.5,14,17,39,-4,'Rock'),(36.5,58,13,17,30,-8,'RockLight'))
for x,z,w,d,t,y,c in WALL: I.rock(x,z,w,d,t,y,c,'Peak')
for x,z,w,d,t,y in ((-30.8,60.5,5,13,23,5),(-16.6,62.5,5,13,31,0),(-1,64,5,13,37,0),(14.8,63.5,5,13,35,-2),(29.6,61.5,5,13,26,-6)): I.rock(x,z,w,d,t,y,D,'Peak')
# sayap tebing di atas teras: dinding melengkung mengapit lembah
for x,z,w,d,t,y,c in ((-69,36,12,20,27,6,'Rock'),(-70,16.5,13,20,21.5,2,D),(71.4,42,14,19,24,-5,'Rock'),(69,-3,9,13,16.5,9,D)): I.rock(x,z,w,d,t,y,c,'Peak')
# --- batu pelindung
I.rock(3,-23,17,9,11,-12,D,'BendRock')
for x,z,b,w,h,d,y in ((-62,-54,.55,8,8.8,6,20),(57,-58,.6,8,9,7,-15),(-43,3,6,8,14.8,9,-4),(47,-2,5,6,8.7,6,-20),(-20,31,4,7,8.6,5,15),(20,28,4,6,8.8,6,-25),(47,46,9,6,8.6,5,10)): I.rock(x,z,w,d,b+h,y,D,'Boulder',b-.6)
# --- pohon polos: tajuk lebar bertumpuk (hutan hujan) & pohon tinggi ramping
def tree(x,z,b,h,t,c,y,tall=False):
    I.add('TreeTrunk',(t,h,t),(x,b-.5,z),None,y,'Trunk')
    for k,(w,q,u) in enumerate(((.62,.2,.8),(.42,.15,.97)) if tall else ((1,.24,.72),(.7,.2,.92))): I.add('TreeLeaves',(c*w,h*q,c*w*.88),(x+1.2*k,b+h*u,z-k),None,y+12+28*k,'Leaves')
TREES=((-66,-8,6,28,3.4,22,10,0),(-46,-24,6,36,2.6,20,35,1),(-68,-34,6,25,3.2,19,60,0),(-43,40,12,25,3.2,19,20,0),(-62,8.5,12,31,2.4,18,5,1),(-68,-60,.5,27,3.4,20,50,0),(-38,-62,.55,34,2.5,19,15,1),(-25,-52,.7,24,3,18,80,0),
       (70,-12,5,27,3.4,21,25,0),(52,20,5,34,2.5,19,40,1),(70,28,9,24,3,18,70,0),(44,32,9,27,3,18,15,0),(63,-46,.6,28,3.4,21,30,0),(40,-60,.6,35,2.6,19,55,1),(32,-28,.75,24,3,17,10,0),(-16,27,4,22,2.8,15,45,0),(80,58,.35,24,3,17,20,0),(-54,81,.35,25,3,17,65,0),(16,81,.35,23,3,16,35,0),
       (-23,59,35,13,2.4,14,15,0),(-9,62,41,12,2.4,14,50,0),(8,61,46,13,2.6,15,30,0),(23,60,39,12,2.4,13,70,0),(37,58,30,14,2.4,13,10,0),(-69,36,27,13,2.4,13,40,0),(70,42,24,14,2.4,13,20,0))   # 7 terakhir = hutan di puncak tebing
for a in TREES: tree(*a[:7],bool(a[7]))
# --- titik isi: enam pertama menjaga Beacon
I.groups['Places']={'Beacon':dict(Position=(3,4,17)),'Arrival':dict(Position=(6,0,-66))}
I.points('Enemy','E',[(-7,4,13),(13,4,14),(3,4,6),(-4,4,24),(11,4,25),(-8,4,3),(-55,6,-20),(-52,12,26),(58,5,6),(6,0,-34)])
I.points('Tool','T',[(12,4,31),(-59,12,41),(-70,6,-20),(56,9,41),(47,.6,-44)])
I.points('Container','C',[(-57,.55,-61),(-30,.7,-36),(50,.6,-60),(60,.6,-36),(-60,6,-32),(-50,6,-10),(-50,12,18),(-58,12,33),(58,5,-7),(63,5,12),(56,9,34),(-12,4,21),(12,4,-2),(0,0,44)])
I.points('Mark','M',[(-34,0,30),(58,9,47),(-45,.55,-62)])
# --- tanaman set GorgeForest (Assets.ThemePlants)
SCALES.update(GorgeTreeFern=(.7,1.1),GorgeTaro=(.6,1.05),GorgeBush=(.7,1.15))
P=(('GorgeTaro','GorgeBush','GorgeTaro'),('GorgeBush','GorgeTreeFern','GorgeBush'),('GorgeTaro','GorgeTreeFern','GorgeBush'),('GorgeBush','GorgeBush','GorgeTaro'))
for x,z,r,n in ((-52,-58,10,6),(-27,-42,8,5),(48,-52,11,7),(30,-33,7,4),(-1,-50,6,3),(-57,-14,11,7),(-56,26,11,6),(60,4,11,7),(57,38,10,6),(-16,20,6,3),(20,24,6,3),(-82,-44,8,4),(84,-12,8,4),(-83,20,7,4),(80,56,8,4),(16,80,9,5),(-20,80,8,4),(-54,81,8,4),(52,81,8,4)): I.cluster(x,z,r,n,P[int(abs(x*7+z))%len(P)])
# pohon jadi berdiri di batang TreeTrunk (urut TREES); kotak daunnya hanya tampil di layout polos. Tujuh terakhir di puncak tebing
C,S,V='GorgeCanopy','GorgeSpire','GorgeVine'
KIND=((C,1.0,20),(S,1.05,140),(V,.96,75),(C,.92,200),(S,.95,310),(C,1.06,95),(S,1.0,30),(V,.9,250),
      (C,.98,160),(S,1.0,265),(V,.88,10),(C,.9,330),(V,1.05,190),(S,1.08,80),(C,.86,45),(V,.84,120),(C,.88,285),(C,.94,130),(V,.92,350),
      (C,.58,15),(V,.62,100),(C,.66,220),(C,.55,300),(V,.6,40),(C,.56,170),(C,.6,75))
TR=[b for b in I.blocks if b['Name']=='TreeTrunk']; assert len(TR)==len(KIND)
for b,(name,scale,yaw) in zip(TR,KIND):
    x,y,z=b['Position']; w=round({C:2.7,S:1.8,V:3.0}[name]*scale,2)
    b['Size']=(w,round(12*min(scale,1),2) if name==V else b['Size'][1],w)   # GorgeVine condong: kolisi tegaknya hanya sampai setinggi pemain
    I.decor=[d for d in I.decor if (d['Position'][0]-x)**2+(d['Position'][2]-z)**2>((5 if name==V else 3.6)*scale)**2]   # tidak tumbuh di dalam akar
    I.decor.append(dict(Name=name,Position=(x,round(y+.45,2),z),Yaw=yaw,Scale=scale))
# semak di puncak & bibir tebing: tidak terjangkau siapa pun, jadi tanpa kolisi
for x,z,n,scale,yaw in ((-40,51,'GorgeBush',1.3,20),(-33,63,'GorgeBush',1.15,110),(-26,54,'GorgeTreeFern',1.1,60),(-20,66,'GorgeBush',1.2,200),(-12,55,'GorgeBush',1.35,300),(-4,67,'GorgeTreeFern',1.15,150),(3,55,'GorgeBush',1.2,80),(12,67,'GorgeBush',1.3,240),(19,55,'GorgeBush',1.15,330),(26,66,'GorgeTreeFern',1.05,10),(33,52,'GorgeBush',1.25,170),(40,64,'GorgeBush',1.1,45),
    (-71,43,'GorgeBush',1.2,90),(-66,30,'GorgeTreeFern',1.05,210),(-72,20,'GorgeBush',1.3,15),(-68,11,'GorgeBush',1.1,260),(74,48,'GorgeBush',1.2,130),(68,36,'GorgeTreeFern',1.1,290),(69,-2,'GorgeBush',1.25,70)):
    I.plant(n,x,z,scale,yaw); I.decor[-1]['Position']=(x,round(I.decor[-1]['Position'][1]+.7,2),z)   # +0,7: tudung rumput tebing lebih tebal
if __name__=='__main__' and not I.check() and '--write' in sys.argv: I.write('VerdantGorge')
