exec(open('scene.py').read())
N=7; C=840/N; BX,BY=80,480; RT=.205*C; ZT=26        # line radius, height of the tile tops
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
    plate([circ(x,y,r)],0,30,13,walnut_x); ring(x,y,30,r*.80,3.2,brass); plate([circ(x,y,r*.77)],8,34,12,glaze); icon(x,y,42)
def bar(pts,z,r=6.5,cyc=False): tube(pts,r,z,ivory,cyc)
def arc(x,y,R,a,b,n=40): return [(x+R*math.cos(math.radians(a+(b-a)*i/n)),y+R*math.sin(math.radians(a+(b-a)*i/n))) for i in range(n+1)]
def i_menu(x,y,z): [plate([rr(x,y+d,52,11,5.4)],z,12,5,ivory) for d in(-19,0,19)]
def i_pause(x,y,z): [plate([rr(x+d,y,15,50,6)],z,12,5,ivory) for d in(-14,14)]
def head(x,y,a,z,s=15): a=math.radians(a); plate([poly([(x+s*math.cos(a),y+s*math.sin(a)),(x+s*math.cos(a+2.2),y+s*math.sin(a+2.2)),(x+s*math.cos(a-2.2),y+s*math.sin(a-2.2))])],z,12,3.5,ivory)
def i_undo(x,y,z): bar(arc(x+2,y+5,22,-128,110),z+6); head(x-17,y-13,140,z,18)
def i_restart(x,y,z): bar(arc(x,y+1,24,-15,-300),z+6); head(x+13,y+22,170,z,18)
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
flat=mat('flat','#164850',.32,Coat_Weight=.3,Coat_Roughness=.1)
def screen(title='Potion Works'):
    table_(); frame(500,108,560,124,40,18,walnut_x,28); text(title,500,90,42,12,12,ivory); text('World 1  ·  Level 11',500,131,19,12,5,ivory,.7,1.12)
    button(108,108,62,i_menu); button(892,108,62,i_pause)
    frame(176,316,236,140,34,16,walnut_x,26); frame(824,316,236,140,34,16,walnut_x,26); frame(500,312,370,164,38,17,walnut_x,28)
    text('TIME',176,284,20,12,5,ivory,.7,1.15); text('MOVES',824,284,20,12,5,ivory,.7,1.15); text('6 moves in 3:00',500,356,18,12,4,ivory,.6,1.1)
    frame(500,900,924,924,58,36,walnut_y,62,well)
    for c in range(N*N): x,y=cell(c); plate([rr(x,y,C-9,C-9,20)],4,ZT-4,8,flat)
    frame(500,1428,860,74,37,13,walnut_x,30)
    for x,i,n in((143,i_undo,'Undo'),(381,i_hint,'Hint'),(619,i_restart,'Restart'),(857,i_levels,'Levels')): button(x,1622,82,i); text(n,x,1744,24,0,6,ivory,.8,1.08)
