# Mengubah animasi ASLI Roblox (Pirate, Rthro, Hero, dst.) ke format klip kita, supaya bisa diukur & digambar berdampingan dengan klip sendiri.
# python pro_clips.py <dump.txt> <folder keluaran>   lalu   python pose_curves.py <klip.json ...>   dan   ../stage/sketch.py
# Isi klipnya milik Roblox: untuk DIUKUR saja, jangan di-commit atau diunggah ulang.
# Dump dari Studio (execute_luau, maks 5 klip sekali jalan), satu baris per klip:
#   Nama=waktu;Sendi,x,y,z,rx,ry,rz;...|waktu;...    (AnimationClipProvider:GetAnimationClipAsync -> Keyframe -> Pose; r = sumbu * sudut)
# ID: PirateWalk 750785693, PirateRun 750783738, HeroWalk 616122287, HeroRun 616117076, RthroWalk 2510202577, RthroRun 2510198475, bawaan 507777826 / 507767714
import sys,glob,json,os,numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from scipy.spatial.transform import Rotation as R, Slerp
sys.path.insert(0, HERE + '/../stage'); from r15 import J,SIZE,HIP_Y,step
C={}
for f in glob.glob(sys.argv[1]):
    s=open(f,encoding='utf-8',errors='ignore').read()
    for l in s.split('\n'):
        if '=' in l and ';' in l:
            n,b=l.split('=',1); K=[]
            for k in b.split('|'):
                a=k.split(';'); K.append((float(a[0]),{x.split(',')[0]:np.array(x.split(',')[1:],float) for x in a[1:]}))
            C[n]=sorted(K,key=lambda k:k[0])
def build(n):
    K=C[n]; ts=[k[0] for k in K]; F=[]
    for t in np.arange(0,ts[-1]-1e-6,1/60):
        i=max(j for j,x in enumerate(ts) if x<=t+1e-9); i=min(i,len(K)-2); w=(t-ts[i])/(ts[i+1]-ts[i]); a,b=K[i][1],K[i+1][1]
        q={m:Slerp([0,1],R.from_rotvec([a.get(m,np.zeros(6))[3:],b.get(m,np.zeros(6))[3:]]))(w).as_matrix() for m in J}
        p=a['LowerTorso'][:3]*(1-w)+b['LowerTorso'][:3]*w
        W={'HumanoidRootPart':(np.eye(3),np.array([0,HIP_Y,0]))}
        for m in J: W[m]=step(W[J[m][0]],m,q[m],p if m=='LowerTorso' else np.zeros(3))
        W.pop('HumanoidRootPart'); F.append(dict(t=float(t),two=0,pelvis=[float(x) for x in p],W={m:[[*map(float,r[z]),float(c[z])] for z in range(3)] for m,(r,c) in W.items()}))
    json.dump(dict(name=n,fps=60,size={k:list(v) for k,v in SIZE.items()},frames=F),open(f'{sys.argv[2]}/{n}.json','w'))
if __name__=='__main__':
    for n in C: build(n)
    print(sorted(C))
