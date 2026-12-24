# Tekstur tanaman tema Pine Forest. Jalankan dari folder kerja berisi tex2/ & mist_forest_tex.py: python pine_forest_tex.py
# PineBark 1024 (berulang mulus): sisik kulit pinus tegak memanjang, cokelat keabuan-kemerahan, celah lembut.
# PineLeaf 1024 + alpha (piksel, u kanan, v bawah):
#   0-512 x 0-512 = dahan jarum A (pangkal di bawah) | 512-1024 x 0-512 = dahan jarum B, jarumnya mengumpul di ujung ranting
#   0-256 x 512-1024 = rumput tinggi | 256-512 x 512-768 = ranting beri | 256-512 x 768-1024 = lumut padat
#   512-768 x 512-768 = jarum padat gelap (inti) | 768-1024 x 512-768 = daun beri padat | 512-768 x 768-1024 = potongan kayu | sisanya beri & kayu polos
exec(open('mist_forest_tex.py',encoding='utf8').read().split('# ---------- kulit kayu')[0])   # noise, sm, soft, out, normal
# ---------- kulit kayu: sisik ramping memanjang searah batang, ukurannya acak, celahnya terputus-putus ----------
N=1024;y,x=np.mgrid[0:N,0:N]/N
wx=x+noise(N,60)*.012+noise(N,46,14)*.006;wy=y+noise(N,30)*.02;GX,GY=21,5;rr=random.Random(4);d1=np.full((N,N),9.);d2=d1.copy();tone=np.zeros((N,N))
for i in range(GX):
    for j in range(GY):
        if rr.random()<.12:continue   # sel yang hilang membuat sisik tetangganya lebih besar
        px,py,tn=(i+rr.uniform(0,1))/GX,(j+rr.uniform(0,1)+.37*i)/GY,rr.uniform(-1,1)
        dx=(wx-px+.5)%1-.5;dy=(wy-py+.5)%1-.5;d=np.hypot(dx*GX,dy*GY*1.1);near=d<d1;d2=np.where(near,d1,np.minimum(d2,d));tone=np.where(near,tn,tone);d1=np.where(near,d,d1)
gap=(1-sm(.0,.34,d2-d1))*(.30+.70*sm(-.7,.9,noise(N,60,16)));fib=noise(N,34,2.0);rib=noise(N,80,6);h=1-gap*.8+.10*tone+.07*rib+.03*fib
t=.965*(1-.105*gap)*(1+.030*tone+.022*rib+.020*fib);C=np.array([.44,.362,.312])[None,None]*t[...,None]
g=(sm(.3,1.8,noise(N,90,50)+.3*noise(N,20,8))*.40)[...,None];C=C*(1-g)+np.array([.425,.405,.385])*t[...,None]*g   # bercak lebih abu
out('PineBark_Color',C);normal('PineBark_Normal',soft(h,2.2),2.6);out('PineBark_Roughness',np.full((N,N),.94))
# ---------- atlas daun ----------
Q=2;N=1024*Q;F=Image.new('RGBA',(N,N),(0,0,0,0))
def col_(c,t):return tuple(int(min(255,max(0,q*t))) for q in c)+(255,)
PINE=[(68,108,86),(76,118,92),(62,100,82),(86,128,98),(72,112,94)];DARK=[(54,86,70),(60,94,75),(48,78,65)];WOOD=(98,78,66)
GRASS=[(118,148,118),(104,136,114),(134,160,122),(94,126,110)];BERRY=[(80,118,78),(92,132,84),(72,108,76),(104,142,90)];MOSS=[(78,106,74),(70,96,70),(88,116,80)]
def cell(x0,y0,w,h,fn,base=None):   # tiap bagian digambar di petaknya sendiri supaya tidak meluber
    I=Image.new('RGBA',(w*Q,h*Q),base or (0,0,0,0));fn(ImageDraw.Draw(I),w*Q,h*Q);F.paste(I,(x0*Q,y0*Q))
def needle(D,x,y,a,L,w,c):   # jarum meruncing
    ux,uy=math.cos(a),math.sin(a);D.polygon([(x-uy*w/2,y+ux*w/2),(x+ux*L*.6-uy*w*.42,y+uy*L*.6+ux*w*.42),(x+ux*L,y+uy*L),(x+ux*L*.6+uy*w*.42,y+uy*L*.6-ux*w*.42),(x+uy*w/2,y-ux*w/2)],fill=c)
def twig(D,x,y,a,L,NL,lo,hi,pal=PINE,tip=False):   # ranting berselimut jarum; dari pangkal gelap ke ujung terang
    n=int(L/(4.2*Q));D.line([(x,y),(x+math.cos(a)*L,y+math.sin(a)*L)],fill=col_(WOOD,.8),width=3*Q)
    for i in range(n):
        t=(i+.5)/n
        if tip and t<.30 and i%2:continue
        px,py=x+math.cos(a)*L*t,y+math.sin(a)*L*t
        for sg in(-1,1):
            for _ in range(2):needle(D,px,py,a+sg*r.uniform(.45,1.05)*(1-.35*t),NL*r.uniform(.8,1.15)*(1-.25*t),r.uniform(3.4,4.8)*Q,col_(r.choice(pal),lo+(hi-lo)*t*r.uniform(.8,1.1)))
    for _ in range(5):needle(D,x+math.cos(a)*L*.96,y+math.sin(a)*L*.96,a+r.uniform(-.5,.5),NL*.85,4.2*Q,col_(r.choice(pal),hi))
def boughA(D,w,h):   # bulu lebar: ranting samping condong ke depan, panjangnya menyempit ke ujung
    cx=w/2;D.line([(cx,h),(cx,h*.10)],fill=col_(WOOD,.9),width=7*Q);n=13
    for i in range(n):
        t=i/n;yy=h*(.97-.80*t);L=w*(.405*math.sin(math.pi*min(1,.30+.70*t)**.9)+.07)
        for sg in(-1,1):twig(D,cx,yy+r.uniform(-4,4)*Q,-math.pi/2+sg*(1.02-.36*t+r.uniform(-.07,.07)),L*r.uniform(.84,1.03),30*Q,.62,1.08)
    twig(D,cx,h*.30,-math.pi/2,h*.22,28*Q,.8,1.12)
def boughB(D,w,h):   # ranting lebih jarang, jarum mengumpul seperti sikat botol
    cx=w/2;D.line([(cx,h),(cx,h*.12)],fill=col_(WOOD,.95),width=8*Q);n=8
    for i in range(n):
        t=i/n;yy=h*(.95-.76*t);L=w*(.38*math.sin(math.pi*min(1,.34+.66*t)**.85)+.08)
        for sg in(-1,1):
            a=-math.pi/2+sg*(1.0-.40*t+r.uniform(-.10,.10));L_=L*r.uniform(.82,1.0);twig(D,cx,yy+sg*7*Q,a,L_,36*Q,.60,1.12,tip=True)
            twig(D,cx+math.cos(a)*L_*.45,yy+sg*7*Q+math.sin(a)*L_*.45,a-sg*.62,L_*.42,30*Q,.72,1.10)
    twig(D,cx,h*.34,-math.pi/2,h*.24,34*Q,.8,1.14)
def solid(pal,size,wd,n,lo,hi):
    def f(D,w,h):
        for i in range(n):
            x,y,a=r.uniform(-.05,1.05)*w,r.uniform(-.05,1.05)*h,math.pi/2+r.uniform(-1.2,1.2)
            for j in range(3):needle(D,x,y,a+(j-1)*.32,r.uniform(*size)*Q,wd*Q,col_(r.choice(pal),lo+(hi-lo)*i/n))
    return f
def grass(D,w,h):   # helai panjang meruncing, beberapa berbulir
    B=[(.5+.40*(2*((i*.618)%1)-1),r.uniform(.58,.97)) for i in range(26)]
    for i,(u,l) in enumerate(B):
        x0,bx=w*(.5+(u-.5)*.20),(u-.5)*w*.86+r.uniform(-.05,.05)*w;W=r.uniform(7,10)*Q;L=l*h*.97;c=col_(r.choice(GRASS),.90+.12*i/len(B));A,Z=[],[]
        for j in range(13):
            t=j/12;X=min(w-9*Q,max(9*Q,x0+bx*t*t));Y=h-L*t;q=W/2*(1-t**1.7)+.6*Q;A.append((X-q,Y));Z.append((X+q,Y))
        for j in range(12):D.polygon([A[j],A[j+1],Z[j+1],Z[j]],fill=col_(c[:3],.84+.18*min(1,j/7)))
        if i%5==2:
            for j in range(12):   # bulir ramping: butir kiri-kanan rapat
                t=.78+.20*j/12;X=min(w-12*Q,max(12*Q,x0+bx*t*t));q=(4.6-.24*j)*Q
                for sg in(-1,1):D.ellipse([X+sg*2.4*Q-q*.75,h-L*t-q*1.5,X+sg*2.4*Q+q*.75,h-L*t+q*1.5],fill=col_((150,160,126),r.uniform(.92,1.05)))
def leaf(D,x,y,a,s,c,w=.62):
    ux,uy=math.cos(a),math.sin(a);P=lambda t,o:(x+ux*t*s-uy*o*s,y+uy*t*s+ux*o*s);sh=[(0,0),(.14,.55),(.40,1),(.68,.92),(.88,.5),(1,0)]
    for sg,t in((1,1.08),(-1,.90)):D.polygon([P(q,sg*o*w/2) for q,o in sh],fill=col_(c[:3],t))
def sprig(D,w,h):   # ranting beri: daun kecil lonjong berselang + tandan beri
    for k,(a,L) in enumerate(((-1.57,.86),(-2.15,.66),(-.99,.66),(-2.65,.44),(-.49,.44),(-1.85,.72),(-1.28,.72))):
        x,y=w*.5,h*.97;D.line([(x,y),(x+math.cos(a)*L*h,y+math.sin(a)*L*h)],fill=col_(WOOD,1),width=4*Q)
        for i in range(12):
            t=.10+.90*i/11;px,py=x+math.cos(a)*L*h*t*.94,y+math.sin(a)*L*h*t*.94;s=r.uniform(27,37)*Q*(1-.25*t)
            for sg in(-1,1):
                b=a+sg*r.uniform(.6,1.1);b=b if .5*w<px+math.cos(b)*s<w-3*Q or 3*Q<px+math.cos(b)*s<=.5*w else a
                leaf(D,px,py,b,s,col_(r.choice(BERRY),.70+.36*t))
    for a,q in((-2.2,.46),(-1.0,.44),(-1.6,.62)):
        for j in range(5):X,Y,s=w*.5+math.cos(a)*q*h+r.uniform(-15,15)*Q,h*.97+math.sin(a)*q*h+r.uniform(-13,13)*Q,7.5*Q;D.ellipse([X-s,Y-s,X+s,Y+s],fill=col_((150,48,54),r.uniform(.88,1.1)));D.ellipse([X-s*.5,Y-s*.6,X,Y-s*.1],fill=(186,92,94,255))
def bleaf(D,w,h):
    for i in range(620):leaf(D,r.uniform(-.05,1.05)*w,r.uniform(-.05,1.05)*h,r.uniform(0,6.3),r.uniform(26,38)*Q,col_(r.choice(BERRY),.62+.30*i/620))
def moss(D,w,h):
    for _ in range(5200):X,Y,s=r.uniform(0,w),r.uniform(0,h),r.uniform(4,9)*Q;D.ellipse([X-s/2,Y-s/2,X+s/2,Y+s/2],fill=col_(r.choice(MOSS),r.uniform(.80,1.06)))
def endcut(D,w,h):   # penampang kayu: cincin tahun lembut
    for i in range(15,0,-1):
        q=w*.72*i/15;c=col_((168,136,106),(.98 if i%2 else .90)-.05*(i/15));D.polygon([(w/2+math.cos(a*.2618)*q*(1+.03*math.sin(a*1.3)),h/2+math.sin(a*.2618)*q*(1+.03*math.cos(a*.9))) for a in range(24)],fill=c)
def misc(D,w,h):
    for _ in range(900):X,Y,q=r.uniform(0,w*.5),r.uniform(0,h),r.uniform(5,14)*Q;D.ellipse([X-q,Y-q*.7,X+q,Y+q*.7],fill=col_((104,84,70),r.uniform(.80,1.08)))
    D.rectangle([w//2,0,w,h],fill=(152,50,56,255))   # kiri = kayu ranting polos, kanan = beri
cell(0,0,512,512,boughA);cell(512,0,512,512,boughB);cell(0,512,256,512,grass);cell(256,512,256,256,sprig);cell(256,768,256,256,moss,MOSS[1]+(255,))
cell(512,512,256,256,solid(DARK+PINE[:1],(34,52),4.4,900,.72,1.04),DARK[2]+(255,));cell(768,512,256,256,bleaf,(48,72,54,255));cell(512,768,256,256,endcut,(150,120,94,255));cell(768,768,256,256,misc,WOOD+(255,))
F=F.resize((1024,1024),Image.LANCZOS);a=np.asarray(F,float)/255;al=a[...,3];rgb=a[...,:3];ok=al>.5
for s in(2,6,16,48,120):   # warna dilebarkan ke piksel transparan
    g=lambda q:soft(np.asarray(q,float),s);W=g(al>.5);f=np.dstack([g(a[...,i]*(al>.5)) for i in range(3)])/np.maximum(W,1e-3)[...,None]
    new=(W>.02)&~ok;rgb=np.where(new[...,None],f,rgb);ok=ok|new
out('PineLeaf_Color',np.dstack([np.clip(rgb*(1+.03*noise(1024,1.2)[...,None]),0,1),al>.45]))
normal('PineLeaf_Normal',np.asarray(F.convert('L').filter(ImageFilter.GaussianBlur(1.8)),float)/255*al,1.2);out('PineLeaf_Roughness',np.full((1024,1024),.92))
P=Image.new('RGB',(1640,820),(176,186,186));P.paste(Image.open('tex2/PineBark_Color.png').resize((800,800)),(10,10));f=Image.open('tex2/PineLeaf_Color.png').resize((800,800));P.paste(f,(830,10),f);P.save('prev_pine.png')
