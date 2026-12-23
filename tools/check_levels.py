"""Checks every level in game/levels.js (Potion Works), game/levels2.js (Tiny Railway, with bridges) and game/levels3.js
(Prism Caves, with prisms). Run from the project root: python3 tools/check_levels.py [1, 2 or 3 for one world]
A bridge square is two places, over (left-right) and under (up-down); both must be used, and lines go straight across.
A prism is a square where three lines end: two colours and their mix. Which prism belongs to which mix is not shown, so every
way of pairing them is counted.
Method: list EVERY possible route for each colour, then count the ways to fit one route per colour
that cover the whole board with no overlap. (The generator searches differently, so the two check each other.)
Boards over 6x6 have too many routes to list, so there sweep.py counts alone; on smaller boards both must agree."""
import json,re,sys
from itertools import permutations
from multiprocessing import Pool
from pathlib import Path
root=Path(__file__).resolve().parent.parent; sys.path.insert(0,str(root/'tools'))
from sweep import count
def read(w): src=(root/f"game/levels{w if w>1 else ''}.js").read_text(); return [{**l,'world':w} for l in json.loads(src[src.index('['):src.rindex(']')+1])]
STEP=lambda n:{'right':1,'left':-1,'down':n,'up':-n}
def near(n): return [[b for b,ok in ((i-n,i>=n),(i+n,i<n*n-n),(i-1,i%n>0),(i+1,i%n<n-1)) if ok] for i in range(n*n)]
def places(n,B,Z=()):   # which places touch: the way under a bridge is a place of its own, and a prism is three, one for each line that ends there
    N=near(n); low={b:n*n+i for i,b in enumerate(B)}; up=lambda c:low.get(c,c); ports=lambda c:[c,n*n+2*Z.index(c),n*n+2*Z.index(c)+1] if c in Z else [c]; R=[[] for _ in range(n*n+len(B)+2*len(Z))]
    for a in range(n*n):
        for b in N[a]:
            x,y=(up(a),up(b)) if abs(a-b)==n else (a,b)
            for u in (ports(a) if Z else [x]): R[u]+=ports(b) if Z else [y]
    return R
MIX={5:{0,3},4:{0,1},2:{3,1},6:{1,2},7:{0,4}}   # as in tools/render_game_art.py
def flows(p,V):
    """a route obeys the valves if it runs straight through each one, all in the same drawing direction"""
    signs=set()
    for a,b in zip(p,p[1:]):
        for c in (a,b):
            if c in V:
                if b-a==V[c]: signs.add(1)
                elif a-b==V[c]: signs.add(-1)
                else: return False
    return len(signs)<2
def routes(n,N,a,b,blocked,V):
    out=[]; path=[a]; used={a}|blocked
    def go(u):
        for v in N[u]:
            if v==b:
                if flows(path+[b],V): out.append(tuple(path+[b]))
            elif v not in used:
                used.add(v); path.append(v); go(v); path.pop(); used.discard(v)
    go(a); return out
def answers(n,ends,V,B=(),Z=(),cap=1000):
    N=places(n,B,Z); T=n*n+len(B)+2*len(Z); seen={}
    if Z:   # each of the three lines gets a port of its own
        E=[]
        for a,z in ends:
            if z in Z: k=seen[z]=seen.get(z,-1)+1; E.append((a,z if k==0 else n*n+2*Z.index(z)+k-1))
            else: E.append((a,z))
        ends=E
    dots={c for e in ends for c in e}; full=(1<<T)-1; R=[]
    for a,b in ends: R.append([(sum(1<<c for c in p),p) for p in routes(n,N,a,b,dots-{a,b},V)])
    R=[sorted(r) for r in R]; order=sorted(range(len(R)),key=lambda i:len(R[i])); found=[]
    # every square must be covered: always branch on the first empty square
    by=[[[] for _ in range(T)] for _ in R]
    for i,r in enumerate(R):
        for m,p in r:
            for c in p: by[i][c].append((m,p))
    def go(mask,left,got):
        if len(found)>=cap: return
        if not left:
            if mask==full: found.append(dict(got))
            return
        if mask==full: return
        c=next(c for c in range(T) if not mask>>c&1)
        for i in left:
            for m,p in by[i][c]:
                if not m&mask: got[i]=p; go(mask|m,left-{i},got); del got[i]
    go(0,frozenset(range(len(R))),{}); return found
def total(n,E,V,err,B=(),Z=()):
    k=0
    for turn in permutations(Z):
        F=[(a,turn[Z.index(z)] if z in Z else z) for a,z in E]; q=count(n,F,V,B,Z); k+=q
        if n<7 and len(answers(n,F,V,B,Z))!=min(q,1000): err.append('the two ways of counting disagree')
    return k
def check(lv):
    n=lv['size']; P=[l['path'] for l in lv['lines']]; V={v['at']:STEP(n)[v['to']] for v in lv['valves']}; N=near(n); B=lv.get('bridges',[]); G={z['at']:z['mix'] for z in lv.get('prisms',[])}; Z=list(G); err=[]
    if sorted(c for p in P for c in p)!=sorted([*range(n*n),*B,*Z,*Z]): err.append('does not fill every place exactly once')
    for b in B:
        t=[(p[i]-p[i-1],p[i+1]-p[i]) for p in P for i in range(1,len(p)-1) if p[i]==b]
        if len(t)!=2 or any(x!=y for x,y in t) or {abs(x) for x,_ in t}!={1,n}: err.append(f'bridge at {b} is not crossed straight both ways')
    for z,(x,y,m) in G.items():
        if MIX.get(m)!={x,y}: err.append(f'{x} and {y} do not make {m}')
        if {l['color'] for l in lv['lines'] if l['path'][-1]==z}!={x,y,m}: err.append(f'the wrong lines end at the prism at {z}')
    if any(c in G for p in P for c in p[:-1]): err.append('a line runs on through a prism')
    if any(b not in N[a] for p in P for a,b in zip(p,p[1:])): err.append('broken line')
    if len({l['color'] for l in lv['lines']})!=len(P): err.append('colour used twice')
    ends={c for p in P for c in (p[0],p[-1])}
    if ends&set(V): err.append('valve on a dot')
    for p in P:
        s=set(p)
        if len(s)<len(p): err.append(f'line {p} crosses itself')
        if any(sum(x in s for x in N[c])>(1 if c in (p[0],p[-1]) else 2) for c in p): err.append(f'line {p} folds back beside itself')
        t=[p[i]-p[i-1]!=p[i+1]-p[i] for i in range(1,len(p)-1)]
        if any(a and b for a,b in zip(t,t[1:])): err.append(f'line {p} zigzags')
        for a,b in zip(p,p[1:]):
            if any(c in V and b-a!=V[c] for c in (a,b)): err.append(f'line {p} goes the wrong way through a valve')
    E=[(p[0],p[-1]) for p in P]; k=total(n,E,V,err,B,Z)
    if k!=1: err.append(f'{k} answers')
    elif n<7 and len(answers(n,E,V,B,Z))!=1: err.append('the answer has the prisms the other way round')
    elif n<7 and any(tuple(P[i])!=tuple(Z[(c-n*n)//2] if Z and c>=n*n else B[c-n*n] if c>=n*n else c for c in answers(n,E,V,B,Z)[0][i]) for i in range(len(P))): err.append('stored answer is not the real answer')
    note=''
    if V:
        free=total(n,E,{},err); note=f', {free} without the valves'
        if free<2: err.append('valves are not needed')
        for v in V:
            if total(n,E,{c:d for c,d in V.items() if c!=v},err)<2: err.append(f'valve at {v} is not needed')
    elif Z: note=f', {len(Z)} prism'+'s'*(len(Z)>1)
    elif B: note=f', {len(B)} bridge'+'s'*(len(B)>1)
    else:
        sys.path.insert(0,str(root)); import lv as old
        # lv.py answers 99 when it gives up on a very hard board; that is no answer either way, and is reported
        k2=old.solve(n,old.nb(n),E)[0]
        if k2==99: note=' (lv.py gave up)'
        elif k2!=1: err.append('lv.py disagrees')
    return bool(err),(f"World {lv['world']} level {lv['level']}: {n}x{n}, {len(P)} colours, {len(V)} valves - {k} answer{note} - {'OK' if not err else 'FAIL: '+'; '.join(err)}")
if __name__=='__main__':
    bad=0; L=[l for w in ([int(a) for a in sys.argv[1:]] or [1,2,3]) for l in read(w)]
    with Pool() as pool:
        for b,line in pool.imap(check,L): bad+=b; print(line,flush=True)
    sys.exit(1 if bad else 0)
