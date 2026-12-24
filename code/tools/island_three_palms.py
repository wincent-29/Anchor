# Denah Three Palms (contoh pakai island_kit). Dari code/: python tools/island_three_palms.py --write
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
# Bentuk (Island_SOP 2.3, tanpa depan & belakang): bintang tiga lengan. Teras Beacon rendah (Y 4) di tengah; tiga lengan berteras
# (Y 3-3,4 -> bukit Y 6,4-7,2) masing-masing berujung satu palem raksasa; di antara lengan ada tiga teluk pasir yang masuk
# sampai kaki teras Beacon. Tidak ada undakan > 4 stud yang menghadap laut.
import sys; sys.path.insert(0,'tools')
from island_kit import Island
I=Island(150,130); L='RockLight'; D='RockDark'
# --- pantai: HANYA 3 tingkat pasir (LOW dekat air, MID, 0 = lantai pulau; beda <= 1,0 supaya musuh bisa lewat). Pelat setingkat
# menyatu jadi satu hamparan di model, jadi jangan memberi tinggi sendiri-sendiri: hasilnya terbaca papan/ubin.
LOW,MID=-2.0,-1.0
for x,z,w,d,t,y in (
 (-50,-67,38,18,MID,6),(-14,-69,34,16,0,-5),(20,-67,34,18,MID,4),(52,-68,32,18,0,-8),(-34,-80,24,13,LOW,-11),(4,-79,26,12,LOW,8),(38,-79,24,11,LOW,-4),
 (77,-38,18,34,MID,5),(79,-6,16,34,0,-7),(79,24,16,28,MID,8),(75,50,20,28,0,-9),(89,-24,13,24,LOW,-13),(89,10,11,24,LOW,11),(88,40,11,20,LOW,-8),
 (52,69,36,16,MID,6),(14,70,40,14,0,-4),(-20,68,32,16,MID,7),(-52,69,34,16,0,-5),(-64,79,20,11,LOW,10),(-34,79,24,11,LOW,-6),(1,81,31,11,MID,8),(36,80,24,11,LOW,-7),
 (-77,-38,18,32,0,-6),(-79,-6,16,34,MID,7),(-78,24,18,30,0,-8),(-78,50,16,26,MID,5),(-89,-20,13,22,LOW,13),(-89,34,13,24,LOW,-10),
 (-75,-61,18,16,MID,19),(74,-61,17,16,MID,-16),(74,65,18,15,MID,21),(-75,65,18,15,LOW+1,-19)): I.shore(x,z,w,d,t,y)
# --- rumput rendah di tiga teluk (sela pasirnya = jalan masuk) dan menjulur ke pantai
for x,z,w,d,h,y in ((-23,-46,32,28,.72,6),(27,-51,36,18,.55,-6),(55,29,30,36,.6,-6),(49,53,24,14,.82,7),(-53,35,30,30,.66,7),(-38,54,26,14,.45,-6)): I.pad(x,z,w,d,h,y)
for x,z,w,d,b,y in ((-58,-56,26,18,0,6),(58,-57,25,18,0,-8),(76,48,12,18,0,-9),(-54,65,28,13,0,-5),(18,67,22,11,0,-4),(-77,-33,10,14,0,-6),(80,-6,7.5,18,0,-7),(-76,22,10,16,0,-8)): I.turf(x,z,w,d,b,y)
# --- Y 4: teras Beacon di tengah
A=I.terrace(0,2,56,46,4,4,'Beacon Terrace')
# --- tiga lengan: teras rendah (langkah ke teras Beacon <= 1,0) lalu bukit palem
L1=I.terrace(45,-18,46,44,3.0,-6); L2=I.terrace(4,40,60,36,3.4,4); L3=I.terrace(-46,-12,42,46,3.2,7)
H1=I.terrace(46,-20,29,26,6.8,5,'Palm 1'); H2=I.terrace(6,42,33,22,7.2,-5,'Palm 2'); H3=I.terrace(-47,-14,26,27,6.4,-6,'Palm 3')
I.ramp(A,'-z',2,14,0); I.ramp(A,'+x',9,10,0); I.ramp(A,'-x',17,11,0)                        # tiga teluk -> Beacon
I.ramp(L1,'+x',5,12,0); I.ramp(L1,'-z',4,12,0); I.ramp(L2,'+z',-8,12,0); I.ramp(L2,'+x',3,11,0); I.ramp(L3,'-x',4,12,0); I.ramp(L3,'-z',-3,12,0)
I.ramp(H1,'+z',3,11,3.0); I.ramp(H1,'-x',-2,11,3.0); I.ramp(H2,'-z',-5,11,3.4); I.ramp(H2,'+x',1,10,3.4); I.ramp(H3,'+x',-3,11,3.2); I.ramp(H3,'+z',2,10,3.2)
# --- tiga palem raksasa = satu landmark (condong & tinggi: Plan lama)
I.palm(46,6.8,-21,40,4.4,(5,-3),10); I.palm(-7,7.2,39.5,46,5,(-4,-6),35); I.palm(-48,6.4,-15,36,4,(-6,-2),70)
# --- batu tegak: satu-dua per bukit, sempit, dengan sela pandang
for x,z,w,d,t,y,c in ((35,-28.8,10,10,17.5,-14,'Rock'),(12.8,34,8.5,8,20,4,L),(-13.6,32,11,9,15,-18,'Rock'),(-36.5,-28,10,9,17,12,L)): I.rock(x,z,w,d,t,y,c,'Peak')
# --- batu lepas di pantai (gema, tidak di sudut persis) dan batu belokan di teluk depan
for x,z,w,d,t,y in ((-42,-63,10,8,9.4,19),(72,-46,8,9,9.6,-16),(73,29,8,10,11.5,14),(-73,20,8,10,10.4,-12)): I.rock(x,z,w,d,t,y,D,'Corner')
I.rock(-16,-34,15,9,10.5,9,D,'BendRock')
# --- batu pelindung (tinggi > lompatan pemain, atau serendah langkah musuh)
for x,z,w,h,d,t in ((-14,-8,6,8.4,5,20),(17,17,5,8.8,6,35),(-45,25,8,9,6,-15),(42,20,7,8.8,6,18),(28,-54,6,8.6,6,-20),(46,56,6,8.6,6,25),(16,-9,5.5,.95,5,-15),(-15,18,5,.95,5,-25),(62,-5,5,.9,5,25),(-60,6,5,.95,5,15)):
    I.rock(x,z,w,d,I.height(x,z)+h,t,D,'Boulder',I.height(x,z)-.5)
for x,z,h,l,t in ((-31,-53,19,(3,-2),0),(-25,-57,16,(-1,-3),40),(36,-54,20,(3,-1),20),(64,40,17,(2,-2),75),(-63,40,18,(-3,1),50),(66,18,18,(3,1),10),(-24,52,17,(-2,2),30)): I.palm(x,I.height(x,z),z,h,1.7,l,t,name='SmallPalm')
# --- titik isi (tinggi dibaca dari lantai). E01-E05 di Beacon, E06-E07 di Hidden Cove (teluk kiri), sisanya cadangan
P=lambda s:[(x,round(I.height(x,z),3),z) for x,z in s]
I.groups['Places']={'Beacon':dict(Position=(0,4,2)),'Arrival':dict(Position=(2,0,-52))}
I.points('Enemy','E',P([(-6,-11),(10,-10),(-14,5),(14,4),(2,17),(-56,44),(-50,36),(-5,-13),(-60,33),(-46,45),(46,-10),(-20,-48),(56,24),(-17,45)]))
I.points('Tool','T',P([(-60,48),(55,-15),(9,50),(-64,10),(56,46)]))
I.points('Container','C',P([(-30,-44),(18,-54),(-57,-4),(65,-18),(62,14),(21,-4),(-21,-6),(37,-12),(-55,27),(-14,50),(-22,40),(48,34)]))
I.points('Mark','M',P([(48,-28),(3,41),(-40,-17)]))
# --- tanaman: palem kecil menempati batang SmallPalm, semak & pakis berkelompok di kaki batu, palem, dan tepi teras
for i,b in enumerate(b for b in I.blocks if b['Name']=='SmallPalmTrunk'):
    I.decor.append(dict(Name='AO_PalmTall',Position=(b['Position'][0],round(b['Position'][1]-.1,3),b['Position'][2]),Yaw=(i*137+20)%360,Scale=(.74,.62,.8,.68,.71,.76,.65)[i]))
for x,z,r,n in ((-28,-50,7,5),(32,-52,7,5),(-20,-38,6,3),(-63,-54,8,5),(56,-58,6,4),(55,-22,6,3),(38,-27,5,3),(64,-24,5,3),(30,-34,6,4),(66,24,6,3),(50,24,7,4),(58,40,6,3),(76,48,5,3),(47,53,6,4),
    (17,42,5,3),(-3,47,5,3),(28,50,5,3),(-18,50,6,4),(18,67,7,3),(-54,66,7,3),(-38,54,6,3),(-60,40,7,4),(65,53,6,3),(-46,30,6,3),(-76,22,5,3),(-56,-15,5,3),(-40,-24,5,3),(-62,-22,5,3),(-36,6,5,2),(-76,-36,6,3),(80,-6,5,2),(-14,-3,4,2),(19,12,4,2),(-20,20,4,2)): I.cluster(x,z,r,n)
SOLID=[b for b in I.blocks if b['Name'] in('Boulder','Peak','Corner','BendRock')]   # tidak menembus batu; tidak menjorok dari bibir teras
I.decor[:]=[d for d in I.decor if d['Name']=='AO_PalmTall' or not any(I.inside(d['Position'][0],d['Position'][2],b,1.6) for b in SOLID) and all(I.height(d['Position'][0]+u,d['Position'][2]+v)>d['Position'][1]-1 for u,v in ((2,0),(-2,0),(0,2),(0,-2)))]
if __name__=='__main__' and not I.check() and '--write' in sys.argv: I.write('ThreePalms')
