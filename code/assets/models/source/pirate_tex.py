# Atlas bersama semua Pirate: 30 petak (6 x 6), 1024 px -> ../textures_pirate/Pirate_{Color,Normal,ORM}.png.  python pirate_tex.py
import os
GRID = 6
# nama: (warna terang, warna gelap, kasar, logam, corak); kontras rendah (selera user), sedikit lebih hangat dari sketsa karena cahaya game bernada biru
CELLS = dict(skin1=((206, 160, 126), (182, 136, 104), .74, 0, 'flat'), skin2=((158, 114, 86), (134, 94, 70), .74, 0, 'flat'), skin3=((192, 148, 118), (168, 124, 97), .74, 0, 'flat'), skin4=((178, 132, 104), (154, 110, 85), .74, 0, 'flat'), lip=((146, 92, 78), (122, 74, 64), .70, 0, 'flat'), white=((214, 208, 192), (194, 186, 168), .5, 0, 'flat'),
    pupil=((42, 34, 30), (26, 21, 19), .45, 0, 'flat'), hair=((84, 58, 42), (72, 50, 36), .84, 0, 'flat'), black=((44, 41, 44), (38, 35, 38), .80, 0, 'flat'), felt=((46, 42, 48), (40, 36, 41), .95, 0, 'flat'), red=((118, 38, 42), (101, 33, 36), .92, 0, 'flat'), redd=((76, 27, 34), (65, 23, 29), .92, 0, 'flat'),
    redl=((168, 64, 52), (144, 55, 45), .90, 0, 'flat'), linen=((204, 194, 174), (175, 167, 150), .93, 0, 'flat'), linend=((164, 152, 130), (141, 131, 112), .93, 0, 'flat'), pants=((92, 86, 90), (79, 74, 77), .93, 0, 'flat'), pantsd=((56, 52, 58), (48, 45, 50), .93, 0, 'flat'), leather=((100, 68, 48), (86, 58, 41), .74, 0, 'flat'),
    leatherd=((58, 44, 38), (50, 38, 33), .74, 0, 'flat'), leatherl=((156, 114, 72), (134, 98, 62), .76, 0, 'flat'), iron=((94, 97, 103), (64, 66, 72), .56, .5, 'metal'), steel=((166, 170, 174), (126, 131, 136), .46, .55, 'metal'), brass=((184, 144, 76), (130, 97, 48), .48, .55, 'metal'), bronze=((164, 118, 68), (114, 78, 44), .50, .5, 'metal'),
    wood=((126, 88, 58), (86, 58, 38), .82, 0, 'grain'), woodd=((88, 63, 47), (59, 42, 31), .84, 0, 'grain'), rope=((166, 142, 102), (143, 122, 88), .92, 0, 'flat'), flag1=((168, 142, 90), (128, 105, 64), .93, 0, 'weave'), flag2=((88, 112, 124), (62, 82, 93), .93, 0, 'weave'), flag3=((178, 168, 144), (140, 130, 108), .93, 0, 'weave'))
NAMES = list(CELLS)
if __name__ == '__main__':
    from skeleton_tex import build
    build(os.path.normpath(os.path.dirname(os.path.abspath(__file__)) + '/../textures_pirate'), CELLS, GRID, 'Pirate', 1024)
