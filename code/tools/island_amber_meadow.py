# Denah Amber Meadow (T1_AmberMeadow). Dari code/: python tools/island_amber_meadow.py --write
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
# Revisi user 2026-12-24: pulau tanpa depan & belakang (Island_SOP 2.3). Padang naik ke tengah dari segala arah:
# pasir (-2..0) -> padang (0,9 / 1,75 / 2,6) -> lingkar bahu (Y 5) -> padang Beacon (Y 7,8). Empat ceruk pasir menyebar di
# antara gundukan padang. Batu kepiting berdiri lepas di bahu barat, dekat tengah, menghadap serong ke laut barat daya:
# dari arah itu Beacon tampak di antara kedua capitnya.
import sys, math; sys.path.insert(0,'tools')
from island_kit import Island
I=Island(164,146); D='RockDark'
# --- pantai: 3 tingkat pasir di sekeliling; celah antar-lengan = mulut ceruk (arah 30, 120, 210, 300)
LOW,MID=-2.0,-1.0
for x,z,w,d,t,y in (
 (-50,-74,46,24,0,-6),(-6,-75,34,22,0,5),(-34,-86,34,13,MID,7),(-2,-86,22,11,MID,-8),(-22,-91,26,9,LOW,-4),(-66,-84,22,11,MID,12),
 (26,-72,34,13,MID,4),(28,-78,22,8,LOW,-6),(62,-74,38,22,0,7),(58,-84,26,12,MID,-7),(72,-86,20,10,LOW,9),
 (84,-48,16,34,0,-6),(85,-14,19,34,0,5),(93,-30,12,28,MID,8),(96,-6,10,26,LOW,-7),(81,24,13,34,MID,-4),(87,26,8,20,LOW,7),(85,56,17,30,0,-8),(93,58,11,22,MID,6),(97,50,8,17,LOW,-10),
 (60,76,38,20,0,-5),(16,75,40,21,0,6),(42,86,30,12,MID,6),(10,86,24,11,MID,-7),(26,91,26,9,LOW,4),(66,86,20,10,LOW,-9),
 (-20,72,34,13,MID,-5),(-22,78,20,8,LOW,7),(-58,74,40,22,0,6),(-54,84,26,12,MID,-8),(-67,85,20,12,LOW,5),
 (-85,50,17,32,0,7),(-86,16,17,34,0,-5),(-94,34,12,28,MID,-9),(-96,8,10,26,LOW,6),(-81,-22,13,34,MID,5),(-87,-22,8,20,LOW,-8),(-85,-54,17,28,0,-7),(-93,-54,11,20,MID,9),
 (-88,-4,15,18,MID,4),(85.5,6,12,11,MID,-5),(88,39,10,9,LOW,3),(-24,-76,9,13,MID,-7),(39,77,12,15,MID,5),(-53,-86.5,12,7,LOW,3),(25,84,9,10,LOW,-4),(-35,79,12,9,LOW,-5),(-86,-40,13,9,LOW,6)):   # baris terakhir menutup celah air sempit
    I.shore(x,z,w,d,t,y)
# --- empat gundukan padang (undakan <= 1,0: dijalani dari mana saja), dipisah ceruk pasir yang masuk ke dalam
def swell(x,z,w,d,top,y,label=None): return I.pad(x,z,w,d,top,y,label=label) if top<=1 else I.terrace(x,z,w,d,top,y,label,'Terrace')
for a in ((-14,-48,70,32,.9,4,'North Meadow'),(-54,-40,36,40,.75,-7),(62,-34,34,50,.85,6,'East Meadow'),(46,-52,26,22,.7,-9),
          (50,44,54,42,.9,-5,'South Meadow'),(20,56,34,22,.75,7),(-62,34,32,52,.85,-5,'West Meadow'),(-42,54,36,24,.7,8),
          (-13,-40,58,28,1.75,-5),(56,-24,28,38,1.75,8),(38,38,54,34,1.75,4),(-52,29,30,46,1.75,6),(-44,-24,34,28,1.6,10),
          (0,2,92,72,2.6,-3),(50,-14,24,32,2.3,-6),(26,34,42,24,2.45,-6),(-46,24,26,40,2.45,-4),(-18,-34,38,22,2.45,7),(53,2,20,36,1.6,5),(-46,2,20,32,1.4,-6),(-12,36,40,14,1.6,-4)): swell(*a)
# --- lingkar bahu (Y 5) & padang Beacon (Y 7,8)
W=I.terrace(-28,13,44,44,5.2,-6,'Crab Shoulder')
N=I.terrace(2,-27,40,17,4.9,5)
E=I.terrace(46,-6,20,44,5.05,-5)
S=I.terrace(18,25,38,16,4.75,4)
H=I.terrace(18,-3,56,48,7.8,-3,'Monolith Meadow')
# lereng undakan alami di dua sudut (tanpa tangga): bahu -> padang
for a in ((-31,-12,20,14,4.35,14),(-34,-17,20,12,3.5,4),(40,20.5,19,14,4.05,-14),(45,24,20,14,3.35,8)): swell(*a)
I.ramp(N,'-z',-4,14,2.5); I.ramp(E,"+x",7,13,0); I.ramp(S,'+z',-3,14,2.45); I.ramp(W,'-x',8,13,2.5); I.ramp(W,'+z',4,12,2.45)
I.ramp(H,'-z',-10,12,4.9); I.ramp(H,'+x',4,12,5.05); I.ramp(H,'+z',6,12,4.75); I.ramp(H,'-x',-9,12,5.2)
# --- batu kepiting: satu kelompok batu, dipahat jadi satu di source/island_extra_AmberMeadow.py (kolisinya balok ini)
KX,KZ,KY,KB=-31,14.5,135,5.2
def crab(x,z,w,d,h,y):
    a=math.radians(KY); return I.rock(KX+x*math.cos(a)+z*math.sin(a),KZ-x*math.sin(a)+z*math.cos(a),w,d,KB+h,KY+y,'Rock','Peak',KB-1)
for a in ((0,0,20,13,9.4,0),(-11.2,1.5,6,11,8.3,8),(11.2,1.5,6,11,8.2,-8),(-11.4,-6,7,7.5,18,28),(11.6,-6.4,8,8.5,23,-28)): crab(*a)   # badan, kaki kiri, kaki kanan, capit kecil, capit besar
I.blocks[-5]['Label']='Crab Rock'
# --- batu lepas: tersebar di tiap seperempat, tidak pernah berjajar
def boulder(x,z,w,d,h,y,name='Boulder',tone=D): b=I.height(x,z); I.rock(x,z,w,d,b+h,y,tone,name,b-.6)
for a in ((-9,-20,6.5,6,8.6,20),(39,14,6,7,8.8,-24),(-43,-46,8,6.5,9.6,-18),(42,-41,7,6.5,8.9,30),(66,17,6,7,9.2,12),(63,59,7.5,7,9.4,-30),(-65,22,7.5,6.5,9.2,-12),(-38,60,6.5,7.5,8.8,33)): boulder(*a)
# --- pohon: berkelompok 2-3 dengan sela pandang
KIND=[]   # (jenis, skala, yaw) tiap TreeTrunk, urut
SIZE=dict(BirchTall=(26,1.9,((9.5,11,8),(7,8.5,18))),BirchClump=(20,3.4,((13,7,8),(10.5,6,14.4))),BirchOak=(17,3.6,((22,6,7.6),(15,4.6,13))))
def tree(name,x,z,s,y):
    h,t,crown=SIZE[name]; b=I.height(x,z); I.add('TreeTrunk',(t*s,h*.8*s,t*s),(x,b-.5,z),None,y,'Trunk'); KIND.append((name,s,y))
    for k,(w,q,u) in enumerate(crown): I.add('TreeLeaves',(w*s,q*s,w*s*.9),(x+.6*k,b+u*s,z-.5*k),None,y+14+31*k,'Leaves')
T,M,O='BirchTall','BirchClump','BirchOak'
for a in ((T,-36,-57,1.06,20),(M,-3,-60,.94,140),(T,-58,-54,.92,250),(O,-73,-25,.9,60),   # letaknya menyisakan garis pandang ke batu kepiting & Beacon dari 8 arah
          (T,35,-62,.95,110),(M,71,-55,1.02,300),(O,70,-20,.96,35),(T,61,-38,1.08,75),
          (O,66,38,1.0,170),(T,35,49,.93,10),(M,46,50,1.02,95),(T,52,61,1.08,205),
          (T,-54,60,1.05,320),(M,-76,53,.95,45),(T,-73,31,.94,230),(O,7,61,.88,15),
          (T,50,-19.5,.98,60),(T,42,-23,.86,190),(M,-48,-62,.9,10),(T,-9,39,.94,130)): tree(*a)
# --- titik isi: enam pertama mengepung Beacon
def at(x,z): return (x,round(I.height(x,z),3),z)
I.groups['Places']={'Beacon':dict(Position=at(18,-4)),'Arrival':dict(Position=at(22,-66))}
I.points('Enemy','E',[at(*p) for p in ((4,-15),(28,-15),(32,6),(14,11),(0,3),(20,-20),(54,27),(-57,34),(-18,-44),(-8,30))])
I.points('Tool','T',[at(*p) for p in ((-43,0),(51.5,-15),(-56,-26),(36,45),(-66,52))])
I.points('Container','C',[at(*p) for p in ((-6,-27),(8,-56),(-42,-34),(55,-42),(75,-4),(75,20),(62,48),(26,44),(36,27),(-26,47),(-66,36),(-23,-4))])
I.points('Mark','M',[at(*p) for p in ((33,-46),(70,7),(-70,-6))])
# --- tanaman bawah: berkelompok bersama batu & pohon di tiap seperempat pulau; tengah padang Beacon dibiarkan terbuka
G,F,B='BirchGrass','BirchFlower','BirchShrub'
for x,z,r,n,names in (
    (-30,-50,9,6,(G,F,G)),(-56,-46,8,5,(G,B,G)),(-64,-30,7,4,(F,G,G)),(-10,-46,8,4,(G,G,F)),(8,-50,7,4,(F,G,B)),(-34,-34,7,4,(G,F)),
    (44,-54,7,4,(G,B,F)),(60,-50,8,5,(G,F,G)),(70,-28,8,5,(G,G,F)),(52,-32,7,4,(F,G)),(64,-14,6,3,(G,F)),(74,-52,5,2,(B,)),
    (66,34,8,5,(G,F,G)),(58,52,9,6,(G,F,B)),(36,58,8,5,(G,G,F)),(18,46,7,4,(F,G)),(50,34,7,4,(G,F,G)),(8,56,5,3,(G,B)),(70,48,6,3,(F,G)),
    (-44,58,8,5,(G,F,B)),(-60,50,8,5,(G,G,F)),(-70,24,7,4,(G,F)),(-56,36,7,4,(F,G,G)),(-68,40,6,3,(B,G)),(-34,48,6,3,(G,F)),(-54,8,6,3,(G,F)),
    (-20,-30,6,3,(G,F)),(24,-32,6,3,(G,G)),(46,-20,5,3,(F,G)),(8,26,6,3,(G,F)),(-44,-14,7,4,(G,F,G)),(-14,33,5,3,(G,)),(-46,30,5,3,(G,F)),(-44,6,5,2,(G,)),
    (-6,-20,5,3,(G,F)),(42,-22,5,3,(G,F)),(40,15,5,3,(F,G)),(-5,14,5,2,(G,)),(36,-25,4,1,(F,))):
    I.cluster(x,z,r,n,names)
ROCK=[b for b in I.blocks if b['Name'] in('Peak','Boulder','Corner')]
I.decor[:]=[d for d in I.decor if not any(I.inside(d['Position'][0],d['Position'][2],b,1.7) for b in ROCK)]
# kolisi batang = pangkal model pohonnya (BirchClump: rumpun pangkal tiga batang)
TRUNKS=[b for b in I.blocks if b['Name']=='TreeTrunk']; assert len(TRUNKS)==len(KIND)
for b,(name,scale,yaw) in zip(TRUNKS,KIND):
    x,y,z=b['Position']; w=dict(BirchTall=1.9,BirchClump=3.4,BirchOak=3.6)[name]*scale; b['Size']=(round(w,2),b['Size'][1],round(w,2))
    I.decor=[d for d in I.decor if (d['Position'][0]-x)**2+(d['Position'][2]-z)**2>(4.2 if name=='BirchOak' else 3.4)**2]
    I.decor.append(dict(Name=name,Position=(x,round(y+.45,3),z),Yaw=yaw,Scale=scale))
if __name__=='__main__' and not I.check() and '--write' in sys.argv: I.write('AmberMeadow')
