import numpy as np, sys
src=open('tex.py').read().split("def wood(")[0]; sys.argv=['x','tex2']; exec(src)
def wood(base,seed,moss=0):
    H,W=128,1024; v=np.arange(H)[:,None]/H
    fib=blur((H,W),1.6,34); short=blur((H,W),1.0,9); blot=blur((H,W),22,70); sp=blur((H,W),1.6,3.2)
    e=np.minimum(v,1-v)*H; seam=1-sm(.5,4.5,e); wear=sm(0,9,e)
    dent=sm(1.75,2.5,sp); groove=sm(1.5,2.4,fib)
    t=1+.035*fib+.03*short+.035*blot-.17*dent-.12*groove
    c=np.array(base)[None,None]*t[...,None]*(1-.45*seam-.06*(1-wear))[...,None]
    if moss: m=sm(-.2,1.3,blur((H,W),16,40))[...,None]*.6; c=c*(1-m)+np.array([.25,.30,.17])*t[...,None]*m
    return c,.22*fib+.16*short-.7*dent-.5*groove-1.6*seam,np.clip(.9+.02*short,.5,1)
B=[(.545,.415,.315),(.56,.43,.33),(.53,.40,.30),(.55,.42,.32),(.535,.41,.315),(.455,.34,.255),(.44,.325,.245),(.40,.32,.235)]
p=[wood(b,i,i==7) for i,b in enumerate(B)]
save('DockWood',*[np.concatenate([q[i] for q in p],0) for i in range(3)],.8)
H=W=1024
# batu krem: alur lembut mengalir diagonal, kontras rendah
def shear(a,k): return np.stack([np.roll(a[y],int(round(k*y))) for y in range(H)])
w1=blur((H,W),70,70);w2=blur((H,W),26,26)
yy,xx=np.mgrid[0:H,0:W]
def warp(a,s): return a[(yy+(w1*s+w2*s*.35).astype(int))%H,(xx+(np.roll(w1,300,0)*s).astype(int))%W]
st=warp(shear(blur((H,W),3.2,46),1.0),46); st2=warp(shear(blur((H,W),1.5,20),1.0),46); big=warp(blur((H,W),34,80),40); g=blur((H,W),1.1,1.1)
ridge=1-np.abs(st)/2.2; r=sm(.45,1.,ridge)
t=1+.05*big+.035*st+.02*st2+.018*g+.05*(r-.5)
hue=sm(-1,1.5,big)[...,None]
col=(np.array([.735,.655,.53])*(1-hue)+np.array([.665,.575,.455])*hue)*t[...,None]
save('Rock',col,1.0*big+.95*st+.4*st2+.10*g,np.clip(.92+.02*g,0,1),1.3)
# rumput: helai pendek rapat, hijau segar
acc=np.zeros((H,W));hh=np.zeros((H,W));tone=blur((H,W),50,50)
n=52000;X=R.integers(0,W,n);Y=R.integers(0,H,n);A=R.uniform(-.7,.7,n)+R.choice([0,np.pi/2],n);Ln=R.uniform(9,17,n);T=R.uniform(0,1,n)
for k in np.linspace(0,1,14):
    for o in(0,.8,-.8):
        x=(X+np.sin(A)*Ln*k+np.cos(A)*o).astype(int)%W;y=(Y-np.cos(A)*Ln*k+np.sin(A)*o).astype(int)%H
        acc[y,x]=T*.6+.4*k;hh[y,x]=T+k
c=np.array([.14,.34,.10])*(1-acc[...,None])+np.array([.31,.57,.19])*acc[...,None]
save('Grass',c*(1+.03*tone[...,None]),hh*1.1,np.full((H,W),.95),.9)
im=Image.new('RGB',(1536,512))
for i,q in enumerate(('DockWood','Rock','Grass')): im.paste(Image.open(f'tex2/{q}_Color.png').resize((512,512)),(512*i,0))
im.save('prev2.png')
