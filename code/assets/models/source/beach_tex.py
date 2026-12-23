# Tekstur pasir untuk lempengan pantai pulau: warna sama dengan Sand Lobby, tanpa riak searah. Riak di sisi tegak lempengan
# terbaca sebagai papan kayu. Dari code/: python assets/models/source/beach_tex.py -> textures_island/Beach_*.png (tetap berulang mulus)
import os
import numpy as np
from PIL import Image
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../textures_island/')
rng=np.random.default_rng(11);N=512
def noise(lo,hi):   # derau isotropik berulang mulus pada pita frekuensi lo..hi (siklus per ubin)
    f=np.fft.fftfreq(N)*N;r=np.hypot(*np.meshgrid(f,f));m=np.exp(-((np.log(np.maximum(r,.5))-np.log((lo*hi)**.5))/(np.log(hi/lo)/2))**2);m[0,0]=0
    v=np.fft.ifft2(np.fft.fft2(rng.standard_normal((N,N)))*m).real;return v/v.std()
mean=np.asarray(Image.open(D+'Sand_Color.png').convert('RGB'),float).mean((0,1))
blotch,grain=noise(2,6),noise(70,200)
h=blotch*.25+grain
Image.fromarray(np.clip(mean*(1+.022*blotch+.03*grain)[...,None],0,255).astype('uint8')).save(D+'Beach_Color.png')
dx=(np.roll(h,-1,1)-np.roll(h,1,1))/2;dy=(np.roll(h,-1,0)-np.roll(h,1,0))/2
n=np.dstack((-dx*.10,dy*.10,np.ones_like(h)));n/=np.linalg.norm(n,axis=2,keepdims=True)
Image.fromarray(((n*.5+.5)*255).round().astype('uint8')).save(D+'Beach_Normal.png')
Image.fromarray(np.clip(232+6*grain,0,255).astype('uint8')).save(D+'Beach_Roughness.png')
print('rata-rata',mean.round(),'selisih arah',np.abs(np.diff(h,axis=0)).mean().round(3),np.abs(np.diff(h,axis=1)).mean().round(3))
