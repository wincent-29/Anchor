# Tekstur tanaman tema Birch Meadow (musim gugur). Jalankan dari folder kerja berisi tex2/ & mist_forest_tex.py: python birch_meadow_tex.py
# BirchBark 1024: separuh kiri = kulit birch (putih hangat, garis mendatar pendek), separuh kanan = kulit oak (cokelat, alur tegak).
#   Berulang mulus ke arah v; ke arah u tiap separuh berperiode 488 piksel, jadi satu putaran batang memakai u .012-.4886 (oak + .5).
# BirchLeaf 1024 + alpha (piksel, y ke bawah). Petaknya sama dengan daftar R di birch_meadow.py:
#   baris 0-338    : rumpun daun kuning (birch) | rumpun daun oak jingga | rumpun daun merah-jingga (semak)
#   baris 344-600  : daun padat kuning | jingga | merah | (tangkai, irisan kayu / bunga krem, bunga ungu)
#   baris 608-1020 : ranting birch menjuntai | helai rumput padang | daun lanset tanaman bunga
exec(open('mist_forest_tex.py',encoding='utf8').read().split('# ---------- kulit kayu')[0])   # noise, sm, soft, out, normal
R=np.random.default_rng(19);r=random.Random(19)
# ---------- kulit kayu ----------
H_,W_=1024,488
def nz(sy,sx):   # noise berulang di petak 488 x 1024
    f=np.fft.fftfreq(H_)[:,None];g=np.fft.fftfreq(W_)[None];a=np.fft.ifft2(np.fft.fft2(R.standard_normal((H_,W_)))*np.exp(-2*np.pi**2*((f*sy)**2+(g*sx)**2))).real
    return (a-a.mean())/a.std()
def wide(a):return np.take(a,(np.arange(512)-12)%W_,axis=1)   # tepi petak diisi sambungannya sendiri supaya tidak bocor
def dashes(n,wx,wy):   # garis mendatar pendek berujung lancip, menyambung di tepi
    m=np.zeros((H_,W_));Y,X=np.mgrid[0:H_,0:W_]
    for _ in range(n):
        a,b=r.uniform(*wx),r.uniform(*wy);cx,cy=r.uniform(0,W_),r.uniform(0,H_);dx=(X-cx+W_/2)%W_-W_/2;dy=(Y-cy+H_/2)%H_-H_/2+.00045*dx**2*r.choice((-1,1));m=np.maximum(m,sm(1.15,.55,np.abs(dx/a)**1.6+(dy/b)**2)*r.uniform(.55,1))
    return m
lent=dashes(95,(14,52),(2.6,5.0));scar=dashes(7,(40,80),(9,15))*sm(-1.4,.6,nz(5,14))
peel=nz(7,60);tone=1+.022*nz(50,70)+.018*peel
B=np.array([.715,.680,.610])[None,None]*tone[...,None];B=B*(1-.10*sm(.9,2.2,nz(40,60))[...,None])+np.array([.72,.60,.47])*.10*sm(.9,2.2,nz(40,60))[...,None]
mk=np.clip(lent*.62+scar*.60,0,.70)[...,None];B=B*(1-mk)+np.array([.425,.375,.325])*mk
hb=.6+.05*peel-.30*np.clip(lent+scar,0,1)
rib=nz(75,9);fib=nz(26,2);ho=sm(-1.5,1.2,rib*.8+fib*.4);O=np.array([.455,.355,.262])[None,None]*((.84+.19*ho)*(1+.02*nz(70,70)))[...,None]
m=(sm(1.0,2.2,nz(45,32)+(1-ho)*.3)*.35)[...,None];O=O*(1-m)+np.array([.44,.42,.27])*m
out('BirchBark_Color',np.concatenate([wide(B),wide(O)],1));normal('BirchBark_Normal',np.concatenate([wide(hb),wide(ho)],1),1.5);out('BirchBark_Roughness',np.full((1024,1024),.92))
# ---------- atlas daun ----------
Q=2;N=1024*Q;F=Image.new('RGBA',(N,N),(0,0,0,0));D=ImageDraw.Draw(F)
def col_(c,t):return tuple(int(min(255,max(0,q*t))) for q in c)+(255,)
YEL=[(218,163,57),(226,174,66),(210,152,52),(219,157,53),(215,164,64)];ORA=[(194,116,50),(204,130,58),(182,106,47),(206,138,62),(190,122,56)];RED=[(174,84,50),(186,98,54),(162,75,46),(192,114,58),(170,92,52)]
OLIVE=[(124,132,66),(110,122,60),(138,142,74),(118,126,70)];HAY=[(180,150,82),(192,164,94),(166,136,72),(174,152,90),(152,140,78)]
BIRCH=[(0,0),(.10,.62),(.26,1),(.48,.80),(.74,.36),(1,0)];OAK=[(0,0),(.10,.26),(.20,.62),(.30,.40),(.44,.96),(.55,.56),(.70,.92),(.82,.48),(.93,.38),(1,0)];LANCE=[(0,.12),(.2,.7),(.45,1),(.75,.6),(1,0)]
def leaf(x,y,a,s,c,w,sh):   # dua sisi beda terang; sh = setengah garis luar daun
    ux,uy=math.cos(a),math.sin(a);P=lambda t,o:(x+ux*t*s-uy*o*s,y+uy*t*s+ux*o*s)
    for sg,t in((1,1.06),(-1,.91)):D.polygon([P(q,sg*o*w/2) for q,o in sh]+[P(1,0),P(0,0)],fill=col_(c,t))
def mat_(x0,y0,S,pal,sh,size,w,n,sprig):   # rumpun daun: tengah rapat, tepi berupa ranting terpisah dengan celah
    cx,cy=(x0+S/2)*Q,(y0+S/2)*Q;L=[]
    for i in range(sprig):
        a=2*math.pi*(i+r.uniform(-.3,.3))/sprig;l=S*r.uniform(.33,.45)*Q
        D.line([(cx,cy),(cx+math.cos(a)*l*.95,cy+math.sin(a)*l*.95)],fill=(126,96,62,255),width=3*Q)
        for j in range(9):
            t=.30+.70*j/8;sg=1 if j%2 else -1;L.append((cx+math.cos(a)*l*t,cy+math.sin(a)*l*t,a+sg*r.uniform(.5,1.1)*(1-.6*(j==8))))
    for _ in range(n):q,a=S*.27*Q*math.sqrt(r.random()),r.uniform(0,6.3);L.append((cx+math.cos(a)*q,cy+math.sin(a)*q,a+r.uniform(-1.4,1.4)))
    r.shuffle(L)
    for i in range(16):a=2.4*i;L.append((cx-math.cos(a)*size[0]*(.35+.02*i)*Q,cy-math.sin(a)*size[0]*(.35+.02*i)*Q,a+r.uniform(-.3,.3)))   # tutup pusatnya
    for i,(X,Y,a) in enumerate(L):
        s=r.uniform(*size)*Q;lim=S/2*Q-(3+size[1]*w*.32)*Q;ex,ey=X+math.cos(a)*s-cx,Y+math.sin(a)*s-cy;k=min(1,lim/max(abs(ex),abs(ey),1));leaf(cx+(X-cx)*k,cy+(Y-cy)*k,a,s*k,r.choice(pal),w,sh) if k>.75 else None
def tile(x0,y0,w_,h_,base,pal,sh,size,w,n,lo,hi):   # daun padat; petak sendiri supaya tidak meluber
    global D
    S_=Image.new('RGBA',(w_*Q,h_*Q),base+(255,));D_=D;D=ImageDraw.Draw(S_)
    for i in range(n):a=r.uniform(0,6.3);leaf(r.uniform(-20,w_+10)*Q,r.uniform(-20,h_+10)*Q,a,r.uniform(*size)*Q,col_(r.choice(pal),lo+(hi-lo)*i/n)[:3],w,sh)
    D=D_;F.paste(S_,(x0*Q,y0*Q))
mat_(2,2,336,YEL,BIRCH,(27,37),.66,170,19);mat_(343,2,336,ORA,OAK,(36,48),.60,130,17);mat_(684,2,336,RED,BIRCH,(28,39),.52,160,18)
tile(0,344,256,256,(192,138,48),YEL,BIRCH,(24,33),.66,820,.88,1.0);tile(256,344,256,256,(160,92,42),ORA,OAK,(32,43),.60,620,.88,1.0);tile(512,344,256,256,(142,66,40),RED,BIRCH,(25,35),.52,820,.88,1.0)
D.rectangle([768*Q,344*Q,896*Q-1,472*Q-1],fill=(126,130,70,255))
for i in range(8):D.line([((772+i*16)*Q,344*Q),((772+i*16)*Q,471*Q)],fill=(114,118,62,255),width=5*Q)
S_=Image.new('RGBA',(128*Q,128*Q),(170,140,100,255));d_=ImageDraw.Draw(S_)   # irisan kayu; gambar sendiri supaya tidak meluber
for i in range(64,0,-1):t=i/64*91;d_.ellipse([(64-t)*Q,(64-t)*Q,(64+t)*Q,(64+t)*Q],fill=col_((182,152,112),.94+.05*math.sin(i*1.25)))
F.paste(S_,(896*Q,344*Q))
def bloom(cx,cy,q,n,pal,mid,w):   # bunga dari atas, dua lapis mahkota
    for lay in(0,1):
        for i in range(n):a=2*math.pi*(i+lay*.5)/n+r.uniform(-.07,.07);leaf(cx*Q,cy*Q,a,q*(1-.14*lay)*r.uniform(.92,1)*Q,col_(r.choice(pal),.90+.10*lay)[:3],w,[(0,.3),(.35,.7),(.72,1),(.93,.6),(1,0)])
    for i in range(12,0,-1):t=i/12;D.ellipse([(cx-q*.27*t)*Q,(cy-q*.27*t)*Q,(cx+q*.27*t)*Q,(cy+q*.27*t)*Q],fill=col_(mid,1.05-.2*t))
bloom(832,536,59,11,[(206,192,160),(198,184,150),(212,200,172)],(186,138,52),.36);bloom(960,536,59,13,[(142,112,150),(154,124,160),(130,102,142)],(188,146,62),.30)
for i in range(8):   # ranting birch menjuntai
    X0=(18+i*31+r.uniform(-4,4))*Q;l=(.52+.44*abs(math.sin(i*2.1+.6)))*400*Q;p=r.uniform(0,6);P=[(X0+5*Q*math.sin(j*.45+p)*j/16,610*Q+l*j/18) for j in range(19)];D.line(P,fill=(128,98,66,255),width=3*Q)
    for j in range(1,19):X,Y=P[j];sg=1 if j%2 else -1;leaf(X,Y-5*Q,math.pi/2-sg*r.uniform(.35,.95),r.uniform(25,33)*Q*(1-.25*j/19),r.choice(YEL),.62,BIRCH)
for i in range(34):   # rumput padang: helai melengkung, sebagian bermalai
    t=i/34;x0=300+(i*21.7+r.uniform(-9,9))%292;h=(.34+.64*((i*.618)%1))*404;lean=(x0-448)/148*r.uniform(6,34)+r.uniform(-26,26);c=col_(r.choice(HAY),.86+.18*t);w=r.uniform(4.2,6.6);P=[(x0+lean*(j/10)**1.8,1020-h*j/10) for j in range(11)]
    L_=[((x-w/2*(1-(j/10)**1.6)-.5)*Q,y*Q) for j,(x,y) in enumerate(P)];M_=[((x+w/2*(1-(j/10)**1.6)+.5)*Q,y*Q) for j,(x,y) in enumerate(P)];D.polygon(L_+M_[::-1],fill=c)
    if h>270 and i%2==0:
        for j in range(11):q=j/10;k=6+q*3.4;a_=int(min(k,9));f=k-a_;X=P[a_][0]+(P[a_+1][0]-P[a_][0])*f;Y=P[a_][1]+(P[a_+1][1]-P[a_][1])*f;leaf(X*Q,Y*Q,-math.pi/2+(1 if j%2 else -1)*.5,17*Q*(1.1-.4*q),col_((176,136,76),.92+.12*t)[:3],.5,LANCE)
for i in range(58):   # daun lanset tanaman bunga
    x0=r.uniform(700,964);h=r.uniform(.45,.97)*400;a=-math.pi/2+(x0-832)/132*.16+r.uniform(-.08,.08);leaf(x0*Q,1021*Q,a,h*Q,col_(r.choice(OLIVE),.74+.32*i/58)[:3],r.uniform(.07,.10),LANCE)
F=F.resize((1024,1024),Image.LANCZOS);a=np.asarray(F,float)/255;al=a[...,3];rgb=a[...,:3];ok=al>.5
for s in(2,6,16,48,120):   # warna dilebarkan ke piksel transparan
    g=lambda q:soft(np.asarray(q,float),s);W=g(al>.5);f=np.dstack([g(a[...,i]*(al>.5)) for i in range(3)])/np.maximum(W,1e-3)[...,None]
    new=(W>.02)&~ok;rgb=np.where(new[...,None],f,rgb);ok=ok|new
out('BirchLeaf_Color',np.dstack([np.clip(rgb*(1+.025*noise(1024,1.2)[...,None]),0,1),al>.45]))
normal('BirchLeaf_Normal',np.asarray(F.convert('L').filter(ImageFilter.GaussianBlur(1.8)),float)/255*al,1.3);out('BirchLeaf_Roughness',np.full((1024,1024),.9))
P=Image.new('RGB',(1640,820),(150,176,200));P.paste(Image.open('tex2/BirchBark_Color.png').resize((800,800)),(10,10));f=Image.open('tex2/BirchLeaf_Color.png').resize((800,800));P.paste(f,(830,10),f);P.save('prev_birch.png')
