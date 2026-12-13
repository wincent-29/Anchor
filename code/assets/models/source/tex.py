import numpy as np, sys
from PIL import Image
out=sys.argv[1]; R=np.random.default_rng(7)
def blur(shape,sy,sx,rng=R):
    n=rng.standard_normal(shape); fy=np.fft.fftfreq(shape[0])[:,None]; fx=np.fft.fftfreq(shape[1])[None]
    g=np.exp(-2*np.pi**2*((fy*sy)**2+(fx*sx)**2)); r=np.fft.ifft2(np.fft.fft2(n)*g).real
    return (r-r.mean())/r.std()
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def save(name,col,h,rough,st):
    gy=(np.roll(h,-1,0)-np.roll(h,1,0))*st; gx=(np.roll(h,-1,1)-np.roll(h,1,1))*st
    n=np.dstack([-gx,gy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
    im=lambda a:Image.fromarray(np.uint8(np.clip(a,0,1)*255+.5))
    im(col).save(f'{out}/{name}_Color.png'); im(n*.5+.5).save(f'{out}/{name}_Normal.png'); im(rough).save(f'{out}/{name}_Roughness.png')
def wood(base,knots,crack,wet=0):
    H,W=128,1024; v=np.arange(H)[:,None]/H; u=np.arange(W)[None]
    warp=blur((H,W),26,170)*.10
    kn=np.zeros((H,W))
    for _ in range(knots):
        cu=R.integers(W); cv=R.uniform(.2,.8); du=(u-cu+W/2)%W-W/2; dv=(v-cv)*H; s=R.uniform(5,9)
        d=np.sqrt((du/2.0)**2+dv**2); warp+=np.exp(-(d/(s*2.2))**2)*.30; kn=np.maximum(kn,1-sm(s*.45,s*1.0,d))
    ring=.5+.5*np.sin(2*np.pi*((v+warp)*R.uniform(6,9)+blur((H,W),3,120)*.12)); ring=ring**1.6
    fib=blur((H,W),.75,38); fine=blur((H,W),.5,9); blot=blur((H,W),18,90)
    c=blur((H,W),.95,75); cr=sm(crack,crack+.55,c)
    e=np.minimum(v,1-v)*H+blur((1,W),0,14)*.8; edge=1-sm(1,7,e)
    t=1+.15*(ring-.5)+.09*fib+.05*fine+.09*blot
    col=np.array(base)[None,None]*t[...,None]
    grey=sm(-.3,1.8,blot+fib*.5)[...,None]*.38; lum=col.mean(2,keepdims=True); col=col*(1-grey)+lum*np.array([1.07,1.0,.91])*1.10*grey
    col*=(1-.62*cr-.50*kn*.9-.42*edge)[...,None]
    if wet:
        m=sm(-.6,1.1,blur((H,W),9,22)+.4*fine)[...,None]; col=col*(1-m*.75)+np.array([.17,.21,.10])*(1+.25*fine[...,None])*m*.75
    h=.30*ring+.17*fib+.10*fine-1.7*cr-1.1*edge-.35*kn
    r=.86+.05*fib-.05*ring+.08*cr-(.22 if wet else 0)
    return col,h,np.clip(r,.5,1)
bands=[((.53,.40,.275),2,1.5),((.47,.345,.23),3,1.35),((.57,.445,.32),1,1.6),((.43,.325,.23),2,1.3),((.50,.39,.29),2,1.45),((.29,.195,.125),1,1.4),((.245,.165,.11),2,1.35),((.25,.19,.125),1,1.2,1)]
p=[wood(*b) for b in bands]
save('DockWood',*[np.concatenate([q[i] for q in p],0) for i in range(3)],1.5)
# trim logam/tali/kanvas 512, 4 lajur 128
H,W=128,512; v=np.arange(H)[:,None]/H; u=np.arange(W)[None]/W
def iron():
    a=blur((H,W),7,7);b=blur((H,W),1.2,1.2); ru=sm(.2,1.5,a+.5*b)[...,None]
    c=np.array([.155,.15,.15])*(1+.16*b+.1*a)[...,None]; c=c*(1-ru*.7)+np.array([.36,.19,.10])*(1+.2*b[...,None])*ru*.7
    return c,.35*b+.3*a,.58+.3*ru[...,0]+.03*b
def rope():
    ph=(u*32+v*2)%1; s=np.abs(np.sin(np.pi*ph))**.6; f=blur((H,W),.8,2.2)
    return np.array([.60,.47,.30])[None,None]*((.42+.62*s)*(1+.12*f))[...,None],2.6*s+.25*f,.92+.02*f
def canvas():
    w=np.sin(2*np.pi*u*128)*np.sin(2*np.pi*v*32);f=blur((H,W),9,16);g=blur((H,W),.8,.8)
    return np.array([.70,.60,.43])[None,None]*(1+.06*w+.09*f+.05*g)[...,None],.3*w+.25*g+.3*f,.93+0*f
def brass():
    a=blur((H,W),8,8);b=blur((H,W),1.1,1.1); t=sm(0,1.6,a+.4*b)[...,None]
    c=np.array([.56,.40,.17])*(1+.12*b)[...,None]; c=c*(1-t*.6)+np.array([.25,.20,.11])*t*.6
    return c,.25*b,.42+.3*t[...,0]
q=[f() for f in(iron,rope,canvas,brass)]
save('DockTrim',*[np.concatenate([x[i] for x in q],0) for i in range(3)],1.1)
