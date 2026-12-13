# Post Outpost Plaza (LB-16) + papan Hall of Fame (LB-17). Post permanen sisi terbuka, bukan tenda kain & bukan bangunan.
# Koordinat LOKAL per model: y 0 = tanah, depan = -z. Posisi dunia & rotasi = argumen kedua finish(): [x, y, z, yaw].
# Jalankan: blender --background --python plaza_posts.py -- <folder keluar> <folder kerja: common.py + parts.py + tex2/> [final]
import sys; exec(open(sys.argv[sys.argv.index('--')+2]+'/common.py',encoding='utf8').read())
exec(open(SCR+'/parts.py',encoding='utf8').read())
MATS.update(PRoof=mat('PostRoof',0),PCloth=mat('PostCloth',0))
PURPLE,SKY,MAROON,LILAC=0,1,2,3          # pita PostCloth
TSEA,TPUR,TGOLD,TNAVY=0,1,2,3            # pita PostRoof
_uv2=K.uv
K.uv=lambda s,g,u,v,band:(u/8,1-(band+min(max(v,.02),.98))/4) if g=='PRoof' else _uv2(s,g,u,v,band)
LET.update(S=[(1,1,0,1),(0,1,0,.5),(0,.5,1,.5),(1,.5,1,0),(1,0,0,0)],P=[(0,0,0,1),(0,1,.9,1),(.9,1,.9,.45),(.9,.45,0,.45)],G=[(.95,1,0,1),(0,1,0,0),(0,0,.95,0),(.95,0,.95,.45),(.95,.45,.5,.45)],M=[(0,0,0,1),(0,1,.5,.35),(.5,.35,1,1),(1,1,1,0)],Y=[(0,1,.5,.5),(1,1,.5,.5),(.5,.5,.5,0)],B=[(0,0,0,1),(0,1,.8,1),(.8,1,.8,.5),(0,.5,.95,.5),(.95,.5,.95,0),(.95,0,0,0)],K=[(0,0,0,1),(.95,1,0,.45),(.3,.6,1,0)],O=[(0,0,0,1),(0,1,1,1),(1,1,1,0),(1,0,0,0)],F=[(0,0,0,1),(0,1,.9,1),(0,.5,.7,.5)])
LET.update({'1':[(.5,0,.5,1),(.5,1,.2,.75),(.15,0,.85,0)],'2':[(0,1,.9,1),(.9,1,.9,.5),(.9,.5,0,.5),(0,.5,0,0),(0,0,.95,0)],'3':[(0,1,.9,1),(.9,1,.9,0),(.15,.5,.9,.5),(0,0,.9,0)]})
DATA={}
def start():COL.clear();LAMP.clear();SPOT.clear()
def finish(name,place):DATA[name]=dict(col=list(COL),lamp=list(LAMP),spot=dict(SPOT),place=place);start()
def colr(kind,c,s,ry):COL.append([kind]+[round(v,3) for v in(*c,*s,0,0,ry)])
def mark(k):return {g:len(f) for g,f in k.f.items()}
def move(k,m,M,c):   # putar/geser semua muka yang dibuat sejak mark()
    for g,a in m.items():k.f[g][a:]=[([M@p+V(c) for p in q],u,s) for q,u,s in k.f[g][a:]]
RY=lambda a:Matrix.Rotation(math.radians(a),3,'Y'); RX=lambda a:Matrix.Rotation(math.radians(a),3,'X'); RZ=lambda a:Matrix.Rotation(math.radians(a),3,'Z'); ID=Matrix.Identity(3)
def octa(R,y,n=8):return [V((R*math.cos((i+.5)*2*math.pi/n),y,R*math.sin((i+.5)*2*math.pi/n))) for i in range(n)]
def rect(x,z,y,cz=0,cx=0):return [V((cx+x,y,cz+z)),V((cx-x,y,cz+z)),V((cx-x,y,cz-z)),V((cx+x,y,cz-z))]
def skirt(k,A,B,rows,band,g='PRoof',lip=.3):   # atap genteng bertingkat dari poligon A (bawah) ke B (atas)
    n=len(A);mid=sum(A,V((0,0,0)))/n
    for i in range(n):
        a0,a1,b0,b1=A[i],A[(i+1)%n],B[i],B[(i+1)%n]; d=(a1-a0).normalized(); N=d.cross((b0+b1)/2-(a0+a1)/2).normalized()
        if N.y<0:N=-N
        e=(a0+a1)/2; U=lambda p:(p-e).dot(d)
        if N.y<.35 and (b0-b1).length<1:   # ujung pelana hampir tegak: satu bidang rata tanpa undakan
            q=[a0,a1,b1+V((0,.3,0)),b0+V((0,.3,0))];k.face('Wood',q,[k.uv('Wood',U(p),v,5) for p,v in zip(q,(.95,.95,.05,.05))],N);continue
        for j in range(rows):
            q=[a0.lerp(b0,j/rows)+N*lip,a1.lerp(b1,j/rows)+N*lip,a1.lerp(b1,(j+1)/rows)+N*.06,a0.lerp(b0,(j+1)/rows)+N*.06]
            k.face(g,q,[k.uv(g,U(p)+1.33*(j%2),v,band) for p,v in zip(q,(.98,.98,.02,.02))],N)
            w=[q[0],q[1],q[1]-N*lip,q[0]-N*lip];k.face(g,w,[k.uv(g,U(p),v,band) for p,v in zip(w,(.9,.9,.98,.98))],V((e.x-mid.x,0,e.z-mid.z)))
def prism(k,P,h,g='Rock',sc=26.):   # balok poligon: sisi + atas
    n=len(P);c=sum(P,V((0,0,0)))/n;L=0
    for i in range(n):
        a,b=P[i],P[(i+1)%n];l=(b-a).length;k.face(g,[a,b,b+V((0,h,0)),a+V((0,h,0))],[(L/sc,0),((L+l)/sc,0),((L+l)/sc,h/sc),(L/sc,h/sc)],(a+b)/2-c);L+=l
    k.face(g,[p+V((0,h,0)) for p in P],[(p.x/sc,p.z/sc) for p in P],V((0,1,0)))
def flat(k,P,g,band):k.face(g,P,[k.uv(g,p.x,.5+p.z/40,band) for p in P],V((0,1,0)))
def carpet(k,x0,x1,z0,z1,y,g,b):
    bx(k,x0,x1,y,y+.07,z0,z1,b,g,ch=0)
    for z in(z0+.45,z1-.45):bx(k,x0+.3,x1-.3,y+.03,y+.09,z-.16,z+.16,GOLD,'Cloth',ch=0)
    for x in(x0+.45,x1-.45):bx(k,x-.16,x+.16,y+.03,y+.09,z0+.3,z1-.3,GOLD,'Cloth',ch=0)
def valance(k,x0,x1,y,z,h,cols,n):   # lidah kain berselang warna di tepi atap
    w=(x1-x0)/n
    for i in range(n):
        g,b=cols[i%len(cols)];c=x0+w*(i+.5);k.box((c,y-h/2,z),YA,XA,h,w-.04,.14,b,g,ch=0)
        P=[V((c-w/2+.02,y-h,z-.07)),V((c+w/2-.02,y-h,z-.07)),V((c,y-h-w*.32,z-.07))]
        for q in(0,.14):k.face(g,[p+V((0,0,q)) for p in P],[k.uv(g,p.x,.5,b) for p in P],V((0,0,-1 if q==0 else 1)))
def curtain(k,p,q,y0,y1,g,b,n=6):   # tirai berlipit dari titik p ke q (x,z)
    p,q=V((p[0],0,p[1])),V((q[0],0,q[1]));d=(q-p);w=d.length/n;d.normalize();N=V((-d.z,0,d.x))
    for i in range(n):
        c=p+d*w*(i+.5)+N*(.14 if i%2 else -.14);k.box((c.x,(y0+y1)/2,c.z),YA,d,y1-y0,w+.12,.22,b,g,ch=0)
def gold_text(k,m):k.f['Cloth'][m:]=[(q,[(u,v-.25) for u,v in uv],s) for q,uv,s in k.f['Cloth'][m:]]   # krem -> emas
def sign(k,t,y,z,W,gold=False,w=1.2,h=1.8,gp=.6,H=3.2,tick=.38,edge=(5,'Wood')):   # papan nama menghadap -z
    for i in range(2):bx(k,-W/2,W/2,y+i*H/2,y+(i+1)*H/2-.05,z-.22,z+.22,6,ch=.06)
    for e in(y-.2,y+H+.1):bx(k,-W/2-.5,W/2+.5,e-.25,e+.25,z-.4,z+.4,*edge,ch=.08)
    for x in(-W/2-.2,W/2+.2):bx(k,x-.3,x+.3,y-.4,y+H+.3,z-.42,z+.42,*edge,ch=.08)
    m=len(k.f['Cloth']);tulis(k,t,0,y+(H-h)/2-.05,z-.34,w,h,gp,tick)
    if gold:gold_text(k,m)
def wheel(k,c,r):   # roda kemudi menghadap z
    c=V(c)
    for i in range(12):
        a,b=[c+V((r*math.cos(t*math.pi/6),r*math.sin(t*math.pi/6),0)) for t in(i,i+1)];k.beam(a,b,r*.2,.46-.04*(i%2),5)
    for i in range(8):
        t=i*math.pi/4;k.beam(c,c+V((math.cos(t),math.sin(t),0))*r*1.4,r*.11,.32,1 if i%2 else 3)
    k.box(c-V((0,0,.1)),XA,YA,r*.37,r*.37,.6,BRASS,'Metal',ch=.12)
def cannon(k,c,ry,m=IRON,g='Metal',s=1.0):   # meriam pajangan, moncong ke -z sebelum diputar
    a=mark(k)
    b=mark(k);k.lathe((0,0,0),[(0,-3.1),(.28,-3.0),(.34,-2.75),(.2,-2.55),(.85,-2.4),(.88,-1.5),(.96,-1.5),(.96,-1.2),(.82,-1.2),(.72,.6),(.8,.6),(.8,.85),(.68,.85),(.58,2.7),(.78,2.85),(.78,3.2),(.42,3.2),(.38,2.2),(0,2.2)],12,m,g);move(k,b,RX(-84),(0,2.0,.2))
    for e in(-1,1):
        bx(k,e*1.15-.22,e*1.15+.22,.75,1.9,-1.6,2.3,3,ch=.06);bx(k,e*1.15-.23,e*1.15+.23,1.9,2.4,-.7,1.1,3,ch=.06)
        for z in(-1.1,1.7):b=mark(k);k.lathe((0,-.2,0),[(0,0),(.62,0),(.62,.4),(0,.4)],10,6,'Wood',False);move(k,b,RZ(90),(e*1.55,.62,z))
    for z in(-1.1,1.7):bx(k,-1.7,1.7,.45,.8,z-.2,z+.2,5)
    bx(k,-.95,.95,.85,1.15,-1.5,2.2,1)
    move(k,a,RY(ry)*s,c)
def coins(k,c,r,h,seed=0,n=12):   # gundukan koin
    c=V(c);k.lathe(c,[(r,0),(r*.86,h*.38),(r*.6,h*.75),(r*.3,h*.96),(0,h)],12,GOLD,'Cloth')
    q=random.Random(seed)
    for i in range(n):
        t=q.uniform(0,6.28);f=q.uniform(.15,.95);a=mark(k);k.lathe((0,0,0),[(.3,0),(.3,.09),(0,.09)],7,GOLD,'Cloth',False);move(k,a,RX(q.uniform(-35,35))@RZ(q.uniform(-35,35)),c+V((r*f*math.cos(t),h*(1-f**2)**.8+.03,r*f*math.sin(t))))
def gem(k,c,s,g,b):
    a=mark(k);k.lathe((0,0,0),[(0,-s),(s*.75,0),(s*.5,s*.35),(0,s*.35)],6,b,g,False);move(k,a,RX(25)@RZ(18),c)
def chest(k,c,ry,w=5.4,d=3.4,h=2.4):   # peti harta terbuka
    a=mark(k)
    for i in range(3):
        y=h*i/3
        for z in(-d/2,d/2):bx(k,-w/2,w/2,y,y+h/3-.04,z-.16,z+.16,(1,0,3)[i],ch=.04)
        for x in(-w/2,w/2):bx(k,x-.16,x+.16,y,y+h/3-.04,-d/2,d/2,(3,1,0)[i],ch=.04)
    bx(k,-w/2,w/2,0,.3,-d/2,d/2,6)
    for x in(-w/2+.5,0,w/2-.5):bx(k,x-.22,x+.22,-.02,h+.02,-d/2-.24,-d/2-.12,GOLD,'Cloth')
    for x in(-w/2,w/2):
        for z in(-d/2,d/2):bx(k,x-.26,x+.26,-.04,h+.04,z-.26,z+.26,GOLD,'Cloth',ch=.05)
    bx(k,-.5,.5,h-.9,h+.15,-d/2-.36,-d/2-.1,BRASS,'Metal',ch=.06)
    b=mark(k);n=6;r=d/2      # tutup lengkung, engsel di belakang
    for i in range(n):
        t=math.pi*(i+.5)/n;k.box((0,r*math.sin(t)*.8,-r*math.cos(t)),XA,(0,math.cos(t),math.sin(t)),w+.1,r*math.pi/n*.98,.26,(1,3,0)[i%3],ch=.03)
        for x in(-w/2+.5,0,w/2-.5):k.box((x,r*math.sin(t)*.8+.12*math.sin(t),-r*math.cos(t)-.12*math.cos(t)),XA,(0,math.cos(t),math.sin(t)),.44,r*math.pi/n+.06,.2,GOLD,'Cloth',ch=0)
    move(k,b,ID,(0,0,-r));move(k,b,RX(68),(0,h+.1,d/2))
    coins(k,(0,h*.55,0),min(w,d)*.62,1.9,3);gem(k,(-.9,h+.95,-.6),.42,'PCloth',SKY);gem(k,(.8,h+1.0,-.5),.46,'Cloth',RED);gem(k,(.1,h+1.35,.1),.42,'PCloth',LILAC)
    move(k,a,RY(ry),c)
def flag(k,x,y,z,h,g,b,w=3.4,s=1):   # tiang + bendera
    k.beam((x,y,z),(x,y+h,z),.26,.26,5);k.lathe((x,y+h,z),[(.0,0),(.28,.16),(.28,.34),(0,.5)],8,BRASS)
    for i in range(4):k.box((x+s*(w*(i+.5)/4+.1),y+h-1.2-.06*i,z+(.12 if i%2 else -.08)),XA,YA,w/4+.06,2.0-.16*i,.12,b,g,ch=0)
def gable(k,X,z0,z1,ye,yr,ov,band,rows=6,side=1.6):   # pelana sumbu x; z0/z1 tepi, puncak di tengah
    zc=(z0+z1)/2
    for s,ze in((-1,z0),(1,z1)):
        d=V((0,yr-ye,zc-ze));l=d.length;d.normalize();e=V((0,ye,ze))-d*ov;N=V((0,abs(d.z),-d.y if d.z>0 else d.y))
        w=(l+ov)/rows;Lx=2*(X+side)
        for i in range(rows):k.box(e+d*(w*(i+.5))+N*.5,XA,(d*w-N*.2).normalized(),Lx,w+.4,.4,band,'PRoof',ch=.06)
        n=6;bw=(l+ov)/n
        for i in range(n):k.box(e+d*bw*(i+.5)+N*.12,XA,d,Lx-.3,bw-.04,.22,i%5,ch=0)
        for x in(-X-side,X+side):k.box(e+d*(l+ov)/2+N*.25+V((x*.995,0,0)),d,N,l+ov,1.15,.5,5,ch=.08)
        k.box(e+N*.2,XA,N,Lx,.95,.4,5,ch=.06)
        for i in range(9):k.box(e+d*(ov*.5+.5)-N*.25+V(((i-4)*X/4.2,0,0)),d,N,ov+1.2,.6,.45,6)
        a=math.degrees(math.atan2(yr-ye,abs(zc-ze)));c=e+d*(l+ov)/2+N*.35
        COL.append(['Roof']+[round(v,3) for v in(*c,Lx-.4,.3,l+ov-.2)]+[round(s*a,3),0,0])
    k.beam((-X-side-.1,yr+.75,zc),(X+side+.1,yr+.75,zc),1.5,.7,band,'PRoof',w=ZA,ch=.2)
def tiang(k,x,z,y0,y1,w=1.1,kaki=True):
    bx(k,x-w/2,x+w/2,y0,y1,z-w/2,z+w/2,5,ch=.12);solid(x-w/2,x+w/2,y0,y1,z-w/2,z+w/2)
    if kaki:bx(k,x-w*.8,x+w*.8,y0,y0+.8,z-w*.8,z+w*.8,6,ch=.1)

# =================== PANGGUNG PELABUHAN (menggantikan HarbourPlatform di kit dermaga; crane kini di sudut & menghadap laut) ===================
# kerangka sendiri: y 0 = quay, lantai y 9, z 0 = tepi quay, laut -z, tangga +z
start();k=K('HarbourPlatform',31);Y=9;X=20;D=28
boards(k,-X,X,-D,0,Y,'x',1.6)
xs=[-X,-X/3,X/3,X];zs=[0,-D/2,-D]
def rel(a,b):
    for yy in(Y+1.5,Y+3.0):k.beam((a[0],yy,a[1]),(b[0],yy,b[1]),.8,.5,5)
    col('Clear',min(a[0],b[0])-.4,max(a[0],b[0])+.4,Y,Y+3.6,min(a[1],b[1])-.4,max(a[1],b[1])+.4)
for z in zs:
    for x in xs:
        edge=z!=-D/2 or abs(x)==X;top=Y+3.7 if edge else Y-1
        k.box((x,(top-7)/2,z),YA,XA,top+7,1.8,1.8,5,ch=.12);k.box((x,-14,z),YA,XA,14,1.84,1.84,7,ch=.12);solid(x-.9,x+.9,-21,top,z-.9,z+.9)
    k.box((0,Y-1.1,z),XA,YA,2*X,1.3,1.1,6)
for x in xs:k.box((x,Y-1.15,-D/2),ZA,YA,D,1.3,1.1,6)
for z in(0,-D):
    for a,b in zip(xs,xs[1:]):
        if z==0 and a==xs[1]:continue
        k.beam((a,.5,z+.12),(b,Y-1.8,z+.12),1.0,.5,5);k.beam((a,Y-1.8,z-.12),(b,.5,z-.12),1.0,.5,5);rel((a,z),(b,z))
for x in(-X,X):
    for a,b in((0,-D/2),(-D/2,-D)):
        k.beam((x+.12,.5,a),(x+.12,Y-1.8,b),1.0,.5,5);k.beam((x-.12,Y-1.8,a),(x-.12,.5,b),1.0,.5,5);rel((x,a),(x,b))
col('Clear',-X-.8,X+.8,Y-1,Y,-D-.8,.8)
N=11;w=5.9
for i in range(N):
    y=Y*(i+1)/(N+1);z=15-15*(i+.5)/N;k.box((0,y-.2,z),XA,ZA,2*w,1.62,.45,i%5,ch=.05,plank=True)
for x in(-w,w):
    k.beam((x,-.3,15.3),(x,Y-.6,0),1.3,.7,5);k.box((x,1.7,15.2),YA,XA,3.6,1.4,1.4,5,ch=.1)
    for o in(1.5,2.9):k.beam((x,o,15.2),(x,Y+o,.2),.6,.45,5)
    k.box((x,5.5,7.4),YA,XA,5.4,.9,.9,5,ch=.08);solid(x-.7,x+.7,-.1,3.5,14.5,15.9)
n_=math.hypot(15.6,Y);a_=math.degrees(math.atan2(Y,15.6));s_=math.sin(math.radians(a_));c_=math.cos(math.radians(a_))
COL.append(['Clear']+[round(v,3) for v in(0,Y/2-.5*c_,7.8-.5*s_,11.4,1,n_)]+[round(a_,3),0,0])
for x in(-w,w):COL.append(['Clear',x,Y/2+1.8,7.6,.7,3.4,17.4,round(a_,3),0,0])
def tlamp(x,z,y0,s,H=5.6):   # lentera berlengan di atas tiang panggung
    k.box((x,y0+H/2,z),YA,XA,H,1.05,1.05,5,ch=.1)
    k.box((x+s*1.4,y0+H-.9,z),XA,YA,3.6,.65,.6,5,ch=.07);k.beam((x+s*.45,y0+H-3.1,z),(x+s*2.0,y0+H-1.2,z),.45,.45,6);lamp(k,x+s*2.4,y0+H-2.75,z,y0+H-1.2)
for s in(-1,1):tlamp(s*X,-D,Y+3.5,-s);tlamp(s*X/3,0,Y+3.5,s)
cx,cz=-16.2,-17;m=mark(k)      # crane di sudut kiri, lengan menjorok ke laut
for s in(-1,1):
    k.beam((-1,0,s*1.8),(9,19,s*.5),1.0,.9,5);k.beam((-7,0,s*1.8),(-5.5,8,s*1.4),1.0,.9,5);k.beam((-5.5,8,s*1.4),(8,17.5,s*.5),.7,.6,6);k.beam((-7.4,.5,s*1.8),(1,.5,s*1.8),1,1,5)
for t in(.22,.42,.62,.82):k.beam((-1+10*t,19*t,-1.8+1.3*t),(-1+10*t,19*t,1.8-1.3*t),.55,.55,6)
k.rope([(13.2,18.8,0),(13.2,9,0)],.16);k.beam((7,16.3,0),(13.6,19.1,0),.8,.8,5);crate(k,13.2,5.6,0,3.4)
move(k,m,RY(90),(cx,Y,cz));solid(cx-2.3,cx+2.3,Y,Y+5,cz-1.6,cz+7.6)
k.done();finish('HarbourPlatform',[0,4,-76,0])

# =================== SHIPWRIGHT ===================  (di atas panggung)
start();k=K('Shipwright',5);XS,ZF,ZB=12,-6.6,6.2
for x in(-XS,XS):
    tiang(k,x,ZF,0,11.2,1.3);tiang(k,x,ZB,0,11.2,1.3)
    for z,s in((ZF,1),(ZB,-1)):k.beam((x,7.4,z),(x,10.8,z+s*3.4),.7,.6,6)
    k.beam((x,7.4,ZF),(x-math.copysign(3.6,x),10.8,ZF),.8,.7,6)
    bx(k,x-.55,x+.55,10.6,11.7,ZF-1,ZB+1,5)
    for z in(ZF,ZB):k.beam((x,11.6,z),(x,16.6,(ZF+ZB)/2),.8,.7,5)
    bx(k,x-.4,x+.4,11.6,16.6,-.6,.2,5)
tiang(k,0,ZB,0,11.2,1.1)
for z in(ZF,ZB):bx(k,-XS-1,XS+1,10.6,11.7,z-.55,z+.55,5,ch=.1)
gable(k,XS,ZF-.6,ZB+.6,11.8,17.0,1.5,TSEA,6)
valance(k,-XS+.8,XS-.8,10.6,ZF-.1,1.5,[('Cloth',NAVY),('Cloth',CREAM)],15)
sign(k,'SHIPWRIGHT',12.4,ZF-2.5,19,w=1.15,h=1.8,gp=.55)
for x in(-8.2,8.2):k.beam((x,11.2,ZF-.3),(x,14.4,ZF-2.4),.5,.5,5);k.beam((x,14.8,ZF-2.2),(x,14.9,ZF+1),.5,.5,5)
for x in(-9,9):lamp(k,x,7.3,ZF-.4,10.6,.9)
lamp(k,0,8.6,0,16.4,.9)
for i in range(5):bx(k,-XS+.6,XS-.6,.2+i*1.5,.2+(i+1)*1.5-.04,ZB-.2,ZB+.2,(0,3,1,4,2)[i],ch=.05)   # dinding belakang rendah
bx(k,-XS+.4,XS-.4,7.6,8.1,ZB-.45,ZB+.45,5);solid(-XS,XS,0,8.1,ZB-.4,ZB+.4)
wheel(k,(-6.2,5.0,ZB-.55),1.9)                                                                  # roda kemudi pajangan
for x in(4,6,8):bx(k,x-.12,x+.12,4.6,6.6,ZB-.5,ZB-.3,1);bx(k,x-.55,x+.55,4.0,4.8,ZB-.65,ZB-.25,IRON,'Metal',ch=.04)   # palu kayu kapal
bx(k,3,9,6.5,6.8,ZB-.5,ZB-.2,6)
for i in range(4):bx(k,-5.6,5.6,3.1,3.5,-4.4+i*.95,-4.4+(i+1)*.95-.03,(1,3,0,4)[i],ch=.06)      # meja kerja
bx(k,-5.8,5.8,2.6,3.2,-4.6,-4.2,5);bx(k,-5.8,5.8,2.6,3.2,-.8,-.4,5)
for x in(-5,0,5):bx(k,x-.35,x+.35,0,3,-4.3,-3.6,5);bx(k,x-.35,x+.35,0,3,-1.3,-.6,5)
for i in range(2):bx(k,-5.3,5.3,.3+i*1.25,.3+(i+1)*1.25-.04,-4.0,-3.8,(4,1)[i],ch=.04)
solid(-5.8,5.8,0,3.5,-4.6,-.4)
m=mark(k)                                                                                      # miniatur kapal
bx(k,-2.4,2.4,0,.3,-.7,.7,6)
for x in(-1.3,1.3):bx(k,x-.15,x+.15,.3,.75,-.5,.5,5)
k.box((-.2,1.05,0),XA,ZA,3.2,1.15,.75,0,ch=.16);k.box((1.95,1.12,0),XA,ZA,1.15,1.12,.7,0,ch=.14,taper=.25);k.box((-1.5,1.7,0),XA,ZA,.9,1.2,.65,3,ch=.06);k.box((-.2,1.44,0),XA,ZA,3.3,1.25,.12,6);k.beam((2.2,1.35,0),(3.2,1.8,0),.12,.12,5)
for x,h in((-.9,2.7),(.7,3.2)):
    k.beam((x,1.3,0),(x,1.3+h,0),.14,.14,5)
    for y,s in((.95,1.9),(2.1,1.4)):k.box((x+.12,1.4+y,0),YA,ZA,.95,s,.08,CREAM,'Cloth',ch=0);k.beam((x,1.93+y,-s/2),(x,1.93+y,s/2),.1,.1,5)
k.box((-.6,4.05,0),XA,YA,.6,.35,.06,RED,'Cloth',ch=0)
move(k,m,RY(8)*1.15,(-1.4,3.5,-2.6))
m=mark(k);P=[(-1.5,0,-1.1),(1.5,0,-1.1),(1.5,0,1.1),(-1.5,0,1.1)];k.face('Paper',[V(p) for p in P],[(0,1),(.5,1),(.5,0),(0,0)],V((0,1,0)));k.face('Paper',[V(p)-V((0,.06,0)) for p in P],[(0,1),(.5,1),(.5,0),(0,0)],V((0,-1,0)));move(k,m,RY(12),(3.4,3.56,-2.5))   # dua muka: Roblox menolak mesh setebal 0
lilin(k,5.0,3.5,-1.3,.7)
for j,(y,n) in enumerate(((.5,4),(1.5,3),(2.5,2))):                                             # tumpukan balok kayu
    for i in range(n):bx(k,7.0+j*.55+i*1.1,8.04+j*.55+i*1.1,y-.5,y+.48,-3.6+.2*((i+j)%3),4.9-.2*((i*2+j)%3),(0,1,3,2)[(i+j)%4],ch=.08)
solid(7.0,11.4,0,3.0,-3.8,5)
tong(k,-9.8,0,3.6);tong(k,-7.2,0,4.2);crate(k,-9.6,0,.3,2.7);solid(-11.2,-5.9,0,3.4,2.3,5.5);solid(-11,-8.2,0,2.7,-1.1,1.7)
SPOT['Station']=[0,3.9,-3.2,9,3,3];SPOT['NpcSpot']=[0,.1,2.2,0]
cannon(k,(-16.2,0,-4.6),-14,IRON,'Metal',1.05);solid(-18.2,-14.2,0,3.0,-7.8,-1.6)               # meriam pajangan di samping post
for x,y,z in((-.5,.42,0),(.4,.42,.1),(0,.42,.85),(0,1.1,.3)):k.lathe((-14.6+x,y-.42,1.2+z),[(0,0),(.3,.1),(.43,.42),(.3,.74),(0,.84)],8,IRON)
k.done();finish('Shipwright',[0,13,-96,180])

# =================== MYSTIC ===================
start();k=K('Mystic',6);R0=10.4
prism(k,octa(13.0,-1.2),1.7);prism(k,octa(11.9,.5),.5)            # dua undakan batu, lantai y 1
for i in range(4):
    for R,y0,y1 in((13.0,-1.2,.5),(11.9,.5,1.0)):colr('Clear',(0,(y0+y1)/2,0),(2*R*math.cos(math.pi/8),y1-y0,2*R*math.sin(math.pi/8)),i*45)
flat(k,octa(8.6,1.04),'Cloth',GOLD);flat(k,octa(8.2,1.07),'PCloth',PURPLE);flat(k,octa(5.2,1.10),'Cloth',GOLD);flat(k,octa(4.9,1.13),'Cloth',NAVY)
P=octa(R0,0)
for p in P:tiang(k,p.x,p.z,1,12,1.15)
for i in range(8):
    a,b=P[i],P[(i+1)%8];k.beam(a+V((0,12,0)),b+V((0,12,0)),1.1,1.0,5);d=(b-a).normalized()
    for p,s in((a,1),(b,-1)):k.beam(p+V((0,9.4,0)),p+d*s*2.4+V((0,11.7,0)),.6,.55,6)
E0=octa(12.9,11.6);E1=octa(8.2,14.6);E2=octa(3.6,20.4);E3=octa(.35,27.5)
skirt(k,E0,E1,3,TPUR);skirt(k,E1,E2,4,TPUR);skirt(k,E2,E3,4,TPUR)
for A,B in((E0,E1),(E1,E2),(E2,E3)):
    for a,b in zip(A,B):k.beam(a+V((0,.35,0)),b+V((0,.35,0)),.42,.5,GOLD,'Cloth',ch=0)
for i in range(8):
    a,b=E0[i],E0[(i+1)%8];k.beam(a+V((0,-.1,0)),b+V((0,-.1,0)),.9,.4,5)
    k.face('Wood',[V((a.x,11.7,a.z)),V((b.x,11.7,b.z)),V((0,11.7,0))],[k.uv('Wood',0,.1,6),k.uv('Wood',9,.1,6),k.uv('Wood',4.5,.9,6)],V((0,-1,0)))
    k.beam((0,11.5,0),octa(10,11.5)[i],.6,.5,5)
for i in range(4):colr('Roof',(0,12.05,0),(2*12.5*math.cos(math.pi/8),.3,2*12.5*math.sin(math.pi/8)),i*45)
k.lathe((0,27.2,0),[(0,0),(.75,.4),(.95,.95),(.6,1.5),(.16,1.8),(.16,2.6),(0,2.6)],10,BRASS)
for i in range(9):                                                 # bulan sabit di puncak
    t=math.radians(40+i*31);u=math.radians(40+(i+1)*31);f=lambda q:V((1.55*math.cos(q),31.0+1.55*math.sin(q),0));w_=.28+.5*math.sin((i+.5)/9*math.pi)
    k.beam(f(t),f(u),w_,.42,GOLD,'Cloth',w=(math.cos(t),math.sin(t),0),ch=0)
for i in range(8):   # tirai: sisi belakang penuh, sisi lain diikat di tiang, sisi depan terbuka
    a,b=P[i],P[(i+1)%8];m=(a+b)/2;d=(b-a).normalized();L=(b-a).length
    if m.z>6:
        q=.93;curtain(k,(a.x*q,a.z*q),(b.x*q,b.z*q),1.2,11.6,'PCloth',PURPLE,8);c=m*q;colr('Clear',(c.x,6,c.z),(L*q,10,.6),round(-math.degrees(math.atan2(d.z,d.x)),2))
        c=m*.89;k.box((c.x,10.6,c.z),d,YA,L*.86,1.3,.14,LILAC,'PCloth',ch=0);k.box((c.x,9.85,c.z),d,YA,L*.86,.25,.18,GOLD,'Cloth',ch=0)
    else:
        for p,s in((a,1),(b,-1)):
            if m.z<-9:continue
            c=p*.95+d*s*1.2;k.box((c.x,8.6,c.z),(0,-1,0),d,5.2,2.2,.4,PURPLE,'PCloth',ch=0,taper=.42);k.box((c.x,6,c.z),YA,d,.4,1.15,.56,GOLD,'Cloth',ch=0);k.box((c.x,4.3,c.z),(0,-1,0),d,3.2,.95,.36,PURPLE,'PCloth',ch=0,taper=1.35)
# meja bola kristal
k.lathe((0,1,-2.4),[(2.9,0),(2.6,.5),(2.35,2.9),(2.5,3.1),(0,3.1)],12,PURPLE,'PCloth')
k.lathe((0,4.08,-2.4),[(2.6,-.4),(2.6,.12),(0,.12)],12,GOLD,'Cloth');k.lathe((0,4.2,-2.4),[(1.0,0),(1.05,.25),(.6,.45),(.75,.75),(.6,.75),(0,.6)],10,BRASS)
SPOT['Crystal']=[0,5.95,-2.4,2.4];solid(-2.4,2.4,1,4.2,-4.8,0)
for x,z in((1.8,-1.9),(-1.8,-1.9)):lilin(k,x,4.2,z,.9)
for i in range(3):k.box((-.6+i*.6,4.24+.02*i,-4.1+.08*i),XA,ZA,.5,.8,.03,(LILAC,SKY,MAROON)[i],'PCloth',ch=0)
for s in(-1,1):   # rak buku
    m=mark(k);bx(k,-2.2,2.2,0,7.4,.5,.75,6)
    for e in(-2.2,2.2):bx(k,e-.2,e+.2,0,7.6,-.75,.75,5)
    for y in(.3,2.6,4.9,7.3):bx(k,-2.2,2.2,y-.15,y+.15,-.7,.7,3)
    q=random.Random(4+s)
    for y in(.45,2.75,5.05):
        x=-1.9
        while x<1.5:
            w_=q.uniform(.28,.5);h_=q.uniform(1.2,1.8)
            if q.random()<.82:g,b=q.choice([('PCloth',PURPLE),('PCloth',SKY),('PCloth',MAROON),('Cloth',NAVY),('Cloth',GOLD),('PCloth',LILAC)]);bx(k,x,x+w_,y,y+h_,-.4,.45,b,g)
            x+=w_+.04
    c=(s*5.7,1,5.7);move(k,m,RY(45*s),c);colr('Clear',(c[0],4.8,c[2]),(4.8,7.6,1.5),45*s)
    m=mark(k);bx(k,-.9,.9,0,1.6,-.9,.9,3,ch=.1);k.lathe((0,1.6,0),[(.55,0),(.7,.3),(.35,.6),(.0,.6)],10,BRASS);gem(k,(0,3.0,0),.8,'PCloth',LILAC if s>0 else SKY);move(k,m,RY(20*s),(s*8.0,1,-.6));solid(s*8-1,s*8+1,1,3.6,-1.6,.4)
for s in(-1,1):
    p=octa(R0,0)[5 if s<0 else 6];lamp(k,p.x*.62,9.3,p.z*.62,11.6,.9);p=octa(R0,0)[4 if s<0 else 7];lamp(k,p.x*1.14,9.2,p.z*1.14,11.6,.85,0)
sign(k,'MYSTIC',12.6,-13.2,10.6,w=1.15,h=1.8,gp=.6)
for x in(-4.4,4.4):k.beam((x,12.2,-9.8),(x,13.2,-13),.5,.5,5);k.beam((x,14.8,-9),(x,15.2,-13),.4,.4,5)
SPOT['Station']=[0,4.6,-2.6,7,4,6];SPOT['NpcSpot']=[0,1.15,3.0,0]
k.done();finish('Mystic',[-46,9,-20,180])

# =================== BLACK MARKET ===================
start();k=K('BlackMarket',7);XB,ZB0,ZB1=12.5,-8,8;G0=1.05
rk(k,-XB-1.6,XB+1.6,-1.2,.5,ZB0-1.6,ZB1+1.6,.2);rk(k,-XB-.9,XB+.9,.4,.8,ZB0-.9,ZB1+.9,.1)
boards(k,-XB-.7,XB+.7,ZB0-.7,ZB1+.7,G0,'x',1.7)
solid(-XB-1.6,XB+1.6,-1.2,.5,ZB0-1.6,ZB1+1.6);solid(-XB-.8,XB+.8,.5,G0,ZB0-.8,ZB1+.8)
for x in(-XB,XB):
    for z in(ZB0,ZB1):
        tiang(k,x,z,G0,12.6,1.5)
        for y in(4.2,9.0):bx(k,x-.82,x+.82,y,y+.35,z-.82,z+.82,GOLD,'Cloth')
for x in(-5.4,5.4):tiang(k,x,ZB0,G0,12.6,1.1);tiang(k,x,ZB1,G0,12.6,1.1)
for z in(ZB0,ZB1):bx(k,-XB-1,XB+1,12.0,13.2,z-.6,z+.6,5,ch=.1)
for x in(-XB,XB):bx(k,x-.6,x+.6,12.0,13.2,ZB0-1,ZB1+1,5,ch=.1)
for x,s in((-XB,1),(XB,-1),(-5.4,-1),(-5.4,1),(5.4,-1),(5.4,1)):k.beam((x,9.2,ZB0),(x+s*2.6,12.0,ZB0),.7,.6,6)
A0=rect(XB+2.8,ZB1+2.8,12.8);A1=rect(6.6,3.6,17.4);A3=rect(8.6,5.6,19.2);A4=rect(2.6,.35,24.0)
skirt(k,A0,A1,5,TGOLD);skirt(k,A3,A4,4,TGOLD)
for a,b in zip(A0+A3,A1+A4):k.beam(a+V((0,.35,0)),b+V((0,.35,0)),.55,.6,RED,'Cloth',ch=0)
k.beam((-2.9,24.4,0),(2.9,24.4,0),.8,.8,RED,'Cloth',ch=0)
for z in(-3.3,3.3):
    bx(k,-6.4,6.4,16.6,19.6,z-.2,z+.2,4,ch=0)
    for x in(-6.2,-2.1,2.1,6.2):bx(k,x-.3,x+.3,16.6,19.7,z-.35,z+.35,5)
for x in(-6.3,6.3):bx(k,x-.2,x+.2,16.6,19.6,-3.3,3.3,4,ch=0)
for P in(A0,A3):
    for i in range(4):k.beam(P[i]+V((0,-.05,0)),P[(i+1)%4]+V((0,-.05,0)),.9,.42,5)
for x0,z0,y in((15,10.5,12.95),(8.4,5.4,19.3)):
    for i in range(8):
        a,b=-z0+2*z0*i/8,-z0+2*z0*(i+1)/8;k.face('Wood',[V((-x0,y,a)),V((x0,y,a)),V((x0,y,b)),V((-x0,y,b))],[k.uv('Wood',0,.04,5+i%2),k.uv('Wood',2*x0,.04,5+i%2),k.uv('Wood',2*x0,.96,5+i%2),k.uv('Wood',0,.96,5+i%2)],V((0,-1,0)))
col('Roof',-14.8,14.8,13.2,13.5,-10.3,10.3);col('Roof',-8,8,19.5,19.8,-5,5)
for x in(-4.2,0,4.2,-8.4,8.4):bx(k,x-.35,x+.35,12.2,12.9,ZB0,ZB1,6)
for s in(-1,1):flag(k,s*(XB+1.7),13.0,ZB0-1.6,7.2,'Cloth',RED if s<0 else NAVY,3.6,s)
flag(k,0,24.6,0,5.2,'Cloth',GOLD,4.2,1)
G_,M_=('Cloth',GOLD),('PCloth',MAROON)
valance(k,-XB+.9,-6.0,12.0,ZB0-.75,1.5,[G_,M_],5);valance(k,6.0,XB-.9,12.0,ZB0-.75,1.5,[G_,M_],5);valance(k,-4.8,4.8,12.0,ZB0-.75,1.5,[G_,M_],7)
sign(k,'BLACK MARKET',13.6,ZB0-3.4,20,gold=True,w=1.05,h=1.8,gp=.52,edge=(GOLD,'Cloth'))
for x in(-8,8):k.beam((x,12.8,ZB0-.4),(x,15.2,ZB0-3.2),.5,.5,5)
for i in range(6):bx(k,-XB+.7,XB-.7,G0+.1+i*1.45,G0+.1+(i+1)*1.45,ZB1-.2,ZB1+.2,(5,4,5,6,5,4)[i],ch=.05)
bx(k,-XB+.5,XB-.5,9.8,10.3,ZB1-.5,ZB1+.5,5);solid(-XB,XB,G0,10.3,ZB1-.4,ZB1+.4)
for s in(-1,1):   # panji dinding
    x=s*8.6;bx(k,x-1.7,x+1.7,9.2,9.5,ZB1-.75,ZB1-.35,5);k.box((x,6.1,ZB1-.5),YA,XA,6,2.8,.12,MAROON,'PCloth',ch=0);k.box((x,3.4,ZB1-.53),YA,XA,.5,2.84,.14,GOLD,'Cloth',ch=0);gem(k,(x,6.6,ZB1-.6),.75,'Cloth',GOLD)
carpet(k,-3.2,3.2,ZB0-.6,-3.2,G0,'Cloth',RED);carpet(k,-XB+1.6,XB-1.6,-2.6,6.6,G0,'PCloth',MAROON)
bx(k,-4.6,4.6,G0,G0+2.9,-2.6,-2.3,5,ch=.04);bx(k,-4.6,4.6,G0,G0+2.9,-.5,-.2,5,ch=.04)   # konter tengah
for x in(-4.5,4.5):bx(k,x-.2,x+.2,G0,G0+2.9,-2.6,-.2,3)
for x in(-4.5,-1.5,1.5,4.5):bx(k,x-.28,x+.28,G0,G0+2.9,-2.85,-2.3,6)
for x in(-3,0,3):gem(k,(x,G0+1.4,-2.65),.5,'Cloth',GOLD)
bx(k,-5.1,5.1,G0+2.9,G0+3.3,-3.1,.1,1,ch=.12);k.box((0,G0+3.32,-1.5),XA,ZA,6.6,3.3,.06,RED,'Cloth',ch=0);k.box((0,G0+2.75,-3.14),XA,YA,6.6,1.1,.07,RED,'Cloth',ch=0);k.box((0,G0+2.2,-3.18),XA,YA,6.62,.24,.07,GOLD,'Cloth',ch=0)
solid(-5.1,5.1,G0,G0+3.3,-3.1,.1)
k.lathe((-2.4,G0+3.35,-1.5),[(.5,0),(.5,.12),(.1,.2),(.1,1.6),(0,1.6)],8,BRASS)      # timbangan kuningan
k.beam((-3.5,G0+4.9,-1.5),(-1.3,G0+4.9,-1.5),.12,.12,BRASS,'Metal')
for x in(-3.4,-1.4):k.beam((x,G0+4.9,-1.5),(x,G0+4.1,-1.5),.05,.05,BRASS,'Metal');k.lathe((x,G0+4.0,-1.5),[(0,0),(.5,.22),(0,.1)],8,BRASS)
coins(k,(2.2,G0+3.35,-1.4),.8,.5,9,8);lilin(k,4.3,G0+3.3,-1,.8)
for s in(-1,1):rk(k,s*8.6-3,s*8.6+3,G0-.2,G0+.7,-3.6,2.6,.12);solid(s*8.6-3,s*8.6+3,G0,G0+.7,-3.6,2.6)
chest(k,(8.6,G0+.7,-.2),0);solid(5.9,11.3,G0,G0+3.6,-2,1.6)                             # peti harta kiri, meriam emas kanan
cannon(k,(-8.6,G0+.7,-.4),22,GOLD,'Cloth',.95);solid(-10.8,-6.4,G0,G0+3.4,-3.2,2)
coins(k,(6.4,G0+.7,-2.6),.7,.5,12,8);crate(k,9.9,G0,5.4,2.9);crate(k,-10.2,G0,5.6,2.7);tong(k,-7.4,G0,5.7,3.2);solid(8.4,11.4,G0,G0+2.9,3.9,6.9);solid(-11.6,-6,G0,G0+3.2,4.2,7)
for x in(-8.4,0,8.4):lamp(k,x,9.6,-4.6,12.3,.95,1 if x else 0)
lamp(k,0,9.8,2.5,12.3,.9)
SPOT['Station']=[0,G0+3.8,-1.8,9,4,4];SPOT['NpcSpot']=[0,G0+.1,2.4,0]
k.done();finish('BlackMarket',[46,9,-20,180])

# =================== HALL OF FAME (dipasang 2x: barat & timur) ===================
start();k=K('HallOfFame',8)
rk(k,-23,23,-1.2,.6,-9,5,.2);rk(k,-21.6,21.6,.4,1.2,-1.4,4,.12);solid(-23,23,-1.2,.6,-9,5);solid(-21.6,21.6,.6,1.2,-1.4,4)
for x in(-20.6,-8.2,8.2,20.6):
    h=14.6 if abs(x)>10 else 18.6;tiang(k,x,1.6,1.2,h,1.7);rk(k,x-1.5,x+1.5,1.0,2.6,.1,3.1,.15);k.beam((x,1.4,4.2),(x,8,2.0),.9,.8,6)
for s in(-1,1):
    a,b=sorted((s*8.2,s*20.6));m=(a+b)/2
    for i in range(7):bx(k,a+.7,b-.7,3.0+i*1.55,3.0+(i+1)*1.55-.04,1.5,1.9,(3,1,0,4,2,0,3)[i],ch=.05)
    for y in(2.7,14.1):bx(k,a+.2,b-.2,y-.45,y+.45,1.0,2.3,5,ch=.1)
    bx(k,m-5.1,m+5.1,3.6,13.2,1.25,1.5,CREAM,'Cloth',ch=0)                # perkamen papan skor
    for y in(3.5,13.3):bx(k,m-5.4,m+5.4,y-.2,y+.2,1.0,1.5,GOLD,'Cloth',ch=0)
    for x in(m-5.3,m+5.3):bx(k,x-.2,x+.2,3.4,13.4,1.0,1.5,GOLD,'Cloth',ch=0)
    SPOT['Board'+('Left' if s>0 else 'Right')]=[m,8.4,1.18,10.2,9.6,.1]
    skirt(k,rect((b-a)/2+1.1,2.6,14.6,1.6,m),rect((b-a)/2+.6,.2,17.0,1.6,m),2,TNAVY)
    k.beam((a-.4,17.1,1.6),(b+.4,17.1,1.6),.8,.7,TNAVY,'PRoof',ch=.1);bx(k,a-.9,b+.9,14.3,14.8,-.8,4,5,ch=.08);solid(a,b,1.2,14.4,1,2.3)
    k.beam((m,14.3,1.6),(m,14.3,-2.2),.5,.5,5);lamp(k,m,13.0,-2.0,14.2,.7)
for i in range(8):bx(k,-7.4,7.4,1.4+i*1.9,1.4+(i+1)*1.9-.04,1.9,2.3,(4,5,6,5,4,6,5,4)[i],ch=0)   # relung tengah
curtain(k,(-7.3,1.55),(7.3,1.55),1.4,15.4,'PCloth',MAROON,16);bx(k,-7.4,7.4,14.4,15.6,.9,1.3,GOLD,'Cloth',ch=0);solid(-7.5,7.5,1.2,16,1.1,2.4)
bx(k,-8.9,8.9,15.9,17.3,.9,2.5,5,ch=.12)
sign(k,'HALL OF FAME',17.4,.6,17.4,gold=True,w=.95,h=1.7,gp=.45,H=3.0,edge=(GOLD,'Cloth'))
m=mark(k);sign(k,'HALL OF FAME',17.4,.6,17.4,gold=True,w=.95,h=1.7,gp=.45,H=3.0,edge=(GOLD,'Cloth'));move(k,m,RY(180),(0,0,3.2))   # sisi belakang: terlihat dari Crew Hall
for x,y0,b,g in((-14.4,5.2,NAVY,'Cloth'),(14.4,5.2,NAVY,'Cloth'),(-4.6,5.6,MAROON,'PCloth'),(0,4.4,NAVY,'Cloth'),(4.6,5.6,MAROON,'PCloth')):
    y1=13.0 if abs(x)>10 else 14.8;bx(k,x-1.9,x+1.9,y1,y1+.4,2.3,2.75,5);k.box((x,(y0+y1)/2,2.5),YA,XA,y1-y0,3.2,.14,b,g,ch=0);k.box((x,y0+.2,2.54),YA,XA,.5,3.24,.16,GOLD,'Cloth',ch=0);gem(k,(x,(y0+y1)/2+.3,2.6),.8,'Cloth',GOLD)
skirt(k,rect(10.4,3.2,21.0,1.6),rect(9.2,.2,24.2,1.6),3,TNAVY);k.beam((-9.6,24.3,1.6),(9.6,24.3,1.6),.9,.8,TNAVY,'PRoof',ch=.1);bx(k,-10.2,10.2,20.7,21.2,-1.4,4.6,5,ch=.08)
for x in(-7.6,7.6):bx(k,x-.5,x+.5,17,20.8,1,2,5)
wheel(k,(0,26.8,1.6),1.8);col('Roof',-9.6,9.6,21.2,21.5,-.8,4)
for t,x,h,w_ in(('1',0,3.6,4.6),('2',5.0,2.5,4.4),('3',-5.0,1.7,4.4)):
    rk(k,x-w_/2,x+w_/2,.4,.6+h,-5.6,-1.6,.16);bx(k,x-w_/2-.2,x+w_/2+.2,.6+h-.1,.6+h+.25,-5.8,-1.4,GOLD,'Cloth',ch=0)
    m=len(k.f['Cloth']);tulis(k,t,x,.6+h/2-.6,-5.72,.8,1.2,.3,.3);gold_text(k,m)
    solid(x-w_/2,x+w_/2,.6,.85+h,-5.6,-1.6);SPOT['PodiumSpot'+t]=[x,.85+h,-3.6,0]
k.done();finish('HallOfFame',[[-54,9,33,0],[54,9,33,0]])

json.dump(DATA,open(SCR+'/plaza_data.json','w'));export('LobbyPlaza')
if 'final' in sys.argv:sys.exit()
# ---------- pratinjau: tiap model berjajar ----------
def em(m,c,e):
    w=bpy.data.materials.new(m);w.use_nodes=True;b=w.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e;return w
LM,CM=em('l',(1,.6,.25),5),em('c',(.6,.35,1),1.2)
OFF={'HarbourPlatform':(0,0,0),'Shipwright':(0,9,-20),'Mystic':(80,0,0),'BlackMarket':(140,0,0),'HallOfFame':(210,0,0)}
def cube(c,s,m):bpy.ops.mesh.primitive_cube_add(size=1,location=(c[0],-c[2],c[1]));o=bpy.context.object;o.scale=(s[0],s[2],s[1]);o.data.materials.append(m)
for o in [o for o in bpy.data.objects if o.type=='MESH']:
    n=o.name.rsplit('_',1)[0];p=OFF[n];o.location=(p[0],-p[2],p[1])
    if n=='Shipwright':o.rotation_euler=(0,0,math.pi)
for n,d in DATA.items():
    p=OFF[n];s=-1 if n=='Shipwright' else 1
    for x,y,z,q,l in d['lamp']:
        c=(p[0]+s*x,p[1]+y,p[2]+s*z);cube(c,(.8*q,1.2*q,.8*q),LM)
        if l:
            L=bpy.data.lights.new('q','POINT');L.energy=900;L.color=(1,.72,.42);L.shadow_soft_size=.8;O=bpy.data.objects.new('q',L);O.location=(c[0],-c[2],c[1]-1.2);bpy.context.scene.collection.objects.link(O)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.45,location=(80,2.4,6.0));bpy.context.object.data.materials.append(CM)
cube((160,-.6,0),(230,1,90),MATS['Grass']);cube((0,-.6,30),(90,1,60),MATS['Rock'])
shots('p',[((16,20,24),(0,13,-18),24),((-24,30,-52),(0,14,-14),24),((68,13,-36),(80,12,0),26),((80,8,-19),(80,6,0),18),((126,14,-40),(140,11,0),26),((140,8,-17),(140,6,2),17),((196,14,-48),(210,12,0),26),((160,22,40),(140,10,0),28)],-200)
