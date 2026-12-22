import random,time,sys
def nb(n): return [[b for b in ((i-n) if i>=n else -1,(i+n) if i<n*n-n else -1,(i-1) if i%n else -1,(i+1) if i%n<n-1 else -1) if b>=0] for i in range(n*n)]
def turns(p): return [p[i]-p[i-1]!=p[i+1]-p[i] for i in range(1,len(p)-1)]
def clean(p,N):
    s=set(p)
    if any(sum(x in s for x in N[c])>(1 if c in (p[0],p[-1]) else 2) for c in p): return False
    t=turns(p); return not any(t[i] and t[i+1] and t[i+2] for i in range(len(t)-2))
def partition(n,N,k):
    free=set(range(n*n)); ps=[]
    while free:
        s=min(free,key=lambda c:(sum(x in free for x in N[c]),random.random())); p=[s]; L=random.randint(n-1,2*n+1)
        while len(p)<L:
            o=[x for x in N[p[-1]] if x in free and x not in p and clean(p+[x],N)]
            if not o: break
            o.sort(key=lambda x:sum(y in free and y not in p for y in N[x])+random.random()*1.3); p.append(o[0])
        if len(p)<3 or len(ps)==k: return None
        free-=set(p); ps.append(p)
    return ps if len(ps)==k else None
def solve(n,N,ends,cap=400000):
    g=[-1]*(n*n); k=len(ends); head=[a for a,b in ends]; goal=[b for a,b in ends]; done=[False]*k
    for i,(a,b) in enumerate(ends): g[a]=g[b]=i
    sols=0; nodes=0
    def dead():
        act={}
        for i in range(k):
            if not done[i]: act[head[i]]=i; act[goal[i]]=i
        seen=set(); reach=[False]*k
        for c in range(n*n):
            if g[c]<0 and c not in seen:
                st=[c]; seen.add(c); touch={}
                while st:
                    u=st.pop(); free=0
                    for v in N[u]:
                        if g[v]<0:
                            free+=1
                            if v not in seen: seen.add(v); st.append(v)
                        elif v in act:
                            free+=1; touch.setdefault(act[v],set()).add(v)
                    if free<2: return True
                ok=False
                for i,s in touch.items():
                    if head[i] in s and goal[i] in s: ok=True; reach[i]=True
                if not ok: return True
        return any(not done[i] and not reach[i] and goal[i] not in N[head[i]] for i in range(k))
    def rec():
        nonlocal sols,nodes
        nodes+=1
        if nodes>cap or sols>1: return
        best=None
        for i in range(k):
            if done[i]: continue
            m=[v for v in N[head[i]] if g[v]<0 or v==goal[i]]
            if best is None or len(m)<len(best[1]): best=(i,m)
        if best is None:
            if -1 not in g: sols+=1
            return
        i,m=best; h=head[i]
        for v in m:
            if v==goal[i]:
                done[i]=True
                if not dead(): rec()
                done[i]=False
            else:
                g[v]=i; head[i]=v
                if not dead(): rec()
                g[v]=-1; head[i]=h
    rec()
    return sols if nodes<=cap else 99, nodes
def make(n,k,secs):
    N=nb(n); best=None; t=time.time(); found=0
    while time.time()-t<secs or (not best and time.time()-t<secs*3):
        ps=partition(n,N,k)
        if not ps: continue
        man=lambda p:abs(p[0]//n-p[-1]//n)+abs(p[0]%n-p[-1]%n)
        wrap=sum(len(p)-1>man(p) for p in ps)
        if wrap<3 or any(man(p)==1 for p in ps) or sum(not any(turns(p)) for p in ps)>1: continue
        s,nodes=solve(n,N,[(p[0],p[-1]) for p in ps],60000)
        if s!=1: continue
        found+=1; score=nodes+200*sum(len(p)-1-man(p) for p in ps)
        if not best or score>best[0]: best=(score,ps,nodes,wrap)
    print(n,found,best and best[2:],file=sys.stderr); return best[1] if best else None
