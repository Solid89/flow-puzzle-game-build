# Tiny Railway's garden: twelve plants, the ground, and the twenty cars of the train yard. Everything lies facing up, seen from the front.
SEED=lambda c:petal(c)
def f_poppy():
    stalk([(X,Y),(X+4,150),(X,96)],5.5,green(*G1)); rosette()
    for k,(n,r,w,l,c) in enumerate(((5,25,31,33,'#a80a18'),(4,16,25,25,'#c81626'))):
        for i in range(n): a=360/n*i+k*40-90; t=math.radians(a); egg(X+math.cos(t)*r,86+math.sin(t)*r,28+k*8+i*1.4,l,w,8,a,petal(c),tip=22)
    egg(X,86,47,13,13,10,0,mat('eye','#101014',.4)); [egg(X+19*math.cos(a),86+19*math.sin(a),50,2.6,2.6,2.6,0,petal('#ffd03a'),8) for a in[k*.449 for k in range(14)]]
def f_daisy(): stalk([(X,Y),(X-4,150),(X,86)],5.5,green(*G1)); rosette(); bloom(X,84,'#c9c6bd',None,15,40,8.5,12,28,8); bloom(X,84,'#e2dfd6','#f0a800',15,37,8.5,0,36)
def f_whistle():
    for g in(-1,1): stalk([(X+g*(3+80*u**1.5),Y-128*math.sin(u*2.0)) for u in [i/9 for i in range(10)]],4.2,green(*G1),z=10,rise=22,taper=.6)
    rosette(5,60)
    for g,u,s in((-1,.55,1),(1,.5,1),(-1,1,1.05),(1,.97,1.1)):
        x,y=X+g*(4+78*u**1.5),Y-128*math.sin(u*2.0)+4; w=20*s; h=42*s; lathe(x,y,26,[(w*.1,0),(w*.4,h*.05),(w*.62,h*.2),(w*.72,h*.45),(w*.82,h*.72),(w*1.0,h*.9),(w*1.2,h),(w*1.12,h*1.01),(w*.6,h*.9)],petal('#e0620a'),a=g*4); ball(x,y+h*1.05,26,5.6*s,gold,24)
def f_cherry():
    clump(B1,('#0e4a1c','#237a2c'),62,11,13); m=mat('cherry','#a80414',.08,Coat_Weight=1.,Subsurface_Weight=.2,Subsurface_Scale=.08)
    for x,y in((98,146),(128,96),(170,78),(200,120),(152,132),(208,164),(118,176),(170,172)): stalk([(x+7,y-20),(x+4,y-12),(x,y-6)],1.7,green('#6a8a1a','#8fae2c'),z=58); ball(x,y,56,12,m)
def f_lavender():
    st=('#3f6a3a','#6f9a58'); rosette(7,54,st,13); rng=random.Random(4)
    for x,y,h in((92,92,46),(120,66,56),(150,48,62),(180,68,56),(208,94,46),(136,104,44),(166,102,44)):
        stalk([(X+(x-X)*.15,Y),(X+(x-X)*.7,(Y+y)/2+26),(x,y+h*.6)],2.8,green(*st),z=8)
        for k in range(8):
            t=k/7; q=(1-.72*t)*9
            for g in(-1,0,1): egg(x+g*q+rng.uniform(-1,1),y+h*.62-h*t,20+(9 if g==0 else 0)+k,6.6*(1-.35*t),5.2*(1-.3*t),5.4,g*28-90,petal(rng.choice(('#5c2ab8','#7440cc','#4a1f9c'))),14)
def f_steam():
    st=('#0f5548','#238a70'); rng=random.Random(8); P=((100,108,26),(198,102,27),(150,66,35),(82,150,16),(216,148,18))
    for x,y,r in P: stalk([(X,Y),((X+x)/2+(x-X)*.12,(Y+y)/2),(x,y)],3.6,green(*st),z=6,rise=14)
    rosette(5,56,st); m=mat('fluff','#c4c8cc',.8,Subsurface_Weight=.6,Subsurface_Scale=.2)
    for x,y,r in P:
        for k in range(int(r*1.9)): u=1-2*(k+.5)/(r*1.9); a=k*2.4; q=math.sqrt(1-u*u); z=q*math.sin(a); z>-.3 and egg(x+q*math.cos(a)*r*.78,y+u*r*.78,16+r+z*r*.78,r*.31,r*.31,r*.29,0,m,16)
        ball(x,y,16+r,r*.8,m,24)
def f_pumpkin():
    m=mottled('pump','#8e3400','#b85004',.3,1.5,Coat_Weight=.5,Coat_Roughness=.15); [leaf(X,Y-8,a,l,30,green(*G1),z=3,lift=16) for a,l in((-172,86),(-8,86),(170,56),(12,56))]
    for g,w in((-46,21),(46,21),(-29,26),(29,26),(0,29)): egg(X+g,142,44-abs(g)*.2,w,45,40-abs(g)*.25,0,m,40)
    stalk([(X,106),(X-3,92),(X+9,78)],8,green('#4a6a12','#7c9a2a'),z=50,taper=.8); curl(X+12,100,214,92,14,1,green('#4a7a14','#7ab02a'),3)
def f_plattulip():
    for x,y,s in((104,118,.86),(198,112,.9),(150,82,1.12)):
        stalk([(X+(x-X)*.15,Y),(X+(x-X)*.7,(Y+y)/2+16),(x,y+20)],4.6,green(*G1))
        for dx,z,c in((-9,26,'#a82868'),(9,26,'#a82868'),(-16,34,'#cc4a8c'),(16,34,'#cc4a8c'),(0,42,'#e272a8')): egg(x+dx*s,y+(0 if dx else 2),z,33*s,15*s,11*s,90+dx*.75,petal(c))
    rosette(4,60,w=22)
def f_junction():
    stalk([(X,Y),(X-3,150),(X,104)],6,green(*G1)); rosette(5,66); rng=random.Random(2)
    for k in range(44):
        r=math.sqrt((k+.5)/44); a=k*2.4; x,y=X+r*47*math.cos(a),84+r*41*math.sin(a); z=22+30*math.sqrt(max(0,1-r*r)); c=rng.choice(('#1c56c8','#2e74dc','#4a90e6','#3a4ed0'))
        for i in range(4): t=i*1.571+a; egg(x+4.8*math.cos(t),y+4.8*math.sin(t),z,5.8,4.8,2.2,math.degrees(t),petal(c),12,tip=12)
        ball(x,y,z+2,1.9,petal('#f4ecc0'),10)
def f_pine():
    m=mottled('pinea','#a86204','#d08a10',.35,3,Coat_Weight=.35); egg(X,142,42,36,49,36,0,m,48); th=mat('tip','#7a5a10',.5)
    for r in range(-4,5):
        for k in range(-3,4):
            y=r*10.5; a=(k+.5*(r%2))*.44; q=math.sqrt(max(0,1-(y/49)**2)); u=q*math.sin(a)
            if q>.25: egg(X+36*u,142+y,42+36*q*math.cos(a),7.2*math.cos(a)+1,6.2,4,0,m,16); egg(X+36*u,143+y,45+36*q*math.cos(a),1.7,1.7,2.4,0,th,8)
    for n,l,z,w in((9,50,30,17),(7,62,40,16),(4,56,48,14)): [leaf(X,98,-90+(i-(n-1)/2)*150/n,l*(1-abs(i-(n-1)/2)*.07),w,green('#1f6a26','#4aa038'),z=z,lift=12) for i in range(n)]
    rosette(4,58)
def f_dahlia():
    stalk([(X,Y),(X+4,150),(X,90)],5.5,green(*G1)); rosette()
    for k,(n,l,w,c) in enumerate(((13,54,19,'#3a0a4a'),(12,43,17,'#4c1060'),(10,32,15,'#661a7c'),(7,20,12,'#8a2ea0'))): [leaf(X,86,360/n*i+k*15,l,w,petal(c),z=24+k*8,lift=9,cup=.5) for i in range(n)]
    egg(X,86,60,8,8,6,0,petal('#ffc22e'))
def tier(y,w,h,z,m,seed):
    rng=random.Random(seed); lathe(X,y-h,34,[(1,0),(w*.32,h*.5),(w*.62,h*.95),(1,h*.98)],mat('dark'+str(seed),'#0c3030',.9))
    for k in range(int(w*2.6)): u=rng.uniform(-1,1); t=math.sqrt(rng.random()); x=X+u*w*t; egg(x,y-h*(1-t)+rng.uniform(-3,3),34+w*.62*t*math.sqrt(1-u*u*.9)+z,9.5,3,2.4,90+u*52+rng.uniform(-14,14),m,10,tip=-18)
def f_fir(k=1.):
    m=green('#0d4a48','#2f8a84'); lathe(X,150,34,[(9*k,0),(10*k,46)],mottled('bark','#5d3012','#94582a',.6,3))
    for i,(y,w,h) in enumerate(((172,58,60),(136,46,54),(102,33,48)) if k==1 else ((176,38,44),(148,26,38))): tier(y,w,h,i*3,m,i+1)
    if k<1: return
    for x,y,j in((112,166,0),(142,170,3),(176,164,1),(196,168,7),(126,132,2),(158,136,5),(180,128,4),(138,98,6),(162,100,0)): ball(x,y,84,7.6,LIQ[j],32); ball(x,y,84,8.2,glass,32)
    star(X,42,25,50,14,gold)
def hip(): clump([(X+(x-X)*.62,Y+(y-Y)*.62,r*.62) for x,y,r in B1],('#0e4a1c','#237a2c'),110,8,13)
FLORA=[(f_poppy,bud('#b80e1e')),(f_daisy,bud('#d8d4ca')),(f_whistle,bud('#e0620a')),(f_cherry,hip),(f_lavender,bud('#5c2ab8')),(f_steam,bud('#c4c8cc')),(f_pumpkin,lambda:([leaf(X,Y-8,a,l,26,green(*G1),z=3,lift=14) for a,l in((-160,56),(-20,56),(-90,40))],[egg(X+g,166,24,10,20,18,0,mat('gp','#6a8a12',.3,Coat_Weight=.5),24) for g in(-14,0,14)])),(f_plattulip,bud('#cc4a8c')),(f_junction,bud('#2e74dc')),
 (f_pine,lambda:(rosette(5,56),egg(X,158,26,16,24,16,0,mottled('gpine','#6a7a10','#93a01c',.4,3)),[leaf(X,142,a,30,11,green('#1f6a26','#4aa038'),z=28,lift=8) for a in(-130,-90,-50)])),(f_dahlia,bud('#4c1060')),(f_fir,lambda:f_fir(.6))]
# ---------- the train yard: 200 by 160, wheels on the line at y=146 ----------
P_=lambda c,r=.25:c if not isinstance(c,str) else mottled('car'+c,c,'#'+''.join('%02x'%min(255,int(int(c[i:i+2],16)*1.18+6)) for i in(1,3,5)),r,1.2,Coat_Weight=.7,Coat_Roughness=.07)
DARK=mat('dk','#15181c',.4,Metallic=.4,Coat_Weight=.4); LIT=mat('lit','#ffcf6a',.3,Emission_Color=lin('#ffb640'),Emission_Strength=.7); PLANK=wood('plank','#3a1c0a','#8a5226','x',2.); TIN=mat('tin','#8f9ca8',.25,Metallic=1.)
def slab_(x,y,w,h,z,d,m,r=4,b=3): return plate([rr(x+w/2,y+h/2,w,h,min(r,w/2-.1,h/2-.1))],z,d,b,m)      # a box: left, top, width, height
def wheels(xs,r=13,c='#a80e1a'):
    slab_(4,121,192,8,8,16,DARK,3); [slab_(a,119,9,12,6,20,TIN,3) for a in(0,191)]
    for x in xs:
        plate([circ(x,146-r,r)],20,12,2.5,DARK); ring(x,146-r,32,r*.84,1.6,TIN); plate([circ(x,146-r,r*.7)],26,7.5,1.5,P_(c)); [tube([(x-r*.62*math.cos(a),146-r-r*.62*math.sin(a)),(x+r*.62*math.cos(a),146-r+r*.62*math.sin(a))],1.2,34,gold) for a in(0,1.047,2.094)]; ball(x,146-r,34,3.1,gold,20)
def pane(x,y,w=19,h=19,m=None): slab_(x-w/2-3,y-h/2-3,w+6,h+6,46,6,gold,4,2); slab_(x-w/2,y-h/2,w,h,50,4,m or LIT,2,1)
def body(x,y,w,h,m,r=6): return slab_(x,y,w,h,8,40,m,r,4)
def can(x0,x1,y,r,m,ends=.35): L=x1-x0; lathe(x0,y,26,[(r*.05,0),(r*.6,r*ends*.2),(r*.92,r*ends*.6),(r,r*ends),(r,L-r*ends),(r*.92,L-r*ends*.6),(r*.6,L-r*ends*.2),(r*.05,L)],m,a=-90)
def band(x,y,r,m=gold,w=4): lathe(x,y,26,[(r*.9,0),(r+1.6,.6),(r+1.6,w-.6),(r*.9,w)],m,a=-90)
def tub(c,c2):
    plate([poly([(18,72),(182,72),(172,120),(28,120)])],6,42,4,P_(c)); slab_(13,66,174,11,2,50,P_(c2),4)
    for x in(46,73,100,127,154): plate([poly([(x-2.5,78),(x+2.5,78),(x+2.5-(x-100)*.05,118),(x-2.5-(x-100)*.05,118)])],44,8,1.5,P_(c2))
def flat(): slab_(14,108,172,13,4,44,PLANK,3)
def steam(c,c2,c3='#c81c26'):
    wheels((48,82,146),14,c3); plate([poly([(30,102),(32,124),(6,130)])],14,24,3,P_(c2)); can(24,122,86,25,P_(c)); [band(x,86,25) for x in(50,80,104)]; ball(21,86,34,8,gold); ball(19,86,41,5.4,LIT)
    lathe(42,28,26,[(8,34),(8,8),(14,3),(16,0),(4,0)][::-1],P_(c2)); lathe(42,25,26,[(5,0),(17,1),(17,7),(5,8)],gold); ball(72,62,28,9,gold); lathe(94,46,26,[(3,0),(5,3),(5,16),(8,18)],gold)
    body(116,42,56,80,P_(c)); pane(143,68,25,25); slab_(108,32,72,13,2,54,P_(c2),6); slab_(120,92,48,3,46,4,gold,1,1); tube([(48,134),(84,134),(146,134)],3,38,TIN); [ball(x,134,38,4,gold,16) for x in(48,82,146)]
def coach(c,c2,roof,n=4,lit=None): wheels((44,72,128,156)); body(20,54,160,68,P_(c)); slab_(20,96,160,7,46,4,P_(c2),2,1.5); slab_(12,42,176,16,0,56,P_(roof),7); slab_(28,35,144,9,8,34,P_(roof),4); [pane(38+i*124/(n-1),76,17 if n>3 else 21,21,lit) for i in range(n)]
def coal(): R=random.Random(1); wheels((52,148)); m=mat('coal','#141519',.3,Coat_Weight=.5); [egg(x+R.uniform(-3,3),y,R.uniform(16,34),R.uniform(10,15),R.uniform(9,12),12,R.uniform(0,180),m,7).modifiers.new('d','DECIMATE') for x,y in[(34+i*12,64-abs(math.sin(i*.9))*14) for i in range(12)]+[(60+i*13,48-3*(i%2)) for i in range(7)]+[(80+i*14,40) for i in range(4)]]; tub('#28465e','#1a3044')
def logs():
    wheels((52,148)); flat(); bk=mottled('bark2','#4a2a12','#7a4a22',.8,4); cut=mottled('cut','#b07a3c','#cc9a5a',.6,3)
    for y,z,xs in((95,26,(24,176)),(72,26,(30,170)),(49,26,(38,162))): lathe(xs[0],y,z,[(11.5,0),(12.5,2),(12.5,xs[1]-xs[0]-2),(11.5,xs[1]-xs[0])],bk,a=-90); [lathe(x,y,z,[(1,0),(10,0),(10,1.5),(1,1.6)],cut,a=-90) for x in(xs[1]-1,xs[0]-.6)]; [egg(x,y-3,z+12,5,3,2,0,cut,12) for x in(xs[0]+26,xs[1]-34)]
    [slab_(x,34,7,82,36,8,DARK,3,2) for x in(56,137)]
def milk(): wheels((52,148)); flat(); can(24,176,77,30,mat('milk','#d3d6d8',.12,Coat_Weight=1.),.5); [band(x,77,30,TIN,7) for x in(50,140)]; lathe(97,36,26,[(5,0),(15,1),(15,10),(12,13)],TIN); spot=mat('cow','#1c1c22',.15,Coat_Weight=1.); [egg(x,y,26+math.sqrt(900-(y-77)**2)-1.5,w,h,3.5,a,spot) for x,y,w,h,a in((82,66,12,8,10),(112,86,10,7,-20),(116,60,6,5,0),(70,90,6,5,20))]; slab_(90,84,0.1,0.1,0,1,TIN)
def boxcar():
    wheels((44,72,128,156)); g=P_('#145a2a'); body(20,44,160,78,g); [slab_(20,y,160,1.6,46,2.4,P_('#0b3a1a'),.7,.5) for y in(57,70,83,96,109)]; slab_(72,46,56,75,44,8,P_('#1b6e35'),3); [tube(p,3.4,53,P_('#7ab87c')) for p in([(77,51),(123,116)],[(123,51),(77,116)])]; [tube([(68,y),(132,y)],2.2,52,TIN) for y in(46,120)]; slab_(12,33,176,14,0,56,PLANK,5)
def bullet(): wheels((54,86,150),14,'#c8901c'); plate([[((8,-118),(20,-119),(4,-108)),((52,-58),(28,-74),(76,-46)),((112,-48),(92,-48),(132,-48)),((182,-48),(170,-48),(186,-48)),((184,-118),(184,-100),(184,-120))]],6,46,12,P_('#0c48a8',.15)); slab_(28,95,155,7,48,6,ivory,2,2); pane(66,74,22,18,mat('sky','#6ab4d8',.05,Coat_Weight=1.)); [pane(x,74,15,18) for x in(102,130,158)]; ball(16,106,40,8,LIT)
def apples():
    wheels((52,148)); m=mat('apple','#b00c18',.12,Coat_Weight=1.); 
    for x,y in((36,64),(62,58),(90,52),(118,55),(146,59),(166,66),(50,72),(77,68),(104,66),(132,69),(78,42),(106,38),(130,45)): ball(x,y,30,14,m,32); stalk([(x,y-11),(x+2,y-19)],1.5,PLANK,z=32); leaf(x+1,y-15,-35,13,8,green(*G1),z=33,lift=3)
    plate([poly([(18,72),(182,72),(172,120),(28,120)])],6,42,4,PLANK); [slab_(24,y,152,1.8,46,3,DARK,.8,.5) for y in(88,104)]; slab_(13,66,174,11,2,50,PLANK,4); [slab_(x,68,6,52,46,5,DARK,2,1.5) for x in(44,150)]
def circus(): wheels((46,154),17,'#c8901c'); body(22,54,156,66,P_('#d8d2c4')); [slab_(27+i*26,55,13,64,46,5,P_('#b00e1c'),2,2) for i in range(6)]; plate([poly([(12,56),(100,14),(188,56)])],4,50,5,P_('#0c48a8')); [plate([poly([(100,16),(100+a,54),(100+a+15,54)])],52,4,1.5,P_('#e0ac1c')) for a in(-68,-30,12,50)]; [egg(20+i*20,57,46,10,7,8,0,P_(('#e0ac1c','#b00e1c')[i%2]),20) for i in range(9)]; ball(100,14,30,8,gold)
def giraffe():
    y_=mottled('gir','#9c5c06','#c08420',.45,2); br=mat('brown','#6a3410',.5); wheels((52,148)); stalk([(104,86),(102,54),(96,28)],10,y_,z=24,taper=.8); egg(84,24,30,20,11.5,12,-10,y_); egg(68,28,31,9,8,9,0,mat('muz','#e8c88a',.5)); [stalk([(x,18),(x+3,5)],2.6,y_,z=28) for x in(92,102)]; [ball(x+3,4,28,3.8,br,16) for x in(92,102)]; [egg(108+g*4,22+g*3,30,9,4.5,3,20-60*g,y_) for g in(0,)]
    egg(82,19,41,3.2,3.6,2.4,0,DARK,16); [egg(x,y,33,5,4,2.6,a,br,12) for x,y,a in((98,44,10),(106,56,40),(99,62,0),(103,34,60),(93,20,0))]; body(24,70,152,52,P_('#0f6a72')); [slab_(x,72,7,49,46,5,P_('#0a4850'),2,1.5) for x in(42,76,112,150)]; slab_(17,62,166,12,2,52,P_('#b87c04'),4)
def plow(): wheels((92,150)); body(62,54,114,68,P_('#943004')); slab_(54,42,130,15,0,56,DARK,6); [pane(x,80,20,20) for x in(94,142)]; plate([poly([(2,136),(12,60),(58,46),(66,136)])],8,48,6,P_('#b46a00')); [tube([(12+i*14,128),(22+i*11,62)],3,56,DARK) for i in range(4)]
def crane():
    wheels((52,148)); flat(); m=P_('#b88a00'); [tube([p,q],3.4,z,m) for z in(18,36) for p,q in(((98,96),(24,22)),((112,84),(36,14)))]; [tube([(98-i*14.8,96-i*14.8),(112-i*15.2+(-7.4 if i%2 else 0),84-i*14)],2.2,30,DARK) for i in range(5)]; ball(28,17,28,7,DARK); tube([(26,20),(26,64)],1.6,30,DARK); lathe(26,60,30,[(2,0),(6,2),(6,10),(2,12)],DARK); tube(arc(26,80,8,-90,150),2.6,30,TIN)
    body(84,60,62,50,m); slab_(78,50,74,12,2,52,DARK,5); pane(112,80,26,20); body(146,72,34,38,P_('#8a5c08')); [slab_(150,y,26,3,46,4,DARK,1,1) for y in(82,90,98)]
def cheese():
    wheels((52,148)); flat(); m=mottled('ched','#b87200','#d09010',.35,1.5,Subsurface_Weight=.4,Subsurface_Scale=.15,Coat_Weight=.3); d=mat('hole','#8a5204',.6); plate([poly([(26,108),(174,108),(174,52),(158,34)])],8,42,5,m)
    for x,y,r in((140,68,12),(110,90,10),(156,92,8),(82,96,6),(126,58,5),(160,56,6)): plate([circ(x,y,r)],49,1.8,.8,d); ring(x,y,50.4,r,1.3,m)
def fish():
    wheels((52,148)); flat(); plate([rr(100,74,152,70,10)],4,10,3,mat('water','#0f6a96',.15,Coat_Weight=1.)); sand=mottled('sand','#a88450','#c8a870',.8,5); [egg(26+i*13.4,104,20,11,7,12,0,sand,12) for i in range(12)]
    for x,a in((40,1),(52,-1),(158,1),(146,-1)): stalk([(x,104),(x+a*8,86),(x-a*6,66),(x+a*3,50)],3.8,green('#0f6a3a','#2f9a58'),z=18,taper=.4)
    for x,y,c,g in((78,64,'#e05a08',1),(122,84,'#e0ac10',-1)): m=petal(c); [leaf(x-g*12,y,(180 if g>0 else 0)+a,20,14,m,z=26,lift=3) for a in(-26,26)]; egg(x,y,30,18,11,9,0,m); leaf(x-g*2,y-7,-90,12,16,m,z=28,lift=2); ball(x+g*9,y-3,37,3.4,ivory,16); ball(x+g*10,y-3,39.5,1.9,DARK,12)
    [ball(x,y,34,r,glass,16) for x,y,r in((100,56,4),(104,68,3),(98,46,2.6))]; tube([(28,46),(28,106)],3,44,gold); tube([(172,46),(172,106)],3,44,gold); slab_(16,34,168,12,2,52,gold,4); slab_(36,50,5,30,46,1,ivory,2,.4)
def night(): coach('#161c56','#dca41c','#0c1034',3); [star(x,110,7,46,6,gold) for x in(58,79,100,121,142)]
def balloons():
    wheels((52,148)); [ (tube([(x,y+18),(100+(x-100)*.4,90)],1.,24,ivory),lathe(x,y-25,26+z,[(1,0)]+[(21*math.sin(math.pi*t)**.55*(1.05-.22*t),46*t) for t in[i/20 for i in range(1,20)]]+[(2.5,46),(4.5,50)],mat('bal'+c,c,.12,Coat_Weight=1.,Subsurface_Weight=.3,Subsurface_Scale=.2))) for x,y,z,c in((56,48,0,'#b80c22'),(144,48,0,'#0c4cb8'),(100,32,4,'#e09600'),(78,62,14,'#0c7a34'),(124,62,14,'#d8408c'))]; tub('#5e1a98','#421070')
def cake():
    wheels((52,148)); flat(); pink=mat('ice1','#d8789c',.35,Subsurface_Weight=.5,Subsurface_Scale=.1,Coat_Weight=.3); white=mat('ice2','#d8d0c4',.4,Subsurface_Weight=.5,Subsurface_Scale=.1); sp=mottled('sponge','#8a5226','#b0763c',.85,6)
    for y,w,h,c in((82,132,27,pink),(58,96,25,white),(36,60,23,pink)):
        lathe(100,y,28,[(w/2-2,0),(w/2,2),(w/2,h)],sp); lathe(100,y-4,28,[(1,0),(w/2,.6),(w/2+3,4),(w/2+3,9),(w/2,11)],c); n=int(w/11); [egg(100+(w/2+1)*math.sin(a),y+8+3*(i%2),28+(w/2+1)*math.cos(a),6,8,5,0,c,16) for i,a in enumerate([math.pi*(k/n-.5) for k in range(n+1)])]
    ball(100,24,30,10,mat('cherry2','#a80414',.08,Coat_Weight=1.)); stalk([(100,16),(106,4)],1.6,green(*G1),z=30)
def caboose(): wheels((44,72,128,156)); m=P_('#a01018'); body(26,62,148,60,m); slab_(16,50,168,14,0,56,P_('#4a0a0e'),6); body(70,24,60,28,m); slab_(62,14,76,12,2,52,P_('#4a0a0e'),5); [pane(x,38,14,13) for x in(86,114)]; [pane(x,86) for x in(54,100,146)]; slab_(26,108,148,5,46,4,gold,2,1.2); [tube([(x,72),(x,122)],2,46,gold) for x in(14,186)]; [tube([(a,74),(b,74)],2,46,gold) for a,b in((12,26),(174,188))]
def gems():
    wheels((52,148))
    for x,a,l,w,j in((48,-112,52,17,6),(152,-68,52,17,2),(74,-100,66,19,7),(126,-80,66,19,1),(100,-90,80,22,4)):
        t=math.radians(a); u=(math.cos(t),math.sin(t)); v=(-u[1],u[0]); V=[]; b=(x,88)
        for s,r in((0,w*.7),(l*.72,w)): V+=[(b[0]+u[0]*s+v[0]*r*math.cos(q),b[1]+u[1]*s+v[1]*r*math.cos(q),24+r*math.sin(q)) for q in[k*math.pi/3+.3 for k in range(6)]]
        V.append((b[0]+u[0]*l*1.12,b[1]+u[1]*l*1.12,24)); o=mesh(V,[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)]+[(6+i,6+(i+1)%6,12) for i in range(6)]+[tuple(range(6))],LIQ[j]); [setattr(f,'use_smooth',False) for f in o.data.polygons]
    tub('#3c2e5e','#7a68a8')
CARS=[lambda:steam('#840812','#17191d'),coal,logs,milk,boxcar,bullet,apples,circus,giraffe,lambda:coach('#b88a00','#8c0a14','#5a2c10'),plow,crane,cheese,fish,night,balloons,cake,caboose,gems,lambda:steam(gold,'#5e1a08','#8c0a14')]
# ---------- the ground: turf, and a ring of toy track round every bed ----------
def garden2(quick=1):
    rng=np.random.default_rng(4); inbed=lambda x,y,r:np.min([np.hypot(x-a,y-b) for a,b in BEDS],0)<r; up=lambda x,y:4+4*waves(x,y,1,190)
    sheet(mat('lawn2','#1a4012',.9),lambda x,y:up(x,y)-50*(np.min([np.hypot(x-a,y-b) for a,b in BEDS],0)<92),8); N=int(150000*quick); x=rng.uniform(-20,892,N); y=rng.uniform(-20,1174,N); k=~inbed(x,y,119); blades(x[k],y[k],up(x[k],y[k]),rng,15)
    soil=mottled('soil','#241107','#4a2a16',.95,5); R=random.Random(4); S=[]
    for i,(x,y) in enumerate(BEDS):
        r_=np.linspace(0,122,44); a_=np.linspace(0,2*np.pi,97)[:-1]; A,B=np.meshgrid(a_,r_); px,py=x+B*np.cos(A),y+B*np.sin(A); z=6+9*np.cos(np.clip(B/92,0,1)*np.pi/2)+(3.2*waves(px,py,7,30)+1.8*waves(px,py,8,11))*(B<88); q=np.arange(43*96); u=q//96; v=q%96; merged(np.stack([px,py,z],-1),np.stack([u*96+v,u*96+(v+1)%96,(u+1)*96+(v+1)%96,(u+1)*96+v],-1),soil)
        S+=[(x+q*math.cos(t),y+q*math.sin(t),11) for t,q in[(R.random()*6.283,R.uniform(86,118)) for _ in range(330)]]
        for _ in range(46): t=R.random()*6.283; q=math.sqrt(R.random())*78; s=R.uniform(1.6,4.6); egg(x+q*math.cos(t),y+q*math.sin(t),14+6*math.cos(q/92*1.57),s,s*.8,s*.7,R.uniform(0,180),soil,8)
        rail=gold if i==2 else steel
        for k in range(22): a=2*math.pi*k/22+i*.13; c,s=math.cos(a),math.sin(a); plate([poly([(x+r*c-w*s,y+r*s+w*c) for r,w in((86,-5.5),(119,-5.5),(119,5.5),(86,5.5))])],12,9,2,planks)
        [ring(x,y,24,r,2.9,rail) for r in(95,110)]
    pebbles(S,2.6,5.4,R)
if job=='flora2':
    for i,(full,half) in enumerate(FLORA):
        for n,f in((f'plant{i+13}',full),(f'bud{i+13}',half)):
            if want(n): one(n,f,0,0,300,260,1.3)
if job=='cars': [one(f'train{i+1}',lambda:CARS[i](),0,-13,200,160,1.3) for i in range(20) if want(f'train{i+1}')]
if job=='ground2': garden2(1 if SP>20 else .5); shoot('garden-w2',0,0,872,1154,SP)
