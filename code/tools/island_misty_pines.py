# Denah Misty Pines (T1_MistyPines). Dari code/: python tools/island_misty_pines.py --write
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
# Bentuk (Island_SOP 2.3, tanpa depan & belakang): bukit di tengah yang turun ke segala arah. Hamparan hutan (Y 0,8) ->
# empat teras lingkar (Y 3 / 3,5 / 4 / 3,5, saling tersambung jadi putaran) -> dua bahu (Y 6,2) -> puncak Beacon (Y 9).
# Pilar camar berdiri lepas di sudut puncak = landmark; empat jalan naik dari empat pantai.
import sys; sys.path.insert(0,'tools')
from island_kit import Island
I=Island(160,150); D='RockDark'
# --- pantai: 3 tingkat pasir (Island_SOP 2 nomor 1)
LOW,MID=-2.0,-1.0
for x,z,w,d,t,y in (   # tetangga setingkat berderet, supaya menyatu jadi hamparan lebar, bukan papan selang-seling
 (-58,-73,38,22,MID,9),(-22,-78,38,22,0,-5),(14,-77,42,20,MID,6),(50,-74,36,22,0,-9),(-43,-88,36,15,LOW,-8),(-2,-92,38,13,LOW,5),(38,-88,34,14,LOW,-10),
 (81,-52,20,32,MID,-8),(84,-18,18,40,0,6),(83,20,20,40,MID,-6),(79,54,22,34,0,9),(95,-34,13,34,LOW,9),(96,12,12,38,LOW,-7),(92,46,13,28,LOW,10),
 (54,77,38,22,MID,-8),(18,79,40,20,0,5),(-20,77,40,20,MID,-6),(-56,75,36,20,0,8),(38,92,34,14,LOW,-6),(-8,92,40,13,LOW,6),(-44,88,30,12,LOW,-9),
 (-82,54,20,34,MID,-8),(-85,18,18,40,0,6),(-83,-20,20,40,MID,-6),(-80,-54,20,30,0,8),(-95,36,13,34,LOW,8),(-96,-8,12,40,LOW,-7),(-92,-44,13,28,LOW,9)):
    I.shore(x,z,w,d,t,y)
# --- hamparan lantai hutan: dua-tiga pelat besar tumpang tindih di tiap sudut; celah di antaranya = jalan pasir ke tangga
for x,z,w,d,h,y in ((-53,-48,46,42,.72,7),(-66,-26,27,34,.5,-6),(-36,-63,30,18,.92,-5),
                    (46,-52,54,38,.80,-5),(66,-32,25,40,.55,7),(25,-64,24,18,.45,9),
                    (56,49,42,44,.66,6),(69,29,18,28,.88,-8),(34,64,32,17,.45,-5),
                    (-52,52,48,38,.84,-5),(-67.5,32,23,36,.60,7),(-28,65,30,15,.48,5)): I.pad(x,z,w,d,h,y)
# rumput menjulur ke pantai di empat tepi, supaya pasirnya tidak gersang dan garis hutannya tidak lurus
for x,z,w,d,y in ((54,-76,26,16,-9),(81,55,16,26,9),(-60,77,26,15,8),(-77,-50,16,22,5)): I.turf(x,z,w,d,0,y)
# --- teras lingkar: tingginya selisih 0,5 dan saling menumpuk di sudut, jadi bisa dikelilingi tanpa turun
Dn=I.terrace(-5,-39,72,36,3,-3,'Fern Shelf'); Lf=I.terrace(-41,3,36,66,3.5,-5,'West Pines')
Rt=I.terrace(42,-1,36,66,3.5,4,'East Pines'); Up=I.terrace(4,42,74,32,4,3,'North Pines')
# --- bahu & puncak
LS=I.terrace(-37,-7,18,27,6.2,8,'West Shoulder'); RS=I.terrace(38,8,18,27,6.2,-7,'East Shoulder')
S=I.terrace(0,1,62,52,9,4,'Beacon Summit')
I.ramp(Dn,'-z',2,14,0); I.ramp(Lf,'-x',6,14,0); I.ramp(Up,'+z',4,14,0); I.ramp(Rt,'+x',8,14,0)     # empat pantai -> teras lingkar
I.ramp(S,'-z',-8,13,3); I.ramp(S,'+z',3,13,4)                                                     # langsung ke puncak
I.ramp(LS,'+z',-1,11,3.5); I.ramp(S,'-x',6,12,6.2); I.ramp(RS,'-z',1,11,3.5); I.ramp(S,'+x',-5,12,6.2)   # lewat bahu
# --- pilar camar: tiga menara batu lepas, tinggi dan arahnya berbeda, di sudut puncak
PILLAR=((27,23,14,13,60,24,'Rock'),(24.5,33.5,10,9,35,-14,D),(35,14.5,9,10,46,38,'Rock'))
for x,z,w,d,t,y,c in PILLAR: I.rock(x,z,w,d,t,y,c,'Peak')
next(b for b in I.blocks if b['Name']=='Peak')['Label']='Gull Pillar'
# --- menara kecil lepas di pantai (gema pilar camar), tersebar tidak simetris
for x,z,w,d,t,y,c in ((-73,-56,11,9,17,20,D),(-57,-69,7,7,11.5,-15,D),(82,-14,9,11,15,-15,'Rock'),(67,61,11,10,22,30,D),(-82,30,10,9,14,-25,'Rock'),(-30,-23,8,8,21,30,'Rock')): I.rock(x,z,w,d,t,y,c,'Peak')
# --- batu pelindung: satu-dua di tiap sisi, dengan celah pandang
for x,z,b,w,h,d,y in ((16,-50,3,8,8.8,6,-18),(-19,-73,0,8,8.9,7,20),(56,-22,3.5,7,8.8,6,-20),(-22,51,4,8,8.7,6,15),(-54,24,3.5,6,8.6,8,-12), (9,-23.2,9,7,8.6,6,-8),(-71,-13,0,8,9.2,7,14)):
    I.rock(x,z,w,d,b+h,y,D,'Boulder',b-.6)
# --- pohon: berkelompok 2-3 di sela arah datang, supaya Beacon dan pilar terbaca dari laut. (x, z, putaran, ukuran, jenis)
T,W,Y='PineTall','PineTwin','PineYoung'; KIND=[]
for x,z,yaw,s,kind in ((-45.7,-59.2,20,1.04,T),(-60,-40,140,.92,T),(-38,-62,75,.95,Y),(-66,-22,210,1.1,Y),
    (61,-46.6,300,1.0,T),(73.5,-38,60,.9,W),(68.3,-49.6,10,.86,Y),(28,-62,95,1.12,Y),
    (62,44,130,1.06,T),(46,55,250,.93,T),(70,28,40,1.0,Y),(30,66,320,.88,Y),
    (-48,58,190,.98,T),(-72.5,53,25,1.0,W),(-34,69.5,280,1.08,Y),(-70,24,110,.9,Y),
    (27,-42.7,155,.9,T),(-34,-47,70,.86,W),(-55.8,-8.2,245,.94,T),(-33,21,0,.84,Y),(43.7,26.6,85,.95,T),(54,-8,30,.8,Y),(-9,38.2,215,.9,T),(-12,53,5,.94,Y),(33,46,60,.88,W),
    (-16.5,21.2,170,.88,T),(25,-19,330,.84,W),(-25,-10,50,.82,Y)):
    b=I.height(x,z); w,h=dict(PineTall=(2.4,33),PineTwin=(3.0,8.6),PineYoung=(1.2,16))[kind]   # kembar: kolisi pangkalnya saja
    I.add('TreeTrunk',(round(w*s,2),max(h*s,8.6)+.5,round(w*s,2)),(x,b-.5,z),None,yaw,'Trunk'); KIND.append((kind,s,yaw,b))
# --- titik isi: enam pertama menjaga Beacon, dua berikutnya di jalur naik timur & barat
I.groups['Places']={'Beacon':dict(Position=(-3,9,0)),'Arrival':dict(Position=(-8,0,-64))}
I.points('Enemy','E',[(-16,9,-12),(12,9,-15),(20,9,2),(-20,9,8),(2,9,17),(-3,9,-14),(47,3.5,-20),(-46,3.5,20),(6,4,46),(-10,3,-46)])
I.points('Tool','T',[(8,9,12),(-55,.84,56),(-38,6.2,-12),(43,6.2,11),(48,.8,-56)])
I.points('Container','C',[(-22,9,-19),(18.5,9,-19),(-41,3.5,-25),(-46,3.5,30),(-24,3,-50),(14,3,-38),(52,3.5,1),(47,3.5,-28),(28,4,52),(-10,4,45),(60,.66,54),(-64,.72,-50)])
I.points('Mark','M',[(-20,9,-2),(24,4,42),(-60,.72,-34)])
# --- tanaman bawah: berkelompok di kaki pohon & batu, di semua seperempat
MIX=(('PineBerry','PineGrass','PineGrass'),('PineGrass','PineBerry','PineGrass','PineBerry'),('PineGrass','PineGrass'))
for x,z,r,n in ((-46,-56,8,4),(-62,-44,8,4),(-70,-30,7,4),(48,-56,9,4),(68,-42,9,5),(28,-65,6,3),(62,48,9,5),(46,58,7,3),(69,28,7,4),(-52,56,9,4),(-70,48,8,4),(-32,66,8,4),(-70,28,7,4),(62,-60,8,4),(70,60,6,3),(-28,-64,6,3),(56,-78,7,3),(82,56,7,4),(-60,78,7,3),(-82,-48,6,3),
    (20,-48,7,4),(-36,-46,6,3),(-14,-52,6,3),(-52,-22,7,4),(-54,-6,6,3),(-50,26,6,3),(54,-14,7,4),(52,22,7,4),(48,-28,6,2),(-24,46,8,4),(32,44,7,4),(6,53,7,3),(-12,40,6,3),(-34,20,5,2),
    (-18,19,6,3),(24,-18,6,3),(-26,-16,5,2),(14,22,6,3),(-37,-15,5,2),(42,15,5,2),(26,-6,5,2),(4,-22,4,1),(-26,14,5,2)):
    I.cluster(x,z,r,n,MIX[int(abs(x*5+z*3))%len(MIX)])
SOLID=[b for b in I.blocks if b['Name'] in('Boulder','Peak')]
I.decor[:]=[d for d in I.decor if not any(I.inside(d['Position'][0],d['Position'][2],b,2.0) for b in SOLID)]
# rumpun yang menjorok dari bibir teras akan tampak melayang: dibuang
I.decor[:]=[d for d in I.decor if all(I.height(d['Position'][0]+u,d['Position'][2]+v)>d['Position'][1]-.35 for u,v in ((2.6,0),(-2.6,0),(0,2.6),(0,-2.6),(1.8,1.8),(1.8,-1.8),(-1.8,1.8),(-1.8,-1.8)))]
TR=[b for b in I.blocks if b['Name']=='TreeTrunk']
I.decor[:]=[d for d in I.decor if all((d['Position'][0]-b['Position'][0])**2+(d['Position'][2]-b['Position'][2])**2>(2.2 if k[0]==Y else 3.4)**2 for b,k in zip(TR,KIND))]
for b,(kind,s,yaw,y) in zip(TR,KIND): I.decor.append(dict(Name=kind,Position=(b['Position'][0],round(y-.05,2),b['Position'][2]),Yaw=yaw,Scale=s))
# batang tumbang: tanpa kolisi di game, jadi di pinggir hutan, di luar jalur
for x,z,yaw,s in ((-70,-42,70,1.0),(68,-46,130,.9),(56,33,20,1.05),(-67,40,75,.85)): I.plant('PineLog',x,z,s,yaw)
if __name__=='__main__' and not I.check() and '--write' in sys.argv: I.write('MistyPines')
