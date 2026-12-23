"""Counts the answers to a board by sweeping over it square by square, remembering only which lines cross the
sweep edge. Quick on big boards, and it shares nothing with the generator or the route lister in check_levels.py.

Each place on the edge holds None or (name, flow). name: a colour (the line leads back to that dot) or a number
(a loose piece; its other end is the other place with the same number). flow: +1 if a valve makes the line run
out over the edge here, -1 if in, 0 if no valve has decided yet."""
from itertools import combinations
def count(n,ends,V,B=(),Z=()):     # B: bridge squares, where one line goes straight across over another going straight down
    # Z: prism squares, where three lines end; those lines have the prism as their second end
    dot={c:i for i,e in enumerate(ends) for c in e if c not in Z}; three={z:[i for i,e in enumerate(ends) if e[1]==z] for z in Z}; R,D,L,U=1,n,-1,-n
    def tidy(s):                       # number loose pieces in the order they appear, so equal edges look equal
        m={}; return tuple(p and ((m.setdefault(p[0],len(m)),p[1]) if isinstance(p[0],int) else p) for p in s)
    states={(None,)*(n+1):1}           # places 0..n-1: lines going down out of each column; place n: going right
    for c in range(n*n):
        x=c%n; new={}
        def put(s,k):
            s=tidy(s); new[s]=new.get(s,0)+k
        for s,k in states.items():
            up,left=s[x],s[n]; base=list(s); base[x]=base[n]=None; have=[(p,d) for p,d in ((up,U),(left,L)) if p]
            outs=[(place,d) for place,d,ok in ((x,D,c<n*n-n),(n,R,x<n-1)) if ok]
            def flowof(name,skip=()):  # the other end of a loose piece
                return next(i for i,p in enumerate(base) if p and p[0]==name)
            if c in B:
                if up and left: base[x],base[n]=up,left; put(base,k)
                continue
            if c in three:             # every side of the prism that has a line gets one of its three colours, each used once
                def join(todo,left,base):
                    if not todo: put(base,k); return
                    (kind,at),*rest=todo
                    for i in left:
                        b=list(base); me='c%d'%i
                        if kind=='out': b[at]=(me,0)
                        elif isinstance(at,int):
                            j=next((q for q,p in enumerate(b) if p and p[0]==at),None)
                            if j is None: continue      # a loose piece with both ends in the prism
                            b[j]=(me,0)
                        elif at!=me: continue
                        join(rest,[q for q in left if q!=i],b)
                if len(have)+len(outs)>=3:
                    for some in combinations(outs,3-len(have)): join([('in',p[0]) for p,_ in have]+[('out',place) for place,_ in some],three[c],base)
                continue
            if c in dot:
                me='c%d'%dot[c]
                if len(have)==1:       # a line arrives at its dot
                    name,f=have[0][0]
                    if name==me: put(base,k)
                    elif isinstance(name,int): j=flowof(name); base[j]=(me,base[j][1]); put(base,k)
                elif not have:
                    for place,d in outs: b=list(base); b[place]=(me,0); put(b,k)
                continue
            want=V.get(c)              # the step a line must make through this valve
            if len(have)==2:
                if want: continue      # two lines meeting here would bend
                (a,f),(b,g)=up,left
                if f and g and f==g: continue
                if a==b: 
                    if not isinstance(a,int): put(base,k)     # both halves of one colour join up
                    continue                                  # a loose piece closing on itself is a ring: not allowed
                if not isinstance(a,int) and not isinstance(b,int): continue
                if not isinstance(a,int): (a,f),(b,g)=(b,g),(a,f)
                j=flowof(a); out=f and -f or g; base[j]=(b,out)  # a's far end now belongs to b
                if isinstance(b,int):
                    i=next(i for i,p in enumerate(base) if p and p[0]==b and i!=j); base[i]=(b,-out)
                put(base,k)
            elif len(have)==1:
                (name,f),d=have[0]
                for place,o in outs:
                    b=list(base); g=f
                    if want:
                        if o!=-d or abs(want)!=abs(o): continue
                        g=1 if want==o else -1
                        if f and f!=g: continue
                        if isinstance(name,int): j=flowof(name); b[j]=(name,-g)
                    b[place]=(name,g); put(b,k)
            elif len(outs)==2 and not want:
                b=list(base); b[x]=(99,0); b[n]=(99,0); put(b,k)
        states=new
    return states.get((None,)*(n+1),0)
