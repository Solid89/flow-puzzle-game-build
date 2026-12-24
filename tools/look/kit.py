# The pictures every world needs, made from the world's own pieces. A world's file defines frame, button, pill, disc, i_case, tile, piece
# (a stretch of line), lamp, table, emerald, glaze and BAR, then runs this. Jobs: hud table rim bits home frame c0-c7 dots.
def scrap(keep): [bpy.data.objects.remove(o) for o in set(bpy.data.objects)-keep]
if job=='hud': shadows(); hud(); shoot('hud',0,0,1000,1810,SP,clear=True)
if job=='table': table_(); shoot('table',0,0,1000,2200,SP,px=.8)
if job=='rim': frame(500,944,924,924,58,36,None,62,well); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.data.materials and o.data.materials[0]==well]; shoot('rim',80,524,840,840,SP,clear=True)
if job=='bits':
    for n,(i,r) in dict(undo=(i_undo,96),hint=(i_hint,96),restart=(i_restart,96),levels=(i_levels,96),menu=(i_menu,72),pause=(i_pause,72)).items(): shadows(); button(0,0,r,i); shoot('btn-'+n,*((-110,-118,290,290) if r>90 else (-84,-92,230,230)),SP,clear=True); clear()
    for n,m in(('wood',glaze),('go',emerald)): shadows(); pill(0,0,630,132,m); shoot('wide-'+n,-330,-80,660,170,SP,clear=True); clear()
    tube([(-160,0),(160,0)],22,28,BAR,res=12); [ball(x,0,28,22,BAR) for x in(-160,160)]; shoot('bar',-185,-32,370,50,SP,clear=True); clear()
    shadows(); frame(0,0,800,800,80,26,None,40); shoot('panel',-430,-430,860,870,SP,clear=True,px=1.); clear()
if job=='home':
    for n in('garden','case','shop','water','seeds','levels'): one('home-'+n,lambda:button(122,122,86,globals()['i_'+n]),0,0,270,280)
    for n,g in(('next',1),('prev',-1)): one('btn-'+n,lambda:button(101,101,64,lambda x,y,z:chevron(x,y,z,g)),0,0,220,230)
    one('btn-play',lambda:(pill(160,86,280,140,emerald),[tube([p,q],8,50,ivory) for p,q in(((144,58),(144,114)),((144,114),(190,86)),((190,86),(144,58)))],[ball(*p,50,8,ivory,24) for p in((144,58),(144,114),(190,86))],plate([poly([(144,58),(190,86),(144,114)])],42,15.5,.3,ivory)),0,0,340,200)
    for n in('done','now','lock'): one('node-'+n,lambda:disc(n),-120,-120,270,280)
    shadows(); shelf_(); shoot('ledge',0,0,712,44,SP,clear=True); clear()
    one('home-sign',sign_,0,0,920,290)
if job=='frame': one('home-map',mapframe,0,0,1110,1360)
if job[0]=='c' and job[1:].isdigit():
    j=int(job[1:]); O=2400.; tile(O,O); base=list(bpy.data.objects); repeat(C,C,range(-1,2),range(-1,2)); plate([rr(O,O,7*C,7*C,5)],0,8,1,well); D={'R':(1,0),'D':(0,1),'L':(-1,0),'U':(0,-1)}; keep=set(bpy.data.objects)
    far=lambda d:(O+D[d][0]*C*1.5,O+D[d][1]*C*1.5)
    for k in['LR','DU','DR','DL','LU','RU']+[a+b for a in 'to' for b in 'RDLU']+['o']+(['empty'] if j==0 else []):
        if k[0]=='t': piece(j,[far(k[1]),(O,O)],k)
        elif k[0]=='o':
            if len(k)>1: piece(j,[far(k[1]),(O+D[k[1]][0]*C*.3,O+D[k[1]][1]*C*.3)],k)
            lamp(j,O,O)
        elif k!='empty': piece(j,[far(k[0]),(O,O),far(k[1])],k)
        shoot(f'c{j}-{k}',O-C*.6,O-C*.6,C*1.2,C*1.2,SP,px=1.4); scrap(keep)
if job=='dots':
    for j in range(8): lamp(j,0,0); shoot(f'dot{j}',-72,-72,144,144,SP,clear=True,px=1.4); clear()
