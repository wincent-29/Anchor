# Atlas bersama semua Pirate: 30 petak (6 x 6), 1024 px -> ../textures_pirate/Pirate_{Color,Normal,ORM}.png.  python pirate_tex.py
import os
GRID = 6
# nama: (warna terang, warna gelap, kasar, logam, corak); kontras rendah (selera user), sedikit lebih hangat dari sketsa karena cahaya game bernada biru
CELLS = dict(skin1=((206, 160, 126), (182, 136, 104), .74, 0, 'flat'), skin2=((158, 114, 86), (134, 94, 70), .74, 0, 'flat'), skin3=((192, 148, 118), (168, 124, 97), .74, 0, 'flat'), skin4=((178, 132, 104), (154, 110, 85), .74, 0, 'flat'), lip=((146, 92, 78), (122, 74, 64), .70, 0, 'flat'), white=((214, 208, 192), (194, 186, 168), .5, 0, 'flat'),
    pupil=((42, 34, 30), (26, 21, 19), .45, 0, 'flat'), hair=((94, 66, 46), (62, 43, 31), .84, 0, 'grain'), black=((52, 48, 48), (31, 29, 30), .80, 0, 'grain'), felt=((58, 54, 56), (38, 36, 38), .95, 0, 'weave'), red=((136, 57, 49), (99, 41, 38), .92, 0, 'weave'), redd=((104, 40, 40), (72, 28, 30), .92, 0, 'weave'),
    redl=((176, 82, 60), (138, 58, 44), .90, 0, 'weave'), linen=((190, 176, 148), (152, 138, 112), .93, 0, 'weave'), linend=((156, 142, 114), (120, 108, 84), .93, 0, 'weave'), pants=((120, 114, 106), (88, 83, 77), .93, 0, 'weave'), pantsd=((82, 78, 78), (57, 54, 55), .93, 0, 'weave'), leather=((124, 84, 56), (86, 57, 38), .74, 0, 'blotch'),
    leatherd=((84, 59, 44), (56, 39, 30), .74, 0, 'blotch'), leatherl=((158, 116, 76), (120, 85, 54), .76, 0, 'blotch'), iron=((94, 97, 103), (64, 66, 72), .56, .5, 'metal'), steel=((166, 170, 174), (126, 131, 136), .46, .55, 'metal'), brass=((184, 144, 76), (130, 97, 48), .48, .55, 'metal'), bronze=((164, 118, 68), (114, 78, 44), .50, .5, 'metal'),
    wood=((126, 88, 58), (86, 58, 38), .82, 0, 'grain'), woodd=((88, 63, 47), (59, 42, 31), .84, 0, 'grain'), rope=((174, 150, 108), (128, 108, 74), .92, 0, 'weave'), flag1=((168, 142, 90), (128, 105, 64), .93, 0, 'weave'), flag2=((88, 112, 124), (62, 82, 93), .93, 0, 'weave'), flag3=((178, 168, 144), (140, 130, 108), .93, 0, 'weave'))
NAMES = list(CELLS)
if __name__ == '__main__':
    from skeleton_tex import build
    build(os.path.normpath(os.path.dirname(os.path.abspath(__file__)) + '/../textures_pirate'), CELLS, GRID, 'Pirate', 1024)
