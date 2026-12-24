# Denah awal Mossy Hollow (T1_MossyHollow). Dari code/: python tools/island_mossy_hollow.py --write
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
# Bentuk: cekungan Beacon (Y 3) dikelilingi punggung bukit tapal kuda (Y 7 -> 11 -> 15) yang terbuka ke depan; batang
# rebah berongga di kanan = jalan memutar ke belakang monolith; tunggul raksasa di belakang-kanan = landmark.
import sys; sys.path.insert(0,'tools')
from island_kit import Island
I=Island(150,140); D='RockDark'
# --- pantai: 4 tingkat pasir (Island_SOP 2 nomor 1)
LOW,MID,BACK=-2.0,-1.0,1.1
for x,z,w,d,t,y in (
 (-52,-71,36,18,MID,-6),(-17,-74,34,16,LOW,5),(18,-72,34,18,0,-4),(51,-73,34,18,LOW,8),
 (-38,-85,22,12,LOW,10),(6,-85,26,12,LOW,-7),(36,-84,20,11,MID,5),
 (77,-42,18,34,0,-6),(79,-8,16,34,MID,7),(78,26,18,28,MID,-7),(75,55,20,28,0,9),(89,-28,12,22,LOW,12),(89,14,11,22,LOW,-10),
 (50,75,36,16,MID,-6),(14,75,38,14,0,4),(-20,73,32,16,MID,-7),(-52,74,34,16,0,5),(-62,83,18,12,MID,-10),(-28,85,22,11,LOW,7),(30,86,24,11,LOW,-6),
 (-77,-40,18,32,0,6),(-79,-8,16,32,MID,-7),(-78,24,18,30,0,8),(-78,54,16,28,MID,-5),(-89,-26,12,22,LOW,-12),(-90,30,13,24,LOW,9)):
    I.shore(x,z,w,d,t,y)
for x,z,w,d,t,y in ((-75,-66,17,15,10.2,-18),(75,-66,14,14,9.3,15),(-74,69,16,15,12.4,20)): I.rock(x,z,w,d,t,y,D,'Corner')
# --- cekungan & punggung bukit
H=I.terrace(-1,2,64,58,3,0,'The Hollow')
L=I.terrace(-50,1,38,62,7,6,'Mossy Ridge'); B2=I.terrace(-30,47,52,36,11,-6); B3=I.terrace(18,48,50,38,15,2,'High Ridge')
I.ramp(H,'-z',-4,18,0)
I.ramp(L,'-z',-2,12,0); I.ramp(L,'+x',-8,11,3)
I.ramp(B2,'-z',-15,11,7); I.ramp(B2,'-z',12,11,3)
I.ramp(B3,'-x',2,12,11); I.ramp(B3,'+x',11,11,0)
E=I.terrace(62,-6,27,32,6,-6,'East Bank'); I.ramp(E,'-z',3,11,0); I.ramp(E,'+z',2,11,0)
# --- batang rebah: lorong 13 lebar x 12,5 tinggi, lantainya tanah
LX,LZ,LL=40,-7,58
for side in (-1,1): I.add('LogWall',(3,15,LL),(LX+side*8,-1,LZ),None,0,'Trunk')
I.add('LogRoof',(14,5.4,LL-1.6),(LX,12.5,LZ),None,0,'TrunkMoss','Hollow Trunk')
I.ramp(H,'+x',25,8,0)     # keluar dari batang -> belakang monolith
# --- tunggul raksasa, makin ke atas makin kecil, puncaknya patah
for x,z,w,d,t,y in ((47,43,21,20,27,8),(47,43,17,16,42,14),(45,42,9,12,56,20),(51.5,45,7,9,49,5)): I.rock(x,z,w,d,t,y,'Trunk','Stump')
# akar besar: >= 8 stud dari pijakan (penutup pandangan), atau serendah langkah musuh
for x,z,w,d,b,h,y in ((-27,-37,6,18,0,9,35),(15,-39,6,20,0,9.5,-50),(-6,-45,5,13,0,8.6,80),
                      (-17,-9,5,14,3,8.6,40),(15,-8,5,14,3,8.8,-40),(17,17,5,12,3,8.6,35),(2,19,13,4.5,3,8.4,8),
                      (62,38,14,5,0,9,-25)):
    I.rock(x,z,w,d,b+h,y,'Trunk','Root',b-.6)
for x,z,w,d,b,y in ((-22,8,3,13,3,-20),(3,-17,14,3,3,12),(24,3,3,12,3,10)): I.rock(x,z,w,d,b+.9,y,'Trunk','LowRoot',b-.5)
# --- rumput lumut di lantai terendah; selanya jadi jalan
for x,z,w,d,h,y in ((-50,-55,38,22,.5,5),(44,-53,34,24,.6,-5),(63,28,22,14,.55,4),(-64,48,18,30,.5,-3),(8,-60,24,12,.7,3)): I.pad(x,z,w,d,h,y)
for x,z,w,d,b,y in ((-22,72,24,8,MID,-7),(16,74,26,8,0,4),(-77,-40,10,20,0,6),(78,25,9,16,MID,-7),(52,74,22,8,MID,-6)): I.turf(x,z,w,d,b,y)
# --- puncak batu di punggung bukit (siluet) & batu pelindung
for x,z,w,d,t,y,c in ((6,64,18,12,26,-6,D),(-48,60,16,12,22,9,'Rock'),(28,62,14,11,31,12,'Rock'),(-66,22,10,16,17,-8,D)): I.rock(x,z,w,d,t,y,c,'Peak')
for x,z,b,w,h,d,t in ((-60,-14,7,6,8.4,6,20),(-22,40,11,6,8.6,5,-20),(63,-62,0,8,9.4,6,-15),(67,-5,6,5,8.6,6,25),(-62,-50,.5,7,8.8,6,-20)): I.rock(x,z,w,d,b+h,t,D,'Boulder',b-.6)
# --- pohon tajuk kotak gelap
def tree(x,z,b,h,t,c,y):
    I.add('TreeTrunk',(t,h,t),(x,b-.5,z),None,y,'Trunk')
    I.add('TreeLeaves',(c,h*.34,c*.86),(x,b+h*.72,z),None,y+12,'Leaves'); I.add('TreeLeaves',(c*.66,h*.24,c*.7),(x+1.5,b+h*1.03,z-1),None,y+40,'Leaves')
for a in ((-59,10,7,30,4,20,10),(-42,-20,7,25,3.4,16,35),(-40,52,11,28,3.8,18,20),(-65,-58,.5,27,3.6,17,50),(55,-54,.6,30,4,19,15),(68,-15,6,24,3.4,15,60),(70,33,.55,26,3.6,16,30),(-65,54,.5,28,3.8,17,70),(14,46,15,24,3.4,15,25)): tree(*a)
# --- titik isi
I.groups['Places']={'Beacon':dict(Position=(-1,3,5)),'Arrival':dict(Position=(-14,0,-58))}
I.points('Enemy','E',[(-10,3,2),(9,3,4),(-1,3,-7),(6,3,-6),(9,3,12),(-7,3,13), (41.5,0,25.2),(47,0,28), (-1,3,-22),(-50,7,-5),(-24,11,54),(26,15,45),(60,6,4),(-45,.5,-52)])
I.points('Tool','T',[(26,3,24),(-60,7,-22),(-36,11,60),(32,15,40),(66,6,6)])
I.points('Container','C',[(-38,.5,-56),(8,.7,-60),(44,.6,-60),(26,3,-20),(-26,3,18),(-44,7,16),(-62,7,0),(-50,11,48),(2,15,42),(54,6,-14),(60,.55,25),(-62,.5,42)])
I.points('Mark','M',[(-27,3,-20),(27,3,14),(67,.55,25)])
# susunan tanaman bawah berganti tiap kelompok, supaya tidak berulang
PLANTS=(('MistFern','MistMoss','MistFern'),('MistMushroom','MistFern','MistMoss'),('MistFern','MistFern','MistMushroom'),('MistMoss','MistFern','MistMoss','MistMushroom'))
for x,z,r,n in ((-22,-4,7,4),(20,-14,6,4),(22,22,6,3),(-20,20,7,3),(-60,-8,7,5),(-57,15,6,4),(-40,-10,5,2),(-38,54,8,5),(-20,58,6,3),(16,52,8,5),(34,54,5,3),(-54,-56,9,6),(50,-54,9,6),(8,-58,7,3),(64,-10,7,5),(64,29,7,4),(-64,50,8,6),(-22,72,8,4),(16,74,8,4),(-77,-40,7,4),(52,74,7,3)):
    I.cluster(x,z,r,n,PLANTS[int(abs(x*7+z))%len(PLANTS)])
WOOD=[b for b in I.blocks if b['Name'] in('Root','LowRoot','Stump','LogRoof','LogWall')]   # tanaman tidak tumbuh di atas kayu (mesh-nya bulat: tanamannya melayang)
I.decor[:]=[d for d in I.decor if not any(I.inside(d['Position'][0],d['Position'][2],b,1.2) for b in WOOD)]
# pohon jadi berdiri di batang TreeTrunk (urut seperti daftar pohon di atas); kotak daunnya hanya tampil di layout polos
KIND=(('MistGiant',.92,20),('MistStilt',.95,200),('MistGiant',.86,130),('MistSnag',1.05,40),('MistGiant',1.0,250),('MistStilt',.88,330),('MistSnag',.92,170),('MistStilt',1.04,100),('MistSnag',.84,290))
TRUNKS=[b for b in I.blocks if b['Name']=='TreeTrunk']; assert len(TRUNKS)==len(KIND)
for b,(name,scale,yaw) in zip(TRUNKS,KIND):
    x,y,z=b['Position']; w=dict(MistGiant=4.2,MistStilt=3.4,MistSnag=3)[name]*scale
    if name=='MistStilt': b['Size']=(round(w,2),12,round(w,2))   # batangnya condong: kolisi tegaknya hanya sampai setinggi pemain
    else: b['Size']=(round(w,2),b['Size'][1],round(w,2))
    I.decor=[d for d in I.decor if (d['Position'][0]-x)**2+(d['Position'][2]-z)**2>(3.2 if name!='MistStilt' else 6)**2]   # tidak tumbuh di dalam akar
    I.decor.append(dict(Name=name,Position=(x,y+.45,z),Yaw=yaw,Scale=scale))
if not I.check() and '--write' in sys.argv: I.write('MossyHollow')
