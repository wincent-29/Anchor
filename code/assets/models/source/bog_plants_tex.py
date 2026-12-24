# Tekstur tanaman tema Bog (acuan user: bioma bog ARK). Jalankan dari folder kerja berisi tex2/, mist_forest_tex.py & birch_meadow_tex.py: python bog_plants_tex.py
# BogBark 1024: separuh kiri = kulit gelap berlumut sebagian, separuh kanan = kulit yang tertutup lumut tebal.
#   Berulang seperti BirchBark: satu putaran batang memakai u .012-.4886 (lumut + .5).
# BogLeaf 1024 + alpha (piksel, y ke bawah). Petaknya sama dengan daftar R di bog_plants.py:
#   baris 0-338    : rumpun daun hijau tua | rumpun daun hijau terang | tirai lumut menggantung
#   baris 344-600  : daun padat | lumut | daun teratai | (tangkai, tongkol / kantong semar, kelopak putih)
#   baris 608-1020 : helai alang-alang | pelepah pakis | semak berdaun
SRC=open('birch_meadow_tex.py',encoding='utf8').read()
exec(SRC.split('lent=dashes')[0])   # alat: noise, sm, soft, out, normal, nz, wide
R=np.random.default_rng(27);r=random.Random(27)
# ---------- kulit kayu ----------
rib=nz(40,12);fib=nz(22,2.2);hb=sm(-1.5,-.4,rib)*(.6+.4*sm(-1.9,-1.0,nz(9,26)));fuzz=nz(2.2,2.2);lump=nz(16,16)
MO=np.array([.255,.355,.125])[None,None]*(1+.10*fuzz+.11*lump+.05*nz(50,50))[...,None]
B=np.array([.265,.235,.190])[None,None]*((.78+.24*hb)*(1+.025*fib))[...,None]
def blend(lo,hi):m=sm(lo,hi,nz(46,34)+.25*fuzz+(1-hb)*.4)[...,None];return B*(1-m*.92)+MO*m*.92,hb*(1-m[...,0])+(.85+.10*fuzz+.12*lump)*m[...,0]
a,ha=blend(-.1,.7);b,hb_=blend(-2.6,-1.5)
out('BogBark_Color',np.concatenate([wide(a),wide(b)],1));normal('BogBark_Normal',np.concatenate([wide(ha),wide(hb_)],1),1.5);out('BogBark_Roughness',np.full((1024,1024),.95))
# ---------- atlas daun ----------
exec(SRC[SRC.index('Q=2;N=1024*Q'):SRC.index('YEL=[')]);exec(SRC[SRC.index('def leaf('):SRC.index('mat_(2,2,336')])
DK=[(50,84,40),(57,93,44),(44,75,38),(64,100,46),(54,88,46)];LT=[(74,112,48),(84,122,52),(66,102,46),(92,130,58)];MG=[(82,106,40),(94,118,46),(70,94,38),(106,128,54)];HG=[(74,96,50),(62,84,44),(86,106,58)];REED=[(66,96,50),(56,84,46),(80,108,56),(98,116,60),(72,102,48)]
OVAL=[(0,.1),(.15,.62),(.42,1),(.72,.74),(1,0)];NEED=[(0,.2),(.2,.8),(.55,1),(.85,.6),(1,0)]
mat_(2,2,336,DK,OVAL,(22,32),.50,330,25);mat_(343,2,336,LT,OVAL,(22,32),.50,330,25)
TIP=[.62,.86,.52,.97,.70,.90,.58,.80,.48]
for i in range(9):   # tirai lumut: untaian lebat berserabut, bukan garis tipis
    x=706+i*36;l=TIP[i]*326
    for j in range(210):
        t=(j/210)**.9;w=19*(1-t)**.55+3;X=x+r.gauss(0,.45)*w+5*math.sin(t*7+i);Y=5+t*l;s=r.uniform(8,15);leaf(X*Q,Y*Q,math.pi/2+r.uniform(-.7,.7),s*Q,col_(r.choice(HG),r.uniform(.78,1.10))[:3],.40,NEED)
tile(0,344,256,256,(34,58,30),DK,OVAL,(20,30),.52,1100,.66,1.0)
S_=Image.new('RGBA',(256*Q,256*Q),(66,88,34,255));K_=D;D=ImageDraw.Draw(S_)
for i in range(1500):X,Y=r.uniform(0,256)*Q,r.uniform(0,256)*Q;leaf(X,Y,r.uniform(0,6.3),r.uniform(7,12)*Q,col_(r.choice(MG),.80+.24*i/1500)[:3],.45,NEED)
D=K_;F.paste(S_,(256*Q,344*Q))
cx,cy=640*Q,472*Q   # daun teratai dari atas, bertakik
P=[(cx+math.cos(a)*q,cy+math.sin(a)*q) for a,q in [(.16+(6.283-.32)*i/60,(120+2.5*math.sin(i*1.9))*Q) for i in range(61)]]+[(cx+10*Q,cy)];D.polygon(P,fill=(62,98,48,255))
for i in range(15):a=.30+i*.405;D.line([(cx,cy),(cx+math.cos(a)*108*Q,cy+math.sin(a)*108*Q)],fill=(76,112,56,255),width=3*Q)
D.line(P[:-1],fill=(84,112,54,255),width=5*Q)
D.rectangle([768*Q,344*Q,896*Q-1,472*Q-1],fill=(84,108,56,255))
for i in range(8):D.line([((772+i*16)*Q,344*Q),((772+i*16)*Q,471*Q)],fill=(72,96,48,255),width=5*Q)
S_=Image.new('RGBA',(128*Q,128*Q),(84,56,36,255));d_=ImageDraw.Draw(S_)
for i in range(2600):X,Y=r.uniform(0,128)*Q,r.uniform(0,128)*Q;s=r.uniform(1.5,3)*Q;d_.ellipse([X-s/2,Y-s/2,X+s/2,Y+s/2],fill=col_((88,59,38),r.uniform(.86,1.14)))
F.paste(S_,(896*Q,344*Q))
g0,g1,g2=np.array((200,112,48)),np.array((172,66,38)),np.array((82,104,50))
for y_ in range(128*Q):   # kantong semar: jingga di mulut, merah, lalu hijau di pangkal
    t=y_/(128*Q);c=g0+(g1-g0)*min(1,t/.45) if t<.45 else g1+(g2-g1)*min(1,(t-.45)/.22);D.line([(768*Q,472*Q+y_),(896*Q-1,472*Q+y_)],fill=tuple(int(v) for v in c)+(255,))
for i in range(11):D.line([((773+i*12)*Q,472*Q),((773+i*12)*Q,556*Q)],fill=(158,62,38,255),width=2*Q)
D.rectangle([896*Q,472*Q,1024*Q-1,600*Q-1],fill=(206,206,190,255))
for i in range(9):D.line([((902+i*15)*Q,472*Q),((902+i*15)*Q,600*Q)],fill=(192,196,176,255),width=3*Q)
D.rectangle([896*Q,582*Q,1024*Q-1,600*Q-1],fill=(204,170,74,255))
for i in range(40):   # alang-alang
    t=i/40;x=26+(i*61.8)%280;h=(.45+.53*((i*.618)%1))*404;le=(x-167)/330*50+r.uniform(-12,12);c=r.choice(REED);w=r.uniform(8,13);f=lambda j:(x+le*(j/12)**1.9,1021-h*j/12);W_=lambda j:w/2*(1-(j/12)**2.2)+.5
    for sg,k_ in((-1,.94),(1,1.06)):D.polygon([((f(j)[0]+sg*W_(j))*Q,f(j)[1]*Q) for j in range(13)]+[(f(j)[0]*Q,f(j)[1]*Q) for j in range(12,-1,-1)],fill=col_(c,(.74+.28*t)*k_))
for i in range(15):   # pelepah pakis
    t=i/15;y_=996-364*t;s=(148*math.sin(math.pi*min(1,.20+.80*t)**.85)+8)
    for sg in(-1,1):
        a=-math.pi/2+sg*(1.30-.40*t);n_=9
        for j in range(n_):
            q=(j+.5)/n_
            for b_ in(-1,1):leaf((502+math.cos(a)*s*q)*Q,(y_+math.sin(a)*s*q)*Q,a+b_*.75,(s*.12*(1-.6*q)+4)*Q,col_((74,112,50) if b_>0 else (62,98,46),1.0)[:3],.55,OVAL)
D.line([(502*Q,614*Q),(502*Q,1021*Q)],fill=(88,104,56,255),width=5*Q)
for i in range(9):   # semak berdaun lebar
    x=722+i*32+r.uniform(-5,5);h=r.uniform(.60,.95)*400;le=(x-850)/170*28;P=[((x+le*(j/12)**1.5)*Q,(1021-h*j/12)*Q) for j in range(13)];D.line(P,fill=(70,74,42,255),width=4*Q)
    for j in range(2,13):
        for sg in(-1,1):leaf(P[j][0],P[j][1],-math.pi/2+sg*r.uniform(.5,1.05),r.uniform(33,44)*Q*(1-.35*j/13),col_(r.choice(DK+LT),r.uniform(.9,1.1))[:3],.46,OVAL)
D.rectangle([1021*Q,604*Q,N,N],fill=(0,0,0,0));D.rectangle([664*Q,604*Q,682*Q,N],fill=(0,0,0,0))
F=F.resize((1024,1024),Image.LANCZOS);a=np.asarray(F,float)/255;al=a[...,3];rgb=a[...,:3];ok=al>.5
for s in(2,6,16,48,120):   # warna dilebarkan ke piksel transparan
    g=lambda q:soft(np.asarray(q,float),s);W=g(al>.5);f=np.dstack([g(a[...,i]*(al>.5)) for i in range(3)])/np.maximum(W,1e-3)[...,None]
    new=(W>.02)&~ok;rgb=np.where(new[...,None],f,rgb);ok=ok|new
out('BogLeaf_Color',np.dstack([np.clip(rgb*(1+.025*noise(1024,1.2)[...,None]),0,1),al>.45]))
normal('BogLeaf_Normal',np.asarray(F.convert('L').filter(ImageFilter.GaussianBlur(1.8)),float)/255*al,1.2);out('BogLeaf_Roughness',np.full((1024,1024),.92))
P=Image.new('RGB',(1640,820),(150,176,200));P.paste(Image.open('tex2/BogBark_Color.png').resize((800,800)),(10,10));f=Image.open('tex2/BogLeaf_Color.png').resize((800,800));P.paste(f,(830,10),f);P.save('prev_bog.png')
