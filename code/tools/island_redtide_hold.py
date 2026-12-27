# Denah awal Redtide Hold (DS3_RedtideHold, pulau 3 cerita Distress Signal). Dari code/: python tools/island_redtide_hold.py --write
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
# Bentuk (user 2026-12-27, vault Content_Lists/Distress_Signal 2.4): SATU benteng besar yang hampir menutupi pulaunya; tanah asli cuma karang di
# tepi. Ruang terbuka hanya halaman depan & teras. KASTEL BERTINGKAT setinggi +-170 stud (sketsa user 2026-12-27), makin ke atas makin kecil:
#   L1 Y 4 halaman, aula, sayap, penjara | L2 Y 18 galeri + sayap atas | L3 Y 34 gudang senjata & ruang perang | L4 Y 56 kamar perwira
#   L5 Y 78 dapur & gudang jarahan | L6 Y 100 aula harta | Y 122 teras laksamana & Beacon | menara utama di teras sampai +-Y 175.
# Tangga berganti sisi tiap lantai (belakang, depan, ...), jadi tiap lantai harus dilintasi. Pintu belakang barat -> penjara -> galeri.
# Lantai yang bertumpuk (L3 ke atas & sayap L2) tidak terbaca peta tinggi: baloknya bernama Upper* / FortUpper, dilewati pemeriksa di sini,
# dan diuji dengan mesin jalur Roblox di Play. Titik di atasnya memakai tinggi tetap dan baru dimasukkan sesudah pemeriksaan.
import math, sys; sys.path.insert(0,'tools')
from island_big import Big, seg
W,Z=370,318; FL,TER,L3,L4,L5,L6,TOP=4,18,34,56,78,100,122   # lantai 1-6 & teras
HX,FZ,KZ,BZ_=112,-90,-40,102                      # tembok samping; tembok depan; muka bangunan; tembok belakang
Big.skip=('ShedRoof','FortRoof','FortUpper','Lantern','UpperRamp','UpperPost','UpperProp','UpperDeck','GateFrame','GateHold','Flag')
Big.nostand=('FortWall','FortUpper','FortBase','Peak','Boulder','TreeTrunk','Post','Crates','LogPile','Watchtower','Cannon','Cage','Bunks')
I=Big(W,Z,((.02,3,2.4),(.02,5,.6)),53); R=I.r; T=I.terrace; pt=I.pol
I.beach(.6); I.groups['Places']={'Arrival':dict(Position=(0,0,-116))}
for x in (-1,1):
    for z,y in ((-92,1),(100,-1)):                                         # tepi pasir melingkari menara sudut: pelat kecil bersilang, bukan satu kotak besar
        for dx,dz,w,d,top,q in ((0,0,46,50,0,20),(8,-9*y*-1,34,38,0,-16),(-14,-12*y,36,30,0,38),(11,3,40,44,-1,31),(-4,-10*y,48,34,-1,6),(13,-4*y,34,46,-2,12)): I.shore(x*(118+dx),z+dz,w,d,top,x*q*y)
F=T(0,(FZ+BZ_)/2,2*HX+6,BZ_-FZ+6,FL,0,'Redtide Hold'); F['Tone']='RockDark'
KEEP=T(0,(KZ+79+BZ_)/2,148,BZ_-KZ-79,TER,0,'Gallery'); KEEP['Tone']='Path'
LAND=T(-80.5,84.5,15,18,TER-.12,0); LAND['Tone']='RockDark'
MAIN=I.ramp(F,'-z',0,24,0); BACK=I.ramp(F,'-x',58,14,0)
STAIR=[I.add('Ramp',(14,TER-FL,30),(x,FL,25),'Ramp',0,'RockDark') for x in (-25,25)]+[I.add('Ramp',(14,TER-.12-FL,30),(-81,FL,61),'Ramp',0,'RockDark')]
UP=[I.add('Ramp',(14,L3-TER,32),(x,TER,63),'Ramp',0,'RockDark') for x in (-66,66)]
# --- tembok: ruas lurus dengan bukaan pintu & jendela; ambang di atasnya. `FortBase` = tembok L1 yang di atasnya masih ada L2 (puncaknya
# rata lantai, jadi tanpa penghalang; penghalangnya akan menutup pintu L2)
TICK=[0]
def wall(axis,at,a,b,top,doors=(),base=FL,th=4,tone='Rock',lintel=12,name='FortWall',win=()):
    TICK[0]+=1; top+=(TICK[0]%7)*.13 if name!='FortBase' else 0; cuts=sorted([(c,w,0) for c,w in doors]+[(c,w,1) for c,w in win]); edges=[a]+[e for c,w,_ in cuts for e in (c-w/2,c+w/2)]+[b]
    put=lambda n,p,q,y0,y1,t,k=None: I.add(n,((q-p) if axis=='x' else t,round(y1-y0,2),t if axis=='x' else (q-p)),((p+q)/2 if axis=='x' else at,y0,at if axis=='x' else (p+q)/2),None,0,k or tone)
    for p,q in zip(edges[::2],edges[1::2]):
        if q-p>.5: put(name,p,q,base-.5,top,th)
    for c,w,sill in cuts:
        if sill: put('FortUpper' if name=='FortUpper' else 'FortWall',c-w/2,c+w/2,base-.5,base+(8 if base==FL else 5.5),th-.5)     # L1 = celah panah, terlalu tinggi untuk dilompati
        if top>base+lintel+1: put('GateFrame',c-w/2,c+w/2,base+lintel,top-.2,th-.6,None if sill else 'HullDark')
BASE=dict(name='FortBase',lintel=10.5); UPP=dict(name='FortUpper',base=TER,th=3.4,lintel=11)      # tembok L2 di atas ruangan L1: di peta tinggi akan menutup pintu di bawahnya, jadi dilewati
wall('x',FZ,-HX,HX,19,[(0,18)],th=5,lintel=13)                              # tembok halaman
for s in (-1,1): wall('z',s*HX,FZ+2,KZ-1,18)
R2=33                                                                       # puncak tembok L2 = bawah atap sayap
for s in (-1,1):
    X=lambda a,b: sorted((s*a,s*b))
    wall('x',KZ,*X(32,HX+2),TER,[(s*72,10)],win=[(s*50,6),(s*94,6)],**BASE); wall('x',KZ,*X(32.4,HX+1.6),R2,win=[(s*52,7),(s*72,7),(s*92,7)],**UPP)   # muka bangunan: dua lantai berjendela
    wall('z',s*HX,KZ+1,23,TER-.15,win=[(-20,6),(4,6)],**BASE); wall('z',s*HX,KZ+1,23,R2,win=[(-22,7),(6,7)],**UPP)
    wall('x',24,*X(35,HX-1),TER,[(s*92,10)],tone='RockLight',**BASE); wall('x',24,*X(35,HX-1),R2,[(s*55,11)],tone='RockLight',**UPP)
    wall('z',s*HX,22,BZ_-1,R2,[(70,10)] if s<0 else (),win=[(46,6)],lintel=11); wall('x',BZ_,*X(73,HX+2),R2)
    wall('z',s*34,KZ+1,40.5,32,[(-14,11)],tone='RockLight',lintel=11)
    wall('z',s*75.1,40,BZ_-1,R2-.6,[(86,10)] if s<0 else (),base=TER,th=2.6,tone='RockLight',lintel=11)
    wall('x',41.2,*X(36,74),R2-.6,[(s*55,11)],base=TER,th=2.4,tone='RockLight',lintel=11)
wall('x',KZ,-32,32,32,[(0,16)],lintel=14)                                   # pintu aula
wall('x',BZ_,-75,75,TER+.0,name='FortBase'); wall('x',BZ_,-75,75,R2-.8,base=TER,th=3.4,lintel=11,win=[(x,17) for x in (-54,-27,0,27,54)])   # galeri berjendela ke laut selatan
wall('x',41.2,-34,34,R2-.6,[(-25,14),(25,14)],base=TER,th=2.4,tone='RockLight',lintel=11)
# --- lantai atas: sayap L2, lalu teras L3 dengan dua lubang tangga
def deck(x1,x2,z1,z2,top,th,tone='Hull',label=None): I.add('UpperDeck',(x2-x1,th,z2-z1),((x1+x2)/2,top-th,(z1+z2)/2),None,0,tone,label)
for s in (-1,1):
    a,b=sorted((s*35.9,s*(HX-1.8))); deck(a,b,KZ+1.8,22.2,TER,1.5,'Hull','Upper Wing'); a,b=sorted((s*35.9,s*75.4)); deck(a,b,22.2,40.2,TER,1.5)
for x in (-34,0,34):
    for z in (60,86): I.stand('Post',x,z,3.4,3.4,L3-TER-1.5)
# --- daun pintu: gerbang utama & pintu belakang (kodenya belum ada, jadi tembus)
I.add('GateHold',(18,13,2),(0,FL-.5,FZ),None,0,'Hull','Main Gate'); I.add('GateHold',(2,11.8,10),(-HX,FL-.5,70),None,0,'Hull','Postern')
for x in (-13,13): I.add('FortWall',(8,25,9),(x,FL-.5,FZ),None,0,'RockDark')
for i in range(-6,7):                                                      # gigi tembok depan & belakang
    if abs(i)>1: I.add('FortWall',(6,2.6,5.4),(i*15,18.6,FZ),None,0,'RockDark')
# --- lantai atas. Tiap tingkat: (setengah lebar, muka, belakang); lantai berlubang di tempat tangga dari bawah tiba
def plate(x1,x2,z1,z2,top,holes,tone='Hull',label=None,name='UpperDeck',th=2):
    zs=sorted({z1,z2}|{z for h in holes for z in h[2:]})
    for a,b in zip(zs,zs[1:]):
        x=x1
        for h in sorted(h for h in holes if h[2]<=a and h[3]>=b)+[(x2,x2,0,0)]:
            if h[0]-x>.3: I.add(name,(h[0]-x,th,b-a),((x+h[0])/2,top-th,(a+b)/2),None,0,tone,label); label=None
            x=h[1]
def flight(x,z0,z1,y0,y1):                            # tangga dari z0 (bawah) ke z1 (atas), lebar 14
    I.add('UpperRamp',(14,y1-y0,abs(z1-z0)),(x,y0,(z0+z1)/2),'Ramp',0 if z1>z0 else 180,'RockDark')
def rails(h,y,open_):                                 # pagar lubang tangga; terbuka di sisi tempat tangganya tiba
    x1,x2,z1,z2=h
    for x in (x1-.9,x2+.9): I.add('FortUpper',(1.8,5,z2-z1),(x,y-.4,(z1+z2)/2),None,0,'RockDark')
    z=z1-.9 if open_=='+' else z2+.9; I.add('FortUpper',(x2-x1+3.6,5.1,1.8),((x1+x2)/2,y-.4,z),None,0,'RockDark')
def shell(w,z1,z2,y,top,gap):                         # dinding luar satu tingkat, berjendela
    U=dict(name='FortUpper',base=y,lintel=11); xs=[x for x in range(-int(w//gap)*gap,int(w//gap)*gap+1,gap) if abs(x)<w-8]; m=(z1+z2)/2; zs=[m+k*gap for k in range(-6,7) if z1+10<m+k*gap<z2-10]
    for z in (z1,z2): wall('x',z,-w,w,top,win=[(x,8) for x in xs],**U)
    for s in (-1,1): wall('z',s*(w-2),z1+1.5,z2-1.5,top,win=[(z,8) for z in zs],**U)
def ledge(w,z1,z2,w2,a,b,y):                          # atap tingkat bawah yang tersisa di luar tingkat atas, bergigi
    for s in (-1,1): p,q=sorted((s*(w2+.2),s*(w+2.5))); I.add('FortRoof',(q-p,2,z2-z1+5),((p+q)/2,y-1,(z1+z2)/2),None,0,'HullDark')
    I.add('FortRoof',(2*w2+.4,2.1,a-z1+2.2),(0,y-1,(z1-2.5+a-.3)/2),None,0,'HullDark')
    if z2-b>.5: I.add('FortRoof',(2*w2+.4,2.1,z2-b+2.2),(0,y-1,(z2+2.5+b+.3)/2),None,0,'HullDark')
    n=int(w//15)
    for i in range(-n,n+1): I.add('FortUpper',(6,3.4,2.4),(i*15,y+.9,z1-1.2),None,0,'RockDark')
    m=int((z2-z1)//18)
    for s in (-1,1):
        for i in range(m+1): I.add('FortUpper',(2.4,3.3,6),(s*(w+1.2),y+.9,z1+6+i*(z2-z1-12)/m),None,0,'RockDark')
B3,B4,B5,B6=(92,-32,100),(84,-27,99),(76,-22,98),(68,-17,97)     # tingkat 3-6 (teras = di atas tingkat 6)
H3=[(s*66-7,s*66+7,47,79) for s in (-1,1)]; H4=[(s*24-7,s*24+7,-8,36) for s in (-1,1)]; H5=[(s*50-7,s*50+7,43,87) for s in (-1,1)]; H6=[(s*28-7,s*28+7,-6,38) for s in (-1,1)]; H7=[(s*50-7,s*50+7,42,86) for s in (-1,1)]
for (w,a,b),y,H,n,tone in ((B3,L3,H3,'Armory Floor','Hull'),(B4,L4,H4,"Officers' Floor",'Hull'),(B5,L5,H5,'Plunder Store','Hull'),(B6,L6,H6,'Treasure Hall','Hull'),(B6,TOP,H7,'Admiral Terrace','Path')): plate(-w+.2,w-.2,a+.2,b-.2,y,H,tone,n)
for h in H3: rails(h,L3,'+')
for H,y0,y1,front in ((H4,L3,L4,1),(H5,L4,L5,0),(H6,L5,L6,1),(H7,L6,TOP,0)):
    for h in H: flight((h[0]+h[1])/2,*((h[3],h[2]) if front else (h[2],h[3])),y0,y1); rails(h,y1,'-' if front else '+')
shell(*B3,L3,L4-1.4,23); shell(*B4,L4,L5-1.4,22); shell(*B5,L5,L6-1.4,21); shell(*B6,L6,TOP-1.4,22)
ledge(HX,KZ,BZ_,*B3,L3); ledge(*B3,*B4,L4); ledge(*B4,*B5,L5); ledge(*B5,*B6,L6)
# sekat ruangan & tiang
def inner(axis,at,a,b,y,top,doors): wall(axis,at,a,b,top,doors,name='FortUpper',base=y,th=2.4,tone='RockLight',lintel=11)
inner('x',41,-89,89,L3,L4-1.6,[(-24,14),(24,14)])
for s in (-1,1): inner('z',s*40,B3[1]+2,40,L3,L4-1.6,[(6,12)])
inner('x',38.6,-81,81,L4,L5-1.6,[(-50,14),(0,12),(50,14)]); inner('z',0,B4[1]+2,37.6,L4,L5-1.6,[(-17,10)])
inner('x',42.4,-73,73,L5,L6-1.6,[(-28,14),(28,14)])
def post(x,z,y,y1): I.add('UpperPost',(3.2,y1-y-1.8,3.2),(x,y-.3,z),None,0,'Trunk')
for x in (-24,24):
    for z in (58,84): post(x,z,L3,L4); post(x,z,L4,L5); post(x,z,L5,L6)
for x in (-12,12):
    for z in (4,30,56,82): post(x,z,L6,TOP)
# --- teras: pagar bergigi & menara utama di antara dua tangga; arena di depannya, menghadap dermaga
w,a,b=B6
for z in (a,b): I.add('FortUpper',(2*w,5,2.4),(0,TOP-.4,z),None,0,'RockDark')
for s in (-1,1): I.add('FortUpper',(2.4,5.1,b-a-2.4),(s*(w-1.2),TOP-.4,(a+b)/2),None,0,'RockDark')
for i in range(-4,5):
    for z in (a,b): I.add('FortUpper',(6,2.6,2.8),(i*15.5,TOP+4.4,z),None,0,'RockDark')
for s in (-1,1):
    for i in range(7): I.add('FortUpper',(2.8,2.5,6),(s*(w-1.2),TOP+4.5,a+9+i*16),None,0,'RockDark')
KZ2=64                                                                      # tengah menara utama; dua tingkat, pejal
I.add('FortUpper',(58,3.6,44),(0,TOP-.4,KZ2),None,0,'RockDark'); I.add('FortUpper',(52,28,38),(0,TOP-.3,KZ2),None,0,'Rock','Redtide Keep'); I.add('FortUpper',(56,2.4,42),(0,TOP+15,KZ2),None,0,'RockDark'); I.add('FortRoof',(58,2.4,44),(0,TOP+27.5,KZ2),None,0,'HullDark')
for i in range(-1,2):
    for z in (-1,1): I.add('FortUpper',(6,3,2.4),(i*17,TOP+29.8,KZ2+z*20.6),None,0,'RockDark')
I.add('FortUpper',(34,12,26),(0,TOP+29.6,KZ2),None,0,'RockLight'); I.add('FortRoof',(38,2.2,30),(0,TOP+41.4,KZ2),None,0,'HullDark')
I.roof(0,KZ2,90,32,40,TOP+43.5,10,'CanvasDark')
# --- empat menara meriam: tubuh batu pejal, dek papan, dua meriam menghadap laut. Hanya bisa dihancurkan meriam kapal
TOWERS=[]
for i,(x,z) in enumerate(((-110,-88),(110,-88),(110,100),(-110,100))):
    n=math.hypot(x,z); ux,uz=x/n,z/n; yaw=round(math.degrees(math.atan2(-ux,-uz)))
    I.add('Watchtower',(32,11+i*.2,32),(x,-4,z),None,0,'RockDark'); I.add('Watchtower',(27,104,27),(x,-4,z),None,0,'Rock','Cannon Tower '+'ABCD'[i]); I.add('Watchtower',(29.4,2.2,29.4),(x,33+i*.15,z),None,0,'RockDark'); I.add('Watchtower',(29.2,2.2,29.2),(x,66+i*.15,z),None,0,'RockDark'); I.add('Watchtower',(34,2.6,34),(x,100,z),None,0,'HullDark')
    px,pz=uz,-ux
    for e in (-7,7): I.add('Cannon',(4,4.2,13),(x+px*e+ux*7,102.6,z+pz*e+uz*7),None,yaw,'Metal')
    for e in (-1,1):
        for g in (-1,1): I.add('Watchtower',(6,5.5,6),(x+e*13.9,102.6,z+g*13.9),None,0,'RockDark')
    TOWERS.append((x,z))
# --- dermaga: pelataran batu di depan gerbang, dermaga kayu panjang berkepala T
I.pad(0,-115,112,30,.95,0,'RockLight','Quay'); I.shore(0,-133,150,20,-.9,3); I.shore(4,-140,132,18,-1.8,-2); I.add('Dock',(20,3,84),(0,-2.2,-170),None,0,'Hull','Redtide Dock'); I.add('Dock',(78,3.1,18),(0,-2.2,-218),None,0,'Hull')
for z in (-134,-158,-182,-206):
    for x in (-11,11): I.add('Post',(2,16,2),(x,-11,z),None,0,'Trunk')
for x in (-39,-20,20,39): I.add('Post',(2,16.4,2),(x,-11,-228),None,0,'Trunk')
for x,z,y in ((-46,-118,8),(44,-112,-12),(-34,-108,30)): I.stand('Crates',x,z,7,6,8.6,y)
I.stand('Post',54,-122,3,3,26); I.add('Flag',(26,2,2),(45,24,-122),None,0,'Trunk')                                      # derek muat
# --- halaman depan
for x,z,w,d,y in ((-84,-56,18,14,0),(84,-56,18,14,0)): I.shed(x,z,y,w,d,9,4)
for x,z,y in ((-50,-80,10),(-42,-79,40),(52,-80,-15),(-87,-73,0),(87,-73,20)): I.stand('Crates',x,z,6,6,8.6,y)
I.stand('LogPile',30,-79,16,7,8.4,4)
# --- aula: meja panjang, dua baris tiang; barak, gudang mesiu, penjara, dapur
for x in (-15,15):
    for z in (-28,-2): I.stand('Post',x,z,3.4,3.4,26)
for x in (-96,-82,-68,-54): I.stand('Bunks',x,14,7,12,7,0,'Hull')
I.stand('Bunks',-104,-28,8,12,7,0,'Hull')
for x,z,y in ((58,12,0),(68,13,12),(100,6,-8),(48,-28,20),(100,-28,0)): I.stand('Crates',x,z,7,7,8.6,y)
CX,CZ=-101,37
for dx,dz,w,d in ((-7,0,1,13),(7,0,1,13),(0,7,13,1)): I.add('Cage',(w,10+abs(dx)*.03+(.7 if dx>0 else 0),d),(CX+dx,FL-.5,CZ+dz),None,0,'Metal','Prison' if dz else None)
for x,z,y in ((84,94,0),(83,34,15)): I.stand('Crates',x,z,7,7,8.6,y)
# --- isi teras & lantai atas. Panji di puncak menara utama = landmark
BX,BZ=44,8; hi=lambda x,z,y=TOP: dict(Position=(x,y,z))
I.add('UpperDeck',(18,.9,18),(BX,TOP,BZ),None,0,'RockLight')
I.add('UpperPost',(2.6,28,2.6),(0,TOP+44,KZ2),None,0,'Trunk'); I.add('Flag',(26,14,.6),(14,TOP+57,KZ2),None,0,'Canvas','Redtide Banner')
def prop(x,z,y,w,h,d,yaw=0): I.add('UpperProp',(w,h+.5,d),(x,y-.5,z),None,yaw,'Trunk')
for x,z in ((-59,-8),(59,30),(-59,34)): prop(x,z,TOP,6,6.4,6,x%30)
for s in (-1,1):
    for z in (-18,4,26): prop(s*82,z,L3,5,8,13)                              # rak senjata
    for z in (-14,6,26): prop(s*74,z,L4,8,5,13)                              # ranjang perwira
    prop(s*66,-8,L5,9,8.4,9,20*s); prop(s*64,24,L5,8,6.4,14,-6*s); prop(s*67,48.4,L5,8,6.4,8,0); prop(s*56,24,L6,9,6,9,20*s); prop(s*54,0,L6,8,6.4,8,-12*s); prop(s*70,92,L4,8,6.4,8,15)
prop(0,2,L3,12,4,20); prop(0,72,L3,26,4,8); prop(0,70,L4,20,4,9); prop(0,16,L5,14,4,24); prop(0,70,L5,20,5,8); prop(-82,88,L3,8,6.4,8,10); prop(82,88,L3,8,6.4,8,-15)
for x,z,y in ((-14,95,0),(14,95,10),(56,34,0)): I.stand('Crates',x,z,7,7,8.6,y)
I.stand('Bunks',0,73,24,8,4.4,0,'Hull')                                     # meja peta di galeri
for s in (-1,1):
    for x,z in ((100,-30),(44,12),(102,14)): I.add('Crates',(7,9.1,7),(s*x,TER-.5,z),None,s*x%20,'Hull')
# --- lentera menyala di tiap ruangan (IslandLayout memberi PointLight), menempel dinding / tiang setinggi 8 di atas lantai
LAMP=[(s*32.2,FL,z) for s in (-1,1) for z in (-24,0)]+[(s*35.9,FL,z) for s in (-1,1) for z in (-28,8)]+[(s*110.2,FL,-8) for s in (-1,1)]+[(s*72,FL,21.8) for s in (-1,1)]+[(s*110,FL,56) for s in (-1,1)]+[(s*73.2,FL,32) for s in (-1,1)]+[(x,TER,z-2.1) for x in (-34,0,34) for z in (60,86)]+[(s*73.4,TER,96) for s in (-1,1)]+[(s*35.9,TER,z) for s in (-1,1) for z in (-24,10)]+[(s*110.2,TER,-8) for s in (-1,1)]
LAMP+=[(s*38.4,L3,z) for s in (-1,1) for z in (-14,28)]+[(s*41.8,L3,z) for s in (-1,1) for z in (-14,28)]+[(s*87.6,L3,66) for s in (-1,1)]
LAMP+=[(x,y,z-2.1) for y in (L3,L4,L5) for x in (-24,24) for z in (58,84)]
LAMP+=[(s*1.8,L4,z) for s in (-1,1) for z in (4,28)]+[(s*79.6,L4,-4) for s in (-1,1)]+[(s*79.6,L4,66) for s in (-1,1)]
LAMP+=[(s*71.6,L5,z) for s in (-1,1) for z in (8,66)]+[(x,L5,40.6) for x in (-10,10)]+[(x,L5,-18.6) for x in (-10,10)]
LAMP+=[(x,L6,z-2.1) for x in (-12,12) for z in (4,30,56,82)]+[(s*63.6,L6,z) for s in (-1,1) for z in (12,62)]+[(x,TOP+2,KZ2-19.6) for x in (-14,14)]
for x,y,z in LAMP: I.add('Lantern',(1,1.6,1),(x,y+8,z),None,0,'Lamp')
# --- karang & tanah asli di tepi
for a,f,w,d,h in ((62,.93,14,12,16),(82,.90,17,14,21),(101,.92,13,12,14),(166,.93,15,13,17),(184,.91,17,14,22),(203,.93,13,12,15),(263,.90,15,13,18),(290,.93,14,12,20)): x,z=pt(a,f); I.rock(x,z,w,d,h,a%50-25,('Rock','RockLight','RockDark')[a%3],'Peak')
out=lambda x,z,m=6: abs(x)>HX+m or z<FZ-m-3 or z>BZ_+m
I.meadow(lambda x,z: out(x,z,26) and z>-90,.42)
# --- titik isi
one=lambda x,z: dict(Position=I.at((x,z))[0]); fit=lambda q,r=3: I.at(*(I.snap(x,z,r) for x,z in q))
PL={'Beacon':one(-6,50),'Arrival':one(0,-118),'Gate':one(0,-101),'Postern':one(-128,61)}      # Beacon sementara di galeri; letak aslinya di L3 dipasang sesudah pemeriksaan
I.groups['Places']=PL
HALL=[(-7,-18),(7,-18),(-6,6),(6,6)]
LOW=fit([(-14,-62),(14,-62),(-42,-62),(42,-62),(66,-72)])+I.at(*HALL)+fit([(-88,-14),(70,-8)])+fit([(-20,56),(20,56)])     # E06-10 halaman, 11-14 aula, 15-16 sayap bawah, 17-18 galeri
HIGH=[(-8,TOP,11),(-28,TOP,0),(10,TOP,0),(-28,TOP,24),(10,TOP,26)]                                    # E01 laksamana, 02-05 pengawal di teras
WING=[(-70,TER,-8),(62,TER,-14)]+[(-62,L3,2),(62,L3,2),(0,L3,-16),(0,L3,58)]+[(-42,L4,14),(42,L4,14),(-10,L4,90)]+[(-46,L5,10),(46,L5,10),(10,L5,90)]+[(-30,L6,60),(30,L6,60),(0,L6,18)]   # E19-20 sayap atas, 21-24 L3, 25-27 L4, 28-30 L5, 31-33 L6
I.points('Enemy','L',LOW); I.points('Guard','G',[I.at((CX,CZ))[0]])
TL=fit([(-46,-20),(82,14),(86,86),(0,30),(-88,-46),(90,-46)]); TH=[(-100,TER,4),(56,TER,-30),(-70,L3,-20),(0,L3,90),(66,L4,52),(-60,L5,34),(0,L6,44),(-40,TOP,34)]
CL=fit([(-64,-48),(60,-47),(-20,-80),(72,-82),(-104,2),(-46,8),(46,2),(86,-30),(104,-12),(-20,2),(20,-30),(-104,79),(100,34),(82,62),(102,64),(-24,-114),(26,-120),(0,-150),(-44,86),(44,60)])
CH=[(-52,TER,-28),(-88,TER,14),(84,TER,-28),(54,TER,12),(-56,L3,30),(56,L3,-20),(36,L3,92),(-40,L3,92),(-54,L4,-18),(54,L4,-18),(-70,L4,56),(0,L4,54),(-66,L5,62),(66,L5,62),(0,L5,-14),(-34,L6,90),(34,L6,90),(0,L6,68),(58,TOP,-8),(-36,TOP,-8),(-36,TOP,60),(36,TOP,60)]
I.points('Tool','T',TL); I.points('Container','C',CL)
I.points('Mark','M',fit([pt(a,.93) for a in (72,92,174,193,252,278)]))
SPOT=[(v['Position'][0],v['Position'][2]) for g in I.groups.values() for v in g.values()]; RAMPS=[MAIN,BACK]+STAIR+UP
clear=lambda x,z,c: out(x,z,7) and not (z<-90 and abs(x)<66) and not any(math.dist((x,z),t)<24+c*.4 for t in TOWERS) and math.dist((x,z),(-128,61))>12+c*.4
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
    decks=[b for b in I.blocks if b['Name']=='UpperDeck']; x,z=-12,50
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
    print('ke galeri (detik jalan):',' '.join(f'{k}={c(v["Position"]):.0f}' for k,v in PL.items()))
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
