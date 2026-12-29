# Lembar pose cepat tanpa Blender (±3 dtk, hampir tanpa memori), untuk iterasi sebelum render sungguhan.
# python sketch.py <klip | berkas .json> <keluaran.jpg> <kamera: P pemain, S samping, D depan; boleh PSD> [tiap n bingkai] [awal] [akhir]
# Senjata digambar sebagai batang searah genggaman, bukan bentuk aslinya.
import json,sys,math,os
import numpy as np
from PIL import Image,ImageDraw
A=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
sys.path.append(A+'source'); from weapons import PAIRED, tool_of
CAM=dict(P=((2.6,-9.5,6.3),(.3,3.5,2.7)),S=((12,1.6,3.6),(0,1.2,3.1)),D=((-6.5,9.8,4.8),(0,1.,3.)))
def bl(v): v=np.asarray(v,float); return np.stack([v[...,0],-v[...,2],v[...,1]],-1)
def sheet(d,cams,out,step=3,a=0,b=9999,cols=9,w=300,h=230,travel=None):
    F=[(i,f) for i,f in enumerate(d['frames']) if a<=i<=b and (i-a)%step==0]; S=d['size']; rows=math.ceil(len(F)/cols); im=Image.new('RGB',(cols*w,rows*h*len(cams)),(112,120,130)); D=ImageDraw.Draw(im)
    L=np.array([.35,-.3,.85]); L/=np.linalg.norm(L)
    for ci,c in enumerate(cams):
        pos,at=map(np.array,CAM[c]); z=(at-pos)/np.linalg.norm(at-pos); x=np.cross(z,[0,0,1]); x/=np.linalg.norm(x); y=np.cross(x,z); k=30/36*w
        def pr(P): q=P-pos; dz=q@z; return np.stack([w/2+q@x/dz*k,h/2-q@y/dz*k],-1),dz
        for n,(i,f) in enumerate(F):
            ox,oy=(n%cols)*w,(n//cols+ci*rows)*h; fs=[]
            for g in range(-6,9,2):
                for q in ([(-6,g,0),(6,g,0)],[(g-1,-6,0),(g-1,8,0)]):
                    p,dz=pr(np.array(q,float))
                    if dz.min()>1: D.line([(ox+u,oy+v) for u,v in p],fill=(124,132,142))
            def box(M,cen,half,col):
                for ax in range(3):
                    for s in (-1,1):
                        a_,b_=[q for q in range(3) if q!=ax]; V=[]
                        for m,o in ((-1,-1),(1,-1),(1,1),(-1,1)): t=np.zeros(3); t[ax]=s; t[a_]=m; t[b_]=o; V.append(M[:,:3]@(cen+t*half)+M[:,3])
                        V=bl(np.array(V)); N=bl(M[:,ax]*s)
                        if (V.mean(0)-pos)@N<0: p,dz=pr(V); fs.append((np.linalg.norm(V.mean(0)-pos),p,.55+.45*max(0,N@L),col))
            for m,M in f['W'].items():
                if m=='Weapon': continue
                M=np.array(M); col=(190,150,125) if m=='Head' or 'Hand' in m else (70,70,85) if 'Foot' in m else ((110,125,175) if 'Right' in m else (95,105,140)) if 'Leg' in m or m=='LowerTorso' else (235,200,190) if 'RightU' in m or 'RightL' in m else (190,215,240) if 'Left' in m else (205,205,212)
                box(M,np.zeros(3),np.array(S[m])/2,col)
                if m=='RightHand' or (m=='LeftHand' and tool_of(str(d.get('name',''))) in PAIRED):
                    G=f['W'].get('Weapon' if m[0]=='R' else 'WeaponLeft')   # senjata bersendi sendiri: arahnya bukan arah tangan
                    if G is not None: M=np.array(G)
                    if str(d.get('name','')).startswith('BoardingPike'):
                        for z0,z1 in ((1.5,0),(0,-1.5),(-1.5,-3.5),(-3.5,-5.9)): box(M,np.array([0,0,(z0+z1)/2]),np.array([.1,.1,(z0-z1)/2]),(150,100,40))
                        box(M,np.array([0,0,-6.9]),np.array([.2,.05,1]),(255,240,120)); continue
                    c0=np.array([0,-.158 if G is None else 0,0]); e=(255,240,120) if m[0]=='R' else (120,255,230)
                    for z0,z1 in ((-.75,-1.4),(-1.4,-2),(-2,-2.7),(-2.7,-3.3)): box(M,c0+[0,0,(z0+z1)/2],np.array([.04,.13,(z0-z1)/2]),e)
                    box(M,c0+[0,0,-.68],np.array([.08,.55,.06]),(150,100,40)); box(M,c0+[0,0,.35],np.array([.08,.08,.8]),(150,100,40))
                if m=='Head': box(M,np.array([0,.1,-.6]),np.array([.3,.1,.02]),(30,30,35))
            for _,p,l,col in sorted(fs,key=lambda q:-q[0]): D.polygon([(ox+min(max(u,0),w),oy+min(max(v,0),h)) for u,v in p],fill=tuple(int(q*l) for q in col),outline=(45,48,58))
            D.text((ox+4,oy+2),f'{c} f{i} {i/60:.2f}',fill='yellow')
    im.save(out,quality=90)
if __name__=='__main__':
    n,o,c,*r=sys.argv[1:]; sheet(json.load(open(n if ':' in n else A+n+'.json')),c,o,*map(int,r))
