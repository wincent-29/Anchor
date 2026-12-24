# Denah awal Misty Pines (T1_MistyPines). Dari code/: python tools/island_misty_pines.py --write
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
# Bentuk: bukit yang didaki berkelok ke satu puncak. Dua jalan naik melingkar dari kiri (Y 6 -> 11) dan kanan (Y 5 -> 10),
# bertemu di teras Beacon (Y 15,5) di belakang; pilar batu sarang camar di tepi belakangnya = landmark.
import sys; sys.path.insert(0,'tools')
from island_kit import Island
I=Island(160,150); D='RockDark'
# --- pantai: 3 tingkat pasir (Island_SOP 2 nomor 1)
LOW,MID=-2.0,-1.0
for x,z,w,d,t,y in (   # tetangga setingkat berderet, supaya menyatu jadi hamparan lebar, bukan papan selang-seling
 (-60,-74,38,20,MID,7),(-26,-77,40,22,MID,-5),(9,-78,40,20,0,5),(43,-75,38,22,MID,-6),(68,-70,28,22,MID,9),
 (-40,-89,34,14,LOW,-7),(-4,-93,30,12,LOW,6),(32,-90,38,13,LOW,-6),
 (81,-43,20,36,0,-7),(84,-10,18,38,MID,6),(82,24,20,38,0,-5),(80,56,22,34,0,8),(95,-20,13,40,LOW,8),(94,24,12,34,MID,-9),(99,42,13,30,LOW,-6),
 (56,77,38,20,0,-6),(22,79,40,18,MID,5),(-14,77,40,20,MID,-4),(-48,78,38,18,0,6),(12,90,42,13,LOW,6),(-25,90,32,13,LOW,-7),
 (-82,-47,20,32,0,8),(-84,-14,18,38,MID,-6),(-82,20,20,38,0,6),(-81,54,20,36,0,-8),(-95,-22,13,40,LOW,-8),(-93,30,12,36,MID,8),(-98,48,13,32,LOW,6)):
    I.shore(x,z,w,d,t,y)
for x,z,w,d,t,y,c in ((-77,-68,15,14,10.6,20,D),(78,-62,14,13,9.4,-15,'Rock'),(-76,69,16,15,12.2,-18,D),(77,72,14,14,10.8,14,'Rock')): I.rock(x,z,w,d,t,y,c,'Corner')
# --- teras
T1=I.terrace(-51,-11,38,54,6,3,'Lower Pines'); T2=I.terrace(-39.5,37,57,46,11,-3,'Upper Pines')
M=I.terrace(14.5,-14,61,54,5,-3,'Fern Shelf');   E=I.terrace(60,8,34,58,10,4,'East Ledge')
S=I.terrace(16,37,62,54,15.5,2,'Beacon Summit')
I.ramp(T1,'-z',2,13,0); I.ramp(T2,'-z',-10.5,12,6); I.ramp(S,'-x',3,12,11)         # kiri: pantai -> Lower -> Upper -> puncak
I.ramp(M,'-z',2,14,0);  I.ramp(E,'-x',-13,12,5); I.ramp(S,'+x',-12,12,10)        # kanan: pantai -> Fern Shelf -> East Ledge -> puncak
I.ramp(M,'-x',2,11,0)                                                           # dari celah pasir di antara keduanya
I.ramp(E,'+z',2,11,0); I.ramp(T1,'-x',16,11,0)                                  # dari pantai belakang-kanan & kiri
# --- rumput lantai hutan; selanya jadi jalan pasir
for x,z,w,d,h,y in ((-56,-58,34,18,.5,5),(-14,-56,24,18,.65,-6),(42,-55,34,18,.5,5),(66,-36,20,20,.7,-5),(-22,-22,10,28,.55,4)): I.pad(x,z,w,d,h,y)
for x,z,w,d,b,y in ((82,22,13,30,0,-5),(57,79,28,12,0,-6),(-50,79,26,12,0,6),(-82,20,13,30,0,6)): I.turf(x,z,w,d,b,y)
# --- pilar camar: sirip batu, kolomnya berdampingan & turun miring ke arah Beacon (bukan balok di atas balok); sarang di tiap birai
PILLAR=((37,59,12,20,64,8,'Rock'),(27.5,60,11,15,52,-5,D),(18.5,61,10,12,38,9,'Rock'),(31,51.5,9,9,31,24,D),(44.5,61.5,8,13,44,-10,'RockLight'),(29,68.5,14,9,42,-14,'RockLight'),(12,62,7,9,27,-8,D))
for x,z,w,d,t,y,c in PILLAR: I.rock(x,z,w,d,t,y,c,'Peak')
next(b for b in I.blocks if b['Name']=='Peak')['Label']='Gull Pillar'
for x,z,b in ((37,56,64),(26.5,59,52),(18,61,38),(30.5,50,31),(45.6,61.5,44),(28,68.5,42)): I.rock(x,z,4.2,4,b+1,x*7%60,'Trunk','Nest',b-.4)
# --- batu tepi teras & batu pelindung
for x,z,w,d,t,y,c in ((-63,54,14.5,11,25,-12,'Rock'),(45,53,9,7,27,6,D),(70.5,-12,11,14,20.5,10,D)): I.rock(x,z,w,d,t,y,c,'Peak')
for x,z,b,w,h,d,y in ((-6,12.8,15.5,7,8.8,7,16),(-38,-31,6,7,8.6,6,-20),(-7,-36,5,7,8.8,6,24),(24,-15,5,8,9,7,-18),(-22,-46,.6,8,9,7,14),(47,-49,.5,8,9.2,7,-24),(-35,20,11,7,8.7,6,28),(70,29,10,7,8.8,7,-15),(-69,14,6,6,14,6.5,10)):
    I.rock(x,z,w,d,b+h,y,D,'Boulder',b-.6)
# --- pohon pinus: batang tegak + tajuk bertingkat mengecil. KIND = jenis cetakan tiap batang (varian kedua menyusul)
KIND=[]
def pine(x,z,b,h,y,kind='PineTall'):
    young=kind=='PineYoung'; t=1.6 if young else 2.6; n=3 if young else 5
    I.add('TreeTrunk',(t,h*.9+.5,t),(x,b-.5,z),None,y,'Trunk'); KIND.append(kind)
    lo=.2 if young else .34; step=(1-lo)/n
    for k in range(n):
        w=h*(.42 if young else .36)*(1-k/n*.86); I.add('TreeLeaves',(w,h*step*.92,w),(x,b+h*(lo+step*k)+.03*k,z),None,y+k*37,'Leaves')
Y='PineYoung'
for a in ((-66,-60,.5,35,10),(-53,-54,.5,38,40),(-70,-49,.5,19,20,Y),(-21,-61,.65,34,25),(-10,-55,.65,19,5,Y),
          (39,-60,.5,37,15),(54,-59,.5,34,50),(57,-50,.5,18,30,Y),(71,-40,.7,36,70),(61,-32,.7,20,12,Y),
          (-65,-29,6,36,30),(-65,-13,6,21,55,Y),(-66,3,6,34,5),(-34,-13,6,37,45),
          (-63,21,11,35,60),(-49,55,11,37,15),(-38,56,11,20,40,Y),(-23,55,11,34,35),
          (-10,2,5,35,20),(38,-36,5,36,5),(72,6,10,35,25),(72,18,10,19,60,Y),
          (-9,58,15.5,34,30),(1,60,15.5,19,45,Y),
          (82,29,.35,35,10),(83,15,.35,20,65,Y),(56,80,.35,34,50),(-46,79,.35,36,20),(-56,79,.35,19,70,Y),(-82,24,.35,34,35),(-82,12,.35,18,5,Y)): pine(*a)
# --- titik isi: enam pertama menjaga Beacon (dua di mulut tanjakan puncak), lalu dua di jalur naik
I.groups['Places']={'Beacon':dict(Position=(12,15.5,33)),'Arrival':dict(Position=(12,0,-62))}
I.points('Enemy','E',[(-7,15.5,38),(38,15.5,26),(2,15.5,24),(23,15.5,23),(3,15.5,45),(27,15.5,43),(-36,11,36),(58,10,4),(14,5,-22),(-50,6,-16)])
I.points('Tool','T',[(-4,15.5,51),(-54,11,40),(-60,6,-20),(66,10,22),(38,5,-24)])
I.points('Container','C',[(12,15.5,16),(43,15.5,43),(-46,11,26),(-30,11,48),(-43,6,-8),(-42,6,-22),(4,5,-30),(18,5,3),(56,10,-14),(-22,0,3),(66,.7,-44),(-62,.5,-52)])
I.points('Mark','M',[(-22,.55,-28),(60,10,30),(-47,11,44)])
if __name__=='__main__' and not I.check() and '--write' in sys.argv: I.write('MistyPines')
