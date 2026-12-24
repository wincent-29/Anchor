# Denah awal Old Campsite (T1_OldCampsite). Dari code/: python tools/island_old_campsite.py --write
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
# Bentuk (Island_SOP 2.3, tanpa depan & belakang): kemah kru yang hilang di bukit tengah (Y 9), tanah lapang Beacon (Y 5,5)
# menempel di sisi baratnya, dikelilingi empat langkan rendah (Y 2,6-3,4) yang turun ke pantai di segala arah. Tenda besar
# tembus dari dua ujung, jadi tidak punya punggung. Tenda kecil dan sisa kemah tersebar di tiap sisi.
import math, sys; sys.path.insert(0,'tools')
from island_kit import Island
OPEN=('TentRoof','TentDoor')   # atap di atas kepala & kain pintu: bukan lantai
class Camp(Island):
    def solid(s): return [b for b in super().solid() if b['Name'] not in OPEN]
I=Camp(165,135); D='RockDark'
# --- pantai: 3 tingkat pasir, beda 1
LOW,MID=-2.0,-1.0
for x,z,w,d,t,y in (
 (-60,-68,38,20,MID,8),(-24,-71,40,20,0,-5),(14,-69,40,20,MID,5),(52,-68,38,20,0,-8),(-42,-81,34,14,LOW,-7),(2,-83,36,13,LOW,6),(42,-81,32,13,LOW,-9),
 (83,-48,20,30,MID,-8),(86,-16,18,38,0,6),(85,20,20,38,MID,-6),(82,50,20,30,0,9),(97,-32,12,30,LOW,9),(98,8,12,34,LOW,-7),(94,42,13,24,LOW,10),
 (56,69,38,20,MID,-7),(20,71,40,20,0,5),(-18,70,40,20,MID,-6),(-56,68,38,20,0,7),(38,83,32,13,LOW,-6),(-4,84,36,13,LOW,6),(-42,81,30,12,LOW,-9),
 (-84,48,20,32,MID,-8),(-87,16,18,38,0,6),(-85,-18,20,38,MID,-6),(-82,-50,20,28,0,8),(-97,32,12,30,LOW,8),(-98,-6,12,36,LOW,-7),(-94,-42,13,24,LOW,9)):
    I.shore(x,z,w,d,t,y)
# --- langkan rendah, tanah lapang, bukit kemah
Sh=I.terrace(2,-34,72,30,3,-3,'Lookout Shelf'); Ea=I.terrace(56,3,36,66,3.4,3,'Supply Shelf')
No=I.terrace(-1,38,90,35,2.6,2,'North Shelf'); We=I.terrace(-56,7,26,50,3.2,-4,'West Shelf')
G=I.terrace(-27,-4,52,54,5.5,-3,'Quiet Clearing')
C=I.terrace(21,5,52,50,9,3,'Lost Camp')
I.ramp(Sh,'-z',-16,14,0); I.ramp(Sh,'-z',8,12,0); I.ramp(Ea,'+x',-8,14,0); I.ramp(No,'+z',-15,14,0); I.ramp(We,'-x',4,14,0)
I.ramp(G,'-z',-4,13,3); I.ramp(G,'-x',6,12,3.2); I.ramp(G,'+z',9,12,2.6)
I.ramp(C,'-x',-9,13,5.5); I.ramp(C,'-z',-13,15,3); I.ramp(C,'+x',9,13,3.4); I.ramp(C,'+z',-7,12,2.6)
# --- tenda
def turn(x,z,y,lx,lz): a=math.radians(y); return x+lx*math.cos(a)+lz*math.sin(a), z-lx*math.sin(a)+lz*math.cos(a)
def roof(x,z,y,w,d,base,rise):
    for s in (-1,1):   # dua baji bertemu di bubungan
        px,pz=turn(x,z,y,s*w/4,0); I.add('TentRoof',(d,rise,w/2),(px,base,pz),'Ramp',y-90*s,'Canvas')
def tent(x,z,b,y,w=11,d=12):   # tenda kecil: pejal, pintunya menghadap -Z lokal
    I.add('TentBody',(w,9.1,d),(x,b-.5,z),None,y,'Canvas'); roof(x,z,y,w+1.4,d+1.4,b+8.5,5.3)   # >= NoStand.MinHeight: atapnya ikut berpenghalang
    px,pz=turn(x,z,y,0,-d/2); I.add('TentDoor',(4.4,6.6,.6),(px,b,pz),None,y,'CanvasDark')
TX,TZ,TB,TY=25,9,9,53    # tenda besar: tembus dari dua ujung, bukaan 23 stud
for q in (-1,1):
    px,pz=turn(TX,TZ,TY,q*12.5,0); I.add('TentWall',(2,12.5,17),(px,TB-.5,pz),None,TY,'Canvas')
roof(TX,TZ,TY,30,19.5,TB+11.7,13)
I.blocks[-1]['Label']='Captain\'s Tent'
for x,z,b,y in ((38.95,-15.62,9,93),(-62.8,-12.3,3.2,-94),(29,-36,3,12),(-16,42,2.6,182)): tent(x,z,b,y)
# tiang bendera kemah + kain robek
I.add('TentPole',(1.4,31,1.4),(12,8.5,14),None,12,'Trunk'); I.add('TentDoor',(8,5,.5),(16.4,32,14.6),None,-8,'CanvasDark')
# --- bekas api unggun & balok duduk (setinggi langkah)
FX,FZ=8,-5
I.rock(FX,FZ,5,5,9.7,20,D,'FirePit',8.5); I.rock(FX,FZ,2.6,2.6,10.05,50,'Trunk','FirePit',8.5)
for x,z,w,d,y in ((-.5,-3,2,8,8),(9,4,8,2,-6),(16,-7.5,2,7,-24)): I.rock(x,z,w,d,9.95,y,'Trunk','CampLog',8.5)
# sisa kemah di langkan utara & timur
for x,z,t,w,d,y in ((18,51,2.6,8,2,14),(66,-14,3.4,2,8,-18)): I.rock(x,z,w,d,t+.95,y,'Trunk','CampLog',t-.5)
# --- hamparan lantai hutan
for x,z,w,d,h,y in ((-56,-42,46,36,.7,7),(-70,-20,20,26,.5,-6),(-30,-57,30,14,.9,-5),(58,-46,42,30,.8,-6),(74,-24,14,28,.55,7),(24,-57,28,12,.5,6),
                    (66,51,28,26,.7,6),(36,59,30,14,.5,-5),(-58,50,42,28,.8,-5),(-76,34,12,30,.55,7),(-37,60,24,11,.5,4)): I.pad(x,z,w,d,h,y)
for x,z,w,d,y in ((52,-68,24,12,-8),(82,50,12,20,9),(-56,69,24,12,7),(-82,-50,12,18,8),(20,71,22,10,5),(-86,16,9,20,6)): I.turf(x,z,w,d,0,y)
# --- batu: puncak lepas dengan sela pandang, batu persembunyian
for x,z,w,d,t,y,c in ((-70,-48,9,9,14,18,D),(72,34,9,11,17,-16,'Rock'),(-34,32,8,9,19,24,D),(0,25,8,8,20,-14,'Rock')): I.rock(x,z,w,d,t,y,c,'Peak')
for x,z,b,w,h,d,y in ((-44,-24,5.5,7,8.6,6,18),(-12,14,5.5,8,8.7,6,-22),(-37,17,5.5,6,8.8,7,-14),(-24,-40,3,8,8.8,6,-12),(68,11,3.4,7,8.7,6,-15),(31,46,2.6,8,8.6,6,14),(-60,24,3.2,7,8.8,6,28),(66,-60,0,8,9.2,7,22)):
    I.rock(x,z,w,d,b+h,y,D,'Boulder',b-.6)
# --- pohon
def tree(x,z,b,h,y):
    I.add('TreeTrunk',(4,h,4),(x,b-.5,z),None,y,'Trunk'); c=h*.62
    I.add('TreeLeaves',(c,h*.34,c*.86),(x,b+h*.72,z),None,y+12,'Leaves'); I.add('TreeLeaves',(c*.66,h*.24,c*.7),(x+1.5,b+h*1.03,z-1),None,y+40,'Leaves')
KIND=[]
for x,z,h,y,name,scale,yaw in ((-36,-61,28,30,'MistGiant',1.06,75),(-77,-34,26,10,'MistStilt',.95,310),(-73,-16,24,25,'MistSnag',.95,240),
    (47,-55,29,15,'MistGiant',1.0,215),(58,-52,24,5,'MistSnag',1.0,130),(73,-26,24,40,'MistStilt',.9,20),
    (76,42,26,35,'MistStilt',1.02,60),(29,63,28,45,'MistGiant',.95,160),(62,50,24,60,'MistSnag',.86,280),
    (-62,60,26,20,'MistGiant',1.0,20),(-44,46,24,12,'MistSnag',.9,95),(-27,63,24,50,'MistStilt',.92,190),(-50,30,24,33,'MistGiant',.78,130)):
    b=I.height(x,z)
    tree(x,z,b,h,y); KIND.append((name,scale,yaw))
# --- titik isi: di tempat terbuka saja, atap tenda dianggap lantai oleh World/Surface
I.groups['Places']={'Beacon':dict(Position=(-30,5.5,-13)),'Arrival':dict(Position=(-12,0,-60))}
I.points('Enemy','E',[(-40,5.5,-14),(-20,5.5,-22),(-19,5.5,-4),(-38,5.5,2),(-28,5.5,-25),(-27,5.5,6), (33,9,14),(58,3.4,-13),(10,2.6,50),(6,3,-33)])
I.points('Tool','T',[(22,9,3),(-60,3.2,14),(54,3.4,26),(-4,2.6,38),(56,.8,-42)])
I.points('Container','C',[(-1,9,8),(12,9,-15),(43,9,3),(-48,5.5,-6),(-8,5.5,-26),(-3.5,3,-43),(15,3,-45),(64,3.4,-2),(60,3.4,31),(4,2.6,44),(-60,3.2,2),(-50,.8,56)])
I.points('Mark','M',[(28,9,-14),(-34,2.6,46),(68,3.4,24)])
PLANTS=(('MistMushroom','MistMoss','MistFern'),('MistFern','MistMoss','MistFern','MistMushroom'),('MistMoss','MistFern'),('MistFern','MistFern','MistMoss'))
for x,z,r,n in ((-66,-40,10,6),(-46,-48,8,5),(-70,-20,8,4),(-30,-58,7,4),(60,-42,10,6),(50,-52,7,4),(74,-24,7,4),(24,-57,7,4),(66,52,10,6),(38,60,8,4),(-60,52,10,6),(-76,34,6,4),(-32,60,7,3),
    (52,-68,7,3),(82,50,6,4),(-56,69,7,3),(-82,-50,6,3),(20,71,6,3),(-86,16,5,3),
    (-14,-42,7,4),(8,-42,6,4),(36,-28,6,3),(68,-10,6,4),(66,14,6,4),(44,-22,5,3),(50,42,7,5),(60,28,5,3),(28,48,7,4),(-12,52,7,4),(-40,40,7,4),(-20,30,6,3),(-62,16,6,4),(-62,-10,6,3),
    (-46,-20,6,4),(-10,16,6,4),(-46,8,5,3),(-10,-26,5,3),(46,-14,6,4),(-1,18,5,3),(20,28,6,4),(44,8,5,3),(30,-16,5,3)):
    I.cluster(x,z,r,n,PLANTS[int(abs(x*5+z*3))%len(PLANTS)])
KEEP=[b for b in I.blocks if b['Name'].startswith('Tent') or b['Name'] in('CampLog','FirePit','Boulder','Peak','Corner')]
I.decor[:]=[d for d in I.decor if not any(I.inside(d['Position'][0],d['Position'][2],b,1.6) for b in KEEP) and not I.inside(d['Position'][0],d['Position'][2],dict(Position=(TX,0,TZ),Size=(26,1,30),Yaw=TY))]
# rumpun yang menjorok dari bibir teras akan tampak melayang: dibuang
I.decor[:]=[d for d in I.decor if all(I.height(d['Position'][0]+u,d['Position'][2]+v)>d['Position'][1]-.35 for u,v in ((2.2,0),(-2.2,0),(0,2.2),(0,-2.2)))]
# kolisi batang mengikuti model pohonnya (sama dengan Mossy Hollow)
TRUNKS=[b for b in I.blocks if b['Name']=='TreeTrunk']; assert len(TRUNKS)==len(KIND)
for b,(name,scale,yaw) in zip(TRUNKS,KIND):
    x,y,z=b['Position']; w=dict(MistGiant=4.2,MistStilt=3.4,MistSnag=3)[name]*scale
    b['Size']=(round(w,2),12 if name=='MistStilt' else b['Size'][1],round(w,2))
    I.decor=[d for d in I.decor if (d['Position'][0]-x)**2+(d['Position'][2]-z)**2>(3.2 if name!='MistStilt' else 6)**2]
    I.decor.append(dict(Name=name,Position=(x,y+.45,z),Yaw=yaw,Scale=scale))
if __name__=='__main__' and not I.check() and '--write' in sys.argv: I.write('OldCampsite')
