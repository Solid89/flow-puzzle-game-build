exec(open('parts.py').read())
import os
job=sys.argv[1]; SP=int(sys.argv[2])
def stars(m): [star(x,y,R,13,20,m) for x,y,R in((392,329,47),(500,325,57),(608,329,47))]
if job=='bg': screen(); stars(gold); shoot('out/bg',0,0,1000,1810,SP)
if job=='extra':
    screen(); stars(dull); shoot('out/dull',336,254,328,122,SP); G=liquid(2); tube([(94,1488),(906,1488)],21,28,G,res=12); [ball(x,1488,28,21,G) for x in(94,906)]; rng=random.Random(4)
    for _ in range(60): s_=rng.uniform(-.6,.6); ball(rng.uniform(94,906),1488+s_*21,28+math.sqrt(1-s_*s_)*20.5,rng.choice((1.6,2.2,3.)),bubble,16)
    shoot('out/bar',40,1430,920,110,SP)
if job=='digits':
    for i,ch in enumerate('0123456789:'): text(ch,i*80+40,55,58,12,13,ivory,1.8)
    shoot('out/digits',0,0,880,110,SP,clear=True)
if job.startswith('c'):
    j=int(job[1:]); O=2400.; bx=O
    def field(): 
        for a in range(-2,3):
            for b in range(-2,3): plate([rr(O+a*C,O+b*C,C-9,C-9,20)],4,ZT-4,8,flat)
        plate([rr(O,O,7*C,7*C,5)],0,12,1,well)
    D={'R':(1,0),'D':(0,1),'L':(-1,0),'U':(0,-1)}; far=lambda d,k=1.6:(O+D[d][0]*C*k,O+D[d][1]*C*k); c0=(O,O)
    sets={'H':[far('L'),far('R')],'V':[far('U'),far('D')],'h':[far('L'),far('R')],'v':[far('U'),far('D')]}
    for a,b in('RD','LD','LU','RU'): sets[a+b]=[far(a),c0,far(b)]
    for d in D: sets['t'+d]=[far(d),c0]; sets['o'+d]=[far(d),c0]
    sets['o']=None
    if j==5: sets['empty']=False
    field(); keep=set(bpy.data.objects)
    for n,(k,P) in enumerate(sets.items()):
        if P: line(j,P,j*40+n)
        if k[0]=='t': ball(O,O,ZT+RT,RT*.9,LIQ[j]); ball(O,O,ZT+RT,RT,glass)
        if k[0]=='o': dot(j,O,O)
        shoot(f'out/c{j}-{k}',O-C*.6,O-C*.6,C*1.2,C*1.2,SP)
        for o in set(bpy.data.objects)-keep: bpy.data.objects.remove(o)
