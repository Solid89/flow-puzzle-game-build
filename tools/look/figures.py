# The garden's ornaments, bed borders and worms. Like the plants they lie on the table facing up, so that they are seen from the front.
black=mat('black','#16181d',.25,Coat_Weight=.6); white=mat('white','#ffffff',.2,Coat_Weight=.8); darkwood=mottled('twig','#3a1c0c','#6b3a1a',.6,3); iron=mat('iron','#30353b',.38,Metallic=.85)
def wire(P,r,m,cyc=False): # a round bar through points in space
    c=bpy.data.curves.new('w','CURVE'); c.dimensions='3D'; c.bevel_depth=r/100; c.bevel_resolution=8; c.use_fill_caps=True; q=c.splines.new('NURBS'); q.points.add(len(P)-1); q.use_endpoint_u=not cyc; q.use_cyclic_u=cyc; q.order_u=min(4,len(P))
    for a,(x,y,z) in zip(q.points,P): a.co=(x/100,-y/100,z/100,1)
    q.use_smooth=True; return add(bpy.data.objects.new('w',c),m)
class Head: # a round head: places things on its front by their offset from the middle
    def __init__(s,x,y,z,r): s.x,s.y,s.z,s.r=x,y,z,r
    def at(s,dx,dy,up=0): q=math.sqrt(max(1,s.r**2-dx*dx-dy*dy)); k=(s.r+up)/s.r; return s.x+dx*k,s.y+dy*k,s.z+q*k
    def eyes(s,g,dy,r):
        for d in(-g,g): x,y,z=s.at(d,dy); egg(x,y,z-r*.35,r,r*1.12,r*.75,0,white,24); egg(x+.6,y+.8,z+r*.18,r*.58,r*.64,r*.34,0,black,20); egg(x-r*.2,y-r*.28,z+r*.48,r*.17,r*.17,r*.1,0,white,10)
    def smile(s,dy,r,w=1.5): wire([s.at(r*math.cos(a),dy+r*math.sin(a),.3) for a in[math.radians(20+k*14) for k in range(11)]],w,mat('mouth','#3a1512',.4))
    def cheeks(s,g,dy,r=5):
        for d in(-g,g): x,y,z=s.at(d,dy); o=egg(x,y,z-1.2,r,r*.7,2,0,mat('cheek','#ff5f74',.5),16)
# ---------- ornaments: 170 x 195, standing on y 180 ----------
def gnome(gold_=False):
    c=(lambda a,k=.35:gold) if gold_ else petal; red,blue,skin,boot=c('#c8101e'),c('#1450b8'),c('#eaa070'),c('#4a2410',.6); beard=petal('#d9cab0',.1) if not gold_ else mat('pale gold','#ffe08a',.22,Metallic=1.); belt=black if not gold_ else brass
    for x in(64,106): egg(x,172,13,22,12,14,0,boot)
    egg(85,142,20,37,36,24,0,blue); egg(85,152,20,38.5,7.5,25.5,0,belt); plate([rr(85,153,18,16,3),rr(85,153,9,7,1.5,True)],43,5,2,gold)
    for g in(-1,1): egg(85+g*35,134,22,12,25,13,-g*28,blue); ball(85+g*44,154,24,9.5,skin)
    h=Head(85,95,24,28); ball(85,95,24,28,skin)
    for k,(x,y,rx,ry) in enumerate(((85,122,22,27),(68,112,12,20),(102,112,12,20),(76,128,11,20),(94,128,11,20),(85,136,9,18),(62,102,8,12),(108,102,8,12))): egg(x,y,34+k%3*2,rx,ry,14,0,beard)
    for g in(-1,1): egg(85+g*10,109,51,12,5.5,6,g*14,beard)
    ball(85,101,53,8.5,skin); h.eyes(12,-1,5.4)
    lathe(85,20,22,[(1,-2),(5,2),(8,10),(13,22),(22,38),(31,51),(34,58)],red); [egg(85+35*math.cos(a),78-1*math.sin(a),22+26*math.sin(a),8,7.5,8,0,beard,20) for a in[math.pi*k/9 for k in range(10)]]; ball(85,19,22,6.5,beard)
def flamingo():
    pink,deep,leg=petal('#e8407e'),petal('#c41f62'),petal('#e0602a')
    for a,b in((78,81),(96,93)): wire([(a,128,14),(a-3,148,12),(b-1,163,11),(b,178,12)],3.4,leg); ball(a-2.4,152,13,4.8,leg); [egg(b+d,181,9,8,3,3,s,leg,14) for d,s in((6,12),(-4,168))]
    egg(82,112,26,42,27,24,-10,pink); [leaf(66,104,a,l,18,deep,z=24,lift=10) for a,l in((166,44),(180,46),(196,40))]
    for k in range(5): egg(88-k*9,106+k*1.5,46-k*2.2,19,12.5-k,7,160,petal(('#ff7aa8','#f05c92')[k%2]))
    N=[(112+18*math.sin(u*5.6)-u*8,112-u*74,26+u*8) for u in[k/16 for k in range(17)]]; wire(N,8,pink); h=Head(98,34,34,15); ball(98,34,34,15,pink)
    wire([(108,36,38),(121,39,38),(127,47,37)],6,petal('#f6d9c8')); wire([(122,40,39),(128,48,38),(125,57,36)],5.6,black); h.eyes(0,-3,4.6)
def snowman():
    s=mottled('snowball','#a7b4c4','#c3cedb',.6,3,Subsurface_Weight=.3,Subsurface_Scale=.15); red=petal('#c8101e',.1); hat=petal('#1b1e26',.6)
    ball(85,146,34,36,s); ball(85,94,30,28,s); ball(85,56,28,22,s)
    for g in(-1,1): wire([(85+g*22,92,30),(85+g*40,80,30),(85+g*62,70,28)],3.4,darkwood); wire([(85+g*48,76,30),(85+g*54,60,29)],2.6,darkwood); wire([(85+g*53,74,30),(85+g*66,80,28)],2.4,darkwood)
    wire([(85+25*math.cos(a),75+4*math.sin(a),30+23*math.sin(a)) for a in[math.pi*k/12 for k in range(13)]],6.5,red); egg(99,90,54,6.5,18,5,-6,red); egg(91,88,55,6,15,4.5,10,red); [egg(99+d,106,52,1.6,6,2.4,0,red,10) for d in(-4,0,4)]
    h=Head(85,56,28,22); h.eyes(8,-5,4.2); x,y,z=h.at(0,3); wire([(x,y,z-1),(x+8,y+2,z+2)],3.6,petal('#e8620c')); wire([(x+7,y+1.7,z+1.8),(x+22,y+5,z+2)],2.1,petal('#e8620c')); h.smile(6,8,1.3)
    for y,b,c,r in((86,94,30,28),(100,94,30,28),(132,146,34,36),(148,146,34,36)): ball(85,y,c+math.sqrt(r*r-(y-b)**2),3.8,black,20)
    lathe(85,14,30,[(16,0),(18,1.5),(18,3),(17,14),(18,23)],hat); lathe(85,28,30,[(18.6,0),(18.8,1),(18.8,7),(18.6,8)],red); lathe(85,35,30,[(29,0),(31,1.5),(31,3.5),(29,5)],hat)
def lantern():
    lathe(85,100,18,[(4.5,0),(4.5,70)],iron); lathe(85,166,18,[(6,0),(15,5),(27,9),(29,13),(28,16)],iron); ball(85,122,18,7.5,iron); lathe(85,98,24,[(14,0),(24,2),(25,6),(18,10),(6,14)],iron)
    fire=mat('flame','#ffb63a',.3,Emission_Color=lin('#ff9d1e'),Emission_Strength=1.6); egg(85,70,24,10,19,10,90 if 0 else 0,fire); egg(85,75,32,5,10,5,0,mat('core','#fff3c0',.3,Emission_Color=lin('#ffe9a0'),Emission_Strength=2.5))
    glow=mat('glow','#ffbe55',.2,Alpha=.38,Emission_Color=lin('#ffa52e'),Emission_Strength=.5); lathe(85,42,24,[(15,0),(24,10),(29,28),(26,46),(18,57)],glow); lathe(85,42,24,[(16,0),(25,10),(30.5,28),(27,46),(19,57)],glass)
    for t in(20,55,90,125,160): a=math.radians(t); wire([(85+r*math.cos(a),42+d,24+r*math.sin(a)) for r,d in((17,-1),(26,10),(32,28),(28.5,46),(20,57))],1.7,brass)
    lathe(85,24,24,[(3,0),(9,3),(14,9),(26,16),(27,19),(20,21)],iron); ring_=[(85+6*math.cos(a),19+6*math.sin(a),24) for a in[math.pi*2*k/14 for k in range(14)]]; wire(ring_,2.4,brass,True)
# ---------- borders: 260 x 260, a ring round the bed between 80 and 119 ----------
spots=lambda n,r=100,off=0:[(130+r*math.cos(a),130+r*math.sin(a),a) for a in[2*math.pi*k/n+off for k in range(n)]]
def bedring(): o=ring(130,130,2,100,18,mottled('soil','#241107','#4a2a16',.95,5)); o.scale.z=.62
def e_candy():
    n,s=280,28; V=[]
    for i in range(n):
        for k in range(s): t=2*math.pi*k/s; a=2*math.pi/28*(i/10+(1-math.cos(t))*1.1); V.append((130+(100+18*math.cos(t))*math.cos(a),130+(100+18*math.cos(t))*math.sin(a),17+17*math.sin(t)))
    for w,m in((0,petal('#dccbb2',1.)),(1,petal('#c80c20',1.))): mesh(V,[(i*s+k,i*s+(k+1)%s,((i+1)%n)*s+(k+1)%s,((i+1)%n)*s+k) for i in range(n) for k in range(s) if i//10%2==w],m)
def shard(x,y,z,a,l,r,c,tilt):
    m=mat('gem'+c,c,.06,Transmission_Weight=.35,IOR=1.5,Subsurface_Weight=.4,Subsurface_Scale=.15,Coat_Weight=1.,Emission_Color=lin(c),Emission_Strength=.12); V=[(0,0,l)]+[(r*math.cos(k*math.pi/3),r*math.sin(k*math.pi/3),l*.62) for k in range(6)]+[(r*.8*math.cos(k*math.pi/3),r*.8*math.sin(k*math.pi/3),0) for k in range(6)]
    F=[(0,1+k,1+(k+1)%6) for k in range(6)]+[(1+k,7+k,7+(k+1)%6,1+(k+1)%6) for k in range(6)]; me=bpy.data.meshes.new('g'); me.from_pydata([(p/100,q/100,h/100) for p,q,h in V],[],F); o=add(bpy.data.objects.new('g',me),m); o.location=(x/100,-y/100,z/100); o.rotation_euler=(0,tilt,-a)
    b=__import__('bmesh').new(); b.from_mesh(me); __import__('bmesh').ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); v=o.modifiers.new('b','BEVEL'); v.width=.008; v.segments=2
def e_gem():
    bedring(); R=random.Random(2)
    for k,(x,y,a) in enumerate(spots(15)): c=('#7a14e0','#0a86c8','#c4148c','#3a22d8','#0aa05a')[k*2%5]; shard(x,y,6,a,44,10.5,c,.5); shard(x+11*math.cos(a+1.9),y+11*math.sin(a+1.9),6,a+1.6,28,7.5,c,.75); shard(x+11*math.cos(a-1.9),y+11*math.sin(a-1.9),6,a-1.6,24,7,c,.75)
def e_shell(): # scallops with raised ribs
    bedring()
    for k,(x,y,a) in enumerate(spots(12)):
        c=('#f0a088','#dcb684','#b89ad8')[k%3]; m=petal(c,.8); d=math.degrees(a); bx,by=x-15*math.cos(a),y-15*math.sin(a)
        for j in range(-3,4): t=a+j*.33; l=33-abs(j)*2.6; egg(bx+l*.5*math.cos(t),by+l*.5*math.sin(t),17-abs(j)*1.6,l*.52,5.6,8.5,math.degrees(t),m,20,tip=-6)
        egg(bx,by,13,6,9.5,6,d,m,20); 
        if k%2==0: ball(130+100*math.cos(a+math.pi/12),130+100*math.sin(a+math.pi/12),17,5.8,petal('#f6efe4',1.),24)
def e_caps():
    bedring(); red=mat('toad','#c80d1a',.14,Coat_Weight=1.,Subsurface_Weight=.2,Subsurface_Scale=.1); spot=mat('spot','#fff4dc',.45); foot=petal('#e8d2ac',.1)
    for k,(x,y,a) in enumerate(spots(11)):
        r=18.5 if k%2 else 15; o=ball(x,y+4,10,r*.5,foot,20,1.4); h=Head(x,y,18,r); ball(x,y,18,r,red,32,.86)
        for u,v,s in((0,-.1,.26),(-.58,-.3,.17),(.55,-.36,.18),(.42,.5,.16),(-.38,.52,.19),(0,-.75,.14)): q=math.sqrt(max(.05,1-u*u-v*v)); egg(x+u*r,y+v*r,18+q*r*.86,r*s,r*s,r*.09,0,spot,14)
        if k%2: [egg(x+(17+j*4)*math.cos(a+1.45),y+(17+j*4)*math.sin(a+1.45),13,8,3,2.5,math.degrees(a)+j*50,green('#1d5c16','#3f8f22'),14,tip=18) for j in(-1,0,1)]
def cog(x,y,z,r,n,m,off):
    P=[]
    for k in range(n):
        for t,q in((-.27,.8),(-.17,1.),(.17,1.),(.27,.8)): a=off+2*math.pi*(k+t)/n; P.append((x+r*q*math.cos(a),y+r*q*math.sin(a)))
    plate([poly(P),circ(x,y,r*.5,True)],z,9,2,m); [tube([(x+r*.55*math.cos(a),y+r*.55*math.sin(a)),(x,y)],r*.09,z+5,m) for a in[off+k*math.pi*2/5 for k in range(5)]]; plate([circ(x,y,r*.24)],z,13,2.5,m)
def e_gear():
    bedring(); steel=mat('silver','#aeb8c2',.28,Metallic=1.); cop=mat('copper','#c8683a',.28,Metallic=1.)
    for k,(x,y,a) in enumerate(spots(12)): cog(130+(x-130)*.96,130+(y-130)*.96,10+k%2*6,25.5 if k%2 else 23,10,(brass,steel,cop,steel)[k%4],a+k*.16)
# ---------- worms: 150 x 200; the foot stands in the hole at (75,190) ----------
def worm(i):
    c,c2,f=WORMS[i]; P=[(75+13*math.sin(k*.72+.4),188-k*13) for k in range(8)]
    for k,(x,y) in enumerate(P): egg(x,y,22,21.5-k*.25,10.2,20,(P[min(k+1,7)][0]-P[max(k-1,0)][0])*.8,petal(c2[k%len(c2)] if k%2 else c,.7))
    x,y=P[-1]; y-=17; ball(x,y,28,26,petal(c,.7)); h=Head(x,y,28,26); f(h)
    if f is not w_patch: h.eyes(10,-3,7.4)
    else: x_,y_,z=h.at(10,-3); Head(h.x+10,h.y,h.z,26).eyes(0,-3,7.4)
    if f is not w_tash: h.smile(5,8)
    h.cheeks(17,7)
def w_none(h): pass
def w_leaf(h): x,y=h.x,h.y; g=green('#2f7d18','#5fae2a'); wire([(x,y-22,30),(x+1,y-32,30),(x+2,y-39,30)],2.4,g); [leaf(x+2,y-37,a,26,16,g,z=28,lift=8) for a in(-155,-25)]
def tophat(x,y,z,w,b): hat=petal('#1b1e26',.6); lathe(x,y-54,z,[(w-1.5,0),(w,1.5),(w-1,18),(w,33)],hat); lathe(x,y-31,z,[(w+.5,0),(w+.8,1),(w+.8,7),(w+.5,8)],b); lathe(x,y-23,z,[(26,0),(28,1.5),(28,4),(26,5.5)],hat)
def w_hat(h): tophat(h.x,h.y,28,16,petal('#c8101e'))
def w_specs(h):
    for d in(-10.5,10.5): wire([h.at(d+10.4*math.cos(a),-3+10.4*math.sin(a),5) for a in[math.pi*2*k/18 for k in range(18)]],1.9,petal('#5a2408',1.),True)
def w_bow(h):
    x,y,p=h.x+7,h.y-27,petal('#e0206e',.8)
    for g in(-1,1): egg(x+g*12,y-1,34,13,8,8,g*18,p); egg(x+g*19,y-5,34,6,8.5,7,0,p); egg(x+g*19,y+5,34,6,6,6.5,0,p)
    ball(x,y,40,6,gold)
def w_ant(h):
    for g in(-1,1): wire([(h.x+g*8,h.y-20,30),(h.x+g*10,h.y-31,30),(h.x+g*16,h.y-41,30)],2.4,petal('#0c5a74')); ball(h.x+g*16,h.y-43,30,7.4,mat('lamp','#ffd21e',.15,Coat_Weight=1.,Emission_Color=lin('#ffc400'),Emission_Strength=.5))
def w_crown(h):
    x,y,z=h.x,h.y-19,28; R=19; n=70; V=[]; 
    for k in range(n+1): a=math.pi*k/n; q=abs(((k/n*4)%1)-.5)*2; V+= [(x-R*math.cos(a),y+3,z+R*math.sin(a)),(x-(R+3)*math.cos(a),y-10-17*q,z+(R+3)*math.sin(a))]
    o=mesh(V,[(2*k,2*k+1,2*k+3,2*k+2) for k in range(n)],gold); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.035
    [ball(x-(R+3)*math.cos(math.pi*k/4),y-28,z+(R+3)*math.sin(math.pi*k/4),3.4,gold,20) for k in range(5)]; wire([(x-(R+1)*math.cos(a),y+2,z+(R+1)*math.sin(a)) for a in[math.pi*k/14 for k in range(15)]],2.6,gold)
    [ball(x-(R+2)*math.cos(math.pi*k/4),y-5,z+(R+2)*math.sin(math.pi*k/4),3.8,LIQ[j],20) for k,j in((1,0),(2,1),(3,2))]
def w_wiz(h):
    x,y=h.x,h.y-18; m=petal('#2a1690',.4); lathe(x,y-1,28,[(27,0),(30,1.5),(30,4),(27,6)],m); V=[(x,y+1,28,21),(x+1,y-12,28,16.5),(x+4,y-26,28,10.5),(x+11,y-37,28,5.5),(x+19,y-42,28,2)]; s=32; W=[]
    for px,py,pz,r in V: W+=[(px+r*math.cos(2*math.pi*k/s),py,pz+r*math.sin(2*math.pi*k/s)) for k in range(s)]
    o=mesh(W,[(i*s+k,i*s+(k+1)%s,(i+1)*s+(k+1)%s,(i+1)*s+k) for i in range(4) for k in range(s)]+[tuple(range(4*s,5*s))],m); q=o.modifiers.new('q','SUBSURF'); q.levels=q.render_levels=2; star(x+1,y-12,8.5,43,7,gold)
def w_patch(h):
    x,y,z=h.at(-10,-3,.5); egg(x,y,z-2,9.5,10,5,0,black); wire([h.at(-24,-9,1),h.at(-10,-10,1.5),h.at(8,-14,1),h.at(20,-15,1)],1.7,black); r=petal('#c8101e',.1); egg(h.x,h.y-20,30,25,9.5,23,-3,r); [ball(h.x+24+a,h.y-14+b,32,s,r,20) for a,b,s in((0,0,5),(4,7,4.5))]; [ball(h.x+a,h.y-21+b,52-abs(a)*.35,2.6,petal('#fff4e6',.1),14) for a,b in((-12,1),(0,-1),(12,0))]
def w_tash(h):
    m=petal('#3c1a08',.2); [wire([h.at(g*1,7,2.5),h.at(g*8,5.5,3.5),h.at(g*15,8,2.5),h.at(g*19,3,2)],3.4,m) for g in(-1,1)]; x,y=h.x,h.y+23; b=petal('#1450c8',.1); egg(x-1,y,24,24,7,23,0,b); egg(x+11,y+11,42,6.5,13,5,-8,b); pass
WORMS=[('#e0606e',['#ea8a92'],w_none),('#5fa312',['#3c7a10'],w_leaf),('#a0602e',['#7c4420'],w_hat),('#e0a018',['#e2c884'],w_specs),('#9a4ae8',['#e85aa8'],w_bow),('#0c9cb4',['#0a6a8c'],w_ant),('#dc2444',['#f0540a','#f0a000','#0a9448','#1460d8'],w_tash),('#f09a0e',['#c86e06'],w_crown),('#4a34d0',['#8474e8'],w_wiz),('#cdbfa4',['#24242c'],w_patch)]
def mound(front): # earth thrown up round the hole; the front half is drawn over the worm
    soil=mottled('soil','#241107','#4a2a16',.95,5); R=random.Random(5)
    n,s=26,90; V=[]
    for i in range(n+1):
        for k in range(s): t=2*math.pi*k/s; u=i/n; r=34+42*u; V.append((85+r*math.cos(t),46+r*.36*math.sin(t),2+17*math.sin(math.pi*min(1,.18+u*.82))+2.4*math.sin(t*7+u*5)*math.sin(math.pi*u)+1.6*math.sin(t*13-u*9)*math.sin(math.pi*u)))
    F=[(i*s+k,i*s+(k+1)%s,(i+1)*s+(k+1)%s,(i+1)*s+k) for i in range(n) for k in range(s) if not front or k<s//2+2 or k>s-3]; mesh(V,F,soil)
    if not front: plate([poly([(85+37*math.cos(t),46+13*math.sin(t)) for t in[2*math.pi*k/50 for k in range(50)]])],0,2,.5,mat('hole','#0a0402',1.))
    for _ in range(40): t=R.uniform(0,math.pi) if front or R.random()<.0 else R.uniform(math.pi,2*math.pi); r=R.uniform(44,76); q=R.uniform(1.8,5.4); egg(85+r*math.cos(t),46+r*.36*math.sin(t),17-abs(r-55)*.4,q,q*.8,q*.8,R.uniform(0,180),soil,12)
