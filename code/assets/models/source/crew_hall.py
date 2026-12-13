# Crew Hall Lobby (LB-15, dulu "Tavern"; tanpa unsur alkohol). Koordinat = dunia Lobby (laut di -z). 1 unit = 1 stud.
# Jalankan: blender --background --python crew_hall.py -- <folder keluar> <folder kerja berisi common.py + tex2/> [layout]
import sys; exec(open(sys.argv[sys.argv.index('--')+2]+'/common.py',encoding='utf8').read())
G,F,U=18.1,20.0,34.0            # halaman batu, lantai bawah, lantai loteng
X0,XM,X1,Z0,Z1=-32,32,48,100,140 # aula X0..XM, sayap XM..X1
ZC,HD,XW=120,20,40              # sumbu atap aula, setengah kedalaman, sumbu sayap
EH,RH=38.0,48.5                 # tepi & puncak atap aula
EW,RW=51.0,57.0                 # tepi & puncak atap sayap
# Di Studio: Wall/Roof/Floor/Pane = Part terlihat di dalam mesh (CastShadow), Clear = tak terlihat; 6 WedgePart Collider_Gable dipasang manual.
COL=[];LAMP=[];SPOT={}
def col(kind,x0,x1,y0,y1,z0,z1,rx=0,rz=0):COL.append([kind]+[round(v,3) for v in((x0+x1)/2,(y0+y1)/2,(z0+z1)/2,abs(x1-x0),abs(y1-y0),abs(z1-z0),rx,rz)])
# ---------- tata letak dinding: (sumbu, posisi, dari, sampai, y0, y1, bukaan[(a,b,ya,yb,jenis)]) ----------
def win(c,y=23.5,w=4,h=6):return(c-w/2,c+w/2,y,y+h,'win')
WALLS=[
 ('z',Z0,X0,XM,F,EH,[win(-28),win(-21.5),(-6,6,F,F+13,'door'),win(11.2),win(21),win(27.5)]),
 ('z',Z1,X0,XM,F,EH,[win(-28),win(-21.5),win(21.5),win(28)]),
 ('x',X0,Z0,Z1,F,EH,[win(107.5),win(132.5)]),
 ('x',XM,Z0,Z1,F,EW,[(102,110,F,F+9.5,'door'),(112,128,U,U+8,'door')]),
 ('x',X1,Z0,Z1,F,EW,[win(106),win(134),win(106,37.5),win(115,37.5),win(125,37.5),win(134,37.5)]),
 ('z',Z0,XM,X1,F,EW,[win(XW-3.2),win(XW+3.2),(XW-3,XW+3,U,U+9.5,'door')]),
 ('z',Z1,XM,X1,F,EW,[win(XW),win(XW-3.2,37.5),win(XW+3.2,37.5)])]
def cells(a0,a1,y0,y1,ops):
    A=sorted({a0,a1,*[o[0] for o in ops],*[o[1] for o in ops]});out=[]
    for a,b in zip(A,A[1:]):
        m=(a+b)/2; H=sorted([(o[2],o[3]) for o in ops if o[0]<m<o[1]]); y=y0
        for p,q in H:
            if p>y+.01:out.append((a,b,y,p))
            y=q
        if y<y1-.01:out.append((a,b,y,y1))
    r=[]   # gabung kolom bersebelahan dengan tinggi sama
    for c in out:
        for d in r:
            if abs(d[1]-c[0])<.01 and d[2]==c[2] and d[3]==c[3]:d[1]=c[1];break
        else:r.append(list(c))
    return r
T=.5
for ax,p,a0,a1,y0,y1,ops in WALLS:
    for a,b,y,q in cells(a0,a1,y0,y1,ops):
        col('Wall',*((a,b,y,q,p-.4,p+.4) if ax=='z' else (p-.4,p+.4,y,q,a,b)))
    for a,b,y,q,k in ops:
        if k=='win':col('Pane',*((a,b,y,q,p-.1,p+.1) if ax=='z' else (p-.1,p+.1,y,q,a,b)))
# atap: lempeng miring (inti pejal)
def slab(kind,x0,x1,y0,z0,y1,z1,t,ext,axis):   # bidang tengah dari (y0,tepi) ke (y1,puncak)
    run=(z1-z0) if axis=='x' else (x1-x0); n=math.hypot(run,y1-y0); a=math.degrees(math.atan2(y1-y0,abs(run)))
    if axis=='x':
        s=1 if run>0 else -1; d=V((0,(y1-y0)/n,run/n)); c=V(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))-d*ext/2
        COL.append([kind]+[round(v,3) for v in(*c,x1-x0,t,n+ext,-s*a,0)])
    else:
        s=1 if run>0 else -1; d=V((run/n,(y1-y0)/n,0)); c=V(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))-d*ext/2
        COL.append([kind]+[round(v,3) for v in(*c,n+ext,t,abs(z1-z0),0,s*a)])
OV=2.2
for e in(Z0,Z1):slab('Roof',X0-1.6,XM,EH+.62,e,RH+.62,ZC,.5,OV,'x')
for e in(XM,X1):slab('Roof',e,XW,EW+.62,Z0-2,RW+.62,Z1+1.6,.5,OV-.4,'z')
CY0,CY1,CZ=33.4,36.4,90.2
slab('Roof',-11.4,11.4,CY0+.5,CZ,CY1+.5,Z0,.4,0,'x')
# segitiga gable (WedgePart: sisi tinggi = +Z lokal, kolom rx berisi yaw)
for z,w in((ZC-HD/2,0),(ZC+HD/2,180)):COL.append(['Gable',X0,(EH+RH)/2,z,.8,RH-EH,HD,w,0])
for z in(Z0,Z1):
    for x,w in((XW-4,90),(XW+4,-90)):COL.append(['Gable',x,(EW+RW)/2,z,.8,RW-EW,8,w,0])
# lantai
col('Floor',X0,X1,17,F-.05,92,Z1);col('Clear',X0,X1,F-1.05,F-.05,91,92)
for q in((XM,41,Z0,Z1),(41,X1,Z0,105),(41,X1,124,Z1)):col('Floor',q[0],q[1],U-.45,U-.05,q[2],q[3])
col('Floor',XM,X1,U-.45,U-.05,93,Z0)
def ramp(x0,x1,za,ya,zb,yb,t=.8):
    n=math.hypot(zb-za,yb-ya);a=math.degrees(math.atan2(yb-ya,zb-za)); d=V((0,(yb-ya)/n,(zb-za)/n)); c=V(((x0+x1)/2,(ya+yb)/2,(za+zb)/2))-V((0,d.z,-d.y))*t/2
    COL.append(['Clear']+[round(v,3) for v in(*c,x1-x0,t,n,-a,0)])
ramp(-9,9,85.6,G,91,F); ramp(41,47.5,104,F,124,U)
RAIL=3.4
def crail(x0,x1,z0,z1,y,h=RAIL):col('Clear',min(x0,x1)-.3,max(x0,x1)+.3,y,y+h,min(z0,z1)-.3,max(z0,z1)+.3)
for a,b in((X0+.4,-9.6),(9.6,X1-.4)):crail(a,b,91.4,91.4,F)
crail(X0+.4,X0+.4,91.4,Z0,F);crail(X1-.4,X1-.4,91.4,Z0,F)
crail(XM+.5,X1-.5,93.4,93.4,U);crail(XM+.5,XM+.5,93.4,Z0,U);crail(X1-.5,X1-.5,93.4,Z0,U)
crail(XM,XM,112,128,U);crail(41,41,105,124,U);crail(41,47.5,105,105,U)
col('Clear',XM-.3,XM+.3,U+RAIL,64,84,Z0)           # penahan: dari balkon tidak bisa melompat ke atap aula
MT_C=(0,114.5)
TAB=[(-20,107.5),(-20.5,131.5),(20,117.5)]            # meja kru tetap
STK=(20.5,130.5)                                     # meja kru stok (kursi menghadap pintu)
# ---------- detail ----------
MATS.update(Plaster=mat('Plaster',0),Roof=mat('RoofTile',0),Paper=mat('Paper',0),Cloth=mat('Cloth',0))
RED,NAVY,CREAM,GOLD=0,1,2,3
_uv=K.uv
K.uv=lambda s,g,u,v,band:(u/8,1-(band%2+min(max(v,.02),.98))/2) if g=='Roof' else _uv(s,g,u,v,band)
_box=K.box
def box(s,c,a,w,L,W,T,band,g='Wood',ch=None,plank=False,taper=1.0):   # balok tipis tanpa bevel (12 tris, bukan 28)
    if ch is None or ch<.16:
        if not plank and g in('Wood','Metal','Cloth') and min(W,T)<=.5:ch=0
    if ch!=0:return _box(s,c,a,w,L,W,T,band,g,ch,plank,taper)
    c=V(c);a=V(a).normalized();w=V(w);w=(w-a*w.dot(a)).normalized();t=a.cross(w);u0=s.r.uniform(0,16)
    P=[(-W/2,-T/2),(W/2,-T/2),(W/2,T/2),(-W/2,T/2)];e=[[c+a*(q*L/2)+(w*p[0]+t*p[1])*(taper if q>0 else 1) for p in P] for q in(-1,1)]
    for i in range(4):
        j=(i+1)%4;s.face(g,[e[0][i],e[0][j],e[1][j],e[1][i]],[s.uv(g,u0,.04,band),s.uv(g,u0,.96,band),s.uv(g,u0+L,.96,band),s.uv(g,u0+L,.04,band)],w*(P[i][0]+P[j][0])+t*(P[i][1]+P[j][1]))
    for k,q in((0,-1),(1,1)):s.face(g,e[k],[s.uv(g,u0+p[0]*.3,.5+p[1]/max(T,W)*.8,band) for p in P],a*q)
K.box=box
XA,YA,ZA=(1,0,0),(0,1,0),(0,0,1)
def plane(k,g,pts,out,sc=12.):
    a=max(range(3),key=lambda q:abs(out[q])); u,v=[(2,1),(0,2),(0,1)][a]
    k.face(g,[V(p) for p in pts],[(p[u]/sc,p[v]/sc) for p in pts],V(out))
def bx(k,x0,x1,y0,y1,z0,z1,band=5,g='Wood',ch=None):   # balok kayu, serat mengikuti sisi terpanjang
    d=[x1-x0,y1-y0,z1-z0]; i=max(range(3),key=lambda q:d[q]); ax=[XA,YA,ZA]; j=1 if i!=1 else 0; m=3-i-j
    k.box(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),ax[i],ax[j],d[i],d[j],d[m],band,g,ch=ch)
def rk(k,x0,x1,y0,y1,z0,z1,ch=.2):block(k,'Rock',x0,x1,y0,y1,z0,z1,0,ch)
def boards(k,x0,x1,z0,z1,y,along,w=1.6):
    n=len(k.f['Wood']);planks(k,x0,x1,z0,z1,along,w); k.f['Wood'][n:]=[([p+V((0,y,0)) for p in q],u,s) for q,u,s in k.f['Wood'][n:]]
def solid(x0,x1,y0,y1,z0,z1):col('Clear',x0,x1,y0,y1,z0,z1)
def tong(k,x,y,z,h=3.4,r=1.3,ax=False):   # tong ringan; y = dasar (berdiri) atau pusat (rebah)
    m=len(k.f['Wood']),len(k.f['Metal']);c=V((x,y+(0 if ax else h/2),z))
    k.lathe((0,-h/2,0),[(0,.1),(r*.76,.1),(r*.8,0),(r,h*.35),(r,h*.65),(r*.8,h),(r*.76,h-.1),(0,h-.1)],10,2,'Wood',True,True)
    rb=lambda q:r*(.8+.2*min(1,q/.35,(1-q)/.35))+.06     # gelang mengikuti lengkung tong
    for q in(.07,.84):
        a,b=h*(q-.5),h*(q+.09-.5);k.lathe((0,0,0),[(rb(q)-.12,a),(rb(q),a),(rb(q+.09),b),(rb(q+.09)-.12,b)],10,IRON)
    M=Matrix.Rotation(math.pi/2,3,'X') if ax else Matrix.Identity(3)
    for g,a in zip(('Wood','Metal'),m):k.f[g][a:]=[([M@p+c for p in q],u,s) for q,u,s in k.f[g][a:]]
def lilin(k,x,y,z,h=.8):k.lathe((x,y,z),[(.34,0),(.34,.1),(.15,.1),(.15,h),(0,h)],7,CREAM,'Cloth')
def buah(k,x,y,z):   # mangkuk kayu berisi apel
    k.lathe((x,y,z),[(.35,0),(.75,.42),(.62,.42),(0,.2)],9,1,'Wood')
    for a,b,c in((.25,.1,0),(-.22,.18,0),(.02,-.26,0),(0,.02,.28)):k.lathe((x+a,y+.22+c,z+b),[(0,0),(.24,.12),(.27,.28),(.14,.46),(0,.42)],7,0,'Roof')
def buku(k,x,y,z,w=1.5,d=1.1):   # buku terbuka
    for s in(-1,1):k.box((x+s*w*.26,y+.09,z),ZA,XA,d,w*.5,.16,CREAM,'Cloth',ch=.05)
    bx(k,x-w*.55,x+w*.55,y,y+.05,z-d*.56,z+d*.56,6)
LET=dict(T=[(0,1,1,1),(.5,0,.5,1)],A=[(0,0,.5,1),(1,0,.5,1),(.22,.38,.78,.38)],E=[(0,0,0,1),(0,1,.9,1),(0,.5,.75,.5),(0,0,.9,0)],R=[(0,0,0,1),(0,1,.85,1),(.85,1,.85,.5),(0,.5,.85,.5),(.35,.5,1,0)],C=[(0,0,0,1),(0,1,.95,1),(0,0,.95,0)],W=[(0,1,.22,0),(.22,0,.5,.75),(.5,.75,.78,0),(.78,0,1,1)],H=[(0,0,0,1),(1,0,1,1),(0,.5,1,.5)],L=[(0,0,0,1),(0,0,.9,0)],U=[(0,0,0,1),(0,0,1,0),(1,0,1,1)],I=[(.5,0,.5,1)])
def tulis(k,t,xc,y,z,w,h,gp,th=.4):   # huruf balok, dibaca dari sisi -z (kiri layar = +x)
    tot=len(t)*w+(len(t)-1)*gp
    for i,c in enumerate(t):
        x=xc+tot/2-i*(w+gp)
        for n,(a,b,u,v) in enumerate(LET.get(c,())):
            p=V((x-a*w,y+b*h,z-.02*n));q=V((x-u*w,y+v*h,z-.02*n));d=(q-p).normalized()*th*.45;k.beam(p-d,q+d,th,.34,CREAM,'Cloth',w=YA if abs(d.y)<.1 else XA,ch=.04)
def lembar(k,cx,cy,z,w,r,j,pin=True):   # poster menghadap -z; j = indeks lembar di tekstur Paper
    u0,v0=.5+(j%2)*.25,1-(j//2+1)*.5;a=math.radians(r);c=V((cx,cy,z))
    P=[c+V((-(u*math.cos(a)-v*math.sin(a)),u*math.sin(a)+v*math.cos(a),0)) for u,v in((-w/2,-w*.6),(w/2,-w*.6),(w/2,w*.6),(-w/2,w*.6))]
    k.face('Paper',P,[(u0+p*.25,v0+q*.5) for p,q in((0,0),(1,0),(1,1),(0,1))],None)
    if pin:k.box((cx,cy+w*.5,z-.04),XA,YA,.2,.2,.14,BRASS,'Metal',ch=.03)
def lamp(k,x,y,z,top,s=1.0,light=1):   # y = pusat kaca
    cage(k,x,y,z,s); k.beam((x,y+1.3*s,z),(x,top,z),.14,.14,IRON,'Metal'); LAMP.append([x,y,z,s,light])
def rail(k,p,q,y,n=1,h=3.0,post=(1,1)):   # pagar dua rel; n = jumlah ruas
    p,q=V((p[0],y,p[1])),V((q[0],y,q[1]))
    for i in range(n+1):
        if (i==0 and not post[0]) or (i==n and not post[1]):continue
        c=p.lerp(q,i/n);bx(k,c.x-.45,c.x+.45,y-.1,y+h+.4,c.z-.45,c.z+.45,5,ch=.08)
    for o in(1.35,h-.15):k.beam(p+V((0,o,0)),q+V((0,o,0)),.6,.4,6 if o<2 else 5)
# ---- dinding plester ----
W_=K('Walls',1)
def wp(ax,p,a,y):return (a,y,p) if ax=='z' else (p,y,a)
for ax,p,a0,a1,y0,y1,ops in WALLS:
    n=(0,0,1) if ax=='z' else (1,0,0)
    for s in(-1,1):
        for a,b,y,q in cells(a0,a1,y0,y1,ops):plane(W_,'Plaster',[wp(ax,p+s*T,u,v) for u,v in((a,y),(b,y),(b,q),(a,q))],V(n)*s)
    for a,b,y,q,k in ops:   # sisi tebal bukaan
        for u,m in((a,1),(b,-1)):
            o=V((m,0,0)) if ax=='z' else V((0,0,m)); plane(W_,'Plaster',[wp(ax,p-T,u,y),wp(ax,p+T,u,y),wp(ax,p+T,u,q),wp(ax,p-T,u,q)],o)
        plane(W_,'Plaster',[wp(ax,p-T,a,q),wp(ax,p+T,a,q),wp(ax,p+T,b,q),wp(ax,p-T,b,q)],(0,-1,0))
for s in(-1,1):
    plane(W_,'Plaster',[(X0+s*T,EH,Z0),(X0+s*T,EH,Z1),(X0+s*T,RH+.3,ZC)],(s,0,0))
    for z in(Z0,Z1):plane(W_,'Plaster',[(XM,EW,z+s*T),(X1,EW,z+s*T),(XW,RW+.3,z+s*T)],(0,0,s))
W_.done()
# ---- kaki batu, teras, tangga depan, cerobong ----
S_=K('Stone',2)
def seg(a,b,w):
    n=round((b-a)/w);return [(a+(b-a)*i/n,a+(b-a)*(i+1)/n) for i in range(n)]
for a,b in seg(X0-1,X1+1,7):
    j=S_.r.uniform(-.12,.12);rk(S_,a+.03,b-.03,17,20.5+j,Z1+.3,Z1+1.5+j)
for a,b in seg(Z0,Z1,7):
    j=S_.r.uniform(-.12,.12);rk(S_,X1+.3,X1+1.5+j,17,20.5+j,a+.03,b-.03)
    if not(a<124.5 and b>115.5):rk(S_,X0-1.5-j,X0-.3,17,20.5+j,a+.03,b-.03)
for a,b in seg(X0,-9,7.7)+seg(9,X1,7.8):rk(S_,a+.03,b-.03,17,19.5,91.2,93)
for x0,x1 in((X0,X0+1.6),(X1-1.6,X1)):rk(S_,x0,x1,17,19.5,93,Z0)
for i in range(2):
    for a,b in seg(-9,9,6):rk(S_,a+.02,b-.02,17,G+.65*(i+1),86.2+1.75*i,91.4,.12)
rk(S_,-9,9,17,19.5,91,92.5,.1)
for s in(-1,1):rk(S_,*sorted((s*9,s*10.7)),17,20.6,86.4,91.2)
OX=X0+24   # geseran cerobong & perapian terhadap dinding barat
rk(S_,OX-28.6,OX-23.9,17,24,114.8,125.2,.3);rk(S_,OX-28,OX-23.9,24,33,115.8,124.2,.3);rk(S_,OX-27.4,OX-24.3,33,51.5,117,123,.3);rk(S_,OX-27.9,OX-23.8,51.5,52.9,116.5,123.5);rk(S_,OX-27.2,OX-24.5,52.9,54.5,117.4,122.6)
rk(S_,OX-23.6,OX-20.8,F,20.45,115.6,124.4,.1);rk(S_,OX-23.6,OX-21.4,20.4,26.6,116,118);rk(S_,OX-23.6,OX-21.4,20.4,26.6,122,124);rk(S_,OX-23.6,OX-21.1,26.4,28.4,115.8,124.2);rk(S_,OX-23.6,OX-21.8,28.4,33,116.8,123.2);rk(S_,OX-23.6,OX-22.3,33,42.5,117.6,122.4)
S_.done(); solid(OX-28.4,OX-24,17,33,115,125);solid(OX-23.6,OX-21.3,F,28.4,115.9,124.1)
for s in(-1,1):solid(*sorted((s*9,s*10.7)),17,20.6,86.4,91.2)
solid(X0-1.2,X0,17,20.4,Z0,Z1);solid(X1,X1+1.2,17,20.4,Z0,Z1);solid(X0-1,X1+1,17,20.4,Z1,Z1+1.2)
# ---- rangka kayu ----
R_=K('Frame',3)
def hb(ax,p,a,b,y,h=1.0,t=1.5,band=5):bx(R_,*((a,b,y-h/2,y+h/2,p-t/2,p+t/2) if ax=='z' else (p-t/2,p+t/2,y-h/2,y+h/2,a,b)),band)
def vb(ax,p,a,y0,y1,w=1.0,t=1.5,band=5):bx(R_,*((a-w/2,a+w/2,y0,y1,p-t/2,p+t/2) if ax=='z' else (p-t/2,p+t/2,y0,y1,a-w/2,a+w/2)),band)
def db(ax,p,a,y,b,q,w=.8,t=1.34):R_.beam(wp(ax,p,a,y),wp(ax,p,b,q),w,t,6,w=(1,0,0) if ax=='z' else (0,0,1))
for x,z,h in((X0,Z0,EH+.6),(X0,Z1,EH+.6),(XM,Z0,EW+.6),(XM,Z1,EW+.6),(X1,Z0,EW+.6),(X1,Z1,EW+.6)):bx(R_,x-.95,x+.95,F-.4,h,z-.95,z+.95,5,ch=.14)
for z in(Z0,Z1):hb('z',z,X0,XM,EH-.5,1.1);hb('z',z,XM,X1,EW-.5,1.1)
hb('x',X0,Z0,Z1,EH-.5,1.1);hb('x',X1,Z0,Z1,EW-.5,1.1);hb('x',XM,Z0,Z1,EW-.5,1.1)
hb('x',X1,Z0,Z1,U-.4,1.2);hb('z',Z1,XM,X1,U-.4,1.2);hb('z',Z0,XM,X1,U-.7,1.1)
for x in(-17.6,16):vb('z',Z0,x,F,EH-1)
for x in(-16,0,16):vb('z',Z1,x,F,EH-1)
for z in(113.9,126.1):vb('x',X0,z,F,EH-1)
for z in(110.5,120,129.5):vb('x',X1,z,F,EW-1)
for a,b in((111,119.5),(120.5,129)):db('x',X1,a,20.6,b,33);db('x',X1,a,33,b,20.6)
hb('x',X1,Z0,Z1,45.6,.9);hb('z',Z1,XM,X1,45.6,.9);hb('z',Z0,XM,X1,45.6,.9)
for a,b in((Z0+.9,110),(111,119.5),(120.5,129),(130,Z1-.9)):db('x',X1,a,46,b,50)
for z in(Z0,Z1):
    for s in(-1,1):db('z',z,XW+s*7.2,46,XW+s*.6,50)
    vb('z',z,XW,45.6,EW,.9)
for s in(-1,1):
    db('x',X0,ZC+s*(HD-1.5),EH+.4,ZC+s*3.4,EH+8.2)
    for z in(Z0,Z1):db('z',z,XW+s*6.4,EW+.3,XW+s*.6,EW+4.4)
for z in(Z0,Z1):vb('z',z,XW,EW,RW,.9)
vb('x',X0,ZC,EH,RH,1.0)
for x in(XM+.95,X1-.95):   # penguat siku balkon
    R_.beam((x,U-1,94.2),(x,U-5.5,99.4),.8,.7,6)
# kusen pintu & jendela
for ax,p,a0,a1,y0,y1,ops in WALLS:
    for a,b,y,q,k in ops:
        if k=='win':
            for u in(a,b):vb(ax,p,u,y-.2,q+.2,.6,1.5,6)
            hb(ax,p,a-.5,b+.5,q+.1,.7,1.6,6);hb(ax,p,a-.7,b+.7,y-.1,.6,2.1,5)
            vb(ax,p,(a+b)/2,y,q,.24,.5,6)
            for m in(1/3,2/3):hb(ax,p,a,b,y+(q-y)*m,.22,.42,6)
        else:
            for u in(a,b):vb(ax,p,u,y,q+.4,1.1,1.7,5)
            hb(ax,p,a-1.1,b+1.1,q+.3,1.2,1.9,5)
# kuda-kuda
for x in(-16,0,16):
    R_.beam((x,EH-.2,Z0),(x,EH-.2,Z1),1.1,1.3,5);bx(R_,x-.5,x+.5,EH,RH-.4,ZC-.5,ZC+.5,5)
    for s in(-1,1):
        R_.beam((x,EH-.1,ZC+s*HD),(x,RH-.45,ZC),1.0,.9,5);R_.beam((x,EH+.5,ZC+s*1),(x,EH+5.4,ZC+s*9),.7,.7,6)
        if x!=0:
            bx(R_,x-.65,x+.65,F,EH-.7,ZC+s*(HD-.6)-.45,ZC+s*(HD-.6)+.45,5)
            R_.beam((x,EH-5,ZC+s*(HD-.9)),(x,EH-.7,ZC+s*(HD-5.2)),.7,.7,6)
for z in(108,116,124,132):
    R_.beam((XM,EW-.3,z),(X1,EW-.3,z),.9,1.0,5);bx(R_,XW-.4,XW+.4,EW,RW-.4,z-.4,z+.4,5)
    for s in(-1,1):R_.beam((XW+s*8,EW-.1,z),(XW,RW-.4,z),.8,.7,5)
R_.done()
# ---- atap ----
A_=K('Roof',4)
def roof(x0,x1,z0,z1,ye,yr,axis,n,ov,t=.42,boardsN=7,tails=0):
    if axis=='x':L=V((x1-x0,0,0));e=V((x0,ye,z0));S=V((0,yr-ye,z1-z0))
    else:L=V((0,0,z1-z0));e=V((x0,ye,z0));S=V((x1-x0,yr-ye,0))
    d=S.normalized();N=L.normalized().cross(d);N=N if N.y>0 else -N
    e=e-d*ov;Ln=S.length+ov;l=L.normalized();w=Ln/n
    for i in range(n):
        c=e+L/2+d*(w*(i+.5)-.12)+N*.42; up=(d*w-N*.16).normalized()
        A_.box(c,l,up,L.length+A_.r.uniform(-.08,.08),w+.34,t,i%2,'Roof',ch=.07)
    bw=Ln/boardsN
    for i in range(boardsN):A_.box(e+L/2+d*bw*(i+.5)-N*.36,l,d,L.length-.3,bw-.04,.26,i%5,ch=.03)
    for q in(0,1):A_.box(e+L*q+d*Ln/2+N*.02+l*(.12 if q==0 else -.12),d,N,Ln,1.15,.5,5,ch=.08)
    A_.box(e+L/2+N*.0+d*.1,l,N,L.length,.95,.4,5,ch=.06)
    for i in range(tails):A_.box(e+L*((i+.5)/tails)+d*(ov*.5+.4)-N*.72,d,N,ov+.6,.6,.5,6,ch=.04)
for e in(Z0,Z1):roof(X0-1.6,XM,e,ZC,EH+.62,RH+.62,'x',11,OV,boardsN=9,tails=15)
for e in(XM,X1):roof(e,XW,Z0-2,Z1+1.6,EW+.62,RW+.62,'z',5,OV-.4,boardsN=5,tails=11)
roof(-11.4,11.4,CZ,Z0,CY0+.5,CY1+.5,'x',4,0,boardsN=5)
for a,b,r in(((X0-1.7,RH+1.1,ZC),(XM,RH+1.1,ZC),1),((XW,RW+1.1,Z0-2.1),(XW,RW+1.1,Z1+1.7),1)):A_.beam(a,b,1.7,.8,r,'Roof',w=(0,0,1) if a[0]!=b[0] else (1,0,0),ch=.25)
A_.done()
# ---- lantai, teras, balkon, tangga ----
L_=K('Floors',5)
boards(L_,X0+.4,8,Z0+.2,Z1-.4,F,'x',1.8);boards(L_,8,X1-.4,Z0+.2,Z1-.4,F,'x',1.8)
for a,b in((X0,-9.1),(-9.1,9.1),(9.1,X1)):boards(L_,a,b,91,Z0+.2,F,'z',1.8)
boards(L_,XM+.4,41,Z0,Z1-.4,U,'z',1.7);boards(L_,41,X1-.4,Z0,105,U,'z',1.7);boards(L_,41,X1-.4,124,Z1-.4,U,'z',1.7);boards(L_,XM,X1,93,Z0,U,'x')
for z in(103.5,108,112,116,120,124.4,129,134):bx(L_,XM+.5,41 if 105<z<124 else X1-.5,U-1.4,U-.5,z-.35,z+.35,6)
for x in(34,38,42,46):bx(L_,x-.35,x+.35,U-1.3,U-.5,93.3,Z0,6)
bx(L_,XM-.3,X1+.3,U-1.4,U-.1,92.7,93.4,5);bx(L_,40.6,41.1,U-1.4,U+.05,104.7,124.3,5);bx(L_,41,47.5,U-1.4,U+.05,104.6,105.1,5)
for x in(XM+.1,X1-.1):bx(L_,x-.35,x+.35,U-1.4,U-.1,93,Z0,5)
for x in(XM+1.1,X1-1.1):bx(L_,x-.7,x+.7,17.5,U-1.3,93.1,94.5,5)
rail(L_,(XM+.5,93.4),(X1-.5,93.4),U,3);rail(L_,(XM+.5,93.4),(XM+.5,99.4),U,1,post=(0,0));rail(L_,(X1-.5,93.4),(X1-.5,99.4),U,1,post=(0,0))
rail(L_,(X0+.5,91.5),(-10,91.5),F,4);rail(L_,(10,91.5),(X1-.5,91.5),F,6);rail(L_,(X0+.5,91.5),(X0+.5,99.4),F,1,post=(0,0));rail(L_,(X1-.5,91.5),(X1-.5,99.4),F,1,post=(0,0))
rail(L_,(41,105),(41,123.6),U,4);rail(L_,(41,105),(47.2,105),U,1,post=(0,0));rail(L_,(XM,112.6),(XM,127.4),U,3)
N=14
for i in range(N):
    z=104+20*i/N;y=F+(i+1)
    if i<N-1:L_.box((44.3,y-.15,z+.78),XA,ZA,6.2,1.6,.3,i%5,ch=.05,plank=True)
    bx(L_,41.3,47.3,y-1.02,y-.28,z+.04,z+.2,(i+2)%5,ch=.02)
for x in(41.2,47.25):L_.beam((x,F-.1,103.9),(x,U-.6,123.9),1.3,.4,5)
for t in(.06,.36,.66):bx(L_,40.9,41.5,F+14*t,F+14*t+3.4,104+20*t-.3,104+20*t+.3,5)
for o in(1.6,3.1):L_.beam((41.2,F+14*.06+o,105.2),(41.2,F+14*.86+o,121.2),.5,.36,5)
L_.done()
d=V((0,14,20)).normalized();c=V((33.2,27+1.9,118)) ;COL.append(['Clear',41.2,28.6,113,.4,2.8,16,-34.992,0])
for x in(XM+1.1,X1-1.1):solid(x-.7,x+.7,F,U,93.1,94.5)
# ---- fasad: kanopi, papan nama, papan quest, prop teras ----
E_=K('Facade',6)
for s in(-1,1):
    x=s*9.8;bx(E_,x-.65,x+.65,17.5,CY0,91,92.3,5);bx(E_,x-1,x+1,F,F+.9,90.65,92.6,6)
    E_.beam((x,CY0-.1,91.2),(x,CY1-.1,Z0-.3),.8,.7,5);E_.beam((x-s*.4,CY0-3.6,91.6),(x-s*3.4,CY0-.5,91.6),.7,.6,6);E_.beam((x,CY0-3.4,92),(x,CY1-1.6,96),.6,.6,6)
    lamp(E_,s*7.6,29.4,93.2,CY0+.7);solid(x-.65,x+.65,F,CY0,91,92.3)
bx(E_,-11,11,CY0-.6,CY0+.4,91.1,92.1,5)
SY,SZ=34.3,89.45                                          # papan nama
for i in range(3):bx(E_,-10,10,SY+i*1.22,SY+(i+1)*1.22-.05,SZ-.25,SZ+.25,6,ch=.06)
for y in(SY-.3,SY+3.9):bx(E_,-10.7,10.7,y-.3,y+.3,SZ-.45,SZ+.45,3,ch=.08)
for x in(-10.4,10.4):bx(E_,x-.35,x+.35,SY-.5,SY+4.2,SZ-.5,SZ+.5,3,ch=.08)
for x in(-7,7):bx(E_,x-.35,x+.35,CY0-.4,SY+3.6,SZ+.2,SZ+1.2,5)
tulis(E_,'CREW HALL',0,SY+.8,SZ-.38,1.35,2.1,.72)
lamp(E_,XW,30.6,96.5,U-.6)
bx(E_,XW-3.2,XW+3.2,21.5,21.85,97.4,99,1,ch=.06)
for x in(XW-2.4,XW+2.4):bx(E_,x-.2,x+.2,F,21.5,97.6,98.8,6)
solid(XW-3.2,XW+3.2,F,21.85,97.4,99)
crate(E_,X1-2.6,F,97.4,2.8);solid(X1-4,X1-1.2,F,F+2.8,96,98.8);crate(E_,15.8,F,93.6,3);tong(E_,19,F,93.5);solid(14.3,20.4,F,F+3.2,92.2,95)
tong(E_,X0+2.4,F,97.8);solid(X0+1.1,X0+3.7,F,F+3.4,96.5,99.1)
for x in(16,-17.6):   # panji kain di dinding depan
    bx(E_,x-1.35,x+1.35,35.6,35.95,98.75,99.1,5);E_.box((x,32.6,98.95),YA,XA,6,2.2,.1,NAVY,'Cloth',ch=.02);E_.box((x,29.75,98.93),YA,XA,.5,2.24,.12,GOLD,'Cloth',ch=.02)
E_.done()
def sheet(k,P,uv):k.face('Paper',[V(p) for p in P],uv,None)
Q_=K('QuestBoard',7);qx=-12.6;qz=Z0-4
for x in(qx-4,qx+4):bx(Q_,x-.45,x+.45,F,30.6,qz+2.3,qz+3.2,5)
for i in range(5):bx(Q_,qx-3.8,qx+3.8,22.6+i*1.4,22.6+(i+1)*1.4-.04,qz+2.6,qz+2.95,(1,4,0,3,1)[i],ch=.04)
bx(Q_,qx-4.4,qx+4.4,22.1,22.7,qz+2.2,qz+3.1,5);bx(Q_,qx-4.4,qx+4.4,29.5,30.1,qz+2.2,qz+3.1,5)
Q_.box((qx,30.9,qz+2.3),XA,(0,.35,1),9.8,2.2,.3,6,ch=.05)
for i,(dx,y,w,t,j) in enumerate(((2.4,27.45,2.1,3,0),(.1,27.8,2.3,-2,1),(-2.3,27.4,2.1,4,0),(1.4,24.25,1.9,-4,1),(-1.2,24.15,2.0,2,0))):lembar(Q_,qx+dx,y,qz+2.52-.01*i,w,t,j)
Q_.done();solid(qx-4.4,qx+4.4,F,31,qz+2.2,qz+3.6);SPOT['DailyQuest']=[qx,26,qz+2.3]
# ---- meja peta ----
M_=K('MapTable',8);mx,mz=MT_C;mh=F+3.35
for i in range(5):bx(M_,mx-5.2,mx+5.2,mh-.5,mh,mz-4+i*1.6+.02,mz-4+(i+1)*1.6-.02,(1,3,0,4,2)[i],ch=.06)
for z in(mz-4.05,mz+4.05):bx(M_,mx-5.4,mx+5.4,mh-.75,mh+.06,z-.25,z+.25,5,ch=.06)
for x in(mx-5.3,mx+5.3):bx(M_,x-.25,x+.25,mh-.75,mh+.06,mz-4.2,mz+4.2,5,ch=.06)
for x in(mx-4.2,mx+4.2):
    for z in(mz-3,mz+3):bx(M_,x-.55,x+.55,F,mh-.5,z-.55,z+.55,5,ch=.1)
    bx(M_,x-.3,x+.3,F+.5,F+1.1,mz-3,mz+3,6)
bx(M_,mx-4.2,mx+4.2,F+.5,F+1.1,mz-.3,mz+.3,6)
y=mh+.05;h=3.5
sheet(M_,[(mx+h,y,mz-h),(mx-h,y,mz-h),(mx-h,y,mz+h),(mx+h,y,mz+h)],[(0,0),(.5,0),(.5,1),(0,1)])
M_.lathe((mx+4.4,mh,mz-2.4),[(0,0),(.46,0),(.46,.24),(.36,.32),(0,.32)],10,BRASS)
for x,z,q in((-4.4,2.7,.9),(-3.9,3.2,.6),(4.4,3,.8)):lilin(M_,mx+x,mh,mz+z,q)
bx(M_,mx-.35,mx+.35,mh+.1,mh+.5,mz+.2,mz+2,6,ch=.12);M_.beam((mx,mh+.4,mz+1.1),(mx,mh+2,mz+1.1),.1,.1,5);M_.box((mx,mh+1.3,mz+1.12),XA,YA,1.2,1,.06,CREAM,'Cloth',ch=.01)
buku(M_,mx-4.35,mh,mz-1.8,1.3,1)
M_.done();solid(mx-5.4,mx+5.4,F,mh,mz-4.3,mz+4.3);SPOT['HostMapTable']=[mx,mh-.4,mz]
# ---- interior ----
I_=K('Interior',9)
def karpet(x0,x1,z0,z1,b=RED):
    bx(I_,x0,x1,F+.0,F+.07,z0,z1,b,'Cloth',ch=.01)
    for z in(z0+.5,z1-.5):bx(I_,x0+.3,x1-.3,F+.03,F+.085,z-.16,z+.16,GOLD,'Cloth',ch=.01)
    for x in(x0+.5,x1-.5):bx(I_,x-.16,x+.16,F+.03,F+.085,z0+.3,z1-.3,GOLD,'Cloth',ch=.01)
karpet(-8.5,8.5,107.5,121.5);karpet(-7.5,7.5,125.2,134.8,NAVY)
# meja rekrutmen
dz,dh=129.4,F+3.7
for a,b in seg(-6,6,1.5):bx(I_,a+.02,b-.02,F+.1,dh-.35,dz-1.25,dz-.9,I_.r.randrange(5),ch=.05)
for x in(-6,0,6):bx(I_,x-.4,x+.4,F,dh-.35,dz-1.45,dz-.7,5)
for x in(-5.9,5.9):bx(I_,x-.2,x+.2,F+.1,dh-.35,dz-.9,dz+1.4,3)
bx(I_,-6.7,6.7,dh-.4,dh,dz-1.75,dz+1.6,1,ch=.12);bx(I_,-6.8,6.8,dh-.75,dh-.4,dz-1.7,dz-1.3,5)
I_.box((0,dh+.02,dz-.05),XA,ZA,5.2,3.45,.06,RED,'Cloth',ch=.01);I_.box((0,dh-1.05,dz-1.8),XA,YA,5.2,2.1,.08,RED,'Cloth',ch=.01);I_.box((0,dh-2.0,dz-1.84),XA,YA,5.22,.28,.08,GOLD,'Cloth',ch=.01)
buku(I_,0,dh+.05,dz-.1,2.2,1.5);I_.beam((-1.6,dh+.1,dz),(-2.1,dh+1.2,dz+.3),.1,.22,CREAM,'Cloth');I_.lathe((-1.6,dh+.04,dz),[(.26,0),(.26,.3),(.14,.4),(0,.4)],8,IRON)
I_.lathe((1.7,dh+.05,dz+.2),[(.3,0),(.3,.14),(.1,.2),(.14,.6),(0,.66)],8,BRASS)
for x,h in((4.6,1.0),(5.2,.65),(-5,.85)):lilin(I_,x,dh,dz+.5,h)
for i,x in enumerate((3.4,3.55,3.45)):bx(I_,x-.55,x+.55,dh+i*.22,dh+(i+1)*.22-.02,dz+.1,dz+.9,(RED,NAVY,GOLD)[i],'Cloth',ch=.02)
solid(-6.7,6.7,F,dh,dz-1.7,dz+1.5)
# dinding rekrutmen: roda kemudi, panji, papan poster kru, tulisan
wz=Z1-.85;wy=28.6
for i in range(12):
    a,b=[V((3*math.cos(t*math.pi/6),wy+3*math.sin(t*math.pi/6),wz)) for t in(i,i+1)];I_.beam(a,b,.62,.5-.04*(i%2),5)
for i in range(8):
    t=i*math.pi/4;I_.beam((0,wy,wz),(4.2*math.cos(t),wy+4.2*math.sin(t),wz),.34,.34,1 if i%2 else 3)
I_.box((0,wy,wz-.1),XA,YA,1.1,1.1,.7,BRASS,'Metal',ch=.2)
for s in(-1,1):
    x=s*6;bx(I_,x-1.5,x+1.5,34.1,34.45,wz,wz+.35,5);I_.box((x,30.4,wz+.2),YA,XA,7.4,2.4,.1,RED,'Cloth',ch=.02);I_.box((x,27,wz+.17),YA,XA,.5,2.44,.12,GOLD,'Cloth',ch=.02)
    x=s*11.6
    for i in range(5):bx(I_,x-3.6,x+3.6,24+i*1.6,24+(i+1)*1.6-.04,wz+.1,wz+.4,(0,3,1,4,0)[i],ch=.04)
    for y in(23.8,32.2):bx(I_,x-3.95,x+3.95,y-.3,y+.3,wz-.05,wz+.42,5)
    for e in(-3.75,3.75):bx(I_,x+e-.3,x+e+.3,23.5,32.5,wz-.08,wz+.42,5)
    for i,(dx,y,w,t) in enumerate(((-2.1,30,2,3),(.3,29.8,2.1,-3),(2.4,30.1,1.7,2),(-1.2,26.2,2.1,-2),(1.5,26.1,2.1,4))):lembar(I_,x+dx,y,wz+.04-.01*i,w,t,2+(i+(s>0))%2)
    crate(I_,x+s*1.6,F,Z1-2.4,2.8);solid(*sorted((x+s*.2,x+s*3)),F,F+2.8,Z1-3.8,Z1-1)
    x=s*8.6;I_.box((x,F+.8,Z1-2),XA,YA,2.8,1.6,1.8,1,ch=.06);I_.box((x,F+1.75,Z1-2),XA,ZA,2.9,1.9,.5,5,ch=.16)   # peti kecil
    for e in(-.95,.95):I_.box((x+e,F+1,Z1-2),YA,XA,2.1,.22,1.98,BRASS,'Metal',ch=.03)
    solid(x-1.45,x+1.45,F,F+2,Z1-3,Z1-1)
bx(I_,-6.6,6.6,34.9,37.2,wz+.15,wz+.45,6);tulis(I_,'RECRUIT',0,35.35,wz+.05,1.05,1.4,.55,.28)
# meja kru tetap: dua bangku, satu titik duduk per bangku
for i,(x,z) in enumerate(TAB):
    for q in range(3):bx(I_,x-2.9,x+2.9,F+2.85,F+3.2,z-2.4+q*1.6+.02,z-.8+q*1.6-.02,(q+i)%5,ch=.06)
    for s in(-1,1):
        bx(I_,x+s*2-.3,x+s*2+.3,F,F+2.85,z-1.6,z+1.6,5);bx(I_,x-2.8,x+2.8,F+1.55,F+1.85,z+s*3.5-.6,z+s*3.5+.6,(i+1)%5,ch=.06)
        for e in(-2,2):bx(I_,x+e-.2,x+e+.2,F,F+1.55,z+s*3.5-.45,z+s*3.5+.45,6)
        SPOT[f'FixedCrew{2*i+(s+3)//2}']=[x+s*1.1,F+1.85,z+s*3.5,0 if s>0 else 180]
    buah(I_,x+.9,F+3.2,z+.2);lilin(I_,x-1.6,F+3.2,z-.5,.7)
    (buku(I_,x-.9,F+3.2,z+1.1,1.4,1) if i!=1 else None);solid(x-2.9,x+2.9,F,F+3.2,z-2.4,z+2.4)
    for s in(-1,1):solid(x-2.8,x+2.8,F,F+1.85,z+s*3.5-.6,z+s*3.5+.6)
# meja kru stok: satu baris 3 kursi menghadap pintu, karpet merah, panji emas, lampu sendiri
sx,sz=STK;karpet(sx-7.3,sx+7.3,sz-3.4,sz+7)
for q in range(3):bx(I_,sx-6,sx+6,F+2.85,F+3.2,sz-1.8+q*1.2+.02,sz-.6+q*1.2-.02,(1,3,0)[q],ch=.06)
for s in(-1,1):bx(I_,sx+s*4.8-.35,sx+s*4.8+.35,F,F+2.85,sz-1.3,sz+1.3,5)
bx(I_,sx-4.8,sx+4.8,F+.7,F+1.2,sz-.25,sz+.25,6)
I_.box((sx,F+3.22,sz),XA,ZA,12.1,1.5,.06,GOLD,'Cloth',ch=.01)
for s in(-1,1):I_.box((sx+s*6.04,F+2.5,sz),ZA,YA,1.5,1.45,.06,GOLD,'Cloth',ch=.01)
for i in range(3):
    x=sx+4-4*i;z=sz+3.2
    bx(I_,x-1.1,x+1.1,F+1.55,F+1.85,z-1,z+1,3,ch=.06);I_.box((x,F+1.88,z-.05),XA,ZA,1.8,1.6,.1,RED,'Cloth',ch=.03)
    for e in(-.9,.9):
        bx(I_,x+e-.18,x+e+.18,F,F+1.55,z-.95,z-.6,5);bx(I_,x+e-.18,x+e+.18,F,F+5,z+.75,z+1.1,5)
    for y in(F+2.9,F+4.2):bx(I_,x-.9,x+.9,y-.35,y+.35,z+.8,z+1.02,3)
    SPOT[f'StockCrew{i+1}']=[x,F+1.9,z-.1,0];solid(x-1.1,x+1.1,F,F+1.85,z-1,z+1.1)
buah(I_,sx+2,F+3.25,sz);buah(I_,sx-2,F+3.25,sz)
for x in(sx-5.3,sx,sx+5.3):lilin(I_,x,F+3.25,sz-.2,.8)
solid(sx-6,sx+6,F,F+3.2,sz-1.8,sz+1.8)
lamp(I_,sx,32.5,sz+.5,EH-.2)
# peta besar berbingkai di dinding timur, menghadap ruangan
px=XM-.62;py,pz,ph=27.2,119.5,3.6
bx(I_,px,px+.2,py-ph-.1,py+ph+.1,pz-ph-.1,pz+ph+.1,6);I_.face('Paper',[V((px-.03,py+a*ph,pz+b*ph)) for b,a in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,0),(.5,0),(.5,1),(0,1)],None)
for e in(-1,1):bx(I_,px-.12,px+.2,py+e*ph-.25,py+e*ph+.25,pz-ph-.3,pz+ph+.3,5);bx(I_,px-.12,px+.2,py-ph,py+ph,pz+e*ph-.25,pz+e*ph+.25,5)
# api unggun perapian
for z,y in((118.9,20.75),(121.1,20.75),(120,21.35)):I_.beam((OX-23,y,z),(OX-21.2,y,z),.6,.6,6)
bx(I_,OX-23.45,OX-23.2,20.4,26.5,118,122,IRON,'Metal',ch=.02)
for x,z in((-16,109),(16,109),(-16,130)):lamp(I_,x,31.8,z,EH-.6)
# roda kemudi gantung di atas meja peta
wy=31.6;wr=3.8
for i in range(8):
    a,b=[V((mx+wr*math.cos(t*math.pi/4),wy,mz+wr*math.sin(t*math.pi/4))) for t in(i,i+1)];I_.beam(a,b,.5,.5,5)
    if i%2==0:
        I_.beam((mx,wy,mz),a*1.0,.3,.3,6);I_.beam(a,(mx,wy+4,mz),.1,.1,ROPE,'Metal');cage(I_,a.x,wy+1.0,a.z,.7);LAMP.append([a.x,wy+1.0,a.z,.7,0])
I_.beam((mx,wy-.4,mz),(mx,EH-.6,mz),.3,.3,IRON,'Metal');LAMP.append([mx,wy+.2,mz,0,1])
# sayap bawah: gudang perbekalan
for x,z in((34.4,138),(37.2,138)):tong(I_,x,F,z)
crate(I_,34.2,F,133.6,3);crate(I_,34.4,F+3,133.8,2.2);crate(I_,38,F,133.2,2.6);solid(33,38.6,F,F+3.4,136.6,139.4);solid(32.7,35.7,F,F+5.2,132.1,135.1);solid(36.7,39.3,F,F+2.6,131.9,134.5)
for i in range(4):I_.rope([(34.4+1.1*math.cos(t*math.pi/5),F+.18+i*.3,128.8+1.1*math.sin(t*math.pi/5)) for t in range(11)],.17)
lamp(I_,37,29.6,114,U-1.2)
# loteng: ruang kapten
bx(I_,33.4,40.6,U+2.8,U+3.2,135.6,139.2,1);solid(33.4,40.6,U,U+3.2,135.6,139.2)
for x in(34,40):bx(I_,x-.3,x+.3,U,U+2.8,136,138.9,5)
sheet(I_,[(38.6,U+3.23,135.9),(35.6,U+3.23,135.9),(35.6,U+3.23,138.9),(38.6,U+3.23,138.9)],[(0,0),(.5,0),(.5,1),(0,1)]);lilin(I_,34.2,U+3.2,138);buku(I_,39.7,U+3.2,137,1.2,.9)
bx(I_,33.2,43,U,U+.07,126,134,NAVY,'Cloth',ch=.01)
crate(I_,45.6,U,102,3);solid(44.1,47.1,U,U+3,100.5,103.5);crate(I_,34.2,U,102.2,2.6);solid(32.9,35.5,U,U+2.6,100.9,103.5)
lamp(I_,XW,43.4,116,EW-.8);lamp(I_,XW,43.4,132,EW-.8)
I_.done();SPOT['CrewRecruiter']=[0,dh+.8,dz];SPOT['RecruiterSpot']=[0,F+.08,dz+3.1,0]
SPOT['Fire']=[OX-22,21.2,120];SPOT['Smoke']=[OX-25.85,54.6,120];SPOT['Marker']=[-14,34,93]
json.dump(dict(col=COL,lamp=LAMP,spot=SPOT),open(SCR+'/tavern_col.json','w'));export('LobbyCrewHall')
if 'final' in sys.argv:sys.exit()
# ---------- pratinjau ----------
def pane(m,c,e):
    w=bpy.data.materials.new(m);w.use_nodes=True;b=w.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e;return w
PM,LM=pane('p',(1,.62,.28),.8),pane('l',(1,.6,.25),5)
def cube(c,s,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(c[0],-c[2],c[1]));o=bpy.context.object;o.scale=(s[0],s[2],s[1]);o.data.materials.append(m)
for c in COL:
    if c[0]=='Pane':cube(c[1:4],c[4:7],PM)
for x,y,z,s,l in LAMP:
    if s:cube((x,y,z),(.8*s,1.2*s,.8*s),LM)
    if l:
        q=bpy.data.lights.new('q','POINT');q.energy=2600;q.color=(1,.72,.42);q.shadow_soft_size=.8;o=bpy.data.objects.new('q',q);o.location=(x,-z,y-1.4);bpy.context.scene.collection.objects.link(o)
cube((0,G-.5,110),(300,1,200),MATS['Rock'])
shots('c',[((-44,46,20),(8,34,110),26),((74,56,36),(10,34,114),26),((0,28,94),(0,26,125),15),((-29,30,102),(16,25,128),16),((44,40,137),(38,36,100),15),((8,27,121),(21,25,134),20),((0,26,119),(0,28,139),18),((6,29,136),(-24,24,112),16)],None)
