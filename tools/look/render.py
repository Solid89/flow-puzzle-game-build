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
