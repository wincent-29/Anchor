# Denah awal Mossy Hollow (T1_MossyHollow). Dari code/: python tools/island_mossy_hollow.py --write
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
# Bentuk (Island_SOP 2.3, tanpa depan & belakang; arah tema Bog: rendah & terbuka): teras Beacon (Y 5) di tengah, dikelilingi
# empat hamparan lumut rendah (Y 2,4-3) dan satu gundukan (Y 6,4); batang rebah berongga di timur = jalan memutar dari
# pantai ke sisi lain monolith; tunggul raksasa asal batang itu di seberangnya. Keduanya landmark dari semua arah.
import sys; sys.path.insert(0,'tools')
from island_kit import Island
I=Island(150,140); D='RockDark'
# --- pantai: 3 tingkat pasir (Island_SOP 2 nomor 1)
LOW,MID=-2.0,-1.0
for x,z,w,d,t,y in (
 (-52,-71,36,18,MID,-6),(-17,-74,34,16,LOW,5),(18,-72,34,18,0,-4),(51,-73,34,18,LOW,8),
 (-38,-85,22,12,LOW,10),(6,-85,26,12,LOW,-7),(36,-84,20,11,MID,5),
 (77,-42,18,34,0,-6),(79,-8,16,34,MID,7),(78,26,18,28,MID,-7),(75,55,20,28,0,9),(89,-28,12,22,LOW,12),(89,14,11,22,LOW,-10),
 (50,75,36,16,MID,-6),(14,75,38,14,0,4),(-20,73,32,16,MID,-7),(-52,74,34,16,0,5),(-62,83,18,12,MID,-10),(-28,85,22,11,LOW,7),(30,86,24,11,LOW,-6),
 (-77,-40,18,32,0,6),(-79,-8,16,32,MID,-7),(-78,24,18,30,0,8),(-78,52,16,34,MID,-5),(-89,-26,12,22,LOW,-12),(-90,30,13,24,LOW,9),(-76,71,20,16,MID,-20),(77,9,14,18,MID,4),(77,-24,14,16,MID,-4),(77,41,14,14,MID,5),(-77,-24,14,14,MID,-4),(-34,-70,14,12,MID,3),(-77,9,14,16,MID,4),(-4,74,14,12,MID,-4)):
    I.shore(x,z,w,d,t,y)
# sumbat LOW di sela pelat: tanpa ini celahnya terbaca garis hitam dari laut
for x,z,w,d in ((-86,9,8,8),(-86,-12,7,7),(-86,-38,8,8),(-87,42,8,7),(-85,70,9,8),(-49,-80,9,8),(-36,-78,8,7),(-16,81,8,8),(.5,-76,8,12),(17,82,8,9),(19,-81,8,8),(23,-85,8,9),(27,-80,8,8),(46,81,8,8),(48,-81,9,8),(85,-39,8,9),(86,25,9,8),(-34,79,9,8),(-41,80,8,8),(-70,81,8,8)):
    I.shore(x,z,w,d,LOW)
# --- teras tengah & hamparan lumut di sekelilingnya (undakan 2-2,6 supaya tidak jadi tembok)
H=I.terrace(-4.75,2,56.5,52,5,0,'The Hollow')
S=I.terrace(-15,-37,56,30,2.5,-4,'South Moss'); W=I.terrace(-47,-6,32,46,3,5,'West Moss')
N=I.terrace(-5,42.5,43,30,2.4,4,'North Moss'); E=I.terrace(56,-4,29,36,2.7,-4,'East Bank')
K=I.terrace(-41,-3,21,24,6.4,9,'Moss Knoll')
I.terrace(-35.7,14,9.4,8.6,2.8,3)   # menutup celah sempit di antara gundukan, tanjakan, dan teras tengah
I.ramp(S,'-z',4,14,0); I.ramp(W,'-x',4,14,0); I.ramp(N,'+z',4,14,0); I.ramp(E,'-z',3,13,0); I.ramp(E,'+z',3,13,0)
I.ramp(H,'-z',-7,14,2.5); I.ramp(H,'+z',-4,14,2.4); I.ramp(K,'-z',0,11,3); I.ramp(K,'+z',0,11,3); I.ramp(H,'-x',20,11,0)
I.ramp(K,'+x',0,11,5)
I.terrace(19.5,31.6,20,16.4,2.2,0)   # sambungan North Moss ke kaki tunggul (dulu kantong buntu)
# --- batang rebah: lorong 13 lebar x 12,5 tinggi, lantainya tanah
LX,LZ,LL=33,-7,38
for side in (-1,1): I.add('LogWall',(3,15,LL),(LX+side*8,-1,LZ),None,0,'Trunk')
I.add('LogRoof',(14,5.4,LL-1.6),(LX,12.5,LZ),None,0,'TrunkMoss','Hollow Trunk')
I.ramp(H,'+x',17,10,0)     # keluar dari batang -> sisi lain monolith
# --- tunggul raksasa, makin ke atas makin kecil, puncaknya patah
SX,SZ=32.5,36
for x,z,w,d,t,y in ((0,0,20,19,24,43),(0,0,16,15,31,48),(1.6,4,8,8,41,20),(-4,1,7,8,36,5)): I.rock(SX+x,SZ+z,w,d,t,y,'Trunk','Stump')
# akar tinggi: pusatnya tepat di kulit tunggul / ujung batang, jadi separuhnya tertanam dan separuhnya menjalar keluar lalu
# menyelam ke tanah. Puncaknya >= 8 stud dari semua pijakan. Jangan berdiri lepas: terbaca gundukan, bukan akar.
for x,z,w,d,h,y in ((42,38.5,4.6,16,11,104),(23,39.5,4.0,19,10.8,-72),(33,45.5,3.6,14,10.4,10),(42.7,-25,3.8,20,11,0),(42,10,3.4,15,10.6,0)):
    I.rock(x,z,w,d,h,y,'Trunk','Root',-.6)
# akar rendah: merayap dari tunggul dan batang ke sekeliling monolith (Skeleton bangkit di selanya)
for x,z,w,d,b,h,y in ((14,20,2.8,18,5,.9,42),(-20,2,2.2,16,5,.8,24),(15,-12,2.8,18,5,.9,72),(14,6,2.6,17,5,.85,-66),(9,-20,2,24,5,.7,84),(-1,17,2.2,16,5,.75,100),
                      (5,44,2.4,16,2.4,.9,80),(22,57,3,18,.7,.8,-20),(55,45,2.6,18,.55,.8,60),(23,-33,2.4,13,0,.9,-20),(47,-41,2.4,18,.6,.8,20)):
    I.rock(x,z,w,d,b+h,y,'Trunk','LowRoot',b-.5)
# --- rumput lumut di lantai terendah; selanya jadi jalan
# petak rumput berlubang + genangan (Ref_World_Bog_ARK): cekungnya setebal rumput (±0,5), jadi pemain & AI tetap berjalan lewat.
# 4 'PondPad' + 1 'Stream' (air, tanpa kolisi) per genangan; source/island_extra_MossyHollow.py menyatukannya & memberi tepi lumut.
import math
PONDS=((-53,-52,38,26,.5,5,-48,-53,8,7),(38,-50,48,26,.6,-5,24.5,-50,13.5,10),(-54,45,38,34,.5,-5,-45,47,12,9))   # petak (x,z,w,d,tebal,yaw), lubang (x,z,w,d)
for x,z,w,d,h,y,cx,cz,a,b in PONDS:
    t=math.radians(y);lx=(cx-x)*math.cos(t)-(cz-z)*math.sin(t);lz=(cx-x)*math.sin(t)+(cz-z)*math.cos(t);X0,X1,Z0,Z1=lx-a/2,lx+a/2,lz-b/2,lz+b/2
    for x0,x1,z0,z1 in((-w/2,X0,-d/2,d/2),(X1,w/2,-d/2,d/2),(X0,X1,-d/2,Z0),(X0,X1,Z1,d/2)):
        u,v=(x0+x1)/2,(z0+z1)/2;I.pad(x+u*math.cos(t)+v*math.sin(t),z-u*math.sin(t)+v*math.cos(t),x1-x0,z1-z0,h,y,name='PondPad')
    I.add('Stream',(a,.2,b),(cx,0,cz),None,y,'Water')
for x,z,w,d,h,y in ((56,38,34,34,.55,6),(30,58,30,16,.7,-4),(-24,63,22,14,.6,3),(-68,-20,10,26,.7,4)): I.pad(x,z,w,d,h,y)
for x,z,w,d,b,y in ((-46,75,24,8,0,5),(16,75,26,8,0,4),(-77,-40,10,20,0,6),(78,25,9,16,MID,-7),(48,-74,22,9,LOW,8),(18,-72,22,9,0,-4)): I.turf(x,z,w,d,b,y)
# --- batu berdiri: satu-dua per sisi, ramping dan berjauhan, supaya pandangan ke dalam tetap terbuka
for x,z,w,d,t,y,c in ((71,-50,10,9,13,15,D),(-57,-61,9,8,11.5,-18,D),(-68,56,9,8,10.5,30,D)): I.rock(x,z,w,d,t,y,c,'Peak')
for x,z,b,w,h,d,t in ((-58,-18,3,7,8.6,6,20),(6,-60,0,6,8.8,6,25)): I.rock(x,z,w,d,b+h,t,D,'Boulder',b-.6)
# --- pohon set Bog (rimbun, acuan Ref_World_Bog_ARK): pohon tua di tiga sudut, pohon payung di sela-selanya. Batangnya kurus &
# tajuknya di atas kepala, jadi pandangan ke Beacon tetap terbuka
TREES=(('BogElder',-40,-60,.95,20),('BogElder',45,-55,.85,215),('BogElder',-33,64,.9,130),
       ('BogUmbrella',62,-18,1.0,60),('BogUmbrella',-14,50,.95,25),('BogUmbrella',-61,37,1.0,50),('BogTwin',-60,8,1.1,25),
       ('BogUmbrella',-64,-46,1.0,100),('BogTwin',-8,-50,1.1,200),('BogUmbrella',22,-60,1.05,310),('BogTwin',57,-38,1.05,80),('BogTwin',66,24,1.1,10),
       ('BogUmbrella',66,52,1.1,150),('BogUmbrella',42,56,.95,240),('BogTwin',12,60,1.05,330),('BogUmbrella',-46,60,1.0,280))
for name,x,z,s_,y in TREES:
    b=round(I.height(x,z),2);w,h,c=dict(BogElder=(4.4,11,30),BogUmbrella=(1.9,5.6,15),BogTwin=(2.6,5.6,15))[name];top=dict(BogElder=14,BogUmbrella=9.6,BogTwin=6.6)[name]*s_
    I.add('TreeTrunk',(round(w*s_,2),h,round(w*s_,2)),(x,b-.5,z),None,y,'Trunk');I.add('TreeLeaves',(c*s_,3.5,c*s_*.86),(x,b+top,z),None,y+12,'Leaves')
# --- titik isi: enam pertama bangkit dari sela akar di sekeliling Beacon
I.groups['Places']={'Beacon':dict(Position=(-3,5,2)),'Arrival':dict(Position=(-14,0,-62))}
I.points('Enemy','E',[(-11,5,-6),(7,5,-7),(17,5,-2),(4,5,23),(-14,5,17),(-26,5,6), (33,0,-29.5),(37,0,20), (-12,2.5,-38),(-41,6.4,-3),(-1,2.4,38),(55,2.7,-6),(62,.55,30),(-50,.5,-44)])
I.points('Tool','T',[(8,5,-18),(-46,6.4,2),(49,.55,25),(-54,.5,42),(56,.6,-46)])
I.points('Container','C',[(-60,.5,-46),(-26,2.5,-40),(34,.6,-46),(52,2.7,-14),(21,5,1),(-22,5,24),(-52,3,-24),(-60,3,-4),(-52,.5,58),(4,2.4,51),(66,.55,36),(38,.7,63)])
I.points('Mark','M',[(-28,5,-19),(58,.55,50),(-36,.5,38)])
# susunan tanaman bawah berganti tiap kelompok, supaya tidak berulang
PLANTS=(('BogFern','BogMoss','BogFern'),('BogMoss','BogFern','BogReed'),('BogFern','BogReed','BogMoss'),('BogMoss','BogFern','BogPitcher','BogMoss'),('BogReed','BogFern','BogReed','BogMoss'))
for x,z,r,n in (   # hamparan tengah, lalu tiap seperempat pulau; sela antarkelompok tetap kosong untuk bertarung
 (-29,-6,4,5),(-28,-16,6,5),(-14,-19,6,5),(19,-16,5,4),(20,12,5,5),(-16,12,5,4),(-27,16,5,4),(12,24,5,4),
 (-36,-34,7,7),(-20,-47,6,5),(6,-34,6,6),(-4,-46,5,4),(-60,-50,9,9),(-44,-56,8,8),(-68,-22,6,5),(-54,-8,6,5),(-57,-24,5,4),(-38,-26,5,4),(-77,-40,7,5),
 (28,-56,8,8),(46,-50,9,9),(56,-42,6,5),(63,-18,7,7),(50,-20,5,4),(57,10,7,6),(66,-2,5,4),(48,-74,7,5),(18,-72,7,5),(78,25,6,4),
 (64,46,8,8),(48,46,8,7),(62,28,7,6),(46,30,5,4),(24,38,7,6),(4,52,6,5),(28,50,6,5),(34,60,9,8),(20,60,6,5),(16,75,8,5),
 (-44,36,8,8),(-62,38,8,8),(-64,56,7,7),(-44,56,8,8),(-30,60,6,6),(-18,66,6,5),(-46,75,8,5),(-54,12,5,4)):
    I.cluster(x,z,r,n,PLANTS[int(abs(x*7+z))%len(PLANTS)])
WOOD=[b for b in I.blocks if b['Name'] in('Root','LowRoot','Stump','LogRoof','LogWall')]   # tanaman tidak tumbuh di atas kayu (mesh-nya bulat: tanamannya melayang)
I.decor[:]=[d for d in I.decor if not any(I.inside(d['Position'][0],d['Position'][2],b,1.2) for b in WOOD)]
# pohon jadi berdiri di batang TreeTrunk; kotak daunnya hanya tampil di layout polos
SPOTS=[v['Position'] for g in I.groups.values() for v in g.values()]
for (name,x,z,s_,yaw),b in zip(TREES,[b for b in I.blocks if b['Name']=='TreeTrunk']):
    near=min(((v[0]-x)**2+(v[2]-z)**2)**.5 for v in SPOTS); assert near>b['Size'][0]/2+3,(name,x,z,near)
    # tajuk pohon payung setinggi batu berdiri: tidak boleh menembusnya (tajuk pohon tua lebih tinggi, cukup batangnya)
    for r in I.blocks:
        if r['Name'] in('Peak','Boulder','Stump','LogWall') and (name!='BogElder' or r['Name'] in('Stump','LogWall')):
            dx,dz=x-r['Position'][0],z-r['Position'][2];gx,gz=max(0,abs(dx)-r['Size'][0]/2),max(0,abs(dz)-r['Size'][2]/2);reach=dict(BogElder=14,BogUmbrella=8.4,BogTwin=9)[name]*s_
            if (gx*gx+gz*gz)**.5<reach: print('TAJUK MENEMBUS',name,(x,z),r['Name'],r['Position'][::2],round((gx*gx+gz*gz)**.5,1),'<',round(reach,1))
    I.decor=[d for d in I.decor if (d['Position'][0]-x)**2+(d['Position'][2]-z)**2>(4.6 if name=='BogElder' else 2.8)**2]   # tidak tumbuh di dalam akar
    I.decor.append(dict(Name=name,Position=(x,round(b['Position'][1]+.45,2),z),Yaw=yaw,Scale=s_))
# teratai di air, lalu alang-alang, pakis, dan kantong semar mengitari tepinya (sela dibiarkan terbuka untuk lewat)
for n,(_,_,_,_,h,y,cx,cz,a,b) in enumerate(PONDS):
    I.decor=[d for d in I.decor if d['Name'].startswith(('BogE','BogU','BogT')) or max(abs(d['Position'][0]-cx)-a/2,abs(d['Position'][2]-cz)-b/2)>2.6]
    for u,v,s_,yaw in(((-.17,.08,1.0,40),(.30,-.22,.62,200)) if a>9 else ((0,0,.78,120),)):I.decor.append(dict(Name='BogLily',Position=(round(cx+u*a,2),.28,round(cz+v*b,2)),Yaw=yaw+n*70,Scale=s_))
    for i in range(11):
        q=2*math.pi*(i+.3*(i%2))/11+n
        if i in(2,3,7,8):continue
        px,pz=cx+math.cos(q)*(a/2+2.3),cz+math.sin(q)*(b/2+2.3)
        if min(math.dist((px,pz),(v[0],v[2])) for v in SPOTS)<4.2 or any(I.inside(px,pz,r,1.4) for r in WOOD+[r for r in I.blocks if r['Name'] in('Peak','Boulder','TreeTrunk')]) or abs(I.height(px,pz)-h)>.02:continue
        name=('BogReed','BogMoss','BogFern','BogReed','BogPitcher','BogMoss','BogFern')[(i+n)%7];I.plant(name,px,pz,dict(BogReed=.85,BogFern=.7,BogPitcher=.85,BogMoss=.7)[name]*I.rng.uniform(.9,1.12))
from collections import Counter; print(Counter(d['Name'] for d in I.decor))
if not I.check() and '--write' in sys.argv: I.write('MossyHollow')
