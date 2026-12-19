# Tekstur Fortress: FortStone 1024 (tembok balok batu, 16 stud per ubin, 6 baris) & FortPaving 1024 (lantai batu, 16 stud).
# Jalankan dari folder kerja berisi tex.py + tex2/: python fortress_tex.py
import numpy as np, sys
src=open('tex.py').read().split("def wood(")[0]; sys.argv=['x','tex2']; exec(src)
H=W=1024; yy,xx=np.mgrid[0:H,0:W].astype(float)
def soft(a,s):
    fy=np.fft.fftfreq(H)[:,None];fx=np.fft.fftfreq(W)[None];return np.fft.ifft2(np.fft.fft2(a)*np.exp(-2*np.pi**2*s*s*(fy**2+fx**2))).real
def masonry(name,rows,cols,base,base2,var,joint,seed,st):
    r=np.random.default_rng(seed); wob=blur((H,W),30,30)*2.0+blur((H,W),7,7)*.8; wob2=blur((H,W),30,30)*2.0
    rh=H/rows; y=(yy+wob)%H; row=(y//rh).astype(int)%rows; fy=y-row*rh
    d=np.minimum(fy,rh-fy); tone=np.zeros((H,W)); hue=np.zeros((H,W)); tx=np.zeros((H,W)); ty=np.zeros((H,W))
    for q in range(rows):
        cut=(np.arange(cols)+(.5 if q%2 else 0)+r.uniform(-.17,.17,cols))*W/cols; cut=np.sort(cut%W); m=row==q; x=(xx+wob2)%W
        i=(np.searchsorted(cut,x[m])-1)%cols; a=cut[i]; b=cut[(i+1)%cols]; w=(b-a)%W; u=(x[m]-a)%W
        d[m]=np.minimum(d[m],np.minimum(u,w-u)); tone[m]=r.uniform(-var,var,cols)[i]; hue[m]=r.uniform(0,1,cols)[i]
        tx[m]=(u/w-.5)*r.normal(0,1,cols)[i]; ty[m]=(fy[m]/rh-.5)*r.normal(0,1,cols)[i]
    gap=1-sm(1.5,joint,d); edge=sm(joint,joint*3.2,d)
    big=blur((H,W),50,50);md=blur((H,W),5,8);g=blur((H,W),1,1);chip=sm(1.6,2.6,blur((H,W),5,7))*(1-edge)
    t=(1+tone+.022*big+.016*md+.014*g+.018*edge)*(1-.22*gap)*(1-.07*chip)
    c=(np.array(base)*(1-hue[...,None])+np.array(base2)*hue[...,None])*t[...,None]
    h=soft(5.5*sm(0,joint*2.6,d)+1.6*tx+1.6*ty,1.2)+.30*md+.10*g-1.2*chip
    save(name,c,h,np.clip(.93+.015*g,0,1),st)
masonry('FortStone',6,3,(.755,.685,.565),(.705,.625,.505),.035,7,11,.42)
masonry('FortPaving',4,4,(.655,.60,.505),(.615,.555,.46),.03,6,23,.34)
P=Image.new('RGB',(1600,800))
for i,n in enumerate(('FortStone','FortPaving')):P.paste(Image.open(f'tex2/{n}_Color.png').resize((800,800)),(800*i,0))
P.save('prev_f.png')
