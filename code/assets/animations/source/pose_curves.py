# Kurva tiap sendi pada 8 saat dalam satu siklus: python pose_curves.py <klip.json ...>. Bandingkan dengan animasi asli Roblox (pro_clips.py).
import sys,json,numpy as np
from scipy.spatial.transform import Rotation as R
for p in sys.argv[1:]:
    d=json.load(open(p)); F=d['frames']; W=[{k:np.array(v) for k,v in f['W'].items()} for f in F]; rel=lambda w,a,b:w[a][:,:3].T@w[b][:,:3]
    e=lambda M:R.from_matrix(M).as_euler('YXZ',degrees=True)[[1,0,2]]
    n=len(W); ix=[round(i*n/8)%n for i in range(8)]; print('==',d['name'],'T',round(F[-1]['t']+1/60,3))
    def row(l,g): print(f'{l:16s}',' '.join(f'{x:6.1f}' for x in [g(W[i],F[i]) for i in ix]), '| min %.1f max %.1f'%(min(g(w,f) for w,f in zip(W,F)),max(g(w,f) for w,f in zip(W,F))))
    row('pinggul y*10',lambda w,f:f['pelvis'][1]*10)
    for a,b,nm in (('X',0,'pinggul pitch'),('X',1,'pinggul yaw'),('X',2,'pinggul roll')): row(nm,lambda w,f:e(w['LowerTorso'][:,:3])[b])
    for b,nm in enumerate(('dada pitch','dada yaw','dada roll')): row(nm,lambda w,f:e(w['UpperTorso'][:,:3])[b])
    row('kepala pitch',lambda w,f:e(w['Head'][:,:3])[0]); row('kepala yaw',lambda w,f:e(w['Head'][:,:3])[1])
    for s in ('Right','Left'):
        row(s[0]+' paha pitch',lambda w,f:np.degrees(np.arctan2(-(-w[s+'UpperLeg'][:,1])[2],-(-w[s+'UpperLeg'][:,1])[1])))
        row(s[0]+' lutut',lambda w,f:np.degrees(np.arccos(np.clip(rel(w,s+'UpperLeg',s+'LowerLeg')[1,1],-1,1))))
        row(s[0]+' kaki y*10',lambda w,f:w[s+'Foot'][1,3]*10); row(s[0]+' kaki z*10',lambda w,f:w[s+'Foot'][2,3]*10)
        row(s[0]+' lengan pitch',lambda w,f:np.degrees(np.arctan2(-(-w[s+'UpperArm'][:,1])[2],-(-w[s+'UpperArm'][:,1])[1])))
        row(s[0]+' lengan keluar',lambda w,f:np.degrees(np.arcsin((-w[s+'UpperArm'][:,1])[0]*(1 if s=='Right' else -1))))
        row(s[0]+' siku',lambda w,f:np.degrees(np.arccos(np.clip(rel(w,s+'UpperArm',s+'LowerArm')[1,1],-1,1))))
        row(s[0]+' pergelangan',lambda w,f:np.degrees(R.from_matrix(rel(w,s+'LowerArm',s+'Hand')).magnitude()))
