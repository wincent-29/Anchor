# Denah awal Floodgate Valley (T3_FloodgateValley). Dari code/: python tools/island_floodgate_valley.py --write
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
# Bentuk (vault World_and_Enemies 2 "Floodgate Valley"): lereng ngarai naik ke segala arah (0 -> 4 -> 14 -> 27) sampai bibir danau (40).
# Di dalamnya danau (muka air 36) yang menenggelamkan desa. Dua dinding kanal membagi desa jadi tiga petak:
#   West Row & East Row (lantai 14) masing-masing punya pintu air besar di bibir danau -> dibuka: petaknya kering, air terjun ke laut.
#   Town Square (lantai 2, Beacon) di tengah -> surut lewat pintu air kecil di dinding kanal petak yang sudah kering.
# Turun ke desa: tangga batu tua berbelok (dua per petak, balok Stair) dan satu lift katrol per petak (LiftCar, World/CargoLifts).
# t = arah kompas di sekeliling danau (0 = -Z, 90 = +X). Air & pintu digerakkan World/Floodgates.
import math, sys; sys.path.insert(0,'tools')
from island_big import Big, turn, on, seg
from island_kit import BOTTOM, SCALES
W,Z=740,636; LAKE,RIM,ROW,SQ=36,40,14.4,2; RX,RZ=172,140; HX=60   # HX = letak dinding kanal
Big.skip=('LiftCar','LiftWeight','LiftFrame','ShedRoof','Lake','Falls','Runoff','Floodgate','Sluice','GateFrame','Boat','Switch','Chest','Awning')
Big.nostand=('LiftPost','Culvert','Canal','HouseWall','ClockTower','Peak','Boulder','TreeTrunk','Post','Crates','LogPile','Pillar')
I=Big(W,Z,((.035,3,2.4),(.03,5,.7),(.02,8,1.9))); R=I.r
I.beach()
for b in I.blocks:   # dua balok pantai yang sisinya hampir sebidang dengan tetangganya (zfight)
    if b['Name']=='Shore' and any(math.dist((b['Position'][0],b['Position'][2]),q)<1 for q in ((284.9,178.1),(21.7,-316.1))): b['Size']=(b['Size'][0]-(1.6 if b['Position'][0]>99 else 2.6),*b['Size'][1:]); I.groups['Places']={'Arrival':dict(Position=(*I.pol(12,.9),)[:1]+(0,)+(*I.pol(12,.9),)[1:])}
def rim(t,out):   # titik `out` stud di luar garis tengah bibir danau, dan putaran balok yang +Z-nya menghadap keluar
    a=math.radians(t); x,z=RX*math.sin(a),-RZ*math.cos(a); nx,nz=x/RX**2,z/RZ**2; n=math.hypot(nx,nz); return x+nx/n*out,z+nz/n*out,math.degrees(math.atan2(nx,nz))
# --- bibir danau (Y 40): lingkar yang bisa dikelilingi; di timur & barat = jembatan di atas pintu air
SEGS={}
for k in range(20):
    t=k*18
    if t in (90,270): continue
    x,z,y=rim(t,(0,1.5,-1,2)[k%4]); SEGS[t]=I.terrace(x,z,60,30+k%3*2,RIM+(0,.3,-.2,.15)[k%4],y)
# tonjolan bibir danau: lebar & putarannya berbeda, supaya garis luarnya bukan lingkaran
for t,out,w,d,y,top in ((22,19,64,40,-12,.5),(70,16,44,34,14,.55),(157,24,88,46,9,.5),(197,15,54,30,-10,.6),(214,26,70,50,12,.75),(291,20,60,44,-13,.5),(338,16,76,34,8,.65),
    (196,-24,40,30,16,.35),(345,-20,34,26,-14,.4),(160,-18,38,24,12,.95)):   # tanjung kecil yang menjorok ke danau
    x,z,q=rim(t,out); I.terrace(x,z,w,d,RIM+top,q+y)
for g in (-1,1):
    for q in (-1,1): I.terrace(g*(RX+1),q*24,34,20,RIM+(.45 if q>0 else -.45),2*q)          # pangkal pintu air
    I.add('Bridge',(30,3,30),(g*(RX-1),RIM-3.12,0),None,0,'Trunk','West Floodgate' if g<0 else 'East Floodgate')
# --- lantai desa
for g in (-1,1):
    I.terrace(g*107.5,0,99,142,ROW-.3,0,None); I.terrace(g*90,0,70,230,ROW,0,'West Row' if g<0 else 'East Row')
    I.rock(g*(RX-3),0,34,30,ROW-.6,0,'RockDark','Terrace')                                     # saluran di bawah pintu air
SQUARE=I.terrace(0,0,124,258,SQ,0,'Town Square')
ROWW,ROWE=[b for b in I.blocks if b.get('Label') in ('West Row','East Row')]
# --- dinding kanal: puncaknya mengintip di atas air, celahnya = pintu air kecil
GAP={-1:-34,1:38}; GW=20
for g in (-1,1):
    c=GAP[g]
    for a,b in ((-124,c-GW/2),(c+GW/2,124)): I.add('Canal',(6,LAKE+.7-SQ,b-a),(g*HX,SQ,(a+b)/2),None,0,'RockDark')
    I.add('Sluice',(3,LAKE-ROW,GW),(g*HX,ROW,c),None,0,'HullDark','Inner Sluice')
    I.add('GateFrame',(4,3,GW+8),(g*HX,LAKE+7,c),None,0,'Trunk')
    for q in (-1,1): I.add('Pillar',(6.6,LAKE+10.3-ROW,6),(g*HX,ROW-.5,c+q*(GW/2+3)),None,0,'Rock')
    r=I.ramp(ROWW if g<0 else ROWE,'+x' if g<0 else '-x',-c if g<0 else c,GW-1,SQ)
    x,z,_=r['Position']
    if abs(z-c)>1: r['Position']=(x,r['Position'][1],c)
    r.update(Name='Stair',Tone='Rock')   # undakan batu, bukan tanjakan rumput
    I.add('Switch',(1.6,5,5),(g*(HX+6),ROW,c+GW/2+8),None,0,'Signal','Sluice Wheel')
# --- muka air: tiga petak yang surut sendiri-sendiri (balok tipis; petaknya terbaca dari letak X)
LAKES=[I.add('Lake',(w,1,d),(x,LAKE-1,z),None,0,'Water') for x,z,w,d in ((0,0,114,254),*((g*112.5,0,99,144) for g in (-1,1)),*((g*95.5,q*93,65,42) for g in (-1,1) for q in (-1,1)))]
# --- pintu air besar, rangka & roda pemutarnya, air terjun, kolam, dan sungai ke laut
for g,n in ((-1,'West'),(1,'East')):
    I.add('Floodgate',(3,RIM-3-ROW+.6,29),(g*(RX-17.6),ROW-.6,0),None,0,'HullDark')
    for q in (-1,1):
        for u in (-9,9): I.add('Pillar',(6,68-RIM,6),(g*(RX+u),RIM-.6,q*20),None,0,'Rock')   # dua menara kembar: landmark dari laut
        I.add('GateFrame',(28,9,11),(g*RX,67,q*20),None,0,'Hull'); I.roof(g*RX,q*20,90,14,30,76,8)
    I.add('GateFrame',(6,5,52),(g*RX,61,0),None,0,'Trunk')
    I.add('Falls',(3,ROW+1,27),(g*(RX+15.7),0,0),None,0,'Water','Waterfall')
    I.add('Switch',(5,5,1.6),(g*(RX+1),RIM+.45,29.5),None,0,'Signal','Floodgate Wheel')
def bed(pts,w):   # dasar sungai datar (bisa diseberangi) + airnya
    for i,((x,z),(u,v)) in enumerate(zip(pts,pts[1:])):
        L=math.hypot(u-x,v-z); y=math.degrees(math.atan2(u-x,v-z)); c=((x+u)/2,0,(z+v)/2); e=11 if i==len(pts)-2 else 0   # ujung muara berhenti di atas pasir, tidak menggantung di laut
        I.add('Pad',(w+9,.3+.12*(i%2),L+w*.7-e*2),(c[0]-(u-x)/L*e,0,c[2]-(v-z)/L*e),None,y,'Path'); I.add('Runoff',(w-(i%2),.62+.12*(i%2),L+w*.5),c,None,y,'Water')
RIVER={-1:[(-196,0),(-228,5),(-258,-6),(-292,-24),(-326,-30),(-356,-28)],1:[(196,0),(226,-6),(258,2),(290,22),(322,34),(356,36)]}
for g in (-1,1): bed(RIVER[g],24)
# --- lereng: enam bukit berbeda di sekeliling danau. (t, lebar, dalam, putaran tambahan) untuk tingkat 27 / 14 / 4
HILLS=dict(N=((-6,112,46,5),(3,168,50,-5),(-9,104,44,6)),NE=((50,96,46,-9),(39,122,40,8),(55,74,44,-10)),SE=((133,92,40,8),(128,146,48,-9),(141,84,46,10)),
           S=((182,104,46,-6),(187,120,44,7),(177,150,40,-5)),SW=((238,104,50,9),(229,92,46,-8),(243,96,40,12)),NW=((311,84,40,-8),(318,136,50,7),(304,86,48,-11)))
NAME=dict(N="Boatwright's Slip",NE='Refugee Camp',SE='Terraced Fields',S="Gatekeeper's Hill",SW='Old Mill',NW='Orchard Steps')
T3,T2,T1={},{},{}; j=0
for n,((a,w,d,y),(b,w2,d2,y2),(c,w3,d3,y3)) in HILLS.items():
    lift=(0,.3,-.25,.15,-.4,.45)[j]; j+=1
    x,z,q=rim(a,13+d/2-4); T3[n]=I.terrace(x,z,w,d,27+lift,q+y); x,z,q=rim(b,42+d2/2); T2[n]=I.terrace(x,z,w2,d2,14+lift,q+y2); x,z,q=rim(c,76+d3/2); T1[n]=I.terrace(x,z,w3,d3,3.8+lift/3,q+y3,NAME[n])
# lereng penyambung: sebagian bukit menyatu, sebagian terpisah lembah
for t,out,w,d,top,y in ((24,30,78,48,27.55,-6),(341,42,92,46,14.6,9),(158,46,96,52,14.75,-8),(153,86,84,40,4.3,12),(268-54,62,74,46,14.45,10),(21,84,70,40,4.45,-14)):
    x,z,q=rim(t,out); b=I.terrace(x,z,w,d,top,q+y); LINK=[b] if t==24 else LINK+[b]
near=lambda t: min(SEGS,key=lambda k:min(abs(k-t%360),360-abs(k-t%360)))
def inward(block,side,p,width,bottom):   # tanjakan dengan pusat sisi sedekat mungkin ke titik p
    a=math.radians(block.get('Yaw',0)); dx,dz=p[0]-block['Position'][0],p[1]-block['Position'][2]; off=dx*math.cos(a)-dz*math.sin(a) if side[1]=='z' else dx*math.sin(a)+dz*math.cos(a)
    h=block['Size'][0 if side[1]=='z' else 2]/2-width/2-1; return I.ramp(block,side,max(-h,min(h,off)),width,bottom)
OFF=dict(N=(-34,34,-14),NE=(20,-22,14),SE=(-24,26,-18),S=(28,-30,20),SW=(-18,24,-10),NW=(20,-26,12))
for n in HILLS:
    f3,f2,f1=(b['Position'][1]+b['Size'][1] for b in (T3[n],T2[n],T1[n])); o=OFF[n]; t=HILLS[n][0][0]; k=near(t)
    inward(SEGS[k],'+z',on(T3[n],o[0]*.55,0),22,f3); inward(T3[n],'+z',on(T3[n],o[1],0),22,f2); inward(T2[n],'+z',on(T2[n],o[2],0),22,f1)
    w=T1[n]['Size'][0]; inward(T1[n],'+z',on(T1[n],-o[2],0),24,0); inward(T1[n],'+x',on(T1[n],0,4),16,0); inward(T1[n],'-x',on(T1[n],0,2),16,0)
    if n in ('N','S','SE'): inward(T2[n],'+x' if n!='S' else '-x',on(T2[n],0,2),18,0)
# --- turun ke dasar danau: tangga batu menempel dinding, berbelok di bordes. (t, geseran di sepanjang dinding, arah turun, banyak bordes, lebar, lantai)
STAIRS=[]
def stairs(t,shift,d,n,w,bottom):
    cx,cz,q=rim(t,0); P=lambda lx,lz: turn(cx,cz,q,shift+lx,lz); T_=[b['Position'][1]+b['Size'][1] for b in I.near(*P(0,-14),30) if b['Name']=='Terrace']; top=next(v for v in (39.95-.05*i for i in range(12)) if all(abs(v-w_)>.12 and abs(v-.3-w_)>.12 for w_ in T_)); rise=(top-bottom)/n; L=rise*2; lane=lambda i: -21-w*i
    def mass(lx,lz,a,b,h): x,z=P(lx,lz); return I.add('StairWall',(a,round(h-bottom+2,2),b),(x,bottom-2,z),None,q,'Rock')
    mass(d*(L/2+w/2),lane(0)+2.5,w,w+5,top)                                                   # bordes atas menyambung ke bibir danau
    mass(0,-11,L+2*w-1,10,top-.3)                                                           # bibir batu di belakang tangga: menutup sela ke dinding
    for i in range(n):
        e=d*(-1)**i; hi=top-rise*i; lo=hi-rise; x,z=P(0,lane(i)); I.add('Stair',(w,round(rise,3),round(L,2)),(x,round(lo,3),z),'Ramp',q+90*e,'Rock'); STAIRS.append((x,z))
        if lo>bottom+1: mass(0,lane(i),L,w,lo-.12); mass(-e*(L/2+w/2),lane(i)-w/2,w,2*w,lo)
for t in (302,238,58,122): x,z,q=rim(t,-24); I.terrace(x,z,74,50,ROW-.15,q)   # lantai petak diteruskan sampai kaki dinding
for q in ((304,-5,1,2,10,ROW),(238,-2,-1,2,10,ROW),(58,-4,-1,2,10,ROW),(124,-5,1,2,10,ROW),(4,6,1,3,11,SQ),(184,6,1,3,11,SQ)): stairs(*q)
# --- lift katrol bekas angkut barang: satu per petak. Tiang batu di dinding, dua tiang kayu & lengan derek, papan angkut, batu pemberat
LIFTS={}
for g,n,t in ((-1,'West',286.5),(1,'East',106.5)):
    cx,cz,q=rim(t,0); P=lambda lx,lz: turn(cx,cz,q,lx,lz); f=lambda name,size,lx,y,lz,tone,label=None: I.add(name,size,(P(lx,lz)[0],y,P(lx,lz)[1]),None,q,tone,label)
    f('StairWall',(20,RIM-.52-ROW+2,12),0,ROW-2,-13,'Rock')
    for lx in (-6.6,6.6): f('LiftPost',(1.8,15,1.8),lx,RIM-.5,-14,'Trunk'); f('LiftFrame',(1.6,1.8,17),lx,RIM+14,-20,'Trunk')
    f('LiftFrame',(16,1.8,1.8),0,RIM+15.8,-25,'Trunk','Cargo Lift'); f('LiftCar',(10,1,10),0,RIM-1.4,-24.6,'Hull'); f('LiftWeight',(3,4,3),8.2,ROW+1,-24.6,'RockDark'); LIFTS[n]=(P(4.4,-17),P(-7,-26))   # letak tombol atas & bawah: keduanya terjangkau dari papan
# --- terowongan pembuangan berjeruji: air alun-alun keluar lewat bawah petak desa ke sungai di balik air terjun
for g,z in ((-1,40),(1,-41)):
    I.add('Culvert',(1.6,9,11),(g*54.4,SQ-.4,z),None,0,'RockDark')
# teras rendah di dataran luar (ditemui lebih dulu dari pantai)
FLAT=[]
for x,z,w,d,y,top,sides in ((-272,52,60,48,14,3.33,'-x+z-z'),(-262,-74,58,48,-18,3.8,'-x+x-z'),(270,-52,62,54,-12,3.7,'+x+z-z'),(266,98,56,50,20,3.5,'+x-x+z'),(-172,-206,58,44,24,3.8,'-z-x+x'),(196,-196,54,46,-30,3.6,'-z+x+z'),(-196,190,60,46,-22,3.7,'+z-x+x'),(204,196,60,44,28,3.8,'+z+x-x')):
    b=I.terrace(x,z,w,d,top,y); FLAT.append(b)
    for k in range(0,len(sides),2): q=sides[k:k+2]; h=b['Size'][0 if q[1]=='z' else 2]/2-9; I.ramp(b,q,R.uniform(-.6,.6)*h,15,0)
I.ramp(LINK[3],'+z',14,18,0); I.ramp(LINK[5],'+z',-10,18,0); I.ramp(LINK[1],'+z',18,18,0); I.ramp(LINK[2],'+z',-26,18,4.3); I.ramp(LINK[4],'+z',12,18,0); I.ramp(LINK[0],'+z',-6,18,14.3)
for x,z,w,d,top,y in ((52,205,56,28,4.35,4),(-84,-200,34,36,4.2,8),(-194,166,24,28,4.05,-20),(-166,-182,18,18,4.3,24),(-75,171,34,32,14.25,6)):
    b=I.terrace(x,z,w,d,top,y)
    if x==52: I.ramp(b,'+z',6,16,0)   # sela sempit di antara bukit
I.patch()
for b in I.blocks:   # dua tambalan bersebelahan yang puncaknya sama
    if b['Name']=='Fill' and math.dist((b['Position'][0],b['Position'][2]),(116,-124))<1: b['Size']=(b['Size'][0],b['Size'][1]-.13,b['Size'][2])
RAMPS=[b for b in I.blocks if b['Name']=='Ramp']
LOWER=[b for b in RAMPS if math.hypot(b['Position'][0]/(RX+14),b['Position'][2]/(RZ+14))>1]; STUCK=[f for b in LOWER for f in [I.flank(b,ledge=False)] if f]
# --- lantai lembah & jalan
I.meadow(lambda x,z: min(seg((x,z),a,b) for r in RIVER.values() for a,b in zip(r,r[1:]))>52 and math.hypot(x/(RX+20),z/(RZ+20))>1)   # dasar danau berlumpur, tanpa rumput
foot=lambda b,out=8: turn(b['Position'][0],b['Position'][2],b['Yaw'],0,-b['Size'][2]/2-out)
LOOP=[I.pol(a,.80+.02*math.sin(math.radians(a*4))) for a in range(0,361,15)]; I.trail(LOOP)
for a in (4,46,92,132,178,226,268,312): I.trail([I.pol(a,.9),I.pol(a,.8)])
# --- desa yang tenggelam: rumah di pinggir, tengah tiap petak lapang. Atap West/East Row < 36 supaya benar-benar terendam
for x,z,y,w,d in ((-79,2,90,30,18),(-84,-92,8,26,17),(-134,25,-90,19,14),(-82,72,94,24,17)): I.house(x,z,y,w,d,9.5,5)
for x,z,y,w,d in ((80,-4,90,28,18),(134,-25,-90,19,14),(79,86,-6,24,17),(82,-74,88,26,17)): I.house(x,z,y,w,d,9.5,5)
for x,z,y,w,d in ((-44,16,90,26,17),(45,-14,90,24,17),(-44,-72,88,28,18),(44,74,90,28,18),(-43,62,92,22,16),(43,-66,90,20,16)): I.house(x,z,y,w,d,9.5,5,'Canvas')
# menara jam di belakang Beacon: ujungnya menembus danau dan terlihat dari laut
for w,h,b,t in ((18,46,SQ-.5,'Rock'),(15.4,28,SQ+45,'RockLight'),(18,3,SQ+72.5,'RockDark'),(13,10,SQ+75,'Rock')): I.add('ClockTower',(w,h,w),(-14,b,-66),None,0,t,'Clock Tower' if h==10 else None)
I.roof(-14,-66,0,14,17,SQ+85,9)
for q in ((0,7.2),(0,-7.2),(7.2,0),(-7.2,0)): I.add('GateFrame',(7 if q[0]==0 else .8,7,.8 if q[0]==0 else 7),(-14+q[0]*.93,SQ+76.5,-66+q[1]*.93),None,0,'Canvas')
BX,BZ=4,-40; I.pad(BX,BZ,24,24,SQ+.95,0,'RockLight',None); I.pad(BX,BZ,17,17,SQ+1.85,0,'Rock',None)
# jalan batu desa & lantai alun-alun
def lane(x,z,w,d,top,yaw=0,tone='Path'): return I.add('Pad',(w,round(top+.5,2),d),(x,-.5,z),None,yaw,tone)
lane(4,4,62,58,SQ+.35,0,'Rock'); lane(12,-83,16,64,SQ+.22,-8); lane(-18,58,18,60,SQ+.2,10)
for g in (-1,1):
    lane(g*112,g*4,46,44,ROW+.36,g*6,'Rock'); lane(g*104,-46,12,60,ROW+.22,g*14); lane(g*106,46,12,58,ROW+.2,-g*12); lane(g*84,GAP[g],36,13,ROW+.5,0); lane(g*142,0,30,14,ROW+.55,0)
# perahu tersangkut di atap (quest tukang perahu) & lapak pasar
b=I.height(44,74); I.add('Boat',(8,4,22),(44,SQ+14.6,74),None,84,'HullDark','Stranded Boat')
for x,z,y in ((-34,38,20),(33,20,-15),(-143,12,10),(146,14,-12)): h=I.height(x,z); I.add('Crates',(5,6,5),(x,h,z),None,y,'Trunk'); I.add('Awning',(12,.8,9),(x,h+8.4,z),None,y,'Canvas')
I.stand('Chest',-44,-49.5,8,6,4.6,90,'Metal','Town Vault')
# --- isi tiap bukit
x,z=on(T1['N'],-34,2); I.shed(x,z,T1['N']['Yaw'],30,22,12,6); X,Y=x,z; h=I.height(x,z); I.add('Boat',(9,5,24),(x,h+1.5,z),None,T1['N']['Yaw']+90,'HullDark'); WRIGHT=on(T1['N'],-12,0)
for lx,lz,y in ((36,6,12),(46,-4,-8)): x,z=on(T1['N'],lx,lz); I.stand('LogPile',x,z,7,20,7,T1['N']['Yaw']+y)
for lx,lz,y in ((-28,8,14),(-8,-8,-10),(18,10,22),(30,-6,-18)): x,z=on(T1['NE'],lx,lz); I.shed(x,z,T1['NE']['Yaw']+y,14,12,8,4.5)
x,z=on(T1['NE'],-2,10); I.stand('Crates',x,z,6,6,8,20); MER=on(T1['NE'],8,2)
_b=T2['SE']; _top=_b['Position'][1]+_b['Size'][1]   # petak ladang: hanya di bagian teras yang benar-benar rata (tidak menggantung di atas tanjakan)
for lz in (-14,2,16):
    ok=[lx for lx in range(-48,49,2) if all(abs(I.height(*on(_b,lx,lz+q))-_top)<.05 for q in (-4,0,4))]; run=[]
    for lx in ok: run=run+[[lx]] if not run or lx-run[-1][-1]>2 else run[:-1]+[run[-1]+[lx]]
    for r in run:
        if len(r)>6: x,z=on(_b,(r[0]+r[-1])/2,lz); I.stand('Pad',x,z,r[-1]-r[0]-3,7,.55,_b['Yaw'],'Path',sink=.4); print('LADANG',lz,r[0],r[-1])
x,z=on(T1['SE'],24,-6); I.shed(x,z,T1['SE']['Yaw'],20,16,10,5)
x,z=on(T3['S'],-32,4); I.house(x,z,T3['S']['Yaw'],24,18,11,6); KEEP=on(T3['S'],-13,8); x,z=on(T1['S'],-40,0); I.house(x,z,T1['S']['Yaw']+90,22,16,10,5,'Canvas')
x,z=on(T2['SW'],-24,2); I.house(x,z,T2['SW']['Yaw'],24,20,17,7,'Rock','Old Mill'); x,z=on(T1['SW'],22,-4); I.stand('Crates',x,z,9,7,8,30)
for lx,lz in ((-30,4),(30,8)): x,z=on(T2['NW'],lx,lz); I.stand('Crates',x,z,6,6,8,lx)
# --- batu tegak: sela antar bukit & kaki air terjun
for t,out,w,d,h,y in ((27,60,14,13,24,-15),(68,32,17,15,51,10),(73,60,13,12,30,-20),(106,30,17,16,50,-12),(111,46,14,12,31,24),(211,60,13,12,30,12),(256,56,16,15,44,15),(250,48,13,13,32,-22),(287,31,17,15,49,-9),(292,48,14,12,30,18)):
    x,z,q=rim(t,out); I.rock(x,z,w,d,h,q+y,'RockLight' if h>40 else 'Rock','Peak')
for g in (-1,1):
    for x,z,w,h in ((204,22,12,14),(206,-24,13,17),(232,-26,9,10.5)): I.rock(g*x,z,w,w-2,h,20*g,'RockDark','Boulder')
for x,z,cols in ((-236,-52,((0,0,24,18,34),(17,6,18,15,26),(-15,8,15,14,20))),(-248,40,((0,0,20,17,27),(-14,-6,16,13,19))),(242,46,((0,0,26,19,37),(18,-5,17,15,25),(6,16,15,13,18))),(232,-42,((0,0,19,16,28),(13,-9,15,13,17))),
    (-118,-222,((0,0,17,14,22),(12,6,13,11,15))),(118,226,((0,0,18,15,24),(-13,5,13,12,16))),(-120,226,((0,0,15,13,19),)),(128,-226,((0,0,16,14,21),(-11,-6,12,11,14)))):
    for i,(u,v,w,d,h) in enumerate(cols): I.rock(x+u,z+v,w,d,h,(x*7+i*37)%50-25,('RockLight','Rock','RockDark')[i],'Peak')
# --- titik isi
one=lambda x,z: dict(Position=I.at((x,z))[0])
I.groups['Places']={'Beacon':one(BX,BZ),'Arrival':one(*I.pol(12,.9)),'Merchant':one(*MER),'WestWheel':one(-(RX-2),24),'EastWheel':one(RX-2,24),'WestSluice':one(-(HX+11),GAP[-1]+GW/2+8),'EastSluice':one(HX+11,GAP[1]+GW/2+8),'TownVault':one(-35,-49.5),'StrandedBoat':one(26,74),
    **{f'{n}Lift{k}':one(*q) for n,v in LIFTS.items() for k,q in zip(('Top','Bottom'),v)},
    'LakeReturnWest':one(*rim(252,0)[:2]),'LakeReturnEast':one(*rim(108,0)[:2])}
E=[(4,0),(-12,-14),(20,-14),(-14,18),(22,18)]                                                        # E01 Tide Warden, 02-05 pengawal
E+=[on(T2['N'],-10,2),on(T2['N'],-26,-6),on(T2['N'],-22,10),on(T2['S'],34,6),on(T2['S'],48,-6),on(T2['S'],20,10)]   # E06-11 lereng utara & selatan
for g in (-1,1): E+=[(g*(RX-3),-23),(g*(RX+5),23),(g*(RX-1),-8),(g*(RX+3),8),rim(270+16*(-g) if g<0 else 74,0)[:2]]         # E12-16 pintu barat, E17-21 pintu timur
E+=[(-104,-12),(-116,6),(-100,12),(-122,-22),(-106,34),(-98,-36),(-120,26)]                            # E22-28 West Row
E+=[(104,-14),(118,-4),(102,16),(122,22),(100,36),(108,-38),(120,-24)]                                 # E29-35 East Row
fit=lambda q,r=4: I.at(*(I.snap(x,z,r) for x,z in q))
I.points('Enemy','E',fit(E)); I.points('Guard','G',fit((KEEP,WRIGHT)))
I.points('Tool','T',fit(((-78,-36),(78,48),(30,48),(-26,-86),on(T3['NE'],-24,2),on(T3['SE'],26,4),on(T3['NW'],-26,4),on(T2['SW'],8,-8),on(T2['NE'],30,4),on(T1['S'],30,6),rim(36,0)[:2],rim(216,0)[:2])))
C=[(-104,-88),(-122,62),(-76,40),(-100,86),(104,-88),(128,64),(76,22),(108,86),(-46,40),(46,14),(20,96),(-20,-96)]
C+=[on(T3['N'],-46,-4),on(T3['N'],40,8),on(T3['S'],46,-2),on(T3['SW'],28,2),on(T3['SE'],-36,-4),on(T3['NW'],36,2),on(T2['N'],-60,8),on(T2['N'],62,-4),on(T2['NE'],-42,-8),on(T2['SE'],46,10),on(T2['S'],58,2),on(T2['S'],-60,8),on(T2['SW'],44,6),on(T2['NW'],48,-4),on(T2['NW'],-10,8),
    on(T1['N'],14,-10),on(T1['N'],52,8),on(T1['NE'],36,8),on(T1['SE'],-36,-8),on(T1['SE'],38,10),on(T1['S'],52,-6),on(T1['S'],-16,10),on(T1['SW'],-34,8),on(T1['NW'],-36,-8),on(T1['NW'],34,8)]+[on(b,b['Size'][0]*.2*(-1)**i,4) for i,b in enumerate(FLAT)]
I.points('Container','C',fit(C)); I.points('Mark','M',fit([I.pol(a,.87) for a in (20,64,118,152,200,244,296,338)]))
# --- pohon Ngarai Hijau: berkelompok di lereng & lembah, menjauh dari jalan, titik isi, sungai, dan desa
SCALES.update(GorgeTreeFern=(.7,1.1),GorgeTaro=(.6,1.05),GorgeBush=(.7,1.15))
KIND=dict(GorgeCanopy=(2.7,12,9),GorgeSpire=(1.8,16,5.5),GorgeVine=(3.0,10,8)); TREES=[]   # tebal & tinggi batang, jari-jari tajuk pada ukuran 1
SPOT=[(v['Position'][0],v['Position'][2]) for g in I.groups.values() for v in g.values()]
SOLID=[b for b in I.blocks if b['Name'] in ('HouseWall','Post','Peak','Boulder','Crates','LogPile','Pillar','ClockTower','Boat','ShedRoof')]
def tree(kind,x,z,k):
    w,h,c=(v*k for v in KIND[kind]); y=I.height(x,z); r=w*.5+1.4; e=math.hypot(x/(RX-15),z/(RZ-15))
    if e<1 or I.edge(x,z)>.9: return
    if any(abs(I.height(x+r*math.cos(q*math.pi/4),z+r*math.sin(q*math.pi/4))-y)>1.1 for q in range(8)): return
    if any(math.dist((x,z),p)<w+5 for p in SPOT) or any(math.dist((x,z),t)<w*.6+7 for t in I.track) or any(math.dist((x,z),t[1:3])<(c+t[5])*.62 for t in TREES): return
    if any(I.inside(x,z,b,w/2+4) for b in RAMPS+SOLID) or any(b['Name']=='Flank' and I.inside(x,z,b,w/2+1) for b in I.blocks): return
    if any(seg((x,z),a,b)<18+c*.4 for r_ in RIVER.values() for a,b in zip(r_,r_[1:])) or (y>39 and R.random()<.75) or any(seg((x,z),(g*196,0),(g*430,0))<20+c*.7 for g in (-1,1)): return   # bibir danau tetap lega
    TREES.append((kind,x,z,k,w,c,y)); return True
for kind,n,size in (('GorgeCanopy',20,(1.7,2.3)),('GorgeSpire',16,(1.6,2.3)),('GorgeVine',12,(1.4,2.0)),('GorgeCanopy',22,(1,1.6)),('GorgeSpire',20,(1,1.5)),('GorgeVine',16,(.9,1.35))):
    done=0
    for _ in range(9000):
        if done==n: break
        done+=bool(tree(kind,*I.pol(R.uniform(0,360),math.sqrt(R.uniform(.2,.8))),R.uniform(*size)))
    print(f'pohon {kind} {size}: {done}/{n}')
for i,(kind,x,z,k,w,c,y) in enumerate(TREES):
    a=(i*137)%360; I.add('TreeTrunk',(w,KIND[kind][1]*k*(.6 if kind=='GorgeVine' else 1),w),(x,y-.5,z),None,a,'Trunk'); I.decor.append(dict(Name=kind,Position=(round(x,2),round(y-.05,2),round(z,2)),Yaw=a,Scale=round(k,2)))
# kincir penggilingan (kolisi mesh MillWheel) & tanaman ladang di petak tanah Terraced Fields
x,z=on(T2['SW'],-37.4,2); I.stand('Prop',x,z,2.8,13,13,T2['SW']['Yaw'],'Trunk')
for lz,lx in ((-14,-12),(2,-16),(16,-10)):
    for j in range(9):
        x,z=on(T2['SE'],lx+(j-4)*6.6,lz+(-1)**j*1.1)
        if any(math.dist((x,z),t[1:3])<t[4]+3 for t in TREES) or any(I.inside(x,z,b,1) for b in RAMPS) or any(math.dist((x,z),p)<4 for p in SPOT): continue
        I.decor.append(dict(Name='GorgeTaro',Position=(round(x,2),round(I.height(x,z)+.2,2),round(z,2)),Yaw=(j*77+lx*9)%360,Scale=round(.34+.03*(j%4),2)))
I.tidy()
def under():
    I.memo=None
    for i,(kind,x,z,k,w,c,y) in enumerate(TREES): I.cluster(x,z,w+6,2+i%2,('GorgeBush','GorgeTaro','GorgeTreeFern') if i%2 else ('GorgeTreeFern','GorgeBush','GorgeTaro'))
    for _ in range(70): x,z=I.pol(R.uniform(0,360),math.sqrt(R.uniform(.3,.74))); I.cluster(x,z,9,2,('GorgeTaro','GorgeBush') if R.random()<.6 else ('GorgeBush','GorgeTreeFern'))
    I.shrub(('GorgeBush','GorgeTaro','GorgeTreeFern'))
def report():
    bad=[]; P=[v['Position'] for v in I.groups['Enemy'].values()]; zone=lambda i: next(n for n,k in enumerate((5,8,11,16,21,28,35)) if i<k)
    for i,p in enumerate(P):
        for j,q in enumerate(P[:i]):
            if zone(i)!=zone(j) and math.dist(p,q)<45: bad.append(f'E{j+1:02d}-E{i+1:02d}: beda kelompok hanya {math.dist(p,q):.0f} stud')
    for n,cx,cz,y in (('alun-alun',4,2,SQ),('West Row',-108,0,ROW),('East Row',110,2,ROW)):
        print(n,'kosong sampai jari-jari',next((r-1 for r in range(3,70) if any(abs(I.height(cx+math.cos(q/24*math.pi)*r,cz+math.sin(q/24*math.pi)*r)-y)>.7 for q in range(48))),70))
    walk=I.walk_from(4,0); c=lambda p:walk.get((round(p[0]/2),round(p[2]/2)),1e9)/16
    for g,v in I.groups.items():
        far=[k for k,q in v.items() if c(q['Position'])>200]
        if far: bad.append(f'tidak tersambung jalan: {g} {far}')
    print('dari alun-alun (detik jalan):',' '.join(f'{k}={c(v["Position"]):.0f}' for k,v in I.groups['Mark'].items()),'| samping tanjakan tidak muat',len(STUCK)); return bad
if __name__=='__main__':
    I.far=45; I.see=0   # Beacon memang tersembunyi di dasar danau; yang terlihat dari laut = menara jam & empat menara pintu air
    I.patch(); under(); I.raster()
    if '--draft' in sys.argv: I.write('FloodgateValley'); print('balok',len(I.blocks),'tanaman',len(I.decor)); sys.exit()
    bad=[b for b in I.check() if not b.endswith((', 4 stud persegi',', 8 stud persegi'))]+report(); print('TEMUAN',len(bad)); print('\n'.join(bad[-12:]))
    from collections import Counter; print(Counter(b['Name'] for b in I.blocks).most_common())
    if '--write' in sys.argv and (not bad or '--force' in sys.argv): I.write('FloodgateValley')
