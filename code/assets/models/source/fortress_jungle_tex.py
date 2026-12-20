# Tekstur suasana hutan tropis Fortress. Normal & Roughness batu tetap milik tekstur asalnya; yang baru hanya warna.
# FortMossStone / FortMossPaving / FortMossRock: batu abu-hijau gelap berlumut. FortSoil: rumput tua + tanah.
# FortWild*: batu yang sama dengan lumut jauh lebih tebal, untuk versi terbengkalai.
# FortFoliage 1024 + alpha: kiri = sulur rambat, kanan atas = daun pisang & daun lebar, kanan bawah = pakis & sulur gantung.
# Jalankan dari folder kerja berisi tex2/: python fortress_jungle_tex.py
import numpy as np, math, random, shutil
from PIL import Image, ImageDraw, ImageFilter
R=np.random.default_rng(31)
def noise(n,s,sx=None):   # halus dan menyambung di tepi
    f=np.fft.fftfreq(n)[:,None];g=np.fft.fftfreq(n)[None];a=np.fft.ifft2(np.fft.fft2(R.standard_normal((n,n)))*np.exp(-2*np.pi**2*((f*s)**2+(g*(sx or s))**2))).real
    return (a-a.mean())/a.std()
def sm(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def load(n):return np.asarray(Image.open(f'tex2/{n}_Color.png').convert('RGB').resize((1024,1024)),float)/255
def save(n,a,src=None):
    Image.fromarray(np.uint8(np.clip(a,0,1)*255+.5)).save(f'tex2/{n}_Color.png')
    for m in('Normal','Roughness') if src else():shutil.copy(f'tex2/{src}_{m}.png',f'tex2/{n}_{m}.png')
MOSS=np.array([.245,.315,.145]);MOSS2=np.array([.315,.365,.165])
def mossy(src,dst,tint,amount,joint):   # lumut tumbuh di celah (bagian gelap) lalu melebar
    c=load(src);l=c.mean(2);l=l/l.mean();d=c*np.array(tint);d*=(1+.05*noise(1024,70))[...,None]
    m=noise(1024,62)*.75+noise(1024,18)*.42+noise(1024,5)*.2+np.clip(1-l,0,.35)*joint
    k=(sm(amount,amount+.9,m)*.82)[...,None];t=(1+.07*noise(1024,3)+.05*noise(1024,14))[...,None];q=sm(-.5,1.2,noise(1024,22))[...,None]
    save(dst,d*(1-k)+(MOSS*(1-q)+MOSS2*q)*t*np.clip(l,.75,1.1)[...,None]*k,src)
mossy('FortStone','FortMossStone',(.575,.63,.66),.85,5)
mossy('FortPaving','FortMossPaving',(.62,.68,.70),.95,6)
mossy('Rock','FortMossRock',(.52,.58,.61),.55,4)
g=load('Grass');l=(g.mean(2)/g.mean())[...,None];grass=np.array([.165,.265,.095])*(1+(l-1)*.9);soil=np.array([.265,.205,.135])*(1+.07*noise(1024,3)+.07*noise(1024,16))[...,None]
m=sm(.55,1.15,noise(1024,46)*.8+noise(1024,12)*.4)[...,None]*.85;c=grass*(1+.10*noise(1024,60))[...,None]*(1-m)+soil*m
im=Image.fromarray(np.uint8(np.clip(c,0,1)*255));dr=ImageDraw.Draw(im);rr=random.Random(5)
for _ in range(260):   # daun gugur
    x,y,a,s=rr.uniform(10,1014),rr.uniform(10,1014),rr.uniform(0,6.3),rr.uniform(4,9);u,v=math.cos(a)*s,math.sin(a)*s
    dr.polygon([(x-u,y-v),(x+v*.45,y-u*.45),(x+u,y+v),(x-v*.45,y+u*.45)],fill=rr.choice([(88,78,36),(70,88,34),(104,82,44)]))
save('FortSoil',np.asarray(im,float)/255,'Grass')
# ---------- daun ----------
Q=2;N=1024*Q;F=Image.new('RGBA',(N,N),(0,0,0,0));D=ImageDraw.Draw(F)
def col(c,t):return tuple(int(min(255,max(0,q*t))) for q in c)+(255,)
def leaf(x,y,a,s,c,w=.55,vein=True):   # daun runcing: pangkal (x,y), arah a, panjang s
    ux,uy=math.cos(a),math.sin(a);P=lambda t,o:(x+ux*t*s-uy*o*s,y+uy*t*s+ux*o*s);sh=[(0,0),(.12,.55),(.35,1),(.62,.82),(.85,.36),(1,0)]
    for sg,t in((1,1.08),(-1,.88)):D.polygon([P(q,sg*o*w/2) for q,o in sh],fill=col(c,t))
    if vein:D.line([P(.02,0),P(.94,0)],fill=col(c,1.3),width=max(1,int(s*.035)))
G=[(52,92,34),(66,110,40),(44,80,34),(82,122,46),(58,98,44)];r=random.Random(11)
# sulur rambat: rapat di atas, jari-jari tak rata di bawah, tepi kiri-kanan bergelombang
W2,HH=512*Q,1024*Q;depth=[.55+.2*math.sin(i*.9)+.22*math.sin(i*2.3+1)+r.uniform(-.1,.14) for i in range(17)]
L=[]
for _ in range(2300):
    x=r.uniform(.03,.97);y=r.random()**.9
    if y>min(.97,depth[int(x*16)]) or min(x,1-x)<.045+.05*math.sin(y*19+(x>.5)*2):continue
    L.append((x*W2,y*HH*.985+8))
L.sort(key=lambda p:r.random())
for i,(x,y) in enumerate(L):
    t=i/len(L);s=r.uniform(40,62)*Q*.75;a=math.pi/2+r.uniform(-.9,.9)
    x=min(W2-s*.5,max(s*.5,x));leaf(x,min(y,HH-s-4),a,s,col(r.choice(G),.55+.55*t)[:3],.8)
def midrib(x0,y0,y1,c,w):D.line([(x0,y0),(x0,y1)],fill=col(c,1),width=w)
def big(cx,y0,y1,hw,c,splits,tip=.25):   # daun besar tegak (ujung di atas) dengan sobekan tepi
    n=90;pt=lambda t:(y1+(y0-y1)*t,hw*min(1,(t/.16)**.6 if t<.16 else 1)*(1 if t<1-tip else math.sqrt(max(0,1-((t-1+tip)/tip)**2))))
    for sg in(-1,1):
        cut=sorted(r.uniform(.12,.9) for _ in range(splits))
        for i in range(n):
            t0,t1=i/n,(i+1)/n;(ya,wa),(yb,wb)=pt(t0),pt(t1);d=min([abs(t0-q) for q in cut] or [1]);k=1-.75*max(0,1-d/.018);k=min(1,k);sh=.86+.10*math.sin(t0*58)+(.12 if sg>0 else 0)
            D.polygon([(cx,ya),(cx+sg*wa*k,ya-hw*.35*k),(cx+sg*wb*k,yb-hw*.35*k),(cx,yb)],fill=col(c,sh))
    midrib(cx,y0+20,y1,(132,158,78),int(7*Q))
big(640*Q,12*Q,505*Q,104*Q,(62,118,40),7);big(896*Q,12*Q,505*Q,112*Q,(46,98,42),9,.4)
# pakis: tulang daun + anak daun
cx,y0,y1=640*Q,530*Q,1012*Q;n=30
for i in range(n):
    t=i/n;y=y1-12*Q+(y0-y1+24*Q)*t;s=(112*math.sin(math.pi*min(1,.18+.82*t)**.75)+10)*Q
    for sg in(-1,1):leaf(cx,y,-math.pi/2+sg*(1.22-.35*t),max(16*Q,min(s,118*Q)),col((60,112,44),.82+.3*t+r.uniform(-.06,.06))[:3],.21,False)
midrib(cx,y0+24*Q,y1,(92,112,52),5*Q)
# sulur gantung: tiga helai
for x in(832,896,960):
    px=lambda t:(x+11*math.sin(t*9+x))*Q;n=24;D.line([(px(i/n),(530+478*i/n)*Q) for i in range(n+1)],fill=(58,72,34,255),width=5*Q)
    for i in range(34):t=i/34;leaf(px(t),(532+(460-(x%100))*t)*Q,math.pi/2+(1 if i%2 else -1)*r.uniform(.5,1.2),r.uniform(26,40)*Q*(1-.3*t),col(r.choice(G),r.uniform(.8,1.15))[:3],.72)
F=F.resize((1024,1024),Image.LANCZOS);a=np.asarray(F,float)/255;al=a[...,3];rgb=a[...,:3]
for s in(2,6,16,48):   # warna daun dilebarkan ke piksel transparan supaya tepinya tidak gelap
    w=np.asarray(Image.fromarray(np.uint8(al*255)).filter(ImageFilter.GaussianBlur(s)),float)/255
    b=np.dstack([np.asarray(Image.fromarray(np.uint8(np.clip(a[...,i]*(al>.5),0,1)*255)).filter(ImageFilter.GaussianBlur(s)),float)/255 for i in range(3)]);w=np.asarray(Image.fromarray(np.uint8((al>.5)*255)).filter(ImageFilter.GaussianBlur(s)),float)/255
    fill=b/np.maximum(w,1e-3)[...,None];hole=(al<.5) if s==2 else hole&~ok;ok=w>.03;rgb=np.where((hole&ok)[...,None],fill,rgb)
rgb=np.where((hole&~ok)[...,None],np.array([.22,.36,.14]),rgb)
Image.fromarray(np.uint8(np.dstack([np.clip(rgb,0,1),al>.45])*255)).save('tex2/FortFoliage_Color.png')
h=np.asarray(F.convert('L').filter(ImageFilter.GaussianBlur(1.5)),float)/255;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*1.6*al;gx=(np.roll(h,-1,1)-np.roll(h,1,1))*1.6*al
v=np.dstack([-gx,gy,np.ones_like(h)]);v/=np.linalg.norm(v,axis=2,keepdims=True);Image.fromarray(np.uint8((v*.5+.5)*255)).save('tex2/FortFoliage_Normal.png');Image.new('L',(1024,1024),222).save('tex2/FortFoliage_Roughness.png')
P=Image.new('RGB',(2000,800),(190,170,150));n=['FortMossStone','FortMossPaving','FortMossRock','FortSoil']
for i,q in enumerate(n):P.paste(Image.open(f'tex2/{q}_Color.png').resize((390,390)).convert('RGB'),((i%2)*400,(i//2)*400))
f=Image.open('tex2/FortFoliage_Color.png').resize((800,800));P.paste(f,(850,0),f);P.save('prev_j.png')
for a,b,t,m,j in(('FortStone','FortWildStone',(.53,.60,.60),-.05,5),('FortPaving','FortWildPaving',(.55,.62,.60),-.05,6),('Rock','FortWildRock',(.48,.55,.55),-.1,4)):mossy(a,b,t,m,j)
