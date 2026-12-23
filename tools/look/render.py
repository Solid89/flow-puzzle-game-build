# Renders the pieces of the new look: python render.py JOB SAMPLES. Pictures go to $OUT.
import os,sys; exec(open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),'parts.py')).read())
job=sys.argv[1]; SP=int(sys.argv[2]); BX,BY=80,524
def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
if job=='hud': shadows(); hud(); shoot('hud',0,0,1000,1810,SP,clear=True)
if job=='table': table_(); shoot('table',0,0,1000,2200,SP,px=.8)
if job=='prev': table_(); hud(); shoot('prev',0,0,1000,1810,SP,px=.6)
if job=='shade':    # one smooth slab instead of tiles shows how the tray's walls darken the board
    tray(); plate([rr(500,944,846,846,3)],4,ZT-4,1,flat); shoot('shade',80,524,840,840,SP,px=.6)
if job=='arrows':
    for n,i in dict(undo=i_undo,restart=i_restart).items(): shadows(); button(0,0,96,i); shoot('btn-'+n,-110,-118,290,290,SP,clear=True); clear()
    for d in('right','down','left','up'):
        plate([rr(0,0,C-9,C-9,20)],4,ZT-4,8,flat)
        for o in bpy.data.objects: o.is_shadow_catcher=True
        valve(d,0,0); shoot('valve-'+d,-72,-72,144,144,SP,clear=True,px=1.4); clear()
if job=='bits':
    for n,i in dict(undo=i_undo,hint=i_hint,restart=i_restart,levels=i_levels).items(): shadows(); button(0,0,96,i); shoot('btn-'+n,-110,-118,290,290,SP,clear=True); clear()
    for n,i in dict(menu=i_menu,pause=i_pause).items(): shadows(); button(0,0,72,i); shoot('btn-'+n,-84,-92,230,230,SP,clear=True); clear()
    for n,m in(('on',gold),('off',dull)): shadows(); star(0,0,100,0,40,m); shoot('star-'+n,-112,-122,250,250,SP,clear=True,px=1.); clear()
    for d in('right','down','left','up'): 
        plate([rr(0,0,C-9,C-9,20)],4,ZT-4,8,flat); bpy.context.view_layer.update()
        for o in bpy.data.objects: o.is_shadow_catcher=True
        valve(d,0,0); shoot('valve-'+d,-72,-72,144,144,SP,clear=True,px=1.4); clear()
    for j in range(8): dot(j,0,0); shoot(f'dot{j}',-72,-72,144,144,SP,clear=True,px=1.4); clear()
    plate([circ(0,0,27)],0,18,8.9,ruby); shoot('badge',-34,-36,68,72,SP,clear=True,px=1.6); clear()
    G=liquid(2); tube([(-160,0),(160,0)],21,28,G,res=12); [ball(x,0,28,21,G) for x in(-160,160)]; tube([(-160,0),(160,0)],23,28,glass,res=12); shoot('bar',-185,-32,370,50,SP,clear=True); clear()
    for n,m in(('wood',glaze),('go',emerald)): shadows(); pill(0,0,630,132,m); shoot('wide-'+n,-330,-80,660,170,SP,clear=True); clear()
    shadows(); frame(0,0,800,800,80,26,walnut_y,40); shoot('panel',-430,-430,860,870,SP,clear=True,px=1.)
if job[0]=='c':
    j=int(job[1:]); O=2400.
    for a in range(-2,3):
        for b in range(-2,3): plate([rr(O+a*C,O+b*C,C-9,C-9,20)],4,ZT-4,8,flat)
    plate([rr(O,O,7*C,7*C,5)],0,12,1,well)
    D={'R':(1,0),'D':(0,1),'L':(-1,0),'U':(0,-1)}; far=lambda d:(O+D[d][0]*C*1.6,O+D[d][1]*C*1.6); c0=(O,O)
    sets={a+b:[far(a),c0,far(b)] for a,b in('LR','DU','DR','DL','LU','RU')}
    for d in D: sets['t'+d]=sets['o'+d]=[far(d),c0]
    sets['o']=None
    if j==0: sets['empty']=False
    keep=set(bpy.data.objects); bubbles=lambda *a:0
    for k,P in sets.items():
        if P: line(j,P)
        if k[0]=='t': ball(O,O,ZT+RT,RT*.9,LIQ[j]); ball(O,O,ZT+RT,RT,glass)
        if k[0]=='o': dot(j,O,O)
        shoot(f'c{j}-{k}',O-C*.6,O-C*.6,C*1.2,C*1.2,SP,px=1.4)
        for o in set(bpy.data.objects)-keep: bpy.data.objects.remove(o)
if job=='rim':      # the tray's rim alone: its front edge stands before the last row of squares
    x,y,w,h,r,rim=500,944,924,924,58,36; plate([rr(x,y,w,h,r),rr(x,y,w-2*rim,h-2*rim,r-rim,True)],0,62,9,walnut_y); shoot('rim',80,524,840,840,SP,clear=True)
exec(open(HERE+'nature.py').read())
def one(name,f,x,y,w,h,px=1.2): shadows(); f(); shoot(name,x,y,w,h,SP,clear=True,px=px); clear()
want=lambda n:len(sys.argv)<4 or any(n==w or n.startswith(w+'*'[:0]) and w.endswith('_') for w in sys.argv[3].split(','))   # a third word picks single pictures
if job=='flora':
    for i,(full,half) in enumerate(FLORA):
        for n,f in((f'plant{i+1}',full),(f'bud{i+1}',half)):
            if want(n): one(n,f,0,0,300,260,1.3)
    if want('sprout'): one('sprout',sprout,0,0,300,260,1.3)
if job=='jars': [one(f'flask{i+1}',lambda:jar(i),0,0,180,230,1.3) for i in range(20) if want(f'flask{i+1}')]
if job=='small':
    for n,f in(('gift-water',lambda:drop(122,134)),('gift-seeds',lambda:kernels(122,122)),('gift-coins',lambda:coins(122,122)),('gift-chest',lambda:chest(122,120)),('gift-hint',lambda:i_hint(122,112,0))):
        if want(n): one(n,f,0,0,244,244)
    for n in('garden','shelf','shop','water','seeds','levels'):
        if want('btn-'+n): one('home-levels' if n=='levels' else 'btn-'+n,lambda:button(122,122,86,globals()['i_'+n]),0,0,270,280)
    for n,g in(('next',1),('prev',-1)):
        if want('btn-'+n): one('btn-'+n,lambda:button(101,101,64,lambda x,y,z:chevron(x,y,z,g)),0,0,220,230)
    if want('btn-play'): one('btn-play',lambda:(plate([rr(160,86,280,140,70)],0,30,13,walnut_x),plate([rr(160,86,252,112,56)],6,29,3,brass),plate([rr(160,86,244,104,52)],8,34,12,emerald),[tube([p,q],8,50,ivory) for p,q in(((144,58),(144,114)),((144,114),(190,86)),((190,86),(144,58)))],[ball(*p,50,8,ivory,24) for p in((144,58),(144,114),(190,86))],plate([poly([(144,58),(190,86),(144,114)])],42,15.5,.3,ivory)),0,0,340,200)
    for n in('sound','mute'):
        if want('icon-'+n): one('icon-'+n,lambda:speaker(n=='mute'),0,0,120,120,1.6)
    if want('icon-swap'): one('icon-swap',lambda:[(bar([(60-g*26,60+g*15),(60+g*14,60+g*15)],6,5),head(60+g*20,60+g*15,0 if g>0 else 180,0,17)) for g in(-1,1)],0,0,120,120,1.6)
    for n in('done','now','lock'):
        if want('node-'+n): one('node-'+n,lambda:medal(n),-120,-120,270,280)
    for n in('day','night','autumn','winter','spring'):
        if want('sky-'+n): one('sky-'+n,lambda:sky(n),0,0,200,200,1.2)
    if want('ledge'): shadows(); plate([rr(356,14,700,26,6)],0,26,6,walnut_x); shoot('ledge',0,0,712,44,SP,clear=True); clear()
if job=='frames': one('home-sign',lambda:frame(450,125,860,196,64,24,walnut_x,34),0,0,920,290); one('home-map',lambda:plate([rr(500,660,924,1240,58),rr(500,652,860,1140,30,True)],0,62,9,walnut_y),0,0,1110,1360)
if job=='road':     # 540 units of the map's tube, which then repeats: empty glass, full, and bare tiles
    rows=range(-3,5); P=[]
    for r in rows: y=166+270*(1-r) ; xs=(166,436,706) if r%2 else (706,436,166); P+=[(x,y) for x in xs]
    for a in range(-1,8):
        for b in range(-3,8): plate([rr(31+(a+.5)*135,31+(b+.5)*135,126,126,22)],4,ZT-4,8,flat)
    plate([rr(436,300,1400,1700,5)],0,12,1,well); shoot('road-bare',0,0,872,540,SP); W=way(P,108)
    tube(W,40,ZT+40,glass,res=14); pipe=tube(W,36,ZT+40,mat('hollow','#5f8f94',.1,Alpha=.05),res=14); shoot('road-empty',0,0,872,540,SP); bpy.data.objects.remove(pipe); tube(W,36,ZT+40,LIQ[4],res=14); shoot('road-full',0,0,872,540,SP)
if job.startswith('ground'): ground(job[6:],1 if SP>20 else .5); shoot('garden'+job[6:],0,0,872,1154,SP,px=1.2 if SP>20 else .6)
exec(open(HERE+'figures.py').read())
if job=='figures':
    L=[('orn-gnome',gnome,170,195),('orn-gold',lambda:gnome(True),170,195),('orn-flamingo',flamingo,170,195),('orn-snowman',snowman,170,195),('orn-lantern',lantern,170,195)]+[('edge-'+n,globals()['e_'+n],260,260) for n in('candy','gem','shell','caps','gear')]+[(f'worm{i+1}',lambda i=i:worm(i),150,200) for i in range(10)]+[('mound-back',lambda:mound(False),170,80),('mound-front',lambda:mound(True),170,80)]
    for n,f,w,h in L:
        if want(n): one(n,f,0,0,w,h,1.3)
