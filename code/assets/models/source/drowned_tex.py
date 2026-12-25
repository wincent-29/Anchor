# Atlas bersama semua Drowned: 25 petak (5 x 5), 1024 px -> ../textures_drowned/Drowned_{Color,Normal,ORM}.png.  python drowned_tex.py
import os
GRID = 5
# nama: (warna terang, warna gelap, kasar, logam, corak); warna diredam & kontras rendah (selera user); sengaja lebih hangat & kelabu dari sketsa karena cahaya game bernada biru
CELLS = dict(skin=((112, 122, 112), (80, 92, 86), .62, 0, 'blotch'), skind=((78, 92, 90), (54, 68, 68), .62, 0, 'blotch'), abyss=((62, 74, 84), (42, 52, 62), .56, 0, 'blotch'), abyssd=((44, 53, 64), (30, 38, 48), .56, 0, 'blotch'), dark=((30, 34, 40), (18, 21, 26), .95, 0, 'flat'),
    kelp=((74, 86, 50), (50, 61, 35), .70, 0, 'grain'), kelpl=((100, 108, 64), (72, 80, 46), .70, 0, 'grain'), barn=((178, 166, 142), (134, 122, 102), .90, 0, 'bone'), tooth=((200, 186, 154), (162, 146, 114), .70, 0, 'bone'), coral=((150, 86, 74), (110, 58, 50), .84, 0, 'bone'),
    corall=((180, 130, 104), (142, 96, 76), .84, 0, 'bone'), shell=((132, 76, 62), (92, 50, 42), .55, 0, 'blotch'), rust=((132, 84, 56), (90, 57, 41), .82, .2, 'blotch'), iron=((92, 97, 104), (62, 66, 73), .56, .5, 'metal'), steel=((150, 154, 158), (112, 117, 122), .50, .55, 'metal'),
    brass=((178, 140, 76), (124, 94, 48), .48, .55, 'metal'), patina=((96, 126, 108), (66, 90, 78), .62, .3, 'blotch'), wood=((124, 86, 56), (84, 56, 36), .82, 0, 'grain'), woodd=((86, 62, 46), (58, 41, 30), .84, 0, 'grain'), rope=((170, 146, 104), (124, 104, 70), .92, 0, 'weave'),
    sail=((166, 154, 126), (126, 114, 92), .93, 0, 'weave'), shirt=((174, 162, 138), (134, 124, 104), .93, 0, 'weave'), cloth=((132, 116, 92), (94, 82, 64), .93, 0, 'weave'), coat=((58, 72, 72), (38, 50, 52), .90, 0, 'weave'), cloak=((88, 62, 70), (59, 41, 48), .92, 0, 'weave'))
NAMES = list(CELLS)
if __name__ == '__main__':
    from skeleton_tex import build
    build(os.path.normpath(os.path.dirname(os.path.abspath(__file__)) + '/../textures_drowned'), CELLS, GRID, 'Drowned', 1024)
