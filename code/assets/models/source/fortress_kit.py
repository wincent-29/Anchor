# Potongan kit Fortress: balok batu, kulit tembok, pagar bergerigi, undakan, lis, tiang, atap, lentera, panji, portal.
# Di-exec oleh fortress.py sesudah common.py + parts.py. Semua ukuran tempat datang dari pemanggilnya.
SKIN,TOP,SC=.12,.02,16.   # tebal kulit di luar kolisi, lantai di atas kolisi, stud per ubin tekstur batu
KS={}
def ks(c):
    if c not in KS:KS[c]=K(c,len(KS)+7)
    return KS[c]
def rot(yaw):return Matrix.Rotation(math.radians(yaw or 0),3,'Y')
def stone(k,c,R,h,ch=.2,g='Rock',sc=26.,base=True):   # balok berbevel; c pusat, R putaran, h setengah ukuran; base=False: alas tertanam dibuang
    n=len(k.f[g]); block(k,g,-h[0],h[0],-h[1],h[1],-h[2],h[2],0,ch,sc); c=V(c)
    k.f[g][n:]=[([R@p+c for p in q],u,s) for q,u,s in k.f[g][n:] if base or max(p.y for p in q)>ch-h[1]+.01]
def rb(k,x0,x1,y0,y1,z0,z1,ch=.2,base=True):stone(k,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),Matrix.Identity(3),(abs(x1-x0)/2,abs(y1-y0)/2,abs(z1-z0)/2),ch,base=base)
def skin(k,b,bottom=False,top='FortPaving',side='FortStone',ymin=-.6,lift=0,cut=''):   # cut: sumbu lokal yang ujungnya diapit kulit tembok lain
      # kulit batu di sekeliling balok layout
    R=rot(b.get('Yaw'));p=V(b['Position']);s=b['Size'];hx,hz=s[0]/2+(-SKIN if 'x' in cut else SKIN),s[2]/2+(-SKIN if 'z' in cut else SKIN);y0=max(p.y,ymin)-(SKIN if bottom else 0);y1=p.y+s[1]+TOP+lift
    X,Z=R@V((1,0,0)),R@V((0,0,1));o=V((p.x,0,p.z))
    for n,a,hn,ha,ax in((X,Z,hx,hz,'x'),(-X,Z,hx,hz,'x'),(Z,X,hz,hx,'z'),(-Z,X,hz,hx,'z')):
        if ax in cut:continue
        q=[o+n*hn+a*(t*ha)+V((0,y,0)) for t,y in((-1,y0),(1,y0),(1,y1),(-1,y1))]
        k.face(side,q,[(v.dot(a)/SC,v.y/SC) for v in q],n)
    for y,n,ok,g in((y1,1,True,top),(y0,-1,bottom,side)):
        if ok:
            q=[o+X*(i*hx)+Z*(j*hz)+V((0,y,0)) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))];k.face(g,q,[(v.x/SC,v.z/SC) for v in q],V((0,n,0)))
def parapet(k,names,test):   # pagar bergerigi
    for n in names:
        for b in BL[n]:
            for i in range(int(b.get('Count',1))):
                p=V(b['Position'])+V(b.get('Step',(0,0,0)))*i
                if not test(p):continue
                s=b['Size'];e,t=(.24,.0) if n=='Lip' else (.35,.06)
                stone(k,p+V((0,s[1]/2,0)),rot(b.get('Yaw')),(s[0]/2+(0 if n=='Lip' and s[0]>s[2] else e),s[1]/2+t,s[2]/2+(0 if n=='Lip' and s[2]>s[0] else e)),.14 if n=='Lip' else .22)
def stairs(k,b,edge=.9,riser=.72):   # undakan di atas tanjakan; tinggi rata-ratanya sama dengan kolisinya
    R=rot(b.get('Yaw'));o=V(b['Position']);W,H,L=b['Size'];n=round(H/riser);r,d=H/n,L/n;hw=W/2+.02;f=lambda x,y,z:R@V((x,y,z))+o
    def quad(g,q,out,uv):k.face(g,[f(*p) for p in q],uv,R@V(out))
    for i in range(n):
        z0,z1=-L/2+i*d,-L/2+(i+1)*d;y=(i+.5)*r;yp=max(0,y-r);u=k.r.uniform(0,9)
        quad('Rock',[(-hw,y,z0-.24),(hw,y,z0-.24),(hw,y,z1),(-hw,y,z1)],(0,1,0),[(u+a*W/26,u*3+c/26) for a,c in((0,0),(1,0),(1,d),(0,d))])
        quad('Rock',[(-hw,y,z0-.24),(hw,y,z0-.24),(hw,y-.26,z0-.24),(-hw,y-.26,z0-.24)],(0,0,-1),[(u+a*W/26,u+c/26) for a,c in((0,.26),(1,.26),(1,0),(0,0))])
        quad('FortStone',[(-hw,yp-.02,z0),(hw,yp-.02,z0),(hw,y-.1,z0),(-hw,y-.1,z0)],(0,0,-1),[(a*W/SC+u,c/SC+.2) for a,c in((0,0),(1,0),(1,r),(0,r))])
        for s in(-1,1):quad('FortStone',[(s*hw,0,z0),(s*hw,0,z1),(s*hw,y,z1),(s*hw,y,z0)],(s,0,0),[(q/SC,c/SC) for q,c in((z0,0),(z1,0),(z1,y),(z0,y))])
    a=math.atan2(H,L);M=R@Matrix.Rotation(-a,3,'X')
    for s in(-1,1):stone(k,f(s*(W/2-edge/2+.26),H/2+.12,0),M,(edge/2,.42,math.hypot(H,L)/2-.1),.12)
def course(k,ax,a0,a1,at,y,h,out,n=None):   # lis batu mendatar
    n=n or max(1,round((a1-a0)/16))
    for i in range(n):
        a,b=a0+(a1-a0)*i/n+.03,a0+(a1-a0)*(i+1)/n-.03;w=out/2+SKIN
        rb(k,*((a,b,y,y+h,at-w,at+w) if ax=='x' else (at-w,at+w,y,y+h,a,b)),.12)
def band(k,x0,x1,z0,z1,y,h=.7,out=.4,skip=''):   # lis keliling
    for m,ax,a0,a1,at,s in(('n','x',x0,x1,z0,-1),('s','x',x0,x1,z1,1),('w','z',z0,z1,x0,-1),('e','z',z0,z1,x1,1)):
        if m not in skip:course(k,ax,*((a0-out,a1+out) if ax=='x' else (a0+SKIN,a1-SKIN)),at+s*out/2,y,h,out)   # sisi z berhenti di antara sisi x
def pilaster(k,ax,at,s,a,y0,y1):   # tiang tembok: s = arah keluar
    for w,d,u,v in((2.4,.75,y0,y1),(3.4,1.15,y0,y0+1.9)):
        lo,hi=sorted((at,at+s*d));rb(k,*((a-w/2,a+w/2,u,v,lo,hi) if ax=='x' else (lo,hi,u,v,a-w/2,a+w/2)),.2,False)
def wlamp(k,p,out,s=.85,light=1,drop=1.7):   # lentera lengan di dinding
    p,out=V(p),V(out);q=p+out*1.5;k.beam(p-out*.2,q+out*.25,.34,.34,IRON,'Metal');k.beam(p+V((0,-1.1,0)),p+out*1.1,.12,.12,IRON,'Metal')
    cage(k,q.x,q.y-drop,q.z,s);k.beam(q+V((0,-drop+1.3*s,0)),q,.14,.14,IRON,'Metal');LAMP.append([q.x,q.y-drop,q.z,s,light])
def cap(k,x0,x1,z0,z1,y,h,ridge=0,over=1.0,row=1.7):   # atap limas / limasan bergenteng
    ex0,ex1,ez0,ez1=x0-over,x1+over,z0-over,z1+over;cx,cz=(x0+x1)/2,(z0+z1)/2
    alongx=(x1-x0)>=(z1-z0);r=ridge/2;tx=(cx-r,cx+r,cz,cz) if alongx else (cx,cx,cz-r,cz+r)
    run=min(ex1-ex0,ez1-ez0)/2;n=max(2,round(math.hypot(run,h)/row))
    def ring(t,o=0,dy=0):
        a=[ex0+(tx[0]-ex0)*t-o,ex1+(tx[1]-ex1)*t+o,ez0+(tx[2]-ez0)*t-o,ez1+(tx[3]-ez1)*t+o];Y=y+h*t+dy
        return [V((a[0],Y,a[2])),V((a[1],Y,a[2])),V((a[1],Y,a[3])),V((a[0],Y,a[3]))]
    N=[V((0,0,-1)),V((1,0,0)),V((0,0,1)),V((-1,0,0))]
    for i in range(n):
        A,B,C=ring(i/n,.12,.16),ring((i+1)/n),ring(i/n,-.05,-.06)
        for j in range(4):
            m=(j+1)%4;ax=N[m];U=lambda p:p.dot(ax)
            q=[A[j],A[m],B[m],B[j]];uv=[k.uv('Roof',U(p)+i*.6,v,i) for p,v in zip(q,(.97,.97,.06,.06))]
            if (B[m]-B[j]).length<.02:q,uv=q[:3],uv[:3]
            k.face('Roof',q,uv,N[j]+V((0,.8,0)));q=[A[j],A[m],C[m],C[j]];k.face('Roof',q,[k.uv('Roof',U(p),.95,i) for p in q],N[j])
    q=ring(0,.1,0);k.face('Wood',q,[k.uv('Wood',p.x,.1+.8*((p.z-ez0)/(ez1-ez0)),6) for p in q],V((0,-1,0)))
    T,B=ring(1,0,.1),ring(0,.05,.2)
    for j in range(4):k.box((T[j]+B[j])/2,T[j]-B[j],(0,1,0),(T[j]-B[j]).length,.5,.5,1,'Roof',ch=.1)
    if ridge:
        e=V((.3,0,0)) if alongx else V((0,0,.3));k.beam(V((tx[0],y+h+.1,tx[2]))-e,V((tx[1],y+h+.1,tx[3]))+e,.7,.7,1,'Roof',ch=.1)
def local(parts,c,yaw,fn):   # menggambar dalam koordinat lokal lalu memutarnya ke tempatnya
    n=[{g:len(v) for g,v in k.f.items()} for k in parts];m=len(LAMP);fn();R=rot(yaw);c=V(c)
    for k,q in zip(parts,n):
        for g in k.f:k.f[g][q[g]:]=[([R@p+c for p in P],u,s) for P,u,s in k.f[g][q[g]:]]
    for L in LAMP[m:]:p=R@V(L[:3])+c;L[:3]=[p.x,p.y,p.z]
def anchor(k,x,y,z,s,color=GOLD):
    # d = tebal: goresan yang bersilangan selalu beda tebal, supaya mukanya tidak sebidang
    b=lambda p,q,t=.11,d=.3:k.beam((x+p[0]*s,y+p[1]*s,z),(x+q[0]*s,y+q[1]*s,z),t*s,d,color,'Cloth',w=(1,0,0) if abs(p[0]-q[0])<abs(p[1]-q[1]) else (0,1,0),ch=0)
    b((0,-.55),(0,.42));b((-.25,.25),(.25,.25),.11,.08)
    P=[(-.46,-.12),(-.36,-.42),(0,-.58),(.36,-.42),(.46,-.12)]
    for p,q,d in zip(P,P[1:],(.3,.08,.52,.3)):b(p,q,.13,d)
    P=[(0,.42),(.12,.54),(0,.66),(-.12,.54),(0,.42)]
    for p,q,d in zip(P,P[1:],(.08,.52,.08,.52)):b(p,q,.07,d)
def banner(k,w,h,free=False):   # panji lokal: tergantung dari y 0 ke bawah, menghadap -z
    k.box((0,.1,-.5),XA,YA,w+1,.4,.56,5,ch=.05)
    for z in(-.5,-.4):
        q=[V((-w/2,0,z)),V((w/2,0,z)),V((w/2,-h+w*.35,z)),V((0,-h,z)),V((-w/2,-h+w*.35,z))];k.face('Cloth',q,[k.uv('Cloth',p.y,.5+p.x/w*.9,RED) for p in q],V((0,0,-1 if z<-.45 else 1)))
    for s in(-1,1):k.box((s*(w/2-.22),-(h-w*.35)/2,-.62 if free else -.56),YA,XA,h-w*.35,.2,.2,GOLD,'Cloth',ch=0)
    anchor(k,0,-h*.42,-.88 if free else -.6,w*.62)   # free: dilihat juga dari belakang, jadi jangkarnya di luar kain
def portal(k,w,h,t,flags=False,both=True):   # bingkai gerbang lokal: tengah ambang, luar = -z; t = setengah tebal tembok
    for s in(-1,1) if both else(-1,):
        z=lambda a,b:sorted((s*(t+a),s*(t+b)))
        for q in(-1,1):
            rb(k,*sorted((q*(w/2+.18),q*(w/2+2))),-.3,h+.1,*z(-.1,.75),.2);rb(k,*sorted((q*(w/2+.06),q*(w/2+2.5))),-.3,1.5,*z(-.1,1.25),.2)
        rb(k,-w/2-2.7,w/2+2.7,h+.1,h+1.75,*z(-.1,1.0),.22);rb(k,-1.3,1.3,h-.15,h+2.3,*z(-.1,1.35),.22)
        for q in(-1,1):wlamp(k,(q*(w/2+1.1),h-1.2,s*(t+.7)),(0,0,s),light=1 if s<0 else 0)
    if flags:
        for q in(-1,1):local([ks('TidyFlag')],(q*(w/2+6.2),h+.6,-t),0,lambda:banner(ks('TidyFlag'),3.6,8.6))
def window(k):   # lokal: menghadap -z, dasar di y 0; daun jendela kayu tertutup
    rb(k,-2.1,2.1,-.7,0,-.75,.1,.12);rb(k,-2.1,2.1,4.4,5.2,-.6,.1,.12)
    for s in(-1,1):rb(k,*sorted((s*1.5,s*2.1)),0,4.4,-.5,.1,.1);bx(k,*sorted((s*.04,s*1.5)),.02,4.38,-.3,.05,2+(s>0))
    for y in(.8,3.4):bx(k,-1.45,1.45,y,y+.3,-.46,-.2,IRON,'Metal')
def leaf(name,w,h,broken):   # daun gerbang lokal: engsel di x 0, membentang ke +x, dasar y 0
    k=ks(name);n=round(w/1.2);r=k.r=random.Random(5);g=.08
    for i in range(n):
        a,b=g+(w-g)*i/n+.03,g+(w-g)*(i+1)/n-(.03 if i<n-1 else 0)
        t=h-.1 if not broken else h*.93 if i==0 else r.uniform(.14,.45)*h if i<n*.6 else 0
        if t:bx(k,a,b,.15,t,-.28,.28,r.randrange(5),ch=.08)
    for y in(1.1,h*.5,h-1.6):
        u=w-g if not broken else w*.45 if y<h*.4 else w*.24
        for s in(-1,1):bx(k,g,u,y-.45,y+.45,*sorted((s*.2,s*.62)),5,ch=.07);bx(k,g-.1,u*.92,y-.2,y+.2,*sorted((s*.5,s*.76)),IRON,'Metal')
        bx(k,-.3,.4,y-.35,y+.35,-.45,.45,IRON,'Metal')
    if broken:   # sisa kayu di ambang: sepotong daun yang rebah + papan patah di kedua sisi tembok
        M=rot(-24)@Matrix.Rotation(math.radians(9),3,'X');o=V((w*.62,.95,2.6));m={q:len(v) for q,v in k.f.items()}
        for i in range(3):bx(k,-1.75+i*1.2,-.63+i*1.2,-.28,.28,-2.6+r.uniform(-.5,.3),2.4+r.uniform(-.9,.4),r.randrange(5),ch=.08)
        bx(k,-1.9,1.9,.2,.62,-1.2,-.4,5,ch=.07);bx(k,-2.08,2.08,.5,.74,-1.0,-.6,IRON,'Metal')
        for q in k.f:k.f[q][m.get(q,0):]=[([M@p+o for p in P],u,t) for P,u,t in k.f[q][m.get(q,0):]]
        for x,y,z,a,l in((.36,.62,-2.2,20,4.6),(.75,.95,-3.3,-38,3.8),(.5,1.3,-2.6,74,3.2),(.3,.6,4.9,-12,4.2),(.85,.85,5.6,50,3.4)):
            d=V((math.cos(math.radians(a)),.07,math.sin(math.radians(a))))*(l*w/14);c=V((w*x,y,z));k.beam(c-d,c+d,1.0,.4,r.randrange(5),ch=.08)
        k.beam((w*.5,.4,-.9),(w*.16,h*.5,-.55),.85,.4,3,ch=.08)   # papan bersandar ke sisa daun
    if not broken:
        bx(k,g,w,.15,h-.15,-.12,.12,6)   # panel dalam: menutup celah papan
        for s in(-1,1):
            k.beam((.6,1.6,s*.35),(w-.6,h*.5-.5,s*.35),.8,.26,6);k.beam((.6,h*.5+.5,s*.35),(w-.6,h-2.1,s*.35),.8,.26,6)
            P=[V((w-.95+.42*math.cos(i*math.pi/4),h*.42+.42*math.sin(i*math.pi/4),s*.85)) for i in range(9)]
            for p,q in zip(P,P[1:]):k.beam(p,q,.14,.14,BRASS,'Metal')
def _split(P,Q,n):   # P dikurangi Q (sebidang, cembung): daftar potongan P di luar Q
    t=n.orthogonal().normalized();b=n.cross(t);out=[];eps=1e-4
    if sum((Q[i].dot(t)*Q[(i+1)%len(Q)].dot(b)-Q[(i+1)%len(Q)].dot(t)*Q[i].dot(b)) for i in range(len(Q)))<0:Q=Q[::-1]
    for i in range(len(Q)):
        a,c=Q[i],Q[(i+1)%len(Q)];m=(c-a).cross(n).normalized();f=[(p-a).dot(m) for p in P];A,B=[],[]   # m = arah keluar Q
        for j in range(len(P)):
            p,q,u,v=P[j],P[(j+1)%len(P)],f[j],f[(j+1)%len(P)]
            if u>=-eps:A.append(p)
            if u<=eps:B.append(p)
            if (u>eps and v<-eps) or (u<-eps and v>eps):x=p.lerp(q,u/(u-v));A.append(x);B.append(x)
        if max(f)>eps and len(A)>2:out.append(A)
        if min(f)>=-eps or len(B)<3:return None   # tidak bertumpuk
        P=B
    return out
def merge_flat(kits,groups=('FortStone','FortPaving')):   # kulit sebidang dengan tekstur menerus: tumpukannya dibuang satu
    L=[]
    for k in kits:
        for g in groups:
            for q,u,s in k.f.get(g,[]):n=(q[1]-q[0]).cross(q[2]-q[0]).normalized();L.append([k,g,q,u,s,n,q[0].dot(n)])
            if g in k.f:k.f[g]=[]
    for i,(k,g,q,u,s,n,d) in enumerate(L):
        P=[q]
        for k2,g2,q2,_,_,n2,d2 in L[i+1:]:
            if g2!=g or n.dot(n2)<.9999 or abs(d-d2)>.002:continue
            R=[]
            for p in P:r=_split(p,q2,n);R+=[p] if r is None else r
            P=R
        e1,e2=q[1]-q[0],q[-1]-q[0];a,b,c=e1.dot(e1),e1.dot(e2),e2.dot(e2);D=a*c-b*b
        for p in P:
            uv=[]
            for v in p:w=v-q[0];x,y=w.dot(e1),w.dot(e2);i1,i2=(c*x-b*y)/D,(a*y-b*x)/D;uv.append(tuple(u[0][z]+(u[1][z]-u[0][z])*i1+(u[-1][z]-u[0][z])*i2 for z in(0,1)))
            k.f[g].append((p,uv,s))
