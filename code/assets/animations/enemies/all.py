"""Buat semua klip + periksa semua bingkai (Blender tetap satu per satu)."""
import subprocess, sys
from kit import ENEMIES
E = sys.argv[1:] or list(ENEMIES); go = lambda f, *a: [subprocess.Popen([sys.executable, f, *x], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf8') for x in a]
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8')
    for p in go('clips.py', *[[e] for e in E]): print('\n'.join(l for l in p.communicate()[0].splitlines() if not l.startswith('ok')))
    for p in go('film.py', *[['-', e, '0', '2'] for e in E]): print('\n'.join(l for l in p.communicate()[0].splitlines() if not l.endswith('bersih')))
