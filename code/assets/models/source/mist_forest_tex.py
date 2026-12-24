# Tekstur tanaman tema Hutan Berkabut. Jalankan dari folder kerja berisi tex2/: python mist_forest_tex.py
# MistBark 1024 (berulang mulus): kulit kayu tebal beralur chevron, lumut di celahnya.
# MistLeaf 1024 + alpha, bagiannya (u kanan, v bawah): kiri atas = tikar daun bulat, kanan atas = rumbai menggantung,
#   bawah: pakis | lumut gantung | daun padat, lumut padat (atas), topi jamur, tangkai & bilah jamur (bawah).
import numpy as np, math, random
from PIL import Image, ImageDraw, ImageFilter
R=np.random.default_rng(8);r=random.Random(8)
def noise(n,s,sx=None):
    f=np.fft.fftfreq(n)[:,None];g=np.fft.fftfreq(n)[None];a=np.fft.ifft2(np.fft.fft2(R.standard_normal((n,n)))*np.exp(-2*np.pi**2*((f*s)**2+(g*(sx or s))**2))).real
    return (a-a.mean())/a.std()
def sm(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def soft(q,s):   # Gauss lewat FFT (ujungnya menyambung)
    n=q.shape[0];f=np.fft.fftfreq(n);return np.fft.ifft2(np.fft.fft2(q)*np.exp(-2*np.pi**2*s*s*(f[:,None]**2+f[None]**2))).real
def out(n,a):Image.fromarray(np.uint8(np.clip(a,0,1)*255+.5)).save(f'tex2/{n}.png')
def normal(n,h,st):
    v=np.dstack([-(np.roll(h,-1,1)-np.roll(h,1,1))*st,(np.roll(h,-1,0)-np.roll(h,1,0))*st,np.ones_like(h)]);v/=np.linalg.norm(v,axis=2,keepdims=True);out(n,v*.5+.5)
# ---------- kulit kayu ----------
N=1024;y,x=np.mgrid[0:N,0:N]/N
w=noise(N,60)*.018+noise(N,20)*.006;col=6;u=(x+w)*col;tri=np.abs((u%1)-.5)*2      # 6 lajur; alur naik ke tengah tiap lajur
k=np.floor(u).astype(int)%col;ph=np.array([0,.37,.71,.18,.55,.86])[k]
c=((y*9+tri*.85+ph+noise(N,34)*.10)%1);ridge=sm(0,.16,c)*(1-sm(.80,1,c));seam=sm(.0,.10,1-tri)*sm(.0,.05,tri+.02)
h=ridge*(.35+.65*seam);fib=noise(N,14,1.6);blot=noise(N,80)
t=(.70+.32*h)*(1+.045*fib+.05*blot);C=np.array([.40,.335,.27])[None,None]*t[...,None]
m=(sm(.35,1.5,noise(N,55)*.8+noise(N,14)*.45+(1-h)*.6)*.75)[...,None];C=C*(1-m)+np.array([.235,.305,.150])*(1+.09*noise(N,3))[...,None]*(.8+.25*h[...,None])*m
out('MistBark_Color',C);normal('MistBark_Normal',soft(h+.10*fib,1.4),2.2);out('MistBark_Roughness',np.full((N,N),.94))
# ---------- atlas daun ----------
Q=2;N=1024*Q;F=Image.new('RGBA',(N,N),(0,0,0,0));D=ImageDraw.Draw(F)
def col_(c,t):return tuple(int(min(255,max(0,q*t))) for q in c)+(255,)
LEAF=[(50,84,54),(59,96,55),(44,74,52),(69,106,57),(55,90,46)];MOSS=[(92,128,54),(78,114,48),(112,144,64)];GREY=[(84,98,66),(72,87,58),(97,109,74)]
def leaf(x,y,a,s,c,w=.9):   # daun membulat, dua sisi beda terang
    ux,uy=math.cos(a),math.sin(a);P=lambda t,o:(x+ux*t*s-uy*o*s,y+uy*t*s+ux*o*s);sh=[(0,0),(.12,.62),(.35,.98),(.62,1),(.86,.66),(1,0)]
    for sg,t in((1,1.10),(-1,.86)):D.polygon([P(q,sg*o*w/2) for q,o in sh],fill=col_(c,t))
def mat(x0,y0,x1,y1,n,keep,size=(26,40),pal=LEAF,lo=.55,hi=1.12):   # tikar daun; keep(u,v) = di dalam bentuk
    P=[]
    while len(P)<n:
        u,v=r.random(),r.random()
        if keep(u,v):P.append((u,v))
    for i,(u,v) in enumerate(P):
        t=i/n;s=r.uniform(*size)*Q;X=x0+(x1-x0)*u;Y=y0+(y1-y0)*v;a=math.pi/2+r.uniform(-1.3,1.3);leaf(X*Q-math.cos(a)*s/2,Y*Q-math.sin(a)*s/2,a,s,r.choice(pal),lo+(hi-lo)*t)
wob=lambda t,k:.045*math.sin(t*17+k)+.03*math.sin(t*41+k*2)
mat(4,4,508,508,1500,lambda u,v:.10+wob(v,1)<u<.90+wob(v,2) and .10+wob(u,3)<v<.90+wob(u,4))
dep=[.52+.30*abs(math.sin(i*1.37+.4))+r.uniform(-.08,.12) for i in range(12)]
mat(516,4,1020,508,1350,lambda u,v:.04<u<.96 and .06+wob(u,5)*.6<v<min(.93,dep[int(u*12)]) and (v<.42 or abs((u*12)%1-.5)<.46-.32*(v-.42)/.55),(24,36))
cx,y0,y1=128*Q,522*Q,1014*Q;n=15   # pakis: anak daun lebar yang bergerigi
for i in range(n):
    t=i/n;yy=y1-26*Q+(y0-y1+44*Q)*t;s=(104*math.sin(math.pi*min(1,.22+.78*t)**.8)+12)*Q
    for sg in(-1,1):
        a=-math.pi/2+sg*(1.32-.45*t);m_=8
        for j in range(m_):
            q=(j+.5)/m_;X=cx+math.cos(a)*s*q;Y=yy+math.sin(a)*s*q
            for b in(-1,1):leaf(X,Y,a+b*.8,s*.17*(1-.6*q)+5*Q,(78,118,62) if b>0 else (63,100,57),.55)
        D.line([(cx,yy),(cx+math.cos(a)*s,yy+math.sin(a)*s)],fill=(96,118,70,255),width=2*Q)
D.line([(cx,y0+20*Q),(cx,y1)],fill=(104,112,66,255),width=6*Q)
TUFT=[(.09,.55),(.21,.86),(.33,.62),(.45,.97),(.58,.70),(.70,.92),(.81,.52),(.92,.74)]   # berkas terpisah; kalau rata terbaca seperti kain
for i in range(120):   # lumut gantung
    tx,tl=TUFT[i%8];o=r.gauss(0,.022);X=(262+(tx+o)*244)*Q;L=tl*r.uniform(.55,1)*(1-min(.5,abs(o)*9))*490*Q;p=r.uniform(0,6);am=r.uniform(2,6)*Q;c=col_(r.choice(GREY),r.uniform(.65,1.12));W=r.uniform(3,6)*Q
    P=[(X+am*math.sin(j*.5+p),518*Q+L*j/16) for j in range(17)]
    for j in range(16):D.line(P[j:j+2],fill=c,width=max(2,int(W*(1-j/18))))
D.rectangle([512*Q,512*Q,1024*Q,1024*Q],fill=(38,60,42,255))
mat(512,512,768,768,1100,lambda u,v:True,(22,34),lo=.6,hi=1.05)
for _ in range(5200):   # lumut padat
    X,Y=r.uniform(770,1022)*Q,r.uniform(514,766)*Q;s=r.uniform(4,9)*Q;D.ellipse([X-s/2,Y-s/2,X+s/2,Y+s/2],fill=col_(r.choice(MOSS),r.uniform(.72,1.08)))
cap=Image.new('RGBA',(256*Q,256*Q));dc=ImageDraw.Draw(cap);cc=128*Q   # topi jamur, tidak boleh meluber ke bagian lain
for i in range(60,0,-1):t=i/60;q=cc*t*1.42;dc.ellipse([cc-q,cc-q,cc+q,cc+q],fill=(int(118+58*t**2.2),int(80+64*t**2.2),int(56+52*t**2.2),255))
for _ in range(15):a,q,s=r.uniform(0,6.3),math.sqrt(r.random())*104*Q,r.uniform(4,10)*Q;X,Y=cc+math.cos(a)*q,cc+math.sin(a)*q;dc.ellipse([X-s,Y-s*.8,X+s,Y+s*.8],fill=(168,136,104,255))
F.paste(cap,(512*Q,768*Q))
D.rectangle([768*Q,768*Q,1024*Q,1024*Q],fill=(196,180,148,255))
for i in range(32):D.line([((770+i*8)*Q,768*Q),((770+i*8)*Q,1024*Q)],fill=(158,140,110,255),width=3*Q)
F=F.resize((1024,1024),Image.LANCZOS);a=np.asarray(F,float)/255;al=a[...,3];rgb=a[...,:3];ok=al>.5
for s in(2,6,16,48,120):   # warna dilebarkan ke piksel transparan
    g=lambda q:soft(np.asarray(q,float),s);W=g(al>.5);f=np.dstack([g(a[...,i]*(al>.5)) for i in range(3)])/np.maximum(W,1e-3)[...,None]
    new=(W>.02)&~ok;rgb=np.where(new[...,None],f,rgb);ok=ok|new
gr=1+.05*noise(1024,1.2)[...,None];out('MistLeaf_Color',np.dstack([np.clip(rgb*gr,0,1),al>.45]))
normal('MistLeaf_Normal',np.asarray(F.convert('L').filter(ImageFilter.GaussianBlur(1.6)),float)/255*al,1.5);out('MistLeaf_Roughness',np.full((1024,1024),.9))
P=Image.new('RGB',(1640,820),(176,186,186));P.paste(Image.open('tex2/MistBark_Color.png').resize((800,800)),(10,10));f=Image.open('tex2/MistLeaf_Color.png').resize((800,800));P.paste(f,(830,10),f);P.save('prev_mist.png')
