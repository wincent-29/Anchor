# Bentuk khas Old Campsite: tenda kain, tiang bendera, balok duduk, api unggun padam. Dijalankan oleh island_model.py.
# Kain = tekstur Cloth milik Crew Hall (4 pita mendatar: 0 merah, 1 biru, 2 krem, 3 oker); satu helai kain = satu pita.
# Kain dibuat sebagai lembar tipis bertutup (punya sisi luar & dalam), jadi tidak perlu DoubleSided.
MATS['Canvas']=mat('Cloth',0);MATS['Canvas'].name='Canvas'
THEMES[ID]=dict(THEMES['T1_MossyHollow'],tint=dict(THEMES['T1_MossyHollow']['tint'],Canvas=(.80,.78,.70)))
HIDDEN_EXTRA|={'TentBody','TentWall','TentRoof','TentDoor','TentPole','CampLog','FirePit'}
RED,DARK_,CREAM,OCHRE=0,1,2,3
def clothuv(band,u,f):return (u/9,1-(band+.06+.88*f)/4)
def cloth(k,P,t,ref,band=CREAM,strip=3,hole=()):   # P[i][j]; i = arah serat, j = melintang; strip = jumlah sel per helai
    n,m=len(P),len(P[0]);Q=[];P=[list(q) for q in P]
    if hole:   # sobekan tidak persegi: sudutnya ditarik acak ke tengah
        cs={(a,b) for i,j in hole for a in(i,i+1) for b in(j,j+1) if 0<a<n-1 and 0<b<m-1};old={c:P[c[0]][c[1]] for c in cs}
        for a,b in sorted(cs):
            w=[old[q] for q in cs if max(abs(q[0]-a),abs(q[1]-b))==1];
            if w:P[a][b]=old[a,b].lerp(sum(w,V())/len(w),k.r.uniform(-.25,.6))
    for i in range(n):
        r=[]
        for j in range(m):
            a=P[min(i+1,n-1)][j]-P[max(i-1,0)][j];b=P[i][min(j+1,m-1)]-P[i][max(j-1,0)];c=a.cross(b).normalized()
            if c.dot(ref(P[i][j]) if callable(ref) else ref)<0:c=-c
            r.append(P[i][j]-c*t)
        Q.append(r)
    L=[0]
    for i in range(1,n):L.append(L[-1]+(P[i][m//2]-P[i-1][m//2]).length)
    off=[k.r.uniform(0,3) for _ in range(m//strip+1)];on=lambda i,j:0<=i<n-1 and 0<=j<m-1 and (i,j) not in hole
    for i in range(n-1):
        for j in range(m-1):
            if not on(i,j):continue
            s=j//strip;f0,f1=(j%strip)/strip,(j%strip+1)/strip;U=[clothuv(band,L[i]+off[s],f0),clothuv(band,L[i+1]+off[s],f0),clothuv(band,L[i+1]+off[s],f1),clothuv(band,L[i]+off[s],f1)]
            A=[P[i][j],P[i+1][j],P[i+1][j+1],P[i][j+1]];B=[Q[i][j],Q[i+1][j],Q[i+1][j+1],Q[i][j+1]];d=sum(A,V())-sum(B,V());c=(sum(A,V())+sum(B,V()))/8
            k.face('Canvas',A,U,d,True);k.face('Canvas',B,U,-d,True)
            for a,b,x,y in((0,1,i,j-1),(1,2,i+1,j),(2,3,i,j+1),(3,0,i-1,j)):
                if on(x,y):continue
                w=(A[a]+A[b])/2-c;k.face('Canvas',[A[a],A[b],B[b],B[a]],[U[a],U[b],U[b],U[a]],w)
def tube(k,C,rad,n=8,g='Bark',su=5,cap=None,band=CREAM,wob=0):   # batang bulat menyusuri titik C; cap = bahan irisan ujung
    rings=[];v=0;ph=k.r.uniform(0,6)
    for i,c in enumerate(C):
        d=(C[min(i+1,len(C)-1)]-C[max(i-1,0)]).normalized();a=d.cross(V((0,1,0)));a=a.normalized() if a.length>.05 else V((1,0,0));b=a.cross(d);v+=(c-C[i-1]).length if i else 0
        rings.append(([c+(a*math.cos(2*math.pi*q/n)+b*math.sin(2*math.pi*q/n))*rad[i]*(1+wob*math.cos(3*2*math.pi*q/n+ph+i*.3)) for q in range(n)],v,c))
    for (A,a,ca),(B,b,cb) in zip(rings,rings[1:]):
        for q in range(n):
            j=(q+1)%n;F=[A[q],A[j],B[j],B[q]];m=sum(F,V())/4
            if g=='Canvas':U=[clothuv(band,a,.1),clothuv(band,a,.9),clothuv(band,b,.9),clothuv(band,b,.1)]
            else:w=(A[q]-A[j]).length;U=[(q*w/su,a/su),((q+1)*w/su,a/su),((q+1)*w/su,b/su),(q*w/su,b/su)]
            k.face(g,F,U,m-(ca+cb)/2,True)
    for (R_,_,c),o in((rings[0],-1),(rings[-1],1)):
        d=(C[1]-C[0]) if o<0 else (C[-1]-C[-2]);d=d*o
        if cap or g=='Canvas':k.face('Canvas',R_,[clothuv(band,.9*math.cos(q),.5+.4*math.sin(2*math.pi*q/n)) for q in range(n)],d)
        else:k.face(g,R_,[(p.x/su,p.z/su+p.y/su) for p in R_],d)
def ground(x,z):
    h=0
    for b in BL:
        if b['Name'].startswith(('Tent','Tree','Fire','CampLog')) or b.get('Shape'):continue
        q=rot(b.get('Yaw')).transposed()@V((x-b['Position'][0],0,z-b['Position'][2]))
        if abs(q.x)<b['Size'][0]/2+.3 and abs(q.z)<b['Size'][2]/2+.3:h=max(h,b['Position'][1]+b['Size'][1])
    return h
def rope(k,p,q,sag=.25):tube(k,[p.lerp(q,i/4)-V((0,sag*4*(i/4)*(1-i/4),0)) for i in range(5)],[.075]*5,5,'Canvas',band=OCHRE)
def guy(k,W,top,out,y):   # tali ke pasak, hanya bila tanahnya rata dengan lantai tenda
    a=W(top);b=W(out)
    if abs(ground(b.x,b.z)-y)>.12:return
    b.y=y+.55;rope(k,a,b,.18);d=(b-a);d.y=0;d=d.normalized();tube(k,[b+d*.35-V((0,1.2,0)),b-d*.05+V((0,.3,0))],[.16,.2],6,cap=1)
def roof(k,W,hw,hd,ridge,rise,sag,dip,nz,nx,hole=(),t=.2,seed=0):   # satu kain dari tepi ke tepi melewati bubungan
    def at(z,s):   # z -1..1 sepanjang bubungan, s -1..1 melintang
        a=abs(s);y=ridge-rise*a-sag*4*a*(1-a)-dip*(1-z*z)*(1-a*.6)
        e=max(a-.8,0)/.2;return V((s*hw+math.copysign(e*.12*math.sin(z*9+seed),s),y+e*.28*math.sin(z*11+seed*2+s),z*hd+(.16*math.sin(s*9+seed) if abs(z)>.99 else 0)))
    P=[[W(at(-1+2*i/nz,-1+2*j/nx)) for j in range(nx+1)] for i in range(nz+1)]
    # serat melintang bubungan: helai kain disampirkan dari sisi ke sisi
    P=[list(r) for r in zip(*P)];cloth(k,P,t,V((0,1,0)),strip=3,hole=hole)
    return at
def patch(k,W,at,z0,z1,s0,s1,band):   # tambalan menempel di atas kain
    P=[]
    for i in range(4):
        r=[]
        for j in range(4):
            z=z0+(z1-z0)*i/3;s=s0+(s1-s0)*j/3;p=at(z,s);n=(at(z,s+.02)-p).cross(at(z+.02,s)-p).normalized();n=n if n.y>0 else -n;r.append(W(p+n*.26))
        P.append(r)
    cloth(k,P,.16,V((0,1,0)),band,3)
def small(b,seed):
    o=V(b['Position']);y=o.y+.5;R=rot(b.get('Yaw'));W=lambda p:R@V(p)+V((o.x,y,o.z));k=ks(area(o));hd=6;ridge=13.75
    hole={(j,i) for j,i in(((9,2),(9,3),(10,2)) if seed%2 else ((1,5),(0,5)))}
    at=roof(k,W,6.45,6.75,ridge,6.7,.34,.45,9,12,hole,seed=seed*1.7)
    under=lambda x,z:at(z/6.75,x/6.45).y-.12
    if seed%2:patch(k,W,at,-.55,-.2,-.62,-.36,OCHRE)
    else:patch(k,W,at,.1,.5,.4,.66,RED)
    f=lambda q:.13*math.sin(q*2.3+seed)+.09*math.sin(q*4.1+seed*2)   # lipatan kain
    for s in(-1,1):   # dinding samping miring, kaki melebar & sedikit terseret di tanah
        P=[[W((s*(5.75-.75*h+(f(z)*(1-h*.7))),-.12+(under(5*s,z)-0.05+.12)*h,z)) for z in[-5.75+11.5*j/9 for j in range(10)]] for h in(0,.12,.5,1)]
        cloth(k,P,.16,R@V((s,0,0)))
    for zf in(-1,1):   # muka segitiga; depan terbelah jadi dua tirai
        for s in(-1,1):
            P=[]
            for h in(0,.1,.3,.5,.62,.8,1):
                yy=-.12+(ridge-.85)*h;hw=min(5.6-.75*min(yy/7.4,1),max((ridge-.75-yy)/6.7*6.45-.15,.16))
                g=max(0,2.1*(1-yy/7.6))**1.0 if zf<0 else 0
                P.append([W((s*(g+(hw-g)*j/4),yy,zf*(5.7+(.14 if s>0 else 0))+(f(j*1.3+s)*.8+.25*math.sin(j*1.6+s))*(1-h)*.7)) for j in range(5)])
            cloth(k,P,.14,R@V((0,0,zf)),strip=2)
    cloth(k,[[W((x,q,-1.5)) for x in(-4.9,0,4.9)] for q in(-.12,4,8.2)],.1,R@V((0,0,-1)),CREAM,2)   # sekat dalam: teduh di balik tirai
    tube(k,[W((0,ridge-.42,-7.3)),W((0,ridge-.75,0)),W((0,ridge-.42,7.3))],[.24,.26,.24],7,cap=1)
    for z in(-6.35,6.35):tube(k,[W((.1,-.8,z)),W((0,6,z)),W((.05,ridge+.5,z))],[.27,.25,.2],7,cap=1)
    for s in(-1,1):
        for z in(-1,0,1):guy(k,W,(s*6.3,ridge-6.75,z*6.2),(s*8.1,0,z*7.2),y)
def big(o,yaw):
    y=15.;R=rot(yaw);W=lambda p:R@V(p)+V((o.x,y,o.z));k=ks('Tent');ridge=24.6;hw,hd=15.2,9.75
    hole={(4,4),(4,5),(5,4),(14,8),(15,8),(15,7),(0,2),(19,5),(19,6)}
    at=roof(k,W,hw,hd,ridge,13.3,.9,1.0,12,20,hole,.24,2.2)
    under=lambda x,z:at(z/hd,x/hw).y-.2
    patch(k,W,at,-.75,-.38,-.72,-.5,OCHRE);patch(k,W,at,.05,.34,-.45,-.28,RED);patch(k,W,at,-.62,-.3,.45,.62,OCHRE)
    f=lambda q,a=0:.16*math.sin(q*1.5+a)+.1*math.sin(q*3.2+a*2)
    for s in(-1,1):   # dinding samping berisi dua lapis kain (kolisinya tebal 2)
        for x,n,a in((13.3,1,s),(11.75,-1,s+2)):
            P=[[W((s*(x+(.25*(1-h) if n>0 else 0)+f(z,a)*.8),-.12+(under(s*x,z)+.12)*h,z)) for z in[-8.3+16.6*j/12 for j in range(13)]] for h in(0,.1,.4,.75,1)]
            cloth(k,P,.16,R@V((s*n,0,0)))
        # tirai depan yang diikat ke tiang
        P=[]
        for h in(0,.12,.3,.42,.55,.78,1):
            w=1.5+1.1*abs(h-.42)*2.0;P.append([W((s*(12.9-w*j/4),.15+(under(s*12,-8.9)-.3)*h,-8.95-.22*math.sin(j*2.4+h))) for j in range(5)])
        cloth(k,P,.16,R@V((0,0,-1)),strip=2)
        tube(k,[W((s*(13.15-q*.65),4.9-.5*math.sin(q*math.pi/3),-9.35)) for q in range(4)],[.12]*4,6,'Canvas',band=OCHRE)
    for z,n,a in((8.95,1,0),(7.25,-1,3)):   # dinding belakang sampai bubungan
        cols=[-12.9+25.8*j/18 for j in range(19)]
        cloth(k,[[W((x,-.12+(under(x,z)+.12)*h,z+f(x,a)*(1-h*.6))) for x in cols] for h in(0,.1,.35,.65,1)],.16,R@V((0,0,n)))
    cols=[-12.6+25.2*j/18 for j in range(19)]   # kain segitiga di atas bukaan depan, tepinya bergelombang dan sobek
    P=[[W((x,(lambda a,b:a+(b-a)*h)(max(11.6-.5*abs(math.sin(j*1.05))+(1.6 if j in(12,13) else 0)-.2,0),max(under(x,-9.1),11.9)),-9.0+f(x)*.7*(1-h))) for j,x in enumerate(cols)] for h in(0,.3,.65,1)]
    cloth(k,P,.16,R@V((0,0,-1)))
    cloth(k,[[W((x,q,8.95+f(x,1)*(1-q/24*.6)+.26)) for x in(-7,-5.8,-4.6,-3.4)] for q in(7.2,8.6,10,11.2)],.16,R@V((0,0,1)),OCHRE)   # tambalan belakang
    # rangka: tiang sudut, kuda-kuda, bubungan, dan palang sisi
    for z in(-8.35,7.75):
        for s in(-1,1):
            tube(k,[W((s*12.5,-.8,z)),W((s*12.45,6,z)),W((s*12.5,under(s*12.5,z)-.1,z))],[.5,.44,.4],8,cap=1,wob=.05)
            tube(k,[W((s*(12.6-12.5*q/4),under(s*(12.6-12.5*q/4),z)-.5,z)) for q in range(5)],[.32]*5,7,cap=1)
    tube(k,[W((0,at(max(min(q/hd,1),-1),0).y-.55,q)) for q in(-10.9,-9.7,-5,0,5,9.7,10.9)],[.36]*7,8,cap=1)
    for s in(-1,1):tube(k,[W((s*7,at(q/hd,s*7/hw).y-.55,q)) for q in(-9,-3,3,9)],[.24]*4,6,cap=1)
    for s in(-1,1):
        for z in(-1,-.33,.33,1):guy(k,W,(s*15,ridge-13.45,z*9.3),(s*17.2,0,z*10.4),y)
    # gulungan alas tidur kru yang hilang, rapat ke dinding belakang
    for x,b_,l in((-9.3,RED,3.4),(-5.4,OCHRE,3.0),(9.2,CREAM,3.4)):
        tube(k,[W((x-l/2+l*q/3,.62,6.1+.05*q)) for q in range(4)],[.66,.7,.7,.64],9,'Canvas',band=b_)
        for q in(-.9,.9):tube(k,[W((x+q-.14,.62,6.13)),W((x+q+.14,.62,6.13))],[.93,.93],9,cap=1)
def flag(b):
    k=ks('Tent');R=rot(b.get('Yaw'));o=V(b['Position']);w,h,_=b['Size'];P=[];N=11
    for i in range(N+1):
        t=i/N;x=-w/2+w*t+.2;P.append([R@V((x,h*(1-j/6)-.9*t*t+(.25*math.sin(j*2.3) if i==N else 0),.55*t*math.sin(t*7.5+j*.18)))+o for j in range(7)])
    cloth(k,P,.12,R@V((0,0,1)),RED,3,{(10,0),(10,1),(9,1),(10,3),(10,4),(9,4),(8,4),(10,5),(5,2),(5,3)})
def pole(k,b):
    k=ks('Tent');o=V(b['Position']);H=b['Size'][1];C=[o+V((.12*math.sin(i*1.3),H*i/6,.1*math.sin(i*2.1))) for i in range(7)];tube(k,C,[.68,.6,.54,.49,.44,.38,.33],9,cap=1,wob=.05)
    top=C[-1];stone(k,top+V((0,.18,0)),20,(.55,.22,.55),.1,'RockDark')
    for y in(1.6,28.6):   # lilitan tali
        c=o+V((0,y,0));q=min(int(y/H*6),5);c=C[q].lerp(C[q+1],y/H*6-q);r=(.68,.6,.54,.49,.44,.38,.33)[q]+.13
        for e in range(3):tube(k,[c+V((0,e*.26,0)),c+V((0,e*.26+.2,0))],[r,r],9,'Canvas',band=OCHRE)
def camplog(k,b):   # kayu gelondong yang puncaknya setinggi balok kolisinya
    o=V(b['Position']);W_,H,D=b['Size'];R=rot(b.get('Yaw'));L=max(W_,D);ax=V((1,0,0)) if W_>D else V((0,0,1));y=o.y+H-.98;sd=R@(ax.cross(V((0,1,0))));C=[]
    for i in range(7):t=-L/2+L*i/6;p=R@(ax*t)+sd*.1*math.sin(i*1.4+L);C.append(V((o.x+p.x,y+.05*math.sin(i*2),o.z+p.z)))
    tube(k,C,[1.02,.95,.92,.94,.9,.93,.98],10,cap=1,wob=.05,su=6)
    p=C[4];tube(k,[p+sd*.5+V((0,.25,0)),p+sd*1.25+V((0,.55,0))],[.3,.24],7,cap=1)
def firepit(k,b):
    if b['Tone']!='RockDark':return
    o=V(b['Position']);g=15.;r=k.r;N=10
    for i in range(N):
        a=2*math.pi*i/N;h=.42+.1*(i%3);stone(k,(o.x+2.25*math.cos(a),g+h-.32,o.z+2.25*math.sin(a)),-math.degrees(a)+r.uniform(-14,14),(.5+.06*(i%2),h,.62),.16,'Rock' if i%3 else 'RockDark')
    d=[V((o.x+1.75*math.cos(2*math.pi*i/12),g+.16,o.z+1.75*math.sin(2*math.pi*i/12))) for i in range(12)];k.face('RockDark',d,[(p.x/26,p.z/26) for p in d],V((0,1,0)))   # abu
    for i,a in enumerate((.3,1.9,3.3,4.9)):   # sisa kayu, saling bersandar
        e=V((math.cos(a),0,math.sin(a)));tube(k,[V((o.x,g,o.z))+e*1.6+V((0,.25,0)),V((o.x,g+.95+.1*i,o.z))-e*.25],[.24,.17],7)
for n_ in('TentWall','TentRoof','TentBody'):SPECIAL[n_]=lambda k,b:None
SPECIAL['TentDoor']=lambda k,b:flag(b) if b['Position'][1]>30 else None
SPECIAL['TentPole']=pole;SPECIAL['CampLog']=camplog;SPECIAL['FirePit']=firepit
def tents():
    for i,b in enumerate([b for b in BL if b['Name']=='TentBody']):small(b,i)
    q=[b for b in BL if b['Name']=='TentRoof' and b['Size'][1]>10];big((V(q[0]['Position'])+V(q[1]['Position']))/2,q[0]['Yaw']-90)
def pad(k,b):   # pelat rumput yang hampir setinggi tetangganya digeser sedikit di mesh saja (kolisi tetap)
    x,y,z=b['Position'];d=-.03 if (x,z)==(50,-49) else .03 if (x,z)==(72,-28) else -.08 if (x,z)==(-60,70) else 0
    grass(k,b,y+b['Size'][1]+.02+d,b['Size'][1]+.4,.3)
SPECIAL['Pad']=pad;FINISH+=[tents,lambda:ks('Path').r.seed(12)]
# sudut pratinjau khusus pulau ini (bawaan: semua; pilih dengan CAMS=03)
VIEWS=[((-95,46,-140),(0,8,5),24),((0,1,-165),(6,14,0),26),((95,40,135),(5,10,10),24),((14,42,-8),(29,22,46),24),((17,20.5,13),(34,23,50),18),((38,20.3,56),(27,18.5,26),18),((-31,8.5,-38),(-54,9,-29),22),((13,19.5,21),(25,15.4,31),24),((2,24,24),(22,30,50),20)]
_shots=shots
def shots(name,cams,**kw):_shots(name,[VIEWS[int(i)] for i in os.environ.get('CAMS','012345678')],**kw)
