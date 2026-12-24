# The Crystal Garden: twelve cave plants, the ground, and the twenty stones of the gem case.
def cap3(x,y,r,h): # a glowing blue toadstool
    foot=mat('foot3','#b9b2d8',.5,Subsurface_Weight=.4,Subsurface_Scale=.1); red=mat('toad3','#04788c',.14,Coat_Weight=1.,Emission_Color=lin('#0898b0'),Emission_Strength=.35); dot_=mat('spot3','#aef4ff',.4,Emission_Color=lin('#8cf0ff'),Emission_Strength=.6)
    lathe(x,y,r*.42,[(r*.05,0),(r*.24,1),(r*.23,h*.4),(r*.31,h*.86),(r*.27,h*.97),(r*.08,h)],foot); R=[(r*.02,-r*.78)]+[(r*math.sin(t),-r*.78*math.cos(t)) for t in [math.pi/2*i/14 for i in range(1,15)]]+[(r*.97,r*.1),(r*.8,r*.16),(r*.25,r*.08)]; lathe(x,y,r*.6,R,red)
    for u,v,s in((-.5,-.1,.15),(.03,-.38,.2),(.55,-.08,.14),(-.12,-.02,.11),(.27,.02,.08),(-.32,-.5,.1)): q=math.sqrt(max(.02,1-u*u-(v/.78)**2)); egg(x+u*r,y+v*r,r*.6+q*r*.97,r*s*(.4+.6*math.sqrt(1-u*u)),r*s*.85,r*.05,0,dot_)
def p_glow(): cap3(110,150,31,48); cap3(196,158,26,38); cap3(152,112,47,82); [leaf(x,196,a,34,12,green(*ST),z=2,lift=9) for x,a in((128,-150),(176,-120),(182,-35),(96,-160),(212,-30))]
ST=('#0f5548','#238a70'); VI=('#33186e','#5a34a8')
def p_lily():
    stalk([(X,Y),(X-4,140),(X,90)],5.5,green(*G1)); rosette()
    for n,l,w,c,o,z in((6,64,27,'#7a34cc',-90,26),(6,50,22,'#a26ae0',-60,36)): [leaf(X,88,360/n*i+o,l,w,petal(c),z=z,lift=10,cup=.3) for i in range(n)]
    for i in range(6): a=i*1.047+.3; stalk([(X,88),(X+13*math.cos(a),88+13*math.sin(a))],1.4,gold,z=48,rise=8); ball(X+15*math.cos(a),88+15*math.sin(a),57,3.2,gold,16)
def p_echo():
    for g in(-1,1): stalk([(X+g*(3+80*u**1.5),Y-128*math.sin(u*2.0)) for u in [i/9 for i in range(10)]],4.2,green(*G1),z=10,rise=22,taper=.6)
    rosette(5,60)
    for g,u,s in((-1,.55,1),(1,.5,1),(-1,1,1.05),(1,.97,1.1)): x,y=X+g*(4+78*u**1.5),Y-128*math.sin(u*2.0)+4; w=20*s; h=42*s; lathe(x,y,26,[(w*.1,0),(w*.4,h*.05),(w*.62,h*.2),(w*.72,h*.45),(w*.82,h*.72),(w*1.0,h*.9),(w*1.2,h),(w*1.12,h*1.01),(w*.6,h*.9)],petal('#048a94'),a=g*4); ball(x,y+h*1.05,26,5.6*s,gold,24)
def p_lantern():
    clump(B1,('#0e4a2c','#23784a'),62,11,17); m=mat('lant','#e09a00',.1,Coat_Weight=1.,Emission_Color=lin('#ffb400'),Emission_Strength=.8)
    for x,y in((96,148),(126,98),(168,78),(198,118),(150,134),(206,166),(116,178),(172,172)): ball(x,y,56,11.5,m); egg(x,y-10,58,5,3.4,4,0,green(*G1),12)
def p_quartz():
    rosette(4,60,w=22)
    for x,y,s,c in((104,118,.86,4),(198,112,.9,7),(150,82,1.12,0)):
        stalk([(X+(x-X)*.15,Y),(X+(x-X)*.7,(Y+y)/2+16),(x,y+20)],4.6,green(*G1)); [spike(x+d*4*s,y+24*s,z,-90+d*15,56*s*(1-abs(d)*.12),9.5*s,mat(f'q{c}{d}',('#c9bce6','#b4a2dc','#d9cff0')[d%3],.08,Coat_Weight=1.,Emission_Color=lin('#a890e0'),Emission_Strength=.15),8,d) for d,z in((-2,22),(2,22),(-1,30),(1,30),(0,38))]
def p_curl(): m=petal('#8a24a8'); n=petal('#4a24a8'); curl(X,Y,92,122,26,1,n,5.5); curl(X,Y,208,116,28,-1,n,5.5); curl(X,Y,150,70,34,1,m,6.5); rosette(7,50,VI,17)
def p_ember():
    P=((104,104,25),(196,96,28),(150,64,33),(84,148,17),(214,146,19)); m=gem_('ember','#d83a04',.6)
    for x,y,r in P: stalk([(X,Y),((X+x)/2+(x-X)*.12,(Y+y)/2),(x,y)],3.6,green(*ST),z=6,rise=14)
    rosette(5,56,ST); [(ball(x,y,14+r,r*.9,m),ball(x,y,14+r,r,glass)) for x,y,r in P]
def p_jade(k=1.): J=crystals('#1a9a6c',.7); [facets(spike(X+dx*k,Y+4,12+z,a,l*k,w*k,GEM[2],14,i),J,i) for i,(dx,a,l,w,z) in enumerate(((-34,-140,74,13,0),(34,-40,74,13,0),(-22,-118,104,15,6),(22,-62,104,15,6),(-46,-160,48,10,0),(46,-20,48,10,0),(0,-90,136,19,12),(-10,-104,70,11,28),(12,-76,66,11,28)))]
def p_thistle():
    stalk([(X,Y),(X+4,150),(X,112)],5.5,green(*G1)); [leaf(X,Y+2-i*16,-90+g*(62-i*8),64-i*10,17,green(*G1),z=6+i*3,lift=12) for i in range(3) for g in(-1,1)]
    m=petal('#a8083c'); n=petal('#d82a64'); R=random.Random(3); [leaf(X+R.uniform(-9,9),96,-90+R.uniform(-66,66),R.uniform(42,62),6.5,m if i%3 else n,z=22+i*.5,lift=6) for i in range(52)]
    egg(X,108,36,25,23,20,0,green('#1a4a1c','#2f7430')); [egg(X+22*math.sin(a)*math.cos(b),108+21*math.sin(b),37+18*math.cos(a)*math.cos(b),4.4,3.2,2,-90,green('#3f7a30','#6aa848'),10,tip=20) for b in(-.6,-.1,.4,.9) for a in(-1.1,-.55,0,.55,1.1)]
def p_opal():
    stalk([(X,Y),(X,150),(X,100)],5.5,green(*G1)); rosette(5,66)
    for k,(n,r,w,cs) in enumerate(((7,37,24,('#c88ab4','#8ab4cc','#c0a8d8')),(6,26,20,('#a8ccc0','#d8b0c0','#a8a4d8')),(5,15,15,('#d8c4a8','#c0a8d8','#a8ccd0')),(3,6,10,('#dcc8d8',)*3))):
        for i in range(n): a=360/n*i+k*33; t=math.radians(a); egg(X+math.cos(t)*r*1.05,92+math.sin(t)*r*1.05,28+k*9,w*.62,w*1.08,9,a+8,petal(cs[i%3],.9),tip=38+k*5)
def p_orchid():
    stalk([(X,Y),(X+5,140),(X,90)],5.5,green(*G1)); rosette(); bloom(X,88,'#101c78',None,6,36,22,30)
    [egg(X+math.cos(t)*30,88+math.sin(t)*30,43,13,3,2,math.degrees(t),petal('#3c5ae0'),16,tip=14) for t in[math.radians(30+60*i) for i in range(6)]]; bloom(X,88,'#c03a8c',None,5,11,9,0,44); ball(X,88,52,6,petal('#ffd03a'),24)
def p_tree(k=1.):
    bark=mottled('bark3','#2c2044','#4c3a70',.6,3); stalk([(X,Y+8),(X-4,160),(X,X*0+118 if k==1 else 128)],13*k,bark,z=12,taper=.6)
    if k==1: stalk([(X,156),(122,134),(98,112)],8,bark,z=14,taper=.6); stalk([(X,150),(178,130),(204,108)],8,bark,z=14,taper=.6)
    js=(0,5,3,2,6,1,4,7)
    for b,(x,y,s,n) in enumerate(((96,116,54,7),(206,112,54,7),(X,122,92,11)) if k==1 else ((X,132,52,5),)):
        for i in range(n): t=(i+.5)/n-.5; q=1-abs(t)*.7; c=js[(i*8//n+b*0)%8]; facets(spike(x+t*s*.35,y,22+8*b*(b>1)+4*(i%2),-90+t*(150 if b<2 else 160),s*(.6+.5*q),s*.115+3,GEM[c],16,i+b),crystals(HUES[c],.9),i)
for_=lambda c:(lambda:bud(c)())
def b_bush(): clump([(X+(x-X)*.62,Y+(y-Y)*.62,r*.62) for x,y,r in B1],('#0e4a2c','#23784a'),110,8,13)
FLORA3=[(p_glow,lambda:(cap3(128,166,20,26),cap3(172,158,25,34))),(p_lily,bud('#7a34cc')),(p_echo,bud('#048a94')),(p_lantern,b_bush),(p_quartz,bud('#c4b8e0')),(p_curl,lambda:(curl(X,Y,150,126,23,1,petal('#8a24a8'),5.5),rosette(5,44,VI,16))),(p_ember,bud('#d83a04')),(p_jade,lambda:p_jade(.52)),(p_thistle,bud('#a8083c')),(p_opal,bud('#c88ab4')),(p_orchid,bud('#101c78')),(p_tree,lambda:p_tree(.55))]
# ---------- the gem case: 160 by 160 ----------
Q=80,84
def star_(n,R,r,a=-90): return [(Q[0]+(R if i%2==0 else r)*math.cos(math.radians(a+180/n*i)),Q[1]+(R if i%2==0 else r)*math.sin(math.radians(a+180/n*i))) for i in range(2*n)]
def heart(): return [(Q[0]+3.5*16*math.sin(t)**3,Q[1]-4-3.5*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))) for t in[2*math.pi*i/20 for i in range(20)]]
def drop_(): return [(Q[0]+44*math.sin(t)*math.sin(t/2)**1.4,Q[1]-2-60*math.cos(t)*1.) for t in[2*math.pi*(i)/18 for i in range(18)]]
def oval(a,b,n=16): return [(Q[0]+a*math.cos(t),Q[1]+b*math.sin(t)) for t in[2*math.pi*i/n for i in range(n)]]
def step_(w,h,k,ms): # a step cut: one inside the other
    for i,(s,z) in enumerate(((1,8),(.8,16),(.58,24))): a,b,c=w*s,h*s,k*s; P=[(a,b-c),(a-c,b),(-a+c,b),(-a,b-c),(-a,-b+c),(-a+c,-b),(a-c,-b),(a,-b+c)]; P=[(Q[0]+x,Q[1]+y) for x,y in P]; facets(cut(P,GEM[0],.86,z,10,.94),ms[1:],i)
def geode():
    rocky(plate([rr(80,84,146,122,58)],0,40,16,rock),6,4,30); plate([[(((80+dx*52),-(84+dy*41)),)*3 for dx,dy in[(math.cos(t),math.sin(t)) for t in[2*math.pi*i/40 for i in range(40)]]]],20,22,2,mat('rind','#b0a6cc',.4)); plate([[(((80+dx*46),-(84+dy*35)),)*3 for dx,dy in[(math.cos(t),math.sin(t)) for t in[2*math.pi*i/40 for i in range(40)]]]],22,21.5,.4,mat('pit4','#1c0838',.5)); R=random.Random(4)
    for i in range(46): t=R.random()*6.283; u=math.sqrt(R.random()); facets(spike(80+44*u*math.cos(t),84+33*u*math.sin(t),40,math.degrees(t)+180,R.uniform(14,24),4.6,GEM[4],48,i),crystals('#7a28d0',.6),i)
def shards(L): [facets(spike(x,y,z,a,l,w,GEM[c] if isinstance(c,int) else GEM[0],10,i),crystals(HUES[c] if isinstance(c,int) else c,.6),i) for i,(x,y,z,a,l,w,c) in enumerate(L)]
def amber(): egg(80,84,30,58,44,26,-14,gem_('amber','#d87a04',.3),64); egg(82,84,64,18,7,6,-34,mat('bug','#3a1604',.4)); [stalk([(82+math.cos(a)*6,84+math.sin(a)*5),(82+math.cos(a)*17,84+math.sin(a)*13)],1.5,mat('bug2','#3a1604',.4),z=66,rise=-6) for a in(.4,1.3,2.2,3.6,4.5,5.4)]
def opalgem(): # patches of every colour under one smooth polish
    was=set(bpy.data.objects); egg(80,84,30,58,48,28,0,CLEAR,96); o=(set(bpy.data.objects)-was).pop(); bpy.context.view_layer.update(); me=o.data; me.materials.clear(); [me.materials.append(mat(f'op{k}',c,.1,Coat_Weight=1.,Coat_Roughness=.03,Emission_Color=lin(c),Emission_Strength=.12)) for k,c in enumerate(('#c0408c','#2f9ab0','#c8b8d8','#3a62c8','#38a878','#b8a8d8','#d88a3a','#8a4ac0'))]
    for f in me.polygons: q=(o.matrix_world@f.center)*3.4; _,pt=noise.voronoi(q+noise.noise_vector(q*1.3)*.5); f.material_index=int(abs(math.sin(pt[0].dot(Vector((12.9,78.2,37.7))))*43758.5))%8
def eye():
    m=gem_('eye','#d88a04',.35); egg(80,84,28,52,52,30,0,m,64); [stalk([(80+math.cos(a)*14,84+math.sin(a)*14),(80+math.cos(a)*41,84+math.sin(a)*41)],1.4,mat('ray','#8a3c02',.3,Coat_Weight=1.),z=54,rise=-10) for a in[k*math.pi/16+.1 for k in range(32)]]; leaf(80,48,90,72,22,mat('slit','#0a0508',.1,Coat_Weight=1.),z=54,lift=6,cup=.05)
def melon(): cut(ngon(*Q,58,6,0),gem_('mel1','#067a48'),.86,12,14,.94); cut(ngon(*Q,48,6,0),gem_('mel2','#d4e4d0',.15),.88,22,10,.95); facets(cut(ngon(*Q,42,6,0),GEM[7],.6,28,18),crystals('#e0386c',.6)[1:],2)
def crown(): rocky(plate([rr(80,128,112,26,9)],6,30,8,gold),2.5,3,20); shards(((44,118,24,-126,46,10,6),(116,118,24,-54,46,10,3),(58,120,28,-106,72,12,1),(102,120,28,-74,68,12,7),(80,122,34,-90,98,15,4)))
def grand():
    A=(84,24); B=(32,124); Z=(136,124); lighter=[mat(f'pr{k}',c,.04,Coat_Weight=1.,Emission_Color=lin('#c0c8f0'),Emission_Strength=.12) for k,c in enumerate(('#7c86a8','#a8b2d0','#c4cce4'))]
    G=(84,92); V=[(*p,4) for p in(A,B,Z)]+[(G[0]+(p[0]-G[0])*.42,G[1]+(p[1]-G[1])*.42,40) for p in(A,B,Z)]; o=mesh(V,[(0,1,4,3),(1,2,5,4),(2,0,3,5),(3,4,5)],lighter[0]); flat_(o); [o.data.materials.append(m) for m in lighter[1:]]; [setattr(f,'material_index',(2,0,1,2)[i]) for i,f in enumerate(o.data.polygons)]
    tube([(4,106),(56,88)],3.6,22,mat('beam3','#fff6e0',.3,Emission_Color=lin('#fff2d0'),Emission_Strength=1.2)); [tube([(112,84+i*2.4),(156,76+i*9.6)],4.4,18,HOT[c]) for i,c in enumerate((0,5,3,2,1,4))]
rb=lambda c,k=.6:crystals(c,k)[1:]
GEMS=[lambda:facets(cut(heart(),GEM[7],.5,10,32,.8),rb('#e04a84'),1),lambda:facets(cut(drop_(),GEM[6],.5,10,32,.8,(80,98)),rb('#06a0b8'),2),lambda:facets(cut(ngon(*Q,56,14),GEM[3],.52,10,32),rb('#e0b400'),3),lambda:step_(46,56,16,crystals('#0a9a50',.6)),geode,lambda:facets(cut([(80,22),(128,70),(80,146),(32,70)],GEM[1],.45,10,34,.86,(80,76)),rb('#1262e0'),5),lambda:facets(cut(star_(5,62,31),GEM[5],.42,10,36,.8),rb('#e05a04'),6),
 lambda:shards(((62,140,18,-104,104,17,7),(100,142,18,-68,112,18,6))),lambda:ball(80,84,46,48,mat('pearl','#c9c2cc',.16,Coat_Weight=1.,Subsurface_Weight=.5,Subsurface_Scale=.2),64),lambda:facets(cut(oval(44,60),GEM[4],.5,10,34),rb('#7a28d0'),7),lambda:shards(((46,138,14,-122,72,14,2),(114,138,14,-56,76,14,'#7ab00a'),(80,142,20,-90,124,18,'#0a8a3c'))),
 lambda:step_(52,52,6,crystals('#d01030',.6)),lambda:facets(cut(ngon(*Q,58,6,30),CLEAR,.5,10,34),[mat(f'fr{k}',c,.05,Coat_Weight=1.,Emission_Color=lin('#b0d0f0'),Emission_Strength=.12) for k,c in enumerate(('#6a8aa4','#94b4cc','#b8d0e0','#d0e0ea'))],8),amber,opalgem,lambda:facets(cut([(80+34*math.sin(t)*abs(math.sin(t))**.35,84-62*math.cos(t)) for t in[2*math.pi*i/16 for i in range(16)]],GEM[1],.48,10,34),rb('#2438c0'),9),melon,eye,crown,grand]
def garden3():
    G=cavefloor(-20,-30,892,1184,6 if SP>20 else 10,8.3,None,13); near=np.min([np.hypot(G[0]-a,G[1]-b) for a,b in BEDS],0); lay(G[0],G[1],G[2]*np.clip((near-90)/40,0,1)+8-50*(near<90),slate); soil=mottled('soil3','#1d1016','#3a2430',.95,5); R=random.Random(4); rng=np.random.default_rng(4)
    N=52000; x=rng.uniform(-20,892,N); y=rng.uniform(-20,1174,N); q=np.sin(x*.021+1)+np.sin(y*.017)+np.sin((x+y)*.013+2)+np.sin((x-y)*.029); d=np.min([np.hypot(x-a,y-b) for a,b in BEDS],0); k=(d>124)&(q>.35); ms=[mat(f'moss{g}',c,.6) for g,c in enumerate(('#0a3a36','#0e5048','#166a5a','#22846a'))]; blades(x[k],y[k],np.full(k.sum(),13.),rng,10,ms)
    for i,(x,y) in enumerate(BEDS):
        r_=np.linspace(0,96,40); a_=np.linspace(0,2*np.pi,97)[:-1]; A,B=np.meshgrid(a_,r_); px,py=x+B*np.cos(A),y+B*np.sin(A); z=8+9*np.cos(np.clip(B/96,0,1)*np.pi/2)+3.2*waves(px,py,7,30)+1.8*waves(px,py,8,11); q=np.arange(39*96); u=q//96; v=q%96; merged(np.stack([px,py,z],-1),np.stack([u*96+v,u*96+(v+1)%96,(u+1)*96+(v+1)%96,(u+1)*96+v],-1),soil)
        for _ in range(46): t=R.random()*6.283; q=math.sqrt(R.random())*80; s=R.uniform(1.6,4.6); egg(x+q*math.cos(t),y+q*math.sin(t),15+6*math.cos(q/92*1.57),s,s*.8,s*.7,R.uniform(0,180),soil,8)
        for k in range(20): # a ring of upright crystals
            a=2*math.pi*k/20+i*.2; c=(4,6,7,1)[(k+i)%4]; P=ngon(x+103*math.cos(a),y+103*math.sin(a),R.uniform(11,16),6,R.uniform(0,60)); (cut(P,gold,.4,18,16,.8) if i==2 else facets(cut(P,GEM[c],.4,18,18,.8),crystals(HUES[c],.7),k))
    for x,y in((20,60),(850,330),(18,600),(852,880),(300,1120),(590,60)): cluster(x,y,16,40,(4,6,7),-90,5,int(x+y),120,34)
if job=='flora3':
    for i,(full,half) in enumerate(FLORA3):
        for n,f in((f'plant{i+25}',full),(f'bud{i+25}',half)):
            if want(n): one(n,f,0,0,300,260,1.3)
if job=='gems': [one(f'gem{i+1}',lambda:GEMS[i](),0,-6,160,160,1.3) for i in range(20) if want(f'gem{i+1}')]
if job=='ground3': garden3(); shoot('garden-w3',0,0,872,1154,SP)
