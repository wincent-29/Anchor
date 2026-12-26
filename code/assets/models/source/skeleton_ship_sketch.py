# Sketsa kapal faksi Skeleton d1-d4 (rev 2; tingkat = jumlah tiang). Blok kasar, bukan aset final. Pakai sketch_kit.py
#   blender --background --python skeleton_ship_sketch.py -- <folder render> [nama tampak ...]
# y = 0 di garis air, haluan = -z. Acuan: vault/References/Ref_Ship_Brig_Beam_Reach.md (lambung & buritan melengkung, layar beam reach).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from enemy_ship_sketch_kit import *

# ================= d1 SLOOP: 1 tiang
A = Ship(**SPEC['A'], aura=False, inner=(.30, .345, .39), holes={1: [(6, .29, .37), (7, .27, .42), (8, .31, .40)], -1: [(7, .56, .66), (8, .54, .62)]})
grp('A'); A.shell(); A.deck(A.D, .05, 1); [A.port(t, A.D + .55, .78) for t in (.50, .69)]; A.mast(.42, 29, .62); A.patch(1, .60, .42, 2, 1.8); A.patch(-1, .40, .46, 2, 1.8)
A.bowsprit(8.5, 3.4, .75); A.beak(.62); A.windows(A.top(1) - 1.5, 2, 1.2, 1.1); sternlamp(A, .75); wheel(A.D, A.z(.88), .9); A.shroud(.42, 20, .04); A.flag(.42, 26.6, .7)
grp('As'); A.square(.42, 26, 5.2, 7.5, 10, 1.3, tear=.25, holes=1); A.square(.42, 20, 9.6, 10.5, 12.5, 2.2); jibs(A, .42, (22,), .22, 2.2)
grp('Ac'); crew(-1.2, A.D, A.z(.86)); crew(1.4, A.D, A.z(.27), .4)

# ================= d2 BRIGANTINE: 2 tiang, layar samping besar di belakang
C = Ship(**SPEC['C'], aura=False, inner=(.50, .54, .58), holes={1: [(6, .51, .56), (7, .48, .60), (8, .50, .57)], -1: [(7, .52, .62), (8, .50, .58)]})
grp('C'); C.shell(); C.deck(C.D, .05, .74); QC = C.top(.80) + .5; C.deck(QC, .74, 1); C.bulkhead(.74, C.D, QC); [C.port(t, C.D + .5, .9) for t in (.42, .545, .67)]
for t_, h_ in ((.17, 1.6), (.235, 1.9), (.30, 1.6)):
    for g_ in (-1, 1): C.rib(t_, g_, .12, 1.0, .42, .7, h_)
C.mast(.30, 39, .82); C.mast(.62, 40, .82); C.nest(.62, 28.5, 1.5); C.bowsprit(13, 5.4, 1.); C.beak(.92, 'bone'); C.windows(C.top(1) + .2, 3, 1.5, 1.7); sternlamp(C, 1.); wheel(QC, C.z(.88)); C.patch(1, .82, .56, 2, 2.4)
C.shroud(.30, 27, .03); C.shroud(.62, 28, .03); C.flag(.62, 37, .95); C.flag(.30, 36.2, .8)
grp('Cs'); C.square(.30, 35.4, 7, 9.5, 12.5, 1.6, tear=.26); C.square(.30, 27.4, 12, 13, 15.5, 2.6); C.square(.62, 36.4, 7, 9.5, 12, 1.6, tear=.26, holes=1)
z_ = C.z(.62); C.side((0, 26.5, z_ + .9), (0, QC + 5.4, z_ + .9), (1.2, 32.5, z_ + 12), (2.6, QC + 6.8, z_ + 18.5), 2., spar=True, holes=2); jibs(C, .30, (30, 24), .19, 2.8)
grp('Cc'); crew(-1.5, QC, C.z(.865), 0, True); crew(2.4, C.D, C.z(.46), .5); crew(-2.6, C.D, C.z(.56), -.6)

# ================= d3 GALLEON: 3 tiang, celah cahaya samar
G = Ship(**SPEC['G'], aura=True, inner=(), holes={1: [(8, .335, .40), (9, .44, .50), (7, .47, .52)], -1: [(8, .42, .48), (9, .34, .39), (7, .52, .56)]})
grp('G'); G.shell(); G.deck(G.D, .05, .70); QG = G.top(.76) + 1.8; G.deck(QG, .70, 1); G.bulkhead(.70, G.D, QG); [G.port(t, G.D - 1.7, .98) for t in (.555, .635, .715, .795, .87)]
for i_, t_ in enumerate((.16, .22, .28, .34, .40)):
    for g_ in (-1, 1): G.rib(t_, g_, .10, 1.0, .48, .85, (1.8, 2.2, 2.4, 2.2, 1.8)[i_])
G.mast(.25, 47, 1.02); G.mast(.51, 52, 1.12); G.mast(.79, 43, .9, QG); G.nest(.51, 36, 1.9); G.bowsprit(17, 7., 1.3); G.beak(1.2, 'bone'); G.spine(1.0, .8); G.windows(G.top(1) + .8, 4, 1.7, 2.1); sternlamp(G, 1.35); wheel(QG, G.z(.90), 1.1); G.patch(-1, .62, .40, 2, 2.6); G.patch(1, .92, .62, 2, 2.4)
for t_, y_ in ((.25, 33), (.51, 36), (.79, 31)): G.shroud(t_, y_, .024)
G.flag(.51, 48.6, 1.2); G.flag(.25, 44, 1.); G.flag(.79, 40.2, .9)
grp('Gs')
for t_, top_, k_ in ((.25, 43.4, .92), (.51, 48, 1.)): G.square(t_, top_, 6 * k_, 9.5 * k_, 12 * k_, 1.4, tear=.28, holes=1); G.square(t_, top_ - 7.4 * k_, 9.5 * k_, 13 * k_, 16 * k_, 2.2); G.square(t_, top_ - 18.6 * k_, 12.5 * k_, 17 * k_, 19.5 * k_, 2.9, holes=3)
G.square(.79, 39.6, 7, 9, 11.5, 1.5, tear=.26, holes=1); z_ = G.z(.79); G.side((0, 30.4, z_ + 1), (0, QG + 5.6, z_ + 1), (1.4, 36.5, z_ + 11.5), (2.8, QG + 7, z_ + 18.5), 2.2, spar=True, holes=2)
jibs(G, .25, (39, 32, 25), .15, 3.2); z_, y_ = G.z(.79), G.z(.51); G.side((0, 34, z_ - 1), (0, 19.5, y_ + 3), (0, 33.6, z_ - .8), (1.8, 20, z_ - 2), 1.8)
grp('Gc'); crew(-1.8, QG, G.z(.885), 0, True); crew(3.6, G.D, G.z(.43), .6); crew(-3.6, G.D, G.z(.36), -.5); crew(2.6, G.D, G.z(.6), .4)

# ================= d4 MAN O' WAR: 4 tiang, dua geladak meriam
M = Ship(**SPEC['M'], aura=True, inner=(), holes={1: [(7, .33, .385), (8, .41, .475), (7, .50, .55), (8, .27, .31), (6, .43, .48)], -1: [(7, .40, .46), (8, .32, .37), (7, .52, .57), (8, .48, .53), (6, .35, .39)]})
grp('M'); M.shell(); M.deck(M.D, .05, .68); QM = M.top(.74) + 2.8; M.deck(QM, .68, 1); M.bulkhead(.68, M.D, QM)
for t in (.585, .655, .725, .795): M.port(t, M.D - 4.6, 1.05)
for t in (.62, .69, .76): M.port(t, M.D - 1.1, .95)
for i_, t_ in enumerate((.29, .335, .38, .425, .47, .515, .56)):
    for g_ in (-1, 1): M.rib(t_, g_, .08, 1.0, .5, 1., (2.2, 2.6, 2.9, 3., 2.9, 2.6, 2.2)[i_])
M.mast(.21, 56, 1.2); M.mast(.43, 63, 1.35); M.mast(.65, 57, 1.2); M.mast(.85, 41, .95, QM, True); M.nest(.43, 45, 2.2); M.nest(.21, 40, 1.9); M.bowsprit(22, 9, 1.6); M.beak(1.6, 'bone'); M.spine(1.3, .8)
M.windows(M.top(1) - 4.6, 4, 1.8, 2.1); M.windows(M.top(1) + 2, 5, 1.8, 2.6); sternlamp(M, 1.8); wheel(QM, M.z(.925), 1.2); M.patch(1, .90, .42, 3, 3); M.patch(-1, .62, .34, 2, 3)
for t_, y_ in ((.21, 40), (.43, 45), (.65, 41), (.85, 34)): M.shroud(t_, y_, .02)
M.flag(.43, 59, 1.5); M.flag(.21, 52.6, 1.2); M.flag(.65, 53.6, 1.2)
grp('Ms')
for t_, top_, k_ in ((.21, 52, 1.0), (.43, 58.6, 1.12), (.65, 53, 1.0)):
    M.square(t_, top_, 6.6 * k_, 10 * k_, 13 * k_, 1.6, tear=.28, holes=1); M.square(t_, top_ - 8 * k_, 10.4 * k_, 14 * k_, 17 * k_, 2.4); M.square(t_, top_ - 20.4 * k_, (13.4 if t_ < .6 else 10) * k_, 18 * k_, 20.5 * k_, 3.2, holes=2, emblem=t_ == .43)
z_ = M.z(.85); M.side((0, 36, z_ + 1), (0, QM + 6.6, z_ + 1), (1.6, 43.5, z_ + 13), (3.2, QM + 9.4, z_ + 20.5), 2.6, spar=True, holes=2, tear=.13)
jibs(M, .21, (47, 39, 31), .12, 3.8); y_ = M.z(.65); M.side((0, 37, z_ - 1), (0, 25, y_ + 3.4), (0, 36.6, z_ - .8), (1.8, 26, z_ - 2), 1.8)
grp('Mc'); crew(-2.2, QM, M.z(.91), 0, True); crew(4.4, M.D, M.z(.36), .6); crew(-4.4, M.D, M.z(.31), -.5); crew(3.4, M.D, M.z(.55), .4); crew(4, QM, M.z(.76), .3); crew(0, 45.4, M.z(.43) - 1.3)
grp('man'); man(0, 0)

SH = dict(A=A, C=C, G=G, M=M); pts = {'sea0': (0, 0, 0)}
for n_, q_ in SH.items(): pts.update({n_ + 'bow': q_.P(0, 1, 0), n_ + 'stern': (0, 0, q_.P(1, 1, 0)[2]), n_ + 'L': (-q_.W, 0, 0), n_ + 'R': (q_.W, 0, 0), n_ + 'lamp': tuple(V(q_.S(0, q_.rows[-1][1])) + V((0, 2, 1))), n_ + 'win': q_.S(q_.W * .3, q_.top(1) + (q_.hq * .2 if q_.hq else -1.5), .4),
                                       n_ + 'counter': q_.P(.95, .35, 1), n_ + 'nose': tuple(q_.nose2)})
pts.update(Ajib=(1.5, A.top(0) + 7.5, A.z(.1)), Cjib=(2, C.top(0) + 8, C.z(.06)), Cgaff=(2.6, 21, C.z(.84)), Crib=C.P(.30, .5, 1, .6), Ahole=A.P(.35, .47, 1), Cbone=C.P(.235, .5, 1, .6),
           Gjib=(2, G.top(0) + 10, G.z(.03)), Ggaff=(2.8, 27, G.z(.92)), Gaura=G.P(.47, .59, 1), Mjib=(2, M.top(0) + 13, M.z(.0)), Mgaff=(3, 33, M.z(.98)), Maura=M.P(.44, .53, 1), Mspine=tuple(M.stem(5, 1.4)), Gspine=tuple(G.stem(4, 1.2)), Mwheel=(4, 28, M.z(.43) - 4), Mrib=M.P(.425, .3, 1, .6))
studio(pts); sc.view_layers[0].freestyle_settings.linesets[0].linestyle.thickness = 1.7
v = {}
for n_, q_, h_ in (('A', A, 30), ('C', C, 41), ('G', G, 53), ('M', M, 64)):
    f_ = [n_, n_ + 's', n_ + 'c']; L_ = q_.L; m_ = (h_ - q_.draft) / 2; span = L_ * 1.75; hh = h_ + q_.draft + 3; zc = -L_ * .08; k_ = L_ / 48
    v[n_ + '_side'] = (f_, (300, m_, zc), (0, m_, zc), (1600, round(1600 * hh / span)), span)
    v[n_ + '_front'] = (f_, (0, m_, -300), (0, m_, 0), (900, 1200), hh); v[n_ + '_rear'] = ([n_, n_ + 'c'], (0, m_, 300), (0, m_, 0), (900, 1200), hh)
    v[n_ + '_hero'] = (f_, (62 * k_, 17 * k_, -64 * k_), (0, h_ / 2 - 3, -5 * k_), (1800, 1500), None, 34)
    v[n_ + '_back'] = (f_, (44 * k_, 20 * k_, 74 * k_), (0, h_ / 2 - 3, 0), (1500, 1400), None, 34)
    v[n_ + '_stern'] = ([n_, n_ + 'c'], (24 * k_, 10 * k_, 58 * k_), (0, 5 * k_, 17 * k_), (1300, 950), None, 50)
    v[n_ + '_bow'] = ([n_, n_ + 'c'], (24 * k_, 12 * k_, -58 * k_), (0, 6 * k_, -21 * k_), (1300, 950), None, 50)
run(v)
