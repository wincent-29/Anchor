# Gambar Sea Chart: siluet solid senada ikon HUD (glyphs.py), tanpa gaya gambar tangan (keputusan user 2026-12-28). Dari code/: python assets/ui/renders/chart_icons.py
# Keluar: assets/ui/chart/*.png. ID unggahannya di Client/Ui/Icons & builders/GameHud.luau.
import math, os
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../chart'); K=4; N=256
INK=(52,34,20); PAPER=(240,225,190); RED=(146,36,26); GOLD=(196,140,40)
GAP=9
def canvas(n=N): return Image.new('L',(n*K,n*K),0)
def curve(p0,p1,p2,n=24): return [((1-t)**2*p0[0]+2*t*(1-t)*p1[0]+t*t*p2[0],(1-t)**2*p0[1]+2*t*(1-t)*p1[1]+t*t*p2[1]) for t in (i/n for i in range(n+1))]
def grow(m,r): return m.filter(ImageFilter.GaussianBlur(r*K*.7)).point(lambda v:255 if v>14 else 0)
def shape(pts,n=N): m=canvas(n); ImageDraw.Draw(m).polygon([(x*K,y*K) for x,y in pts],fill=255); return m
def stack(parts):   # tiap bagian baru memotong celah di bagian sebelumnya
    out=[]
    for pts,color in parts:
        m=shape(pts); hole=grow(m,GAP); out=[(ImageChops.subtract(q,hole),c) for q,c in out]+[(m,color)]
    return out
def save(parts,name,keyline=5):   # siluet solid + tepi krem rata supaya terbaca di atas laut maupun pulau
    whole=canvas()
    for m,_ in parts: whole=ImageChops.lighter(whole,m)
    im=Image.new('RGBA',whole.size,PAPER+(0,)); im.putalpha(grow(whole,keyline).filter(ImageFilter.GaussianBlur(K*1.2)))
    for m,c in parts: im.paste(c+(255,),(0,0),m.filter(ImageFilter.GaussianBlur(K*2.4)).point(lambda v:max(0,min(255,(v-128)*4+128))))
    im.resize((N,N),Image.LANCZOS).save(f'{OUT}/{name}.png',optimize=True)
def ring(cx,cy,rx,ry,w,n=72): a=[i/n*2*math.pi for i in range(n+1)]; return [(cx+rx*math.cos(q),cy+ry*math.sin(q)) for q in a]+[(cx+(rx-w)*math.cos(q),cy+(ry-w)*math.sin(q)) for q in a[::-1]]
os.makedirs(OUT,exist_ok=True)
# Kapal dari atas, haluan ke atas: lambung + dua layar
hull=curve((128,16),(80,86),(94,226)); hull+=curve((94,226),(128,240),(162,226))+[(256-x,y) for x,y in hull[::-1]]
sail=lambda y,w,h: (curve((128-w,y+h),(128,y-h*1.5),(128+w,y+h))+curve((128+w,y+h),(128,y+h*.25),(128-w,y+h)),INK)
save(stack([(hull,INK),sail(118,62,20),sail(184,58,18)]),'ChartShip')
# X harta
bar=lambda s:[(128+s*(x*.7071-y*.7071),128+(x*.7071+y*.7071)) for x,y in ((-98,-17),(98,-17),(98,17),(-98,17))]
x=ImageChops.lighter(shape(bar(1)),shape(bar(-1))); save([(x,RED)],'ChartTreasure')
# Tanda kru: panji; titik tepatnya = tengah gambar (kaki tiang)
save([(shape(p),c) for p,c in ((ring(128,128,36,16,9),RED),([(123,18),(133,18),(133,130),(123,130)],INK),([(140,20),(218,20),(196,45),(218,70),(140,70)],RED))],'ChartMark')
# Beacon: menara; menyala = api emas
tower=[([(104,132),(152,132),(164,222),(92,222)],INK),([(90,106),(166,106),(152,124),(104,124)],INK)]
save(stack(tower),'ChartBeacon')
flame=curve((132,22),(136,48),(154,64))+curve((154,64),(170,86),(146,98))+[(110,98)]+curve((110,98),(86,78),(108,58))+curve((108,58),(114,66),(118,68))+curve((118,68),(114,42),(132,22))
save(stack(tower+[(flame,GOLD)]),'ChartBeaconLit')
# Pemain: jarum kompas
save([(shape([(128,22),(74,214),(128,174),(182,214)]),INK)],'ChartPlayer',6)
# Mawar angin
n=512; big=Image.new('RGBA',(n*K,n*K),INK+(0,)); d=ImageDraw.Draw(big); C=256
for r,w in ((152,3),(140,1.5)): d.ellipse(((C-r)*K,(C-r)*K,(C+r)*K,(C+r)*K),outline=INK+(255,),width=int(w*K))
for i in range(72):
    a=i*math.pi/36; q=140 if i%6 else 128; d.line([((C+q*math.cos(a))*K,(C+q*math.sin(a))*K),((C+152*math.cos(a))*K,(C+152*math.sin(a))*K)],fill=INK+(255,),width=int(1.6*K))
for start,ln,wd in ((math.pi/4,112,26),(0,200,34)):
    for k in range(4):
        a=k*math.pi/2+start-math.pi/2; tip=(C+ln*math.cos(a),C+ln*math.sin(a))
        for s,c in ((-1,PAPER),(1,RED if (k==0 and not start) else INK)):
            b=a+s*math.pi/4; p=(C+wd*math.cos(b),C+wd*math.sin(b)); pts=[(u*K,v*K) for u,v in (tip,p,(C,C))]; d.polygon(pts,fill=c+(255,)); d.line(pts+[pts[0]],fill=INK+(255,),width=int(1.8*K),joint='curve')
for q in (((238,42),(238,10),(247,10),(247,42)),((265,42),(265,10),(274,10),(274,42)),((238,10),(248,10),(274,42),(264,42))): d.polygon([(u*K,v*K) for u,v in q],fill=RED+(255,))
big.resize((n,n),Image.LANCZOS).save(f'{OUT}/ChartRose.png',optimize=True)
# Sel hex (ujung di atas): laut & kabut. Lebar : tinggi = sqrt(3) : 2, digambar di 887 x 1024.
W,H=887,1024; rng=np.random.default_rng(5)
def noise(cells,seed): g=np.random.default_rng(seed).random((cells,cells)); return np.asarray(Image.fromarray((g*255).astype('uint8')).resize((W,H),Image.BICUBIC),float)/255-.5
yy,xx=np.mgrid[0:H,0:W]; dx=np.abs(xx-(W-1)/2)/(W/2); dy=np.abs(yy-(H-1)/2)/(H/2); edge=np.maximum(dx,dy+dx/2)   # 1 = tepi
mask=np.clip((1-edge)*W/2+.5,0,1)
def cell(name,base,mott,line):
    f=noise(6,1)*.5+noise(17,2)*.3+noise(60,3)*.15+(np.random.default_rng(9).random((H,W))-.5)*.16
    rgb=np.array(base,float)[None,None]*(1+f[...,None]*mott)
    im=Image.fromarray(np.clip(rgb,0,255).astype('uint8')).convert('RGBA')
    a=np.asarray(im,float).copy(); ln=np.clip(1-(1-edge)*W/2/3.2,0,1)[...,None]*line; a[...,:3]=a[...,:3]*(1-ln)+np.array(INK)*ln; a[...,3]=mask*255
    Image.fromarray(a.astype('uint8')).save(f'{OUT}/{name}.png',optimize=True)
cell('ChartSea',(150,186,180),.22,.42); cell('ChartFog',(184,163,124),.26,.5)
# Perkamen layar penuh: serat, bercak, tepi lebih tua
W,H=1024,640; yy,xx=np.mgrid[0:H,0:W]
f=noise(5,11)*.5+noise(14,12)*.3+noise(70,13)*.12+(rng.random((H,W))-.5)*.08
e=np.minimum(np.minimum(xx,W-xx)/W,np.minimum(yy,H-yy)/H*.62); v=np.clip(1-e/.13,0,1)**2
rgb=np.array((231,211,170),float)*(1+f[...,None]*.17); rgb=rgb*(1-v[...,None]*.42)+np.array((126,84,44))*v[...,None]*.42
Image.fromarray(np.clip(rgb,0,255).astype('uint8')).save(f'{OUT}/ChartPaper.png',optimize=True)
