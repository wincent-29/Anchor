# Helper bangunan & prop bersama (dipakai crew_hall.py dan plaza_posts.py). Di-exec setelah common.py.
# COL = kotak kolisi, LAMP = lentera, SPOT = titik NPC/stasiun; semuanya dibaca saat memasang di Studio.
COL=[];LAMP=[];SPOT={}
def col(kind,x0,x1,y0,y1,z0,z1,rx=0,rz=0):COL.append([kind]+[round(v,3) for v in((x0+x1)/2,(y0+y1)/2,(z0+z1)/2,abs(x1-x0),abs(y1-y0),abs(z1-z0),rx,rz)])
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
    rb=lambda q:r*(.8+.2*min(1,q/.35,(1-q)/.35))+.13     # gelang mengikuti lengkung tong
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
