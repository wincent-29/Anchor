# Pantai Fortress bergaya pulau lain (user 2026-12-24): hamparan pasir bertingkat 0 / -1 / -2 bertepi patah-patah, menggantikan
# lereng persegi BeachSlope / BeachCorner. Dari code/: python tools/fortress_beach.py --write ; hanya mengganti balok pantai dan
# tinggi tanaman di luar daratan, bagian lain FortressPlan tidak disentuh. Wajib `pull` dulu (Rojo_and_MCP_Workflow 5).
import sys,math;sys.path[:0]=['tools','assets/models/source']
import design_plan,luau_config
from island_kit import Island
P=luau_config.load(design_plan.path('Fortress'));S=200;I=Island(S,S);LOW,MID=-2.,-1.
TILT=(6,-5,8,-7,4,-8,5,-4)
for side in range(4):
    n=6;q=S/n
    for i in range(n):
        t=-S/2+q*(i+.5)+(3,-4,2,0)[(i+side)%4];low=(i+side)%2==0;k=TILT[(i*3+side)%8]
        def put(out,w,d,top):
            x,z=((t,-(S/2+out)),(S/2+out,t),(-t,S/2+out),(-(S/2+out),-t))[side];I.shore(x,z,*((w,d) if side%2==0 else (d,w)),top,k)
        if side==0:   # sisi dermaga: pendek & lebih rendah, supaya kapal tetap bersandar di samping dermaga dan papannya tidak tertimbun
            near=abs(t)<34;put(-3 if near else (0,4,2)[i%3],36,18,MID if near or low else 0)
            if low and not near:put(9,26,13,LOW)
            continue
        far=(0,6,3,8,1)[(i*2+side)%5];put(far,38,20,MID if low else 0)
        if low:put(far+12,28,14,LOW)
for x,z,w,d,y in((99,-99,34,26,-38),(98,99,38,26,37),(-99,99,34,28,-44),(-99,-98,38,26,36)):I.rock(x,z,w,d,MID,y,'Sand','Shore',-14.4)
for b in I.blocks:b['Tone']='Beach'
def height(x,z):
    top=0 if max(abs(x),abs(z))<S/2 else -99
    for b in I.blocks:
        if I.inside(x,z,b):top=max(top,b['Position'][1]+b['Size'][1])
    return top
B=P['Blocks'];at=next(i for i,b in enumerate(B) if b['Name'] in('BeachSlope','Shore'));B=[b for b in B if b['Name'] not in('BeachSlope','BeachCorner','Shore')];B[at:at]=I.blocks;P['Blocks']=B
moved=0
for d in P['Decor']:
    x,y,z=d['Position']
    if max(abs(x),abs(z))<S/2-1:continue
    h=height(x,z)
    if h<-50:sys.exit(f"tanaman di laut: {d}")
    d['Position']=(x,round(h-.1,3),z);moved+=1
flat=I.blocks;print('pelat',len(flat),'tanaman digeser tinggi',moved,'jangkauan',{s:round(max(math.hypot(1,0)*max(c for c in range(100,140) if any(height(*((u,-c),(c,u),(u,c),(-c,u))[s])>-50 for u in range(-100,101,4))),0)) for s in range(4)})
if '--write' in sys.argv:design_plan.write('Fortress',P)
