import numpy as np, sys
src=open('tex.py').read().split("def wood(")[0]; sys.argv=['x','tex2']; exec(src)
H=W=1024; yy,xx=np.mgrid[0:H,0:W].astype(float)
wx,wy=blur((H,W),60,60)*26+blur((H,W),12,12)*5,blur((H,W),60,60)*26+blur((H,W),12,12)*5
def facet(n,ani,slope):  # bidang pecahan: voronoi periodik memanjang diagonal, tiap sel bidang miring
    P=R.uniform(0,1024,(n,2));S=R.normal(0,slope,(n,2));O=R.normal(0,1,n);f1=np.full((H,W),1e9);f2=f1.copy();h=np.zeros((H,W));o=np.zeros((H,W))
    for p,s,q in zip(P,S,O):
        dx=(xx+wx-p[0]+512)%1024-512;dy=(yy+wy-p[1]+512)%1024-512
        a=(dx*.82-dy*.57)/ani;b=(dx*.57+dy*.82); d=np.hypot(a,b); m=d<f1
        f2=np.where(m,f1,np.minimum(f2,d));f1=np.where(m,d,f1);h=np.where(m,dx*s[0]+dy*s[1],h);o=np.where(m,q,o)
    return h,f2-f1,o
h1,e1,o1=facet(34,2.6,.035);h2,e2,o2=facet(230,2.2,.05)
def soft(a,s):
    fy=np.fft.fftfreq(H)[:,None];fx=np.fft.fftfreq(W)[None];return np.fft.ifft2(np.fft.fft2(a)*np.exp(-2*np.pi**2*s*s*(fy**2+fx**2))).real
g=blur((H,W),1,1);md=blur((H,W),4,7);big=blur((H,W),90,90)
h=soft(h1*1.0+o1*.9,2.2)+soft(h2*.55+o2*.45,1.3)+.16*md+.07*g
gy=np.roll(h,-1,0)-np.roll(h,1,0);gx=np.roll(h,-1,1)-np.roll(h,1,1); lit=np.clip(-(gx*.5+gy*.85),-1.,1.)
t=1+.05*soft(o1,3)+.022*soft(o2,2)+.02*md+.018*g+.05*lit-.03*(1-sm(0,7,soft(e1,1)))
hue=sm(-1.3,1.5,big+.7*soft(o1,6))[...,None]
col=(np.array([.745,.67,.55])*(1-hue)+np.array([.685,.60,.485])*hue)*t[...,None]
save('Rock',col,h,np.clip(.92+.02*g,0,1),.26)
Image.open('tex2/Rock_Color.png').resize((700,700)).save('prev2.png')
