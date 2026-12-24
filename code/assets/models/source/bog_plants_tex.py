# Tekstur tanaman tema Bog. Jalankan dari folder kerja berisi tex2/, mist_forest_tex.py & birch_meadow_tex.py: python bog_plants_tex.py
# BogBark 1024: separuh kiri = kulit hidup (cokelat abu, bersisik, berlumut), separuh kanan = kayu mati tanpa kulit (abu perak, retak tegak).
#   Berulang seperti BirchBark: satu putaran batang memakai u .012-.4886 (kayu mati + .5).
# BogLeaf 1024 + alpha (piksel, y ke bawah). Petaknya sama dengan daftar R di bog_plants.py:
#   baris 0-338    : rumpun daun zaitun | rumpun daun kuning kusam | lumut janggut menggantung
#   baris 344-600  : daun padat | lumut hijau | lumut merah karat | (tangkai alang, tongkol cokelat / kapas 1, kapas 2)
#   baris 608-1020 : helai alang-alang | helai rumput kapas | ranting semak rawa
SRC=open('birch_meadow_tex.py',encoding='utf8').read()
exec(SRC.split('lent=dashes')[0])   # alat: noise, sm, soft, out, normal, nz, wide, dashes
R=np.random.default_rng(27);r=random.Random(27)
# ---------- kulit kayu ----------
rib=nz(34,13);fib=nz(22,2.2);crack=sm(-1.5,-.6,rib);plate=sm(-1.9,-1.0,nz(9,26))
hb=crack*(.55+.45*plate);B=np.array([.375,.325,.270])[None,None]*((.80+.22*hb)*(1+.025*fib+.03*nz(60,60)))[...,None]
m=(sm(.35,1.6,nz(48,36)+(1-hb)*.5)*.70)[...,None];B=B*(1-m)+np.array([.300,.340,.165])*(1+.07*nz(3,3))[...,None]*m
grain=nz(120,4.5);split=sm(1.35,2.05,nz(95,4.0));hd=1-.75*split+.10*nz(40,2)
D_=np.array([.585,.560,.505])[None,None]*(1+.035*grain+.02*nz(50,1.6)+.03*nz(80,60))[...,None];D_=D_*(1-.40*split[...,None])
m=(sm(1.0,2.3,nz(70,40))*.35)[...,None];D_=D_*(1-m)+np.array([.44,.46,.31])*m
out('BogBark_Color',np.concatenate([wide(B),wide(D_)],1));normal('BogBark_Normal',np.concatenate([wide(hb),wide(hd)],1),1.4);out('BogBark_Roughness',np.full((1024,1024),.94))
# ---------- atlas daun ----------
exec(SRC[SRC.index('Q=2;N=1024*Q'):SRC.index('YEL=[')]);exec(SRC[SRC.index('def leaf('):SRC.index('mat_(2,2,336')])
OLI=[(92,104,50),(102,113,56),(82,95,47),(112,120,60),(90,99,45)];DULL=[(124,124,60),(116,119,56),(132,128,64),(110,115,54)];BEARD=[(122,130,96),(108,117,84),(136,142,108)]
MG=[(112,126,48),(126,138,56),(98,114,44),(142,148,66)];MR=[(140,86,52),(148,96,56),(134,102,54),(146,112,60),(126,118,54)];REED=[(142,136,76),(126,126,68),(160,148,88),(112,117,62),(170,152,96)];GR=[(104,118,58),(118,128,66),(92,108,52),(140,136,76)]
NEED=[(0,.2),(.2,.8),(.55,1),(.85,.6),(1,0)]
mat_(2,2,336,OLI,NEED,(24,36),.34,260,23);mat_(343,2,336,DULL,NEED,(24,36),.34,260,23)
TUFT=[(.08,.50),(.20,.84),(.32,.58),(.44,.97),(.57,.66),(.69,.90),(.81,.46),(.92,.70)]
for i in range(120):   # lumut janggut: berkas terpisah
    tx,tl=TUFT[i%8];o=r.gauss(0,.020);X=(692+(tx+o)*320)*Q;L=tl*r.uniform(.55,1)*(1-min(.5,abs(o)*9))*328*Q;p=r.uniform(0,6);am=r.uniform(2,5)*Q;c=col_(r.choice(BEARD),r.uniform(.72,1.08));w=r.uniform(3,6)*Q;P=[(X+am*math.sin(j*.5+p),6*Q+L*j/16) for j in range(17)]
    for j in range(16):D.line(P[j:j+2],fill=c,width=max(2,int(w*(1-j/18))))
tile(0,344,256,256,(66,76,38),OLI,NEED,(22,32),.40,1000,.72,1.0)
def moss_(x0,pal,base):   # bintang-bintang lumut sphagnum
    global D
    S_=Image.new('RGBA',(256*Q,256*Q),base+(255,));K_=D;D=ImageDraw.Draw(S_)
    for i in range(620):
        X,Y=r.uniform(0,256)*Q,r.uniform(0,256)*Q;s=r.uniform(8,13)*Q;c=r.choice(pal);a0=r.uniform(0,6)
        for j in range(7):leaf(X,Y,a0+j*.898,s,col_(c,.80+.24*i/620)[:3],.42,NEED)
        D.ellipse([X-2*Q,Y-2*Q,X+2*Q,Y+2*Q],fill=col_(c,1.14))
    D=K_;F.paste(S_,(x0*Q,344*Q))
moss_(256,MG,(86,98,38));moss_(512,MR+MG[:2]+MR[:2],(104,92,42))
D.rectangle([768*Q,344*Q,896*Q-1,472*Q-1],fill=(138,136,76,255))
for i in range(8):D.line([((772+i*16)*Q,344*Q),((772+i*16)*Q,471*Q)],fill=(122,121,66,255),width=5*Q)
S_=Image.new('RGBA',(128*Q,128*Q),(92,60,38,255));d_=ImageDraw.Draw(S_)
for i in range(2600):X,Y=r.uniform(0,128)*Q,r.uniform(0,128)*Q;s=r.uniform(1.5,3)*Q;d_.ellipse([X-s/2,Y-s/2,X+s/2,Y+s/2],fill=col_((96,63,40),r.uniform(.86,1.14)))
F.paste(S_,(896*Q,344*Q))
for cx in(832,960):   # gumpalan kapas: serat halus menyebar, bawahnya sedikit menjuntai
    for i in range(420):
        a=r.uniform(0,6.3);l=r.uniform(.45,1)*(54+7*math.sin(a))*(1+.10*math.sin(a*5+cx));q=r.uniform(0,.3)*50;b=r.uniform(0,6.3);X,Y=cx+math.cos(b)*q*.6,536+math.sin(b)*q*.6
        D.line([(X*Q,Y*Q),((cx+math.cos(a)*l)*Q,(536+math.sin(a)*l)*Q)],fill=col_((214,208,190),r.uniform(.90,1.06)),width=int(r.uniform(2.5,5)*Q))
def grassy(x0,x1,n,pal,wd,lo,hi,sp,cv):   # helai tegak meruncing
    m=(x0+x1)/2
    for i in range(n):
        t=i/n;x=x0+34+(i*61.8)%(x1-x0-68);h=(lo+(hi-lo)*((i*.618)%1))*404;le=(x-m)/(x1-x0)*r.uniform(10,sp)+r.uniform(-cv,cv);c=r.choice(pal);w=r.uniform(*wd);f=lambda j:(x+le*(j/12)**1.9,1021-h*j/12);W_=lambda j:w/2*(1-(j/12)**2.2)+.5
        D.polygon([((f(j)[0]-W_(j))*Q,f(j)[1]*Q) for j in range(13)]+[(f(j)[0]*Q,f(j)[1]*Q) for j in range(12,-1,-1)],fill=col_(c,(.80+.2*t)*.95));D.polygon([((f(j)[0]+W_(j))*Q,f(j)[1]*Q) for j in range(13)]+[(f(j)[0]*Q,f(j)[1]*Q) for j in range(12,-1,-1)],fill=col_(c,(.80+.2*t)*1.05))
grassy(2,332,32,REED,(9,14),.45,.98,60,14);grassy(340,664,46,GR,(4.5,7),.45,.97,70,18)
for i in range(9):   # ranting semak rawa: tegak, daun kecil berselang
    x=722+i*32+r.uniform(-5,5);h=r.uniform(.60,.96)*400;le=(x-850)/170*30;P=[((x+le*(j/16)**1.5)*Q,(1021-h*j/16)*Q) for j in range(17)];D.line(P,fill=(104,72,50,255),width=4*Q)
    for j in range(3,17):
        for sg in(-1,1):leaf(P[j][0],P[j][1],-math.pi/2+sg*r.uniform(.55,1.0),r.uniform(26,34)*Q*(1-.35*j/17),col_(r.choice(OLI+MR[:2] if j>11 else OLI),r.uniform(.9,1.12))[:3],.40,NEED)
F=F.resize((1024,1024),Image.LANCZOS);a=np.asarray(F,float)/255;al=a[...,3];rgb=a[...,:3];ok=al>.5
for s in(2,6,16,48,120):   # warna dilebarkan ke piksel transparan
    g=lambda q:soft(np.asarray(q,float),s);W=g(al>.5);f=np.dstack([g(a[...,i]*(al>.5)) for i in range(3)])/np.maximum(W,1e-3)[...,None]
    new=(W>.02)&~ok;rgb=np.where(new[...,None],f,rgb);ok=ok|new
out('BogLeaf_Color',np.dstack([np.clip(rgb*(1+.025*noise(1024,1.2)[...,None]),0,1),al>.45]))
normal('BogLeaf_Normal',np.asarray(F.convert('L').filter(ImageFilter.GaussianBlur(1.8)),float)/255*al,1.2);out('BogLeaf_Roughness',np.full((1024,1024),.92))
P=Image.new('RGB',(1640,820),(150,176,200));P.paste(Image.open('tex2/BogBark_Color.png').resize((800,800)),(10,10));f=Image.open('tex2/BogLeaf_Color.png').resize((800,800));P.paste(f,(830,10),f);P.save('prev_bog.png')
