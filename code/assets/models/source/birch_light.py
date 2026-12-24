# Set tanaman tema Birch Meadow, musim gugur (World_Art_Rules 4): 3 pohon + 3 tanaman bawah. Pangkal tiap model di (0,0,0).
# Jalankan: blender --background --python birch_meadow.py -- <folder keluar> <folder kerja: *.py + tex2/> [shot|views|check]
# Objek: <Nama>_BirchBark (kulit birch & oak satu atlas) / <Nama>_BirchLeaf. Alat umum dipinjam dari mist_forest.py.
import sys; AV=sys.argv[sys.argv.index('--')+1:]
SRC=open(f'{AV[1]}/mist_forest.py',encoding='utf8').read().replace('Mist','Birch')
exec(SRC.split('# ---------- 1.')[0])
px=lambda x0,y0,x1,y1:(x0/1024,x1/1024,y0/1024,y1/1024)   # petak atlas dari piksel -> (u0,u1,v atas,v bawah)
LEAF_={'Y':px(2,2,338,338),'O':px(343,2,679,338),'R':px(684,2,1020,338)};CORE={'Y':px(4,348,252,596),'O':px(260,348,508,596),'R':px(516,348,764,596)}
STEM,RING,DAISY,ASTER=px(772,348,892,468),px(900,348,1020,468),px(770,474,894,598),px(898,474,1022,598);SPRAY,HAY,LANCE=px(2,608,252,1020),px(292,612,606,1018),px(682,612,982,1018)
def wood(k,C,rad,n=8,oak=False,su=8,ridge=.05,cap=True,end=None):   # batang; satu putaran = satu periode kulit kayu
    C=[V(c) for c in C];rings=[];v=k.r.uniform(0,1);ph=k.r.uniform(0,6);side=None;u0=.5 if oak else 0
    for i,c in enumerate(C):
        d=(C[min(i+1,len(C)-1)]-C[max(i-1,0)]).normalized();side=(d.cross(UP if abs(d.y)<.95 else V((1,0,0))) if side is None else side-d*side.dot(d)).normalized();b=side.cross(d);v+=(c-C[i-1]).length/su if i else 0
        rings.append(([c+(side*math.cos(2*math.pi*q/n)+b*math.sin(2*math.pi*q/n))*rad[i]*(1+ridge*math.cos(3*2*math.pi*q/n+ph)) for q in range(n)],v))
    U=lambda q:u0+.012+.4766*q/n
    for i,((A,a),(B,c)) in enumerate(zip(rings,rings[1:])):
        for q in range(n):
            j=(q+1)%n;P=[A[q],A[j],B[j],B[q]];k.face('BirchBark',P,[(U(q),a),(U(q+1),a),(U(q+1),c),(U(q),c)],sum(P,V())/4-(C[i]+C[i+1])/2,True)
    if cap:
        e=rings[-1][0];c=C[-1];o=C[-1]-C[-2];w=rad[-1]
        if end:   # irisan kayu: titik tengah, cincin tahun
            for q in range(n):j=(q+1)%n;k.face('BirchLeaf',[e[q],e[j],c],[at(end,.5+.48*math.cos(2*math.pi*t/n),.5+.48*math.sin(2*math.pi*t/n)) for t in(q,q+1)]+[at(end,.5,.5)],o)
        else:k.face('BirchBark',e,[(u0+.2+.05*math.cos(2*math.pi*q/n),v+.02*math.sin(2*math.pi*q/n)) for q in range(n)],o)
def spline(P,m=3):   # Catmull-Rom: dahan melengkung, bukan patah
    P=[V(p) for p in P];Q=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]];R=[]
    for i in range(1,len(Q)-2):
        a,b,c,d=Q[i-1:i+3]
        for j in range(m):t=j/m;R.append((b*2+(c-a)*t+(a*2-b*5+c*4-d)*t*t+(b*3-a-c*3+d)*t**3)*.5)
    return R+[P[-1]]
def limb(k,P,w0,w1,n=6,oak=False,m=3,su=5):R=spline(P,m);wood(k,R,[w0+(w1-w0)*(i/(len(R)-1))**.8 for i in range(len(R))],n,oak,su,.04);return R
def fold(k,p,N_,s,R,yaw,lift):   # rumpun daun terlipat di diagonalnya (2 segitiga), dua sudutnya merunduk ke tajuk
    t=N_.cross(UP if abs(N_.y)<.9 else V((1,0,0))).normalized();b=N_.cross(t);x=t*math.cos(yaw)+b*math.sin(yaw);y=b*math.cos(yaw)-t*math.sin(yaw);h=s/2
    q=[(p+x*a*h+y*c*h-N_*lift*s*w,at(R,.5+a*.5,.5+c*.5)) for a,c,w in((-1,-1,.25),(1,-1,1),(1,1,.25),(-1,1,1))]
    for f in((0,1,2),(0,2,3)):k.face('BirchLeaf',[q[i][0] for i in f],[q[i][1] for i in f],N_)
def tuft(k,c,h,g='Y',n=26,s=1.8,spray=0,L=(1.8,2.6),low=-.85,core=.74,ax=UP,mix=('Y',0),sprig=4):   # gumpalan daun tak beraturan: inti kecil berdaun di sepanjang ax + rumpun daun yang melebar jauh melewatinya
    r=k.r;c=V(c);h=V(h);ax=V(ax).normalized();M=UP.rotation_difference(ax).to_matrix();m0=len(k.f['BirchLeaf']);blob(k,V(),h*core,CORE[g],7,r.uniform(0,3),1,((.35,-1),(.95,-.35),(.90,.35),(.30,1)),2.5,.16)
    k.f['BirchLeaf'][m0:]=[([c+M@p for p in P],uv,sm) for P,uv,sm in k.f['BirchLeaf'][m0:]];f=r.uniform(0,6.3)
    for i in range(n):
        y=1-(i+.5)/n*(1-low);a=f+i*2.39996+r.uniform(-.3,.3);q=math.sqrt(max(0,1-y*y));u=V((math.cos(a)*q,y,math.sin(a)*q));p=c+M@V((u.x*h.x,u.y*h.y,u.z*h.z))*r.uniform(.84,1.0)
        N_=((M@V((u.x/h.x,u.y/h.y,u.z/h.z))).normalized()+V((r.uniform(-.26,.26),r.uniform(-.12,.26),r.uniform(-.26,.26)))).normalized();fold(k,p,N_,s*r.uniform(.8,1.18),LEAF_[mix[0] if r.random()<mix[1] else g],r.uniform(0,6.3),r.uniform(.16,.28))
    for i in range(sprig):   # ranting yang mencuat ke luar: memecah garis luar supaya gumpalan tidak terbaca bola
        a=f+.9+i*2.39996;y=.75-1.25*(i+.5)/sprig;q=math.sqrt(1-y*y);u=(M@V((math.cos(a)*q*h.x,y*h.y,math.sin(a)*q*h.z))+V((0,.25,0)));l=s*r.uniform(.78,1.0);o=u.normalized();t=o.cross(UP);t=(t if t.length>.2 else pol(a+1.57)).normalized();b=t.cross(o);z=r.uniform(0,6.3);e=t*math.cos(z)+b*math.sin(z);d=e*.90+o*.44;N_=o*.90-e*.44;t=d.cross(N_);p=c+u*.90+d*l*.15;t=t.normalized()*l/2;d=d.normalized()*l/2;g_=LEAF_[mix[0] if r.random()<mix[1] else g];k.face('BirchLeaf',[p-t+d,p+t+d,p+t-d,p-t-d],[at(g_,0,0),at(g_,1,0),at(g_,1,1),at(g_,0,1)],N_)
    for i in range(spray):   # ranting menjuntai di bibir bawah (ciri birch)
        a=f+2*math.pi*(i+r.uniform(-.25,.25))/spray;o=pol(a);l=r.uniform(*L);p=c+V((o.x*h.x*.62,-h.y*.10,o.z*h.z*.62));t=V((-o.z,0,o.x));m=p-UP*l*.45+o*.30;e=p-UP*l+o*.16;w=l*.31;fl=r.random()<.5
        for A,B,v0,v1 in((p,m,0,.45),(m,e,.45,1)):k.face('BirchLeaf',[A-t*w,A+t*w,B+t*w,B-t*w],[at(SPRAY,fl,v0),at(SPRAY,1-fl,v0),at(SPRAY,1-fl,v1),at(SPRAY,fl,v1)],o)
def along(C,y):   # titik sumbu batang pada tinggi y
    for a,b in zip(C,C[1:]):
        if a.y<=y<=b.y:return a.lerp(b,(y-a.y)/(b.y-a.y))
    return C[-1]
def roots(k,n,q,w,oak,seed,h=1.0):
    for i in range(n):a=2*math.pi*i/n+seed+k.r.uniform(-.2,.2);wood(k,[pol(a,q*.10,h),pol(a,q*.45,h*.42),pol(a+.1,q*.80,-.02),pol(a+.12,q,-.6)],(w,w*.85,w*.6,w*.35),6,oak,6,cap=False)
CROWN={}   # tajuk satu pohon = beberapa elipsoid besar; arah cahaya mengikutinya supaya gumpalannya menyatu, bukan deretan bola
def plume(k,C,y0,y1,q0,n,mix,s,turn=0,n_=18,spray=4,w=.22,up=1.9):   # tajuk lonjong di sekeliling satu batang: dahan naik memutar, gumpalan condong searah dahannya
    r=k.r;top=C[-1]
    for i in range(n):
        t=(i+.35)/n;y=y0+(y1-y0)*t;f=(1,.78,1,.55)[i%4]*r.uniform(.9,1.08);q=q0*(math.sin(math.pi*min(1,.30+.68*t))**.8)*f;a=turn+i*2.39996;b=along(C,y-up*.75);e=along(C,y);e=V((e.x,y,e.z))+pol(a,q*.72);d=(e-b).normalized()
        if i%4!=3:limb(k,[b,b.lerp(e,.5)-UP*.22+pol(a,.12),e],max(.08,w*(1-.5*t)),.05,4,m=2)
        h=(q0/4.5)**.5*r.uniform(.84,1.22)*(1-.25*t);tuft(k,e,(1.35*h,1.75*h,1.35*h),'Y',n_,s*r.uniform(.88,1.12),spray if t<.6 and i%4!=3 else 0,(1.7,2.6),ax=d+UP*.6+pol(r.uniform(0,6.3),.3),mix=('O',mix*r.uniform(.5,1.5)),sprig=5)
    tuft(k,top-UP*.2,(1.15,2.0,1.15),'Y',18,s*.85,mix=('O',mix));c=along(C,(y0+y1)/2);CROWN.setdefault(k.n,[]).append((V((c.x,(y0+top.y)/2,c.z)),V((q0,(top.y-y0)/2+1.5,q0))))
# ---------- 1. birch ramping: batang putih, tajuk lonjong ringan ----------
def tall():
    k=K('BirchTall',4);C=spline([(0,-.9,0),(0,1.2,0),(.40,6,.10),(.10,12,.35),(.45,18,.15),(.30,23.6,.10)],2);wood(k,C,[.92,.80,.68,.60,.56,.50,.44,.36,.28,.20,.12],8,su=9);roots(k,4,1.7,.42,False,.4)
    plume(k,C,9.6,22.4,4.5,23,.06,1.95,.5);k.done()
# ---------- 2. birch berumpun: tiga batang membuka dari satu pangkal ----------
def clump():
    k=K('BirchClump',14)
    for j,(P,w,y0,q,n,g) in enumerate((([(.35,-.9,.1),(.75,1.2,.15),(2.3,6.5,.5),(4.1,12.2,.7),(5.2,18.0,.5)],.62,8.2,3.1,11,.22),([(-.35,-.9,-.1),(-.7,1.1,-.35),(-2.2,5.6,-1.4),(-4.1,10.2,-2.2),(-5.4,14.6,-2.3)],.54,6.8,2.8,9,.34),([(0,-.9,.35),(-.05,1.0,.85),(-.4,4.6,2.7),(-.5,8.2,4.6),(-.2,11.6,5.7)],.46,5.6,2.4,8,.46))):
        C=spline(P,2);wood(k,C,[w*(1-.80*(i/(len(C)-1))) for i in range(len(C))],8,su=8);plume(k,C,y0,C[-1].y-.8,q,n,g,1.75,j*1.7,16,3,.17,1.7)
    wood(k,[(0,-.9,.05),(0,.35,.08),(.02,1.0,.12)],(1.30,1.10,.55),9,su=7,ridge=.10);roots(k,4,2.0,.42,False,1.0,.8);k.done()
# ---------- 3. oak pendek lebar: batang tebal bercabang rendah, dahan bengkok hampir mendatar, tajuk jingga melebar & merunduk ----------
def oak():
    k=K('BirchOak',22);r=k.r;C=spline([(0,-.9,0),(0,.9,0),(.25,3.2,.1),(-.1,5.4,.1)],2);wood(k,C,[2.1,1.75,1.5,1.38,1.32,1.34,1.05],10,True,9,.08);roots(k,6,3.5,.72,True,.2,1.5)
    for i,(a,q,y,w) in enumerate(((.15,8.6,7.2,.68),(1.40,7.2,8.6,.60),(2.60,8.5,7.7,.64),(3.80,7.4,7.0,.60),(5.05,8.0,8.2,.64))):
        z=.30 if i%2 else -.30;R=limb(k,[(0,4.1,.1),pol(a+z,q*.36,6.0),pol(a-z*.35,q*.68,y-.3),pol(a,q,y)],w,.20,7,True,su=7);e=R[-1];o=pol(a)
        tuft(k,e+o*.1,(2.1,2.8,2.1),'O',26,2.1,ax=o*.9+UP*.5);g=R[5]+UP*1.0;tuft(k,g,(2.1,2.7,2.1),'O',26,2.15,ax=o+pol(a+1.5,.8)+UP*.3);b=R[5];f=pol(a+.62,q*.74,y+2.5);limb(k,[b,b.lerp(f,.5)+UP*.35,f],.32,.12,5,True,2);tuft(k,f,(2.3,2.5,2.3),'O',26,2.15,ax=f-b+UP*.3)
        f=pol(a+.05,q*.55,y+3.9);b=R[4];limb(k,[b,b.lerp(f,.5)-pol(a,.3),f],.32,.12,5,True,2);tuft(k,f,(2.5,2.4,2.5),'O',26,2.15)
    limb(k,[(-.05,5.0,.1),(.5,8.0,-.4),(.2,11.8,.2)],.80,.22,7,True,su=7)
    for c in((.5,13.7,.4),(2.6,13.0,-1.7),(-2.7,13.2,1.0)):e=V(c);b=V((.45,9.3,-.25));limb(k,[b,b.lerp(e,.5)+UP*.3,e],.30,.12,5,True,2);tuft(k,e,(2.5,2.3,2.5),'O',26,2.15)
    CROWN[k.n]=[(V((0,8.2,0)),V((9.6,6.6,9.6)))];k.done()
# ---------- 4. rumput padang keemasan ----------
def blades(k,n,h,R,w,q0,bend,S=3,c0=V((0,0,0)),seed=0,low=.35,var=(.82,1.12)):   # lembar helai yang tumbuh dari tengah dan merebah ke luar
    for i in range(n):
        a=seed+i*2.39996+k.r.uniform(-.2,.2);o=pol(a);t=pol(a+math.pi/2+k.r.uniform(-.75,.75));H=h*k.r.uniform(*var);q=q0*math.sqrt((i+.5)/n);B=bend*k.r.uniform(.7,1.2)*(.35+.65*q/q0);W_=w*k.r.uniform(.9,1.1);p=c0+o*q-UP*low;rows=[p+UP*(H+low)*(j/S)*(1-.10*B*(j/S)**2)+o*B*H*.5*(j/S)**2 for j in range(S+1)];fl=k.r.random()<.5
        for j in range(S):
            wa,wb=W_/2*(.42+1.2*j/S),W_/2*(.42+1.2*(j+1)/S);A,D_=rows[j],rows[j+1];k.face('BirchLeaf',[A-t*wa,A+t*wa,D_+t*wb,D_-t*wb],[at(R,fl,1-j/S),at(R,1-fl,1-j/S),at(R,1-fl,1-(j+1)/S),at(R,fl,1-(j+1)/S)],o)
def grass():
    k=K('BirchGrass',33);blades(k,13,3.6,HAY,2.1,.42,1.35,var=(.62,1.18));blades(k,7,2.5,HAY,1.7,.30,1.4,c0=V((1.7,0,.9)),seed=1,var=(.6,1.2));blades(k,6,2.0,HAY,1.5,.28,1.4,c0=V((-1.4,0,1.2)),seed=2.2,var=(.65,1.2));k.done()
# ---------- 5. rumpun bunga padang ----------
def flower():
    k=K('BirchFlower',41);r=k.r;blades(k,18,1.35,LANCE,1.35,1.05,1.3,2,low=.25)
    for i in range(21):
        a=i*2.39996+.3;q=1.6*math.sqrt((i+.5)/21);h=2.75-.75*q+r.uniform(-.35,.35);o=pol(a);b=o*q*.55-UP*.25;e=o*(q*1.12+.1)+UP*h;m=b.lerp(e,.55)-o*.10;d=(o*(.10+.28*q/1.5)+UP).normalized();s=r.uniform(.34,.46)
        for A,B,w0,w1 in((b,m,.055,.045),(m,e,.045,.035)):
            x=(B-A).cross(pol(a+1.2)).normalized();y=(B-A).cross(x).normalized()
            for j in range(3):P=[A+(x*math.cos(f)+y*math.sin(f))*w0 for f in(2.094*j,2.094*(j+1))]+[B+(x*math.cos(f)+y*math.sin(f))*w1 for f in(2.094*(j+1),2.094*j)];k.face('BirchLeaf',P,[at(STEM,.2,.9),at(STEM,.5,.9),at(STEM,.5,.1),at(STEM,.2,.1)],sum(P,V())/4-(A+B)/2)
        t=d.cross(V((1,0,0))).normalized();b_=d.cross(t);R=ASTER if i%5 in(1,3,4) else DAISY;E=[(e+(t*math.cos(f)+b_*math.sin(f))*s+d*s*.30,at(R,.5+.5*math.cos(f),.5+.5*math.sin(f))) for f in[math.pi/3*j for j in range(6)]]   # mahkota mencekung
        for j in range(6):A,B=E[j],E[(j+1)%6];k.face('BirchLeaf',[A[0],B[0],e],[A[1],B[1],at(R,.5,.5)],d)
    k.done()
# ---------- 6. semak merah-jingga berbatang banyak di sisi tunggul birch ----------
def shrub():
    k=K('BirchShrub',52);r=k.r;c0=V((1.1,0,-.1))
    for i in range(13):   # batang tegak menyebar; daunnya memanjang di sepanjang batang, bukan bola di ujung
        a=i*2.39996+.4;q=.35+1.75*math.sqrt(i/12);h=3.5-1.75*(i/12)+r.uniform(-.35,.35);b=c0+pol(a,.10+.012*i,-.4);e=c0+pol(a,q,h);m=b.lerp(e,.5)+pol(a,.12);limb(k,[b,m,b.lerp(e,.80)],.11,.03,4,True,2,3);tuft(k,b.lerp(e,.70),(.64,h*.36+.15,.64),'R',17,.95,ax=e-b,low=-.9,core=.70,mix=('O',.22),sprig=3)
    CROWN[k.n]=[(c0+UP*1.2,V((2.1,2.4,2.1)))]
    s=V((-3.3,0,.8));wood(k,[s+V((0,-.6,0)),s+V((0,.15,0)),s+V((.03,.7,0)),s+V((.10,1.45,.05))],(1.05,.88,.76,.74),10,su=6,ridge=.05,end=RING)
    for i in range(4):a=1.57*i+.6;wood(k,[s+pol(a,.45,.55),s+pol(a,1.0,.12),s+pol(a+.1,1.5,-.35)],(.30,.24,.13),6,su=6,cap=False)
    k.done()
tall();clump();oak();grass();flower();shrub()

_t0=tuft
def tuft(k,c,h,g='Y',n=26,s=1.8,spray=0,L=(1.8,2.6),low=-.85,core=.74,ax=UP,mix=('Y',0),sprig=4):   # versi ringan: lembar daun lebih sedikit tetapi lebih besar
    _t0(k,c,h,g,max(6,round(n*NF)),s*SF,max(0,round(spray*.6)),tuple(q*1.12 for q in L),low,core,ax,mix,max(1,round(sprig*.4)))
NF,SF=.46,1.40
_b0,_l0,_p0=blob,limb,plume
def blob(k,c,h,R,seg=16,yaw=0,pw=.42,prof=(),su=5.,wob=.05):_b0(k,c,h,R,5,yaw,1,((.48,-1),(1.02,-.1),(.42,1)),su,.12)   # inti: 2 lingkar, bukan 3
def limb(k,P,w0,w1,n=6,oak=False,m=3,su=5):return _l0(k,P,w0,w1,3 if n<=5 else 5,oak,1 if n<=5 else 2,su)
def plume(k,C,y0,y1,q0,n,mix,s,turn=0,n_=18,spray=4,w=.22,up=1.9):_p0(k,C,y0,y1,q0*1.02,max(5,round(n*.78)),mix,s*1.08,turn,round(n_*1.12),spray,w,up)
# ---------- 1. birch ramping: batang putih, tajuk lonjong ringan ----------
def tall_l():
    k=K('LightTall',4);C=spline([(0,-.9,0),(0,1.2,0),(.40,6,.10),(.10,12,.35),(.45,18,.15),(.30,23.6,.10)],2);wood(k,C,[.92,.80,.68,.60,.56,.50,.44,.36,.28,.20,.12],8,su=9);roots(k,4,1.7,.42,False,.4)
    plume(k,C,9.6,22.4,4.5,23,.06,1.95,.5);k.done()
# ---------- 2. birch berumpun: tiga batang membuka dari satu pangkal ----------
def clump_l():
    k=K('LightClump',14)
    for j,(P,w,y0,q,n,g) in enumerate((([(.35,-.9,.1),(.75,1.2,.15),(2.3,6.5,.5),(4.1,12.2,.7),(5.2,18.0,.5)],.62,8.2,3.1,11,.22),([(-.35,-.9,-.1),(-.7,1.1,-.35),(-2.2,5.6,-1.4),(-4.1,10.2,-2.2),(-5.4,14.6,-2.3)],.54,6.8,2.8,9,.34),([(0,-.9,.35),(-.05,1.0,.85),(-.4,4.6,2.7),(-.5,8.2,4.6),(-.2,11.6,5.7)],.46,5.6,2.4,8,.46))):
        C=spline(P,2);wood(k,C,[w*(1-.80*(i/(len(C)-1))) for i in range(len(C))],8,su=8);plume(k,C,y0,C[-1].y-.8,q,n,g,1.75,j*1.7,16,3,.17,1.7)
    wood(k,[(0,-.9,.05),(0,.35,.08),(.02,1.0,.12)],(1.30,1.10,.55),9,su=7,ridge=.10);roots(k,4,2.0,.42,False,1.0,.8);k.done()
# ---------- 3. oak pendek lebar: batang tebal bercabang rendah, dahan bengkok hampir mendatar, tajuk jingga melebar & merunduk ----------
def oak_l():
    k=K('LightOak',22);r=k.r;C=spline([(0,-.9,0),(0,.9,0),(.25,3.2,.1),(-.1,5.4,.1)],2);wood(k,C,[2.1,1.75,1.5,1.38,1.32,1.34,1.05],10,True,9,.08);roots(k,6,3.5,.72,True,.2,1.5)
    for i,(a,q,y,w) in enumerate(((.15,8.6,7.2,.68),(1.40,7.2,8.6,.60),(2.60,8.5,7.7,.64),(3.80,7.4,7.0,.60),(5.05,8.0,8.2,.64))):
        z=.30 if i%2 else -.30;R=limb(k,[(0,4.1,.1),pol(a+z,q*.36,6.0),pol(a-z*.35,q*.68,y-.3),pol(a,q,y)],w,.20,7,True,su=7);e=R[-1];o=pol(a)
        tuft(k,e+o*.1,(2.1,2.8,2.1),'O',26,2.1,ax=o*.9+UP*.5);g=R[5]+UP*1.0;tuft(k,g,(2.1,2.7,2.1),'O',26,2.15,ax=o+pol(a+1.5,.8)+UP*.3);b=R[5];f=pol(a+.62,q*.74,y+2.5);limb(k,[b,b.lerp(f,.5)+UP*.35,f],.32,.12,5,True,2);tuft(k,f,(2.3,2.5,2.3),'O',26,2.15,ax=f-b+UP*.3)
        f=pol(a+.05,q*.55,y+3.9);b=R[4];limb(k,[b,b.lerp(f,.5)-pol(a,.3),f],.32,.12,5,True,2);tuft(k,f,(2.5,2.4,2.5),'O',26,2.15)
    limb(k,[(-.05,5.0,.1),(.5,8.0,-.4),(.2,11.8,.2)],.80,.22,7,True,su=7)
    for c in((.5,13.7,.4),(2.6,13.0,-1.7),(-2.7,13.2,1.0)):e=V(c);b=V((.45,9.3,-.25));limb(k,[b,b.lerp(e,.5)+UP*.3,e],.30,.12,5,True,2);tuft(k,e,(2.5,2.3,2.5),'O',26,2.15)
    CROWN[k.n]=[(V((0,8.2,0)),V((9.6,6.6,9.6)))];k.done()
tall_l();clump_l();oak_l()
tuft=_t0;blob,limb,plume=_b0,_l0,_p0
exec(SRC[SRC.index('def shade('):SRC.index('for o in bpy.data.objects:\n')])   # arah cahaya tajuk
def crown(P):   # arah keluar tajuk, condong ke atas: terang antar-lembar seragam, sisi teduh tidak menghitam
    def f(p):
        c,h=min(P,key=lambda q:sum(((p[i]-q[0][i])/q[1][i])**2 for i in range(3)));d=V([(p[i]-c[i])/h[i] for i in range(3)]);d.y=d.y*.6+.40;return d.normalized()
    return f
for o in bpy.data.objects:
    n=o.name.split('_')[0]
    if not o.name.endswith('_BirchLeaf'):continue
    if n=='BirchGrass':shade(o,lambda p:(V((p.x,0,p.z)).normalized()+UP*.35).normalized())
    elif n=='BirchFlower':shade(o,lambda p:(V((p.x,0,p.z))*.10+UP).normalized() if p.y>1.75 else (V((p.x,0,p.z)).normalized()+UP*.35).normalized())
    else:g_=crown(CROWN[n]);shade(o,lambda p,g_=g_,n=n:UP if n=='BirchShrub' and (p.x+3.2)**2+(p.z-.85)**2<.85 and 1.2<p.y<1.75 else g_(p))
O={};[O.setdefault(o.name.split('_')[0],[]).append(o) for o in bpy.context.scene.objects if o.type=='MESH']
print('TRIS',{n:sum(len(o.data.polygons) for o in q) for n,q in O.items()});i_=info([o for q in O.values() for o in q]);print('UKURAN',{n:(q['size'],q['center']) for n,q in i_.items()})
if MODE in('shot','views'):
    exec('if 1:\n'+SRC[SRC.index("    def put("):SRC.index("    put('BirchGiant'")])
    for x,n in((-40,'Tall'),(0,'Clump'),(42,'Oak')):put('Birch'+n,x-9.5,0,.3);put('Light'+n,x+9.5,0,.3)
    CAM=[((0,14,-120),(1,12,0),30),((-40,11,-46),(-40,13,0),26),((0,9,-40),(0,11,0),27),((42,8,-42),(42,9,0),27),((0,12,-260),(1,12,0),30)];A_='light_'
    bpy.context.scene.cycles.transparent_max_bounces=64   # lembar alpha bertumpuk banyak; bawaan 8 menghasilkan bercak hitam palsu
    shots(A_,CAM,res=(1100,620),sun=(.75,-.35,3.3));sys.exit()
exec(compile(open(f'{AV[1]}/zfight.py',encoding='utf8').read(),'zfight.py','exec'),globals())
if MODE=='check':
    for n,q in O.items():print(n);zcheck(q,stop=False)
    sys.exit()
for n,q in O.items():print(n);zcheck(q)   # berhenti sebelum ekspor bila ada permukaan bertumpuk
for n,q in O.items():   # satu kit; belum dipasang di game
    for o in q:o.data.name=o.name

