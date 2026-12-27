# Denah awal Signal Cove (DS1_SignalCove, pulau 1 cerita Distress Signal). Dari code/: python tools/island_signal_cove.py --write
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
# Bentuk (vault Content_Lists/Distress_Signal): Beacon yang sudah menyala di bukit tengah (Y 7,5), terlihat dari semua arah. Kemah dua
# pelaut di teluk timur, kapalnya berlabuh di depannya. Tiga gundukan lain (barat, utara, selatan) = loot & 4 perampok yang mencari mereka.
# Tema Pine Forest (user 2026-12-27): api SOS menyala di tengah hutan pinus berkabut.
import math, sys; sys.path.insert(0,'tools')
from island_big import Big, turn, on
W,Z=176,156
Big.skip=('ShedRoof','Flag'); Big.nostand=('Peak','Boulder','Post','Crates','TreeTrunk','HouseWall')
I=Big(W,Z,((.045,3,.4),(.03,5,1.7)),31); R=I.r; T=I.terrace
I.beach(.42); I.shore(0,0,112,92,0); I.shore(-5,57,46,24,0,4);  I.groups['Places']={'Arrival':dict(Position=(I.pol(200,.86)[0],0,I.pol(200,.86)[1]))}
# --- bukit Beacon dua tingkat, gundukan di sekelilingnya
LOW=T(-4,2,70,58,3.6,5,'Signal Hill'); TOP=T(-6,0,42,38,7.5,-6)
WEST=T(-50,12,30,34,2.8,-9); NORTH=T(6,-48,40,24,2.9,7); SOUTH=T(-8,50,40,22,3.0,-6)
for b,s,o,w,y in ((LOW,'+x',4,14,0),(LOW,'-z',14,12,0),(LOW,'+z',14,12,0),(LOW,'-z',-20,11,0),(TOP,'+x',-3,12,3.6),(TOP,'-z',-4,12,3.6),(TOP,'+z',3,12,3.6),
    (WEST,'-x',2,12,0),(WEST,'-z',-2,11,0),(WEST,'+z',0,11,0),(NORTH,'-z',2,12,0),(NORTH,'+x',0,10,0),(NORTH,'-x',0,10,0),(SOUTH,'+z',0,12,0),(SOUTH,'-x',0,10,0),(SOUTH,'+x',0,10,0)): I.ramp(b,s,o,w,y)
I.patch(); RAMPS=[b for b in I.blocks if b['Name']=='Ramp']; STUCK=[f for b in RAMPS for f in [I.flank(b,ledge=False)] if f]
# --- kemah pelaut di teluk timur: tenda layar, api, peti yang sedang dikemas, papan pendaratan pendek
CX,CZ=57,6
I.shed(CX-1,CZ-15,8,15,12,9,4.5); I.stand('Crates',CX-10,CZ-15,5,5,8.6,14); I.stand('Crates',CX-13,CZ+17,6,5,8.6,-10)
I.pad(CX,CZ+1,6,6,.55,20,'RockDark','Sailors Camp','CampFire')
I.add('Dock',(26,3,8),(80,-3.3,14),None,0,'Hull'); BEACON=(-7,0)
for x in (70,90): 
    for z in (10.8,17.2): I.add('Post',(1.2,9.2,1.2),(x,-8,z),None,0,'Trunk')
I.pad(*BEACON,16,16,7.5+.9,0,'RockLight')
# --- batu & jalan
for x,z,w,d,h,y,c in ((-20,-12,7,7,17,14,'Rock'),(-34,31,7,7,14,-20,'RockDark'),(28,-41,7,7,13,24,'Rock'),(15,42,7,7,13,12,'RockLight')): I.rock(x,z,w,d,h,y,c,'Peak')
for x,z,w,d,h,y in ((-36,-30,30,26,.6,8),(42,-20,28,26,.7,-7),(30,34,28,24,.65,9),(-38,38,22,20,.75,-8)): I.pad(x,z,w,d,h,y)
I.trail([(66,6),(48,5)],8); I.trail([I.pol(a,.74) for a in range(100,440,24)],7)
# --- titik isi
one=lambda x,z: dict(Position=I.at((x,z))[0]); fit=lambda q,r=3: I.at(*(I.snap(x,z,r) for x,z in q))
I.groups['Places']={'Beacon':one(*BEACON),'Arrival':one(*I.pol(200,.84)),'SailorA':one(CX-6,CZ+3),'SailorB':one(CX+4,CZ+7)}
I.points('Enemy','E',fit([on(WEST,2,4),on(WEST,8,-8),on(WEST,-8,8),on(WEST,6,12),on(SOUTH,8,0),on(NORTH,-8,2)]))       # E01-04 perampok di gundukan barat, sisanya cadangan kru besar
I.points('Tool','T',fit([on(NORTH,12,2),on(SOUTH,-12,2),(-58,-26),(40,34),(20,2)]))
I.points('Container','C',fit([on(WEST,10,2),on(WEST,-8,-10),on(NORTH,-12,-3),on(NORTH,14,-4),on(SOUTH,10,3),on(SOUTH,-14,-3),(-38,-34),(42,-24),(34,38),(-44,44),on(LOW,-29,4),(48,20)]))
I.points('Mark','M',fit([I.pol(a,.78) for a in (30,150,285)]))
SPOT=[(v['Position'][0],v['Position'][2]) for g in I.groups.values() for v in g.values()]
def clear(x,z,c): return math.dist((x,z),(CX,CZ))>22+c*.4 and math.dist((x,z),BEACON)>20+c*.5
R=I.r=__import__('random').Random(72); I.forest(dict(PineTall=(2.4,33,5),PineTwin=(3.0,8.6,6),PineYoung=(1.2,16,4)),(('PineTall',4,(1.2,1.6)),('PineTall',7,(.8,1.1)),('PineTwin',3,(.9,1.2)),('PineYoung',6,(.8,1.4))),SPOT,RAMPS,('Post','Peak','Boulder','Crates','LogPile','ShedRoof'),clear,(.08,.4))
I.tidy()
def under():
    I.memo=None
    for i,t in enumerate(I.trees): I.cluster(t[1],t[2],6,2,('PineBerry','PineGrass') if i%2 else ('PineGrass','PineGrass','PineBerry'))
    for _ in range(26): x,z=I.pol(R.uniform(0,360),math.sqrt(R.uniform(.1,.7))); I.cluster(x,z,7,2,('PineGrass','PineBerry','PineGrass'))
    I.shrub(('PineBerry','PineGrass'))
if __name__=='__main__':
    under(); I.raster(); I.far=11
    bad=[b for b in I.check() if not b.endswith((', 4 stud persegi',', 8 stud persegi'))]
    I.groups['Berth']={'AllyShip':dict(Position=(116,-4,8),Yaw=0)}     # di laut: di luar pemeriksa lantai
    print('TEMUAN',len(bad)); print('\n'.join(bad)); print('samping tanjakan tidak muat',len(STUCK))
    if '--write' in sys.argv and (not bad or '--force' in sys.argv): I.write('SignalCove')
