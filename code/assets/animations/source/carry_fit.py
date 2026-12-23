# Mencari pose MEMBAWA senjata berat di bahu yang muat di badan R15 (tidak menembus, siku turun, kedua tangan di gagang).
# python carry_fit.py CaptainsGreatsword   -> carry.json (lengan & senjata di ruang dada), dipakai tool_clips.held() untuk Idle, Walk, Air.
# Arah bilah & sudutnya = hasil riset (vault Ref_Greatsword_Carry): AIM = (yaw dunia, pitch). +-1 menit, hasilnya sama setiap kali dijalankan.
import json, os, sys
for k in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[k] = '2'
import numpy as np
from scipy.spatial.transform import Rotation as R
from pose_check import points, GUARD as GUARDS
from pose_fix import ik, pen, surf, thin, rot
from r15 import SIZE, J
import rigs   # avatar pemain asli: lengannya lebih ramping, jadi pose yang pas di boneka bisa melayang di sana
HERE = os.path.dirname(os.path.abspath(__file__)); AIM = dict(CaptainsGreatsword=(-185, 22)); T = sys.argv[1]
if os.environ.get('AIM'): AIM[T] = tuple(map(float, os.environ['AIM'].split(',')))   # mencoba arah lain tanpa mengubah berkas
CHEST = float(os.environ.get('CHEST', -54))   # dada diputar ke kanan sejauh ini (= hip + wst di tool_clips.IDLE): bahu kiri maju, jadi gagang yang menyilang dada tetap membuat bilah lurus ke belakang
ELBOW = float(os.environ.get('ELBOW', 48))   # lengan atas maks sejauh ini dari badan: santai = siku turun
TURN = dict(CaptainsGreatsword=38)   # putaran telapak kiri di gagang = yang dipakai klip serangan (GripTracks hanya mengenal satu putaran per klip)
# GUARD = letak pelindung tangan di sepanjang senjata: harus di DEPAN bahu, yang bersandar bilahnya
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 3   # beberapa benih sejajar: bash -c 'for s in 1 2 3; do python carry_fit.py <Tool> $s & done; wait' lalu pakai biaya terkecil
rng = np.random.default_rng(SEED); GUARD = GUARDS[T]; PT = points(T); PP = thin(PT, 150); GD = thin(PT[(PT[:, 2] < GUARD[0]) & (PT[:, 2] > GUARD[1])], 24); off = np.array([0, -.158, 0]); hc = np.array(J['Head'][1]) - np.array(J['Head'][2])
FREE = np.array([[0, .2], [-.05, .15], [-.35, .1], [-.12, .1], [-.15, .12], [-.4, .05]])   # geseran bahu yang boleh (kanan x,y,z lalu kiri), stud: cukup supaya lengan keluar dari torso, tidak sampai terlihat copot
def ev(X,full=False):
    n=len(X); yaw,pit,roll,sx,sy,sz,dist,gr,sr,sl,cy=X[:,:11].T; oR,oL=X[:,11:14],X[:,14:17]; slide=lambda W_,o: {k:(m,c_+o) for k,(m,c_) in W_.items()}   # yaw/pitch terhadap DADA
    H=R.from_euler('YXZ',np.c_[yaw,pit,roll],degrees=True).as_matrix(); d=-H[:,:,2]; g=np.c_[sx,sy,sz]-d*dist[:,None]
    a,Lr,wr=ik('Right',g-oR,H,off,sr); a=slide(a,oR); gl=g-d*(gr[:,None]); 
    # tangan kiri: putaran di gagang dipilih = telapak searah lengan bawah (24 pilihan)
    best=None
    for r in np.radians([TURN[T]]):
        Hl=H@rot(np.tile([0,0,r],(n,1))); b,Ll,wl=ik('Left',gl-oL,Hl,off,sl); b=slide(b,oL); wa=np.arccos(np.clip((np.trace(wl,axis1=-2,axis2=-1)-1)/2,-1,1))
        if best is None: best=[wa,{k:(v[0].copy(),v[1].copy()) for k,v in b.items()},Ll]
        else:
            m=wa<best[0]; best[0]=np.where(m,wa,best[0])
            for k in b:
                for i in (0,1): best[1][k][i][m]=b[k][i][m]
            best[2]=np.where(m,Ll,best[2])
    wa_r=np.arccos(np.clip((np.trace(wr,axis1=-2,axis2=-1)-1)/2,-1,1)); wa_l,b,Ll=best
    W={**{'Right'+k:v for k,v in a.items()},**{'Left'+k:v for k,v in b.items()}}
    hy=np.radians(-cy); z=0*hy; Hd=rot(np.c_[z,hy,z]); B={'UpperTorso':(np.tile(np.eye(3),(n,1,1)),np.zeros((n,3))),'Head':(Hd,np.tile(hc,(n,1)))}
    p=lambda P,M,s,Q: np.maximum(pen(P,M,SIZE[s],Q)[...,0]-.03,0)
    gun=W['RightHand']; c=0; t={}
    for q in ('UpperTorso','Head'): t['s>'+q]=p(PP,gun,q,B[q])
    t['s>RUA']=p(PP,gun,'RightUpperArm',W['RightUpperArm']); t['s>LLA']=p(PP[PP[:,2]<-.6],gun,'LeftLowerArm',W['LeftLowerArm']); t['s>LUA']=p(PP,gun,'LeftUpperArm',W['LeftUpperArm'])
    for s in ('Right','Left'):
        for k in ('LowerArm','Hand'):
            for q in ('UpperTorso','Head'): t[s+k+'>'+q]=p(surf(s+k),W[s+k],q,B[q])
        t[s+'UA>Head']=p(surf(s+'UpperArm'),W[s+'UpperArm'],'Head',B['Head']); t[s+'UA>UT']=np.maximum(p(surf(s+'UpperArm'),W[s+'UpperArm'],'UpperTorso',B['UpperTorso'])-.18,0)
    for x,y in (('RightLowerArm','LeftLowerArm'),('RightHand','LeftLowerArm'),('LeftHand','RightLowerArm'),('RightLowerArm','LeftUpperArm')): t[x+'>'+y]=p(surf(x),W[x],y,W[y])
    # celah bahu
    w=np.einsum('nij,kj->nki',gun[0],PP[PP[:,2]<GUARD[1]+.05])+gun[1][:,None]; gap=9
    for s,Q in (('UpperTorso',B['UpperTorso']),('RightUpperArm',W['RightUpperArm'])): q=np.abs(np.einsum('nki,nij->nkj',w-Q[1][:,None],Q[0]))-np.array(SIZE[s])/2; gap=np.minimum(gap,np.linalg.norm(np.maximum(q,0),axis=-1).min(1))
    up=[np.degrees(np.arccos(np.clip(W[s+'UpperArm'][0][:,1,1],-1,1))) for s in ('Right','Left')]
    cost=sum((9*v)**2 for v in t.values())+(np.maximum(gap-.08,0)*8)**2+(np.maximum(Lr-1.62,0)*20)**2+(np.maximum(Ll-1.62,0)*20)**2+(np.maximum(.8-Lr,0)*9)**2+(np.maximum(.8-Ll,0)*9)**2+sum((np.maximum(u-lim,0)/12)**2 for u,lim in zip(up,(ELBOW,ELBOW)))+.25*(np.maximum(wa_r-1.2,0)*2)**2+.25*(np.maximum(wa_l-1.2,0)*2)**2
    gz=(np.einsum('nij,kj->nki',gun[0],GD)+gun[1][:,None])[...,2].max(1); t['pelindung']=np.maximum(gz+.5,0)*.35; cost=cost+(9*t['pelindung'])**2+(np.maximum(gz+.16,0)*12)**2
    A={'UpperTorso':B['UpperTorso']}   # letak yang sama di badan avatar: panjang ruas berbeda
    for s in ('Right','Left'):
        for k,q in (('UpperArm','UpperTorso'),('LowerArm',s+'UpperArm'),('Hand',s+'LowerArm')): r_,(_,a_,b_)=W[s+k][0],rigs.J[s+k]; A[s+k]=r_,A[q][1]+(0 if k!='UpperArm' else oR if s=='Right' else oL)+np.einsum('nij,j->ni',A[q][0],a_)-np.einsum('nij,j->ni',r_,b_)
    # lengan kanan avatar: tangan ditaruh GripSimulation (Hold), dua ruas dihitung tepat seperti ArmIk
    ru,rl_,h_=(rigs.J['Right'+k] for k in ('UpperArm','LowerArm','Hand')); S=ru[1]+oR; wr_=gun[1]*rigs.RATIO+np.einsum('nij,j->ni',H,h_[2]); (Mu,cu),(Ml,cl)=A['RightUpperArm'],A['RightLowerArm']
    e0=cu+np.einsum('nij,j->ni',Mu,rl_[1]); w0=cl+np.einsum('nij,j->ni',Ml,h_[1]); a1=np.linalg.norm(rl_[1]-ru[2]); b1=np.linalg.norm(h_[1]-rl_[2]); D=wr_-S; L=np.linalg.norm(D,axis=1); La=np.clip(L,abs(a1-b1)+.01,(a1+b1)*.999); u=D/L[:,None]
    v=e0-S; v=v-u*(v*u).sum(1)[:,None]; v/=np.linalg.norm(v,axis=1)[:,None]+1e-9; co=(a1*a1+La*La-b1*b1)/(2*a1*La); e1=S+u*(a1*co)[:,None]+v*(a1*np.sqrt(np.maximum(1-co*co,0)))[:,None]; w1=S+u*La[:,None]
    def turn(M,p_,q_): p_=p_/np.linalg.norm(p_,axis=1)[:,None]; q_=q_/np.linalg.norm(q_,axis=1)[:,None]; x_=np.cross(p_,q_); s_=np.linalg.norm(x_,axis=1); return rot(x_/(s_[:,None]+1e-9)*np.arctan2(s_,(p_*q_).sum(1))[:,None])@M
    Mu=turn(Mu,e0-S,e1-S); Ml=turn(Ml,w0-e0,w1-e1); A['RightUpperArm']=Mu,S-np.einsum('nij,j->ni',Mu,ru[2]); A['RightLowerArm']=Ml,e1-np.einsum('nij,j->ni',Ml,rl_[2]); A['RightHand']=H,gun[1]*rigs.RATIO
    cost=cost+(np.maximum(L-(a1+b1)*.99,0)*20)**2+(np.maximum(np.degrees(np.arccos(np.clip(Mu[:,1,1],-1,1)))-61,0)/4)**2+(9*np.maximum(t['RightLowerArm>UpperTorso']-.12,0)*1.5)**2
    pa=lambda P,M,k,Q: np.maximum(pen(P,M,rigs.SIZE[k],Q)[...,0]-.05,0); hd=np.tile(rigs.J['Head'][1]-rigs.J['Head'][2],(n,1)); ga=A['RightHand']
    for k,Q in (('UpperTorso',A['UpperTorso']),('Head',(Hd,hd)),('RightUpperArm',A['RightUpperArm'])): t['avatar s>'+k]=pa(PP,ga,k,Q)*.8
    for s in ('RightLowerArm','RightHand'): t['avatar '+s+'>Head']=pa(surf(s),A[s],'Head',(Hd,hd))*.8; t['avatar '+s+'>UT']=np.maximum(pa(surf(s),A[s],'UpperTorso',A['UpperTorso'])-.1,0)*1.6
    for v in [k for k in t if k.startswith('avatar')]: cost=cost+(9*t[v])**2
    w=np.einsum('nij,kj->nki',ga[0],PP[PP[:,2]<GUARD[1]+.05])+ga[1][:,None]; gapa=9
    for k in ('UpperTorso','RightUpperArm'): q=np.abs(np.einsum('nki,nij->nkj',w-A[k][1][:,None],A[k][0]))-np.array(rigs.SIZE[k])/2; gapa=np.minimum(gapa,np.linalg.norm(np.maximum(q,0),axis=-1).min(1))
    t['celah avatar']=gapa*0; cost=cost+(np.maximum(gapa-.06,0)*11)**2; gz=(np.einsum('nij,kj->nki',ga[0],GD)+ga[1][:,None])[...,2].max(1); cost=cost+(np.maximum(gz+.35,0)*3)**2
    lg=ga[1]+np.einsum('nij,nj->ni',H,np.einsum('nji,nj->ni',H,W['LeftHand'][1]-gun[1])); JL=[rigs.J['Left'+k] for k in ('UpperArm','LowerArm','Hand')]; rl=np.linalg.norm(lg+np.einsum('nij,j->ni',W['LeftHand'][0],JL[2][2])-JL[0][1]-oL,axis=1)-np.linalg.norm(JL[1][1]-JL[0][2])-np.linalg.norm(JL[2][1]-JL[1][2]); t['avatar kiri lepas']=np.maximum(rl,0); cost=cost+(np.maximum(rl+.05,0)*14)**2
    cost=cost+1.2*(oR**2).sum(1)+1.2*(oL**2).sum(1)
    cost=cost+(np.maximum(t['s>RUA']-.165,0)*90)**2   # pelindung tangan tidak menancap ke lengan atas badan kotak
    wy=yaw+cy  # arah dunia kira-kira
    cost=cost+((wy-AIM[T][0])/6)**2*.5+(np.maximum(np.abs(pit-AIM[T][1])-3,0)/2)**2+(np.maximum(.66-gr,0)*9)**2
    return (cost,W,t,np.stack([gap,gapa]),up,(wa_r,wa_l),g) if full else cost
lo=np.array([-178,12,-180,.1,.8,-1.3,.5,.74,-1.2,-3.14,-24]); hi=np.array([-95,72,180,1.4,1.5,.4,2.4,1.15,3.14,3.14,0]); lo[7] = .6; lo[10], hi[10] = CHEST - 2, CHEST + 2; lo, hi = np.r_[lo, FREE[:, 0]], np.r_[hi, FREE[:, 1]]   # terakhir = putaran dada, maks 24 derajat ke kanan
if __name__=='__main__':
    n=500; X=lo+(hi-lo)*rng.random((n,len(lo))); c=ev(X)
    for g in range(110):   # evolusi diferensial
        a,b,e=X[rng.integers(0,n,n)],X[rng.integers(0,n,n)],X[np.argsort(c)[rng.integers(0,60,n)]]; F=rng.uniform(.3,.8,(n,1)); Y=np.where(rng.random((n,len(lo)))<.8,X+F*(e-X)+F*(a-b),X); Y=np.clip(Y,lo,hi); d=ev(Y); m=d<c; X[m]=Y[m]; c[m]=d[m]
    k=np.argsort(c)[:1]; r=ev(X[k],True); print(np.round(c[k],2),np.round(X[k][0],2).tolist()); print({q:round(float(v[0]),2) for q,v in r[2].items() if v[0]>.01},'celah',r[3].round(2),'siku',np.round(r[4],0).ravel(),'pergelangan',np.round(np.degrees(r[5]),0).ravel(),'tangan',r[6].round(2))
    f = f'{HERE}/carry.json' if len(sys.argv) < 3 else sys.argv[3]; o = json.load(open(f)) if os.path.exists(f) else {}; o[T] = dict(chest_yaw=round(float(X[k][0][10]), 2), arms={n: np.c_[m[0], c[0]].round(5).tolist() for n, (m, c) in r[1].items()}); json.dump(o, open(f, 'w'))
