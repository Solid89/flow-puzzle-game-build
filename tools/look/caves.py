# Prism Caves: chiselled violet rock, silver, cut gems, and veins of glowing crystal for lines. python caves.py JOB SAMPLES
import os,sys; JOB3=sys.argv[1]; sys.argv[1]='none'; exec(open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),'rail.py')).read()); job=JOB3
from mathutils import noise
def stone(name,a,b,scale=1.,bump=.5):
    m=mottled(name,a,b,.8,1.6*scale,Specular_IOR_Level=.3); t,bs=nodes(m); N=t.nodes.new; L=t.links.new; g=N('ShaderNodeNewGeometry'); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=9*scale; n.inputs['Detail'].default_value=8; n.inputs['Roughness'].default_value=.65; L(g.outputs['Position'],n.inputs['Vector']); q=N('ShaderNodeBump'); q.inputs['Strength'].default_value=bump; q.inputs['Distance'].default_value=.06; L(n.outputs[0],q.inputs['Height']); L(q.outputs[0],bs.inputs['Normal']); return m
rock=stone('rock','#2b2140','#4a3d66'); slate=stone('slate','#1d172e','#362c50',1.,.6); well=stone('pit','#0a0714','#130d22'); silver=mat('silver','#b9b4cc',.22,Metallic=1.); felt=mottled('night','#0a0618','#140c2a',.8,2,Specular_IOR_Level=.12); table=mottled('cave','#120a28','#22124a',.75,.35,Specular_IOR_Level=.15); glaze=mottled('amethyst','#2c0f5c','#431c82',.2,1.,Coat_Weight=.7,Coat_Roughness=.05); BAR=emerald
HUES=['#c00820','#0a48cc','#04802e','#d8ac00','#6414c0','#d85000','#04a0b8','#dc2e8a']
def gem_(name,c,glow=.35): return mat(name,c,.06,Coat_Weight=1.,Coat_Roughness=.02,Transmission_Weight=.25,IOR=1.6,Subsurface_Weight=.4,Subsurface_Scale=.12,Emission_Color=lin(c),Emission_Strength=glow)
shade=lambda c,k:'#'+''.join('%02x'%max(0,min(255,round(int(c[i:i+2],16)*k if k<=1 else 255-(255-int(c[i:i+2],16))*(2-k)))) for i in(1,3,5))
def crystals(c,glow): return [mat(f'cr{c}{k}',shade(c,k),.1,Coat_Weight=1.,Coat_Roughness=.02,IOR=1.6,Emission_Color=lin(shade(c,k)),Emission_Strength=g*glow) for k,g in((.32,.25),(.55,.35),(.8,.45),(1.,.6),(1.22,.7))]
def facets(o,ms,seed=1): # every facet its own shade, as in a real stone
    R=random.Random(seed); o.data.materials.clear(); [o.data.materials.append(m) for m in ms]
    for f in o.data.polygons: f.use_smooth=False; f.material_index=R.choice((0,1,1,2,2,2,3,3,4))
    return o
VEIN=[crystals(c,1.) for c in HUES]; GEM=[gem_(f'gem{j}',c) for j,c in enumerate(HUES)]; CLEAR=gem_('clear','#c9cfe4',.12); HOT=[mat(f'hot{j}',c,.3,Emission_Color=lin(c),Emission_Strength=.6) for j,c in enumerate(HUES)]
def flat_(o): [setattr(f,'use_smooth',False) for f in o.data.polygons]; return o
def rocky(o,amp,vox=5.,size=30.): # chip and dent a smooth piece until it looks like hewn stone
    bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); m=o.data.materials[0]; at=o.location.copy(); bpy.data.objects.remove(o); q=add(bpy.data.objects.new('r',me),m) if not me.materials else bpy.data.objects.new('r',me)
    if q.name not in sc.collection.objects: sc.collection.objects.link(q)
    q.location=at; r=q.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=vox/100; bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); q.modifiers.clear(); q.data=me; me.materials.clear(); me.materials.append(m); n=len(me.vertices); no=[v.normal.copy() for v in me.vertices]; s=100/size
    for v,k in zip(me.vertices,no):
        p=(v.co+at)*s; d,_=noise.voronoi(p); e=min((d[1]-d[0])*2.4,1.); v.co+=k*(amp/100)*(noise.noise(p*1.1)*.9+noise.noise(p*3.1)*.35+(e-1)*.75+noise.cell(p*.9)*.0)
    return smooth(q)
def spike(x,y,z,a,l,w,m,tip=20,seed=0): # a six-sided crystal lying towards a (degrees), its far end lifted by tip
    R=random.Random(seed*97+int(x*7+y*3)); t,u=math.radians(a),math.radians(tip); d=(math.cos(t)*math.cos(u),math.sin(t)*math.cos(u),math.sin(u)); e=(-math.sin(t),math.cos(t),0); f=(-math.cos(t)*math.sin(u),-math.sin(t)*math.sin(u),math.cos(u)); V=[]; o=R.random()
    for s,r in((0,.8),(l*R.uniform(.62,.76),1.)): V+=[tuple((x,y,z)[i]+d[i]*s+(e[i]*math.cos(q)+f[i]*math.sin(q))*w*r*R.uniform(.88,1.1) for i in range(3)) for q in[k*math.pi/3+o for k in range(6)]]
    V.append(tuple((x,y,z)[i]+d[i]*l+(e[i]*R.uniform(-.2,.2))*w for i in range(3))); return flat_(mesh(V,[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)]+[(6+i,6+(i+1)%6,12) for i in range(6)]+[tuple(range(6))],m))
def cluster(x,y,z,s,js,a0=-90,n=6,seed=1,spread=130,tip=24): # a bunch of crystals fanning out
    R=random.Random(seed)
    for i in range(n): t=(i+.5)/n-.5; q=1-abs(t)*1.1; spike(x+t*s*.5,y+R.uniform(-3,3),z+R.uniform(0,6),a0+t*spread,s*(.55+.55*q)*R.uniform(.85,1.1),s*.15*R.uniform(.8,1.15),GEM[js[i%len(js)]],tip+R.uniform(-8,14),i)
def cut(P,m,t=.55,z=10,h=26,mid=.82,c=None): # a cut gem from its outline: girdle, a ring of facets, and a flat table on top
    n=len(P); cx,cy=c or (sum(p[0] for p in P)/n,sum(p[1] for p in P)/n); S=lambda p,k:(cx+(p[0]-cx)*k,cy+(p[1]-cy)*k); M=[((P[i][0]+P[(i+1)%n][0])/2,(P[i][1]+P[(i+1)%n][1])/2) for i in range(n)]
    V=[(*S(p,.9),z-8) for p in P]+[(*p,z) for p in P]+[(*S(p,mid),z+h*.62) for p in M]+[(*S(p,t),z+h) for p in P]; F=[tuple(range(n))]+[tuple(range(3*n,4*n))]
    for i in range(n): k=(i+1)%n; F+=[(i,k,n+k,n+i),(n+i,n+k,2*n+i),(n+k,2*n+k,3*n+k),(n+k,3*n+k,2*n+i),(2*n+i,3*n+k,3*n+i)]
    return flat_(mesh(V,F,m))
ngon=lambda x,y,r,n,a=0,sy=1.:[(x+r*math.cos(math.radians(a)+2*math.pi*i/n),y+sy*r*math.sin(math.radians(a)+2*math.pi*i/n)) for i in range(n)]
def frame(x,y,w,h,r,rim,m,z=44,inner=None):
    big=rim>22; rocky(plate([rr(x,y,w,h,r),rr(x,y,w-2*rim,h-2*rim,max(r-rim,8),True)],0,z-(3 if big else 2),min(11,rim*.45),rock),5.5 if big else 3.6,5 if big else 3.6,34 if big else 24); plate([rr(x,y,w-rim,h-rim,r)],0,12,1,inner or felt); i=rim*2+4; stripe(x,y,w-i,h-i,max(r-rim-2,8),z*.62,3.2 if big else 2.8)
def stripe(x,y,w,h,r,z,t):
    P=[]; X,Y=w/2-r,h/2-r
    for cx,cy,a in((X,Y,0),(-X,Y,90),(-X,-Y,180),(X,-Y,270)): P+=arc(x+cx,y+cy,r,a,a+90,14)
    tube(P,t,z,silver,True)
def button(x,y,r,icon):
    rocky(plate([circ(x,y,r)],0,30,12,rock),4,3.6,24); ring(x,y,29,r*.80,3.6,silver); plate([circ(x,y,r*.77)],8,34,12,glaze); was=set(bpy.data.objects); icon(x,y,42); bpy.context.view_layer.update(); k=r/62; c=Vector((x/100,-y/100,.42)); M=Matrix.Translation(c)@Matrix.Scale(k,4)@Matrix.Translation(-c)
    for o in set(bpy.data.objects)-was: o.matrix_world=M@o.matrix_world
def pill(x,y,w,h,m): rocky(plate([rr(x,y,w,h,h/2)],0,29,12,rock),3.4,4,24); plate([rr(x,y,w-28,h-28,h/2-14)],6,29,3,silver); plate([rr(x,y,w-36,h-36,h/2-18)],8,34,12,m)
def i_case(x,y,z): cut(ngon(x,y,29,8,22.5),GEM[6],.5,z+4,18)
def disc(kind):
    rocky(plate([circ(0,0,98)],0,27,11,rock),4.5,4,28); ring(0,0,26,81,4.6,silver if kind!='lock' else iron); plate([circ(0,0,79)],12,20,12,{'done':mottled('teal','#033c54','#065a74',.18,.6,Coat_Weight=.8,Coat_Roughness=.04),'now':emerald,'lock':mottled('coal3','#191230','#271d44',.4,1.)}[kind])
    if kind!='lock': [cut(ngon(90*math.cos(a),90*math.sin(a),8,6),GEM[6 if kind=='done' else 2],.5,24,8) for a in[math.pi/4+k*math.pi/2 for k in range(4)]]
    if kind=='lock': pale=mat('pale','#b3b0c4',.45); tube([(-21,4)]+arc(0,-14,21,-180,0)+[(21,4)],5.6,42,pale); plate([rr(0,20,66,48,10)],32,16,6,pale); plate([circ(0,14,6.4)],46,4,1,enamel); plate([poly([(-3,14),(3,14),(5.5,33),(-5.5,33)])],46,4,.6,enamel)
def shelf_(): rocky(plate([rr(356,14,700,24,6)],0,24,6,rock),2.6,3.6,22); tube([(18,8),(694,8)],1.6,24,silver)
def sign_(): frame(450,125,860,196,64,24,None,34); cluster(56,214,30,62,(4,6,7),-120,5,3,110); cluster(846,214,30,62,(6,4,1),-60,5,4,110)
def mapframe():
    rocky(plate([rr(500,660,924,1240,58),rr(500,652,860,1140,30,True)],0,60,10,rock),6.5,6,40); stripe(500,652,850,1130,28,36,3.4)
    for x,y,a,js,s in((58,78,40,(4,6,7),5),(944,78,140,(6,7,4),6),(60,1246,-50,(6,4,1),7),(940,1246,-130,(4,7,6),8)): cluster(x,y,58,72,js,a,6,s,150,26)
def tile(x,y): # a slab of cave floor, cracked across
    half=C/2-4.5; rocky(plate([rr(0,0,2*half,2*half,17)],3,ZT-2,8,slate),4.2,3.2,52).location+=Vector((x/100,-y/100,0))
HV=.2*C
def piece(j,P,key): # a vein of crystal: rough facets everywhere, but the same stones across every join between two squares
    W=way(P,C*.36); L=along(W,[])[1]; open_=key[0] in 'to'; E=15; edge=[C] if open_ else [C,L-C]; R=random.Random(key+'v'); inner=(L-C if open_ else L-2*C)-(E if open_ else 2*E); n=max(1,round(inner/27)); m=9; V=[]
    ts=[0,C*.5,C-E,C+E]+[C+E+inner*i/n for i in range(1,n+1)]+([] if open_ else [L-C+E,L-C*.5,L]); fwd={}; rings=along(W,ts)[0]; H=lambda *a:random.Random('join'+repr(a)).random()
    for r,(q,(x,y,dx,dy)) in enumerate(zip(ts,rings)):
        e=next((e for e in edge if abs(abs(q-e)-E)<1),None); f0=1 if dx+dy>0 else -1
        if e is not None: fwd[r]=(f0,f0*(1 if q>e else -1))   # which way the line runs here, and on which side of the join this ring is
        for i in range(m):
            a=math.pi*i/(m-1); u=-math.cos(a)*HV; v=math.sin(a)**.8*40
            if r in fwd: k=i if f0>0 else m-1-i; f=.88+.22*H(fwd[r][1],k); s=f0*(H(fwd[r][1],k,'s')-.5)*13
            else: f=R.uniform(.84,1.13); s=0 if q in(0,L) else R.uniform(-6,6)
            V.append((x-dy*u*f+dx*s,y+dx*u*f+dy*s,ZT-6+v*f))
    F=[]; same={}
    for r in range(len(ts)-1):
        join=r in fwd and r+1 in fwd and any(abs((ts[r]+ts[r+1])/2-e)<1 for e in edge)
        for i in range(m-1):
            a,b,c,d=r*m+i,r*m+i+1,(r+1)*m+i+1,(r+1)*m+i
            if join: # the same corners, cut and shade whichever way the line runs
                k=i
                if fwd[r][0]<0: a,b,c,d=c,d,a,b; k=m-2-i
                for t in(0,1): same[len(F)+t]=(0,1,1,2,2,2,3,3,4)[int(H(k,t,'m')*9)]
                F+=[(a,b,c),(a,c,d)] if H(k)<.5 else [(a,b,d),(b,c,d)]
            else: F+=[(a,b,c),(a,c,d)] if R.random()<.5 else [(a,b,d),(b,c,d)]
    if key[0]=='t': # a rough crystal point closes the end
        x,y,dx,dy=along(W,[L-.01])[0][0]; b=(len(ts)-1)*m; V+=[(x+dx*HV*.62-dy*u*.6,y+dy*HV*.62+dx*u*.6,ZT-6+v*.8) for u,v in[(-math.cos(math.pi*i/(m-1))*HV,math.sin(math.pi*i/(m-1))**.8*40) for i in range(m)]]; F+=[f for i in range(m-1) for f in((b+i,b+i+1,b+m+i+1),(b+i,b+m+i+1,b+m+i))]; V.append((x+dx*HV,y+dy*HV,ZT+4)); F+=[(b+m+i,b+m+i+1,len(V)-1) for i in range(m-1)]
    o=facets(mesh(V,F,GEM[j]),VEIN[j],key)
    for q,k in same.items(): o.data.polygons[q].material_index=k
    if key[0]!='o':
        for i in range(3 if not open_ else 1): q=C+inner*(i+.5+R.uniform(-.25,.25))/3 if not open_ else C+inner*.35; x,y,dx,dy=along(W,[q])[0][0]; g=R.choice((-1,1)); spike(x-dy*g*HV*.55,y+dx*g*HV*.55,ZT+4,math.degrees(math.atan2(dx*g,-dy*g))+R.uniform(-35,35),HV*.85,7,GEM[j],16,i)
def lamp(j,x,y,mix=None):
    r=C*.29; plate([circ(x,y,r*1.28)],ZT-6,25,6,iron); ring(x,y,ZT+20,r*1.1,5.2,silver); cut(ngon(x,y,r*1.0,12,15),GEM[j],.56,ZT+20,20)
    if mix: ring(x,y,ZT+20,r*1.12,7.4,iron); [tube(arc(x,y,r*1.12,a+5,a+175),7.6,ZT+23,HOT[c]) for a,c in((90,mix[0]),(-90,mix[1]))]
def crystal(m=None): # where three lines meet: a clear cut stone in a silver claw
    r=C*.34; plate([circ(0,0,r*1.12)],ZT-6,30,6,iron); ring(0,0,ZT+24,r*1.0,5,silver); [ball(r*1.02*math.cos(a),r*1.02*math.sin(a),ZT+30,6.6,silver,24) for a in[math.pi/6+k*math.pi/3 for k in range(6)]]; cut(ngon(0,0,r*.92,6,0),m or CLEAR,.5,ZT+24,30,.86)
MIX={2:(3,1),4:(0,1),5:(0,3),6:(1,2),7:(0,4)}
exec(open(HERE+'kit.py').read())
if job=='dots':
    for j,p in MIX.items(): lamp(j,0,0,p); shoot(f'dot{j}-mix',-72,-72,144,144,SP,clear=True,px=1.4); clear()
    for n,m in[('prism',None)]+[(f'prism{j}',gem_(f'lit{j}',HUES[j],1.1)) for j in MIX]: crystal(m); shoot(n,-72,-72,144,144,SP,clear=True,px=1.4); clear()
def cavefloor(x0,y0,x1,y1,step,seed=3,H=None,amp=16): # rough rock from edge to edge; with H it repeats after H
    xs=np.arange(x0,x1+step,step); ys=np.arange(y0,y1+step,step); X_,Y_=np.meshgrid(xs,ys); Z=np.zeros(X_.shape); s=1/95.
    for i in range(len(ys)):
        for k in range(len(xs)):
            x,y=xs[k]*s,ys[i]
            if H: a=2*math.pi*y/H; q=H*s/(2*math.pi); p=Vector((x,q*math.cos(a)*1.,q*math.sin(a)))
            else: p=Vector((x,y*s,seed))
            d,_=noise.voronoi(p); Z[i,k]=noise.noise(p*.8)*.8+noise.noise(p*2.7)*.3-max(0,1-(d[1]-d[0])*7)*.55
    return X_,Y_,Z*amp+10
def lay(X_,Y_,Z,m): n=X_.shape[1]; i=np.arange((X_.shape[0]-1)*(n-1)); r=i//(n-1); c=i%(n-1); a=r*n+c; return merged(np.stack([X_,Y_,Z],-1),np.stack([a,a+n,a+n+1,a+1],-1),m)
if job=='road':
    H=540; lay(*cavefloor(-20,-60,892,H+60,6 if SP>20 else 9,3,H),slate); rows=range(-3,5); P=[]
    for r in rows: yy=166+270*(1-r); P+=[(a,yy) for a in((166,436,706) if r%2 else (706,436,166))]
    for d in(-H,0,H):
        for x,y,s,a,js in((300,34,46,-90,(4,7)),(560,40,38,-80,(6,1)),(820,60,44,-100,(4,6)),(330,318,36,-90,(6,4)),(545,306,48,-95,(7,4)),(44,320,44,-75,(1,6)),(60,40,30,-90,(7,)),(810,330,34,-90,(4,))): cluster(x,y+d,14,s,js,a,5,int(x),120,30)
    shoot('road-bare',0,0,872,H,SP); W=way(P,108); L=along(W,[])[1]; R=random.Random(5)
    # the groove, with dull crystal in it; then the same crystal alight
    def vein(m,hw,ht,z0,seed):
        A=along(W,[t for t in np.arange(0,L,30)])[0]; V=[]; k=9
        for x,y,dx,dy in A:
            for i in range(k): rnd_=random.Random(f'{seed}{round(x)}{round(y%H)}{i}'); a=math.pi*i/(k-1); f=rnd_.uniform(.84,1.12); u=-math.cos(a)*hw*f; V.append((x-dy*u,y+dx*u,z0+math.sin(a)**.8*ht*f))
        F=[]
        for r in range(len(A)-1):
            for i in range(k-1): a,b,c,d=r*k+i,r*k+i+1,(r+1)*k+i+1,(r+1)*k+i; F+=[(a,b,c),(a,c,d)] if (r+i)%2 else [(a,b,d),(b,c,d)]
        return facets(mesh(V,F,GEM[0]),m,3)
    slab(W,50,0,17,8,well); o=vein([mat(f'dull{k}',c,.55,Specular_IOR_Level=.25) for k,c in enumerate(('#0f0a1e','#171030','#1d153a','#251b48','#2e2256'))],36,32,8,'v'); shoot('road-empty',0,0,872,H,SP); [o.data.materials.__setitem__(i,m) for i,m in enumerate(VEIN[6])]; shoot('road-full',0,0,872,H,SP)
exec(open(HERE+'grotto.py').read()) if os.path.exists(HERE+'grotto.py') else 0
