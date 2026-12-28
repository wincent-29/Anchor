# Dua wujud Havenbrook (World/IslandDress): "Ruin" = atap bolong, bekas ledakan, puing; "Rebuilt" = atap utuh bertambal, papan penutup, perancah, lapak.
#   blender --background --python havenbrook_dress.py -- <folder keluar> <folder kerja: *.py + tex2/> <folder Config> <Ruin|Rebuilt> [check]
# Hasil: IslandHavenbrook<Wujud>.{blend,glb}, titik asal sama dengan pulau dasar. Pulau dasar dibaca dari IslandHavenbrook.blend (ekspor dulu pulaunya).
# Bentuk rumah & letak lubang dari spec() di island_extra_Havenbrook.py, jadi atap selalu pas dengan dindingnya. Tanpa kolisi.
import sys
if 'BL' not in globals() and 'KIND' not in globals():
    A_=sys.argv[sys.argv.index('--')+1:];KIND=A_[3];CHECK_='check' in A_;SRC_=open(f'{A_[1]}/island_model.py',encoding='utf8').read()
    sys.argv=sys.argv[:sys.argv.index('--')+1]+A_[:3]+['DS2_Havenbrook','Havenbrook'];ALONE=True;exec(SRC_[:SRC_.index('# ---------- susun ----------')])
else:ALONE=False
JAG=.11
def hole(i,x0,x1,big=False):
    """Lubang atap rumah ke-i: keep(s, x, t) = genting masih ada. Sama di kedua wujud: yang bolong di Ruin itulah yang ditambal di Rebuilt."""
    r=random.Random(i*13+2);w=x1-x0;c=(x0+x1)/2;f=1 if i%2 else -1;m=i%6 if not big else 9
    H={0:[(1,c+f*w*.20,.42,w*.25,.38),(-1,c-f*w*.22,.62,w*.13,.22)],1:[(1,c-f*w*.12,.30,w*.24,.46),(-1,c-f*w*.12,.10,w*.20,.40)],2:[(1,c+f*w*.42,.55,w*.26,.75),(-1,c+f*w*.42,.45,w*.20,.65)],
       3:[(1,c+f*w*.05,.86,w*.30,.42),(-1,c+f*w*.18,.40,w*.18,.30)],4:[(-1,c,.45,w*.34,.60),(1,c+f*w*.26,.12,w*.18,.34)],5:[(1,c-f*w*.28,.65,w*.16,.30),(1,c+f*w*.22,.28,w*.17,.34),(-1,c+f*w*.22,.12,w*.17,.30)],
       9:[(1,x0+w*.29,.42,w*.17,.46),(1,x0+w*.80,.75,w*.09,.22),(-1,x0+w*.80,.38,w*.15,.44),(-1,x0+w*.29,.14,w*.13,.24)]}[m];J={}
    def keep(s,x,t):
        if abs(s)==2:return m!=2 or s*f<0 or t<.0
        q=math.floor(x/COL);j=J.setdefault((s,q),r.uniform(-.16,.16) if False else (math.sin(q*7.3+i*3.1+s)*.17))
        return not any(s==e and ((x-a)/rx)**2+((t-b)/rt)**2<1+j*2.2 for e,a,b,rx,rt in H)
    return keep
def bar(k,a,b,t,h,band,w):   # kasau murah: balok persegi tanpa bevel; w = arah lebarnya
    D_=(b-a).normalized();w=(w-D_*w.dot(D_)).normalized();u=D_.cross(w);L=(b-a).length;P=[(-1,-1),(1,-1),(1,1),(-1,1)];E_=[[q+w*x*t/2+u*y*h/2 for x,y in P] for q in(a,b)]
    for i in range(4):j=(i+1)%4;F=[E_[0][i],E_[0][j],E_[1][j],E_[1][i]];k.face('Wood',F,[k.uv('Wood',*q,band) for q in((0,.1),(0,.9),(L,.9),(L,.1))],sum(F,V())/4-(a+b)/2)
    for q,F in((-1,E_[0]),(1,E_[1])):k.face('Wood',F,[k.uv('Wood',x*.2,.5+.3*y,band) for x,y in P],D_*q)
def chip(k,c,U,N,h,g):   # batu terkuak di dinding: muka depan & empat sisi, tanpa punggung
    D_=N.cross(U).normalized();P=[(-1,-1),(1,-1),(1,1),(-1,1)];F,B=[[c+U*x*(h[0]-e)+D_*y*(h[1]-e)+N*z for x,y in P] for z,e in((h[2],.07),(-h[2],0))];quad(k,g,F,N)
    for i in range(4):j=(i+1)%4;Q=[F[i],F[j],B[j],B[i]];quad(k,g,Q,sum(Q,V())/4-c)
def rafters(k,p,keep,seed=0,step=4.0):   # rangka atap: balok bubungan, kasau tiap 4 stud; sebagian patah di dalam lubang
    r=random.Random(seed);o,X,Z_=p['o'],p['X'],p['Z'];c=o+UP*p['yr'];x0,x1,h0,h1=p['x0'],p['x1'],p.get('h0',0),p.get('h1',0);bar(k,c+X*(x0+h0+.5)-UP*.75,c+X*(x1-h1-.5)-UP*.75,.6,1.0,5,Z_)
    def one(at,x,s,t0,brk):
        t1=.985
        gone=[t for t in(.1,.25,.4,.55,.7,.85) if t>t0 and not keep(s,x,t)]
        if gone and brk:t1=min(gone)+r.uniform(.05,.25)
        if t1-t0>.12 and any(not keep(s,x+e,t) for e in(-1.6,0,1.6) for t in(.1,.25,.4,.55,.7,.85) if t>t0):bar(k,at(t0+.02),at(t1),.5,.5,6 if gone and r.random()<.6 else 5,X if abs(s)==1 else Z_)   # hanya yang tampak dari lubang
    n=max(3,round((x1-x0-1.6)/step))
    for s,z,ye in((-1,p['z0'],p['y0']),(1,p['z1'],p['y1'])):
        dn=Z_*s*z+UP*(ye-p['yr']);N=X.cross(dn).normalized();N=N if N.y>0 else -N
        for j in range(n):
            x=x0+1.9+(x1-x0-3.8)*j/(n-1);t0=max(0,(x0+h0-x)/h0 if h0 else 0,(x-x1+h1)/h1 if h1 else 0);one(lambda t:c+X*x+dn*t-N*.36,x,s,t0,r.random()<.3)
        for t in(.36,.70):   # reng: tampak melintang di dalam lubang
            xs=[x0+1.5+(x1-x0-3)*j/12 for j in range(13)];xs=[x for x in xs if not keep(s,x,t)]
            if len(xs)>1:bar(k,c+X*(min(xs)-.8)+dn*t-N*.1,c+X*(max(xs)+.8)+dn*t-N*.1,.4,.22,5,dn)
    for s,x,h in((-1,x0,h0),(1,x1,h1)):
        if not h:continue
        dn=X*s*h+UP*(p['y0']-p['yr']);N=Z_.cross(dn).normalized();N=N if N.y>0 else -N;q=c+X*(x-s*h)
        for z in(-.5,0,.5):one(lambda t:q+Z_*z*p['z1']+dn*t-N*.36,z*p['z1'],2*s,abs(z),False)
        for z in(-p['z0'],p['z1']):bar(k,q-UP*.55,c+X*x+Z_*z+UP*(p['y0']-p['yr']-.45),.55,.6,5,X)
class Kosong:   # menerima gambar shell() tanpa membuat mesh; yang dipakai hanya garis puncak dindingnya
    def __init__(s):s.r=random.Random(1)
    def __getattr__(s,n):return lambda *a,**k:(0,0)
def seal():   # bilah plester menutup celah antara puncak dinding dan sisi bawah atap
    k=ks('Seal')
    for s in spec():
        for (ri,nx,nz),(c,N,A,L,T) in shell(Kosong(),s).items():
            for (u0,y0),(u1,y1) in zip(T,T[1:]):
                P=[c+A*u0+UP*(y0-.12),c+A*u1+UP*(y1-.12),c+A*u1+UP*(y1+.47),c+A*u0+UP*(y0+.47)]
                quad(k,s['wall'],[p-N*.22 for p in P],N);quad(k,s['wall'],[p-N*.32 for p in P],-N)
def jobs():   # semua atap: (kunci, bahan, bidang, keep)
    J=[]
    for s in spec():
        for j,p in enumerate(s['roofs']):
            i=s['i'];K_=hole(i+j*3,p['x0'],p['x1'])
            if s['kind']=='cross' and j==1:c=lambda s,x,t:True;K_=c
            if s['kind']=='hip' or p.get('h0'):K0=K_;K_=(lambda K0:lambda s,x,t:True if abs(s)==2 else K0(s,x,t))(K0)
            J.append((i,j,s['roof'],p,K_,s))
    return J
def onroof(p,s,x,t,h):   # titik di atas bidang atap
    dn=p['Z']*s*p['z1' if s>0 else 'z0']+UP*(p['y1' if s>0 else 'y0']-p['yr']);N=p['X'].cross(dn).normalized();N=N if N.y>0 else -N;return p['o']+UP*p['yr']+p['X']*x+dn*t+N*h,dn.normalized(),N
def belfry(k,ruin):
    R,(c,X,Z_,hw,hd,rise)=hallroof();keep=lambda j,x,t:not((j==1 and ((x+2.2)/5.2)**2+((t-.52)/.42)**2<1) or (j==0 and ((x-4.4)/4.6)**2+((t-.66)/.36)**2<1) or (j==3 and ((x-1)/2.4)**2+((t-.7)/.2)**2<1))
    if ruin:pyramid(k,'Slate',c,X,Z_,hw,hd,rise,keep)
    else:
        pyramid(k,'Slate',c,X,Z_,hw,hd,rise,keep);nk=lambda j,x,t:not keep(j,x,t)
        for j,(N,A) in enumerate(SIDES(X,Z_)):rplane(k,'Hull' if j!=3 else 'Roof',c+UP*rise,A,N*hw-UP*rise,0,0,-hw,hw,lambda x,t,j=j:nk(j,x,t),(0,0))
        for a in(-1,1):
            for e in(-1,1):
                if not(keep(0 if e<0 else 2,a*hw*.5,.5) and keep(1 if a>0 else 3,e*hd*.5,.5)):k.beam(c+UP*(rise+.5),c+X*a*hw+Z_*e*hd+UP*.55,.9,.5,2,'Hull',w=UP,ch=.1)
    for a in(-1,1):
        for e in(-1,1):bar(k,c+UP*(rise-.8),c+X*a*(hw-.4)+Z_*e*(hd-.4)-UP*.25,.6,.7,5,X)
    for j,(N,A) in enumerate(SIDES(X,Z_)):
        for u in(-.45,0,.45):bar(k,c+UP*(rise*(1-abs(u)*1.05)-.7)+N*hw*abs(u)*1.02+A*u*hw,c+N*(hw-.3)+A*u*hw-UP*.3,.45,.45,6 if u else 5,A)
def duduk(c,N,A,w,h,off,gap):   # jarak dari titik dinding supaya duduk tepat di atas apa pun yang menonjol di situ (kaki batu, lis)
    z_=[]
    for x_ in range(-4,5) if BASE_ else ():
        for y_ in range(-4,7):
            if x_*x_+y_*y_>30:continue
            q_=c+A*x_*w*.14+UP*y_*h*.13;h_=BASE_.ray_cast(q_+N*.42,-N,.9)
            if h_[0] is not None and h_[1].dot(N)>.9:z_.append((h_[0]-c).dot(N))
    return max(z_)+gap if z_ else off
def damage():   # bekas ledakan di dinding: jelaga pecah, lubang plester, batu yang terkuak
    k=ks('Blast');r=random.Random(4)
    for i,(c,N,A,w,h,b) in enumerate(scars()):
        plank=b['Name']=='HouseWall' and SPEC_[id(b)]['wall']=='Hull';off=.42 if plank else .13;w,h=max(w,4.2),max(h,3.6);wall=b['Name'].startswith('Wall')
        n=11;big=1.22 if wall else 1.;w*=big;h*=big;S_=[r.uniform(.84,1.10) for _ in range(n)];ph=r.uniform(0,1);tilt=r.uniform(-.35,.35)   # jelaga naik ke atas seperti lidah api, plester lepas, inti gelap
        def star(R0,R1,off,up=0):return [c+N*off+(A*math.cos(6.2832*q/n+ph)*R0+UP*(math.sin(6.2832*q/n+ph)*R1*(1+up*max(0,math.sin(6.2832*q/n+ph)))))*S_[(q*5)%n if up else q]*(1.04 if q%2 else .95)+A*tilt*max(0,math.sin(6.2832*q/n+ph))*R1*up for q in range(n)]
        def patch(g,P,back):
            quad(k,g,P,N)
            for p,q in zip(P,P[1:]+P[:1]) if back else ():quad(k,g,[p,q,q-N*back,p-N*back],(p+q)/2-c)
        off=duduk(c,N,A,w,h,off,.115);bot=24.05-c.y if b['Name']=='TownHall' and c.y>23.4 else -99   # di balai: berhenti di atas lis batunya
        top=b['Position'][1]+b['Size'][1]-c.y-(.6 if wall else 1.2);pj=lambda P:[p+UP*max(0,bot-(p.y-c.y)) for p in P];patch('Soot',pj([p-UP*max(0,p.y-c.y-top) for p in star(w*.60,h*.52,off,.55)]),.3 if off>.24 else 0)
        if not wall:patch('Stone' if not plank else 'Hull',pj(star(w*.40,h*.38,off+.12)),.12)
        patch('Char',pj(star(w*.29,h*.28,off+.24)),0)
        for q in range(5 if wall else 4):   # batu / papan patah di tepi lubang
            a=q*1.2566*(1 if wall else 1.25)+r.uniform(-.45,.45);f_=r.uniform(.9,1.3);u,v=math.cos(a)*w*.27*f_,max(math.sin(a)*h*.26*f_,bot+.5)
            if plank:k.box(c+A*u*1.1+UP*v+N*(off+.36),UP+A*r.uniform(-.2,.2),A,r.uniform(1.,1.9),.8,.26,r.choice((1,2,5)),'Hull',ch=.04)
            else:chip(k,c+A*u+UP*v+N*(off+.16+.05*(q%3)),(A+UP*r.uniform(-.35,.35)).normalized(),N,(r.uniform(.45,1.0),r.uniform(.28,.5),.3),'Stone' if q%3 else 'StoneDark')
def ruin():
    k=ks('Roofs')
    for i,j,g,p,K_,s in jobs():gableroof(k,g,p,K_);rafters(k,p,K_,i*5+j)
    R,_=hallroof();KH=hole(1,R['x0'],R['x1'],True);K1=lambda s,x,t:True if abs(s)==2 else KH(s,x,t);gableroof(k,'Slate',R,K1);rafters(k,R,K1,77);belfry(k,True);damage();r=random.Random(12);k=ks('Debris');n=0
    for b in RUINPLAN:
        if b['Name']!='Rubble':continue
        n+=1;p=V(b['Position']);y=max(floor(p.x,p.z),p.y+.25);p.y=y;s=b['Size'][0]/1.6;R_=rot(b.get('Yaw'));X=R_@V((1,0,0));Z_=R_@V((0,0,1))
        if n%3==1:
            cobble(k,p,s*.52,s*.30,r,'Stone');n%4==1 and cobble(k,p+X*s*.8,s*.3,s*.2,r,'Stone')
        elif n%3==2:   # pecahan genting
            for q in range(2):a=r.uniform(0,3);D_=V((math.cos(a),.12*(q-1),math.sin(a)));c=p+X*r.uniform(-1,1)*s*.6+Z_*r.uniform(-1,1)*s*.5+UP*(.16+.13*q);brick(k,c,D_,D_.cross(UP).normalized(),(.85,.11,.6),('Roof','RoofOld')[q%2],True)
        else:
            bar(k,p-X*s*.9+UP*.15,p+X*s*.8+Z_*.4+UP*.75,.55,.5,6,Z_);bar(k,p-X*s*.5-Z_*s*.4+UP*.2,p+X*s*.6+Z_*s*.5+UP*.3,.8,.26,5,Z_)
    C_=[b for b in RUINPLAN if b['Name']=='Cart' and b['Size'][0]==5]
    for q,b in enumerate(C_):cart(k,b,q)
def cart(k,b,i):   # gerobak terguling di atas sisinya, muatannya tumpah
    p=V(b['Position']);y=max(floor(p.x,p.z),.8);R_=rot(b.get('Yaw'));s=1 if i%2 else -1;M=R_@Matrix.Rotation(math.radians(s*157),3,'Z')@Matrix.Rotation(math.radians(6),3,'X');o=V((p.x,y+1.9,p.z));W=lambda x,y,z:o+M@V((x,y,z));X,Y,Z_=M@V((1,0,0)),M@V((0,1,0)),M@V((0,0,1))
    for q in range(4):k.box(W((q-1.5)*1.08,0,0),Z_,X,7.2,1.0,.34,(1,2,7,1)[q],'Hull',ch=.05)
    for e in(-1,1):
        k.box(W(e*2.15,.9,0),Z_,Y,7.4,1.5,.3,2,'Hull',ch=.05);k.beam(W(e*1.6,-.35,-3.4),W(e*1.2,-.1,-8.2),.42,.42,5,'Wood')
    k.box(W(0,.9,3.6),X,Y,4.2,1.5,.3,1,'Hull',ch=.05);k.beam(W(-2.9,-.6,.8),W(2.9,-.6,.8),.5,.5,5,'Wood')
    for e in(-1,1):
        m=8;c=W(e*2.75,-.6,.8);P=[(Y*math.cos(6.2832*j/m)+Z_*math.sin(6.2832*j/m)) for j in range(m)]
        for j in range(m):k.beam(c+P[j]*1.85,c+P[(j+1)%m]*1.85,(.42,.66)[j%2],.36,5,'Wood',w=X)
        for j in range(0,m//2,1):
            if j%2==0:k.beam(c-P[j]*1.8,c+P[j]*1.8,.3,.22+.05*j,6,'Wood',w=X)
        k.box(c,X,Y,.7,.7,.7,6,'Wood',ch=.1)
    r=random.Random(i);D_=X*(-s);D_.y=0;D_=D_.normalized()
    for q in range(2):c=V((p.x,0,p.z))+D_*r.uniform(-4.6,-2.6)+Z_*r.uniform(-3,3);c.y=max(floor(c.x,c.z),.8);k.box(c+UP*.42,(R_@V((1,0,0))),R_@V((0,0,1)),r.uniform(1.2,1.7),1.0,.95,(CREAM,OCHRE)[q%2],'Canvas',ch=.28)
def boards(k,c,N,A,w,h,off,r,style):   # papan tambalan dipaku melintang
    n=max(3,round(h/1.15))
    for q in range(n):y=((q+.5)/n-.5)*h;t=r.uniform(-.05,.05);D_=(A+UP*t).normalized();k.box(c+UP*y+A*r.uniform(-.3,.3)+N*(off+.18+.12*(q%2)),D_,UP,w*r.uniform(.92,1.12),h/n-.07,.3,r.choice((1,2,2,3,7)),'Hull',ch=.05)
    for e in(-1,1)[:1 if style else 2]:k.box(c+A*e*w*.32+N*(off+.62),UP,A,h+.5,.7,.28,5,'Hull',ch=.04)
    if style:k.beam(c-A*w*.42-UP*h*.4+N*(off+.64),c+A*w*.42+UP*h*.4+N*(off+.64),.7,.26,5,'Hull',w=UP)
def tarp(k,p,s,x,t0,t1,w,band):   # terpal diikat di atas genting
    f=lambda u,t,h:onroof(p,s,x+u,t,h)[0];_,D_,N=onroof(p,s,x,t0,0);T=[t0+(t1-t0)*q/3 for q in range(4)]
    for a,b in zip(T,T[1:]):
        for u0,u1 in((-w/2,0),(0,w/2)):h=lambda u,t:1.02+.12*math.sin(u*2+t*9);flat(k,[f(u0,a,h(u0,a)),f(u1,a,h(u1,a)),f(u1,b,h(u1,b)),f(u0,b,h(u0,b))],band,N)
    for t in(t0+.02,t1-.02):k.beam(f(-w/2-.5,t,1.3),f(w/2+.5,t,1.3),.4,.26,5,'Hull',w=D_)
def rebuilt():
    k=ks('Roofs');r=random.Random(21);J=jobs();R,_=hallroof();KH=hole(1,R['x0'],R['x1'],True);J.append((90,0,'Slate',R,(lambda s,x,t:True if abs(s)==2 else KH(s,x,t)),None))
    for i,j,g,p,K_,s in J:
        g2=('Hull' if i%3==1 else 'RoofOld' if g=='Roof' else 'Roof' if g=='RoofOld' else 'Hull') if g!='Hull' else 'RoofOld'
        gableroof(k,g,p,K_,rk=None);gableroof(k,g2,p,lambda s,x,t,K_=K_:not K_(s,x,t),rk=lambda *a:False)
        k.beam(p['o']+UP*(p['yr']-.75)+p['X']*(p['x0']+p.get('h0',0)+.5),p['o']+UP*(p['yr']-.75)+p['X']*(p['x1']-p.get('h1',0)-.5),.6,1.0,5,'Wood')
        if i%3==0 and j==0:w=min(6.4,(p['x1']-p['x0'])*.28);tarp(k,p,1 if i%2 else -1,(p['x0']+p['x1'])/2+(1 if i%4<2 else -1)*(p['x1']-p['x0'])*.2,.3,.82,w,(CREAM,BLUE,CREAM,OCHRE)[i%4])
        if i%4==1:   # papan panjang memperkuat lereng yang diperbaiki
            q=lambda u,t:onroof(p,1,(p['x0']+p['x1'])/2+u,t,1.0)[0];k.beam(q(-3.6,.72),q(3.4,.70),.95,.3,2,'Hull',w=p['Z']);k.beam(q(-2.6,.44),q(3.9,.46),.95,.3,3,'Hull',w=p['Z'])
    belfry(k,False);k=ks('Patches')
    for i,(c,N,A,w,h,b) in enumerate(scars()):
        plank=b['Name']=='HouseWall' and SPEC_[id(b)]['wall']=='Hull';off=.42 if plank else .08;w,h=max(w,4.2),max(h,3.6)
        off=duduk(c,N,A,w*.8,h*.8,off,.0);boards(k,c,N,A,w*.92,h*.86,off,r,i%2)
    scaffold();stalls();lines()
def scaffold():
    k=ks('Works')
    for b in NEWPLAN:
        if b['Name']!='Scaffold':continue
        W,X,Z_,w,h,d=frame(b)
        if h>5:k.beam(W(0,-.3,0),W(0,h+2.6,0),.8,.8,5,'Wood',ch=.08)
        else:
            planking(k,W,X,Z_,w+.6,d,h,.35,1.0,False);n=b['Position'][1];s=1 if (W(0,0,0)-V((.3,0,-2))).dot(X)>0 else -1
            for z in(-5,5):k.beam(W(-s*2.2,-.35,z+.5),W(s*1.7,-.35,z+.5),.45,.5,6,'Wood')
            k.beam(W(s*.6,3.2,-6),W(s*.6,3.2,6),.36,.36,5,'Wood');k.beam(W(s*.75,.5,-5),W(s*.75,8.6,5) if round(n)%2 else W(s*.75,8.6,4.6),.34,.3,6,'Wood')
            ladder(k,W(-s*.4,.2-9.0,3.4 if round(n)%2 else -3.4),W(-s*.4,1.8,1.6 if round(n)%2 else -1.6),X,1.5)
    b=[b for b in NEWPLAN if b['Name']=='Scaffold' and b['Size'][1]<5][3];W,X,Z_,w,h,d=frame(b);k.box(W(0,h+.7,3.5),X,Z_,1.9,2.4,1.2,2,'Hull',ch=.06);k.box(W(.1,h+.55,-3),X,Z_,1.5,2.0,.9,CREAM,'Canvas',ch=.2)
def stalls():
    k=ks('Market');T=[b for b in NEWPLAN if b['Name']=='Stall' and b['Size'][0]==9]
    for i,b in enumerate(T):
        W,X,Z_,w,h,d=frame(b);r=random.Random(i);f=1 if Z_.dot(W(0,0,0))>0 else -1;gy=floor(b['Position'][0],b['Position'][2])-b['Position'][1];band=(BLUE,OCHRE,RED,BLUE,OCHRE,RED)[i]
        k.box(W(0,h,0),X,Z_,w+.3,d+.3,.34,2,'Hull',ch=.06)
        for q in range(5):k.box(W((q-2)*w/5,h*.5,f*(d/2-.25)),UP,X,h-.4,w/5-.08,.3,(1,2,7,1,2)[q],'Hull',ch=.05)
        for e in(-1,1):k.box(W(e*(w/2-.2),h*.5,0),UP,Z_,h-.4,d-.8,.3,1,'Hull',ch=.05)
        for a in(-1,1):
            for c in(-1,1):k.beam(W(a*4.2,gy-.2,c*1.9),W(a*4.2,9.0-.45*(c*f>0),c*1.9),.5,.5,5,'Wood')
        n=6;M=lambda t:(-f*2.9+f*6.4*t,9.55-1.35*t-.4*math.sin(math.pi*t))
        for q in range(n):
            x0,x1=-5.2+10.4*q/n,-5.2+10.4*(q+1)/n;g=band if q%2 else CREAM
            for t0,t1 in((0,.5),(.5,1)):(z0,y0),(z1,y1)=M(t0),M(t1);flat(k,[W(x0,y0,z0),W(x1,y0,z0),W(x1,y1,z1),W(x0,y1,z1)],g,UP)
            z,y=M(1);flat(k,[W(x0,y,z),W(x1,y,z),W(x1,y-1,z+f*.1),W(x0,y-1,z+f*.1)],g,Z_*f)
        for q in range(3):   # keranjang & dagangan
            c=W((q-1)*2.8,h+.55,0);k.box(c,X,Z_,2.1,2.2,.8,(6,2,1)[q],'Hull',ch=.08)
            for m in range(5):
                a=m*1.257;v=c+(X*math.cos(a)+Z_*math.sin(a))*.55*(m>0)+UP*(.62+.1*(m==0))
                if (i+q)%3==0:k.lathe(tuple(v),[(0,-.4),(.4,0),(0,.4)],6,OCHRE,'Canvas')
                elif (i+q)%3==1:k.box(v,X*math.cos(a)+Z_*math.sin(a),UP,1.3,.5,.3,BLUE,'Canvas',ch=.08)
                elif m<3:k.box(v,X,Z_,1.8,.5,.5,(RED,CREAM,BLUE)[m],'Canvas',ch=.14)
def lines():   # jemuran & umbul-umbul di antara rumah, di atas kepala
    k=ks('Lines');S=spec();r=random.Random(6)
    for i,j in((0,1),(3,4),(6,7),(9,10),(12,13),(15,16),(4,5)):
        a,b=S[i],S[j];P=[min((s['loc'](e*(s['w']/2),s['h']-1.5,s['d']/2+.35) for e in(-1,1)),key=lambda q:(q-V(o['b']['Position'])).length) for s,o in((a,b),(b,a))];p,q=P;L=(q-p).length;D_=(q-p).normalized();S_=D_.cross(UP).normalized();sag=.05*L;f=lambda t:p.lerp(q,t)-UP*4*sag*t*(1-t)
        rope(k,p,q,sag,.1);n=int(L/2.6);wash=(i%2==0)
        for m in range(1,n):
            t=m/n;c=f(t)
            if wash:
                if r.random()<.2:continue
                w,h=r.uniform(1.2,1.9),r.uniform(1.8,2.6);flat(k,[c-D_*w/2,c+D_*w/2,c+D_*w/2-UP*h,c-D_*w/2-UP*h],r.choice((CREAM,CREAM,BLUE,RED,OCHRE)),S_)
            else:
                for e in(-1,1):k.face('Canvas',[c-D_*.7+S_*e*.06,c+D_*.7+S_*e*.06,c-UP*1.7+S_*e*.06],[cuv((RED,CREAM,BLUE,OCHRE)[m%4],0,.1),cuv((RED,CREAM,BLUE,OCHRE)[m%4],1.4,.1),cuv((RED,CREAM,BLUE,OCHRE)[m%4],.7,.8)],S_*e)
BASE_=None
def dress():
    global SPEC_;SPEC_={id(s['b']):s for s in spec()};seal();(ruin if KIND=='Ruin' else rebuilt)()
if ALONE:
    pair();base=[]
    with bpy.data.libraries.load(f'{OUT}/IslandHavenbrook.blend') as(a,b):b.objects=list(a.objects)
    for o in b.objects:
        if o.type=='MESH':bpy.context.scene.collection.objects.link(o);base.append(o)
    V_,F_=[],[]
    for o in base:n_=len(V_);V_+=[(q.x,q.z,-q.y) for q in(o.matrix_world@v.co for v in o.data.vertices)];F_+=[[n_+i for i in p.vertices] for p in o.data.polygons]
    from mathutils.bvhtree import BVHTree as T_
    BASE_=T_.FromPolygons(V_,F_);old=set(base);dress()
    for k in list(KS.values()):k.done()
    mine=[o for o in bpy.context.scene.objects if o.type=='MESH' and o not in old];tri_=lambda O:sum(tri(o) for o in O);print('WUJUD',KIND,tri_(mine),'segitiga',len(mine),'mesh sebelum disatukan')
    G={}
    for o in mine:G.setdefault(o.name.rsplit('_',1)[1].split('.')[0],[]).append(o)
    out=[]
    for g,L in G.items():
        q=0
        while L:
            T_=[];s=0
            while L and (not T_ or s+tri(L[0])<19000):s+=tri(L[0]);T_.append(L.pop(0))
            bpy.ops.object.select_all(action='DESELECT')
            for o in T_:o.select_set(True)
            bpy.context.view_layer.objects.active=T_[0]
            if len(T_)>1:bpy.ops.object.join()
            T_[0].name=T_[0].data.name=f'{KIND}{"BCD"[q-1] if q else ""}_{g}';out.append(T_[0]);q+=1
    bpy.context.view_layer.update();i_=SRC_.index("C=luau_config.load(CONF+'/IslandPlansConfig.luau')");exec(open(f'{AV[1]}/zfight.py',encoding='utf8').read());exec(SRC_[i_:SRC_.index("for f in globals().get('BUILT'",i_)])   # inti yang terlihat, sama dengan pulau dasar
    zfind0,own_=zfind,{o.name for o in base}|{q[0] for q in BOX}
    def zfind(*a,**k):return [r for r in zfind0(*a,**k) if not(r[0] in own_ and r[1] in own_)]   # dasar lawan dasar sudah diperiksa sendiri; atap di atasnya hanya mengecoh hitungan "di luar benda"
    g_=dict(globals());exec(open(f'{AV[1]}/znudge.py',encoding='utf8').read(),g_);g_['settle'](out,rounds=14,fixed=base);g_['settle'](out,rounds=6,fixed=base);exec(open(f'{AV[1]}/zfinish.py',encoding='utf8').read(),g_);g_['finish'](out,base,boxes=BOX)
    bad=zcheck(out+base,BOX,stop=False);exec(open(f'{AV[1]}/see_through.py',encoding='utf8').read());bad=see_through(out+base,BOX,sealed=[game_box('ruang',*q) for q in solid('HouseWall','TownHall','WallTower','WallOuter','WallInner')]) or bad
    I_=info(out);json.dump(I_,open(f'{SCR}/Havenbrook{KIND}.json','w'));print('WUJUD',KIND,sum(q['tris'] for q in I_.values()),len(I_),{a:b['tris'] for a,b in I_.items()});print('ACUAN',{a:b['center'] for a,b in I_.items()});print('BAHAN',sorted(G))
    if bad or CHECK_:sys.exit('PEMERIKSAAN '+('GAGAL' if bad else 'LOLOS'))
    for o in list(bpy.data.objects):
        if o not in out:bpy.data.objects.remove(o)
    for _ in range(3):bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/IslandHavenbrook{KIND}.blend')
    for m in bpy.data.materials:
        if m.use_nodes:
            for n in [n for n in m.node_tree.nodes if n.type in('TEX_IMAGE','NORMAL_MAP')]:m.node_tree.nodes.remove(n)
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/IslandHavenbrook{KIND}.glb',export_format='GLB',export_apply=True,export_tangents=False);print('PEMERIKSAAN LOLOS')
