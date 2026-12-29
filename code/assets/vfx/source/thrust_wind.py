import numpy as np, sys
from PIL import Image
from scipy.ndimage import gaussian_filter1d, gaussian_filter
g=np.random.default_rng(7); W,H=512,256; u=np.linspace(0,1,W)[None,:]; v=np.linspace(-1,1,H)[:,None]
# kerucut: lebar penuh di pangkal (kiri), menyempit ke ujung (kanan); goresan angin memanjang bertepi tegas
half=.96*(1-u)**.62+.05; q=v/half                          # -1..1 di dalam kerucut
A=np.zeros((H,W))
qi=np.clip((q+1)/2,0,1)
rows=gaussian_filter1d(g.random(140),1.1); rows=(rows-rows.min())/np.ptp(rows)
stroke=np.interp(qi,np.linspace(0,1,140),rows)               # terang per goresan
start=np.interp(qi,np.linspace(0,1,60),g.uniform(.0,.5,60))   # tiap goresan mulai di tempat berbeda: pangkal compang-camping
A=np.where(stroke>.42,.55+.45*stroke,.16)
A*=np.clip((u-start)/.10,0,1)
edge=np.clip((1-np.abs(q))/.10,0,1); A*=edge
A=np.maximum(A,.9*np.clip((1-np.abs(q))/.06,0,1)*np.clip((np.abs(q)-.80)/.06,0,1)*np.clip((u-.18)/.2,0,1))   # tepi kerucut tegas
A*=np.clip((1-u)/.03,0,1); A=gaussian_filter(A,(.8,1.5))
im=np.dstack([np.full((H,W,3),255.),np.clip(A,0,1)*255]).astype('uint8'); Image.fromarray(im,'RGBA').save(sys.argv[1])
bg=Image.new('RGBA',(W,H),(120,150,170,255)); bg.alpha_composite(Image.fromarray(im,'RGBA')); bg.save(sys.argv[1].replace('.png','_p.png'))
