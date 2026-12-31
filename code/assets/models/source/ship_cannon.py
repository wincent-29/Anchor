# Meriam level 1 (StarterCannon) sebagai kit tersendiri: CannonBase (kayu + besi) & CannonBarrel. Bentuknya: player_ship_kit.build_cannon.
#   blender --background --python ship_cannon.py -- <folder .blend/.glb> <folder kerja berisi tex2/> [CHECK]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from player_ship_kit import *
build_cannon(); TRY = 'CHECK' in sys.argv; checks(stop=not TRY)
if not TRY: export('ShipCannonKit')
iron_look(); b = K('Preview', 1); man(b, 4.6, 0, -.6); b.box((0, -.3, -1), (1, 0, 0), (0, 0, 1), 16, 12, .6, 3); b.done()
shots('cannon', [((-9, 6, -9), (0, 1.8, -.9), 48), ((-8, 5.5, 8), (0, 1.7, -.6), 48), ((-15, 2.4, -1.2), (0, 2, -1.2), 60), ((1.2, 3.2, -11), (0, 2, 0), 55)], -40, (1100, 850), (-.75, .6, 0))
