# Denah awal Three Palms (contoh pakai island_kit). Dari code/: python tools/island_three_palms.py --write
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di place design: editannya hilang.
import sys; sys.path.insert(0,'tools')
from island_kit import Island
I=Island(150,130); L='RockLight'
# --- tepi air: pelat batu rendah, patah-patah; tinggi beda-beda
for x,z,w,d,t,y,*c in (
 (-50,-67,38,18,-1.0,6),(-14,-69,34,16,-2.3,-5,L),(20,-67,34,18,-.6,4),(52,-68,32,18,-1.7,-8,L),
 (-34,-80,24,13,-3.0,-11,L),(4,-79,22,12,-3.2,8),(38,-79,22,11,-2.8,-4),
 (77,-38,18,34,-.8,5),(79,-6,16,32,-2.0,-7,L),(79,24,16,26,4.2,8),(75,50,20,28,7.6,-9,L),(89,-24,13,22,-3.0,-13),(89,8,11,20,-2.7,11),
 (52,69,36,16,5.2,6),(14,70,38,14,9.8,-4,L),(-20,68,30,16,3.4,7),(-52,69,34,16,-1.4,-5,L),(-38,80,22,13,-3.0,10),(32,79,20,11,-2.5,-12),
 (-77,-38,18,32,-1.3,-6,L),(-79,-6,16,32,-.5,7),(-78,24,18,28,-1.9,-8,L),(-78,50,16,28,-.9,5),(-89,-22,13,20,-3.1,13),(-90,34,13,22,-2.9,-10)):
    I.rock(x,z,w,d,t,y,c[0] if c else 'Rock','Shore')
# balok tinggi di sudut: siluet patah
for x,z,w,d,t,y in ((-76,-62,17,16,4.6,19),(-68,-71,10,9,1.6,-14),(76,-60,16,15,6.4,-16),(66,-70,9,9,2.4,22),(-78,66,15,14,3.0,-21)): I.rock(x,z,w,d,t,y,'RockDark','Corner')
# --- Y 0: pelat rumput; sela batunya menjadi jalan
I.pad(-45,-37,48,40,.6,5); I.pad(44,-40,46,34,.7,-6); I.pad(-60,8,24,36,.5,-4); I.pad(61,-8,24,26,.55,4)
I.pad(-60,46,26,28,.35,7,'Sand',"Hidden Cove"); I.pad(6,-57,34,11,.3,-3,'Sand','Beach')
# --- Y 6: teras Beacon
A=I.terrace(0,9,62,54,6,4,'Beacon Terrace')
I.rock(-37,-8,9,8,2.6,-9,L); I.rock(36,-13,14,15,3.4,14); I.rock(-29,-21,13,12,4.4,-17,L)
I.ramp(A,'-z',19,14,0); I.ramp(A,'-x',-13,12,0)
# batu belokan: jalan dari pantai tidak langsung melihat penjaga
I.rock(-5,-29,26,13,11,9,'RockDark','BendRock'); I.rock(5,-36,11,9,5.5,-18,L,'BendRock')
# --- punggung bukit di belakang-kanan, naik memutar: 9 -> 17 -> 12
R3=I.terrace(-23,49,43,28,9,-4,'Palm 3'); R2=I.terrace(18,51,44,31,17,5,'Palm 2'); R1=I.terrace(52,26,40,42,12,-5,'Palm 1')
I.ramp(R3,'-z',8,12,6); I.ramp(R3,'-z',-15,11,0); I.ramp(R2,'-x',0,10,9); I.ramp(R2,'+x',-9,10,12); I.ramp(R1,'-x',-6,12,6)
# puncak batu (siluet belakang), makin ke atas makin kecil
for x,z,w,d,t,y,c in ((36,63,20,14,23,-8,'Rock'),(42,65,12,10,34,13,L),(8,66,16,10,21.5,10,L),(66,48,14,14,17,16,'Rock'),(-42,62,14,12,12.5,-15,'Rock')): I.rock(x,z,w,d,t,y,c,'Peak')
# --- tiga palem raksasa = satu landmark
I.palm(57,12,30,40,4.4,(5,-3),10); I.palm(20,17,55,46,5,(-4,-6),35); I.palm(-29,9,54,36,4,(-6,-2),70)
# --- batu pelindung & kelompok palem kecil + batu
for x,y,z,w,h,d,t in ((-15,6,-5,6,3.6,5,20),(10,6,-7,5.5,3.2,5,-15),(16,6,24,5,4,6,35),(-19,6,24,5,3.4,5,-25),(43,12,14,5,3.4,4,20),(-52,.6,-44,7,4.5,6,15),(50,.7,-46,8,5,6,-20),(56,.7,-40,5,3,5,30),(-64,.5,0,6,3.8,6,25)):
    I.rock(x,z,w,d,y+h,t,'RockDark','Boulder',y-.5)
for x,y,z,h,l,t in ((-59,.6,-47,19,(3,-2),0),(-50,.6,-50,16,(-1,-3),40),(57,.7,-47,20,(3,-1),20),(50,.7,-52,17,(-2,-2),75),(-67,.5,6,18,(-3,1),50),(66,.55,-14,18,(3,1),10),(36,12,42,17,(2,2),30)): I.palm(x,y,z,h,1.7,l,t,name='SmallPalm')
# --- titik isi
I.groups['Places']={'Beacon':dict(Position=(-3,6,13)),'Arrival':dict(Position=(-14,0,-55))}
I.points('Enemy','E',[(-15,6,4),(9,6,4),(-3,6,0),(11,6,17),(-17,6,16),(3,6,25), (-60,.35,40),(-54,.35,48),(-66,.35,50),(-60,.35,56), (48,12,24),(-30,.6,-40),(40,.7,-32),(-30,9,42)])
I.points('Tool','T',[(-66,.35,42),(66,12,24),(26,17,46),(-66,.5,18),(38,.7,-50)])
I.points('Container','C',[(-32,.6,-50),(20,.3,-57),(-62,.6,-30),(62,.7,-32),(60,.55,2),(22,6,-8),(-22,6,8),(66,12,14),(-52,.35,38),(2,17,58),(-11,9,39.5),(-58,.5,-6)])
I.points('Mark','M',[(64,12,37),(12,17,52),(-34,9,46)])
if not I.check() and '--write' in sys.argv: I.write('ThreePalms')
