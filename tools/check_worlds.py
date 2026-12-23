"""Checks every level of worlds 4 to 10 (game/levels4.js ... levels10.js). Run from the project root:
python3 tools/check_worlds.py [world ...]
1. Reads the stored answer and plays it by the world's rule, square by square, in an order and direction that must exist.
2. Counts every answer to the dots and the features by sweeping over the board (nothing shared with tools/gen_worlds.cpp).
3. Up to 6x6 it also lists every possible route of every line and counts how they fit together; both counts must agree.
4. Counts again without the features, to make sure that they matter.
Counting ignores the direction of travel, which can only find too many answers, never too few."""
import json,sys
from multiprocessing import Pool
from pathlib import Path
root=Path(__file__).resolve().parent.parent
def read(w): src=(root/f'game/levels{w}.js').read_text(); return [{**l,'world':w} for l in json.loads(src[src.index('['):src.rindex(']')+1])]
FEATURE={4:'ice',5:'portals',6:'gates',7:'stars',8:'boulders',9:'currents',10:'gears'}
class Rule:
    """what a line may do on each square"""
    def __init__(s,lv,on=True):
        n=s.n=lv['size']; s.shape={}; s.must={}; s.mate={}; s.pair={}; s.star=set(); s.w=lv['world']
        if on:
            for c in lv.get('ice',[]): s.shape[c]='straight'
            for g in lv.get('gears',[]): s.shape[g['at']]=g['kind']
            for b in lv.get('boulders',[]): s.must[b['at']]=2*b['at']-b['hole']
            for a,b in lv.get('currents',[]): s.must[a]=b; s.must[b]=2*b-a
            for g in lv.get('gates',[]): s.pair[g['lamp']]=g['gate']; s.pair[g['gate']]=g['lamp']
            s.star=set(lv.get('stars',[]))
        for a,b in lv.get('portals',[]): s.mate[a]=b; s.mate[b]=a
    def ok(s,a,c,b):       # may a line run a-c-b?
        if c in s.mate: return s.mate[c] in (a,b)
        if c in s.shape and (c-a!=b-c)!=(s.shape[c]=='bend'): return False
        return c not in s.must or s.must[c] in (a,b)
def near(n): return [[b for b,ok in ((i-n,i>=n),(i+n,i<n*n-n),(i-1,i%n>0),(i+1,i%n<n-1)) if ok] for i in range(n*n)]
def sweep(n,ends,r):
    """An edge place holds None or (name, marks). name: a colour letter (leads back to that dot) or a number (a loose piece, whose other
    end carries the same number). marks: which special squares the piece has touched. Places n+1.. are lines travelling through a portal."""
    dot={c:'c%d'%i for i,e in enumerate(ends) for c in e}; gates=sorted({tuple(sorted(p)) for p in r.pair.items()}); bit={c:1<<(2*i+k) for i,g in enumerate(gates) for k,c in enumerate(g)}
    por=sorted({tuple(sorted(p)) for p in r.mate.items()}); slot={c:n+1+i for i,p in enumerate(por) for c in p}; stars=r.star; size=n+1+len(por)
    def tidy(s): m={}; return tuple(p and ((m.setdefault(p[0],len(m)),p[1]) if isinstance(p[0],int) else p) for p in s)
    def join(a,b): return None if stars and a&b else a|b
    def fair(m): return m==1 if stars else all((m>>2*i&3) in (0,3) for i in range(len(gates)))      # a finished line
    states={(None,)*size:1}
    for c in range(n*n):
        x=c%n; new={}; mark=(1 if c in stars else 0) or bit.get(c,0)
        def put(s,k): s=tidy(s); new[s]=new.get(s,0)+k
        def setmarks(b,name,m):
            for i,p in enumerate(b):
                if p and p[0]==name: b[i]=(name,m)
        for s,k in states.items():
            base=list(s); up,left=s[x],s[n]; base[x]=base[n]=None; have=[(p,o) for p,o in ((up,c-n),(left,c-1)) if p]
            outs=[(pl,o) for pl,o,ok in ((x,c+n,c<n*n-n),(n,c+1,x<n-1)) if ok]
            if c in slot:
                z=slot[c]
                if s[z]: have.append((s[z],r.mate[c])); base[z]=None
                elif c<r.mate[c]: outs.append((z,r.mate[c]))
            if c in dot:
                me=dot[c]; done=False
                if len(have)==1:
                    (name,m),_=have[0]
                    if name==me: fair(m) and put(base,k)
                    elif isinstance(name,int): j=next(i for i,p in enumerate(base) if p and p[0]==name); base[j]=(me,m); put(base,k)
                elif not have:
                    for pl,_ in outs: b=list(base); b[pl]=(me,0); put(b,k)
                continue
            if len(have)>2: continue
            if len(have)==2:
                ((a,ma),oa),((b,mb),ob)=have
                if not r.ok(oa,c,ob): continue
                m=join(ma,mb); m=None if m is None else join(m,mark)
                if m is None: continue
                if a==b:
                    if not isinstance(a,int) and fair(m): put(base,k)
                    continue
                if not isinstance(a,int) and not isinstance(b,int): continue
                if not isinstance(a,int): a,b=b,a
                j=next(i for i,p in enumerate(base) if p and p[0]==a); base[j]=(b,m)
                if isinstance(b,int): setmarks(base,b,m)
                put(base,k)
            elif len(have)==1:
                ((a,m),oa)=have[0]; m=join(m,mark)
                if m is None: continue
                for pl,o in outs:
                    if r.ok(oa,c,o):
                        b=list(base); b[pl]=(a,m)
                        if isinstance(a,int): setmarks(b,a,m)
                        put(b,k)
            else:
                for i in range(len(outs)):
                    for j in range(i):
                        if r.ok(outs[i][1],c,outs[j][1]): b=list(base); b[outs[i][0]]=b[outs[j][0]]=(99,mark); put(b,k)
        states=new
    return states.get((None,)*size,0)
def routes(n,ends,r,cap=1000):
    N=near(n); dots={c for e in ends for c in e}; full=(1<<n*n)-1; by=[]
    for a,b in ends:
        R=[[] for _ in range(n*n)]; path=[a]; used={a}
        def go(u):
            for v in N[u]+([r.mate[u]] if u in r.mate else []):
                if v in used or (v in dots and v!=b) or len(path)>1 and not r.ok(path[-2],u,v): continue
                if v==b:
                    p=path+[b]; q=set(p)
                    if r.star and len(q&r.star)!=1 or any(c in q and d not in q for c,d in r.pair.items()): continue
                    m=sum(1<<c for c in p); [R[c].append(m) for c in p]
                else: used.add(v); path.append(v); go(v); path.pop(); used.discard(v)
        go(a); by.append(R)
    k=0
    def fit(mask,left):
        nonlocal k
        if not left: k+=mask==full; return
        if mask==full or k>=cap: return
        c=next(c for c in range(n*n) if not mask>>c&1)
        for i in left:
            for m in by[i][c]:
                if not m&mask: fit(mask|m,left-{i})
    fit(0,frozenset(range(len(ends)))); return k
def play(lv,P,r,err):
    """draw every stored line in one stroke, by the rules as the player meets them"""
    n=lv['size']; w=lv['world']; hole={b['hole']:b['at'] for b in lv.get('boulders',[])}; done=set(); left=set(range(len(P)))
    def runs(p):
        seen=set()
        for i,c in enumerate(p):
            if c in r.must and w==8 and p[i-1]!=r.must[c]: return False
            if c in r.must and w==9 and p[i+1]!=r.must[c]: return False
            if c in hole and hole[c] not in done|seen: return False
            for g in lv.get('gates',[]):
                if c==g['gate'] and g['lamp'] not in seen: return False
            seen.add(c)
        return True
    moved=True
    while left and moved:
        moved=False
        for i in sorted(left):
            if runs(P[i]) or runs(P[i][::-1]): done|=set(P[i]); left.discard(i); moved=True; break
    if left: err.append(f'{len(left)} lines cannot be drawn by the rules')
def check(lv):
    n=lv['size']; w=lv['world']; P=[l['path'] for l in lv['lines']]; r=Rule(lv); N=near(n); err=[]; F=lv.get(FEATURE[w],[])
    if not F: err.append('has none of its world\'s own feature')
    if sorted(c for p in P for c in p)!=list(range(n*n)): err.append('does not fill every square exactly once')
    if len({l['color'] for l in lv['lines']})!=len(P): err.append('colour used twice')
    ends=[(p[0],p[-1]) for p in P]; dots={c for e in ends for c in e}
    special=[*lv.get('ice',[]),*(c for q in lv.get('portals',[]) for c in q),*(c for g in lv.get('gates',[]) for c in g.values()),*lv.get('stars',[]),*(c for b in lv.get('boulders',[]) for c in b.values()),*(c for q in lv.get('currents',[]) for c in q),*(g['at'] for g in lv.get('gears',[]))]
    if dots&set(special) or len(set(special))!=len(special): err.append('features overlap')
    for p in P:
        s=set(p); link=lambda a,b:b in N[a] or r.mate.get(a)==b
        if not all(link(a,b) for a,b in zip(p,p[1:])): err.append('broken line')
        for i,c in enumerate(p):
            if sum(x in s for x in N[c])>sum(x in N[c] for x in p[max(0,i-1):i]+p[i+1:i+2]): err.append(f'line {p} folds back beside itself')
            if 0<i<len(p)-1 and not r.ok(p[i-1],c,p[i+1]): err.append(f'line {p} breaks the rule at {c}')
        t=[i for i in range(1,len(p)-1) if all(b in N[a] for a,b in zip(p[i-1:i+1],p[i:i+2])) and p[i]-p[i-1]!=p[i+1]-p[i]]
        if any(b-a==1 for a,b in zip(t,t[1:])): err.append(f'line {p} zigzags')
        if r.star and len(s&r.star)!=1: err.append(f'line {p} does not pass one star')
        if any(c in s and d not in s for c,d in r.pair.items()): err.append(f'line {p} misses a lantern or gate')
    play(lv,P,r,err); k=sweep(n,ends,r)
    if k!=1: err.append(f'{k} answers')
    if n<7 and routes(n,ends,r)!=k: err.append('the two ways of counting disagree')
    free=0
    if w!=5:
        free=sweep(n,ends,Rule(lv,False))
        if free<2: err.append('the features are not needed')
    return bool(err),f"World {w} level {lv['level']}: {n}x{n}, {len(P)} colours, {len(F)} {FEATURE[w]} - {k} answer{f', {free} without them' if w!=5 else ''} - {'OK' if not err else 'FAIL: '+'; '.join(dict.fromkeys(err))}"
if __name__=='__main__':
    bad=0; L=[l for w in ([int(a) for a in sys.argv[1:]] or range(4,11)) for l in read(w)]
    with Pool() as pool:
        for b,line in pool.imap(check,L): bad+=b; print(line,flush=True)
    sys.exit(1 if bad else 0)
