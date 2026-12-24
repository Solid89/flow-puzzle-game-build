# Tiny Railway: a model railway. Red enamelled iron with a cream line and brass rivets, clipped turf, gravel, painted track with
# steel rails, signal lamps for dots. python rail.py JOB SAMPLES; the same helpers as the other world, in other materials.
import os,sys; JOB=sys.argv[1]; sys.argv[1]='none'; exec(open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),'render.py')).read()); job=JOB
red=mottled('red','#6e0710','#860c16',.3,.5,Coat_Weight=.7,Coat_Roughness=.08); cream=mat('cream','#e6cfa0',.35,Coat_Weight=.4); steel=mat('steelr','#c3ccd4',.2,Metallic=1.); iron=mat('ironr','#23282e',.42,Metallic=.7,Coat_Weight=.3)
walnut_x=walnut_y=red; felt=mottled('navy','#07111e','#0c1a2b',.8,2,Specular_IOR_Level=.12); well=mat('dirt','#2a2119',.95); glaze=mottled('blue','#0c3358','#114572',.22,1.,Coat_Weight=.6,Coat_Roughness=.05); table=mottled('wall','#0a2036','#123150',.7,.35,Specular_IOR_Level=.2)
def rivet(x,y,z,r): egg(x,y,z,r,r,r*.6,0,brass,20)
def stripe(x,y,w,h,r,z,t):
    P=[]; X,Y=w/2-r,h/2-r
    for cx,cy,a in((X,Y,0),(-X,Y,90),(-X,-Y,180),(X,-Y,270)): P+=arc(x+cx,y+cy,r,a,a+90,14)
    tube(P,t,z,cream,True)
def frame(x,y,w,h,r,rim,m,z=44,inner=None):
    plate([rr(x,y,w,h,r),rr(x,y,w-2*rim,h-2*rim,max(r-rim,8),True)],0,z,min(9,rim*.42),m); plate([rr(x,y,w-rim,h-rim,r)],0,12,1,inner or felt); big=rim>22
    stripe(x,y,w-rim*(1. if big else .95),h-rim*(1. if big else .95),max(r-rim*.5,6),z-.6,2.6 if big else 1.8)
    if big:
        nx,ny=max(2,round(w/230)),max(2,round(h/230))
        for k in range(nx): [rivet(x+(k+.5-nx/2)*(w-90)/nx,y+s*(h/2-rim*.5),z,6) for s in(-1,1)]
        for k in range(ny): [rivet(x+s*(w/2-rim*.5),y+(k+.5-ny/2)*(h-90)/ny,z,6) for s in(-1,1)]
def button(x,y,r,icon):
    plate([circ(x,y,r)],0,30,13,red); ring(x,y,29.5,r*.89,1.9,cream); ring(x,y,30,r*.80,3.4,brass); plate([circ(x,y,r*.77)],8,34,12,glaze); was=set(bpy.data.objects); icon(x,y,42); bpy.context.view_layer.update(); k=r/62; c=Vector((x/100,-y/100,.42)); M=Matrix.Translation(c)@Matrix.Scale(k,4)@Matrix.Translation(-c)
    for o in set(bpy.data.objects)-was: o.matrix_world=M@o.matrix_world
def pill(x,y,w,h,m): plate([rr(x,y,w,h,h/2)],0,30,13,red); stripe(x,y,w-15,h-15,h/2-8,29.5,1.9); plate([rr(x,y,w-28,h-28,h/2-14)],6,29,3,brass); plate([rr(x,y,w-36,h-36,h/2-18)],8,34,12,m)
# ---------- turf, gravel ----------
TURF=[mat(f'turf{g}','#'+''.join('%02x'%round(int('143a10'[j:j+2],16)*(1-t)+int('3a701c'[j:j+2],16)*t) for j in(0,2,4)),.55,Specular_IOR_Level=.3) for g,t in enumerate((.05,.25,.45,.65,.9))]
STONE=[mat(f'st{k}',c,.7) for k,c in enumerate(('#463f38','#5a5148','#322e2a','#6b6357'))]
def blades(x,y,z,rng,tall,ms=TURF):
    n=len(x); a=rng.uniform(0,6.283,n); w=rng.uniform(1.1,1.9,n); h=rng.uniform(.6,1.1,n)*tall; b=rng.uniform(0,6.283,n); lean=rng.uniform(1,tall*.6,n); dx,dy=np.cos(a)*w,np.sin(a)*w; lx,ly=np.cos(b)*lean,np.sin(b)*lean
    V=np.stack([np.stack(q,-1) for q in((x-dx,y-dy,z),(x+dx,y+dy,z),(x+dx*.75+lx*.4,y+dy*.75+ly*.4,z+h*.6),(x-dx*.75+lx*.4,y-dy*.75+ly*.4,z+h*.6),(x+lx,y+ly,z+h))],1); lot=np.arange(n)%len(ms)
    for g,m in enumerate(ms): s=lot==g; q=int(s.sum()); i=np.arange(q)[:,None]*5; merged(V[s],np.concatenate([i+[0,1,2],i+[0,2,3],i+[3,2,4]]),m)
def pebbles(pts,r0,r1,R): # all in one mesh for each kind of stone
    a,b=10,6; U=np.array([(math.sin(math.pi*(k+.02)/(b-1+.04))*math.cos(2*math.pi*i/a),math.sin(math.pi*(k+.02)/(b-1+.04))*math.sin(2*math.pi*i/a),math.cos(math.pi*(k+.02)/(b-1+.04))) for k in range(b) for i in range(a)]); T=[]
    for k in range(b-1):
        for i in range(a): p,q,r,s=k*a+i,k*a+(i+1)%a,(k+1)*a+(i+1)%a,(k+1)*a+i; T+=[(p,s,r),(p,r,q)]
    T=np.array(T); lots=[[] for _ in STONE]
    for x,y,z in pts: s=R.uniform(r0,r1); t=R.uniform(0,math.pi); u,v,w=U[:,0]*s,U[:,1]*s*R.uniform(.7,.95),U[:,2]*s*.7; lots[R.randrange(len(STONE))].append(np.stack((x+u*math.cos(t)-v*math.sin(t),y+u*math.sin(t)+v*math.cos(t),z+w),-1))
    for V,m in zip(lots,STONE):
        if V: merged(np.array(V),(np.arange(len(V))[:,None,None]*len(U)+T[None]).reshape(-1,3),m)
def repeat(dx,dy,xs,ys): # everything made so far, again at every step
    base=list(bpy.data.objects)
    for a in xs:
        for b in ys:
            if a or b:
                for o in base: q=o.copy(); q.location=o.location+Vector((a*dx/100,-b*dy/100,0)); sc.collection.objects.link(q)
def turf(x0,y0,S=0):       # one square of the board: a cushion of grass, with gravel round it
    half=C/2-6.5; rng=np.random.default_rng(6); R=random.Random(6); plate([rr(x0,y0,2*half,2*half,20)],2,ZT-6,8,mat('sod','#1c3a12',.9)); N=6500; x=rng.uniform(-half,half,N); y=rng.uniform(-half,half,N); q=np.hypot(np.maximum(abs(x)-(half-20),0),np.maximum(abs(y)-(half-20),0)); k=q<20.5; x,y,q=x[k],y[k],q[k]
    edge=np.clip((20.5-q)/7,0,1); edge=np.where(np.maximum(abs(x),abs(y))>half-7,np.minimum(edge,(half-np.maximum(abs(x),abs(y)))/7),edge); blades(x0+x,y0+y,ZT-14+9*np.sqrt(edge),rng,9)
    P=[]
    for _ in range(170): t=R.uniform(-C/2,C/2); s=R.uniform(-5,5); P.append((x0+t,y0-C/2+s,8) if R.random()<.5 else (x0-C/2+s,y0+t,8))
    pebbles(P,2.4,4.6,R)
# ---------- track ----------
PAINT=[mat(f'paint{j}',c,.28,Coat_Weight=.8,Coat_Roughness=.06) for j,c in enumerate(('#860412','#06308e','#04541e','#b89600','#430c86','#b04400','#046a7e','#b41c66'))]
SLEEP=[mat(f'sleep{j}',c,.4,Coat_Weight=.4) for j,c in enumerate(('#3a0208','#031846','#022a0f','#5e4a00','#1f0544','#561c00','#023640','#5c0a34'))]
def slab(W,half,z0,z1,r,m): # a bar with a flat, rounded top along the points
    b=bpy.data.curves.new('b','CURVE'); b.dimensions='2D'; q=b.splines.new('POLY'); P=[]
    for cx,cy,a in((half-r,z1-r,0),(-half+r,z1-r,90)): P+=[(cx+r*math.cos(math.radians(a+k*90/8)),cy+r*math.sin(math.radians(a+k*90/8))) for k in range(9)]
    P+=[(-half,z0),(half,z0)]; q.points.add(len(P)-1); q.use_cyclic_u=True
    for p,(u,v) in zip(q.points,P): p.co=(u/100,v/100,0,1)
    q.use_smooth=True; bo=bpy.data.objects.new('b',b); sc.collection.objects.link(bo); bo.hide_render=True
    c=bpy.data.curves.new('s','CURVE'); c.dimensions='3D'; c.twist_mode='Z_UP'; c.bevel_mode='OBJECT'; c.bevel_object=bo; c.use_fill_caps=True; q=c.splines.new('POLY'); q.points.add(len(W)-1)
    for p,(u,v) in zip(q.points,W): p.co=(u/100,-v/100,0,1)
    q.use_smooth=True; return add(bpy.data.objects.new('s',c),m)
def aside(W,d): # the same path, d to one side
    o=[]
    for i,(x,y) in enumerate(W): a,b=W[max(i-1,0)],W[min(i+1,len(W)-1)]; L=math.hypot(b[0]-a[0],b[1]-a[1]) or 1; o.append((x-(b[1]-a[1])/L*d,y+(b[0]-a[0])/L*d))
    return o
def along(W,ts): # points and directions at the given lengths
    o=[]; S=[0]
    for a,b in zip(W,W[1:]): S.append(S[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
    for t in ts:
        i=min(max(np.searchsorted(S,t)-1,0),len(W)-2); k=(t-S[i])/(S[i+1]-S[i] or 1); a,b=W[i],W[i+1]; L=S[i+1]-S[i] or 1; o.append((a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k,(b[0]-a[0])/L,(b[1]-a[1])/L))
    return o,S[-1]
HB=.225*C; TOP=ZT+22
def track(j,P,k=1.,ts=None,m=None,s=None,rails=True,r=None):
    W=way(P,r or C*.36); slab(W,HB*k,ZT-8,TOP,9*k,m or PAINT[j])
    for x,y,dx,dy in along(W,ts)[0]: tube([(x-dy*HB*.72*k,y+dx*HB*.72*k),(x+dy*HB*.72*k,y-dx*HB*.72*k)],5.2*k,TOP-1.2*k,s or SLEEP[j])
    if rails: [tube(aside(W,g*HB*.44*k),3.3*k,TOP+4.6*k,steel) for g in(-1,1)]
LENS=[mat(f'lens{j}',c,.12,Coat_Weight=1.,Coat_Roughness=.03,Emission_Color=lin(c),Emission_Strength=.35) for j,c in enumerate(('#a00616','#083cae','#05702a','#d0b000','#5410a6','#cc5000','#0590a4','#d42a80'))]
def lamp(j,x,y): # a signal lamp: iron plate, steel ring, coloured glass
    r=C*.29; plate([circ(x,y,r*1.3)],ZT-4,26,6,iron); ring(x,y,ZT+22,r*1.02,4.4,brass); [rivet(x+r*1.17*math.cos(a),y+r*1.17*math.sin(a),ZT+22,3.1) for a in[math.pi/4+k*math.pi/2 for k in range(4)]]
    ball(x,y,ZT+18,r*.95,LENS[j],64,.86); 
def loco(x,y,z): # seen from above, driving to the right
    k=red; plate([rr(x-2,y,92,38,8)],z,9,3,iron); lathe(x-14,y,z+21,[(15,0),(17,2),(17,50),(15,54),(9,56)],k,a=-90); [ring_ for ring_ in[lathe(x-14+d,y,z+21,[(17.4,0),(18,1),(18,4),(17.4,5)],brass,a=-90) for d in(8,26,44)]]
    plate([rr(x-31,y,34,42,6)],z+4,34,5,k); plate([rr(x-31,y,40,48,7)],z+36,7,3,glaze); stripe(x-31,y,33,41,5,z+43,1.3); ball(x+8,y,z+38,7.5,brass); plate([circ(x+29,y,8)],z+30,20,3,iron); ring(x+29,y,z+50,7,2.4,brass); ball(x+44,y,z+21,6,mat('beam','#ffe08a',.2,Emission_Color=lin('#ffc84a'),Emission_Strength=1.))
    plate([poly([(x+44,y-15),(x+53,y-6),(x+53,y+6),(x+44,y+15)])],z,9,2,iron)
# ---------- bridge: the painted track goes over an iron deck, and the other line passes below ----------
planks=wood('planks','#2a1409','#6b3a1a','y',2.)
def deck(j=None):
    z=TOP-11; hh=.355*C
    for k in range(9): plate([rr(-C/2+(k+.5)*C/9,0,C/9-1.4,2*hh,1.5)],z,5,1.2,planks)
    for g in(-1,1):
        y=g*hh; tube([(-C/2,y),(C/2,y)],4.6,z+5,red); tube([(-C/2,y),(C/2,y)],4.2,z+25,red); n=4
        for i in range(n): a=-C/2+i*C/n; b=a+C/n; stalk3=[((a,y,z+5),((a+b)/2,y,z+25)),(((a+b)/2,y,z+25),(b,y,z+5))]; [wire([p,((p[0]+q[0])/2,y,(p[2]+q[2])/2),q],2.3,red) for p,q in stalk3]
        for x in(-C/2+7,0,C/2-7): egg(x,y,z+28,4,4,3,0,brass,16)
    if j is not None: track(j,[(-C*.5,0),(C*.5,0)],ts=[(i+.5)*C/4 for i in range(4)])
def cells(j):
    O=2400.; turf(O,O); base=list(bpy.data.objects); repeat(C,C,range(-1,2),range(-1,2)); plate([rr(O,O,7*C,7*C,5)],0,8,1,well)
    D={'R':(1,0),'D':(0,1),'L':(-1,0),'U':(0,-1)}; E=C*1.5; far=lambda d:(O+D[d][0]*E,O+D[d][1]*E); c0=(O,O); q=C/4
    outer=[(i+.5)*q for i in range(4)]; keep=set(bpy.data.objects); K=['LR','DU','DR','DL','LU','RU']+[a+b for a in 'to' for b in 'RDLU']+['o']+(['empty'] if j==0 else [])
    for k in K:
        if len(k)==2 and k[0] in 'LDR' :
            P=[far(k[0]),c0,far(k[1])]; L=along(way(P,C*.36),[])[1]; I=L-2*C; n=4; track(j,P,ts=outer+[C+(i+.5)*I/n for i in range(n)]+[C+I+t for t in outer])
        elif len(k)==2:
            stop=c0 if k[0]=='t' else (O+D[k[1]][0]*C*.3,O+D[k[1]][1]*C*.3); track(j,[far(k[1]),stop],ts=outer+([C+q*.5,C+q*1.5] if k[0]=='t' else []))
            if k[0]=='o': lamp(j,O,O); shoot(f'c{j}-{k}',O-C*.6,O-C*.6,C*1.2,C*1.2,SP,px=1.4); [bpy.data.objects.remove(o) for o in set(bpy.data.objects)-keep]; continue
            lathe_top=[(HB-9+9*math.sin(math.radians(a)),TOP-8.4+9*math.cos(math.radians(a))) for a in range(90,-1,-10)]
            V=[]; s=64; prof=[(HB,ZT-8)]+lathe_top; [V.append((O+r*math.cos(2*math.pi*i/s),O+r*math.sin(2*math.pi*i/s),z)) for r,z in prof for i in range(s)]; n=len(prof); mesh(V,[(a*s+i,a*s+(i+1)%s,(a+1)*s+(i+1)%s,(a+1)*s+i) for a in range(n-1) for i in range(s)]+[tuple(range((n-1)*s,n*s))],PAINT[j])
            u=D[k[1]]; tube([(O-u[0]*HB*.5+u[1]*HB*.6,O-u[1]*HB*.5+u[0]*HB*.6),(O-u[0]*HB*.5-u[1]*HB*.6,O-u[1]*HB*.5-u[0]*HB*.6)],5.,TOP+2.5,cream)
        if k[0]=='o': lamp(j,O,O)
        shoot(f'c{j}-{k}',O-C*.6,O-C*.6,C*1.2,C*1.2,SP,px=1.4)
        for o in set(bpy.data.objects)-keep: bpy.data.objects.remove(o)
if job[0]=='c' and job[1:].isdigit(): cells(int(job[1:]))
def catcher(z): bpy.ops.mesh.primitive_plane_add(size=60,location=(5,-9,z/100)); o=bpy.context.object; o.data.materials.append(table); o.is_shadow_catcher=True
if job=='bridge':
    for j in[None]+list(range(8)): catcher(TOP-12); deck(j); shoot('bridge-'+('bare' if j is None else str(j)),-C*.6,-C*.6,C*1.2,C*1.2,SP,clear=True,px=1.4); clear()
    plate([rr(0,0,C*.52,C*1.02,4)],0,ZT-3,3,well); R=random.Random(3); pebbles([(R.uniform(-C*.26,C*.26),R.uniform(-C*.5,C*.5),ZT) for _ in range(420)],2.6,5.2,R); shoot('bridge-bed',-C*.6,-C*.6,C*1.2,C*1.2,SP,clear=True,px=1.4); clear()
if job=='loco':
    for k in range(16): catcher(TOP-2); was=set(bpy.data.objects); loco(0,0,TOP+6); bpy.context.view_layer.update(); M=Matrix.Rotation(-math.radians(k*22.5),4,'Z'); [setattr(o,'matrix_world',M@o.matrix_world) for o in set(bpy.data.objects)-was]; shoot(f'loco{k}',-70,-70-(TOP+22)*.268,140,140,SP,clear=True,px=1.3); clear()
if job=='dots':
    for j in range(8): lamp(j,0,0); shoot(f'dot{j}',-72,-72,144,144,SP,clear=True,px=1.4); clear()
if job=='hud': shadows(); hud(); shoot('hud',0,0,1000,1810,SP,clear=True)
if job=='table': table_(); shoot('table',0,0,1000,2200,SP,px=.8)
if job=='rim': frame(500,944,924,924,58,36,red,62,well); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.data.materials and o.data.materials[0]==well]; shoot('rim',80,524,840,840,SP,clear=True)
if job=='bits':
    B=dict(undo=(i_undo,96),hint=(i_hint,96),restart=(i_restart,96),levels=(i_levels,96),menu=(i_menu,72),pause=(i_pause,72))
    for n,(i,r) in B.items(): shadows(); button(0,0,r,i); shoot('btn-'+n,*((-110,-118,290,290) if r>90 else (-84,-92,230,230)),SP,clear=True); clear()
    for n,m in(('wood',glaze),('go',emerald)): shadows(); pill(0,0,630,132,m); shoot('wide-'+n,-330,-80,660,170,SP,clear=True); clear()
    tube([(-160,0),(160,0)],22,28,emerald,res=12); [ball(x,0,28,22,emerald) for x in(-160,160)]; shoot('bar',-185,-32,370,50,SP,clear=True); clear()
    shadows(); frame(0,0,800,800,80,26,red,40); shoot('panel',-430,-430,860,870,SP,clear=True,px=1.); clear()
def i_yard(x,y,z): was=set(bpy.data.objects); loco(x,y,z); bpy.context.view_layer.update(); c=Vector((x/100,-y/100,z/100)); M=Matrix.Translation(c)@Matrix.Rotation(math.radians(38),4,'Z')@Matrix.Scale(.72,4)@Matrix.Translation(-c); [setattr(o,'matrix_world',M@o.matrix_world) for o in set(bpy.data.objects)-was]
if job=='home':
    for n in('garden','yard','shop','water','seeds','levels'): one('home-'+n,lambda:button(122,122,86,globals()['i_'+n]),0,0,270,280)
    for n,g in(('next',1),('prev',-1)): one('btn-'+n,lambda:button(101,101,64,lambda x,y,z:chevron(x,y,z,g)),0,0,220,230)
    one('btn-play',lambda:(pill(160,86,280,140,emerald),[tube([p,q],8,50,ivory) for p,q in(((144,58),(144,114)),((144,114),(190,86)),((190,86),(144,58)))],[ball(*p,50,8,ivory,24) for p in((144,58),(144,114),(190,86))],plate([poly([(144,58),(190,86),(144,114)])],42,15.5,.3,ivory)),0,0,340,200)
    def disc(kind):
        rim=iron if kind=='lock' else brass; plate([circ(0,0,98)],0,26,11,rim); ring(0,0,26,86,5,rim if kind!='lock' else steel); plate([circ(0,0,80)],12,20,12,{'done':mottled('rouge','#8e0a18','#a81220',.2,.6,Coat_Weight=.8,Coat_Roughness=.04),'now':emerald,'lock':mottled('coal','#14202c','#1d2c3a',.4,1.)}[kind]); [rivet(92*math.cos(a),92*math.sin(a),24,4.2) for a in[math.pi/8+k*math.pi/4 for k in range(8)]]
        if kind=='lock': pale=mat('pale','#b9b7a6',.45); tube([(-21,4)]+arc(0,-14,21,-180,0)+[(21,4)],5.6,42,pale); plate([rr(0,20,66,48,10)],32,16,6,pale); plate([circ(0,14,6.4)],46,4,1,enamel); plate([poly([(-3,14),(3,14),(5.5,33),(-5.5,33)])],46,4,.6,enamel)
    for n in('done','now','lock'): one('node-'+n,lambda:disc(n),-120,-120,270,280)
    shadows(); plate([rr(356,14,700,26,6)],0,26,6,red); tube([(18,14),(694,14)],1.8,26,cream); shoot('ledge',0,0,712,44,SP,clear=True); clear()
    one('home-sign',lambda:frame(450,125,860,196,64,24,red,34),0,0,920,290)
if job=='frame': one('home-map',lambda:(plate([rr(500,660,924,1240,58),rr(500,652,860,1140,30,True)],0,62,9,red),stripe(500,656,893,1194,45,61.4,2.8),[rivet(x,y,62,7) for x in(150,383,617,850) for y in(57,1252)],[rivet(x,y,62,7) for x in(53,947) for y in(190,420,650,880,1110)]),0,0,1110,1360)
def bushes(L,seed=5): # little round trees, (x,y,z,radius,shade): every leaf of them in three meshes
    rng=np.random.default_rng(seed); lots={}
    for x,y,z,r,g in L:
        ball(x,y,z,r*.86,CORE,24); n=int(r*r*1.1); a=rng.uniform(0,6.283,n); w=rng.uniform(-.25,1,n); q=np.sqrt(1-w*w); N=np.stack((q*np.cos(a),q*np.sin(a),w),-1); P=np.array((x,y,z))+N*r*rng.uniform(.86,1.04,(n,1))
        T=np.cross(N,rng.normal(size=(n,3))); T/=np.linalg.norm(T,axis=1)[:,None]; B=np.cross(N,T); h=rng.uniform(4.2,6.4,(n,1)); V=np.stack((P-T*h,P-B*h*.5+N*1.2,P+T*h+N*2.4,P+B*h*.5+N*1.2),1)
        for k in range(3): lots.setdefault(min(4,g+k),[]).append(V[np.arange(n)%3==k])
    for g,V in lots.items(): V=np.concatenate(V); i=np.arange(len(V))[:,None]*4; merged(V,np.concatenate([i+[0,1,2],i+[0,2,3]]),LEAFY[g])
CORE=mat('core_','#0a200a',.9); LEAFY=[mat(f'leafy{g}',c,.45,Specular_IOR_Level=.4) for g,c in enumerate(('#0d3a12','#1a5218','#2c6a1c','#437f22','#5c922c'))]
if job=='road':     # 540 units of the map, which then repeats: turf with little trees, the bed still without rails, and the finished track
    rng=np.random.default_rng(9); R=random.Random(9); H=540; q=1 if SP>20 else .5; N=int(46000*q)
    sheet(mat('lawnr','#1c4413',.9),lambda x,y:6+0*x,20,-60,-200,932,740); x=rng.uniform(-20,892,N); y=rng.uniform(0,H,N); y0=np.tile(y,3)+np.repeat([-H,0,H],N); blades(np.tile(x,3),y0,np.full(3*N,6.),rng,13,TURF)   # not quite the same blades, but the same places
    rows=range(-3,5); P=[]
    for r in rows: yy=166+270*(1-r); P+=[(a,yy) for a in((166,436,706) if r%2 else (706,436,166))]
    G=[]; tree=lambda x,y,s,c: G.extend((x+a*s,y+b*s,18*s+e,r*s,0 if c[0]=='#0f4a1a' else 1) for a,b,e,r in((0,0,6,24),(-13,9,0,17),(14,6,0,17),(2,-13,0,16)))
    F=[(R.uniform(20,850),(R.choice((31,301))+R.uniform(-30,30))%H) for k in range(6)]
    for d in(-H,0,H):
        for x,y,s,c in((300,31,1.2,('#0f4a1a','#2a7a28')),(372,14,.8,('#1d5c16','#4a9a2a')),(560,40,1.,('#0f4a1a','#2a7a28')),(826,28,1.1,('#1d5c16','#4a9a2a')),(790,120,.7,('#0f4a1a','#2a7a28')),(330,305,.85,('#1d5c16','#4a9a2a')),(560,296,1.25,('#0f4a1a','#2a7a28')),(486,322,.75,('#1d5c16','#4a9a2a')),(36,290,1.,('#0f4a1a','#2a7a28')),(70,350,.75,('#1d5c16','#4a9a2a'))): tree(x,y+d,s,c)
        for x,y in F: [egg(x+6*math.cos(t),y+d+6*math.sin(t),19,4.6,3.6,2,math.degrees(t),petal('#e8dcc4'),12) for t in[i*1.257 for i in range(5)]]
    bushes(G); shoot('road-bare',0,0,872,H,SP); W=way(P,108); L=along(W,[])[1]
    slab(W,48,0,14,9,well); S=[]
    R=random.Random(1)
    for x,y,dx,dy in along(W,[t*5.4 for t in range(int(L/5.4))])[0]:
        if -60<y<H+60: S+=[(x-dy*s+R.uniform(-3,3),y+dx*s+R.uniform(-3,3),15) for s in[R.uniform(-46,46) for _ in range(5)]]
    pebbles(S,3.4,6.6,R); ties=[p for p in along(W,[(t+.5)*L/round(L/36) for t in range(round(L/36))])[0] if -60<p[1]<H+60]
    was=set(bpy.data.objects); tilt=lambda a,b:(lambda t:(a*math.cos(t)-b*math.sin(t),a*math.sin(t)+b*math.cos(t)))(R.uniform(.008,.03)*R.choice((-1,1)))
    [plate([poly([(x-dy*37+dx*u*8,y+dx*37+dy*u*8) for u in(-1,1)]+[(x+dy*37+dx*u*8,y-dx*37+dy*u*8) for u in(1,-1)])],14,12,2.5,planks) for x,y,dx,dy in[(x,y,*tilt(a,b)) for x,y,a,b in ties]]; shoot('road-empty',0,0,872,H,SP)
    slab(W,31,10,46,10,PAINT[0]); [tube([(x-dy*23,y+dx*23),(x+dy*23,y-dx*23)],6.4,44.6,SLEEP[0]) for x,y,dx,dy in ties]; [tube(aside(W,g*14),4.4,51.5,steel) for g in(-1,1)]; shoot('road-full',0,0,872,H,SP)
exec(open(HERE+'yard.py').read())
