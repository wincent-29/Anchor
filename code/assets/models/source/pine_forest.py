# Set tanaman tema Pine Forest (World_Art_Rules 4): 3 pohon + 3 tanaman bawah. Pangkal tiap model di (0,0,0).
# Jalankan: blender --background --python pine_forest.py -- <folder keluar> <folder kerja: *.py + tex2/> [shot|check|side <Nama>]
# Objek: <Nama>_PineBark / <Nama>_PineLeaf. Alat (batang, massa daun) dipinjam dari mist_forest.py; atlasnya lain (pine_forest_tex.py).
import sys; AV=sys.argv[sys.argv.index('--')+1:]
SRC=open(f'{AV[1]}/mist_forest.py',encoding='utf8').read().replace('Mist','Pine')
exec(SRC.split('# ---------- 1.')[0])
BA,BB,GRASS,SPRIG=(.01,.49,.01,.498),(.51,.99,.01,.498),(.004,.246,.505,.998),(.254,.496,.504,.744)      # (u0,u1,v atas,v bawah)
SOLID,BLEAF,MOSS,CUT,TWIG,RED=(.505,.745,.505,.745),(.755,.995,.505,.745),(.255,.495,.755,.995),(.505,.745,.755,.995),(.76,.87,.76,.99),(.885,.99,.76,.99)
LIT={}   # pusat lapisan tajuk: arah cahaya mengikuti lapisannya
def bough(k,P,w,lat=None,fold=.30,R=BA,out=UP,back=0):   # satu dahan jarum: dua belah terlipat di rantingnya (bukan papan datar), mengikuti titik P
    P=[V(p) for p in P];d=(P[-1]-P[0]).normalized();lat=(d.cross(UP) if lat is None else lat-d*lat.dot(d)).normalized();n=lat.cross(d);S_=1 if n.dot(out)>0 else -1;n=n*S_;L=[0]
    for a,b in zip(P,P[1:]):L.append(L[-1]+(b-a).length)
    for i in range(len(P)-1):
        t0,t1=1-L[i]/L[-1],1-L[i+1]/L[-1]
        m=lat.cross((P[i+1]-P[i]).normalized())*S_   # sisi depan sama di sepanjang dahan
        for sg in(-1,1):o=lat*sg*w/2-n*fold*w/2;k.face('PineLeaf',[P[i],P[i+1],P[i+1]+o,P[i]+o],[at(R,.5,t0),at(R,.5,t1),at(R,.5+.5*sg,t1),at(R,.5+.5*sg,t0)],m)
        if back:   # lembar kedua menghadap sebaliknya, supaya terangnya sama dari kedua sisi
            for sg in(-1,1):o=lat*sg*w/2-n*fold*w/2-n*back;b=-n*back;k.face('PineLeaf',[P[i]+b,P[i+1]+b,P[i+1]+o,P[i]+o],[at(R,.5,t0),at(R,.5,t1),at(R,.5+.5*sg,t1),at(R,.5+.5*sg,t0)],-m)
def tier(k,c,rad,h,drop,n=6,yaw=0,tip=.0,w=.62,sweep=V(),limb=.0,under=True,mix=.4,vary=.14,valley=True,root=None,reach=1.12,tuft=0,core=.74):
    # satu lingkar dahan: inti padat berlekuk (cuping = dahan), dibungkus dahan jarum di atas, di sela, dan di bawah
    r=k.r;c=V(c);LIT.setdefault(k.n,[]).append(c);rf=rad if callable(rad) else lambda a:rad
    A=[yaw+2*math.pi*(i+r.uniform(-.16,.16))/n for i in range(n)];Q=[rf(a)*r.uniform(1-vary,1+vary) for a in A];D_=[drop*r.uniform(.7,1.35) for _ in A]
    def pt(a,R,q,y):return c+pol(a,R*q)+sweep*(R*q*q)*.5+UP*y
    J=[]
    for i in range(n):
        j=(i+1)%n;b=A[j]+(2*math.pi if j==0 else 0);J+=[(A[i],Q[i],1.0,D_[i]),((A[i]+b)/2,min(Q[i],Q[j]),.60,min(D_[i],D_[j])*.5)]
    rows=[[pt(a,R*(1 if m==1 else .8),.14,h) for a,R,m,d in J],[pt(a,R,.50*m**.6,h*.42-d*.22) for a,R,m,d in J],[pt(a,R,core*m,-d*.62*core/.74) for a,R,m,d in J],[pt(a,R,.42*m,-d*.42-.30) for a,R,m,d in J],[pt(a,R,.05,-.25) for a,R,m,d in J]]
    N_=len(J)
    def tile(P):l=min(1,max((P[1]-P[0]).length,(P[-1]-P[0]).length)/4.5);s,t=r.uniform(0,1-l),r.uniform(0,1-l);return [at(SOLID,s+l*x,t+l*y) for x,y in((0,1),(1,1),(1,0),(0,0))][:len(P)]
    for q,(X,Y) in enumerate(zip(rows,rows[1:])):
        for i in range(N_):
            j=(i+1)%N_;F=[X[i],X[j],Y[j],Y[i]];m=sum(F,V())/4;o=(m-c);o.y=0;o=o.normalized()+UP*(.9 if q<2 else -1.2);k.face('PineLeaf',F,tile(F),o if q!=2 else V((o.x*.3,-1,o.z*.3)),True)
    m=sum(rows[0],V())/N_+UP*.15
    for i in range(N_):F=[rows[0][i],rows[0][(i+1)%N_],m];k.face('PineLeaf',F,tile(F),UP,True)
    for i,(a,R,d) in enumerate(zip(A,Q,D_)):
        t=pol(a+math.pi/2)+UP*r.uniform(-.22,.22);W_=R*w*r.uniform(.92,1.12);RG=BB if r.random()<mix else BA;L=reach*r.uniform(.94,1.08);e=r.uniform(-.05,.12)
        bough(k,[pt(a,R,.10,h+.22),pt(a,R,.55,h*.40-d*.24+.34+e),pt(a,R,L,-d*.92+.18+tip+e)],W_,t,.26,RG)
        if under:bough(k,[pt(a+.08,R,.12,-.72),pt(a+.08,R,.90,-d*.75+.05+tip*.6)],W_*.80,t,-.16,BA,-UP)
        if valley:
            b=(a+A[(i+1)%n]+(2*math.pi if i==n-1 else 0))/2;s=rf(b)*r.uniform(.78,.96);bough(k,[pt(b,s,.12,h+.46),pt(b,s,.55,h*.45-d*.10+.40),pt(b,s,.98,-d*.55+.05+tip*.7)],s*w*.95,pol(b+math.pi/2)+UP*r.uniform(-.3,.3),.24,BB if r.random()<mix else BA)
        if tuft:   # berkas jarum tegak di ujung dahan: ciri pinus, bukan cemara
            q=pt(a,R,.50,h*.38-d*.25+.20)
            for m,e in((-.80,.42),(.05,.72),(.85,.34)):
                g=R*tuft*r.uniform(.85,1.12);o=pol(a+m+r.uniform(-.15,.15))+sweep*.35;q_=q+o*.12;bough(k,[q_,q_+(o*math.cos(e+.18)+UP*math.sin(e+.18))*g*.55,q_+(o*math.cos(e)+UP*math.sin(e))*g],g*.98,pol(a+m+math.pi/2)+UP*r.uniform(-.25,.25),.30,BB if m<.5 else BA,o)
        if limb:   # ranting kayu di bawah tiap dahan, berpangkal di batang
            z=V(root) if root else c-UP*(h*.4+.9);tube(k,[z,z.lerp(pt(a,R,.45,-d*.42-.36),.6)-UP*.12,pt(a,R,.60,-d*.55-.22)],(limb,limb*.8,limb*.45),5,cap=False)
def crown(k,c,L,n=4,w=.5,lean=.34):   # pucuk: beberapa dahan jarum tegak membuka
    LIT.setdefault(k.n,[]).append(V(c)-UP*.6)
    bough(k,[V(c),V(c)+UP*L*1.25],L*w*1.1,V((1,0,0)),.35,BA,V((0,0,1)));bough(k,[V(c)+UP*.05,V(c)+UP*L*1.2],L*w*1.1,V((0,0,1)),.35,BA,V((1,0,0)))
    for i in range(n):a=2*math.pi*i/n+.6;p=V(c)+pol(a,.12);bough(k,[p,p+pol(a,L*lean*.55)+UP*L*.45,p+pol(a,L*lean*1.5)+UP*L*.86],L*w,pol(a+math.pi/2),.3,BA,pol(a)+UP*.4)
def roots(k,n,q,w,seed=0,y=1.1):
    for i in range(n):a=2*math.pi*i/n+seed+k.r.uniform(-.25,.25);R=q*k.r.uniform(.8,1.2);tube(k,[pol(a,w*.6,y),pol(a,R*.48,y*.42),pol(a+.12,R*.8,.02),pol(a+.2,R,-.7)],(w,w*.8,w*.55,w*.35),6,cap=False)
def stub(k,p,a,L,w,up=.25,bend=.2):   # dahan mati yang patah: tipis, berbelok, ujungnya tumpul
    d=pol(a);e=pol(a+1.5);p=V(p);tube(k,[p-d*.2,p+d*L*.38+UP*L*up*.18+e*L*bend*.12,p+d*L*.72+e*L*bend*.5+UP*L*up*.62,p+d*L+e*L*bend+UP*L*up*1.05],(w,w*.72,w*.55,w*.38),6)
# ---------- 1. pinus tegak (+-36 stud): batang bawah terbuka, lapisan dahan renggang yang menyempit ----------
def tall():
    k=K('PineTall',13);r=k.r;ax=lambda y:V((.35*math.sin(y*.11),y,.30*math.sin(y*.085+.8)-.21));Y=(-.9,.6,2.4,7,13,20,27,33.6)
    tube(k,[ax(y) for y in Y],(1.90,1.48,1.20,1.07,.94,.70,.42,.13),10,ridge=.05);roots(k,5,2.9,.67,.3)
    T=((14.4,6.2,1.6,.60,5),(17.9,7.0,1.85,.65,6),(21.4,6.2,1.75,.60,6),(24.7,5.2,1.65,.55,5),(27.7,4.1,1.5,.48,5),(30.3,3.0,1.3,.40,5),(32.4,1.95,1.0,.3,5))
    for i,(y,R,h,d,n) in enumerate(T):tier(k,ax(y)+pol(i*2.1,.28),R,h,d,n,i*.83,.75,.78,limb=(.40,.42,.36,.30,.24,.16,0)[i],vary=.22,mix=.55,tuft=.50,root=ax(y-2.2))
    crown(k,ax(33.2),2.2,5,.6,.5)
    for y,a,L in((6.2,.7,1.6),(8.6,3.4,2.5),(10.8,5.1,1.8),(12.2,1.9,2.7)):stub(k,ax(y)+pol(a,.82),a,L,.21)
    k.done()
# ---------- 2. pinus kembar: satu pangkal bercabang dua, tiap batang tegak dengan tajuk membulat berongga ----------
def twin():
    k=K('PineTwin',28);r=k.r
    A=[(0,-.9,0),(0,.7,0),(-.05,3.2,0),(-.75,6.4,.1),(-2.9,10.2,.5),(-4.6,15.0,.7),(-4.95,20.5,.6),(-4.7,27.0,.4)]
    B=[(.15,2.6,0),(1.0,6.2,-.15),(3.1,9.4,-.6),(4.9,13.2,-.9),(5.25,17.6,-.8),(5.0,21.8,-.5)]
    tube(k,A,(2.15,1.70,1.45,1.12,.94,.80,.62,.20),10,ridge=.07);tube(k,B,(1.05,1.02,.88,.74,.56,.18),9,ridge=.06,cap=False);roots(k,6,3.2,.72,.2)
    # tajuk = kubah: lapisan tengah paling lebar, puncaknya tumpul (pinus tegak meruncing)
    for q,((x,y,z),S,L) in enumerate((((-4.9,18.9,.6),1.0,((0,3.9,1.3),(2.3,5.8,1.7),(4.8,5.3,1.9),(7.1,3.3,1.7))),((5.2,14.7,-.8),.92,((0,3.7,1.3),(2.3,5.5,1.7),(4.7,5.0,1.9),(6.9,3.1,1.7))))):
        for i,(dy,R,h) in enumerate(L):tier(k,(x+.1*math.sin(i*2),y+dy*S,z+.1*math.cos(i*2)),R*S,h*S,.35 if i else .1,6 if i in(1,2) else 5,i*.9+q,.35,.80,limb=(.30,.30,.24,0)[i],vary=.18,mix=.60,reach=1.08,tuft=.52,root=(x,y+dy*S-1.9,z))
    # dua gumpal rendah di dahan samping, berlawanan arah supaya pohonnya seimbang dan ada rongga di tengah
    for P,c,R,w in((((-3.3,11.6,.6),(-5.3,13.0,2.8),(-6.6,14.2,4.6)),(-6.7,14.4,4.7),2.7,.42),(((3.6,10.4,-.7),(5.6,10.7,-3.0),(6.9,11.3,-4.8)),(7.0,11.5,-4.9),2.5,.40)):
        tube(k,[V(p) for p in P],(w,w*.78,w*.45),7,cap=False);tier(k,c,R,1.35,.3,5,R,.30,.82,vary=.16,mix=.6,reach=1.08,tuft=.54)
    for p,a,L in(((-1.9,8.8,.4),3.3,1.9),((3.3,10.0,-.7),.3,1.7),((-4.65,16.2,.7),.9,1.5)):stub(k,p,a,L,.22)
    k.done()
# ---------- 3. pinus muda: kerucut rapat sampai dekat tanah ----------
def young():
    k=K('PineYoung',35);ax=lambda y:V((.10*math.sin(y*.3),y,.08*math.sin(y*.4+1)));tube(k,[ax(y) for y in(-.8,.4,2,8,14,17)],(.85,.62,.52,.38,.18,.05),8,ridge=.04);roots(k,4,1.4,.30,.5,.6)
    T=((1.9,4.7,1.25,.95,7),(4.0,4.35,1.25,1.05,7),(6.0,3.85,1.2,1.05,7),(7.9,3.3,1.15,1.0,6),(9.7,2.8,1.1,.95,6),(11.4,2.3,1.05,.9,6),(12.9,1.85,1.0,.85,5),(14.2,1.42,.95,.8,5),(15.35,1.0,.9,.7,5))
    for i,(y,R,h,d,n) in enumerate(T):tier(k,ax(y),R,h,d,n,i*.61,.30,.70,limb=.16 if i<2 else 0,vary=.12,under=i<7,mix=.25,core=.62)
    crown(k,ax(15.7),1.9,4,.44,.17);k.done()   # pucuk melanjutkan garis kerucut
# ---------- 4. semak beri rendah ----------
def berry():
    k=K('PineBerry',44);r=k.r
    for c,h in(((0,.55,0),(1.55,.75,1.35)),((1.9,.40,.7),(1.05,.55,.95)),((-1.55,.38,.95),(1.0,.52,.85)),((.3,.36,-1.6),(1.05,.50,.8))):
        c=V(c);PUFF.setdefault(k.n,[]).append((c,h));blob(k,c,(h[0]*.80,h[1]*.80,h[2]*.80),BLEAF,9,r.uniform(0,3),1,((.80,-1),(1,-.35),(.90,.35),(.45,.92)),2.2,.07);n=round(34*(h[0]*h[2])**.62)
        for i in range(n):   # ranting menyirap di permukaan kubah (muka depannya ke luar); tiap yang keempat mencuat
            y=1-(i+.5)/n*1.22;a=i*2.39996+r.uniform(-.2,.2);q=math.sqrt(max(0,1-y*y));u=V((math.cos(a)*q,y,math.sin(a)*q));N_=V((u.x/h[0],u.y/h[1],u.z/h[2])).normalized();t=pol(a+math.pi/2);f=t.cross(N_);f=f if f.y<0 else -f;s=r.uniform(.95,1.25)
            p=c+V((u.x*h[0],u.y*h[1],u.z*h[2]))*.80-f*s*.35;d=(N_+f*.75+t*r.uniform(-.3,.3)).normalized() if i%4==1 else (f*.80+N_*.60+t*r.uniform(-.45,.45)).normalized();bough(k,[p,p+d*s],s*1.02,t+N_*r.uniform(-.25,.25),.30,SPRIG,N_)
    for i in range(16):   # beri nyata: oktahedron kecil bergerombol
        cc,h=PUFF[k.n][i//4];g=2.4*i+.4;a=g+r.uniform(-.1,.1);p=cc+V((math.cos(a)*h[0]*.86,h[1]*r.uniform(.50,.80),math.sin(a)*h[2]*.86))
        for j in range(3):
            q=p+pol(2.1*j+i,.10,.04*j);s=.078;E=[q+pol(1.5708*m+j,s) for m in range(4)]
            for m in range(4):
                for sg in(-1,1):F=[E[m],E[(m+1)%4],q+UP*s*sg];k.face('PineLeaf',F,[at(RED,.3,.3),at(RED,.7,.3),at(RED,.5,.6)],sum(F,V())/3-q,True)
    k.done()
# ---------- 5. rumput tinggi pucat ----------
def tussock():
    k=K('PineGrass',55);r=k.r
    for x,z,n,H in((0,0,11,4.0),(1.45,.7,7,3.0),(-1.25,1.0,7,2.7),(-.2,-1.45,6,3.3)):
        for i in range(n):
            a=2.39996*i+r.uniform(-.2,.2)+x;h=H*r.uniform(.82,1.08);q=.05+.12*(i%3);o=(.12,.36,.60)[i%3]*r.uniform(.85,1.2);p=V((x,-.45,z))+pol(a,q);w=h*.40*r.uniform(.9,1.1)
            bough(k,[p,p+pol(a,h*o*.20)+UP*h*.42,p+pol(a,h*o*.55)+UP*h*(.79-.10*o),p+pol(a,h*o)+UP*h*(1.06-.38*o)],w,pol(a+math.pi/2+r.uniform(-.3,.3)),.22,GRASS,pol(a),.105)
    k.done()
# ---------- 6. batang pinus tumbang: bongkahan akar, dahan patah, sisa dahan jarum, lumut ----------
def log():
    k=K('PineLog',66);r=k.r;N=24;X=(-4.55,-4.15,-3.6,-2.9,-1.9,-.6,.8,2.2,3.5,4.4)
    def ax(x):return V((x,.50+.42*math.exp(-(x+4.6)/1.6)+.10*math.sin(x*.9+.5),.42*math.sin(x*.42+.6)-.12))   # sedikit melengkung, perut bawahnya tertanam
    LB=[(.20,.95),(.95,.75),(1.62,1.15),(2.40,.80),(3.20,1.05),(4.05,.70),(4.85,.60),(5.60,.85)]   # akar: sudut & kekuatan; punggungnya sudah mulai di batang
    def rad(a,x):
        f=math.exp(-(x+4.55)/.95);lobe=max(q*max(0,math.cos((a-p+math.pi)%(2*math.pi)-math.pi))**9 for p,q in LB)
        return 1.02-.045*(x+4.55)+.05*math.sin(x*1.7+1)+.035*math.sin(2*a+x*.5)+.03*math.sin(5*a+x*.8)+f*(.05+.85*lobe)
    dr=lambda a:V((0,math.sin(a),math.cos(a)));A=[2*math.pi*(i+.5)/N for i in range(N)];rows=[[ax(x)+dr(a)*rad(a,x) for a in A] for x in X]
    J=[(.10,.35,.70,.95,.55,.20,.05,.30,.75,1.25,1.0,.50,.20,.45,.30,.10,.0,.25,.60,.85,.50,.30,.12,.05)[i] for i in range(N)];rows.append([ax(4.55)+dr(a)*rad(a,4.55)*(.96-.10*j)+V((j,0,0)) for a,j in zip(A,J)])   # ujung patah bergerigi
    v=0
    for q,(P0,P1) in enumerate(zip(rows,rows[1:])):
        c0,c1=sum(P0,V())/N,sum(P1,V())/N;l=(c1-c0).length
        for i in range(N):j=(i+1)%N;F=[P0[i],P0[j],P1[j],P1[i]];k.face('PineBark',F,[(i/N,v/7),((i+1)/N,v/7),((i+1)/N,(v+l)/7),(i/N,(v+l)/7)],sum(F,V())/4-(c0+c1)/2,True)
        v+=l
    e=rows[-1];m=ax(4.45);IN=[m+dr(a)*.34+V((.55*J[(i*7+3)%N]-.10,0,0)) for i,a in enumerate(A)];cu=lambda i,q:at(CUT,.5+.49*q*math.cos(2*math.pi*i/N),.5+.49*q*math.sin(2*math.pi*i/N))
    for i in range(N):   # kayu di dalam patahan: serpih tak rata
        j=(i+1)%N;k.face('PineLeaf',[e[i],e[j],IN[j],IN[i]],[cu(i,1),cu(i+1,1),cu(i+1,.5),cu(i,.5)],V((.35,0,0))-dr(A[i]));k.face('PineLeaf',[IN[i],IN[j],m+V((.10,0,0))],[cu(i,.5),cu(i+1,.5),cu(i,0)],V((1,0,0)))
    b=ax(-4.55);f_=rows[0];lb=lambda a:max(q*max(0,math.cos((a-p+math.pi)%(2*math.pi)-math.pi))**9 for p,q in LB)
    MID=[b+dr(a)*rad(a,-4.55)*.62+V((-.10-.42*lb(a)-r.uniform(0,.12),0,0)) for a in A]   # muka pangkal: punggung akar menonjol, tanah cekung di selanya
    for i in range(N):
        j=(i+1)%N;F=[f_[i],f_[j],MID[j],MID[i]];k.face('PineBark',F,[(i/N*2,0),((i+1)/N*2,0),((i+1)/N*2,.12),(i/N*2,.12)],V((-1,0,0))+dr(A[i])*.3,True)
        F=[MID[i],MID[j],b+V((-.34,0,0))];k.face('PineLeaf',F,[at(TWIG,.5+.5*math.cos(A[q])*g,.5+.35*math.sin(A[q])*g) for q,g in((i,1),(j,1),(i,0))],V((-1,0,0)),True)
    for p,q in LB:   # tiap akar melanjutkan punggung batang, lalu menipis, membelok, dan bercabang
        o=dr(p);R=rad(p,-4.55);w=.40*q;t=dr(p+1.5708)*r.choice((-1,1))*r.uniform(.35,.75);L=r.uniform(1.3,2.2)*q*(1 if o.y>-.3 else .5);x_=r.uniform(-.45,.35)
        if o.y<-.3:t=t*0   # akar bawah lurus masuk tanah, tidak muncul lagi di tempat lain
        tube(k,[ax(-3.7)+o*(rad(p,-3.7)-w*.9),b+o*(R-w*1.10)+V((.10,0,0)),b+o*(R+L*.28)+t*.10+V((x_*.3,0,0)),b+o*(R+L*.55)+t*.45+V((x_*.7,0,0)),b+o*(R+L*.80)+t*1.05+V((x_,0,0)),b+o*(R+L*.92)+t*1.75+V((x_*1.1,0,0))],(w*.72,w,w*.70,w*.46,w*.28,w*.10),7,cap=False)
        if q>.78 and o.y>-.3:tube(k,[b+o*(R+L*.22)+t*.05,b+o*(R+L*.50)-t*.45+V((-.20,0,0)),b+o*(R+L*.62)-t*1.05+V((-.45,0,0)),b+o*(R+L*.85)-t*1.45+V((-.50,0,0))],(w*.50,w*.34,w*.20,w*.07),6,cap=False)
    top=lambda x,s=0,d=0:ax(x)+dr(1.5708-s)*(rad(1.5708-s,x)-d)   # titik di kulit; s = miring ke +Z
    for x,s_,a,L,up,w in((-1.9,.3,2.0,1.1,1.0,.17),(.7,-.5,-1.35,1.3,.6,.18),(2.5,.25,1.35,1.0,.8,.15)):stub(k,top(x,s_,.12),a,L,w,up,.2)
    for x,s_,a,e_,L in((1.5,.7,1.15,.62,2.6),(3.2,-.4,-.75,.50,2.4),(2.9,.5,.75,.30,2.2),(-.5,-.6,-1.75,.42,2.3),(3.7,.1,.15,.75,2.0)):   # dahan berjarum yang masih menempel
        p=top(x,s_,.10);q=pol(a)*math.cos(e_)+UP*math.sin(e_);tube(k,[p-q*.3,p+q*L*.35,p+q*L*.8],(.15,.10,.04),5,cap=False)
        bough(k,[p+q*.15,p+q*L*.6+UP*.12,p+q*L*1.15-UP*.10],L*.72,pol(a+math.pi/2),.30,BB);bough(k,[p+q*.05-UP*.22,p+q*L*.95-UP*.42],L*.62,pol(a+math.pi/2)+UP*.4,-.28,BA)
    for x,s_,h,y in((-2.6,.1,(1.0,.26,.52),.1),(-.2,-.2,(.75,.22,.44),-.1),(1.9,.35,(.55,.20,.36),.2)):blob(k,top(x,s_,.05),h,MOSS,11,y,.9,((.9,-1),(1,-.2),(.86,.5),(.45,.95)),2.4,.10)
    blob(k,V((-2.4,.02,1.45)),(1.05,.36,.60),MOSS,10,.3,.9,((.9,-1),(1,-.2),(.86,.5),(.45,.95)),2.4,.10)
    for x,z,n in((-2.9,1.5,4),(.2,-1.5,4)):
        for i in range(n):a=1.57*i+x;h=1.5*r.uniform(.8,1.1);p=V((x,-.12,z))+pol(a,.12);bough(k,[p,p+pol(a,h*.16)+UP*h*.55,p+pol(a,h*.5)+UP*h*.95],h*.5,pol(a+math.pi/2),.22,GRASS,pol(a),.105)
    k.done()
tall();twin();young();berry();tussock();log()
exec(SRC[SRC.index('def shade('):SRC.index('for o in bpy.data.objects:\n')])   # arah cahaya tajuk
def layers(P):   # terang di atas & luar tiap lapisan, teduh di bawahnya
    def f(p):c=min(P,key=lambda q:abs(p.y-q.y)*2.2+((p.x-q.x)**2+(p.z-q.z)**2)**.5*.5);d=p-c;y=d.y+.9;d.y=0;return (d.normalized()*.62+UP*max(.12,.40+.45*y)).normalized()
    return f
for o in bpy.data.objects:
    n=o.name.split('_')[0]
    if not o.name.endswith('_PineLeaf'):continue
    if n in PUFF:g_=puffs(PUFF[n]);shade(o,lambda p:(lambda q:(V((q.x,0,q.z))+UP*max(.35,q.y*.8)).normalized())(g_(p)))
    elif n=='PineGrass':shade(o,lambda p:(V((p.x,0,p.z))*.05+UP).normalized())
    elif n!='PineLog':shade(o,layers(LIT[n]))
O={};[O.setdefault(o.name.split('_')[0],[]).append(o) for o in bpy.context.scene.objects if o.type=='MESH']
print('TRIS',{n:sum(len(o.data.polygons) for o in q) for n,q in O.items()});i_=info([o for q in O.values() for o in q]);print('UKURAN',{n:(q['size'],q['center']) for n,q in i_.items()})
if MODE in('shot','side'):
    S0=SRC[SRC.index("    def put("):SRC.index("    put('PineGiant'")];exec('if 1:\n'+S0)
    bpy.context.scene.cycles.transparent_max_bounces=64   # bawaan 8: lembar alpha yang menumpuk dirender hitam pekat
    if MODE=='shot':
        put('PineTall',-23,0,.3);put('PineTwin',-3,0,.0);put('PineYoung',22,0,.1);man(-15,-6);man(15,-6)
        put('PineBerry',-9,-70,.4);put('PineGrass',-.6,-70);put('PineLog',9,-70,.35);man(3.4,-67)
        shots('pine_',[((0,15,-104),(0,17,0),42),((1.6,8.0,-97),(1.6,2.2,-70),35),((-12,6,-44),(-22,20,0),26),((12,6,-40),(-3,16,0),28)],res=(1100,620),sun=(.75,-.35,3.3))
    else:   # satu tanaman dari empat arah + bawah tajuk + dekat
        n=AV[3];put(n,0,0);lo=min(v.co.z for o in O[n] for v in o.data.vertices);H=max(v.co.z for o in O[n] for v in o.data.vertices);X=max(abs(v.co.x)+abs(v.co.y) for o in O[n] for v in o.data.vertices);S=max(H,X*.9);man(S*.42,S*.42);cx=sum(i_[o.name]['center'][0] for o in O[n])/len(O[n]);d=S*1.55
        C=[((cx+d*math.sin(a),H*.55,-d*math.cos(a)),(cx,H*.48,0),34) for a in(0,1.571,3.142,4.712)]+[((cx+S*.16,min(4.5,H*1.3),-S*.30),(cx,H*.62 if H>8 else H*.3,0),24),((cx-S*.5,H*.8,-S*.5),(cx,H*.62,0),36)]
        shots(n+'_',C,res=(800,640),sun=(.75,-.35,3.3))
    sys.exit()
exec(compile(open(f'{AV[1]}/zfight.py',encoding='utf8').read(),'zfight.py','exec'),globals())
if MODE=='check':
    for n,q in O.items():print(n);zcheck(q,stop=False)
    sys.exit()
for n,q in O.items():print(n);zcheck(q)   # berhenti sebelum ekspor bila ada permukaan bertumpuk
for n,q in O.items():   # satu kit; belum dipasang di game
    for o in q:o.data.name=o.name
export('PineForest')
