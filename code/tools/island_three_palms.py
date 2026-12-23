# Denah awal Three Palms (contoh pakai island_kit). Dari code/: python tools/island_three_palms.py --write
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
import sys; sys.path.insert(0,'tools')
from island_kit import Island
I=Island(150,130); L='RockLight'
# --- pantai: HANYA 4 tingkat pasir (LOW dekat air, MID, 0 = lantai pulau, BACK jalan belakang; beda <= 1,15 supaya musuh bisa lewat). Pelat setingkat
# menyatu jadi satu hamparan di model, jadi jangan memberi tinggi sendiri-sendiri: hasilnya terbaca papan/ubin.
LOW,MID,BACK=-2.0,-1.0,1.1
for x,z,w,d,t,y in (
 (-50,-67,38,18,-1.0,6),(-14,-69,34,16,-2.1,-5),(20,-67,34,18,-.6,4),(52,-68,32,18,-1.7,-8),
 (-34,-80,24,13,-3.0,-11),(4,-79,22,12,-3.1,8),(38,-79,22,11,-2.8,-4),
 (77,-38,18,34,-.8,5),(79,-6,16,32,-1.1,-7),(79,24,16,26,-.2,8),(75,50,20,28,.8,-9),(89,-24,13,22,-2.0,-13),(89,8,11,20,-2.2,11),
 (52,69,36,16,1.7,6),(14,70,38,14,2.6,-4),(-20,68,30,16,2.0,7),(-52,69,34,16,.9,-5),(-64,78,18,13,-.2,10),(-46,81,20,11,-1.3,-6),(-30,83,16,10,-2.4,8),(60,79,22,11,.6,9),(42,81,20,12,-.5,-7),(25,82,18,11,-1.6,8),
 (-77,-38,18,32,-1.3,-6),(-79,-6,16,32,-.5,7),(-78,24,18,28,-1.9,-8),(-78,50,16,28,-.9,5),(-89,-22,13,20,-2.4,13),(-90,34,13,22,-2.9,-10)):
    I.shore(x,z,w,d,LOW if t<=-1.6 else MID if t<=-.1 else BACK if t>=1.7 else 0,y)
# balok tinggi di sudut: siluet patah
for x,z,w,d,t,y in ((-76,-62,17,16,9.4,19),(-68,-71,10,9,-.3,-14),(74.5,-61.5,16,15,10.6,-16),(66,-70,9,9,.5,22),(-78,66,15,14,8.8,-21)): I.rock(x,z,w,d,t,y,'RockDark','Corner') if t>3 else I.shore(x,z,w,d,0,y)
# --- Y 0: pelat rumput; sela batunya menjadi jalan
I.pad(-45,-37,48,40,.6,5); I.pad(44,-40,46,34,.7,-6); I.pad(-60,8,24,36,.5,-4); I.pad(61,-8,24,26,.55,4)
# --- Y 6: teras Beacon
A=I.terrace(0,9,62,54,6,4,'Beacon Terrace')
I.ramp(A,'-z',19,14,0); I.ramp(A,'-x',-13,12,0)
# batu belokan: jalan dari pantai tidak langsung melihat penjaga
I.rock(-5,-34,26,12,14,9,'RockDark','BendRock')
# --- punggung bukit di belakang-kanan, naik memutar: 9 -> 17 -> 12
R3=I.terrace(-23,49,43,28,9,-4,'Palm 3'); R2=I.terrace(18,51,44,31,17,5,'Palm 2'); R1=I.terrace(52,26,40,42,12,-5,'Palm 1')
I.ramp(R3,'-z',8,12,6); I.ramp(R3,'-z',-15,11,0); I.ramp(R2,'-x',0,10,9); I.ramp(R2,'+x',-9,10,12); I.ramp(R1,'-x',-6,12,6)
I.shore(52,54,34,26,BACK,-5,'BackPath')   # jalan belakang: menyambung tepi kanan ke tepi belakang
# rumput di jalan belakang supaya sisi belakang tidak gersang
for x,z,w,d,b,y in ((75,51,13,20,0,-9),(51,53,25,14,BACK,-5),(52,70,24,9,BACK,6),(13,71,27,8,BACK,-4),(-21,69,20,9,BACK,7),(-54,69,22,9,0,-5),(81.6,24,8,16,MID,8),(-77,-37,10,20,MID,-6)): I.turf(x,z,w,d,b,y)
# puncak batu (siluet belakang), makin ke atas makin kecil
for x,z,w,d,t,y,c in ((36,63,20,14,26,-8,'Rock'),(42,65,12,10,35.4,13,L),(8,66,16,10,25.4,10,L),(66,48,14,14,20.6,16,'Rock'),(-42,62,14,12,17.6,-15,'Rock')): I.rock(x,z,w,d,t,y,c,'Peak')
# sela sempit antar-teras ditutup: tidak ada lubang tempat pemain bersembunyi dari musuh
I.rock(5,37,14,9,6.2,3,L,'Fill'); I.rock(31,35,9,12,6.3,-6,'Rock','Fill'); I.rock(-30,29,11,12,6.25,5,L,'Fill')
# --- tiga palem raksasa = satu landmark
I.palm(57,12,30,40,4.4,(5,-3),10); I.palm(20,17,55,46,5,(-4,-6),35); I.palm(-29,9,54,36,4,(-6,-2),70)
# --- batu pelindung (tinggi > lompatan pemain, atau serendah langkah musuh) & kelompok palem kecil + batu
for x,y,z,w,h,d,t in ((-15,6,-5,6,8.4,5,20),(10,6,-7,5.5,.95,5,-15),(16,6,24,5,8.8,6,35),(-19,6,24,5,.95,5,-25),(43,12,14,5,.95,4,20),(-52,.6,-44,7,8.6,6,15),(50,.7,-46,8,9.2,6,-20),(56,.7,-40,5,.95,5,30),(-64,.5,0,6,8.2,6,25)):
    I.rock(x,z,w,d,y+h,t,'RockDark','Boulder',y-.5)
for x,y,z,h,l,t in ((-59,.6,-47,19,(3,-2),0),(-50,.6,-50,16,(-1,-3),40),(57,.7,-47,20,(3,-1),20),(50,.7,-52,17,(-2,-2),75),(-67,.5,6,18,(-3,1),50),(66,.55,-14,18,(3,1),10),(36,12,42,17,(2,2),30)): I.palm(x,y,z,h,1.7,l,t,name='SmallPalm')
# --- titik isi
I.groups['Places']={'Beacon':dict(Position=(-3,6,13)),'Arrival':dict(Position=(-14,0,-55))}
I.points('Enemy','E',[(-10,6,1),(9,6,4),(-17,6,8),(11,6,17),(2,6,24), (-60,0,42),(-54,0,50), (-17,6,16),(-66,0,50),(-60,0,56), (48,12,24),(-30,.6,-40),(40,.7,-32),(-30,9,42)])
I.points('Tool','T',[(-66,0,42),(66,12,24),(26,17,46),(-66,.5,18),(38,.7,-50)])
I.points('Container','C',[(-32,.6,-50),(20,0,-57),(-62,.6,-30),(62,.7,-32),(60,.55,2),(22,6,-8),(-22,6,8),(66,12,14),(-52,0,38),(2,17,58),(-11,9,39.5),(-58,.5,-6)])
I.points('Mark','M',[(64,12,37),(12,17,52),(-34,9,46)])
# --- tanaman: palem kecil menempati batang SmallPalm, semak & pakis berkelompok di kaki batu, palem, dan tepi teras
for i,b in enumerate(b for b in I.blocks if b['Name']=='SmallPalmTrunk'):
    I.decor.append(dict(Name='AO_PalmTall',Position=(b['Position'][0],b['Position'][1]-.1,b['Position'][2]),Yaw=(i*137+20)%360,Scale=(.74,.62,.8,.68,.71,.76,.65)[i]))
for x,z,r,n in ((-53,-46,8,5),(53,-46,8,6),(-66,3,6,4),(66,-12,6,3),(59,30,7,4),(20,55,6,4),(-29,54,7,5),(36,42,5,3),(-26,-6,5,3),(28,22,5,3),(-25,30,5,2),(-38,-52,8,3),(36,-52,7,3),(-38,42,5,2),(68,40,5,3),(-15,-6,4,2),(16,26,4,2),(-62,-26,6,3),(75,52,8,5),(50,54,8,4),(12,71,10,4),(-22,69,8,4),(-55,69,9,4),(79,24,6,2)): I.cluster(x,z,r,n)
if not I.check() and '--write' in sys.argv: I.write('ThreePalms')
