# Tekstur Crew Hall: Cloth 512 (4 pita: merah, biru tua, krem, emas), Plaster 512, RoofTile 1024x512 (2 baris), Paper 1024 (peta + lembar quest)
import numpy as np, sys
src=open('tex.py').read().split("def wood(")[0]; sys.argv=['x','tex2']; exec(src)
from PIL import ImageDraw,ImageFilter
H=W=512
a=blur((H,W),46,46);b=blur((H,W),7,11);g=blur((H,W),.9,.9)
save('Plaster',np.array([.91,.85,.735])[None,None]*(1+.010*a+.008*b+.008*g)[...,None],.55*b+.10*g,np.clip(.94+.01*g,0,1),.5)
# genteng: 6 lajur per 8 stud, tiap lajur melengkung halus
H,W=256,1020
def row(base):
    n=6;u=np.arange(W)[None]/W*n;f=u%1;i=(u.astype(int)%n);v=np.arange(H)[:,None]/H   # v=0 atas lereng
    tone=R.uniform(-.045,.045,n)[i];hue=R.uniform(-.02,.02,n)[i]
    arch=np.sqrt(np.clip(1-(2*f-1)**2,0,1)); gap=1-sm(.02,.09,np.minimum(f,1-f))
    bl=blur((H,W),18,18);fi=blur((H,W),1.2,1.2);lip=sm(.90,.99,v)
    t=(1+tone+.03*bl+.018*fi+.06*(arch-.75))*(1-.30*gap)*(1-.10*lip)
    c=np.array(base)[None,None]*np.broadcast_to(t,(H,W))[...,None]; c=c*(1+np.array([0,1,1])*np.broadcast_to(hue,(H,W))[...,None])
    return c,np.broadcast_to(arch*9-2.5*gap,(H,W))+.25*fi+.3*bl,np.full((H,W),.9)+.02*fi
p=[row((.64,.315,.235)),row((.61,.295,.22))]
save('RoofTile',*[np.concatenate([q[i] for q in p],0) for i in range(3)],.35)
# kertas: kiri = peta laut heksagon (tanpa teks), kanan = 4 lembar pengumuman
W,H=1024,512
a=blur((H,W),40,40);g=blur((H,W),1,1);base=np.array([.86,.755,.56])[None,None]*(1+.03*a+.015*g)[...,None]
im=Image.fromarray(np.uint8(np.clip(base,0,1)*255)).resize((2048,1024));d=ImageDraw.Draw(im);ink=(112,72,48);red=(150,40,32)
import math,random;rr=random.Random(5)
s=74
for q in range(-1,10):
    for r in range(-1,9):
        x=q*s*1.5+60;y=r*s*1.732+(q%2)*s*.866+40
        if x>1010 or x<10 or y>1010 or y<10: continue
        P=[(x+s*.96*math.cos(math.pi/3*k),y+s*.96*math.sin(math.pi/3*k)) for k in range(6)]
        d.polygon(P,outline=(170,130,92)); d.line(P+[P[0]],fill=(170,130,92),width=3)
        if rr.random()<.42:
            R0=rr.uniform(18,44);I=[(x+R0*rr.uniform(.7,1.15)*math.cos(t*math.pi/5),y+R0*rr.uniform(.7,1.15)*math.sin(t*math.pi/5)) for t in range(10)]
            d.polygon(I,fill=rr.choice([(128,138,82),(150,132,84),(120,120,100)]));d.line(I+[I[0]],fill=ink,width=5)
path=[(120,880),(260,760),(330,600),(500,560),(610,420),(780,360),(860,200)]
for (x0,y0),(x1,y1) in zip(path,path[1:]):
    n=int(math.hypot(x1-x0,y1-y0)/34)
    for k in range(n):
        t0,t1=k/n,(k+.55)/n;d.line([(x0+(x1-x0)*t0,y0+(y1-y0)*t0),(x0+(x1-x0)*t1,y0+(y1-y0)*t1)],fill=red,width=9)
d.line([(830,170),(890,230)],fill=red,width=16);d.line([(890,170),(830,230)],fill=red,width=16)
cx,cy=860,860
for k in range(8):
    L=100 if k%2==0 else 56;t=k*math.pi/4;d.polygon([(cx+L*math.cos(t),cy+L*math.sin(t)),(cx+16*math.cos(t+.5),cy+16*math.sin(t+.5)),(cx,cy),(cx+16*math.cos(t-.5),cy+16*math.sin(t-.5))],fill=ink)
d.rectangle((14,14,1006,1010),outline=ink,width=8)
for i in range(4):
    ox=1024+(i%2)*512;oy=(i//2)*512
    d.rectangle((ox+14,oy+14,ox+498,oy+498),outline=(176,138,96),width=8)
    d.rectangle((ox+110,oy+56,ox+400,oy+88),fill=ink)
    if i in(2,3):   # poster kru: siluet dada + topi / bandana
        c=(ox+256,oy+214);d.rectangle((c[0]-120,c[1]-112,c[0]+120,c[1]+96),fill=(206,172,122));d.pieslice((c[0]-92,c[1]+20,c[0]+92,c[1]+172),180,360,fill=ink);d.ellipse((c[0]-44,c[1]-50,c[0]+44,c[1]+48),fill=(226,176,132),outline=ink,width=7)
        if i==2:d.pieslice((c[0]-96,c[1]-110,c[0]+96,c[1]+38),180,360,fill=(52,62,92),outline=ink,width=6);d.ellipse((c[0]-14,c[1]-84,c[0]+14,c[1]-56),fill=(222,178,86))
        else:d.pieslice((c[0]-50,c[1]-66,c[0]+50,c[1]+34),180,360,fill=red,outline=ink,width=6);d.polygon([(c[0]+44,c[1]-18),(c[0]+92,c[1]-2),(c[0]+78,c[1]+26)],fill=red)
        for e in(-16,16):d.ellipse((c[0]+e-6,c[1]-6,c[0]+e+6,c[1]+8),fill=ink)
        d.arc((c[0]-22,c[1]-2,c[0]+22,c[1]+32),20,160,fill=ink,width=5)
    elif i==0:
        c=(ox+256,oy+210);d.ellipse((c[0]-62,c[1]-70,c[0]+62,c[1]+46),fill=ink);d.rectangle((c[0]-34,c[1]+30,c[0]+34,c[1]+74),fill=ink)
        for e in(-26,26):d.ellipse((c[0]+e-17,c[1]-30,c[0]+e+17,c[1]+6),fill=(214,188,142))
    else:
        c=(ox+256,oy+210);d.line([(c[0],c[1]-80),(c[0],c[1]+76)],fill=ink,width=16);d.arc((c[0]-70,c[1]-50,c[0]+70,c[1]+80),10,170,fill=ink,width=16);d.line([(c[0]-44,c[1]-46),(c[0]+44,c[1]-46)],fill=ink,width=14);d.ellipse((c[0]-18,c[1]-112,c[0]+18,c[1]-76),outline=ink,width=9)
    for k in range(3):d.rectangle((ox+80,oy+330+k*38,ox+(430 if k<2 else 300),oy+342+k*38),fill=(150,112,80))
    d.ellipse((ox+370,oy+400,ox+440,oy+470),fill=red)
col=np.asarray(im.resize((W,H),Image.LANCZOS))/255.
save('Paper',col,.25*a+.2*g,np.full((H,W),.93)+.01*g,.5)
# kain: 4 pita polos bertenun halus
H,W=128,512
def kain(c):
    u=np.arange(W)[None];v=np.arange(H)[:,None];w=np.sin(u*np.pi/2)*np.sin(v*np.pi/2);f=blur((H,W),14,20);g=blur((H,W),.8,.8)
    return np.array(c)[None,None]*(1+.03*w+.02*f+.012*g)[...,None],.35*w+.3*f,np.full((H,W),.95)
q=[kain(c) for c in((.60,.17,.14),(.16,.23,.38),(.87,.79,.62),(.80,.60,.24))]
save('Cloth',*[np.concatenate([x[i] for x in q],0) for i in range(3)],.6)
P=Image.new('RGB',(1600,512));P.paste(Image.open('tex2/Plaster_Color.png').resize((400,400)),(0,0));P.paste(Image.open('tex2/RoofTile_Color.png').resize((600,300)),(400,0));P.paste(Image.open('tex2/Paper_Color.png').resize((600,300)),(1000,0));P.save('prev_t.png')
