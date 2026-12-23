# Meniru sambungan combo di game tanpa Studio: klip berikutnya membaur `fade` dtk sejak CancelAt klip sebelumnya.
# python chain.py <keluaran.json> <klip:potong[:fade]> ...   lalu lihat dengan: python sketch.py <keluaran.json> <lembar.jpg> PSD
import json,sys,os; import numpy as np
from scipy.spatial.transform import Rotation as R, Slerp
A=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; sys.path.insert(0,A+'source'); from r15 import J,step,HIP_Y
def loc(f):
    W={n:np.array(m) for n,m in f['W'].items()}; W['HumanoidRootPart']=np.eye(4)[:3]; return {n:W[J[n][0]][:,:3].T@W[n][:,:3] for n in J},np.array(f['pelvis'])
F=[];prev=None;size=None
for a in sys.argv[2:]:
    n,cut,*fd=a.split(':'); d=json.load(open(A+n+'.json')); size=d['size']; fr=d['frames'][:round(float(cut)*60)+1]; fade=float(fd[0]) if fd else .07; base=prev
    for i,f in enumerate(fr):
        T,p=loc(f); w=1 if base is None else min(1,i/60/fade)
        if base is not None:
            q=base[min(i,len(base)-1)]
            if w<1: T={k:Slerp([0,1],R.from_matrix([q[0][k],T[k]]))(w).as_matrix() for k in T}; p=q[1]*(1-w)+p*w
        W={'HumanoidRootPart':(np.eye(3),np.array([0,HIP_Y,0]))}
        for k in J: W[k]=step(W[J[k][0]],k,T[k],p if k=='LowerTorso' else np.zeros(3))
        W.pop('HumanoidRootPart')
        if base is None or i: F.append(dict(t=len(F)/60,two=0,pelvis=list(p),W={k:[[*map(float,r[z]),float(c[z])] for z in range(3)] for k,(r,c) in W.items()}))
    rest=d['frames'][round(float(cut)*60):]; prev=[loc(f) for f in rest]
json.dump(dict(name='chain '+sys.argv[2],fps=60,size=size,frames=F),open(sys.argv[1],'w')); print(len(F))
