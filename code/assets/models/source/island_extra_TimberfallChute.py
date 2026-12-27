# Bentuk khas Timberfall Chute (tema Hutan Redwood): kamp penebang di bawah redwood raksasa: tiga menara derek, sangkar kayu Beacon, peluncur
# kayu ke laut, penggergajian, tunggul raksasa, batang berongga. Acuan: vault Ref_World_Redwood_Doghole. Kayu kasar & bekas, tanpa kemewahan.
# Dijalankan oleh island_model.py. Kontrak mesh yang nanti digerakkan script (satu nama = satu benda; vault World_and_Enemies 2):
#   Cage, LastWedge, TowerNortheast/South/Northwest, CableNortheast/South/Northwest, Barricade1-3, Wedge1-.., Switch1-3, ChuteLog1-3, DropLogs1-6,
#   LegendaryChest, MiraLog1-2.
CELL=(112,100);HOLLOW=True
def tex_(n,g):MATS[n]=mat(g,0);MATS[n].name=n
for n_,g_ in(('Metal','ShipTrim'),('Canvas','Cloth'),('Hull','ShipWood'),('Soil','Sand'),('Signal','Cloth')):tex_(n_,g_)
EXTRA_SCALE.update(Soil=12.)
TINT=dict(Rock=(.96,.90,.86),RockDark=(.74,.67,.63),Grass=(.86,.84,.70),Sand=(.97,.93,.88),Bark=(1,1,1),Wood=(.84,.72,.64),Hull=(.80,.70,.62),Canvas=(.80,.76,.68),Soil=(.66,.45,.34),Signal=(1.,.80,.30))
THEMES[ID]=dict(Rock='Rock',Bark='RedwoodBark',tint=dict(TINT,RockDark=tuple(q**2.2 for q in TINT['RockDark'])))
DECOR_LIBS['RedwoodForest']=[f'Redwood{n}_Redwood{g}' for n in('Giant','Tall','Young','Fern','Huckle','Sorrel') for g in('Bark','Leaf')]
exec(open(f'{AV[1]}/wood_kit.py',encoding='utf8').read())
exec(open(f'{AV[1]}/camp_kit.py',encoding='utf8').read())
_kuv2=K.uv;K.uv=lambda s,g,u,v,band:cuv(CREAM,u,min(max(v,.02),.98)) if g=='Signal' else _kuv2(s,g,u,v,band)   # Signal = kain polos berwarna kuning
RIM=99.;CLIFF_FROM=19.;CLIFF_BUDGET=int(os.environ.get('BUDGET','24000'));CLIFF_VOXEL=1.;CLIFF_SEED=33;VINES=()
exec(open(f'{AV[1]}/cliff_kit.py',encoding='utf8').read())
GATE=[];SPECIAL['Peak']=lambda k,b:GATE.append(b)       # dua batu pengapit tiap gerbang menyatu dengan kulit tebing
MINE=('Post','ShedRoof','TowerDeck','LookoutDeck','Cage','Bridge','LogPile','CampLog','Crates','Cable','ChuteRail','Switch','Buoy','Wedge','Barricade','Chest','SawRack','LogWall','LogRoof','Stump','TreeTrunk','HouseWall')
HIDDEN_EXTRA|=set(MINE)-{'HouseWall'}            # sama dengan Core.Hidden; HouseWall tetap berinti
for n_ in MINE:SPECIAL[n_]=lambda k,b:None
PLANK=(0,1,2,2,3);OLD=(5,6);named=lambda n:[b for b in BL if b['Name']==n]
_boulder=boulder
def boulder(r,x,z,y0,y1,hw,hd,n,out,lean=0,slope=.15,dark=False,rough=1.):   # bongkah tebing tidak menonjol ke titik isi
    for g in('Container','Tool','Enemy','Mark'):
        for v in PLAN[g].values():
            p=v['Position'];a=(p[0]-x)*n.x+(p[2]-z)*n.y;t=abs((p[0]-x)*n.y-(p[2]-z)*n.x)
            if 0<a<8 and t<hw+2 and y0<p[1]+7:out=min(out,a-4.2)
    _boulder(r,x,z,y0,y1,hw,hd,n,out,lean,slope,dark,rough)
# ---------- lantai hutan & jalan tanah ----------
PADS=[]
SPECIAL['Pad']=lambda k,b:PADS.append(b)
def ground():   # lembar rumput yang tingginya berdekatan menyatu; jalan = pita tanah merah menyatu di atasnya
    lv={}
    for b in PADS:
        if b['Tone']=='Grass':lv.setdefault(0 if tops(b)<1.12 else 1 if tops(b)<1.95 else 2,[]).append(b)
    vis={0:.82,1:1.62,2:2.59}
    for i,L in lv.items():sheet(ks('Forest%d'%i),'Grass',merged([rect(b) for b in L],.5),vis[i]-1.6,vis[i],.24)
    def seen(x,z):
        y=floor(x,z)
        for i,L in lv.items():
            if any(within(b,x,z,.5) for b in L):y=max(y,vis[i])
        return y
    groups={}
    for b in PADS:
        if b['Tone']!='Path':continue
        a=rot(b.get('Yaw'));o=V(b['Position']);y=max(seen(q.x,q.z) for u in(-.42,0,.42) for v in(-.45,-.2,0,.2,.45) for q in[o+a@V((u*b['Size'][0],0,v*b['Size'][2]))]);groups.setdefault(round(y+.2,2),[]).append(b)
    for y,L in groups.items():
        for i,b in enumerate(L):b=dict(b)
        sheet(ks('Trail'),'Soil',merged([(b['Position'][0],b['Position'][2],b['Size'][0]+1.2*math.sin(j*2.1),b['Size'][2]+1.5,b.get('Yaw') or 0) for j,b in enumerate(L)],.55,3.2),y-.75,y,.16)
# ---------- alat ----------
def bark(k,p,q,r0,r1=None,n=9,su=6,wob=.04,seg=2):   # gelondong berujung kayu terang
    p,q=V(p),V(q);tube(k,[p.lerp(q,i/seg)+V((0,.06*r0*math.sin(i*2+p.x),0))*(0<i<seg) for i in range(seg+1)],[r0+((r0 if r1 is None else r1)-r0)*i/seg for i in range(seg+1)],n,'Bark',su,wob=wob)
def hoop(k,c,ax,r,w=.5):iron(k,[V(c)-V(ax).normalized()*w/2,V(c)+V(ax).normalized()*w/2],[r,r],10)
def bundle(name,b,g=.5,bands=True):   # tumpukan gelondong terikat; name = mesh sendiri
    W,X,Z_,w,h,d=frame(b);k=ks(name);r=k.r;ax=w>d;L,D=max(w,d),min(w,d);pt=lambda u,y,v:W(u,y,v) if ax else W(v,y,u);T=h-g;m=max(2,round(D/(4.2 if D>8 else 3.2)));R_=D/m/2;st=R_*1.76;rows=max(1,round((T-2*R_)/st)+1);st=(T-2*R_)/max(rows-1,1)
    for j in range(rows):
        for i in range(m-(j%2)):
            v=(i-(m-1-(j%2))/2)*2*R_;e=r.uniform(-.5,.5);bark(k,pt(-L/2+.3+e,g+R_+st*j,v),pt(L/2-.3+e,g+R_+st*j,v),R_*r.uniform(.95,1.0),R_*r.uniform(.88,.97),8,6)
    for u in(-L*.3,L*.3):
        for s in(-1,1):k.beam(pt(u,-.6,s*(D/2+.12)),pt(u,h-.9,s*(D/2+.12)),.7,.6,5,'Wood')
    return k
def braces(k,P,Q,w=.8,band=5):   # silang X antara dua tiang: P = (bawah, atas) kiri, Q = kanan
    d=(Q[0]-P[0]).cross(UP).normalized()*.34;k.beam(P[0]+d,Q[1]+d,w,w*.7,band,'Wood');k.beam(Q[0]-d,P[1]-d,w,w*.7,6,'Wood')
def planking(k,W,X,Z_,w,d,y,t=.5,step=2.3,along=True,bands=PLANK):   # lantai papan; tepinya sedikit tidak rata
    L,D=(w,d) if along else (d,w);n=max(round(D/step),2);r=k.r
    for i in range(n):
        v=(i-(n-1)/2)*D/n;c=W(r.uniform(-.2,.2),y-t/2+.02*(i%3),v) if along else W(v,y-t/2+.02*(i%3),r.uniform(-.2,.2));k.box(c,X if along else Z_,Z_ if along else X,L+r.uniform(-.5,.5),D/n-.12,t,r.choice(bands),'Hull',ch=.08,plank=True)
def ladder(k,p,q,side,w=2.2):   # p bawah, q atas
    p,q=V(p),V(q);side=V(side).normalized()
    for s in(-1,1):k.beam(p+side*s*w/2,q+side*s*w/2,.36,.42,6,'Wood')
    n=int((q-p).length/1.7)
    for i in range(1,n):c=p.lerp(q,i/n);k.beam(c-side*w/2,c+side*w/2,.28,.3,3,'Wood')
def chain(k,p,q,r=.16):rope(k,V(p),V(q),.3,r)
def rail(k,pts,h=2.6):   # pagar rendah
    for p in pts:k.beam(V(p),V(p)+UP*h,.45,.45,6,'Wood')
    for a,b in zip(pts,pts[1:]):
        for y in(h*.55,h-.15):k.beam(V(a)+UP*y,V(b)+UP*y,.34,.42,5,'Wood')
SIDE=('Northeast','South','Northwest');taken=set()
def posts_near(o,r,lo=-99,hi=999):
    q=[b for b in named('Post') if id(b) not in taken and math.hypot(b['Position'][0]-o[0],b['Position'][2]-o[2])<r and lo<b['Position'][1]<hi];taken.update(id(b) for b in q);return q
# ---------- menara derek ----------
def towers():
    D=named('TowerDeck');drums=[b for b in named('Cable') if b['Size'][0]>6]
    for i in range(3):
        L=D[i*3:i*3+3];o=V(L[0]['Position']);R=rot(L[0].get('Yaw'));X,Z_=R@V((1,0,0)),R@V((0,0,1));base=min(b['Position'][1] for b in posts_near(o,20))+.5;top=tops(L[2]);k=ks('Tower'+SIDE[i]);r=k.r;H=top-base
        rad=lambda y:11.2+(4.3-11.2)*(max(y-base,0)/H)**.86;P=lambda a,c,y:V((o.x,y,o.z))+X*a*rad(y)+Z_*c*rad(y)
        for a in(-1,1):
            for c in(-1,1):
                Y=[base-.5,base+H*.33,base+H*.66,top-.3];tube(k,[P(a,c,y) for y in Y],[1.75,1.5,1.25,1.05],9,'Bark',6,wob=.04);q=P(a,c,base);stone(k,q+UP*.35,k.r.uniform(0,90),(2.5,.85,2.5),.3,'RockDark')
                for y in(base+H*.33,base+H*.66):hoop(k,P(a,c,y-1.6),UP,1.62 if y<base+H*.5 else 1.36,.6)
        lev=[base+1.2]+[tops(b) for b in L]
        for j,b in enumerate(L):
            W=local(b);w,h,d=b['Size'];planking(k,W,X,Z_,w,d,h,.55,2.1,j%2==0)
            for s in(-1,1):
                k.beam(W(-w/2-.4,h-1.33,s*(d/2-1.6)),W(w/2+.4,h-1.33,s*(d/2-1.6)),1.2,1.0,5,'Wood');k.beam(W(s*(w/2-1.6),h-2.45,-d/2-.2),W(s*(w/2-1.6),h-2.45,d/2+.2),1.1,.9,6,'Wood')
            lo,hi=lev[j]+.6,tops(b)-2.8
            for (a,c),(e,f) in(((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))):
                if j==0 and (a,c)==(1,1):   # satu sisi terbuka: jalan masuk ke bawah menara
                    k.beam(P(a,c,hi),P(e,f,hi),.9,.8,5,'Wood');continue
                braces(k,(P(a,c,lo),P(a,c,hi)),(P(e,f,lo),P(e,f,hi)),1.0-.14*j)
        b=L[0];y0=base;ladder(k,P(.45,1.28,base),P(.45,1.12,tops(L[0])+1.5),X);ladder(k,P(-.5,-.55,tops(L[0])),P(-.5,-.9,tops(L[1])+1.2),X)
        # derek di puncak: rangka A, drum, roda katrol
        b=drums[i];c=V(b['Position'])+UP*1.8;W=local(L[2]);hd=L[2]['Size'][2]/2
        for s in(-1,1):
            for e in(-1,1):k.beam(V((o.x,top,o.z))+X*s*4.1+Z_*e*3.0,c+X*s*4.1+UP*4.4,.85,.8,5,'Wood')
            k.beam(c+X*s*4.1-UP*2.0,c+X*s*4.1+UP*4.8,1.0,1.0,6,'Wood')
        k.beam(c-X*5.2+UP*4.4,c+X*5.2+UP*4.4,1.1,1.2,6,'Wood');n=12
        for g,x0,x1,R_ in(('Metal',-3.9,-3.4,2.5),('Hull',-3.4,3.4,1.65),('Metal',3.4,3.9,2.5)):
            Q=[[c+X*x+(UP*math.cos(6.2832*q/n)+Z_*math.sin(6.2832*q/n))*R_ for q in range(n)] for x in(x0,x1)]
            for q in range(n):j=(q+1)%n;F=[Q[0][q],Q[0][j],Q[1][j],Q[1][q]];k.face(g,F,[k.uv(g,x0,.1,IRON),k.uv(g,x0,.9,IRON),k.uv(g,x1,.9,IRON),k.uv(g,x1,.1,IRON)],sum(F,V())/4-c-X*(x0+x1)/2)
            for m,s in((0,-1),(1,1)):k.face(g,Q[m],[k.uv(g,math.cos(q)*.4,.5+.3*math.sin(q),IRON) for q in range(n)],X*s)
        for q in range(9):hoop(k,c+X*(-2.6+.65*q),X,1.86,.34)
        p=c+UP*3.0+X*0;lantern(k,V((o.x,top+.0,o.z))+X*4.1+Z_*3.2+UP*2.4)
        for s in(-1,1):rail(k,[W(-3.6,L[2]['Size'][1],s*(hd-.3)),W(3.6,L[2]['Size'][1],s*(hd-.3))],2.4)
def line(b):   # ujung-ujung balok kabel
    y,p=math.radians(b.get('Yaw') or 0),math.radians(b.get('Pitch') or 0);d=V((math.sin(y)*math.cos(p),-math.sin(p),math.cos(y)*math.cos(p)))*b['Size'][2]/2;c=V(b['Position'])+UP*b['Size'][1]/2;return c-d,c+d
def cables():
    n=m=0;top=0
    for b in named('Cable'):
        if b['Size'][0]>6:continue
        p,q=line(b);w=b['Size'][0]
        if w>1.7:k=ks('Cable'+SIDE[top]);top+=1;sag=1.5;R_=.62
        else:
            if w>1.5:k=ks('ChuteCable');sag=1.4;R_=.5;n+=1
            else:k=ks('RideCable');sag=2.2;R_=.42;m+=1
        L=(q-p).length;s_=14 if w<1.7 else 9;iron(k,[p.lerp(q,i/s_)-UP*sag*4*(i/s_)*(1-i/s_) for i in range(s_+1)],[R_]*(s_+1),6)
        if w<1.7:
            for t in(.0,.985):hoop(k,p.lerp(q,t),q-p,R_*1.9,1.2)
# ---------- sangkar Beacon ----------
def cage():
    k=ks('Cage');B=named('Cage')
    for i,b in enumerate(B):
        W,X,Z_,w,h,d=frame(b);r=k.r
        if h>10:bark(k,W(0,-.4,0),W(0,h+1.0,0),1.75,1.55,9,6);[hoop(k,W(0,y,0),UP,1.86,.55) for y in(4.2,13.4,22.6)];continue
        e=r.uniform(.4,1.0);a,c=(W(-w/2-e,h/2,0),W(w/2+e,h/2,0)) if w>d else (W(0,h/2,-d/2-e),W(0,h/2,d/2+e));bark(k,a,c,1.36*r.uniform(.94,1.),1.24,8,6)
    W=local(B[0]);y=TOP_=max(tops(b) for b in B);o=V(PLAN['Places']['Beacon']['Position'])
    for s in(-1,1):
        for e in(-1,1):chain(k,o+V((s*9.4,y-o.y+.2,e*9.4)),V((o.x,y+5.6,o.z)),.24)   # empat tali angkat bertemu di cincin kabel
    hoop(k,V((o.x,y+5.4,o.z)),V((1,0,0)),1.5,.6)
# ---------- pasak & barikade ----------
def wedges():
    n=0
    for b in named('Wedge'):
        if b.get('Label')=='Last Wedge':k=ks('LastWedge')
        else:n+=1;k=ks(f'Wedge{n}')
        W,X,Z_,w,h,d=frame(b);x=w/2;A=[W(-x,-.3,-d/2),W(x,-.3,-d/2),W(x,-.3,d/2),W(-x,-.3,d/2),W(-x,.5,-d/2),W(x,.5,-d/2),W(x,h,d/2),W(-x,h,d/2)];c=sum(A,V())/8
        for q,g in(((4,5,6,7),'Hull'),((0,1,5,4),'Hull'),((2,3,7,6),'Signal'),((0,3,7,4),'Hull'),((1,2,6,5),'Hull')):
            F=[A[i] for i in q];k.face(g,F,[k.uv(g,(p-c).dot(Z_),.5+(p-c).dot(X if q[0]==4 or q==(0,1,5,4) or q==(2,3,7,6) else UP)/7,3) for p in F],sum(F,V())/4-c)
        for t in(-.28,.12):   # gelang besi
            z=d*t;y=.5+(h-.5)*(t+.5);k.beam(W(-x-.12,y+.12,z),W(x+.12,y+.12,z),.7,.2,IRON,'Metal',w=Z_*d+UP*(h-.5))
            for s in(-1,1):k.beam(W(s*(x+.12),-.2,z),W(s*(x+.12),y+.1,z),.2,.6,IRON,'Metal',w=X)
def barricades():
    for i,b in enumerate(named('Barricade')):
        W,X,Z_,w,h,d=frame(b);k=ks(f'Barricade{i+1}');r=k.r
        for s in(-1,1):
            for q in(.96,.34):bark(k,W(s*w/2*q,-.6,0),W(s*w/2*q,h+1.4-(q<.5)*.9,0),1.15,1.0,8,6)
        for j,(y,z) in enumerate(((1.6,-1.0),(4.2,1.0),(6.7,-1.0),(9.0,1.0))):bark(k,W(-w/2-.7+r.uniform(-.4,.4),y+r.uniform(-.3,.3),z),W(w/2+.7+r.uniform(-.4,.4),y+r.uniform(-.3,.3),z),1.02,.92,8,6)
        for j in range(7):   # pancang runcing menghadap luar
            x=-w/2+2.4+(w-4.8)*j/6;p=W(x,-.3,-.6);t=W(x+r.uniform(-.5,.5),h*.62+r.uniform(-.6,.6),-5.2);bark(k,p,t,.62,.5,7,5,seg=1);u=(t-p).normalized();tube(k,[t-u*.05,t+u*1.7],[.5,.05],7,'Wood',5,cap=False)
        for x in(-w*.2,w*.24):k.box(W(x,5.2,-2.05),X,UP,5.6,1.5,.4,3,'Hull',ch=.08)
        chain(k,W(-w*.33,7.6,-2.0),W(w*.33,7.2,-2.0),.22)
# ---------- stasiun peluncur ----------
def stations():
    S=[b for b in named('LogPile') if b.get('Label')=='Chute Station'];RL=named('ChuteRail')
    for i,b in enumerate(S):
        bundle(f'ChuteLog{i+1}',b,.9);o=V(b['Position'])
        for j,q in enumerate(RL[i*2:i*2+2]):
            W,X,Z_,w,h,d=frame(q);k=ks('ChuteRails');g='Signal' if q['Tone']=='Signal' else 'Metal'
            for s in(-1,1):k.box(W(s*(w/2-1.0),h+.42,0),Z_,X,d,.62,.66,3 if g=='Signal' else IRON,g,ch=.08)
            for m in range(int(d/2.6)):k.box(W(k.r.uniform(-.2,.2),h-.1+.04*(m%2),-d/2+1.2+m*2.6),X,Z_,w+.9,1.15,.62,k.r.choice((5,6,3)),'Wood',ch=.1)
        p=posts_near(o,13)
        for q in p:   # tiang peluncur: rangka A condong ke laut
            W,X,Z_,w,h,d=frame(q);k=ks('ChuteMast');c=W(0,0,0);out=V((c.x,0,c.z)).normalized();sd=out.cross(UP);bark(k,W(0,-.4,0),W(0,h+1,0),1.4,1.1,9,6)
            for s in(-1,1):bark(k,c+sd*s*5.2-UP*.4+out*.3,W(0,h-3,0)+sd*s*.5,.85,.7,8,6)
            k.beam(c+sd*-3.1+UP*8,c+sd*3.1+UP*8,.9,.9,5,'Wood');hoop(k,W(0,h-.6,0),sd,1.5,1.0);[hoop(k,W(0,y,0),UP,1.45,.5) for y in(5,h-3.4)]
    for i,b in enumerate(named('Switch')):   # tuas kuning yang besar & jelas
        W,X,Z_,w,h,d=frame(b);k=ks(f'Switch{i+1}');k.box(W(0,.9,0),X,Z_,2.8,2.2,1.2,5,'Wood',ch=.12);k.box(W(0,1.7,0),X,Z_,1.5,1.3,.5,IRON,'Metal',ch=.08);k.beam(W(0,1.6,0),W(1.7,5.6,0),.5,.5,IRON,'Metal');k.box(W(1.95,6.1,0),(W(1.7,5.6,0)-W(0,1.6,0)).normalized(),Z_,1.6,.95,.95,3,'Signal',ch=.2)
        k.beam(W(-1.3,.3,.9),W(-1.3,6.6,.9),.5,.5,5,'Wood');k.box(W(-1.3,5.6,.55),X,UP,3.2,1.5,.3,3,'Signal',ch=.06);[k.beam(W(.2,5.6+s*.9,.5),W(1.0,5.6,.5),.45,.24,3,'Signal') for s in(-1,1)]
    k=ks('Buoys')
    for b in named('Buoy'):
        W,X,Z_,w,h,d=frame(b)
        for x in(-2.4,0,2.4):bark(k,W(x,2.2,-d/2-1.5),W(x+k.r.uniform(-.2,.2),2.2,d/2+1.5),1.25,1.12,8,6)
        for z in(-2.6,2.6):k.beam(W(-3.9,3.45,z),W(3.9,3.45,z),1.,.6,5,'Wood')
        bark(k,W(0,2.6,0),W(0,8.6,0),.8,.65,8,6);k.box(W(0,7.4,0),UP,X,1.8,1.95,1.95,3,'Signal',ch=.2);hoop(k,W(0,5.8,0),UP,1.1,.7)
# ---------- tumpukan kayu ----------
def piles():
    n=m=0
    for b in named('LogPile'):
        if b.get('Label')=='Chute Station':continue
        w,h,d=b['Size'];p=V(b['Position'])
        if abs(w-d)<.1:n+=1;bundle(f'DropLogs{n}',b)
        elif h<8 and max(w,d)<11:m+=1;bundle(f'MiraLog{m}',b)
        else:bundle('Logs'+area(p),b)
    for b in named('CampLog'):camplog(ks('Camp'+area(V(b['Position']))),b)
    for b in named('Crates'):crates(None,b)
# ---------- penggergajian ----------
def sawmill():
    Q=roofs('ShedRoof');q=Q[0];o=q[0];k=ks('SawShed');P=posts_near(o,40,-99,30);P=[b for b in P if abs((V(b['Position'])-o).dot(q[1]))<q[3]+2 and abs((V(b['Position'])-o).dot(q[2]))<q[4]+2];shed(k,q,'shingle',P)
    b=named('SawRack')[0];W,X,Z_,w,h,d=frame(b);k=ks('SawTable')
    for x in(-w/2+2,-w*.18,w*.18,w/2-2):
        for z in(-1,1):k.beam(W(x,.1,z*(d/2-.4)),W(x,3.0,z*(d/2-1.0)),1.,1.,5,'Wood')
        k.beam(W(x,3.2,-d/2+.1),W(x,3.2,d/2-.1),1.2,1.0,6,'Wood')
    for z in(-1.7,1.7):k.box(W(0,4.05,z),X,Z_,w-.6,.9,.7,IRON,'Metal',ch=.08)
    bark(k,W(-w/2+.4,5.95,0),W(w*.16,5.95,0),1.72,1.6,12,6);k.box(W(w*.34,5.0,0),X,Z_,w*.3,3.0,.5,2,'Hull',ch=.06);k.box(W(w*.34,5.62,.1),X,Z_,w*.28,2.9,.5,3,'Hull',ch=.06)
    c=W(w*.17+1.0,4.7,0);n=20;R_=3.5;T=[c+X*.0+(UP*math.cos(6.2832*i/n)+X*math.sin(6.2832*i/n))*(R_ if i%2 else R_*.88) for i in range(n)]   # bilah bundar bergerigi, sebagian tenggelam di meja
    for s in(-1,1):k.face('Metal',[p+Z_*s*.14 for p in T],[k.uv('Metal',(p-c).dot(X)*.3,.5+(p-c).y*.09,IRON) for p in T],Z_*s)
    for i in range(n):j=(i+1)%n;k.face('Metal',[T[i]+Z_*.14,T[j]+Z_*.14,T[j]-Z_*.14,T[i]-Z_*.14],[k.uv('Metal',u,v,IRON) for u,v in((0,.2),(.4,.2),(.4,.4),(0,.4))],(T[i]+T[j])/2-c)
    k.box(W(w*.17+1.0,4.4,-d/2-.7),X,Z_,2.4,1.2,2.2,5,'Wood',ch=.12);iron(k,[W(w*.17+1.0,4.7,-d/2-1.5),W(w*.17+1.0,4.7,d/2)],[.35,.35],8)
    for x,z in((-10,-6),(12,-7)):lantern(ks('SawShed'),o+q[1]*x+q[2]*z+UP*(q[5]-.4))
    # gudang gergaji: dinding papan, atap datar tempat Bram berjaga
    b=named('HouseWall')[0];W,X,Z_,w,h,d=frame(b);k=ks('BramHouse');r=k.r
    for A,B,la,lb in((X,Z_,w,d),(Z_,X,d,w)):
        for s in(-1,1):
            n=round(la/2.2)
            for i in range(n):
                u=(i-(n-1)/2)*la/n;hh=h-.94;c=W(0,0,0)+A*u+B*s*(lb/2+.22)+UP*(hh/2);k.box(c,UP,A,hh+r.uniform(-.1,.1),la/n-.1,.44+.07*(i%2),r.choice(PLANK),'Hull',ch=.07)
            for y in(1.4,h*.52,h-2.9):k.beam(W(0,0,0)+A*(-la/2)+B*s*(lb/2+.62)+UP*y,W(0,0,0)+A*(la/2)+B*s*(lb/2+.62)+UP*y,1.0,.5,5,'Wood')
    for a in(-1,1):
        for c in(-1,1):bark(k,W(a*(w/2+.3),-.5,c*(d/2+.3)),W(a*(w/2+.3),h+.0,c*(d/2+.3)),1.05,.95,8,6)
    planking(k,W,X,Z_,w+3.4,d+3.4,h,.8,2.2,True)
    for s in(-1,1):
        k.beam(W(-w/2-1.6,h-1.7,s*(d/2+.9)),W(w/2+1.6,h-1.7,s*(d/2+.9)),1.,.9,6,'Wood')
        rail(k,[W(x,h,s*(d/2+1.2)) for x in(-w/2-1.2,-w*.18,w*.18,w/2+1.2)][(s>0)*1:],2.4)
    f=-1;zf=f*(d/2+1.05);k.box(W(-5,4.2,zf),UP,X,8.2,5.4,.5,6,'Hull',ch=.08);[k.box(W(-5,y,zf-.32),X,UP,5.0,.8,.3,IRON,'Metal',ch=.04) for y in(1.8,6.6)];k.box(W(-5,8.7,zf),X,UP,6.6,.9,.7,5,'Wood',ch=.1)
    for x in(4.4,9.2):
        k.box(W(x,7.2,zf+.05),X,UP,3.2,3.2,.4,IRON,'Metal',ch=.05);[k.box(W(x+s*1.85,7.2,zf),UP,X,3.8,.5,.66,5,'Wood',ch=.06) for s in(-1,1)];[k.box(W(x,7.2+s*1.85,zf-.02),X,UP,4.2,.5,.7,6,'Wood',ch=.06) for s in(-1,1)]
    lantern(k,W(-.6,8.2,zf-.8))
    ladder(k,W(w/2+3.0,0,3),W(w/2+1.6,h+2.4,3),Z_,2.4)
# ---------- tunggul & lapak pedagang ----------
def bigstump(k,b,cut=True):
    W,X,Z_,w,h,d=frame(b);r=k.r;R_=w*.56;N=max(14,min(40,round(R_*2.4)));ph=r.uniform(0,6);lob=6 if w>20 else 5;c=W(0,.5,0)
    rad=lambda a,t:R_*(.94+.035*math.sin(3*a+ph)+.05*math.cos(7*a+ph))+R_*(.10+.34*max(0,math.cos(lob*a/1+ph))**3)*math.exp(-t*h/max(h*.22,1.2))
    A=[6.28318*i/N for i in range(N)];T=(-.08,.0,.06,.16,.32,.6,1.);rows=[[c+V((math.cos(a)*rad(a,max(t,0)),t*(h-.5)+(.0 if t<1 else .25*math.sin(2*a+ph)),math.sin(a)*rad(a,max(t,0)))) for a in A] for t in T];tn=max(1,round(6.283*R_/13))
    for (P,t0),(Q_,t1) in zip(zip(rows,T),list(zip(rows,T))[1:]):
        for i in range(N):j=(i+1)%N;F=[P[i],P[j],Q_[j],Q_[i]];k.face('Bark',F,[(i/N*tn,t0*h/13),((i+1)/N*tn,t0*h/13),((i+1)/N*tn,t1*h/13),(i/N*tn,t1*h/13)],sum(F,V())/4-V((c.x,0,c.z))-UP*(sum(F,V())/4).y,True)
    top=rows[-1];m=c+UP*(h-.5+.18);ring=[[m+(p-m)*f+UP*(.10 if f<1 else 0) for p in top] for f in(1.,.93,.62,.3)]   # tepi kulit lalu penampang kayu bergelang
    for q,(P,Q_) in enumerate(zip(ring,ring[1:])):
        for i in range(N):
            j=(i+1)%N;F=[P[i],P[j],Q_[j],Q_[i]];g='Bark' if q==0 else 'Wood';u=lambda p:k.uv('Wood',(p-m).x*.5,.5+.4*math.sin((p-m).z*.7),(3,2,3)[q]);k.face(g,F,[(p.x/9,p.z/9) for p in F] if q==0 else [u(p) for p in F],UP)
    k.face('Wood',ring[-1],[k.uv('Wood',(p-m).x*.5,.5+.4*math.sin((p-m).z*.7),2) for p in ring[-1]],UP)
def stumps():
    S=named('Stump');bigstump(ks('GiantStump'),S[0])
    for b in S[2:]:bigstump(ks('Stumps'),b)
    for q in roofs('ShedRoof')[1:]:
        o=q[0];P=posts_near(o,q[3]+q[4],-99,30);shed(ks('Tents'+area(o)),q,'cloth',P)
    W,X,Z_,w,h,d=frame(S[0]);k=ks('GiantStump')   # gergaji dua orang masih menancap & tangga ke atas
    a=2.2;p=W(math.cos(a)*w*.60,h*.42,math.sin(a)*w*.60);t=V((-math.sin(a),0,math.cos(a)));k.box(p,t,UP,15,1.5,.22,IRON,'Metal',ch=.04);[k.beam(p+t*s*7.8-UP*.4,p+t*s*7.8+UP*2.6,.4,.4,3,'Wood') for s in(-1,1)]
def chests():
    for b in named('Chest'):
        W,X,Z_,w,h,d=frame(b)
        if b.get('Label'):   # peti besi besar: papan tua bergelang besi, tutup melengkung
            k=ks('LegendaryChest');k.box(W(0,h*.36,0),X,Z_,w-.4,d-.4,h*.62,2,'Hull',ch=.12);n=7;hh=h*.67;R_=[]
            for x in(-w/2+.15,w/2-.15):R_.append([W(x,hh+(h-hh)*math.sin(math.pi*i/n)*1.05,-math.cos(math.pi*i/n)*(d/2-.12)) for i in range(n+1)])
            for i in range(n):F=[R_[0][i],R_[0][i+1],R_[1][i+1],R_[1][i]];k.face('Hull',F,[k.uv('Hull',0,.1,(1,3)[i%2]),k.uv('Hull',0,.9,(1,3)[i%2]),k.uv('Hull',w/2,.9,(1,3)[i%2]),k.uv('Hull',w/2,.1,(1,3)[i%2])],sum(F,V())/4-W(0,hh-.5,0))
            for m,s in((0,-1),(1,1)):k.face('Hull',R_[m],[k.uv('Hull',i*.3,.5+.3*math.sin(i),1) for i in range(n+1)],X*s)
            k.face('Hull',[R_[0][0],R_[0][n],R_[1][n],R_[1][0]],[k.uv('Hull',0,.1,2)]*2+[k.uv('Hull',3,.9,2)]*2,-UP)
            for x in(-w*.33,w*.33):
                for i in range(n):
                    a,c=[W(x,hh+((h-hh)*math.sin(math.pi*e/n)*1.05)+.12,-math.cos(math.pi*e/n)*(d/2+.0)) for e in(i,i+1)];k.beam(a,c,.8,.24,IRON,'Metal',w=X)
                for s in(-1,1):k.box(W(x,h*.35,s*(d/2-.08)),UP,X,h*.62,.8,.26,IRON,'Metal',ch=.04)
            f=1 if (V(PLAN['Places']['LegendaryChest']['Position'])-W(0,0,0)).dot(Z_)>0 else -1;k.box(W(0,hh-.1,f*(d/2+.06)),X,UP,1.5,1.7,.42,3,'Signal',ch=.1)
        else:   # meja lapak pedagang
            k=ks('MerchantCounter');k.box(W(0,h-.3,0),X,Z_,w+.6,d+.6,.6,3,'Hull',ch=.1);[k.box(W(-w/2+w*(i+.5)/6,h*.45,0),UP,X,h*.95,w/6-.12,d-.5,(1,2,0,2,3,1)[i],'Hull',ch=.07) for i in range(6)]
            for x,s in((-4.6,1.3),(-2.6,.9),(3.8,1.4)):k.box(W(x,h+s/2,0),X,Z_,s,s,s,5,'Wood',ch=.1)
            k.box(W(.7,h+.12,0),X,Z_,2.6,1.7,.2,CREAM,'Canvas',ch=.03);lantern(k,W(5.6,h+.9,0))
# ---------- batang redwood tumbang ----------
def shell(k,o,A,S_,L,out,ins,su,ends):   # palung terbalik: out/ins = titik (samping, tinggi); A = arah panjang, S_ = samping
    N=33;O,I_=resample(out+[(-x,y) for x,y in out[-2::-1]],N),resample(ins+[(-x,y) for x,y in ins[-2::-1]],N);r=k.r;ph=[r.uniform(0,6) for _ in range(4)];M=14;OR=[];IR=[]
    end=[[max(.4,1.3+1.4*math.sin(i*.9+ph[e])+1.1*math.sin(i*2.3+ph[e+1])) if abs(i-N//2)<N*.32 else .4 for i in range(N)] for e in(0,1)]
    for m in range(M+1):
        t=m/M;a,b=[],[]
        for i in range(N):
            z=-L/2-end[0][i]+(L+end[0][i]+end[1][i])*t;x,y=O[i];n=Vector((x,(y-6)*.9)).normalized();h=.30+.20*math.sin(i*1.9+ph[0]+.05*z)+.22*math.sin(i*.75+ph[1]-.07*z);h*=(y>1);a.append(o+S_*(x+n.x*h)+UP*(y+n.y*h)+A*z);x,y=I_[i];b.append(o+S_*x+UP*y+A*z)
        OR.append((a,t*L));IR.append((b,t*L))
    ctr=lambda p:p-(o+UP*6+A*(p-o).dot(A));skin(k,'Bark',OR,su,False,ctr);skin(k,'Bark',IR,su,False,lambda p:-ctr(p))
    for e,(a,b) in enumerate(((OR[0][0],IR[0][0]),(OR[-1][0],IR[-1][0]))):
        for i in range(N-1):F=[a[i],a[i+1],b[i+1],b[i]];k.face('Wood',F,[k.uv('Wood',i*.8,.08,3),k.uv('Wood',(i+1)*.8,.08,3),k.uv('Wood',(i+1)*.8,.92,3),k.uv('Wood',i*.8,.92,3)],A*(-1,1)[e])
    G=[]
    for m in range(1,M):   # selimut rumput di punggungnya
        a,v=OR[m];lo,hi=N//2-round(5+1.6*math.sin(m*.8+ph[3])),N//2+round(5+1.7*math.sin(m*.7+ph[1]));row=[]
        for i in range(N//2-9,N//2+10):inside=min(i-lo,hi-i);n=ctr(a[i]).normalized();row.append(a[i]+n*(.42 if inside>=1 and 1<m<M-1 else -.35))
        G.append((row,v))
    skin(k,'Grass',G,14,False,ctr)
def hollowlog():
    Wl=named('LogWall');b=named('LogRoof')[0];o=(V(Wl[0]['Position'])+V(Wl[1]['Position']))/2+UP*.5;R=rot(b.get('Yaw'));A,S_=R@V((1,0,0)),R@V((0,0,1))
    shell(ks('HollowLog'),o,A,S_,b['Size'][0],[(11.6,-1.4),(12.0,3),(11.9,8),(11.2,12.6),(9.2,16.2),(5.2,18.0),(0,18.5)],[(7.1,-1.4),(7.1,4),(6.9,8.4),(5.8,11.6),(3.2,13.2),(0,13.5)],11,None)
    k=ks('HollowLog')   # bongkahan akar di satu ujung
    for i in range(9):
        a=.25+i*(math.pi-.5)/8;p=o+S_*math.cos(a)*10.2+UP*(1+math.sin(a)*14.6)-A*(b['Size'][0]/2-1);d=(S_*math.cos(a)+UP*math.sin(a)*.8);l=k.r.uniform(4,7.5);tube(k,[p,p+d*l*.35-A*l*.35,p+d*l*.8-A*l*.75,p+d*l*1.05-A*l*1.0+S_*k.r.uniform(-1,1)],[1.7,1.3,.75,.2],7,'Bark',6,wob=.06)
def bridge():
    b=named('Bridge')[0];W,X,Z_,w,h,d=frame(b);k=ks('FallenRedwood');n=18;T=h;M=8;L=d+7;rows=[]
    for m in range(M+1):
        z=-L/2+L*m/M;R_=7.0-.9*m/M;row=[]
        for i in range(n):
            a=6.28318*(i+.5)/n;x,y=math.cos(a)*R_*(1+.03*math.cos(5*a)),math.sin(a)*R_*(1+.03*math.cos(5*a));row.append(W(x,min(T-R_*.62+y,T+.02),z))
        rows.append((row,L*m/M))
    for (P,a),(Q_,c) in zip(rows,rows[1:]):
        for i in range(n):
            j=(i+1)%n;F=[P[i],P[j],Q_[j],Q_[i]];flat=all(abs((p-W(0,T+.02,0)).y)<.03 for p in F);o_=sum(F,V())/4-(W(0,T-4,0)+Z_*((sum(F,V())/4-W(0,0,0)).dot(Z_)))
            if (F[0]-F[1]).length<1e-3 or (F[2]-F[3]).length<1e-3:continue
            k.face('Wood' if flat else 'Bark',F,[k.uv('Wood',(p-W(0,0,0)).dot(Z_)*.6,.5+(p-W(0,0,0)).dot(X)*.055,3) for p in F] if flat else [(i*2.2/9,a/9),((i+1)*2.2/9,a/9),((i+1)*2.2/9,c/9),(i*2.2/9,c/9)],UP if flat else o_,not flat)
    for q,s in((rows[0][0],-1),(rows[-1][0],1)):k.face('Wood',q,[k.uv('Wood',(p-W(0,0,0)).dot(X)*.5,.5+.06*(p-W(0,T-4,0)).y,3) for p in q],Z_*s)
    for z,s,l in((-14,1,5),(3,-1,6.5),(15,1,4)):p=W(s*5.6,T-4,z);tube(k,[p,p+X*s*l*.6+UP*l*.25,p+X*s*l+UP*l*.6],[.9,.65,.4],7,'Bark',6)
# ---------- menara Mira ----------
def mira():
    b=named('LookoutDeck')[0];W,X,Z_,w,h,d=frame(b);k=ks('MiraTower');o=V(b['Position']);P=[q for q in posts_near(o,13) if q['Size'][1]>20];base=P[0]['Position'][1]+.5
    planking(k,W,X,Z_,w,d,h,.6,2.2);T=0
    at=lambda a,c,y,s=0:V((o.x,y,o.z))+X*a*(7+2.0*(1-(y-base)/(o.y-base)))+Z_*c*(7+2.0*(1-(y-base)/(o.y-base)))
    for a in(-1,1):
        for c in(-1,1):tube(k,[at(a,c,base-.5),at(a,c,(base+o.y)/2),at(a,c,o.y-.1)],[1.3,1.12,.98],8,'Bark',6,wob=.04);k.beam(V((o.x,o.y+h,o.z))+X*a*8.6+Z_*c*8.6,V((o.x,o.y+h+9,o.z))+X*a*8.2+Z_*c*8.2,.8,.8,5,'Wood')
    for s in(-1,1):k.beam(W(-w/2-.3,-.6,s*6.4),W(w/2+.3,-.6,s*6.4),1.1,1.0,6,'Wood');k.beam(W(s*6.4,-1.5,-d/2),W(s*6.4,-1.5,d/2),1.0,.9,5,'Wood')
    m=(base+o.y)/2+1
    for (a,c),(e,f) in(((-1,-1),(1,-1)),((1,1),(-1,1)),((-1,1),(-1,-1)),((1,-1),(1,1))):
        braces(k,(at(a,c,m),at(a,c,o.y-2.2)),(at(e,f,m),at(e,f,o.y-2.2)),.8);k.beam(at(a,c,m-.6),at(e,f,m-.6),.8,.8,6,'Wood')
    for s in(-1,1):rail(k,[W(x,h,s*8.7) for x in(-8.6,0,8.6)],2.6)
    rail(k,[W(-8.7,h,z) for z in(-8.6,0,8.6)],2.6)
    for s in(-1,1):   # atap papan pelana kecil
        for i in range(8):x=-9.4+2.7*i;k.beam(W(x,h+12.2,0),W(x+k.r.uniform(-.1,.1),h+8.7,s*10.8),2.5,.4,k.r.choice(SALVAGE),'Hull',w=X,ch=.06,plank=True)
        k.beam(W(-9.6,h+8.9,s*8.2),W(9.6,h+8.9,s*8.2),.9,.8,5,'Wood')
    k.beam(W(-10.6,h+12.4,0),W(10.6,h+12.4,0),1.1,.7,6,'Wood',w=Z_)
    for x in(-8.4,8.4):k.beam(W(x,h+8.9,-8.2),W(x,h+8.9,8.2),.7,.7,6,'Wood');k.beam(W(x,h+8.9,0),W(x,h+12.0,0),.7,.7,5,'Wood')
    ladder(k,W(w/2+3.4,base-o.y,0),W(w/2+.2,h+1.4,0),Z_,2.6);lantern(k,W(0,h+9.6,0))
# ---------- papan peta, ujung seluncur, api kemah ----------
def signs():
    for b in named('Post'):
        if id(b) in taken:continue
        W,X,Z_,w,h,d=frame(b)
        if w>8:   # Treasure Map Board
            k=ks('MapBoard')
            for s in(-1,1):bark(k,W(s*(w/2-.7),-.3,0),W(s*(w/2-.7),h+1.0,0),.75,.65,8,6)
            for i in range(4):k.box(W(0,3.1+1.75*i,0),X,UP,w-.4,1.66,.7+.06*(i%2),(1,2,0,3)[i],'Hull',ch=.08)
            f=1 if (V(PLAN['Places']['MapBoard']['Position'])-W(0,0,0)).dot(Z_)>0 else -1;k.box(W(-.3,5.7,f*.52),X,UP,8.2,5.0,.18,CREAM,'Canvas',ch=.03)
            for x,y,s,q in((-2.6,6.6,2.0,OCHRE),(.6,5.2,2.6,BLUE),(2.4,7.0,1.2,OCHRE),(-2.2,4.4,1.2,BLUE)):k.box(W(x,y,f*.66),X,UP,s,s*.7,.12,q,'Canvas',ch=.02)
            for s in(-1,1):k.beam(W(-w/2-.9,h+.9,0)+Z_*s*.1,W(w/2+.9,h+.9,0)+Z_*s*.1,.1,.1,5,'Wood') if False else k.box(W(0,h+1.05,s*1.0),X,(Z_*s*2-UP).normalized(),w+2.2,2.5,.32,5,'Hull',ch=.05)
            lantern(k,W(w/2+.9,h-1.0,0));k.beam(W(w/2-.8,h+.8,0),W(w/2+1.2,h+.8,0),.4,.4,6,'Wood')
        else:   # tiang ujung kabel seluncur + palang pegangan
            k=ks('RidePosts');o=W(0,0,0);bark(k,W(0,-.4,0),W(0,h+.8,0),1.15,.95,8,6);d_=V((o.x,0,o.z)).normalized();s=d_.cross(UP);k.beam(o-s*2.6+UP*(h-1.0),o+s*2.6+UP*(h-1.0),.8,.8,5,'Wood');k.box(o+UP*(h-3.0),UP,s,1.4,2.4,2.4,3,'Signal',ch=.12);hoop(k,o+UP*(h-4.4),UP,1.2,.5)
            for e in(-1,1):k.beam(o+s*e*2.2+UP*(h-1.2),o+s*e*.4+UP*(h-4.6),.5,.5,6,'Wood')
def gaterocks():   # puncaknya tumpul dan miring sedikit, bukan piramida
    r=random.Random(77)
    for b in GATE:
        w,_,d=b['Size'];M=rot(b.get('Yaw'));o=V(b['Position']);t=tops(b);y0=o.y;put(chunk_bm(r,w/2*1.08,(t+1-y0)/2,d/2*1.06,r.uniform(-.12,.12),r.uniform(0,900),.9),M@rot(r.choice((0,180)))@Matrix.Rotation(math.radians(r.uniform(-3,3)),3,'Z'),V((o.x,(y0+t+1)/2,o.z)),b.get('Tone')=='RockDark')
        for s in(-1,1):h=(t-8)*r.uniform(.35,.6)+22;q=M@V((s*w*.2,0,-d*.44));put(chunk_bm(r,w*.34,h/2,d*.2,.3,r.uniform(0,900),.8),M,V((o.x+q.x,o.y+h/2,o.z+q.z)),s>0)
def camps():
    S=roofs('ShedRoof')[2:5];c=sum((q[0] for q in S),V())/3;campfire(c.x+1,c.z-4)
def fences():   # serbuk & potongan kayu di halaman gergaji: gundukan rendah
    k=ks('Sawdust');b=named('SawRack')[0];W,X,Z_,w,h,d=frame(b)
    for x,z,R_ in((w*.17+2,d/2+3.4,2.6),(w*.17-2.5,d/2+4.6,1.7)):
        n=11;c=W(x,.5,z);L=[[c+V((math.cos(6.2832*i/n)*R_*f*(1+.1*math.sin(i*2.3)),y,math.sin(6.2832*i/n)*R_*f)) for i in range(n)] for f,y in((1.1,-.3),(.8,.6),(.35,1.15))]
        for A_,B_ in zip(L,L[1:]):
            for i in range(n):j=(i+1)%n;F=[A_[i],A_[j],B_[j],B_[i]];k.face('Sand',F,[(p.x/16,p.z/16) for p in F],sum(F,V())/4-c+UP*.3,True)
        k.face('Sand',L[-1],[(p.x/16,p.z/16) for p in L[-1]],UP,True)
def lampout():print('ANCHOR lampu','; '.join(f'{{ {p.x:.1f}, {p.y:.1f}, {p.z:.1f} }}' for p in LAMPS))
import time
def timed(f):
    def g():
        t=time.time();f();print('WAKTU',f.__name__,round(time.time()-t,1),flush=True)
    return g
FINISH+=[timed(f) for f in(ground,towers,cables,cage,wedges,barricades,stations,piles,sawmill,stumps,chests,hollowlog,bridge,mira,signs,camps,fences,gaterocks,cliffs,lawns,lampout)]
# ---------- rapikan & satukan mesh ----------
LAND=('Front','Mid','Back','Forest','Trail','Lawn','Cliff','Ground','Shore','Path')
def tidy():
    g=dict(globals());exec(open(f'{AV[1]}/zfight.py',encoding='utf8').read(),g);exec(open(f'{AV[1]}/znudge.py',encoding='utf8').read(),g)
    A=[o for o in bpy.context.scene.objects if o.type=='MESH'];mine=[o for o in A if not o.name.startswith(LAND)]
    for o in mine:o.data.update()
    g['settle'](mine)
SOLO=('Cage','LastWedge','Tower','CableN','CableS','Barricade','Wedge','Switch','ChuteLog','DropLogs','LegendaryChest','MiraLog')
def gather():   # benda diam disatukan per bahan & wilayah: lebih sedikit gambar, dan unggahan > 200 mesh ditolak Roblox
    G={}
    for o in [o for o in bpy.context.scene.objects if o.type=='MESH']:
        if o.name.startswith(LAND+SOLO):continue
        v=o.data.vertices;c=sum((q.co for q in v),Vector())/len(v);G.setdefault((area(V((c.x,c.z,-c.y))),o.name.rsplit('_',1)[1].split('.')[0]),[]).append(o)
    for (a,g),L in G.items():
        bpy.ops.object.select_all(action='DESELECT')
        for o in L:o.select_set(True)
        bpy.context.view_layer.objects.active=L[0]
        if len(L)>1:bpy.ops.object.join()
        L[0].name=L[0].data.name=f'Camp{a}_{g}'
    print('MESH',sum(o.type=='MESH' for o in bpy.context.scene.objects))
BUILT=[tidy,gather] if MODE not in('shot','around') else []
# ---------- kamera pulau besar ----------
def eye(p,t,f=20):return (tuple(p),tuple(t),f)
if MODE=='shot':
    _shots=shots
    def shots(name,cams,**k):
        E=json.load(open(os.environ['EYE'],encoding='utf8'));N_=os.environ.get('VIEWS','').split(',');k['res']=(1000,620)
        bpy.context.scene.cycles.transparent_max_bounces=32
        for v in[v for v in N_ if v]:
            _shots('T_'+v+'_',[eye(*E[v])],**k)
            for o in[o for o in bpy.context.scene.objects if o.type in('LIGHT','CAMERA') or o.name.startswith('Plane')]:bpy.data.objects.remove(o)
