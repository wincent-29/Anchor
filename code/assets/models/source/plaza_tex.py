# Tekstur post Plaza: PostRoof 1024 (4 baris genteng: biru laut, ungu, emas tua, biru tua), PostCloth 512 (ungu, biru langit, merah marun, lembayung)
# Jalankan dari folder kerja: python plaza_tex.py  (butuh tex.py + folder tex2/)
import numpy as np, sys
sys.argv=['x','tex2']; exec(open('tex.py').read().split("def wood(")[0])
src=open('crew_hall_tex.py',encoding='utf8').read()
H,W=256,1020
exec(src[src.index('def row(base)'):src.index('p=[row(')])
p=[row(c) for c in((.20,.43,.56),(.40,.27,.53),(.80,.58,.24),(.20,.27,.42))]
save('PostRoof',*[np.concatenate([q[i] for q in p],0) for i in range(3)],.35)
H,W=128,512
exec(src[src.index('def kain(c)'):src.index('q=[kain(')])
q=[kain(c) for c in((.37,.21,.50),(.33,.56,.68),(.45,.11,.14),(.66,.55,.80))]
save('PostCloth',*[np.concatenate([x[i] for x in q],0) for i in range(3)],.6)
