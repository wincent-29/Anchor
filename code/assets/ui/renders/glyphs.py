# Ikon HUD = siluet bersih satu warna (keputusan user 2026-12-28: gaya gambar tangan / kartun ditolak). Tanpa garis tepi, tanpa
# shading; batas antar-bagian menjadi celah kosong. Putih, supaya warnanya diatur ImageColor3.
# Dari code/: python assets/ui/renders/glyphs.py <folder *.id.png dari render_hud_icons.py> <folder keluar>
import glob, os, sys
import numpy as np
from PIL import Image, ImageFilter
GAP=11; N=1024   # setengah lebar celah pada kanvas 1024
def smooth(mask,r): return np.asarray(Image.fromarray((mask*255).astype('uint8')).filter(ImageFilter.GaussianBlur(r)),float)/255
def glyph(path,out):
    a=np.asarray(Image.open(path).convert('RGBA')).astype(int); solid=a[...,3]>127; ids=np.where(solid,a[...,0]*65536+a[...,1]*256+a[...,2],-1)
    cut=np.zeros_like(solid)
    for v in np.unique(ids[solid]):
        m=ids==v
        if m.sum()<500: continue
        near=np.asarray(Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.GaussianBlur(GAP*.7)))>14   # pelebaran +-GAP piksel, jauh lebih cepat dari MaxFilter
        big=solid&near&~m&(ids>v); cut|=big
    m=solid&~cut; m=smooth(m,5)>.5                          # sudut sedikit membulat, serpihan hilang
    im=Image.fromarray((np.clip((smooth(m,1.6)-.5)*3+.5,0,1)*255).astype('uint8')).resize((256,256),Image.LANCZOS)
    q=Image.new('RGBA',(256,256),(255,255,255,0)); q.putalpha(im); q.save(out,optimize=True)
if __name__=='__main__':
    os.makedirs(sys.argv[2],exist_ok=True)
    for f in sorted(glob.glob(sys.argv[1]+'/*.id.png')): glyph(f,os.path.join(sys.argv[2],os.path.basename(f).replace('.id','')))
