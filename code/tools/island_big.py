# Pulau besar Tipe 3: pemeriksa cepat (numpy) + pembuat pantai bebas bentuk, lantai hutan, jalan setapak, dan benda sederhana.
# Dipakai island_floodgate_valley.py, island_pinewatch_fort.py, & tiga pulau Distress Signal. island_timberfall_chute.py masih memakai salinannya sendiri (pindahkan saat pulau itu direvisi lagi).
# az = arah kompas (0 = -Z, 90 = +X); f = jarak dari tengah, 1 = tepi terjauh.
import math, random
from island_kit import Island
def turn(x,z,y,lx,lz): a=math.radians(y); return x+lx*math.cos(a)+lz*math.sin(a), z-lx*math.sin(a)+lz*math.cos(a)
def on(b,lx,lz): return turn(b['Position'][0],b['Position'][2],b.get('Yaw',0),lx,lz)
def seg(p,a,b):   # jarak titik ke ruas garis
    dx,dz=b[0]-a[0],b[1]-a[1]; t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dz)/(dx*dx+dz*dz or 1))); return math.dist(p,(a[0]+dx*t,a[1]+dz*t))
class Big(Island):
    """`skip` = balok yang bukan lantai (di atas kepala, bisa dibuka, air); `nostand` = puncaknya ditutup penghalang di game."""
    skip=(); nostand=(); bins=None
    def __init__(s,w,d,waves,seed=11): super().__init__(w,d); s.waves=waves; s.r=random.Random(seed); s.track=[]
    # --- lantai cepat: petak 40 stud, lalu seluruh kisi 2 stud sekaligus
    def solid(s): return [b for b in super().solid() if b['Name'] not in s.skip]
    def index(s):
        s.bins={}
        for b in s.solid():
            r=math.hypot(b['Size'][0],b['Size'][2])/2; x,_,z=b['Position']
            for i in range(int((x-r)//40),int((x+r)//40)+1):
                for j in range(int((z-r)//40),int((z+r)//40)+1): s.bins.setdefault((i,j),[]).append(b)
        s.count=len(s.blocks)
    def _height(s,x,z):
        if s.bins is None or s.count!=len(s.blocks): s.index()
        return max((s.surface(b,x,z) for b in s.bins.get((int(x//40),int(z//40)),()) if s.inside(x,z,b)),default=-99)
    def raster(s,step=2):
        import numpy as np
        nx,nz=s.w//4+14,s.d//4+14; H=np.full((2*nx+1,2*nz+1),-99.0)
        for b in s.solid():
            w,h,d=b['Size']; x0,y0,z0=b['Position']; q=math.hypot(w,d)/2; i0,i1=max(-nx,int((x0-q)//step)),min(nx,int((x0+q)//step)+1); j0,j1=max(-nz,int((z0-q)//step)),min(nz,int((z0+q)//step)+1)
            if i0>i1 or j0>j1: continue
            X,Y=np.meshgrid(np.arange(i0,i1+1)*step-x0,np.arange(j0,j1+1)*step-z0,indexing='ij'); a=math.radians(b.get('Yaw',0)); u,v=(X*math.cos(a)-Y*math.sin(a))/w,(X*math.sin(a)+Y*math.cos(a))/d
            top=y0+h*(np.minimum(u+.5,.5-v) if b.get('Shape')=='Corner' else v+.5 if b.get('Shape') else 1); part=H[i0+nx:i1+nx+1,j0+nz:j1+nz+1]
            np.maximum(part,np.where((abs(u)<.5)&(abs(v)<.5),top,-99),out=part)
        L=H.tolist(); s.memo={(i*step,j*step):L[i+nx][j+nz] for i in range(-nx,nx+1) for j in range(-nz,nz+1)}
    def prefill(s): s.raster(); return s.memo
    def unreachable(s,**k):   # puncak NoStand ditutup penghalang di game, jadi bukan tempat aman
        import re
        tops=[b for b in s.blocks if b['Name'] in s.nostand]
        return [m for m in super().unreachable(**k) if not any(s.inside(*map(int,re.search(r'\((-?\d+), (-?\d+)\)',m).groups()),b,2) for b in tops)]
    # --- garis pantai
    def pol(s,az,f): a=math.radians(az); return (s.w/2-12)*f*math.sin(a),-(s.d/2-12)*f*math.cos(a)
    def coast(s,az): a=math.radians(az); return .94+sum(k*math.sin(n*a+q) for k,n,q in s.waves)
    def edge(s,x,z): az=math.degrees(math.atan2(x/(s.w/2-12),-z/(s.d/2-12))); return math.hypot(x/(s.w/2-12),z/(s.d/2-12))/s.coast(az)   # 1 = garis pantai
    def beach(s,k_=1):
        """`k_` = ukuran pelat pasir: 1 untuk Tipe 3, lebih kecil untuk pulau kecil."""
        def reach(z,sign):
            best=0
            for k in range(720):
                x,zz=s.pol(k/2,s.coast(k/2))
                if abs(zz-z)<4*k_ and x*sign>0: best=max(best,abs(x))
            return best
        far=s.d/2-28*k_; rows=round(2*far/(29*k_))
        for i in range(rows+1):
            z=-far+2*far/rows*i; l,r=(min(reach(z+q*k_,g) for q in (-13,0,13))-12*k_ for g in (-1,1))
            if min(l,r)>30*k_: s.shore((r-l)/2,z,l+r,31*k_,0)
        az=k=0
        while az<360:
            x,z=s.pol(az,s.coast(az)); x2,z2=s.pol(az+4,s.coast(az+4)); step=4*42*k_/math.hypot(x2-x,z2-z); m=az+step/2; q=-math.degrees(math.atan2(z2-z,x2-x)); x,z=s.pol(m,s.coast(m))
            n=math.hypot(x,z); ux,uz=x/n,z/n; k+=1; tuck=5*(1-k_); put=lambda out,w,d,top: s.shore(x+ux*(out*k_-(tuck if out>0 else 0)),z+uz*(out*k_-(tuck if out>0 else 0)),w*k_,d*k_,top,q+(5,-6,4,-8,7)[k%5])
            put(-21,58,52,0)
            if k%2: put(8.3+k%3*3,50,30,-1.0)
            if k%4==1: put(19.6,34,24,-2.0)
            az+=step
    # --- lembar rumput bertingkat (beda <= 1 stud) & jalan setapak
    def near(s,x,z,r): return [c for c in s.solid() if math.dist((x,z),(c['Position'][0],c['Position'][2]))<r+math.hypot(c['Size'][0],c['Size'][2])/2]
    def sheet(s,x,z,w,d,top,yaw,tone='Grass',tries=(0,.11,-.11,.2,-.22)):
        for t in tries:
            b=s.pad(x,z,w,d,round(top+t,2),yaw,tone); flat=[c for c in s.near(x,z,math.hypot(w,d)/2) if c is not b and not c.get('Shape') and abs(c['Position'][1]+c['Size'][1]-top-t)<.1]
            if not any(s.overlap(b,c) or s.overlap(c,b) for c in flat): return b
            s.blocks.pop(); s.bins=None
    def meadow(s,keep=lambda x,z:True,k=1):
        R=s.r; L1=[]; L2=[]
        for gx in range(-(s.w//2-40),s.w//2-39,round(54*k)):
            for gz in range(-(s.d//2-43),s.d//2-42,round(50*k)):
                x,z=gx+R.uniform(-9,9)*k+(27*k if (gz//round(50*k))%2 else 0),gz+R.uniform(-8,8)*k
                if s.edge(x,z)>.89 or s.height(x,z)>9.5 or not keep(x,z): continue
                b=s.sheet(x,z,R.uniform(58,76)*k,R.uniform(52,68)*k,.72,R.uniform(-14,14)); L1+=[b] if b else []
        for b in L1:
            if R.random()<.5: x,_,z=b['Position']; c=s.sheet(x+R.uniform(-8,8)*k,z+R.uniform(-8,8)*k,R.uniform(30,42)*k,R.uniform(28,38)*k,b['Size'][1]+.8,R.uniform(-20,20)); L2+=[c] if c else []
        for b in L2:
            if R.random()<.4: x,_,z=b['Position']; s.sheet(x,z,R.uniform(17,23)*k,R.uniform(16,21)*k,b['Size'][1]+.8,R.uniform(-25,25))
    def trail(s,pts,w=10):
        R=s.r; ramps=[b for b in s.blocks if b['Name']=='Ramp']
        for (x1,z1),(x2,z2) in zip(pts,pts[1:]):
            n=max(1,round(math.dist((x1,z1),(x2,z2))/15))
            for i in range(n):
                u=(i+.5)/n; x,z=x1+(x2-x1)*u+R.uniform(-2,2),z1+(z2-z1)*u+R.uniform(-2,2); h=s.height(x,z); s.track.append((x,z))
                yaw=math.degrees(math.atan2(x2-x1,z2-z1))+R.uniform(-5,5); hs=[s.height(*turn(x,z,yaw,a,b)) for a in (-w/2,0,w/2) for b in (-9,-4.5,0,4.5,9)]
                if max(hs)-min(hs)>1.05 or any(s.inside(x,z,b,4) for b in ramps): continue
                y0=0 if h<4 else h-1
                for t in (.14,.26,.38):
                    b=s.add('Pad',(w,round(max(hs)+t-y0,2),19),(x,y0,z),None,yaw,'Path'); top=max(hs)+t
                    if not any(abs(c['Position'][1]+c['Size'][1]-top)<.1 and not c.get('Shape') and s.overlap(b,c) for c in s.near(x,z,15) if c is not b): break
                    s.blocks.pop(); s.bins=None
    # --- benda sederhana
    def stand(s,name,x,z,w,d,h,yaw=0,tone='Trunk',label=None,sink=.5): b=s.height(x,z); return s.add(name,(w,h+sink,d),(x,b-sink,z),None,yaw,tone,label)
    def roof(s,x,z,yaw,w,d,y,rise,tone='CanvasDark'):
        for q in (-1,1): X,Y=turn(x,z,yaw,0,q*d/4); s.add('ShedRoof',(w+3,rise,d/2),(X,y,Y),'Ramp',yaw+(0 if q<0 else 180),tone)
    def house(s,x,z,yaw,w,d,h,rise,tone='Hull',label=None): b=s.height(x,z); s.add('HouseWall',(w,h+.5,d),(x,b-.5,z),None,yaw,tone,label); s.roof(x,z,yaw,w,d+2,b+h,rise)
    def shed(s,x,z,yaw,w,d,eave,rise):
        b=s.height(x,z)
        for px in (-w/2+1.6,w/2-1.6):
            for pz in (-d/2+1.6,d/2-1.6): X,Y=turn(x,z,yaw,px,pz); s.add('Post',(2,eave+.5,2),(X,b-.5,Y),None,yaw,'Trunk')
        s.roof(x,z,yaw,w,d,b+eave,rise)
    def at(s,*q): return [(round(x,2),round(s.height(round(x,2),round(z,2)),3),round(z,2)) for x,z in q]
    def snap(s,x,z,r=4,reach=26):
        """Titik datar & lapang terdekat dari (x, z); titik semula bila tidak ada."""
        ramps=[b for b in s.blocks if b['Name'] in ('Ramp','Flank','ShedRoof')]
        for q in range(0,reach,2):
            for k in range(max(1,q*2)):
                a=2*math.pi*k/max(1,q*2); X,Z=x+q*math.cos(a),z+q*math.sin(a); h=s.height(X,Z)
                if h>-3 and all(abs(s.height(X+u,Z+v)-h)<.9 for u in (-r,-r/2,0,r/2,r) for v in (-r,-r/2,0,r/2,r)) and not any(s.inside(X,Z,b,1.5) for b in ramps): return X,Z
        print('tanpa tempat lapang:',round(x),round(z)); return x,z
    def inward(s,block,side,p,width,bottom):
        """Tanjakan di sisi `side` dengan pusat sedekat mungkin ke titik p."""
        a=math.radians(block.get('Yaw',0)); dx,dz=p[0]-block['Position'][0],p[1]-block['Position'][2]; off=dx*math.cos(a)-dz*math.sin(a) if side[1]=='z' else dx*math.sin(a)+dz*math.cos(a)
        h=block['Size'][0 if side[1]=='z' else 2]/2-width/2-1; return s.ramp(block,side,max(-h,min(h,off)),width,bottom)
    def forest(s,kinds,plan,spots,ramps,solid,clear=lambda x,z,c:True,ring=(.2,.8)):
        """Pohon tersebar: kinds = jenis -> (tebal, tinggi, tajuk) pada ukuran 1; plan = (jenis, jumlah, (ukuran min, maks)); `clear` = jalur pandang."""
        R=s.r; s.trees=[]; SOLID=[b for b in s.blocks if b['Name'] in solid]+ramps; FL=[b for b in s.blocks if b['Name']=='Flank']
        def ok(kind,x,z,k):
            w,h,c=(v*k for v in kinds[kind]); y=s.height(x,z); r=w*.5+1.4
            if s.edge(x,z)>.9 or not clear(x,z,c) or any(abs(s.height(x+r*math.cos(q*math.pi/4),z+r*math.sin(q*math.pi/4))-y)>1.1 for q in range(8)): return
            if any(math.dist((x,z),p)<w+5 for p in spots) or any(math.dist((x,z),t)<w*.6+7 for t in s.track) or any(math.dist((x,z),t[1:3])<(c+t[5])*.62 for t in s.trees): return
            if any(s.inside(x,z,b,w/2+4) for b in SOLID) or any(s.inside(x,z,b,w/2+1) for b in FL): return
            s.trees.append((kind,x,z,k,w,c,y)); return True
        for kind,n,size in plan:
            done=0
            for _ in range(9000):
                if done==n: break
                done+=bool(ok(kind,*s.pol(R.uniform(0,360),math.sqrt(R.uniform(*ring))),R.uniform(*size)))
            print(f'pohon {kind} {size}: {done}/{n}')
        for i,(kind,x,z,k,w,c,y) in enumerate(s.trees):
            a=(i*137)%360; s.add('TreeTrunk',(w,kinds[kind][1]*k+.5,w),(x,y-.5,z),None,a,'Trunk'); s.decor.append(dict(Name=kind,Position=(round(x,2),round(y-.05,2),round(z,2)),Yaw=a,Scale=round(k,2)))
    def patch(s):
        """Lubang yang menjebak pemain ditutup satu teras setinggi bibirnya yang terendah."""
        import re
        n=0
        for turn_ in range(6):
            s.raster(); holes={tuple(int(v)//2 for v in re.search(r'\((-?\d+), (-?\d+)\)',m).groups()) for m in s.traps()}
            if not holes: break
            while holes:
                todo=[holes.pop()]; group=list(todo)
                while todo:
                    i,j=todo.pop()
                    for c in ((i+1,j),(i-1,j),(i,j+1),(i,j-1)):
                        if c in holes: holes.discard(c); todo.append(c); group.append(c)
                g=set(group); lip=[s.height(2*(i+u),2*(j+v)) for i,j in group for u,v in ((1,0),(-1,0),(0,1),(0,-1)) if (i+u,j+v) not in g]; low=max(s.height(2*i,2*j) for i,j in group); up=[h for h in lip if h>low+.5] or [low+1]
                xs,zs=[2*c[0] for c in group],[2*c[1] for c in group]; top=round(min(up)-.45-.13*(n%4),2); n+=1
                w,d=max(xs)-min(xs)+5,max(zs)-min(zs)+5; s.add('Terrace' if min(w,d)>10 else 'Fill',(w,round(top+14,2),d),((max(xs)+min(xs))/2,-14,(max(zs)+min(zs))/2),None,0,'Grass' if min(w,d)>10 else 'RockDark')
        print('lubang ditutup',n); s.memo=None
    def tidy(s):   # angka pendek: batas skrip Studio 200 ribu huruf
        for b in s.blocks:
            b['Yaw']=round(b.get('Yaw',0)%360,1); b['Position']=tuple(round(v,1 if i!=1 else 2) for i,v in enumerate(b['Position'])); b['Size']=tuple(round(v,1 if i!=1 else 2) for i,v in enumerate(b['Size']))
            if not b['Yaw']: del b['Yaw']
        s.bins=None
