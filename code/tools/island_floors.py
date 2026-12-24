# Denah dua lantai (atap batu, lorong, jembatan): alat bersama, dipisah dari Corsair's Hollow (vault Island_SOP 7.2).
# Pakai: class Pulau(Floors) dengan open=('Overhead', ...); I.upper=False = lihat lantai bawah. Simpul = (i, j, tinggi).
import heapq, math
import numpy as np
from island_kit import Island
class Floors(Island):
    upper=True; open=('Overhead',)   # open = balok lantai atas yang punya lantai lain (atau laut) di bawahnya
    def solid(s): return [b for b in super().solid() if s.upper or b['Name'] not in s.open]
    def raster(s,blocks,step=1):   # tinggi lantai seluruh pulau sekaligus. Daratan tanpa lubang: isi s.ground=0
        N,M=int((s.w/2+30)/step),int((s.d/2+30)/step); X,Y=np.meshgrid(np.arange(-N,N+1)*step,np.arange(-M,M+1)*step,indexing='ij'); H=np.full(X.shape,-99.)
        for r in blocks:
            a=math.radians(r.get('Yaw',0)); dx,dz=X-r['Position'][0],Y-r['Position'][2]; lx=dx*math.cos(a)-dz*math.sin(a); lz=dx*math.sin(a)+dz*math.cos(a)
            y=r['Position'][1]+r['Size'][1]*(np.minimum(lx/r['Size'][0]+.5,.5-lz/r['Size'][2]) if r.get('Shape')=='Corner' else (lz/r['Size'][2]+.5) if r.get('Shape') else 1); H=np.where((abs(lx)<r['Size'][0]/2+.02)&(abs(lz)<r['Size'][2]/2+.02),np.maximum(H,y),H)
        return H
    ground=None   # tinggi daratan persegi (Part Ground); None = pulau berlubang
    def floor(s,step=1):
        H=s.raster(s.solid(),step)
        if s.ground is None: return H
        N,M=H.shape[0]//2,H.shape[1]//2; X,Y=np.meshgrid(np.arange(-N,N+1)*step,np.arange(-M,M+1)*step,indexing='ij'); return np.where((abs(X)<s.w/2)&(abs(Y)<s.d/2),np.maximum(H,s.ground),H)
    def grid(s,step=2,head=6):   # {(i, j): [lantai atas, lantai bawah]}; lantai bawah tanpa ruang kepala `head` dibuang
        s.upper=True; A=s.floor(step); s.upper=False; B=s.floor(step); s.upper=True; N,M=A.shape[0]//2,A.shape[1]//2
        for b in s.blocks:
            if b['Name'] in s.open: B=np.where((s.raster([b],step)>-50)&(B+head>b['Position'][1]),-99,B)
        G={}
        for i in range(A.shape[0]):
            for j in range(A.shape[1]):
                h,l=max(float(A[i,j]),-4.),max(float(B[i,j]),-4.); G[(i-N,j-M)]=[h] if abs(h-l)<.3 else [h,l]
        return G
    def lost(s,G,start,sealed=('Peak','Hull','Flank'),least=6):   # tempat yang bisa dipijak pemain tetapi tidak dijalani musuh
        walk=lambda a,b,q:b>-3.9 and abs(b-a)<=1.05*q; enemy=flood(G,start,walk); sea=(min(k[0] for k in G),min(k[1] for k in G),-4); player=flood(G,sea,lambda a,b,q:b-a<=7.4)
        L={c for c in player if c[2]>-3.9 and c not in enemy and not any((c[0]+u,c[1]+v,k) in enemy and abs(k-c[2])<1.05 for u in (-1,0,1) for v in (-1,0,1) for k in G.get((c[0]+u,c[1]+v),()))}
        P=[b for b in s.blocks if b['Name'] in sealed]; L={c for c in L if not any(s.inside(c[0]*2,c[1]*2,b,1) for b in P)}; bad=[]   # puncaknya berpenghalang
        while L:
            todo=[L.pop()]; grp=list(todo)
            while todo:
                i,j,h=todo.pop()
                for c in [c for c in L if abs(c[0]-i)<=1 and abs(c[1]-j)<=1 and abs(c[2]-h)<1.5]: L.discard(c); todo.append(c); grp.append(c)
            i,j,h=grp[len(grp)//2]
            if len(grp)>least: bad.append(f'AI tidak bisa ke ({i*2}, {j*2}) lantai {h:.1f}, {len(grp)*4} stud2')
        back=flood(G,sea,lambda a,b,q:a-b<=7.4); stuck=[c for c in player if c not in back]; print('terjebak',len(stuck),stuck[:3])
        return bad
    def snap(s,x,z,label='',reach=16):   # titik isi digeser ke tempat datar terdekat
        for d in range(0,reach,2):
            for k in range(1 if d==0 else 12):
                u,v=round(x+d*math.sin(k*math.pi/6),2),round(z+d*math.cos(k*math.pi/6),2); h=s.height(u,v)
                if h>-3 and all(abs(s.height(u+p,v+q)-h)<.6 for p in (-3,0,3) for q in (-3,0,3)): return (u,round(h,3),v)
        print('titik tanpa tempat',label or (x,z)); return (u,round(h,3),v)
    def draw(s,path,top=58):   # peta: kiri lantai atas, kanan lantai bawah
        from PIL import Image
        shade=lambda h:(40,110,150) if h<-50 else (232,214,168) if h<3 else tuple(int(c*(.45+.55*min(h/top,1))) for c in (120,200,90)); out=[]
        for up in (True,False):
            s.upper=up; s.memo=None; H=s.floor(2); im=Image.new('RGB',H.shape); im.putdata([shade(h) for h in H.T.ravel()])
            for g,c in (('Enemy',(230,40,40)),('Container',(120,70,20)),('Tool',(40,90,255)),('Mark',(255,220,0)),('Guard',(0,255,120)),('FogSpawn',(240,240,255)),('Places',(255,0,255))):
                for v in s.groups.get(g,{}).values():
                    if abs(s.height(v['Position'][0],v['Position'][2])-v['Position'][1])<.2:
                        for u in (0,1):
                            for w in (0,1): im.putpixel((int(v['Position'][0]/2+im.width/2)+u,int(v['Position'][2]/2+im.height/2)+w),c)
            for d in s.decor: im.putpixel((int(d['Position'][0]/2+im.width/2),int(d['Position'][2]/2+im.height/2)),(10,60,20))
            out.append(im.resize((im.width*2,im.height*2),0))
        q=Image.new('RGB',(out[0].width*2,out[0].height)); q.paste(out[0],(0,0)); q.paste(out[1],(out[0].width,0)); q.save(path); s.upper=True
def flood(G,start,ok,dist=False,step=2):
    seen={start:0}; todo=[(0,start)]
    while todo:
        d,(i,j,h)=heapq.heappop(todo)
        if d>seen[(i,j,h)]: continue
        for u,v in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            for k in G.get((i+u,j+v),()):
                c=(i+u,j+v,k); e=d+step*math.hypot(u,v)
                if ok(h,k,math.hypot(u,v)) and e<seen.get(c,1e9): seen[c]=e; heapq.heappush(todo,(e,c))
    return seen
def node(G,p,step=2): i,j=round(p[0]/step),round(p[2]/step); return (i,j,min(G[(i,j)],key=lambda h:abs(h-p[1])))
