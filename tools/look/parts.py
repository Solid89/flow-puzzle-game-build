import os,sys; exec(open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])),'scene.py')).read())
N=7; C=840/N; BX,BY=80,540; RT=.205*C; ZT=26        # line radius, height of the tile tops
def cell(c): return BX+(c%N+.5)*C, BY+(c//N+.5)*C
def star(x,y,R,z0,h,m):      # cut gold star with softened edges
    P=[(math.sin(k*math.pi/5)*(R if k%2==0 else R*.52),math.cos(k*math.pi/5)*(R if k%2==0 else R*.52)) for k in range(10)]; V=[(a/100,b/100,0) for a,b in P]+[(a/100,b/100,h*.32/100) for a,b in P]+[(0,0,h/100),(0,0,0)]
    F=[(k,(k+9)%10,(k+9)%10+10,k+10) for k in range(10)]+[(k+10,(k+9)%10+10,20) for k in range(10)]+[((k+9)%10,k,21) for k in range(10)]
    me=bpy.data.meshes.new('s'); me.from_pydata(V,[],[f[::-1] for f in F]); me.validate(); o=add(bpy.data.objects.new('s',me),m); o.location=(x/100,-y/100,z0/100); bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False)
    b=o.modifiers.new('b','BEVEL'); b.width=.045 if R>50 else .036; b.segments=5; b.limit_method='ANGLE'; b.angle_limit=.2; [setattr(f,'use_smooth',True) for f in me.polygons]; return o
def frame(x,y,w,h,r,rim,m,z=44,inner=None):          # a wooden tray: rim, and a lined floor
    plate([rr(x,y,w,h,r),rr(x,y,w-2*rim,h-2*rim,max(r-rim,8),True)],0,z,9,m); plate([rr(x,y,w-rim,h-rim,r)],0,12,1,inner or felt)
def table_(): bpy.ops.mesh.primitive_plane_add(size=60,location=(5,-9,0)); bpy.context.object.data.materials.append(table)
def button(x,y,r,icon):
    plate([circ(x,y,r)],0,30,13,walnut_x); ring(x,y,30,r*.80,3.2,brass); plate([circ(x,y,r*.77)],8,34,12,glaze); was=set(bpy.data.objects); icon(x,y,42); bpy.context.view_layer.update(); k=r/62; c=Vector((x/100,-y/100,.42)); M=Matrix.Translation(c)@Matrix.Diagonal((k,k,1.2,1))@Matrix.Translation(-c)
    for o in set(bpy.data.objects)-was: o.matrix_world=M@o.matrix_world
def bar(pts,z,r=6.5,cyc=False): tube(pts,r,z,ivory,cyc)
def arc(x,y,R,a,b,n=40): return [(x+R*math.cos(math.radians(a+(b-a)*i/n)),y+R*math.sin(math.radians(a+(b-a)*i/n))) for i in range(n+1)]
def i_menu(x,y,z): [plate([rr(x,y+d,52,11,5.4)],z,12,5,ivory) for d in(-19,0,19)]
def i_pause(x,y,z): [plate([rr(x+d,y,15,50,6)],z,12,5,ivory) for d in(-14,14)]
def head(x,y,a,z,s=15,c=3.4):                         # an arrow head with rounded corners
    a=math.radians(a); P=[]
    for t in(0,2.2,-2.2):
        px,py=x+(s-c*1.6)*math.cos(a+t),y+(s-c*1.6)*math.sin(a+t); w=1.25 if not t else .95
        for i in range(-6,7): q=a+t+w*i/6; P.append((px+c*math.cos(q),py+c*math.sin(q)))
    P=sorted(P); half=lambda P:__import__('functools').reduce(lambda h,p:(lambda f:f(f,h))(lambda f,h:f(f,h[:-1]) if len(h)>1 and (h[-1][0]-h[-2][0])*(p[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(p[0]-h[-2][0])<=.02 else h+[p]),P,[])
    P=half(P)[:-1]+half(P[::-1])[:-1]; plate([poly(P)],z,12,2.2,ivory)
def hook(x,y,R,a,b,z):                               # a bent arrow from angle a to b
    P=arc(x,y,R,a,b); g=1 if b>a else -1; t=math.radians(b); bar(P,z+6,7); head(P[-1][0]-g*math.sin(t)*7,P[-1][1]+g*math.cos(t)*7,b+90*g,z,21)
def i_undo(x,y,z): hook(x+2,y+3,24,95,-140,z)
def i_restart(x,y,z): hook(x,y+2,25,-5,262,z)
def i_hint(x,y,z): ball(x,y-8,z+12,21,mat('bulb','#ffc62e',.12,Coat_Weight=1.,Subsurface_Weight=.4,Subsurface_Scale=.2,Emission_Strength=.5,Emission_Color=lin('#ffb000'))); [plate([rr(x,y+d,w,7,3.4)],z,14,3.3,brass) for d,w in((18,24),(27,18))]
def i_levels(x,y,z): [plate([rr(x+a,y+b,14,14,4)],z,12,4.5,ivory) for a in(-19,0,19) for b in(-19,0,19)]
def dot(j,x,y,z=ZT):
    r=C*.30; plate([circ(x,y,r*1.19)],z,9,4,brass); ball(x,y,z+15,r,LIQ[j],64,.9); 
def bubbles(j,pts,rng):
    for a,b in zip(pts,pts[1:]):
        for _ in range(3):
            t=rng.random(); s=rng.uniform(-.62,.62); q=rng.choice((2.,2.6,3.6)); x=a[0]+(b[0]-a[0])*t; y=a[1]+(b[1]-a[1])*t; L=math.hypot(b[0]-a[0],b[1]-a[1])or 1; nx,ny=-(b[1]-a[1])/L,(b[0]-a[0])/L; R=RT*.9; ball(x+nx*s*R,y+ny*s*R,ZT+RT+math.sqrt(1-s*s)*R*.97,q,bubble,16)
def way(P,r=C*.36):                                  # round the corners of a path of points
    o=[P[0]]
    for a,b,c in zip(P,P[1:],P[2:]):
        u=[(a[i]-b[i]) for i in(0,1)]; v=[(c[i]-b[i]) for i in(0,1)]; lu,lv=math.hypot(*u),math.hypot(*v); u=[k/lu for k in u]; v=[k/lv for k in v]
        if abs(u[0]*v[0]+u[1]*v[1])>.9: o.append(b); continue
        cx,cy=b[0]+(u[0]+v[0])*r,b[1]+(u[1]+v[1])*r
        for i in range(17):
            t=math.pi/2*i/16; o.append((cx-v[0]*r*math.cos(t)-u[0]*r*math.sin(t),cy-v[1]*r*math.cos(t)-u[1]*r*math.sin(t)))
    return o+[P[-1]]
def line(j,P,seed=0):
    W=way(P); tube(W,RT*.9,ZT+RT,LIQ[j],res=12); tube(W,RT,ZT+RT,glass,res=12); bubbles(j,P,random.Random(seed))
flat=mat('flat','#0f353c',.32,Coat_Weight=.3,Coat_Roughness=.1)
def shadows():                                       # an unseen table that only takes the shadows
    table_(); bpy.context.object.is_shadow_catcher=True
def tray(): frame(500,944,924,924,58,36,walnut_y,62,well)
def hud():
    frame(500,100,560,140,44,17,walnut_x,28); frame(188,322,336,244,46,17,walnut_x,26); frame(545,322,350,244,46,17,walnut_x,26); frame(857,322,246,244,46,17,walnut_x,26)
    tray(); frame(500,1470,860,74,37,13,walnut_x,30)
def valve(d,x,y):                                    # a brass sleeve over the tube, with an arrow on its lid
    a={'right':0,'down':90,'left':180,'up':270}[d]; u=(math.cos(math.radians(a)),math.sin(math.radians(a))); p=lambda s:(x+u[0]*s,y+u[1]*s)
    tube([p(-34),p(34)],RT*1.2,ZT+RT,brass,res=12)
    for s in(-36,36): tube([p(s-4.5),p(s+4.5)],RT*1.42,ZT+RT,brass,res=12)
    top=ZT+RT*2.1; plate([circ(x,y,31)],top-8,14,4,brass); plate([circ(x,y,25.5)],top,9,3,enamel); head(*p(1),a,top+6,20)
enamel=mat('enamel','#082529',.25,Coat_Weight=.6,Coat_Roughness=.05); emerald=mottled('emerald','#065a26','#0b7434',.2,1.,Coat_Weight=.7,Coat_Roughness=.05); ruby=mat('ruby','#9c0218',.2,Coat_Weight=.8,Coat_Roughness=.05)
def pill(x,y,w,h,m): plate([rr(x,y,w,h,h/2)],0,30,13,walnut_x); plate([rr(x,y,w-28,h-28,h/2-14)],6,29,3,brass); plate([rr(x,y,w-36,h-36,h/2-18)],8,34,12,m)
