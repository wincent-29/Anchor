# Bentuk khas Shipbreaker Yard: kapal besar terbelah dua, bengkel, pos jaga, derek, tumpukan kayu. Dijalankan oleh island_model.py.
# Kapal memakai bentuk yang sama dengan denahnya (shipbreaker_hull.py), jadi mesh rata dengan kolisi. Tekstur kayu & besi milik kapal pemain.
import shipbreaker_hull as SH
CELL=(62,53)                                    # wilayah mesh 3 x 3 (pulau besar)
MATS['Hull']=mat('ShipWood',0);MATS['Hull'].name='Hull';MATS['Metal']=mat('ShipTrim',0);MATS['Metal'].name='Metal'
MATS['Canvas']=mat('Cloth',0);MATS['Canvas'].name='Canvas'
THEMES[ID]=dict(THEMES['T1_MossyHollow'],tint=dict(THEMES['T1_MossyHollow']['tint'],Canvas=(.80,.78,.70),Hull=(.60,.58,.55),Wood=(.72,.72,.68)))
HIDDEN_EXTRA|={'Hull','HullWall','HullRib','Hold','Mast','Post','ShedRoof','Palisade','Armory','Crane','CraneArm','LogPile','CampLog'}
_kuv=K.uv;K.uv=lambda s,g,u,v,band:_kuv(s,'Wood' if g=='Hull' else g,u,v,band)   # ShipWood sepola DockWood: 8 papan mendatar
OLD,PLANK,WET_=(5,6),(0,1,2),7                  # pita ShipWood: 0-2 cokelat, 3-4 terang, 5-6 gelap
RED,BLUE,CREAM,OCHRE=0,1,2,3
def cuv(band,u,f):return (u/9,1-(band+.06+.88*f)/4)
def tube(k,C,rad,n=8,g='Bark',su=5,band=OCHRE,cap=True,wob=0):   # batang / tali menyusuri titik C
    rings=[];v=0;ph=k.r.uniform(0,6)
    for i,c in enumerate(C):
        d=(C[min(i+1,len(C)-1)]-C[max(i-1,0)]).normalized();a=d.cross(V((0,1,0)));a=a.normalized() if a.length>.05 else V((1,0,0));b=a.cross(d);v+=(c-C[i-1]).length if i else 0
        rings.append(([c+(a*math.cos(2*math.pi*q/n)+b*math.sin(2*math.pi*q/n))*rad[i]*(1+wob*math.cos(6*math.pi*q/n+ph+i*.3)) for q in range(n)],v,c))
    for (A,a,ca),(B,b,cb) in zip(rings,rings[1:]):
        for q in range(n):
            j=(q+1)%n;F=[A[q],A[j],B[j],B[q]];w=(A[q]-A[j]).length
            U=[cuv(band,a,.1),cuv(band,a,.9),cuv(band,b,.9),cuv(band,b,.1)] if g=='Canvas' else [(q*w/su,a/su),((q+1)*w/su,a/su),((q+1)*w/su,b/su),(q*w/su,b/su)]
            k.face(g,F,U,sum(F,V())/4-(ca+cb)/2,True)
    if cap:
        for (R_,_,c),d in((rings[0],C[0]-C[1]),(rings[-1],C[-1]-C[-2])):k.face('Canvas',R_,[cuv(CREAM if g!='Canvas' else band,.9*math.cos(q),.5+.4*math.sin(2*math.pi*q/n)) for q in range(n)],d)
def rope(k,p,q,sag=.6,r=.13):tube(k,[p.lerp(q,i/6)-V((0,sag*4*(i/6)*(1-i/6),0)) for i in range(7)],[r]*7,5,'Canvas',cap=False,band=CREAM)
# ---------- kapal ----------
def P(t,s,y):x,z=SH.xz(t,s);return V((x,y,z))
ALONG=(P(1,0,0)-P(0,0,0)).normalized();SIDE=(P(0,1,0)-P(0,0,0)).normalized();UP=V((0,1,0))
def breadth(t,y):   # sama dengan kolisi setinggi pemain; di atasnya haluan melebar, badan tengah merapat
    h=SH.half(t);f=min(max((y-9)/22,0),1)
    if t>153:return .45   # ujung papan masuk ke linggi haluan
    if t>SH.CUT:u=(t-SH.CUT)/(SH.TIP-SH.CUT);return h*(1-.05*f*(1-u))+3.4*f*u**1.5*min(1,(1-u)*9)
    return h*(1-.07*f)
def hullp(t,s,y,out=.12):   # titik kulit lambung; haluan condong ke depan makin ke atas
    u=max((t-SH.CUT)/(SH.TIP-SH.CUT),0);return P(t+u**3*max(y-6,0)*.2,s*(breadth(t,y)+out),y)
def ends(q,j,y,r):   # ujung papan yang sudah dibongkar, menganga ke galangan; makin tinggi makin banyak yang hilang
    e=70.9+r.uniform(-1.2,.8)+max(y-15,0)*.55+(r.uniform(2,8) if j%4==3 else 0);return q*e
def strakes(k,q):   # papan lambung bertumpuk (lapstrake) dari ujung bongkaran sampai haluan / buritan
    r=k.r;T=[70.9,76,83,90,97]+([103,109,115,121,127,133,138,143,147,150.5,152.4,153.2] if q>0 else [103,109,114.8,122,130,137]);n=17 if q>0 else 21
    for s in(-1,1):
        for j in range(n):
            y0=-.98+j*2.03;y1=y0+2.03;L=[abs(ends(q,j,y0,r))]+[t for t in T if t>abs(ends(q,j,y0,random.Random(j)))+1]
            L=sorted(set([L[0]]+[t for t in L[1:] if t>L[0]+.8]))
            def top(t):return SH.rail(q*t)
            band=r.choice(PLANK) if j not in(8,11) else 5;g='Wood' if j<2 or j==2 and s>0 else 'Hull';band=WET_ if g=='Wood' else band;u0=r.uniform(0,16)
            for a,b in zip(L,L[1:]):
                if q<0 and a<114.8 and y0>SH.rail(-a)-.4:continue
                ya,yb=min(y1,top(a)),min(y1,top(b))
                if min(ya,yb)<=y0+.15:continue
                e0,e1=((.32 if j in(8,11) and t<150 else 0) for t in(a,b));A=[hullp(q*a,s,y0,.3+e0),hullp(q*b,s,y0,.3+e1),hullp(q*b,s,yb,.12+e1),hullp(q*a,s,ya,.12+e0)]
                U=[k.uv('Hull',u0+a,.05,band),k.uv('Hull',u0+b,.05,band),k.uv('Hull',u0+b,.95,band),k.uv('Hull',u0+a,.95,band)];o=SIDE*s
                k.face(g,A,U,o)
                k.face('Hull',[hullp(q*a,s,y0,.3+e0),hullp(q*b,s,y0,.3+e1),hullp(q*b,s,y0,0),hullp(q*a,s,y0,0)],[k.uv('Hull',a,.0,5),k.uv('Hull',b,.0,5),k.uv('Hull',b,.1,5),k.uv('Hull',a,.1,5)],-UP)
                if a<97:   # di palka papannya berupa lembar tebal yang punya sisi dalam
                    I_=[hullp(q*a,s,y0,-1.0),hullp(q*b,s,y0,-1.0),hullp(q*b,s,yb,-1.0),hullp(q*a,s,ya,-1.0)];k.face('Hull',I_,[k.uv('Hull',u0+a,.05,6),k.uv('Hull',u0+b,.05,6),k.uv('Hull',u0+b,.95,6),k.uv('Hull',u0+a,.95,6)],-o)
                    k.face('Hull',[A[3],A[2],I_[2],I_[3]],[k.uv('Hull',a,.1,5),k.uv('Hull',b,.1,5),k.uv('Hull',b,.4,5),k.uv('Hull',a,.4,5)],UP)
                    if a==L[0]:k.face('Hull',[A[0],I_[0],I_[3],A[3]],[k.uv('Hull',0,.1,3),k.uv('Hull',1,.1,3),k.uv('Hull',1,.9,3),k.uv('Hull',0,.9,3)],-ALONG*q)
    for s in(-1,1):   # rusuk di dalam palka & rusuk telanjang di galangan
        for t in(73.5,80,86.5,93):
            Q=[hullp(q*t,s,y,-1.9) for y in(3,10,17,SH.rail(q*t)-.6-(3 if t<76 else 0))]
            for i,(a,b) in enumerate(zip(Q,Q[1:])):k.beam(a,b+(b-a).normalized()*.25,1.2+.24*(i%2),1.7+.24*(i%2),5,'Hull',w=ALONG)
        for t,h in((65.3,28.8),(53.5,22.2)):
            Q=[P(q*t,s*x,y) for x,y in((16.2,2),(16.75,8),(17.0,h*.55),(16.4,h*.8),(15.6,h))]
            for i,(a,b) in enumerate(zip(Q,Q[1:])):k.beam(a,b+(b-a).normalized()*.4,2.8-.23*i,2.7-.23*i,r.choice(OLD),'Hull',w=ALONG,ch=.3)
            for y in(3.2,7.4):k.beam(P(q*t-1.5,s*16.7,y+2),P(q*t+1.5,s*16.7,y+2),3.1,.5,IRON,'Metal',w=SIDE)   # klem besi
def caprail(k,q):   # papan penutup pagar & wale
    E=[84,90,97,103,109,115,121,127,133,138,143,147,150.5,152.3] if q>0 else [84,90,97,106,114.7]
    def line(E,f):
        for s in(-1,1):
            for i,(a,b) in enumerate(zip(E,E[1:])):p,c=hullp(q*a,s,f(a),-.5),hullp(q*b,s,f(b),-.5);d=(c-p).normalized();k.beam(p-d*.1,c+d*.1,2.2+.24*(i%2),.62+.24*(i%2),6,'Hull',w=SIDE,ch=.12)
    line(E,lambda a:SH.rail(q*a)+.28)
    if q<0:line([114.8,122,130,137.4],lambda a:41.1)
def deck(k,q,E,y,inner):   # papan geladak melintang sejauh E
    n=round((E[1]-E[0])/2.6);w=(E[1]-E[0])/n
    for i in range(n):
        t=E[0]+w*(i+.5);h=breadth(q*t,y(t))-inner;d=1 if i%5 else .985
        if h>1:k.box(P(q*t,0,y(t)-.2),SIDE,ALONG,2*h*d,w-.06,.5,k.r.choice((0,1,2,2)),'Hull',ch=.07,plank=True)
def bulkhead(k,q,t,y0,y1,w,door,face):   # sekat papan tegak, menghadap `face` (arah t)
    n=round(2*w/2.3);d=2*w/n;o=ALONG*face
    for i in range(n):
        s=-w+d*(i+.5)
        if abs(s)<2.6 and door:lo=y0+9.4
        else:lo=y0
        k.box(P(t,s,(lo+y1)/2)+o*(.12+.06*(i%2)),UP,SIDE,y1-lo,d-.07,.5,k.r.choice((0,1,2,5)),'Hull',ch=.07)
    k.box(P(t,0,(y0+y1)/2)-o*.42,SIDE,UP,2*w-.4,y1-y0-.3,.3,6,'Hull',ch=.02)   # alas gelap: celah papan tidak tembus ke langit
    for y in(y0+(y1-y0)*.52,y1-.9):k.box(P(t,0,y)+o*.45,SIDE,UP,2*w-.6,1.0,.74,6,'Hull',ch=.12)
    if door:
        k.box(P(t,0,y0+4.7)+o*.02,UP,SIDE,9.4,5.0,.3,6,'Hull',ch=.02)
        for s in(-1,1):k.box(P(t,s*2.9,y0+4.9)+o*.6,UP,SIDE,9.8,.7,.8,5,'Hull',ch=.1)
        for y in(2.4,7.2):k.box(P(t,0,y0+y)+o*.3,SIDE,UP,4.6,.5,.2,IRON,'Metal',ch=.03)
def hold(k,q):   # lantai palka, balok geladak tengah yang tersisa, tangga patah
    b=next(b for b in BL if b['Name']=='Hold' and (V(b['Position']).dot(ALONG)>0)==(q>0));y=b['Position'][1]+b['Size'][1]+.02;r=k.r
    for i in range(14):
        s=-15.7+31.4*(i+.5)/14;a=52.3+r.uniform(-.4,1.6);k.box(P(q*(a+97.3)/2,s,y-.25),ALONG,SIDE,97.3-a,31.4/14-.07,.5,r.choice((0,1,2,5)),'Hull',ch=.08,plank=True)
    for s in(-1,1):k.box(P(q*74.9,s*15.35,y-2.9),ALONG,UP,43.8,4.7,1.1,6,'Hull',ch=.15)
    k.box(P(q*53.4,0,y-3.05),SIDE,UP,31.2,4.7,1.1,6,'Hull',ch=.15)
    for t in(76.5,83,89.5,95.6):   # balok geladak tengah, jauh di atas kepala
        k.box(P(q*t,0,16.4),SIDE,UP,32.4,1.3,1.1,6,'Hull',ch=.15)
    for i in range(11):   # papan geladak tengah yang belum dibongkar
        s=-14.6+29.2*(i+.5)/11;a=97-r.uniform(4,19) if abs(s)>4 else 97-r.uniform(2.5,5);k.box(P(q*(a+96.7)/2,s,17.25),ALONG,SIDE,96.7-a,2.55,.42,r.choice((0,1,2)),'Hull',ch=.07)
    for s,d in((-9,3.2),(3.5,2.4),(11,4)):rope(k,P(q*83,s,15.8),P(q*83,s+.2,15.8-d*1.6),0,.08)
def mast(k,b,yard):
    o=V(b['Position']);y0=22;y1=b['Position'][1]+b['Size'][1];tube(k,[V((o.x,y0+(y1-y0)*i/6,o.z)) for i in range(7)],[1.75,1.68,1.58,1.46,1.32,1.16,.95],10,'Bark',5,wob=.03)
    for y in(y0+7,y0+17,y0+27):
        for e in range(3):tube(k,[V((o.x,y+e*.34,o.z)),V((o.x,y+e*.34+.28,o.z))],[1.93-.016*(y-y0)]*2,10,'Canvas')
    if yard:   # tiang haluan: andang miring dengan layar tergulung & sobek, tempat pengintai
        y=56;d=(SIDE*.97+UP*.16).normalized();c=V((o.x,y,o.z))+ALONG*1.9;tube(k,[c-d*17,c-d*8,c,c+d*9,c+d*14],[.42,.66,.8,.66,.5],8,'Bark')
        S=[c+d*(-14+26*i/12)-UP*(1.15+.28*math.sin(i*2.1)) for i in range(13)];tube(k,S,[.5]+[1.02+.2*math.sin(i*1.7) for i in range(11)]+[.4],8,'Canvas',band=CREAM)
        for i in(2,5,8,10):tube(k,[S[i]+(c-c)-d*.16,S[i]+d*.16],[1.36,1.36],8,'Canvas')
        pts=[[S[1+i]-UP*(1.0+j*(2.6+1.0*math.sin(i*2.4+1)))+ALONG*(.5*math.sin(j*1.3+i)) for j in range(4)] for i in range(5)]   # sobekan kain yang menjuntai
        for i in range(4):
            for j in range(3):
                F=[pts[i][j],pts[i+1][j],pts[i+1][j+1],pts[i][j+1]]
                for e in(-1,1):k.face('Canvas',[p+ALONG*e*.07 for p in F],[cuv(CREAM,i*2,.1+j*.28),cuv(CREAM,i*2+2,.1+j*.28),cuv(CREAM,i*2+2,.38+j*.28),cuv(CREAM,i*2,.38+j*.28)],ALONG*e,True)
        t=V((o.x,63,o.z));k.lathe((t.x,t.y,t.z),[(0,0),(1.6,0),(2.7,.5),(2.7,.95),(2.4,.95),(2.4,.7),(0,.7)],10,5,'Hull',False)
        for a in range(10):e=V((math.cos(a*.628),0,math.sin(a*.628)))*2.57;k.beam(t+e+UP*.97,t+e+UP*2.98,.5,.32,5,'Hull')
        k.lathe((t.x,t.y+3.0,t.z),[(2.24,0),(2.9,0),(2.9,.4),(2.24,.4),(2.24,0)],10,6,'Hull',False)
        for s in(-1,1):   # tali tiang ke pagar
            for t_ in(110,116,128):rope(k,V((o.x,62.5,o.z)),hullp(t_,s,SH.rail(t_)+.5,-.5),.5,.15)
        rope(k,V((o.x,66,o.z)),P(158,0,38.5),1.5,.16)
    else:   # tiang buritan patah
        top=V((o.x,y1-.6,o.z))
        for i in range(7):a=i*.9;e=V((math.cos(a),0,math.sin(a)))*.55;k.beam(top+e-UP*.8,top+e*1.25+UP*(1.2+1.6*abs(math.sin(i*2.3))),.42,.42,3,'Hull',taper=.25)
        for s in(-1,1):rope(k,V((o.x,y1-3,o.z)),hullp(-101,s,SH.rail(-101)+.4,-.5),.8,.15)
def ports(k,q):   # tutup lubang meriam, beberapa terbuka
    for s in(-1,1):
        for i,t in enumerate((102,110,118,126) if q>0 else (102,109)):
            y=19.6;c=hullp(q*t,s,y,.3);d=(hullp(q*(t+1),s,y,.3)-hullp(q*(t-1),s,y,.3)).normalized();n=d.cross(UP).normalized();n=n if n.dot(SIDE*s)>0 else -n
            k.box(c+n*.1,d,UP,3.7,3.5,.5,6,'Hull',ch=.1);k.box(c+n*.42,d,UP,2.7,2.5,.12,0,'Metal',ch=.02)
            if (i+(s>0))%3:k.box(c+n*.62,d,UP,2.9,2.7,.34,1,'Hull',ch=.08)
            else:
                h=(n*.8+UP*.6).normalized();k.box(c+UP*1.55+h*1.35,d,h,2.9,2.7,.34,1,'Hull',ch=.08)
def bow(k):   # linggi haluan, cucur patah, rantai jangkar
    Q=[P(153.6+max(y-6,0)*.2,0,y) for y in(-1,6,14,22,30,36.2)]
    for i,(a,b) in enumerate(zip(Q,Q[1:])):k.beam(a,b+(b-a).normalized()*.3,2.9-.23*i,3.8-.23*i,6,'Hull',w=SIDE,ch=.3)
    a,b=P(141,0,33.5),P(166,0,41.5);tube(k,[a,a.lerp(b,.5),b],[1.35,1.15,.9],9,'Bark')
    d=(b-a).normalized()
    for i in range(5):e=SIDE*math.cos(i*1.3)*.5+UP*math.sin(i*1.3)*.5;k.beam(b+e-d*.6,b+e*1.2+d*(.9+.5*(i%3)),.4,.4,3,'Hull',taper=.25)
    for e in range(4):tube(k,[P(151.5+e*.4,0,36.85+e*.13),P(151.8+e*.4,0,36.95+e*.13)],[1.42,1.42],9,'Canvas')
    for s in(-1,1):
        c=hullp(141,s,23,.3);k.box(c,ALONG,UP,2.0,2.0,.5,5,'Hull',ch=.12)
        for i in range(7):p=c+SIDE*s*(.55+.02*i)-UP*(1.2+i*1.05);k.box(p,UP,SIDE if i%2 else ALONG,1.35,.8,.26,IRON,'Metal',ch=.1)
def stern(k):   # papan buritan berjendela, anjungan
    t=-137.05;w=SH.half(-137);o=-ALONG
    for j in range(19):
        y=-.8+2.18*(j+.5)
        if j<18.9:k.box(P(t,0,y)+o*(.2+.05*(j%2)),SIDE,UP,2*(breadth(t,y)-.1),2.12,.5,k.r.choice(PLANK) if j not in(6,11) else 5,'Hull',ch=.08)
    for i in range(5):
        s=-10.4+5.2*i;y=29.4;k.box(P(t,s,y)+o*.62,UP,SIDE,6.6,4.0,.6,6,'Hull',ch=.12)
        k.box(P(t,s,y)+o*.98,UP,SIDE,5.3,2.9,.2,BLUE,'Canvas',ch=.02) if i!=3 else k.box(P(t,s,y)+o*.98,UP,SIDE,5.3,2.9,.2,IRON,'Metal',ch=.02)
        k.box(P(t,s,y)+o*1.12,UP,SIDE,5.4,.3,.2,OCHRE,'Canvas',ch=.03);k.box(P(t,s,y+.5)+o*1.24,SIDE,UP,3.0,.3,.2,OCHRE,'Canvas',ch=.03)
    for y in(24.6,34.4,40.3):k.box(P(t,0,y)+o*.75,SIDE,UP,2*breadth(t,y)+.9,1.1,1.2,6,'Hull',ch=.2)
    for s in(-1,1):k.beam(P(t,s*(w+.1),-1)+o*.35,P(t,s*(breadth(t,41)+.1),42)+o*.35,1.5,1.5,6,'Hull',w=SIDE,ch=.2)
    k.box(P(t,0,9.5)+o*1.5,UP,ALONG,20,2.4,1.1,5,'Hull',ch=.2)   # daun kemudi
    for y in(3,9,15):k.box(P(t,0,y)+o*1.6,ALONG,UP,2.7,.6,1.4,IRON,'Metal',ch=.05)
    for s in(-1,1):
        for i in range(3):   # jendela samping anjungan
            q=-119-6*i;c=hullp(q,s,34.2,.3);k.box(c,ALONG,UP,3.6,3.8,.5,6,'Hull',ch=.1);k.box(c+SIDE*s*.36,ALONG,UP,2.6,2.8,.12,BLUE,'Canvas',ch=.02);k.box(c+SIDE*s*.62,UP,ALONG,2.9,.28,.14,OCHRE,'Canvas',ch=.03)
def brackets(k,q):   # perancah pembongkar yang menempel di lambung, di atas kepala
    for s,a,b,y in(((1,100,124,14.5),(-1,104,120,15.5)) if q>0 else ((-1,99,122,15),(1,102,116,14.2))):
        n=round((b-a)/2.9);T=[a+(b-a)*i/n for i in range(n+1)]
        for t0,t1 in zip(T,T[1:]):
            for e in(1.3,2.75):p,c=hullp(q*t0,s,y,e),hullp(q*t1,s,y,e);k.beam(p,c,1.35,.35,k.r.choice((3,4,1)),'Wood',w=SIDE)
        for t in T[::3]+[T[-1]]:
            p=hullp(q*t,s,y-.35,0);c=hullp(q*t,s,y-.35,3.7);k.beam(p,c,.5,.5,5,'Wood');k.beam(hullp(q*t,s,y-3.8,0),c-(c-p)*.12,.42,.28,5,'Wood')
            c=hullp(q*t,s,y,3.4);k.beam(c-UP*.4,c+UP*3.4,.28,.28,5,'Wood')
        for t0,t1 in zip(T,T[1:]):k.beam(hullp(q*t0,s,y+3.1,3.4),hullp(q*t1,s,y+3.1,3.4),.3,.16,4,'Wood')
def keel(k):   # bekas lunas: balok ganjal rata tanah yang menyambung dua potongan kapal melewati monolith
    for i,t in enumerate(list(range(14,52,5))+[-x for x in range(14,52,5)]):
        if i%7==4:continue
        k.box(P(t+k.r.uniform(-.5,.5),k.r.uniform(-.4,.4),4.93),Matrix.Rotation(k.r.uniform(-.12,.12),3,'Y')@SIDE,ALONG,7.6+k.r.uniform(-1,1),1.7,.62,k.r.choice((5,6)),'Hull',ch=.12)
def ships():
    for q,n in((1,'Bow'),(-1,'Stern')):
        k=ks(n+'Hull');strakes(k,q);k=ks(n+'Works');hold(k,q);caprail(k,q);ports(k,q);brackets(k,q);bulkhead(k,q,q*97,5.1,SH.rail(q*97)-.3,17.2,True,-q)
    k=ks('BowWorks');deck(k,1,(97,150),lambda t:SH.rail(t)-2.75,1.2);bow(k)
    k=ks('SternWorks');deck(k,-1,(97,114.8),lambda t:SH.rail(-t)-2.75,1.2);deck(k,-1,(114.8,137),lambda t:38.2,1.2);bulkhead(k,-1,-114.7,26.6,40.4,17,True,1);stern(k)
    for i,b in enumerate(b for b in BL if b['Name']=='Mast'):mast(ks('Rig'),b,i==0)
    keel(ks('Keel'))
# ---------- bangunan & barang ----------
def local(b):R=rot(b.get('Yaw'));o=V(b['Position']);return lambda x,y,z:R@V((x,y,z))+V((o.x,o.y,o.z))
def workshop():
    k=ks('Workshop');q=[b for b in BL if b['Name']=='ShedRoof'];o=(V(q[0]['Position'])+V(q[1]['Position']))/2;R=rot(q[0]['Yaw']);W=lambda x,y,z:R@V((x,y,z))+V((o.x,0,o.z));hx,hz=q[0]['Size'][0]/2,q[0]['Size'][2];ye,yr=o.y,o.y+q[0]['Size'][1];X,Y_,Z_=R@V((1,0,0)),UP,R@V((0,0,1));r=k.r
    for x in(-18,18):
        for z in(-12,12):
            k.beam(W(x,2.6,z),W(x,ye+1.2,z),2.0,2.0,5,'Wood',w=X,ch=.2);k.box(W(x,3.75,z),UP,X,1.0,2.7,2.7,5,'Wood',ch=.25)
            for d in(-1,1):
                if abs(x+d*4)<19:k.beam(W(x+d*.6,ye-4.2,z),W(x+d*4.4,ye-.1,z),.8,.8,6,'Wood')
            k.beam(W(x,ye-4.2,z-.6*(1 if z>0 else -1)),W(x,ye-.1,z-4.4*(1 if z>0 else -1)),.8,.8,6,'Wood')
    for z in(-12,12):k.beam(W(-20.4,ye+.1,z),W(20.4,ye+.1,z),1.2,1.4,5,'Wood')
    for x in(-18,-6,6,18):
        k.beam(W(x,ye+.3,-13.4),W(x,ye+.3,13.4),1.1,1.3,6,'Wood');k.beam(W(x,ye+.6,0),W(x,yr-.5,0),1.0,1.0,6,'Wood')
        for s in(-1,1):k.beam(W(x,ye-.6,s*hz),W(x,yr-.5,0),.8,.9,5,'Wood')
    s_=(yr-ye)/hz
    for s in(-1,1):   # atap papan dua lapis, tepinya tidak rata, beberapa papan hilang
        n=20;w=2*hx/n
        for i in range(n):
            x=-hx+w*(i+.5)
            for a,b in((-.35,.56),(.5,1.1)):
                if (i*7+s*3+int(a*10))%23==5:continue
                y=lambda t:yr-(yr-ye)*t+(.42 if a<0 else .12)
                a_=max(a,0.0);b_=b+r.uniform(-.03,.03);k.beam(W(x,y(a_),s*hz*a_),W(x,y(b_),s*hz*b_),w-.07,.36,r.choice((0,1,2,4,7)),'Wood',w=X,ch=.06)
    k.beam(W(-hx-.5,yr+.62,0),W(hx+.5,yr+.62,0),1.5,.5,6,'Wood',w=Z_)
    for x,z in((-13,-12),(-9.5,-12),(11,12),(14,12)):   # gulungan tali, gergaji, dan katrol di balok atas
        for e in range(3):
            c=W(x,ye-1.8,z);Q=[c+X*(1.0+.1*e)*math.cos(t*.785)+UP*(1.0+.1*e)*math.sin(t*.785)*1.25+Z_*(.25*e-1.0) for t in range(9)];tube(k,Q,[.16]*9,5,'Canvas',cap=False)
    for x in(-1.5,2.5):k.box(W(x,ye-2.3,-12.8),X,UP,3.4,.9,.12,IRON,'Metal',ch=.02);k.box(W(x-2.0,ye-2.3,-12.8),X,UP,.9,1.3,.4,4,'Wood',ch=.1)
    y=next(b for b in BL if b.get('Label')=="Shipwright's Workshop");y=y['Position'][1]+y['Size'][1]
    for i in range(16):k.box(W(-12.6+1.68*i,y+.0,0),Z_,X,15.6+r.uniform(-1.4,1.4),1.6,.42,r.choice((0,1,2,5)),'Wood',ch=.07,plank=True)   # lantai kerja
def palisade(k,b):   # pancang runcing; lebar & tinggi mengikuti balok
    W=local(b);w,h,d=b['Size'];ax=0 if w>d else 2;L=max(w,d);n=max(round(L/1.75),1);k=ks('Post')
    for i in range(n):
        u=-L/2+L*(i+.5)/n;p=W(u if ax==0 else 0,0,u if ax==2 else 0);t=h+k.r.uniform(-.2,.7);r=L/n*.54
        tube(k,[p,p+UP*t*.5,p+UP*t],[r*1.04,r,r*.97],7,'Bark',5,cap=False,wob=.05);R_=[p+UP*t+V((math.cos(a*.8976),0,math.sin(a*.8976)))*r*.97 for a in range(7)]
        for a in range(7):k.face('Bark',[R_[a],R_[(a+1)%7],p+UP*(t+1.7)],[(.1,.1),(.3,.1),(.2,.4)],R_[a]-p-UP*t+UP*.5)
    for y in(3.4,7.6):
        for e in(-1,1):
            f=(lambda u:(u,y,e*(L/n*.6))) if ax==0 else (lambda u:(e*(L/n*.6),y,u));k.beam(W(*f(-L/2+.1)),W(*f(L/2-.1)),.7,.4,5,'Wood')
def armory(k,b):   # gudang senjata: jeruji besi di dua sisi yang menghadap ke dalam pos, tool terlihat di baliknya
    k=ks('Armory');W=local(b);w,h,d=b['Size'];h-=.0;x,z=w/2,d/2;g=.5;R=rot(b.get('Yaw'));X,Z_=R@V((1,0,0)),R@V((0,0,1))
    for i in range(6):   # dinding balok kayu
        y0=g+(h-g)*i/6;y=y0+(h-g)/12;T=(h-g)/6-.05
        for q in(-1,1):
            for c,a,o,L in((W(0,y,q*(z-.45)),X,Z_*q,w),(W(q*(x-.45),y,0),Z_,X*q,d)):
                if q>0 and 1<=i<=4:   # bukaan
                    for e in(-1,1):k.box(c+a*e*(L/2-(1.15 if a is X else 2.05)),a,UP,3.1,T-(0 if a is X else .24),.9,k.r.choice((5,6)),'Wood',ch=.16)
                else:k.box(c,a,UP,L+(.8 if a is X else -.9),T-(0 if a is X else .24),.9,k.r.choice((5,6,2)),'Wood',ch=.16)
    lo,hi=g+(h-g)/6,g+(h-g)*5/6
    for a,o,L in((X,Z_,w),(Z_,X,d)):
        c=W(0,0,0)+o*((z if a is X else x)-.45);k.box(c+UP*(lo+hi)/2-o*2.0,a,UP,L-2,hi-lo+(.8 if a is X else 1.1),.3,6,'Wood',ch=.03)   # dinding dalam gelap
        for i in range(7):e=(i-3)*(L-6.2)/7.4;k.beam(c+a*e+UP*(lo-.1),c+a*e+UP*(hi+.1),.3,.3,IRON,'Metal',w=a)
        k.box(c+UP*(lo+hi)/2,a,UP,L-6.1,.4,.58,IRON,'Metal',ch=.05)
        for i,e in enumerate((-2.6,-.9,.9,2.6)):   # pedang & tombak yang digantung
            p=c-o*1.6+a*e;k.beam(p+UP*(lo+1.4),p+UP*(hi-1.6),.42,.14,1,'Metal',w=a);k.box(p+UP*(lo+1.9),a,UP,1.5,.26,.42,OCHRE,'Canvas',ch=.04);k.beam(p+UP*(lo+.6),p+UP*(lo+1.8),.3,.3,5,'Wood')
    for i in range(9):k.box(W(-x-1+(w+2)*(i+.5)/9,h+.55+.12*(i%2),0),Z_,X,d+2.4,(w+2)/9-.06,.45,k.r.choice((0,1,2,7)),'Wood',ch=.08)
    k.box(W(0,h+.1,0),X,Z_,w+.6,d+.4,.5,6,'Wood',ch=.1)
CR=[]
def crane(k,b):
    a=next(q for q in BL if q['Name']=='CraneArm' and math.hypot(q['Position'][0]-b['Position'][0],q['Position'][2]-b['Position'][2])<12);k=ks(f'Crane{len(CR)}');CR.append(1);W=local(b);h=b['Size'][1];w=b['Size'][0];A=local(a);y=a['Size'][1]/2;p=W(0,0,0)
    far=max((A(0,y,s*12) for s in(-1,1)),key=lambda q:(q.x-p.x)**2+(q.z-p.z)**2);back=A(0,y,0)*2-far;d=(far-back).normalized();X=d.cross(UP)
    base=5.0;k.beam(V((p.x,2,p.z)),p+UP*(h+.4),3.3,3.3,5,'Wood',w=d,ch=.35)
    for i,yy in enumerate((base+1.2,base+9,base+19)):k.box(V((p.x,yy,p.z)),UP,d,.9,3.65,3.65,IRON,'Metal',ch=.1)
    k.beam(back,far,2.0,2.1,6,'Wood',ch=.25);o=V((p.x,far.y,p.z))
    k.beam(o-UP*9+d*1.4,o+d*9.5-UP*.8,1.3,1.3,5,'Wood');k.beam(o-UP*5+d*-1.4,o-d*3.4-UP*.8,1.1,1.1,5,'Wood')
    k.lathe(tuple(far-d*1.6-UP*2.0),[(0,-.4),(.9,-.4),(.9,.4),(0,.4)],10,IRON);hook=far-d*1.6
    rope(k,hook-UP*1.2,hook-UP*12,0,.16);rope(k,far-d*1.6-UP*1.2,o-UP*15+d*1.75,1.4,.14)
    c=hook-UP*14.5   # potongan lambung yang sedang diangkat, jauh di atas kepala
    for s in(-1,1):rope(k,hook-UP*12,c+X*s*3.6+UP*1.2,0,.14)
    for i in range(3):k.box(c+UP*(i-1)*1.9+d*.12*i,X,UP,9.6-1.6*i+k.r.uniform(-.8,.8),1.8,.5,k.r.choice(PLANK),'Hull',ch=.1)
    for s in(-1,1):k.beam(c+X*s*2.8-UP*3-d*.5,c+X*s*2.8+UP*2.9-d*.5,.9,.8,6,'Hull',w=X)
def logpile(k,b):
    W=local(b);w,h,d=b['Size'];g=.55;R=rot(b.get('Yaw'));ax=0 if w>d else 2;L,D=max(w,d),min(w,d);r=k.r;pt=lambda u,y,v:W(u,y,v) if ax==0 else W(v,y,u);U=R@(V((1,0,0)) if ax==0 else V((0,0,1)));S=R@(V((0,0,1)) if ax==0 else V((1,0,0)));k=ks('Piles'+area(V(b['Position'])))
    if b['Tone']=='Trunk':   # gelondong: baris berselang, ditahan pasak
        n=max(round(D/2.35),2);R_=D/n/2;rows=4;st=(h-g-2*R_)/(rows-1)
        for j in range(rows):
            m=n-(j%2)
            for i in range(m):
                v=(i-(m-1)/2)*2*R_;e=r.uniform(-.35,.35);tube(k,[pt(-L/2+.2+e,g+R_+st*j,v),pt(e,g+R_+st*j+r.uniform(-.05,.05),v),pt(L/2-.2+e,g+R_+st*j,v)],[R_*r.uniform(.98,1.05),R_,R_*r.uniform(.9,1.0)],8,'Bark',6)
        for u in(-L*.32,L*.32):
            for s in(-1,1):k.beam(pt(u,-.6,s*(D/2+.05)),pt(u,h-1.0,s*(D/2+.05)),.7,.6,5,'Wood')
    else:   # barang bongkaran: papan lambung bertumpuk silang di atas peti
        y=g
        for i,t in enumerate((2.9,1.0,2.4,.9,1.0)):
            t=min(t,h-y)
            if t<.3:break
            if t>2:
                n=max(round(L/4.2),2);q=max(round(D/4.2),1)
                for a in range(n):
                    for c in range(q):s_=min(L/n,D/q);k.box(pt((a-(n-1)/2)*L/n,y+t/2,(c-(q-1)/2)*D/q),U,S,L/n-.36,D/q-.36,t-.04,r.choice((0,1,2)),'Wood',ch=.14);k.box(pt((a-(n-1)/2)*L/n,y+t/2,(c-(q-1)/2)*D/q),U,S,L/n-.1,D/q-.1,.5,5,'Wood',ch=.06)
            else:
                m=max(round((D if i%2 else L)/2.2),2)
                for a in range(m):
                    if i%2:k.box(pt(r.uniform(-.3,.3),y+t/2,(a-(m-1)/2)*D/m),U,S,L+r.uniform(-.4,.5),D/m-.08,t-.06,r.choice(PLANK),'Hull',ch=.12)
                    else:k.box(pt((a-(m-1)/2)*L/m,y+t/2,r.uniform(-.3,.3)),S,U,D+r.uniform(-.4,.5),L/m-.08,t-.06,r.choice(PLANK),'Hull',ch=.12)
            y+=t
def camplog(k,b):   # gelondong rebah yang puncaknya setinggi balok kolisinya
    o=V(b['Position']);w,h,d=b['Size'];R=rot(b.get('Yaw'));L=max(w,d);ax=R@(V((1,0,0)) if w>d else V((0,0,1)));y=o.y+h-.98
    tube(k,[V((o.x,y+.05*math.sin(i*2),o.z))+ax*(-L/2+L*i/5) for i in range(6)],[1.02,.95,.92,.94,.92,.98],9,'Bark',6,wob=.05)
def ramp(k,b):   # tanjakan lebar ke laut di Slipway = peluncur kapal dari kayu; lainnya undakan batu biasa
    if b['Size'][0]<28:return stairs(k,b)
    W=local(b);w,h,l=b['Size'];n=round(w/2.5);k=ks('Slip');X=rot(b.get('Yaw'))@V((1,0,0))
    for i in range(n):
        x=-w/2+w*(i+.5)/n;e=k.r.uniform(0,.8);k.beam(W(x,-e*h/l+.0,-l/2-e),W(x,h+.02,l/2+.5),w/n-.08,.6,k.r.choice((0,1,2,5)),'Wood',w=X,ch=.08)
    for x in(-w*.24,w*.24):k.beam(W(x,-.7+.42,-l/2-2),W(x,h+.36,l/2+.6),1.7,.7,6,'Wood',w=X,ch=.12)
def scraps():   # serpihan papan tipis di tanah (<= 0,3 stud, tanpa kolisi): di mulut palka, sekitar tumpukan kayu, bengkel, dan peluncur
    r=random.Random(5);T=[(b,rot(b.get('Yaw')).transposed()) for b in BL if b['Name'] in('Terrace','Pad') or b.get('Shape')=='Ramp'];busy=[b for b in BL if b['Name'] in('Hull','HullWall','HullRib','Hold','Post','Palisade','Armory','Crane','LogPile','CampLog','Peak','TreeTrunk')]
    pts=[(v['Position'][0],v['Position'][2]) for g in('Enemy','Tool','Container','Mark','Guard','Places') for v in PLAN[g].values()]
    def lay(x,z):   # tinggi lantai bila seluruh papan ada di satu permukaan datar
        hit=[]
        for dx,dz in((0,0),(3,0),(-3,0),(0,3),(0,-3)):
            top=0
            for b,M in T:
                q=M@V((x+dx-b['Position'][0],0,z+dz-b['Position'][2]))
                if abs(q.x)<b['Size'][0]/2 and abs(q.z)<b['Size'][2]/2:top=max(top,b['Position'][1]+b['Size'][1]) if not b.get('Shape') else 99
            hit.append(top)
        return hit[0] if max(hit)==min(hit)<50 else None
    S=[(*SH.xz(q*t,s_),9,9) for q in(1,-1) for t,s_ in((52,0),(46,18),(46,-18))]+[(b['Position'][0],b['Position'][2],11,7) for b in BL if b['Name']=='LogPile']+[(92,104,24,9),(126,13,20,8),(-22,110,20,6)]
    seen=[]
    for x,z,q,n in S:
        for _ in range(n):
            a,d=r.uniform(0,6.28),q*math.sqrt(r.uniform(.2,1));px,pz=x+math.cos(a)*d,z+math.sin(a)*d;y=lay(px,pz)
            u=V((px,0,pz))
            if abs(u.dot(SIDE))<7.5 and abs(u.dot(ALONG))<53:continue   # jalur bekas lunas
            if y is None or any(math.dist((px,pz),c)<4 for c in pts) or any(math.dist((px,pz),c)<4.6 for c in seen):continue
            if any(abs(e.x)<b['Size'][0]/2+3.2 and abs(e.z)<b['Size'][2]/2+3.2 for b in busy for e in(rot(b.get('Yaw')).transposed()@V((px-b['Position'][0],0,pz-b['Position'][2])),)):continue
            seen.append((px,pz));k=ks('Scraps'+area(V((px,0,pz))));b_=r.uniform(0,3.14);A_=V((math.cos(b_),0,math.sin(b_)));k.box(V((px,y+.06,pz)),A_,A_.cross(UP),r.uniform(2.2,5.4),r.uniform(.7,1.3),.4,r.choice((0,1,2,5)),r.choice(('Hull','Wood')),ch=.06,plank=True)
none=lambda k,b:None
for n_ in('Hull','HullWall','HullRib','Hold','Mast','Post','ShedRoof','CraneArm'):SPECIAL[n_]=none
SPECIAL.update(Palisade=palisade,Armory=armory,Crane=crane,LogPile=logpile,CampLog=camplog,Ramp=ramp)
FINISH+=[ships,workshop,scraps]
VIEWS=[((-28,17,-34),(48,20,-42),20),((20,14,20),(-70,18,58),20),((150,34,-70),(80,20,-70),22),((-40,28,130),(-90,18,70),22),((40,16,64),(95,12,104),22),((-4,18,136),(-34,8,108),22),((30,60,60),(0,5,0),20),((190,24,50),(130,4,10),24),((52,12,-46),(82,12,-66),16),((-150,30,40),(-95,18,78),22),((120,60,-20),(95,30,-80),24),((-45,10,-95),(-110,6,-78),20),((158,26,-128),(112,18,-92),22)]
_shots=shots
def shots(name,cams,**kw):   # CAMS = nomor sudut; nama berkas memakai nomor pertama supaya dua proses tidak bertabrakan
    pick=os.environ.get('CAMS')
    if name.endswith('_arah'):cams=[cams[int(i)] for i in pick or '01234567'];name+=(pick or 'x')+'_'
    elif not name.endswith('_rock'):cams=[VIEWS[int(i,16)] for i in pick or '01234567'];name+=(pick or 'x')+'_'
    _shots(name,cams,**kw)
