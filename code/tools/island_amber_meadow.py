# Denah awal Amber Meadow (T1_AmberMeadow, dulu Crab Rock). Dari code/: python tools/island_amber_meadow.py --write
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
# Bentuk: padang bergelombang rendah (undakan 0,9 yang bisa dijalani dari segala arah); teluk pasir basah masuk dari
# depan-kanan sampai kaki teras Beacon (Y 2,7); naik ke belakang-kiri lewat bahu (Y 5) ke bukit batu kepiting (Y 9,5).
import sys; sys.path.insert(0,'tools')
from island_kit import Island
I=Island(164,146); D='RockDark'
# --- pantai: 3 tingkat pasir. Dua lengan menjorok mengapit mulut teluk (x 8..46), yang garis airnya mundur
LOW,MID=-2.0,-1.0
for x,z,w,d,t,y in (
 (-60,-74,38,20,0,7),(-24,-76,42,22,0,-5),(-46,-85,34,14,MID,-4),(-10,-85,26,13,MID,8),(-32,-90,28,10,LOW,5),(-66,-88,18,10,LOW,12),(-6,-90,18,9,LOW,-9),
 (27,-70,40,11,MID,3),(25,-74.5,24,8,LOW,-5),
 (63,-74,34,22,0,-8),(60,-83,26,13,MID,6),(62,-88.5,24,10,LOW,-7),
 (85,-46,16,36,0,5),(88,-14,16,34,MID,-6),(84,22,16,40,0,4),(87,54,16,30,MID,-8),(97,-14,11,28,LOW,-9),(96,56,11,28,LOW,-5),
 (-85,-50,16,32,MID,-7),(-86,-16,17,38,0,4),(-86,22,16,36,MID,-5),(-84,56,16,30,0,8),(-94,-50,11,28,LOW,-11),(-95,24,11,32,LOW,-8),
 (-58,78,38,16,MID,5),(-20,79,40,17,0,-4),(20,78,38,17,MID,6),(58,78,36,18,0,-6),(-58,87,30,11,LOW,8),(22,88,32,11,LOW,3)):
    I.shore(x,z,w,d,t,y)
for x,z,w,d,t,y,c in ((79,-77,14,13,10.6,-20,'Rock'),(-81,-66,12,14,12.2,17,D)): I.rock(x,z,w,d,t,y,c,'Corner')
# --- padang bergelombang: tiap undakan <= 1,0, jadi musuh & pemain naik dari mana saja
def swell(x,z,w,d,top,y,label=None): return I.pad(x,z,w,d,top,y,label=label) if top<=1 else I.terrace(x,z,w,d,top,y,label,'Terrace')
for a in ((-50,-50,56,44,.9,5,'Amber Field'),(-9,-51,30,38,.75,-7),(-66,-12,30,40,.7,-4),(63,-44,32,46,.85,6),(60,8,42,60,.95,-4),(34,52,64,40,.7,3),
          (-46,-45,36,26,1.75,-9),(-49,-47,22,17,2.65,6),(-6,1,82,66,1.8,3),(62,2,30,40,1.9,9),(47,52,34,26,1.6,-7),
          (64,3,22,28,2.8,-6),(66,5,13,17,3.7,10,'Oak Knoll')): swell(*a)
H=I.terrace(1,1,60,50,2.7,-3,'Monolith Meadow')
# --- naik ke satu sisi: bahu -> bukit kepiting
W=I.terrace(-55,14,30,40,5,5,'West Shoulder')
C=I.terrace(-37.5,51,61,38,9.5,-3,'Crab Hill')
I.ramp(W,'-z',2,13,.8); I.ramp(W,'+x',-10,12,1.8)
I.ramp(C,'-z',-22,12,5); I.ramp(C,'-z',20,14,2.7); I.ramp(C,'+x',-12,12,.7)
# --- batu kepiting: badan lebar, dua mata, dua capit terangkat yang ujungnya terbelah (satu landmark)
# seperti kepiting biola: capit kanan jauh lebih besar, supaya tidak terbaca sebagai gerbang dengan dua menara kembar
KX,KZ=-38,62
for x,z,w,d,h,y,c in ((0,0,25,15,13,3,'Rock'),(-14.5,-1,9,9,8.4,16,D),(14,-3.4,9,9.6,8.3,-8,D),   # tempurung lebar & lengan rendah: celah langit di kiri-kanannya
                      (-22,4,21,12.5,8.8,-3,D),(20.5,4.8,23,13,9.2,-3,D),   # kaki belakang: menutup kantong di balik capit
                      (-5,-3.4,4.6,5,17.6,12,'RockLight'),(5.2,-3.4,4.6,5,16.6,-15,'RockLight'),   # mata
                      (-24,-5,13.5,11,11.6,12,'Rock'),(-26.6,-6.4,4.8,7,20.5,26,'Rock'),(-19.6,-8,4,6,17.4,6,D),   # capit kecil
                      (23.5,-6.5,14,10.5,14,-12,'Rock'),(28.4,-6,6,8.4,28,-22,'Rock'),(18.6,-8.8,5,7,24,0,D)):   # capit besar
    I.rock(KX+x,KZ+z,w,d,9.5+h,y,c,'Peak',9)
I.blocks[-13]['Label']='Crab Rock'
# --- batu pelindung
for x,z,b,w,h,d,y in ((24,-17,2.7,6,8.6,7,-24),(-19,-14,2.7,7,8.7,6,18),(46,-22,.95,7,9,8,30),(-30,-62,.9,8,8.9,6,-15),(-62,4,5,6,8.6,6,20),(24,46,.7,8,8.8,7,-18),(7,-45,.75,10,10.6,7,35),(-68.5,31.5,5,5.5,13.2,7,2)):
    I.rock(x,z,w,d,b+h,y,D,'Boulder',b-.6)
# --- pohon: birch ramping, birch berumpun, oak lebar; berkelompok di pinggir
KIND=[]   # (jenis, skala, yaw) tiap TreeTrunk, urut; dipakai saat set BirchMeadow terpasang
SIZE=dict(BirchTall=(26,1.9,((9.5,11,8),(7,8.5,18))),BirchClump=(20,3.4,((13,7,8),(10.5,6,14.4))),BirchOak=(17,3.6,((22,6,7.6),(15,4.6,13))))
def tree(name,x,z,s,y):
    h,t,crown=SIZE[name]; b=I.height(x,z); I.add('TreeTrunk',(t*s,h*.8*s,t*s),(x,b-.5,z),None,y,'Trunk'); KIND.append((name,s,y))
    for k,(w,q,u) in enumerate(crown): I.add('TreeLeaves',(w*s,q*s,w*s*.9),(x+.6*k,b+u*s,z-.5*k),None,y+14+31*k,'Leaves')
T,M,O='BirchTall','BirchClump','BirchOak'
for a in ((T,-70,-58,1.05,20),(M,-58,-62,.95,130),(T,-68,-42,.92,250),(O,-70,-20,.95,60),(M,-73,2,1.04,200),
          (O,65,9,1.08,35),(T,71,-3,.96,150),(M,58,-53,1,300),(T,69,-58,1.1,75),(T,71,-40,.93,210),(O,72,35,.88,170),
          (T,60,58,1.06,10),(M,48,62,.92,95),(T,38,57,.95,320),(T,-67,19,.9,45),(M,26,68,.9,230),(T,-80,60,.94,110),(M,12,58,1,15)): tree(*a)
# --- titik isi: enam pertama mengepung Beacon
def at(x,z): return (x,round(I.height(x,z),3),z)
I.groups['Places']={'Beacon':dict(Position=at(4,2)),'Arrival':dict(Position=at(30,-68))}
I.points('Enemy','E',[at(*p) for p in ((-7,-5),(15,-7),(18,7),(-10,8),(9,16),(2,-13),(26,-40),(-30,40),(60,-7),(-58,20))])
I.points('Tool','T',[at(*p) for p in ((-46,40),(-66,12),(54,48),(66,-32),(-44,-44))])
I.points('Container','C',[at(*p) for p in ((-15,40),(-58,43),(-50,6),(25,18),(-23,0),(56,14),(62,-14),(34,37),(54,-34),(-58,-48),(-34,-38),(-6,-56))])
I.points('Mark','M',[at(*p) for p in ((22,-32),(-26,37),(-52,-54))])
if __name__=='__main__' and not I.check() and '--write' in sys.argv: I.write('AmberMeadow')
