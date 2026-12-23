# Plants, bottles, gifts, medallions and the garden ground. A plant lies on the table facing up, so that it is seen from the front.
import functools
def smooth(o): [setattr(f,'use_smooth',True) for f in o.data.polygons]; return o
def mesh(V,F,m,sub=0): me=bpy.data.meshes.new('m'); me.from_pydata([(x/100,-y/100,z/100) for x,y,z in V],[],F); me.validate(); o=smooth(add(bpy.data.objects.new('m',me),m)); b=__import__('bmesh').new(); b.from_mesh(me); __import__('bmesh').ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free(); return o
def egg(x,y,z,rx,ry,rz,a,m,seg=32,tip=0): # an ellipsoid turned by a degrees; tip lifts its far end
    o=ball(0,0,0,100,m,seg); o.scale=(rx/100,ry/100,rz/100); o.rotation_euler=(0,-math.radians(tip),-math.radians(a)); o.location=(x/100,-y/100,z/100); return o
def leaf(x,y,a,l,w,m,z=8,lift=14,cup=.28,bend=0):  # a pointed leaf from (x,y) towards a, arching off the ground, with a fold along the middle
    n,k=20,8; V=[]; a=math.radians(a)
    for i in range(n+1):
        t=i/n; h=math.sin(math.pi*t**.8)*w/2 if 0<i<n else .15; b=a+math.radians(bend)*t; cx=x+l*t*math.cos(b); cy=y+l*t*math.sin(b); ux,uy=-math.sin(b),math.cos(b)
        for j in range(k+1): s=2*j/k-1; V.append((cx+ux*h*s,cy+uy*h*s,z+lift*math.sin(math.pi*min(1,t*1.05)*.9)+h*(1-(1-abs(s))**2)*cup*2+(1-t)*2))
    F=[(i*(k+1)+j,i*(k+1)+j+1,(i+1)*(k+1)+j+1,(i+1)*(k+1)+j) for i in range(n) for j in range(k)]; o=mesh(V,F,m); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.025; s.offset=0; return o
def stalk(P,r,m,z=8,taper=1.,rise=0): # a stem through the points, thinner towards its end
    c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=1/100; c.bevel_resolution=8; c.use_fill_caps=True; q=c.splines.new('NURBS'); q.points.add(len(P)-1); q.use_endpoint_u=True; q.order_u=min(4,len(P))
    for i,(p,(x,y)) in enumerate(zip(q.points,P)): t=i/(len(P)-1); p.co=(x/100,-y/100,(z+rise*t)/100,1); p.radius=r*(1-t*(1-taper))
    q.use_smooth=True; return add(bpy.data.objects.new('t',c),m)
def lathe(x,y,z,prof,m,seg=64,a=0):  # turn a profile [(radius, distance down the axis)] about an axis lying on the table
    a=math.radians(a); V=[]; ax,ay=-math.sin(a),math.cos(a); sx,sy=math.cos(a),math.sin(a)
    for r,d in prof:
        for k in range(seg): t=2*math.pi*k/seg; V.append((x+ax*d+sx*r*math.cos(t),y+ay*d+sy*r*math.cos(t),z+r*math.sin(t)))
    n=len(prof); F=[(i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k) for i in range(n-1) for k in range(seg)]+[tuple(range(seg)),tuple(range((n-1)*seg,n*seg))]; return mesh(V,F,m)
@functools.lru_cache(None)
def petal(c,k=.35): return mottled('petal'+c,c,'#'+''.join('%02x'%min(255,int(int(c[i:i+2],16)*1.12+16)) for i in(1,3,5)),.38,1.6,Subsurface_Weight=.5,Subsurface_Scale=.12,Coat_Weight=k,Coat_Roughness=.2)
@functools.lru_cache(None)
def green(c='#1d5c16',d='#3f8f22'): return mottled('green'+c,c,d,.42,1.8,Subsurface_Weight=.35,Subsurface_Scale=.1,Coat_Weight=.25,Coat_Roughness=.25)
X,Y=150,190
G1=('#1d5c16','#3f8f22')
def rosette(n=5,l=62,c=G1,w=27): [leaf(X,Y+4,-168+i*156/(n-1)+(8 if i*2<n-1 else -8 if i*2>n-1 else 0),l,w,green(*c),z=4+3*(i%2),lift=16) for i in range(n)]
def bloom(x,y,c,mid,n,r,w,off=0,z=34,tip=12):
    for i in range(n): a=360/n*i+off; t=math.radians(a); egg(x+math.cos(t)*r,y+math.sin(t)*r,z+(i%2)*2.5,r*.86,w,7,a,petal(c),tip=tip)
    if mid: egg(x,y,z+5,r*.5,r*.5,r*.3,0,petal(mid)); [egg(x+r*.46*math.sqrt((k+.5)/60)*math.cos(k*2.4),y+r*.46*math.sqrt((k+.5)/60)*math.sin(k*2.4),z+5+r*.3*math.sqrt(max(0,1-(k+.5)/68)),2.1,2.1,2.4,0,petal(mid,.2),10) for k in range(60)]
def f_sun(): stalk([(X,Y),(X-4,150),(X,86)],5.5,green(*G1)); rosette(); bloom(X,84,'#f0920a',None,13,40,11,14,28,8); bloom(X,84,'#ffa800','#6b2f0c',13,37,11,0,36)
def f_moon(): stalk([(X,Y),(X+5,140),(X,90)],5.5,green(*G1)); rosette(); bloom(X,88,'#6418b0','#ffcf2e',6,36,21,30)
def f_rose():
    stalk([(X,Y),(X,150),(X,100)],5.5,green(*G1)); rosette(5,66)
    for k,(n,r,w,c) in enumerate(((6,36,25,'#a8104e'),(5,25,21,'#c62066'),(5,14,16,'#dc3c80'),(3,6,10,'#ea5c98'))):
        for i in range(n): a=360/n*i+k*33; t=math.radians(a); egg(X+math.cos(t)*r*1.05,92+math.sin(t)*r*1.05,28+k*9,w*.62,w*1.08,9,a+8,petal(c),tip=38+k*5)
def cap(x,y,r,h): # toadstool: cream foot, frill, red dome with raised spots
    foot=mat('foot','#f3e2c4',.5,Subsurface_Weight=.4,Subsurface_Scale=.1); red=mat('toad','#d3121f',.14,Coat_Weight=1.,Subsurface_Weight=.2,Subsurface_Scale=.1); dot_=mat('spot','#fff4dc',.45)
    lathe(x,y,r*.42,[(r*.05,0),(r*.24,1),(r*.23,h*.4),(r*.31,h*.86),(r*.27,h*.97),(r*.08,h)],foot); R=[(r*.02,-r*.78)]+[(r*math.sin(t),-r*.78*math.cos(t)) for t in [math.pi/2*i/14 for i in range(1,15)]]+[(r*.97,r*.1),(r*.8,r*.16),(r*.25,r*.08)]; lathe(x,y,r*.6,R,red)
    for u,v,s in((-.5,-.1,.15),(.03,-.38,.2),(.55,-.08,.14),(-.12,-.02,.11),(.27,.02,.08),(-.32,-.5,.1)): q=math.sqrt(max(.02,1-u*u-(v/.78)**2)); egg(x+u*r,y+v*r,r*.6+q*r*.97,r*s*(.4+.6*math.sqrt(1-u*u)),r*s*.85,r*.05,0,dot_)
def f_caps(): cap(110,150,31,48); cap(196,158,26,38); cap(152,112,47,82); [leaf(x,196,a,34,12,green(*G1),z=2,lift=9) for x,a in((128,-150),(140,-60),(176,-120),(182,-35),(96,-160),(212,-30))]
def clump(S,c,n,l,seed,rnd=.75): # a leafy bush: leaves all over a few hidden balls
    rng=random.Random(seed); core=mat('core'+c[0],c[0],.9); m=green(*c)
    for x,y,r in S:
        ball(x,y,r*.4,r*.86,core,24,.6)
        for k in range(int(n*r*r/1500)):
            u=math.sqrt(rng.random()); t=rng.random()*6.283; px,py=x+u*r*math.cos(t),y+u*r*math.sin(t); z=r*.4+math.sqrt(1-u*u)*r*.55; egg(px,py,z,l,l*.55,l*.16,math.degrees(t)+rng.uniform(-50,50),m,14,tip=rng.uniform(-5,40))
B1=((105,160,36),(196,160,36),(118,112,38),(184,114,38),(150,140,46),(150,88,34))
def f_berry():
    clump(B1,('#12501c','#2f842a'),62,11,3); b=mat('berry','#1450d8',.1,Coat_Weight=1.,Subsurface_Weight=.3,Subsurface_Scale=.08)
    for x,y in((96,148),(126,98),(168,78),(198,118),(150,134),(206,166),(116,178),(172,172)): ball(x,y,52,11.5,b); egg(x-1,y-2,63,3.6,3.6,1.5,0,mat('cup','#0b2f86',.5),10)
def f_tulip():
    for x,y,s in((104,118,.86),(198,112,.9),(150,82,1.12)):
        stalk([(X+(x-X)*.15,Y),(X+(x-X)*.7,(Y+y)/2+16),(x,y+20)],4.6,green(*G1))
        for dx,z,c in((-9,26,'#c93204'),(9,26,'#c93204'),(-16,34,'#dd4a04'),(16,34,'#dd4a04'),(0,42,'#f06a0c')): egg(x+dx*s,y+(0 if dx else 2),z,33*s,15*s,11*s,90+dx*.75,petal(c))
    rosette(4,60,w=22)
def f_bubble():
    B=((104,104,25),(196,96,28),(150,64,33),(84,148,17),(214,146,19)); st=('#0f5548','#238a70'); L=liquid(6)
    for x,y,r in B: stalk([(X,Y),((X+x)/2+(x-X)*.12,(Y+y)/2),(x,y)],3.6,green(*st),z=6,rise=14)
    rosette(5,56,st)
    for x,y,r in B: ball(x,y,14+r,r*.93,L); ball(x,y,14+r,r,glass)
def curl(x0,y0,x,y,r,g,m,w):
    P=[(x0,y0),((x0+x)/2-g*6,(y0+y)/2+16)]
    for i in range(34): t=i/33; a=(math.pi if g>0 else 0)+g*t*8.6; q=r*(1-t*.8); P.append((x+q*math.cos(a),y+q*math.sin(a)))
    stalk(P,w,m,z=8,taper=.45,rise=16); ball(*P[-1],27,w*.95,mat('tip','#e9ff62',.2,Emission_Color=lin('#d6ff3a'),Emission_Strength=.8),24)
FN=('#3f7a0c','#82b820')
def f_fern(): curl(X,Y,98,120,25,1,green(*FN),5.5); curl(X,Y,204,114,27,-1,green(*FN),5.5); curl(X,Y,150,72,33,1,green(*FN),6.5); rosette(5,50,FN,22)
def f_bells():
    for g in(-1,1): stalk([(X+g*(3+80*u**1.5),Y-128*math.sin(u*2.0)) for u in [i/9 for i in range(10)]],4.2,green(*G1),z=10,rise=22,taper=.6)
    rosette(5,60); blue=mat('bell','#3344e8',.25,Coat_Weight=.7,Subsurface_Weight=.4,Subsurface_Scale=.1); gold_=mat('clap','#ffc72a',.25,Coat_Weight=.6)
    for g,u,s in((-1,.55,1),(1,.5,1),(-1,1,1.05),(1,.97,1.1)):
        x,y=X+g*(4+78*u**1.5),Y-128*math.sin(u*2.0)+4; w=20*s; h=42*s; lathe(x,y,26,[(w*.1,0),(w*.4,h*.05),(w*.62,h*.2),(w*.72,h*.45),(w*.82,h*.72),(w*1.0,h*.9),(w*1.2,h),(w*1.12,h*1.01),(w*.6,h*.9)],blue,a=g*4); ball(x,y+h*1.05,26,5.6*s,gold_,24)
def pad(x,y,rx,ry,m,ribs=13):
    n,s=40,96; V=[]
    for i in range(n+1):
        t=math.pi*i/n
        for k in range(s): f=2*math.pi*k/s; q=1+.07*math.cos(f*ribs)*math.sin(t); V.append((x+rx*q*math.sin(t)*math.cos(f),y-ry*math.cos(t),rx*.8+rx*q*.8*math.sin(t)*math.sin(f)))
    mesh(V,[(i*s+k,i*s+(k+1)%s,(i+1)*s+(k+1)%s,(i+1)*s+k) for i in range(n) for k in range(s)],m); th=mat('thorn','#fff0cf',.5)
    for f in range(1,ribs//2+1):
        for j in range(-3,4): t=math.pi/2+j*.36; a=2*math.pi*f/ribs; egg(x+rx*1.07*math.sin(t)*math.cos(a),y-ry*math.cos(t),rx*.8+rx*.87*math.sin(t)*math.sin(a),1.7,1.7,2.6,0,th,8)
CA=('#0f6432','#25904e')
def cactus(k): [pad(X+(x-X)*k,Y+(y-Y)*k,rx*k,ry*k,green(*CA)) for x,y,rx,ry in((100,146,19,30),(199,138,20,34),(150,136,38,60))]
def f_cactus(): cactus(1); [bloom(x,y,'#ff4d9e','#ffd65a',8,r,r*.42,z=z) for x,y,r,z in((150,74,15,40),(199,104,9.5,24),(100,116,8.5,22))]
def f_star():
    stalk([(X,Y),(X-4,140),(X,90)],5.5,green(*G1)); rosette()
    for n,l,w,c,o,z in((5,68,34,'#4fa8f0',-90,26),(5,48,28,'#f2f8ff',-54,36)): [leaf(X,88,360/n*i+o,l,w,petal(c),z=z,lift=10,cup=.2) for i in range(n)]
    egg(X,88,46,12,12,9,0,petal('#ffcf2e'))
def f_tree():
    bark=mottled('bark','#5d3012','#94582a',.6,3); stalk([(X,Y+8),(X-4,160),(X,112)],13,bark,z=12,taper=.6); stalk([(X,156),(128,134),(106,108)],7,bark,z=14,taper=.6); stalk([(X,150),(174,130),(194,104)],7,bark,z=14,taper=.6)
    clump(((94,104,33),(206,102,34),(118,66,36),(184,64,36),(150,92,38),(150,44,32)),('#b05e00','#ea9c0c'),70,10,5)
    for x,y,j in((88,112,0),(122,58,6),(152,98,4),(184,72,2),(212,108,7),(152,32,1)): ball(x,y,58,11.5,LIQ[j]); ball(x,y,58,12.4,glass)
def bud(c):
    def f(): stalk([(X,Y),(X+3,150),(X+2,116)],5,green(*G1)); rosette(4,52); egg(X+2,102,18,31,18,16,90,petal(c)); egg(X-5,106,24,26,10,12,84,petal(c)); egg(X+9,107,24,26,10,12,96,petal(c)); [leaf(X+2,132,a,44,19,green(*G1),z=26,lift=8) for a in(-122,-58)]; leaf(X+2,132,-90,36,18,green(*G1),z=36,lift=6)
    return f
def b_tree(): stalk([(X,Y+4),(X-3,150),(X,108)],6,mottled('bark','#5d3012','#94582a',.6,3)); [leaf(X,y,a,42,24,green('#b05e00','#ea9c0c'),z=10,lift=12) for a,y in((-150,146),(-30,140),(-140,122),(-40,118),(-90,112))]
def sprout(): stalk([(X,Y),(X+1,176),(X,158)],4.4,green('#357f18','#66b32c')); [leaf(X,160,a,46,27,green('#357f18','#66b32c'),z=10,lift=12) for a in(-150,-30)]
FLORA=[(f_sun,bud('#ffa812')),(f_caps,lambda:(cap(128,166,20,26),cap(172,158,25,34))),(f_moon,bud('#6418b0')),(f_berry,lambda:clump([(X+(x-X)*.68,Y+(y-Y)*.68,r*.68) for x,y,r in B1],('#12501c','#2f842a'),110,8,3)),(f_tulip,bud('#dd4a04')),(f_bubble,bud('#12b4c4')),
  (f_rose,bud('#e6428a')),(f_fern,lambda:(curl(X,Y,150,128,24,1,green(*FN),5.5),rosette(4,46,FN,20))),(f_bells,bud('#3f52f0')),(f_cactus,lambda:cactus(.62)),(f_star,bud('#a8d8ff')),(f_tree,b_tree)]
# ---------- the bottles: a half-width for each height, blown glass, liquid, cork ----------
C_=lambda t:min(1,max(0,t)); ip=lambda t,a,b:float(np.interp(t,a,b))
JARS=[('#e0142f',lambda t:62*math.sqrt(C_(1-(2*t-1)**2))),('#1668f0',lambda t:18+48*t**1.1),('#12a04a',lambda t:52),('#ffb400',lambda t:62*max(0,math.sin(math.pi*(.12+t*.8)))**.6),('#8a2be0',lambda t:34+26*math.cos(t*3*math.pi)**2),('#ff6a10',lambda t:62-32*t),
 ('#12bcd4',lambda t:38*math.sqrt(max(.12,1-(t/.45*2-1)**2)) if t<.45 else 60*math.sqrt(max(.05,1-((t-.45)/.55*2-1)**2))),('#ff4fae',lambda t:62*max(0,math.sin(math.pi*(.25+.75*t)))**.8+4),('#86d01a',lambda t:40+20*t**3),('#f1e4bd',lambda t:60*max(0,1-abs(2*t-1))**.8+6),
 ('#8c0a2c',lambda t:22+40*abs(2*t-1)**1.3),('#0b9c8a',lambda t:20+44/(1+math.exp(-(t-.45)*14))),('#2a2fc8',lambda t:32),('#ff946c',lambda t:62*math.sqrt(max(0,math.sin(math.pi*C_(t*.86+.02))))*(.45+.55*t)),('#6fe8b2',lambda t:28+32*C_(math.sin(t*4*math.pi-.6))**.7),('#b9c8da',lambda t:ip(t,[0,.28,.72,1],[24,60,60,24])),
 ('#d0149c',lambda t:50*math.sqrt(max(.08,1-((t%.5)/.5*2-1)**2)) if t<1 else 16),('#f0e426',lambda t:ip(t,[0,.5,.52,1],[22,34,60,60])),('#ff3410',lambda t:10+54*max(0,math.sin(math.pi*t**1.7*.72))),('#c8940a',lambda t:ip(t,[0,.2,.4,.6,.8,1],[30,58,38,58,38,60]))]
def jar(i):
    c,f=JARS[i]; T_=[k/60 for k in range(61)]; W=np.array([max(14.,f(t)) for t in T_]); W=np.convolve(np.r_[[14]*3,W,[W[-1]]*3],np.ones(7)/7,'valid'); W=[float(v) for v in W]; W[-1]*=.8; W[-2]*=.94
    P=[(16,-38),(16,-4)]+[(max(w,16) if t<.1 else w,t*118) for w,t in zip(W,T_)]; R=max(W); z=R+4
    COL.append(c); L=liquid(len(COL)-1); body=[(max(2,w-4.5),t*118) for w,t in zip(W,T_) if t*118>=30]; body[-1]=(body[-1][0],113.5); lathe(84,84,z,[(body[0][0]*.2,30)]+body,L)
    clear_=shell('jar'); n=clear_.node_tree.nodes; d=n.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=lin('#a9d0d2'); mx=n.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.06; old=[x for x in n if x.type=='BSDF_TRANSPARENT'][0]; tgt=old.outputs[0].links[0].to_socket; l=clear_.node_tree.links; l.new(old.outputs[0],mx.inputs[1]); l.new(d.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],tgt)
    lathe(84,84,z,P,clear_); ring_=lathe(84,84,z,[(12,-32),(20,-31),(22,-27),(21,-22),(15,-20)],clear_); lathe(84,84,z,[(10,-60),(13.5,-58),(12.5,-34),(11,-22)],mottled('cork','#8a5426','#c08c52',.85,9))
    rng=random.Random(i); [ball(84+rng.uniform(-.6,.6)*R*.7,rng.uniform(130,190),z+R*.78,rng.uniform(1.6,3.6),bubble,16) for _ in range(7)]
# ---------- small things ----------
def drop(x,y,r=29,z=0):
    m=mat('water','#0a5cf0',.03,Subsurface_Weight=.6,Subsurface_Scale=.2,Coat_Weight=1.,Emission_Color=lin('#0a6cff'),Emission_Strength=.12)
    lathe(x,y,r+z,[(.4,-58*r/29)]+[(r*(1-(1-u)**1.7)*.9*(.35+.65*u),(-57+45*u)*r/29) for u in [k/12 for k in range(1,12)]]+[(r*math.sin(a),-r*math.cos(a)) for a in [math.radians(66+k*6) for k in range(19)]]+[(.4,r)],m)
def kernels(x,y,z=0,s=1.): m=mottled('kern','#5a2a0a','#a5611f',.25,2,Coat_Weight=.5); [egg(x+a*s,y+b*s,z+12,23*s,13.5*s,12*s,t,m) for a,b,t in((-18,8,-60),(18,8,60),(0,-14,90))]
def coin(x,y,r,z=0): plate([circ(x,y,r)],z,9,2.4,gold); ring(x,y,z+9,r*.87,2.6,gold); star(x,y,r*.6,z+7,7,gold)
def coins(x,y,z=0): coin(x-17,y-13,32,z); coin(x+16,y+12,37,z+10)
def chest(x,y,z=0):
    w=wood('chest','#4a200a','#a0521f','x',1.4); plate([rr(x,y+18,84,48,8)],z,34,7,w); lathe(x-44,y-14,z+20,[(19,0),(22,2),(22,86),(19,88)],w,a=-90)
    for d in(-30,30): plate([rr(x+d,y+18,12,50,3)],z+30,9,2.4,gold); lathe(x+d-6,y-14,z+20,[(23,0),(24.5,1),(24.5,11),(23,12)],gold,a=-90)
    plate([rr(x,y+6,90,9,3)],z+34,8,2.4,gold); plate([rr(x,y+12,22,27,6)],z+38,9,3,gold); plate([circ(x,y+11,4.2)],z+44,4,1,enamel)
def i_garden(x,y,z): soil=mottled('soil','#2a140a','#4d2a15',.9,6); egg(x,y+28,z,30,12,10,0,soil); stalk([(x,y+26),(x+1,y+10),(x,y-4)],4.4,green('#357f18','#66b32c'),z=z+4); [leaf(x,y-2,a,38,24,green('#357f18','#66b32c'),z=z+4,lift=10) for a in(-150,-30)]
def i_shelf(x,y,z): L=LIQ[4]; ball(x,y+12,z+22,25,L); ball(x,y+12,z+22,27.5,glass); lathe(x,y-36,z+22,[(8,0),(8,22)],glass); lathe(x,y-46,z+22,[(8,0),(10,2),(9,17)],mottled('cork','#8a5426','#c08c52',.85,9)); [ball(x+a,y+b,z+47,2.4,bubble,12) for a,b in((-6,16),(8,8),(3,22))]
def i_shop(x,y,z): coin(x-14,y-11,25,z); coin(x+12,y+9,30,z+10)
def i_water(x,y,z): drop(x,y+11,25,z)
def i_seeds(x,y,z): kernels(x,y+4,z,.95)
def chevron(x,y,z,g): bar([(x-g*9,y-22),(x+g*11,y),(x-g*9,y+22)],z+7,7.5)
def speaker(mute,x=62,y=62):
    plate([poly([(x-34,y-11),(x-20,y-11),(x-2,y-28),(x-2,y+28),(x-20,y+11),(x-34,y+11)])],0,13,3,ivory)
    if mute: bar([(x+13,y-11),(x+35,y+11)],7,4.6); bar([(x+35,y-11),(x+13,y+11)],7,4.6)
    else: bar(arc(x-4,y,20,-42,42),7,4.4); bar(arc(x-4,y,36,-42,42),7,4.4)
def medal(kind):     # a level on the map
    rim={'done':brass,'now':gold,'lock':mat('steel','#5b6670',.35,Metallic=1.)}[kind]; plate([circ(0,0,98)],0,26,11,rim); ring(0,0,26,86,5,rim)
    plate([circ(0,0,80)],12,20,12,{'done':mottled('plum','#4a1590','#6a22c0',.16,.6,Coat_Weight=.8,Coat_Roughness=.04),'now':emerald,'lock':mottled('coal','#0c2228','#15343b',.4,1.)}[kind])
    if kind=='lock': pale=mat('pale','#b9b7a6',.45); bar_=arc(0,-14,21,-180,0)+[(21,4)]; tube([(-21,4)]+bar_,5.6,42,pale); plate([rr(0,20,66,48,10)],32,16,6,pale); plate([circ(0,14,6.4)],46,4,1,enamel); plate([poly([(-3,14),(3,14),(5.5,33),(-5.5,33)])],46,4,.6,enamel)
# ---------- the sky button ----------
def sky(n):
    x=y=100
    if n=='day': bloom(x,y,'#ffa800',None,12,52,9,z=10,tip=0); egg(x,y,18,42,42,24,0,mat('sun','#ffc31e',.3,Coat_Weight=.5,Emission_Color=lin('#ffae00'),Emission_Strength=.35))
    if n=='night': m=mat('moon','#f3e7bd',.4,Subsurface_Weight=.3,Subsurface_Scale=.1,Coat_Weight=.3); P=[(x+56*math.cos(a),y+56*math.sin(a)) for a in [math.radians(24.6+k*5.004) for k in range(51)]]+[(x+24+46*math.cos(a),y-14+46*math.sin(a)) for a in [math.radians(245.2-k*3.82) for k in range(1,50)]]; plate([poly(P)],0,16,2.5,m); star(x+36,y-18,15,2,10,gold); star(x+22,y+16,9,2,8,gold)
    if n=='autumn': [leaf(x-4,y+48,a,l,w,petal(c),z=6+k*3,lift=10) for k,(a,l,w,c) in enumerate(((-150,62,30,'#c93a12'),(-30,62,30,'#c93a12'),(-122,82,34,'#e0641a'),(-58,82,34,'#e0641a'),(-90,100,38,'#f08c1e')))]; stalk([(x-4,y+44),(x,y+66)],4,petal('#8a3a12'))
    if n=='winter': ice=mat('ice','#bfe6ff',.12,Subsurface_Weight=.5,Subsurface_Scale=.1,Coat_Weight=1.); [(tube([(x,y),(x+68*math.cos(a),y+68*math.sin(a))],5.4,10,ice),[tube([(x+q*math.cos(a),y+q*math.sin(a)),(x+q*math.cos(a)+22*math.cos(a+g),y+q*math.sin(a)+22*math.sin(a+g))],4.2,10,ice) for q in(28,44) for g in(-.95,.95)]) for a in [math.radians(k*60+30) for k in range(6)]]
    if n=='spring': bloom(x,y,'#ff9cc4','#ffd23c',5,40,26,-90,14,14)
# ---------- the garden ----------
BEDS=[(158+c*278,196+r*272) for r in range(4) for c in range(3)]
SEASONS={'':(('#1f5a1c','#4f9a2e'),1.),'-spring':(('#2f7d1e','#83cc44'),1.1),'-autumn':(('#6b4a12','#c08e2a'),1.),'-winter':(('#dfeaf6','#ffffff'),0)}
def merged(V,F,m,flat_=False): me=bpy.data.meshes.new('g'); V=np.asarray(V,np.float32).reshape(-1,3)*np.array([.01,-.01,.01],np.float32); F=np.asarray(F,np.int32); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); k=F.shape[1]; me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,k)); me.polygons.foreach_set('loop_total',np.full(len(F),k)); me.update(); me.validate(); o=add(bpy.data.objects.new('g',me),m); return o if flat_ else smooth(o)
def noise2(x,y,seed,scale): rng=np.random.default_rng(seed); s=np.zeros_like(x,float); 
def waves(x,y,seed,size):  # a gentle uneven height
    rng=np.random.default_rng(seed); h=0
    for k in range(10): a=rng.uniform(0,6.28); q=2*np.pi/size*rng.uniform(.5,1.8); h=h+np.sin((x*np.cos(a)+y*np.sin(a))*q+rng.uniform(0,6.28))
    return h/10
def sheet(m,f,step=5,x0=-40,y0=-40,x1=912,y1=1194):
    xs=np.arange(x0,x1+step,step); ys=np.arange(y0,y1+step,step); X_,Y_=np.meshgrid(xs,ys); Z=f(X_,Y_); n=len(xs); i=np.arange((len(ys)-1)*(n-1)); r=i//(n-1); c=i%(n-1); a=r*n+c; return merged(np.stack([X_,Y_,Z],-1),np.stack([a,a+n,a+n+1,a+1],-1),m)
def ground(season,quick=1):
    (c1,c2),tall=SEASONS[season]; rng=np.random.default_rng(4); inbed=lambda x,y,r:np.min([np.hypot(x-a,y-b) for a,b in BEDS],0)<r
    if season=='-winter': snow=mat('snow','#a2aebd',.6,Subsurface_Weight=.3,Subsurface_Scale=.15,Coat_Weight=.1); sheet(snow,lambda x,y:12+24*waves(x,y,1,250)+1.2*waves(x,y,2,26)-60*(np.min([np.hypot(x-a,y-b) for a,b in BEDS],0)<92))
    else:
        base=mottled('lawn',c1,c1,.9,.6); sheet(base,lambda x,y:4+4*waves(x,y,1,190)-50*(np.min([np.hypot(x-a,y-b) for a,b in BEDS],0)<92),8); N=int(150000*quick); x=rng.uniform(-20,892,N); y=rng.uniform(-20,1174,N); k=~inbed(x,y,96); x,y=x[k],y[k]; n=len(x)
        a=rng.uniform(0,6.283,n); w=rng.uniform(1.5,2.6,n); h=rng.uniform(9,19,n)*tall; b=rng.uniform(0,6.283,n); lean=rng.uniform(2,11,n); z=4+4*waves(x,y,1,190); dx,dy=np.cos(a)*w,np.sin(a)*w; lx,ly=np.cos(b)*lean,np.sin(b)*lean
        V=np.stack([np.stack(q,-1) for q in((x-dx,y-dy,z),(x+dx,y+dy,z),(x+dx*.75+lx*.4,y+dy*.75+ly*.4,z+h*.6),(x-dx*.75+lx*.4,y-dy*.75+ly*.4,z+h*.6),(x+lx,y+ly,z+h))],1); i=np.arange(n)[:,None]*5; F=np.concatenate([i+[0,1,2],i+[0,2,3],i+[3,2,4]]); lot=np.arange(n)%6
        for g in range(6): # six shades, mixed
            t=.12+g*.16; c='#'+''.join('%02x'%round(int(c1[j:j+2],16)*(1-t)+int(c2[j:j+2],16)*t) for j in(1,3,5)); m=mat(f'blade{g}',c,.5,Subsurface_Weight=.0,Specular_IOR_Level=.3); s=lot==g; q=int(s.sum()); i=np.arange(q)[:,None]*5; merged(V[s],np.concatenate([i+[0,1,2],i+[0,2,3],i+[3,2,4]]),m)
    soil=mottled('soil','#241107','#4a2a16',.95,5); peb=[mat(f'peb{k}',c,.32,Coat_Weight=.35,Coat_Roughness=.2) for k,c in enumerate(('#59626a','#7d817c','#454e57','#6e675c'))]; R=random.Random(4); snowcap=season=='-winter' and snow
    for i,(x,y) in enumerate(BEDS):
        r_=np.linspace(0,92,40); a_=np.linspace(0,2*np.pi,97)[:-1]; A,B=np.meshgrid(a_,r_); px,py=x+B*np.cos(A),y+B*np.sin(A); z=6+9*np.cos(B/92*np.pi/2)+3.2*waves(px,py,7,30)+1.8*waves(px,py,8,11); q=np.arange(39*96); u=q//96; v=q%96; merged(np.stack([px,py,z],-1),np.stack([u*96+v,u*96+(v+1)%96,(u+1)*96+(v+1)%96,(u+1)*96+v],-1),soil)
        for _ in range(46): t=R.random()*6.283; q=math.sqrt(R.random())*82; s=R.uniform(1.6,4.6); egg(x+q*math.cos(t),y+q*math.sin(t),14+6*math.cos(q/92*1.57),s,s*.8,s*.7,R.uniform(0,180),soil,8)
        for k in range(14):
            a=2*math.pi*k/14+i*.3; s=R.uniform(.93,1.08); m=gold if i==2 else R.choice(peb); egg(x+99*math.cos(a),y+99*math.sin(a),13,22.5*s,15.5*s,14*s,math.degrees(a)+90+R.uniform(-7,7),m,28)
            if snowcap: egg(x+99*math.cos(a)-1,y+99*math.sin(a)-4,21,18*s,11.5*s,8,math.degrees(a)+90,snowcap,20)
    n=0; want={'':30,'-spring':90,'-autumn':95,'-winter':20}[season]; hues={'':('#fff1d6','#ffc62e','#f570a8','#b07cf0')}.get(season,('#fff1d6','#ffc62e','#ff8abd','#b07cf0','#ff6a5a'))
    while n<want:
        x,y=R.uniform(14,858),R.uniform(14,1140)
        if min(math.hypot(x-a,y-b) for a,b in BEDS)<130: continue
        n+=1
        if season=='-autumn': leaf(x,y,R.uniform(0,360),R.uniform(24,34),R.uniform(15,20),petal(R.choice(('#c8361a','#e88a14','#a82314','#ecc02c'))),z=20,lift=5,cup=R.uniform(-.2,.3)); continue
        if season=='-winter': [leaf(x,y,t,21,12,green('#1c6a3a','#3a9a58'),z=24,lift=5) for t in(200,340)]; [ball(x+a,y+b,31,5,mat('holly','#d1101f',.12,Coat_Weight=1.),20) for a,b in((-4,2),(5,2),(0,-5))]; continue
        [egg(x+7.5*math.cos(k*1.257),y+7.5*math.sin(k*1.257),24,6,4.6,2.4,k*72,petal(R.choice(hues) if 0 else hues[n%len(hues)]),14) for k in range(5)]; ball(x,y,26,3.8,petal('#e09a1c'),14)
