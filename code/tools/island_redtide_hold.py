# Denah awal Redtide Hold (DS3_RedtideHold, pulau 3 cerita Distress Signal). Dari code/: python tools/island_redtide_hold.py --write
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
# Bentuk (user 2026-12-27, vault Content_Lists/Distress_Signal 2.4): SATU benteng besar yang hampir menutupi pulaunya; tanah asli cuma karang di
# tepi. Bentuk "Dua Menara & Jembatan" (dipilih user 2026-12-27; kastel yang menyusut ke atas ditolak: kotaknya berulang).
#   Menara barat (7 lantai) & menara timur (5 lantai) mengapit jurang; aula panjang di belakang; tiga jembatan bersilang di atas jurang.
#   Lantai tiap 20 stud: Y 4, 24, 44, 64, 84, 104, 124. Rute: halaman -> menara barat -> Y 44 jembatan 1 -> timur, naik ke Y 64 -> jembatan 2
#   -> barat, naik ke Y 104 -> jembatan langit -> atap menara timur = teras laksamana & Beacon. Pintu belakang barat -> penjara -> aula.
# Lantai yang bertumpuk tidak terbaca peta tinggi: baloknya bernama Upper* / FortUpper, dilewati pemeriksa di sini,
# dan diuji dengan mesin jalur Roblox di Play. Titik di atasnya memakai tinggi tetap dan baru dimasukkan sesudah pemeriksaan.
import math, sys; sys.path.insert(0,'tools')
from island_big import Big, seg
W,Z=370,318; LV=[4,24,44,64,84,104,124,144]; FL,TOP=LV[0],LV[5]   # tinggi lantai; TOP = teras di atap menara timur
HX,FZ,BZ_=112,-90,102                             # tembok samping, depan, belakang
WK,EK=(-93,-27,-28,62),(30,94,-20,62)             # menara barat & timur: x1, x2, z1, z2
Big.skip=('ShedRoof','FortRoof','FortUpper','Lantern','UpperRamp','UpperPost','UpperProp','UpperDeck','GateFrame','GateHold','Flag')
Big.nostand=('FortWall','FortUpper','FortBase','Peak','Boulder','TreeTrunk','Post','Crates','LogPile','Watchtower','Cannon','Cage','Bunks')
I=Big(W,Z,((.02,3,2.4),(.02,5,.6)),53); R=I.r; T=I.terrace; pt=I.pol
I.beach(.6); I.groups['Places']={'Arrival':dict(Position=(0,0,-116))}
for x in (-1,1):
    for z,y in ((-92,1),(100,-1)):                                         # tepi pasir melingkari menara sudut: pelat kecil bersilang, bukan satu kotak besar
        for dx,dz,w,d,top,q in ((0,0,46,50,0,20),(8,-9*y*-1,34,38,0,-16),(-14,-12*y,36,30,0,38),(11,3,40,44,-1,31),(-4,-10*y,48,34,-1,6),(13,-4*y,34,46,-2,12)): I.shore(x*(118+dx),z+dz,w,d,top,x*q*y)
F=T(0,(FZ+BZ_)/2,2*HX+6,BZ_-FZ+6,FL,0,'Redtide Hold'); F['Tone']='RockDark'
MAIN=I.ramp(F,'-z',0,24,0); BACK=I.ramp(F,'-x',64,14,0)
PORCH=T(-43,-38.6,30,21,LV[1],0); PORCH['Tone']='RockDark'                   # pelataran & tangga besar: halaman -> lantai 2 menara barat
STAIR=[I.add('Ramp',(13.8,20,40),(-8,FL,-42),'Ramp',270,'RockDark')]
# --- tembok: ruas lurus dengan bukaan pintu & jendela; ambang di atasnya. `FortBase` = tembok lantai 1 yang di atasnya masih ada lantai
TICK=[0]
def wall(axis,at,a,b,top,doors=(),base=FL,th=4,tone='Rock',lintel=12,name='FortWall',win=()):
    TICK[0]+=1; top+=(TICK[0]%7)*.13 if name!='FortBase' else 0; cuts=sorted([(c,w,0) for c,w in doors]+[(c,w,1) for c,w in win]); edges=[a]+[e for c,w,_ in cuts for e in (c-w/2,c+w/2)]+[b]
    put=lambda n,p,q,y0,y1,t,k=None: I.add(n,((q-p) if axis=='x' else t,round(y1-y0,2),t if axis=='x' else (q-p)),((p+q)/2 if axis=='x' else at,y0,at if axis=='x' else (p+q)/2),None,0,k or tone)
    for p,q in zip(edges[::2],edges[1::2]):
        if q-p>.5: put(name,p,q,base-.5,top,th)
    for c,w,sill in cuts:
        if sill: put('FortUpper' if name=='FortUpper' else 'FortWall',c-w/2,c+w/2,base-.5,base+(8 if base==FL else 5.5),th)     # lantai 1 = celah panah, terlalu tinggi untuk dilompati
        if top>base+lintel+1: put('GateFrame',c-w/2,c+w/2,base+lintel,top-.2,th if sill else th-.6,None if sill else 'HullDark')
def block(name,w,h,d,x,y,z,tone='RockDark',yaw=0,label=None): return I.add(name,(w,h,d),(x,y,z),None,yaw,tone,label)
def gable(x,z,w,d,y,rise,along='x',tone='CanvasDark'):                       # atap pelana; `along` = arah bubungan
    for q in (-1,1):
        if along=='x': I.add('FortRoof',(w,rise,d/2),(x,y,z+q*d/4),'Ramp',0 if q<0 else 180,tone)
        else: I.add('FortRoof',(d,rise,w/2),(x+q*w/4,y,z),'Ramp',90 if q<0 else 270,tone)
def spire(x,z,w,y,rise,tone='CanvasDark'):                                   # atap limas dari empat balok sudut
    for u,v,q in ((-1,1,0),(1,1,90),(1,-1,180),(-1,-1,270)): I.add('FortRoof',(w/2,rise,w/2),(x+u*w/4,y,z+v*w/4),'Corner',q,tone)
def teeth(x1,x2,z1,z2,y,gap=13,keep=lambda x,z:True):                        # gigi benteng keliling
    for a,b,side in ((x1,x2,0),(z1,z2,1)):
        n=max(2,round((b-a)/gap))
        for i in range(n):
            for s in (0,1):
                t=a+(b-a)*(i+.5)/n; x,z=((x1,x2)[s],t) if side else (t,(z1,z2)[s])
                if keep(x,z): block('FortUpper',2.8 if side else 6,3+side*.12,6 if side else 2.8,x,y,z)
def plate(x1,x2,z1,z2,top,holes=(),tone='Hull',label=None,th=2):             # lantai berlubang di tempat tangga dari bawah tiba
    zs=sorted({z1,z2}|{z for h in holes for z in h[2:]})
    for a,b in zip(zs,zs[1:]):
        x=x1
        for h in sorted(h for h in holes if h[2]<=a and h[3]>=b)+[(x2,x2,0,0)]:
            if h[0]-x>.3: I.add('UpperDeck',(h[0]-x,th,b-a),((x+h[0])/2,top-th,(a+b)/2),None,0,tone,label); label=None
            x=h[1]
def rails(h,y,open_):                                                        # pagar lubang tangga; terbuka di sisi tempat tangganya tiba
    x1,x2,z1,z2=h
    for x in (x1-.9,x2+.9): block('FortUpper',1.8,5,z2-z1,x,y-.4,(z1+z2)/2)
    block('FortUpper',x2-x1+3.6,5.1,1.8,(x1+x2)/2,y-.4,z1-.9 if open_=='+' else z2+.9)
def ring(K,y,o=2,tone='RockDark'):                                           # pelipit batu di luar menara, di bawah lantai
    x1,x2,z1,z2=K
    for z in (z1,z2): block('FortUpper',x2-x1+2*o,2.2,2*o,(x1+x2)/2,y,z,tone)
    for x in (x1,x2): block('FortUpper',2*o-.1,2.1,z2-z1-2*o,x,y,(z1+z2)/2,tone)
def buttress(x,z,y,h,ax,s):                                                  # penopang miring; (ax, s) = arah luar
    w,d=(6,5) if ax=='z' else (5,6); name='FortWall' if y<=FL else 'FortUpper'; X,Z=(x,z+s*4) if ax=='z' else (x+s*4,z); block(name,w,h,d,X,y-.5,Z)
    I.add('FortRoof',(6,8,5),(X,y-.5+h,Z),'Ramp',{('z',-1):0,('z',1):180,('x',-1):90,('x',1):270}[ax,s],'RockDark')
# --- dua menara: per lantai (nama, pintu, jendela per sisi; `tall` = jendela tinggi); tangga: lantai -> (x, z bawah, z atas)
def keep(K,floors,stairs):
    x1,x2,z1,z2=K
    for i,(label,doors,win,tall) in enumerate(floors):
        y=LV[i]; top=LV[i+1]-(.5 if i==0 else 1.35); st=dict(name='FortBase') if i==0 else dict(name='FortUpper',base=y,th=3.4,lintel=15 if tall else 12)
        for side,ax,at,a,b in (('N','x',z1,x1,x2),('S','x',z2,x1,x2),('W','z',x1,z1+1.8,z2-1.8),('E','z',x2,z1+1.8,z2-1.8)): wall(ax,at,a,b,top,doors.get(side,()),win=win.get(side,()),**st)
        if i:
            h=[]
            if i-1 in stairs:
                x,a,b=stairs[i-1]; h=[(x-7,x+7,min(a,b),max(a,b))]; rails(h[0],y,'+' if b>a else '-')
                q=I.add('Ramp' if i==1 else 'UpperRamp',(14,20,40),(x,LV[i-1],(a+b)/2),'Ramp',0 if b>a else 180,'RockDark')
                if i==1: STAIR.append(q)
            plate(x1+.2,x2-.2,z1+.2,z2-.2,y,h,label=label)
keep(WK,(('Guard Hall',dict(N=[(-76,10)],E=[(20,10)],W=[(-8,9)],S=[(-60,10)]),dict(E=[(44,5)]),0),
    ('Armory',dict(N=[(-43,11)],S=[(-60,11)]),dict(N=[(-78,6)],W=[(34,6)],E=[(-8,7),(20,7)]),0),
    ('War Room',dict(E=[(-8,11)]),dict(N=[(-66,7),(-54,7)],W=[(-4,12),(34,7)],E=[(30,8)],S=[(-60,6)]),0),
    ("Officers' Quarters",dict(E=[(46,11)]),dict(N=[(-44,6),(-76,6)],W=[(8,7),(24,7),(42,7)],E=[(0,9)],S=[(-76,8),(-46,8)]),0),
    ('Plunder Store',{},dict(N=[(-60,20)],W=[(30,7)],E=[(4,6),(16,6),(40,6)],S=[(-60,16)]),1),
    ("Admiral's Hall",dict(E=[(8,12)]),dict(N=[(-76,9),(-60,9),(-44,9)],W=[(-6,8),(44,8)],E=[(38,9)],S=[(-70,9),(-50,9)]),1),
    ('Treasure Loft',{},dict(N=[(-60,8)],W=[(16,14)],E=[(16,14)],S=[(-60,8)]),0)),{0:(-82,44,4),1:(-40,4,44),3:(-82,0,40),4:(-58,0,40),5:(-82,40,0)})
keep(EK,(('Powder Store',dict(N=[(62,11)],W=[(20,10)],E=[(-8,9)],S=[(56,10)]),dict(N=[(43,5),(84,5)]),0),
    ('Mess Hall',dict(S=[(58,11)]),dict(N=[(62,16)],W=[(-5,7),(30,7)],E=[(-6,7),(48,7)]),0),
    ('Chart Room',dict(W=[(-8,11)]),dict(N=[(48,6),(62,6),(76,6)],E=[(-8,8),(10,14)],W=[(50,6)],S=[(62,9)]),0),
    ('Sail Loft',dict(W=[(46,11)]),dict(N=[(62,18)],W=[(4,6),(18,6)],E=[(20,7),(48,7)],S=[(48,7),(76,7)]),1),
    ('Gun Loft',{},dict(N=[(43,6),(81,6)],E=[(-4,6),(20,6),(44,6)],W=[(24,16)],S=[(62,6)]),0)),{0:(83,0,40),1:(40,44,4),2:(83,42,2),3:(60,36,-4)})
wx,wz,ex,ez=(WK[0]+WK[1])/2,(WK[2]+WK[3])/2,(EK[0]+EK[1])/2,(EK[2]+EK[3])/2
ring(WK,39.2); ring(WK,99,2.4); ring(EK,79.2); ring(EK,98.6,2.6)
# menara kecil di sudut, tiap satu beda tinggi, beratap limas
for x,z,h in ((WK[0],WK[2],158),(WK[1],WK[2],150),(WK[0],WK[3],146),(WK[1],WK[3],162),(EK[0],EK[2],122),(EK[1],EK[2],114),(EK[0],EK[3],116),(EK[1],EK[3],128)):
    block('FortWall',13,h-FL+.5,13,x,FL-.5,z,'RockLight'); block('FortUpper',15.4,2.6,15.4,x,h-1,z); spire(x,z,18,h+1.5,19)
buttress(-65,-30,FL,40,'z',-1); buttress(50,-22,FL,42,'z',-1); buttress(74,-22,FL,42,'z',-1)
for z,y,h in ((16,30,58),(52,FL,76)): buttress(-95,z,y,h,'x',-1)
for z,h in ((34,64),(48,50)): buttress(96,z,FL,h,'x',1)
# --- puncak menara barat: gigi, rumah atap berjendela, panji
block('FortRoof',WK[1]-WK[0]+8,3,WK[3]-WK[2]+8,wx,143.2,wz,'HullDark'); teeth(WK[0]-2,WK[1]+2,WK[2]-2,WK[3]+2,146,14)
block('FortUpper',44,24,52,wx,146,wz,'Rock',0,'Redtide Keep'); gable(wx,wz,54,62,170,26,'z')
for x in (-14,0,14):
    for z in (-26,26): block('FortUpper',7,11,1.6,wx+x,152+abs(x)*.02,wz+z,'HullDark')
for z in (-14,14):
    for x in (-22,22): block('FortUpper',1.6,11,9,wx+x,152,wz+z,'HullDark')
I.add('UpperPost',(2.6,34,2.6),(wx,192,wz),None,0,'Trunk'); I.add('Flag',(28,15,.6),(wx+15,210,wz),None,0,'Canvas','Redtide Banner')
# --- atap menara timur = teras laksamana. Satu-satunya jalan: jembatan langit
SKY=8; gap=lambda z: abs(z-SKY)<9
plate(EK[0]+.2,EK[1]-.2,EK[2]+.2,EK[3]-.2,TOP,(),'Path','Admiral Terrace')
for z in EK[2:]: block('FortUpper',EK[1]-EK[0]+3,5,2.6,ex,TOP-.4,z)
block('FortUpper',2.6,5.1,EK[3]-EK[2]-2.6,EK[1],TOP-.4,ez)
for a,b in ((EK[2]+1.3,SKY-6.8),(SKY+6.8,EK[3]-1.3)): block('FortUpper',2.6,5.1,b-a,EK[0],TOP-.4,(a+b)/2)
teeth(*EK,TOP+4.4,12.8,lambda x,z: not (x==EK[0] and gap(z)))
# --- tiga jembatan batu berbusur melintasi jurang
def bridge(y,z,w,label,arch):
    a,b=WK[1]-.2,EK[0]+.2; L=b-a; m=(a+b)/2; I.add('UpperDeck',(L,3,w),(m,y-3,z),None,0,'RockLight',label)
    for s in (-1,1): block('FortUpper',L-3.6,5,2,m,y-.4,z+s*(w/2-1)+s*.01)
    for i in range(-7,8): h=2.4+arch*(1-math.sqrt(max(0,1-(abs(i)/7.4)**2))); block('FortUpper',L/15+.02,h,w-3-abs(i)*.2,m+i*L/15,y-2.75-h,z,'Rock')
    for x in (-14,17):
        for s in (-1,1): I.add('UpperPost',(1.6,9,1.6),(x,y+.2,z+s*(w/2-1)),None,0,'Trunk'); LAMP.append((x,y+2,z+s*(w/2-2.3)))
LAMP=[]
bridge(LV[2],-8,14,'First Crossing',15); bridge(LV[3],46,14,'Second Crossing',18); bridge(TOP,SKY,14,'Sky Bridge',26)
# --- aula panjang di belakang kedua menara: dua lantai, atap pelana besar; ujung barat = penjara
HA=dict(name='FortBase'); HU=dict(name='FortUpper',base=LV[1],th=3.4,lintel=16)
wall('x',62,WK[1],EK[0],23.5,[(2,13)],win=[(-13,5),(17,5)],**HA); wall('x',BZ_,-80,80,23.5,win=[(-56,5),(-18,5),(6,5),(30,5),(62,5)],**HA); wall('x',62,WK[1],EK[0],44.6,win=[(2,18)],**HU); wall('x',BZ_,-80,80,44.6,win=[(-60,8),(-36,14),(0,24),(36,14),(60,8)],**HU)
for s in (-1,1): wall('z',s*80,64,100,23.5,[(82,10)],**HA); wall('z',s*80,64,100,44.6,win=[(82,12)],**HU)
wall('z',-44,64,100,23.5,[(76,10)],tone='RockLight',**HA)
plate(-79.8,79.8,61.8,101.8,LV[1],label='Banquet Gallery'); gable(0,83,170,45.2,45,24)
for x in (-24,8,40): I.stand('Post',x,82,3.4,3.4,17.8); I.add('UpperPost',(3.4,20.6,3.4),(x,LV[1]-.3,82),None,0,'Trunk')
for x in (-52,-22,22,52): buttress(x,BZ_,FL,26+abs(x)*.1,'z',1)
# --- tembok keliling, dua bangunan sandar (barak barat, dapur timur), gerbang bermenara
wall('x',FZ,-HX,HX,25,[(0,18)],th=5,lintel=13)
wall('z',-HX,FZ+2,-18,27); wall('z',-HX,-19,45,19.4,win=[(0,6),(26,6)]); wall('z',-HX,44,BZ_-1,24,[(70,10)])
wall('z',HX,FZ+2,-18,23); wall('z',HX,-19,31,17,win=[(6,6)]); wall('z',HX,30,BZ_-1,27)
for s in (-1,1): wall('x',BZ_,*sorted((s*78,s*(HX+2))),26)
wall('x',-18,-111,-94,18.4,[(-103,9)],tone='RockLight'); wall('x',44,-111,-98,18.2,[(-105,9)],tone='RockLight'); gable(-103.6,13,23,68,20.4,11,'z')
wall('x',-18,94,111,16,[(103,9)],tone='RockLight'); wall('x',30,94,111,15.8,[(103,9)],tone='RockLight'); I.add('FortRoof',(54,10,21),(104,18,6),'Ramp',270,'CanvasDark')
I.add('GateHold',(18,13,2),(0,FL-.5,FZ),None,0,'Hull','Main Gate'); I.add('GateHold',(2,11.8,10),(-HX,FL-.5,70),None,0,'Hull','Postern')
for x,h in ((-16,38),(16,42)): block('FortWall',14,h,15,x,FL-.5,FZ,'RockLight'); block('FortUpper',16.4,2.4,17.4,x,FL+h-1.6,FZ); spire(x,FZ,19,FL+h+.8,15)
block('FortUpper',18.2,7,7,0,FL+20,FZ); I.add('Flag',(12,16,.6),(0,FL+9.5,FZ-4.2),None,0,'CanvasDark')
for i in range(-6,7):
    if abs(i)>1: block('FortWall',6,2.6,5.4,i*13.6,25.2,FZ)
for s,y in ((-1,27.2),(1,23.2)):
    for i in range(5): block('FortWall',4.4,2.7,6,s*HX,y,-80+i*13)
# --- empat menara meriam: tubuh batu pejal, dek papan, dua meriam menghadap laut. Hanya bisa dihancurkan meriam kapal
TOWERS=[]
for i,(x,z,h) in enumerate(((-110,-88,86),(110,-88,70),(110,100,94),(-110,100,62))):       # tiap menara beda tinggi
    n=math.hypot(x,z); ux,uz=x/n,z/n; yaw=round(math.degrees(math.atan2(-ux,-uz)))
    I.add('Watchtower',(32,11+i*.2,32),(x,-4,z),None,0,'RockDark'); I.add('Watchtower',(27,h+4,27),(x,-4,z),None,0,'Rock','Cannon Tower '+'ABCD'[i])
    for k in (.42,.76): I.add('Watchtower',(29.4,2.2,29.4),(x,round(h*k,1),z),None,0,'RockDark')
    I.add('Watchtower',(34,2.6,34),(x,h,z),None,0,'HullDark'); px,pz=uz,-ux
    for e in (-7,7): I.add('Cannon',(4,4.2,13),(x+px*e+ux*7,h+2.6,z+pz*e+uz*7),None,yaw,'Metal')
    for e in (-1,1):
        for g in (-1,1): I.add('Watchtower',(6,5.5,6),(x+e*13.9,h+2.6,z+g*13.9),None,0,'RockDark')
    TOWERS.append((x,z))
# --- dermaga: pelataran batu di depan gerbang, dermaga kayu panjang berkepala T
I.pad(0,-115,112,30,.95,0,'RockLight','Quay'); I.shore(0,-133,150,20,-.9,3); I.shore(4,-140,132,18,-1.8,-2); I.add('Dock',(20,3,84),(0,-2.2,-170),None,0,'Hull','Redtide Dock'); I.add('Dock',(78,3.1,18),(0,-2.2,-218),None,0,'Hull')
for z in (-134,-158,-182,-206):
    for x in (-11,11): I.add('Post',(2,16,2),(x,-11,z),None,0,'Trunk')
for x in (-39,-20,20,39): I.add('Post',(2,16.4,2),(x,-11,-228),None,0,'Trunk')
for x,z,y in ((-46,-118,8),(44,-112,-12),(-34,-108,30)): I.stand('Crates',x,z,7,6,8.6,y)
I.stand('Post',54,-122,3,3,26); I.add('Flag',(26,2,2),(45,24,-122),None,0,'Trunk')                                      # derek muat
# --- halaman depan
for x,z,w,d,y in ((-76,-62,18,14,0),(88,-66,16,14,0)): I.shed(x,z,y,w,d,9,4)
for x,z,y in ((-50,-82,10),(-42,-81,40),(52,-82,-15),(40,-54,20),(-20,-58,12)): I.stand('Crates',x,z,6,6,8.6,y)
I.stand('LogPile',30,-81,16,7,8.4,4)
CX,CZ=-69,92                                                                # penjara: ujung barat aula
for dx,dz,w,d in ((-7,0,1,13),(7,0,1,13),(0,7,13,1)): I.add('Cage',(w,10+abs(dx)*.03+(.7 if dx>0 else 0),d),(CX+dx,FL-.5,CZ+dz),None,0,'Metal','Prison' if dz else None)
# --- lantai 1: ruang jaga, gudang mesiu, aula makan, barak, dapur
for x,z in ((-58,2),(-58,38),(58,6),(58,40)): I.stand('Post',x,z,3.4,3.4,17.8)
I.stand('Bunks',-45,-14,12,8,4.4,0,'Hull')
for z in (-6,8,22,34): I.stand('Bunks',-108,z,5,9,7,0,'Hull')
for x,z,y in ((-46,48,10),(-68,50,-12),(38,-4,0),(46,52,12),(72,-8,-8),(70,52,20),(108,18,0),(97,18,8),(74,94,0),(52,94,8),(-88,92,20),(90,76,12),(104,56,-10)): I.stand('Crates',x,z,6.4,6.4,8.6,y)
I.stand('Bunks',24,92,24,7,4.4,0,'Hull'); I.stand('Bunks',-10,72,12,6,4.4,0,'Hull')
# --- isi lantai atas
BX,BZ=62,48; hi=lambda x,z,y=TOP: dict(Position=(x,y,z))
I.add('UpperDeck',(18,.9,18),(BX,TOP,BZ),None,0,'RockLight')
def prop(x,z,i,w,h,d,yaw=0): I.add('UpperProp',(w,h+.5,d),(x,LV[i]-.5,z),None,yaw,'Trunk')
def post(x,z,i): I.add('UpperPost',(3.2,18.3,3.2),(x,LV[i]-.3,z),None,0,'Trunk'); LAMP.append((x,LV[i],z-2.1)); LAMP.append((x,LV[i],z+2.1))
for x,z,i in ((-62,18,1),(-66,4,2),(-66,36,2),(-54,12,3),(-54,34,3),(-50,16,6),(62,18,1),(64,18,2)): post(x,z,i)
for x,z,i,w,h,d,q in ((-52,-14,1,6,8,13,90),(-88,-14,1,5,8,13,0),(-60,44,1,14,4,8,0),                    # gudang senjata
    (-66,20,2,14,4,20,0),(-88,16,2,5,8,14,0),(-50,-20,2,14,7,5,0),                                      # ruang perang
    (-88,-14,3,5,5,12,0),(-70,-14,3,8,5,13,0),(-52,-14,3,8,5,13,0),(-40,24,3,8,6,8,15),                 # kamar perwira
    (-68,54,4,9,8.4,9,10),(-36,-6,4,9,8.4,9,20),(-40,30,4,8,6.4,14,-6),(-86,54,4,8,6.4,8,0),(-74,-16,4,9,6.4,9,12),   # jarahan
    (-76,-14,5,9,6,9,0),(-58,-16,5,10,9,6,0),(-38,54,5,8,6.4,8,15),(-88,20,5,4,7,12,0),                 # aula laksamana: meja & lemari
    (-60,50,6,14,6,9,0),(-40,-16,6,9,8.4,9,18),(-64,-16,6,10,6.4,8,0),                                  # harta
    (62,4,1,10,4,18,0),(62,38,1,10,4,18,0),(88,-13,1,6,7,8,0),(-10,78,1,16,4,6,0),(24,78,1,16,4,6,0),(-62,82,1,14,4,6,90),(62,84,1,14,4,6,90),   # ruang makan & aula
    (64,34,2,14,4,12,0),(72,-15,2,14,8,5,0),(88,52,2,6,6.4,8,0),                                        # peta
    (44,24,3,6,5,16,0),(64,54,3,18,5,6,0),(74,-14,3,8,6.4,8,10),                                        # layar
    (86,10,4,8,6.4,8,0),(38,2,4,7,6.4,7,0),(60,54,4,16,7,6,0),(86,54,4,8,6.4,8,12)): prop(x,z,i,w,h,d,q)
for x,z in ((40,46),(84,46)): I.add('UpperProp',(6,6.9,6),(x,TOP-.5,z),None,x%30,'Trunk')
# --- lentera menyala di tiap ruangan (IslandLayout memberi PointLight), 8 stud di atas lantai
for K,n in ((WK,7),(EK,5)):
    x1,x2,z1,z2=K
    for i in range(n):
        for z in ((-15,53) if i%2 else (12,55)): LAMP+=[(x1+2.4,LV[i],z),(x2-2.4,LV[i],z)]
LAMP+=[(x,y,z) for y in LV[:2] for x in (-24,8,40) for z in (79.9,84.1)]+[(s*77.6,y,72) for s in (-1,1) for y in LV[:2]]+[(-41.6,FL,90),(-46.4,FL,90)]
LAMP+=[(-94.6,FL,8),(-94.6,FL,34),(95.4,FL,8),(-20,FL,40),(23,FL,40),(-20,FL,0),(27.4,FL,8),(39,TOP-2,-12.8),(85,TOP-2,-12.8),(38,TOP-2,54.8),(86,TOP-2,54.8)]
for x,y,z in LAMP: I.add('Lantern',(1,1.6,1),(x,y+8,z),None,0,'Lamp')
# --- karang & tanah asli di tepi
for a,f,w,d,h in ((62,.93,14,12,16),(82,.90,17,14,21),(101,.92,13,12,14),(166,.93,15,13,17),(184,.91,17,14,22),(203,.93,13,12,15),(263,.90,15,13,18),(290,.93,14,12,20)): x,z=pt(a,f); I.rock(x,z,w,d,h,a%50-25,('Rock','RockLight','RockDark')[a%3],'Peak')
out=lambda x,z,m=6: abs(x)>HX+m or z<FZ-m-3 or z>BZ_+m
I.meadow(lambda x,z: out(x,z,26) and z>-90,.42)
# --- titik isi
one=lambda x,z: dict(Position=I.at((x,z))[0]); fit=lambda q,r=3: I.at(*(I.snap(x,z,r) for x,z in q))
PL={'Beacon':one(2,40),'Arrival':one(0,-118),'Gate':one(0,-101),'Postern':one(-128,70)}      # Beacon sementara di jurang; letak aslinya di teras dipasang sesudah pemeriksaan
I.groups['Places']=PL
LOW=fit([(-14,-66),(14,-66),(-46,-64),(48,-62),(70,-50)])+I.at((2,-4),(2,46),(-8,86),(30,84),(-58,-16),(-46,30),(60,24),(50,-8))   # E06-10 halaman, 11-12 jurang, 13-14 aula, 15-16 ruang jaga, 17-18 gudang mesiu
HIGH=[(62,TOP,11),(46,TOP,-3),(78,TOP,-3),(44,TOP,28),(80,TOP,28)]                                    # E01 laksamana, 02-05 pengawal di teras
WING=[(-28,24,88),(48,24,88),(-68,24,-8),(76,24,-8)]+[(-76,44,-8),(-60,44,52),(62,44,-6),(58,44,50)]+[(44,64,4),(78,64,52),(-44,64,10),(-60,64,50)]+[(-46,84,-14),(-38,104,28),(-72,104,52)]   # E19-20 galeri aula, 21-22 lantai 2, 23-26 lantai 3, 27-30 lantai 4, 31 lantai 5, 32-33 lantai 6 barat
I.points('Enemy','L',LOW); I.points('Guard','G',[I.at((CX,CZ))[0]])
TL=fit([(-46,-76),(82,-76)])+I.at((-105,60),(105,44),(-36,54),(66,72)); TH=[(-60,24,30),(84,24,54),(-84,44,34),(52,64,-10),(72,84,46),(-42,84,50),(-68,124,20),(38,104,38)]
CL=fit([(-64,-78),(60,-78),(-20,-80),(94,-50),(-94,-56),(-24,-114),(26,-120),(0,-150)])+I.at((-103,-40),(102,-38),(-86,78),(104,66),(-100,14),(-98,38),(102,0),(105,9),(-36,8),(38,48),(82,-12),(-56,94),(12,70),(64,70))
CH=[(-36,24,52),(-84,24,50),(70,24,-13),(40,24,51),(-72,24,96),(72,24,96),(-86,44,52),(-36,44,-18),(88,44,-6),(40,44,52),(-36,64,-12),(-84,64,54),(38,64,-8),(84,64,50),(-36,84,8),(-88,84,-10),(88,84,34),(42,84,50),(-54,104,54),(-86,104,-10),(-36,124,4),(-38,124,50)]
I.points('Tool','T',TL); I.points('Container','C',CL)
I.points('Mark','M',fit([pt(a,.93) for a in (72,92,174,193,252,278)]))
SPOT=[(v['Position'][0],v['Position'][2]) for g in I.groups.values() for v in g.values()]; RAMPS=[MAIN,BACK]+STAIR
clear=lambda x,z,c: out(x,z,7) and not (z<-90 and abs(x)<66) and not any(math.dist((x,z),t)<24+c*.4 for t in TOWERS) and math.dist((x,z),(-128,70))>12+c*.4
I.forest(dict(MistGiant=(4.2,27,8),MistStilt=(3.4,12,6),MistSnag=(3,24,4)),(('MistGiant',5,(1.0,1.5)),('MistSnag',6,(.8,1.3)),('MistStilt',4,(.8,1.1))),SPOT,RAMPS,('Post','Peak','Crates','Watchtower','FortWall'),clear,(.5,.98))
I.tidy()
def under():
    I.memo=None; MIX=(('MistFern','MistMoss'),('MistMoss','MistFern','MistMushroom'))
    for i,t in enumerate(I.trees): I.cluster(t[1],t[2],7,2,MIX[i%2])
    for i in range(60): x,z=pt(R.uniform(0,360),R.uniform(.72,.97)); I.cluster(x,z,8,2,MIX[i%2])
def report():
    bad=[]; x,z=HIGH[0][0],HIGH[0][2]; solid=[b for b in I.blocks if b['Position'][1]+b['Size'][1]>TOP+.7 and b['Position'][1]<TOP+6]
    r=next((r-1 for r in range(3,60) if any(I.inside(x+math.cos(q/24*math.pi)*r,z+math.sin(q/24*math.pi)*r,b) for q in range(48) for b in solid)),60); print('teras kosong sampai jari-jari',r)
    if r<24: bad.append(f'teras: arena hanya jari-jari {r}')
    decks=[b for b in I.blocks if b['Name']=='UpperDeck']; x,z=2,30
    for n,(px,py,pz) in [('musuh atas',p) for p in HIGH+WING]+[('tool atas',p) for p in TH]+[('wadah atas',p) for p in CH]:
        if not any(I.inside(px,pz,b,-1) and abs(b['Position'][1]+b['Size'][1]-py)<.05 for b in decks): bad.append(f'{n} ({px},{pz}): tidak di atas lantai')
        if any(I.inside(px,pz,b,2.2) and b['Position'][1]<py+4 and b['Position'][1]+b['Size'][1]>py+.5 for b in I.blocks): bad.append(f'{n} ({px},{pz}): mepet balok')
    flat=[b for b in I.blocks if not b.get('Shape') and b['Name'] in ('UpperDeck','FortUpper','FortRoof','UpperPost','UpperProp')]
    for i,a in enumerate(flat):                                             # permukaan sebidang di lantai atas (tidak dilihat check())
        for b in flat[i+1:]:
            if abs(a['Position'][1]+a['Size'][1]-b['Position'][1]-b['Size'][1])<.04 and all(abs(a['Position'][k]-b['Position'][k])<(a['Size'][k]+b['Size'][k])/2-.1 for k in (0,2)): bad.append(f"sebidang atas: {a['Name']} {a['Position']} & {b['Name']} {b['Position']}")
    walk=I.walk_from(x,z); c=lambda p:walk.get((round(p[0]/2),round(p[2]/2)),1e9)/16
    for g,v in I.groups.items():
        far=[k for k,q in v.items() if c(q['Position'])>200]
        if far: bad.append(f'tidak tersambung jalan: {g} {far}')
    print('ke jurang (detik jalan):',' '.join(f'{k}={c(v["Position"]):.0f}' for k,v in PL.items()))
    Big.skip=tuple(s for s in Big.skip if s!='GateHold'); I.bins=None; I.raster()
    for b in I.blocks:                                                      # puncak NoStand (tembok, ambang celah panah, peti) ditutup penghalang di game: tidak bisa dilewati
        if b['Name'] in Big.nostand and b['Name'] not in Big.skip and b['Size'][1]>=5:
            q=int(math.hypot(b['Size'][0],b['Size'][2])/4)+1; cx,cz=round(b['Position'][0]/2),round(b['Position'][2]/2)
            for i in range(cx-q,cx+q+1):
                for j in range(cz-q,cz+q+1):
                    if (i*2,j*2) in I.memo and I.inside(i*2,j*2,b): I.memo[(i*2,j*2)]=-99
    shut=I.walk_from(0,-118,2,7.4); Big.skip+=('GateHold',); I.bins=None; I.raster()
    if (0,-30) in shut or (round(x/2),round(z/2)) in shut: bad.append('benteng bisa dimasuki saat pintu tertutup')
    area=sum(1 for i in range(-92,93) for j in range(-80,81) if I.height(i*2,j*2)>-3.5); fort=(2*HX+6)*(BZ_-FZ+6)/4; print('benteng menutupi',round(100*fort/area),'% daratan'); return bad
if __name__=='__main__':
    I.far=30; I.see=0; under(); I.raster()
    bad=[b for b in I.check() if not b.endswith((', 4 stud persegi',', 8 stud persegi','sisi belakang')) and not b.startswith('arah 0: tepi')]   # tembok di semua sisi memang bentuk bentengnya; Beacon di dalam teras, yang terlihat dari laut = menara & panji
    bad+=report(); print('TEMUAN',len(bad)); print('\n'.join(bad[:40]))
    Bq={}
    for i,a in enumerate((318,0,42)): x,z=I.pol(a,1.0); n=math.hypot(x,z); q=230 if a else 330; Bq[f'F{i+1:02d}']=dict(Position=(round(x+x/n*q,1),-4,round(z+z/n*q,1)),Yaw=round((90-a)%360))   # armada sekutu berkumpul di depan dermaga
    I.groups['Berth']=Bq; I.groups['Places']['Beacon']=hi(BX,BZ,TOP+.9)
    I.points('Enemy','E',HIGH+[v['Position'] for v in I.groups['Enemy'].values()]+WING); I.points('Tool','T',[v['Position'] for v in I.groups['Tool'].values()]+TH); I.points('Container','C',[v['Position'] for v in I.groups['Container'].values()]+CH)
    if '--write' in sys.argv and (not bad or '--force' in sys.argv): I.write('RedtideHold')
