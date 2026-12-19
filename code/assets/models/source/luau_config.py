# Membaca file Config Luau sederhana (tabel, Vector3, fungsi lokal, for) menjadi JSON, supaya skrip Blender memakai
# angka yang sama dengan game. Pakai: python luau_config.py <config.luau> <keluar.json>
import re, sys, os, math, json
TOK = re.compile(r'''\s+|--[^\n]*|(?P<n>\d+\.?\d*)|(?P<s>"[^"]*")|(?P<i>[A-Za-z_]\w*)|(?P<o>::|->|==|~=|<=|>=|\.\.|[-+*/%#(){}\[\],;.:=<>|?&])''')
class V3:
    def __init__(s, x=0., y=0., z=0.): s.X, s.Y, s.Z = float(x), float(y), float(z)
    def __add__(s, o): return V3(s.X+o.X, s.Y+o.Y, s.Z+o.Z)
    def __sub__(s, o): return V3(s.X-o.X, s.Y-o.Y, s.Z-o.Z)
    def __neg__(s): return s*-1
    def __mul__(s, k): return V3(s.X*k, s.Y*k, s.Z*k)
    def __rmul__(s, k): return s*k
    def __truediv__(s, k): return s*(1/k)
    @property
    def Magnitude(s): return math.sqrt(s.X**2+s.Y**2+s.Z**2)
    @property
    def Unit(s): return s/s.Magnitude
class Any:   # Enum & API lain yang tidak dipakai: simpan namanya saja
    def __init__(s, n): s.n = n
    def __getattr__(s, k): return Any(s.n+'.'+k)
    def __call__(s, *a): return s
class Obj: pass
def lib(**k):
    o = Obj(); o.__dict__.update(k); return o
def push(t, v): t[len(t)+1] = v
GLOBAL = {'Vector3': lib(new=V3, zero=V3(), one=V3(1,1,1), xAxis=V3(1,0,0), yAxis=V3(0,1,0), zAxis=V3(0,0,1)), 'table': lib(insert=push),
    'math': lib(deg=math.degrees, rad=math.radians, atan2=math.atan2, floor=math.floor, pi=math.pi, abs=abs, max=max, min=min), 'true': True, 'false': False, 'nil': None, 'Enum': Any('Enum'), 'Color3': Any('Color3'), 'NumberRange': Any('NumberRange')}
PREC = {'==':1,'~=':1,'<':1,'>':1,'<=':1,'>=':1,'+':3,'-':3,'*':4,'/':4,'%':4}
OPS = {'==':lambda a,b:a==b,'~=':lambda a,b:a!=b,'<':lambda a,b:a<b,'>':lambda a,b:a>b,'<=':lambda a,b:a<=b,'>=':lambda a,b:a>=b,'+':lambda a,b:a+b,'-':lambda a,b:a-b,'*':lambda a,b:a*b,'/':lambda a,b:a/b,'%':lambda a,b:a%b}
class Ret(Exception): pass
class P:
    def __init__(s, src):
        s.t = [(m.lastgroup, m.group()) for m in TOK.finditer(src) if m.lastgroup]; s.p = 0
    def pk(s, d=0): return s.t[s.p+d][1] if s.p+d < len(s.t) else ''
    def nx(s): s.p += 1; return s.t[s.p-1][1]
    def ex(s, v):
        g = s.nx()
        if g != v: raise SyntaxError(f'{v} != {g} di {s.t[s.p-5:s.p+3]}')
    def type(s):   # lewati anotasi tipe
        while True:
            if s.pk() in '({':
                d = 0
                while True:
                    g = s.nx(); d += (g in ('(', '{')) - (g in (')', '}'))
                    if d == 0: break
            else:
                s.nx()
                while s.pk() == '.': s.nx(); s.nx()
            if s.pk() == '?': s.nx()
            if s.pk() in ('|', '&', '->'): s.nx(); continue
            return
    def block(s, *end):
        out = []
        while s.pk() not in end and s.p < len(s.t): out.append(s.stat())
        return out
    def stat(s):
        g = s.pk()
        if g in ('export', 'type'):
            while s.nx() != '=': pass
            s.type(); return lambda e: None
        if g == 'local' and s.pk(1) == 'function' or g == 'function':
            s.nx(); g == 'local' and s.nx(); n = s.nx(); s.ex('('); a = []
            while s.pk() != ')':
                a.append(s.nx())
                if s.pk() == ':': s.nx(); s.type()
                if s.pk() == ',': s.nx()
            s.nx()
            if s.pk() == ':': s.nx(); s.type()
            b = s.block('end'); s.nx()
            def d(e):
                def f(*v):
                    c = Env(e); c.update(zip(a, v))
                    try: run(b, c)
                    except Ret as r: return r.args[0]
                e[n] = f
            return d
        if g == 'local':
            s.nx(); n = s.nx()
            if s.pk() == ':': s.nx(); s.type()
            s.ex('='); x = s.expr(); return lambda e: e.__setitem__(n, x(e))
        if g == 'for':
            s.nx(); n = [s.nx()]
            while s.pk() == ',': s.nx(); n.append(s.nx())
            if s.pk() == '=': s.nx(); a = s.expr(); s.ex(','); b = s.expr(); it = None
            else: s.ex('in'); it = s.expr()
            s.ex('do'); b2 = s.block('end'); s.nx()
            def loop(e):
                for kv in (it(e).items() if it else ((i,) for i in range(int(a(e)), int(b(e))+1))):
                    c = Env(e); c.update(zip(n, kv)); run(b2, c)
            return loop
        if g == 'if':
            s.nx(); c = s.expr(); s.ex('then'); b = s.block('end', 'else'); o = []
            if s.nx() == 'else': o = s.block('end'); s.nx()
            return lambda e: run(b if c(e) not in (None, False) else o, Env(e))
        if g == 'return':
            s.nx(); x = s.expr()
            def r(e): raise Ret(x(e))
            return r
        return s.expr()
    def expr(s, lv=0):
        if s.pk() == '-': s.nx(); x = s.expr(5); l = lambda e: -x(e)
        elif s.pk() == '#': s.nx(); x = s.expr(5); l = lambda e: len(x(e))
        else: l = s.prim()
        while s.pk() in PREC and PREC[s.pk()] > lv:
            o = s.nx(); l = (lambda a, f, b: lambda e: f(a(e), b(e)))(l, OPS[o], s.expr(PREC[o]))
        return l
    def args(s):
        s.ex('('); a = []
        while s.pk() != ')':
            a.append(s.expr())
            if s.pk() == ',': s.nx()
        s.nx(); return a
    def prim(s):
        k, g = s.t[s.p]; s.p += 1
        if k == 'n': v = float(g); l = lambda e: v
        elif k == 's': l = lambda e: g[1:-1]
        elif g == '(': l = s.expr(); s.ex(')')
        elif g == '{': l = s.table()
        else: l = lambda e: e[g]
        while True:
            q = s.pk()
            if q == '.': s.nx(); n = s.nx(); l = (lambda a, n: lambda e: a(e)[n] if isinstance(a(e), dict) else getattr(a(e), n))(l, n)
            elif q == '[': s.nx(); i = s.expr(); s.ex(']'); l = (lambda a, i: lambda e: a(e)[i(e)])(l, i)
            elif q == '(': l = (lambda a, z: lambda e: a(e)(*[w(e) for w in z]))(l, s.args())
            elif q == '::': s.nx(); s.type()
            else: return l
    def table(s):
        items = []
        while s.pk() != '}':
            if s.pk() == '[': s.nx(); k = s.expr(); s.ex(']'); s.ex('='); items.append((k, s.expr()))
            elif s.pk(1) == '=': n = s.nx(); s.nx(); items.append(((lambda n: lambda e: n)(n), s.expr()))
            else: items.append((None, s.expr()))
            if s.pk() in ',;': s.nx()
        s.nx()
        def mk(e):
            t = {}; i = 0
            for k, v in items:
                if k: t[k(e)] = v(e)
                else: i += 1; t[i] = v(e)
            return t
        return mk
class Env(dict):
    def __init__(s, up=None): s.up = up
    def __missing__(s, k): return s.up[k]
def run(b, e):
    for q in b: q(e)
def plain(v):
    if isinstance(v, V3): return [round(c, 5) for c in (v.X, v.Y, v.Z)]
    if isinstance(v, Any): return v.n
    if isinstance(v, dict): return [plain(x) for x in v.values()] if v and all(not isinstance(k, str) for k in v) else {str(k): plain(x) for k, x in v.items()}
    return v
def raw(path):
    g = Env(GLOBAL); g['script'] = Any('script')   # require(script.Parent.A.B) = file A/B.luau di folder yang sama
    g['require'] = lambda a: raw(os.path.join(os.path.dirname(path), *a.n.split('.')[2:])+'.luau')
    try: run(P(open(path, encoding='utf8').read()).block(), g)
    except Ret as r: return r.args[0]
def load(path): return plain(raw(path))
if __name__ == '__main__': json.dump(load(sys.argv[1]), open(sys.argv[2], 'w'))
