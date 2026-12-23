"""Draws what worlds 4 to 10 have of their own: special squares, things to collect and garden plants.
Run from the project root: W=4 python3 tools/render_worlds.py [base special things greens]   (W is the world)
"base" is the common set (boards, buttons, plaques ...) of render_game_art.py in this world's materials."""
from render_game_art import *
import render_game_art as A
A.OUT=OUT=Path(__file__).resolve().parent.parent/'pieces'   # tools/pack_art.py puts them in the game
w=int(WN); WHITE=np.ones(3,np.float32)
def base_set():
    for k in ('buttons','plaques','panels','board5','board6','board7','board8','board9','board10','dots','nodes','home'): P[k]()
    gifts=P['gifts']; gifts(); P['shopbits']()
    for f in ('btn-next','btn-prev','home-sign','home-map','gift-water','gift-seeds','gift-coins','gift-chest','gift-hint','btn-play'): (OUT/f'{f}-{w}.webp').unlink(missing_ok=True)
def ringed(p,x,y,r,c,wd=8,spec=.9): d=np.hypot(p.xx-x,p.yy-y); m=np.clip((wd-np.abs(d-r))*K+.5,0,1); p.shadow(m,4,7,5,.5); p.over(p.light(p.solid(c),np.sqrt(np.clip(1-((d-r)/wd)**2,0,1))*wd,spec,32),m)
def line(p,pts,wd): return p.drawn(lambda d,k:(d.line([(a*k,b*k) for a,b in pts],fill=255,width=round(wd*k),joint='curve'),[d.ellipse([(a-wd/2)*k,(b-wd/2)*k,(a+wd/2)*k,(b+wd/2)*k],fill=255) for a,b in pts]))
def blend(p,m,c,k=1): p.over(hexc(c),np.clip(m,0,1)*k)
def rot(x,y,q):          # q quarter turns clockwise round (100,100)
    x-=100; y-=100
    for _ in range(q): x,y=-y,x
    return 100+x,100+y
def special():
    if w==4:             # a polished patch of ice with snow swept to its edges
        p=Piece(200,200,'ice'); m=p.rrect(20,20,160,160,30); p.over(p.light(np.clip(mix('#b8ecff','#ffffff',p.noise(9)),0,1),p.bevel(m,13)*1.3+p.noise(9)*7,.3,20,.55),m); q=p.rrect(34,34,132,132,22); p.shade(q,.25)
        p.over(np.clip(p.light(mix('#4fc3f2','#a9ecff',np.clip((p.xx+p.yy)/340+.2*p.noise(60),0,1)),p.noise(90)*4,.9,60,.62),0,1),q)
        for a,wd,k in ((-34,15,.6),(-8,6,.5),(36,22,.42)): p.over(WHITE,cv2.GaussianBlur(line(p,[(20+a,180),(180+a,20)],wd),(0,0),1.5)*q*k)
        gleam(p,62,62,15); p.save('ice')
    if w==5:             # pairs of portals: a steel ring round a glowing whirl
        for i,(c,c2) in enumerate((('#1fd6ff','#d6fbff'),('#ff3fc0','#ffd9f4'),('#ffb81f','#fff3c4'))):
            p=Piece(200,200,f'portal'); d=np.hypot(p.xx-100,p.yy-100); a=np.arctan2(p.yy-100,p.xx-100); m=p.disc(100,100,66); glow(p,m,c,12,.8); p.over(hexc('#060818'),m)
            s=(np.sin(a*3+d*.16)*.5+.5)**2.2; p.over(p.solid(c)*(.35+.9*s)[...,None],np.clip(m*(.25+.75*s),0,1)); p.over(hexc(c2),np.clip(s*1.6-.75,0,1)*m*.9); p.over(WHITE,np.exp(-(d/17)**2)*.95)
            ringed(p,100,100,67,'#aab6d8',9); ringed(p,100,100,58,c,2.6,.5)
            for k in range(6): t=k*np.pi/3+.26; ball(p,100+67*np.cos(t),100+67*np.sin(t),5,c2)
            p.save(f'portal{i+1}')
    if w==6:             # lantern and gate, in two lights: gold and blue
        for i,(c,c2) in enumerate((('#ffb52e','#fff3b0'),('#35b8ff','#dff6ff'))):
            for on in (0,1):
                p=Piece(200,200,'lamp'); m=np.maximum(ell(p,100,102,0,36,40),0)
                if on: glow(p,m,c,17,1.5)
                part(p,m,c if on else '#77705c',28,.6,30,.8); on or p.over(hexc(c),ell(p,100,106,0,17,20)*.4)
                if on: p.over(hexc(c2),np.exp(-(((p.xx-100)/20)**2+((p.yy-105)/24)**2)))
                for t in (-.6,0,.6): p.shade(np.clip(1.6-np.abs(p.xx-100-t*36*np.sqrt(np.clip(1-((p.yy-102)/40)**2,0,1))),0,1)*m,.5)
                part(p,p.rrect(74,57,52,13,5),'#4a3a2c',5,.6); part(p,p.rrect(78,135,44,12,5),'#4a3a2c',5,.6); ringed(p,100,49,9,'#6a563e',3); p.save(f'lamp{i+1}-'+('on' if on else 'off'))
                p=Piece(200,200,'gate')
                if not on: 
                    for x in (66,89,111,134): part(p,p.rrect(x-4.5,46,9,108,4),'#4d5058',4,.9,30)
                    for y in (74,126): part(p,p.rrect(44,y-5,112,10,4),'#5b5f68',4,.9,30)
                    part(p,p.disc(100,100,20),'#5b5f68',14,.8); ball(p,100,100,12,c)
                for k in range(12):
                    t=k*np.pi/6+.26; part(p,ell(p,100+72*np.cos(t),100+72*np.sin(t),np.degrees(t)+90,19,12),('#9a9688','#827f72')[k%2],11,.12,14,1.4,.5,6)
                for t in (-np.pi/2,0,np.pi/2,np.pi): on and glow(p,p.disc(100+72*np.cos(t),100+72*np.sin(t),9),c,7,1.2); ball(p,100+72*np.cos(t),100+72*np.sin(t),8.5,c)
                p.save(f'gate{i+1}-'+('open' if on else 'shut'))
    if w==7:             # a stitched felt star; it shines once a line has picked it up
        for on in (0,1):
            p=Piece(200,200,'stop'); m=star(p,100,103,57 if on else 53); m=np.clip((cv2.GaussianBlur(m,(0,0),4*K)-.5)*6+.5,0,1)
            if on: glow(p,m,'#fff0a0',13,1.3)
            f=p.noise(3,oct=2); p.shadow(m,7,10,6,.6); p.over(hexc('#9a5a08'),np.clip(p.shift(m,0,5),0,1)); p.over(p.light(mix('#ffb010' if on else '#d9b060','#ffe45a' if on else '#fff0c4',np.clip(f*1.3-.1,0,1)),p.puff(m)*1.3+f*4,.12,9,.5),m)
            e=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5)/K; a=np.arctan2(p.yy-103,p.xx-100); st=np.clip(1.8-np.abs(e-7),0,1)*(np.sin(a*36)>-.25); p.over(hexc('#fff8e0' if on else '#8a5a20'),cv2.GaussianBlur(st.astype(np.float32),(0,0),.8)*m)
            p.save('stop-on' if on else 'stop')
    if w==8:             # a boulder, the pit it belongs in, and the pit once it is filled
        def rock(p,r,k=1):
            t=np.linspace(0,2*np.pi,11,endpoint=False); m=p.drawn(lambda d,q:d.polygon([((100+r*(1+.09*np.sin(5*a+1))*np.cos(a))*q,(100+r*(1+.07*np.cos(3*a))*np.sin(a))*q) for a in t],fill=255)); m=np.clip((cv2.GaussianBlur(m,(0,0),5*K)-.5)*8+.5,0,1)
            n=p.noise(40,oct=6); e=p.voro(90); cr=np.clip(1-e/5,0,1); alb=mix('#4a3e3a','#a8968c',np.clip((n-.3)*2,0,1))*k; return m,n,cr,alb
        p=Piece(200,200,'boulder'); m,n,cr,alb=rock(p,64); p.shadow(m,14,22,9,.7); p.over(p.light(alb*(1-.5*cr)[...,None],p.puff(m)*1.25+n*17-cr*4,.25,16),m); glow(p,cr*m*np.clip(p.noise(50)*3-1.2,0,1),'#ff6a1a',3,1.1); p.save('boulder')
        p=Piece(200,200,'pit'); m=p.disc(100,100,65); d=np.hypot(p.xx-100,p.yy-100); p.over(hexc('#0a0403'),m); p.over(mix('#ff3a06','#ffc23a',p.noise(24)),m*np.exp(-((p.xx-106)**2+(p.yy-116)**2)/900)*.95); p.shade(np.clip(m-cv2.GaussianBlur(p.shift(m,10,15),(0,0),8*K),0,1)*m,.9)
        for k in range(13): t=k*2*np.pi/13; part(p,ell(p,100+70*np.cos(t),100+70*np.sin(t),np.degrees(t)+90,17,10),('#6a5f59','#54494a')[k%2],9,.2,14,1.4,.5,6)
        p.save('pit')
        p=Piece(200,200,'plug'); m,n,cr,alb=rock(p,63,.8); m=p.disc(100,100,66); p.over(p.light(alb*(1-.5*cr)[...,None],n*15-cr*4,.15,16),m); p.shade(np.clip(m-cv2.GaussianBlur(p.shift(m,6,9),(0,0),5*K),0,1)*m,.7)
        for k in range(13): t=k*2*np.pi/13; part(p,ell(p,100+70*np.cos(t),100+70*np.sin(t),np.degrees(t)+90,17,10),('#6a5f59','#54494a')[k%2],9,.2,14,1.4,.5,6)
        p.save('plug')
    if w==9:             # running water: a stream bed under the line, and a foam arrow over it
        for q,n in enumerate(('right','down','left','up')):
            p=Piece(200,200,'stream'); m=p.rrect(16,42,168,116,8) if q%2==0 else p.rrect(42,16,116,168,8); X_,Y_=(p.xx,p.yy) if q%2==0 else (p.yy,p.xx); v=np.sin(Y_*.26+p.noise(60)*7+np.sin(X_*.05)*1.1)*.5+.5
            p.over(p.light(mix('#0c8fd6','#7ff2ff',np.clip(v**2*.9+p.noise(20)*.25,0,1)),v*7+p.noise(12)*3,.9,40,.55),m); e=np.clip(1-np.abs(np.abs(Y_-100)-57+3*np.sin(X_*.12))/5,0,1); p.over(WHITE,e*.85*(np.abs(X_-100)<84)); p.save(f'stream-{n}')
            p=Piece(200,200,'foam')
            for o,k in ((-24,.9),(14,1)): 
                c=[rot(100+o+a,100+b,q) for a,b in ((-14,-32),(14,0),(-14,32))]; m=line(p,c,15); p.shadow(m,4,6,4,.55); p.over(hexc('#0a5a86'),np.clip(p.shift(m,0,4),0,1)); p.over(p.light(p.solid('#e8fdff'),p.puff(m)*1.2,.6,30,.6),m*k)
            p.save(f'foam-{n}')
    if w==10:            # a toothed wheel with a track cut in it: a bend (first from right to down, then a quarter turn on each time) or a straight
        for kind,N in (('bend',4),('straight',2)):
            for q in range(N):
                p=Piece(200,200,'wheel'); a=np.arctan2(p.yy-100,p.xx-100); d=np.hypot(p.xx-100,p.yy-100); R=74+5*np.tanh(np.sin(a*16)*4); m=np.clip((R-d)*K+.5,0,1); p.shadow(m,6,9,5,.6); p.over(hexc('#5a3a0c'),np.clip(p.shift(m,0,5),0,1))
                alb,th,sp,pw=p.material('brass','#b07a22','#ffdf8a'); p.over(p.light(alb,p.bevel(m,8)*1.2+th*.6,.85,28),m); p.shade(np.clip(2-np.abs(d-62),0,1),.45)
                t=np.linspace(0,np.pi/2,16); pts=[(184,100)]+[(100+42-42*np.sin(u),100+42-42*np.cos(u)) for u in t]+[(100,184)] if kind=='bend' else [(16,100),(184,100)]; g=line(p,[rot(x,y,q) for x,y in pts],64)*np.clip((R+3-d)*K+.5,0,1)
                p.over(p.light(p.solid('#3a3f4a'),-p.bevel(g,14)*1.1,.5,22,.5),g); p.shade(np.clip(g-cv2.GaussianBlur(p.shift(g,5,8),(0,0),5*K),0,1)*g,.8)
                for u in range(8):
                    x,y=100+53*np.cos(u*np.pi/4+.39),100+53*np.sin(u*np.pi/4+.39)
                    if g[int(y*K),int(x*K)]<.1: ball(p,x,y,5,'#8a5a1a')
                p.save(f'wheel-{kind}{q}')
# ---------- twenty things to collect in each world, on 160x160 ----------
def flake(p,i):
    r=np.random.default_rng(40+i); c=('#bfe9ff','#e6f8ff','#9fd4ff','#d6ccff','#b8fff0')[i%5]; arms=[]; L=58; B=sorted(r.uniform(14,54,r.integers(2,5))); B=[b for k,b in enumerate(B) if k==0 or b-B[k-1]>9]; tip=r.integers(3); wd=r.uniform(5,7.5)
    br=[(b,(12+r.uniform(0,14))*(1.25-b/70),r.uniform(48,66)) for b in B]; core=r.integers(3)
    glow(p,p.disc(80,80,46),c,14,.35); m=np.zeros_like(p.a)
    for k in range(6):
        t=k*np.pi/3+np.pi/6; U=lambda a,b:(80+a*np.cos(t)-b*np.sin(t),80+a*np.sin(t)+b*np.cos(t)); m=np.maximum(m,line(p,[(80,80),U(L,0)],wd))
        for b,l,g in br:
            for s in (-1,1): m=np.maximum(m,line(p,[U(b,0),U(b+l*np.cos(np.radians(g)),s*l*np.sin(np.radians(g)))],wd*.8))
        x,y=U(L,0); m=np.maximum(m,p.disc(x,y,(4,8,0)[tip])); 
        if tip==2: m=np.maximum(m,p.drawn(lambda d,q:d.polygon([(a*q,b*q) for a,b in (U(L+9,0),U(L-2,7),U(L-10,0),U(L-2,-7))],fill=255)))
    m=np.maximum(m,p.drawn(lambda d,q:d.polygon([(a*q,b*q) for a,b in ngon(80,80,(20,14,26)[core],(20,14,26)[core],6,(0,np.pi/6,0)[core])],fill=255))); p.shadow(m,5,8,5,.6); p.over(hexc('#3a78a8'),np.clip(p.shift(m,0,4),0,1)); p.over(p.light(p.solid(c)*(.85+.3*p.noise(14)[...,None]),p.puff(m)*1.5,.95,34,.55),m)
    ball(p,80,80,8,('#5fc8ff','#ffffff','#ff8fc8','#ffd76a','#8f8cff')[(i*2)%5])
def planet(p,i):
    T=[('#d9482a','#ffb27a','band',0),('#2f6fe8','#5fd07a','land',0),('#c9b28a','#f4e6c4','band',1),('#7a7f8e','#c8ccd8','crater',0),('#ff5a1a','#ffd23c','crack',0),('#8a3fe0','#ff9ae8','swirl',0),('#0f9a8a','#a8ffe0','band',0),('#e8a02a','#fff0b0','swirl',1),('#ff7ab8','#ffe0ee','spot',0),('#2a2f6a','#6a8aff','swirl',0),
       ('#b8e8ff','#ffffff','crack',1),('#4fae3a','#d8f06a','crater',0),('#a05a2a','#e8b47a','swirl',0),('#1fb8e8','#e0fbff','band',2),('#e02a5a','#ff9ab0','spot',1),('#5a2a8a','#c08aff','crater',0),('#f4d03a','#ff7a2a','band',0),('#12203a','#28e0d0','crack',0),('#e8e0ff','#a88aff','land',2),('#ffb81f','#fff6c8','spot',2)][i]
    a,b,k,ring=T; r=50 if not ring else 41; d=np.hypot(p.xx-80,p.yy-80); m=p.disc(80,80,r); n=p.noise(34); ang=np.arctan2(p.yy-80,p.xx-80)
    if k=='band': t=np.sin((p.yy+.25*p.xx+n*22)*.24)*.5+.5
    elif k=='land': t=np.clip((p.noise(36,oct=5)-.5)*14+.5,0,1)
    elif k=='swirl': t=np.sin(ang*2+d*.16+n*5)*.5+.5
    elif k=='crack': t=np.clip(1-p.voro(420)/4.5,0,1)
    else: t=n*.35
    h=np.sqrt(np.clip(r*r-d*d,0,None))
    if k in('crater','spot'):
        for x,y,q in ((62,62,12),(98,70,8),(78,100,14),(106,98,7),(56,92,7),(86,48,6)): e=np.hypot(p.xx-x,p.yy-y); t=np.maximum(t,np.clip(q-e,0,1)*(.95 if k=='spot' else 0)); h=h-(k=='crater')*np.exp(-(e/q)**4)*q*.5+(k=='crater')*np.exp(-((e-q)/3)**2)*3
    if ring: X1=(p.xx-80)*np.cos(-.4)+(p.yy-80)*np.sin(-.4); Y1=(-(p.xx-80)*np.sin(-.4)+(p.yy-80)*np.cos(-.4))/.32; e=np.hypot(X1,Y1); q=np.clip((13-np.abs(e-61))*K*.5+.5,0,1); front=Y1>0; rc=p.light(mix(b,a,np.sin(e*.9)*.5+.5) if ring<2 else mix('#ffe08a','#ff8ad0',np.sin(e*.9)*.5+.5),np.zeros_like(p.a),.2,20,.75); p.over(rc,q*(1-front))
    glow(p,m,b,9,.45); p.over(np.clip(p.light(mix(a,b,t),h,.6,40,.3),0,1),m); shine(p,80,80,r)
    if ring: p.shade(q*front*m,.0); p.over(rc,q*front)
    elif i%3==0: ball(p,132,38,9,b)
def lamp(p,i):
    c=('#ff4a3a','#ffb52e','#3ac86a','#35b8ff','#c65cff','#ff7ac0','#ffe45a','#ff7a1a','#5af0d8','#f4f0e0')[i%10]; f=[lambda t:46*np.sin(np.pi*(.12+.76*t))**.7,lambda t:33+0*t,lambda t:np.interp(t,[0,.5,1],[20,48,20]),lambda t:24+24*t,lambda t:48-22*t,lambda t:36+9*np.cos(t*4*np.pi),lambda t:46*np.sin(np.pi*(.08+.84*t**.6))**.8,lambda t:46*np.sin(np.pi*(.1+.84*t**1.6))**.8,lambda t:np.interp(t,[0,.2,.8,1],[26,44,44,26]),lambda t:26+20*np.abs(np.cos(t*np.pi*1.5))][(i*7+i//10*4)%10]
    top,bot=(42,126) if i%3 else (50,120); t=np.clip((p.yy-top)/(bot-top),0,1); H=f(t); m=np.clip((H-np.abs(p.xx-80))*K+.5,0,1)*np.clip((p.yy-top)*K,0,1)*np.clip((bot-p.yy)*K,0,1); glow(p,m,c,12,.9); part(p,m,c,30,.55,30,.75); p.over(hexc('#fff6c0'),np.exp(-(((p.xx-80)/19)**2+((p.yy-90)/25)**2))*.8*m)
    X1=(p.xx-80)/np.maximum(H,1); pat=(i//2+i//10)%5; dark='#5a1a10' if i%2 else '#4a3a2c'
    z=[np.maximum.reduce([np.clip(1.7-np.abs(X1-u)*H,0,1) for u in (-.66,-.24,.24,.66)]),np.maximum.reduce([np.clip(1.7-np.abs(p.yy-(top+(bot-top)*u)),0,1) for u in (.25,.5,.75)]),np.clip(1.4-np.abs(((p.xx+p.yy)%22)-11),0,1)+np.clip(1.4-np.abs(((p.xx-p.yy)%22)-11),0,1),star(p,80,86,17),np.clip(1.8-np.abs(p.yy-86-7*np.sin(p.xx*.2)),0,1)+np.clip(1.8-np.abs(p.yy-68-7*np.sin(p.xx*.2)),0,1)+np.clip(1.8-np.abs(p.yy-104-7*np.sin(p.xx*.2)),0,1)][pat]
    blend(p,np.clip(z,0,1)*m,dark if pat!=3 else '#fff3b0',.7); w0,w1=float(f(np.float32(0.)))+4,float(f(np.float32(1.)))+3
    part(p,p.rrect(80-w0,top-9,2*w0,13,5),'#6a4a22',5,.7); part(p,p.rrect(80-w1,bot-4,2*w1,11,5),'#6a4a22',5,.7); ringed(p,80,top-17,8,'#c9963c',2.6); stem(p,[(80,bot+8),(80,bot+22)],7,c)
def balloon(p,i):
    c=(('#e3173e','#fff3da'),('#1673f0','#ffd23c'),('#0ea653','#fff3da'),('#ffb000','#e3173e'),('#9a35dd','#ff9ae0'),('#ff5f0d','#fff3da'),('#12c4d4','#ffffff'),('#ff4fae','#ffe07a'),('#f4f0e4','#d8262e'),('#2a3a8a','#ffd23c'))[i%10]; k=(i*3)%7
    y=np.clip((p.yy-8)/100,0,1); H=50*np.sin(np.pi*np.clip(.02+y*.9,0,1))**.62*(1-.12*y); m=np.clip((H-np.abs(p.xx-80))*K+.5,0,1)*(p.yy<104)*(p.yy>8)
    if i in(7,14): m=p.drawn(lambda d,q:d.polygon([(a*q,b*q) for a,b in heart(80,58,3.1)],fill=255))
    if i in(4,17): m=np.clip((cv2.GaussianBlur(star(p,80,60,56),(0,0),4*K)-.5)*6+.5,0,1)
    m=np.clip((cv2.GaussianBlur(m.astype(np.float32),(0,0),1.5)-.5)*3+.5,0,1); X1=np.arcsin(np.clip((p.xx-80)/np.maximum(H,1),-1,1)); f=p.noise(3,oct=2)
    t=[np.sin(X1*6)>0,np.sin(p.yy*.2)>0,np.sin(p.yy*.22+np.abs(X1)*4)>0,(np.sin(X1*6)>0)^(np.sin(p.yy*.19)>0),(np.sin(X1*7)*np.sin(p.yy*.24))>.42,np.abs(p.yy-56-9*np.abs(((X1*3)%2)-1))<7,np.hypot(p.xx-80,p.yy-54)<20][k].astype(np.float32); t=cv2.GaussianBlur(t,(0,0),.8)
    for s in (-1,1): stem(p,[(80+s*17,102),(80+s*11,126)],3,'#8a6a3a')
    p.shadow(m,7,11,6,.55); p.over(np.clip(p.light(mix(c[0],c[1],t)*(.86+.3*f)[...,None],p.puff(m)*1.05+f*2.6+np.abs(np.sin(X1*6))*1.5,.18,10,.5),0,1),m); part(p,p.rrect(65,122,30,25,7),'#b8803e',8,.15,12,1.2,.5,4); [p.shade(p.rrect(65,yy_,30,2,1),.4) for yy_ in (130,137)]; part(p,p.rrect(62,119,36,8,4),'#d8a45a',4,.3)
def shield(p,i):
    M=('#8f99a8','#c98a3c','#e6b93c','#5a5f6a','#b8562a')[i%5]; F=(('#b8202c','#e8c04a'),('#1f4fa8','#e4ecf4'),('#1f7a42','#f0d060'),('#3a2f3a','#ff7a2a'),('#6a2a8a','#ffd23c'),('#d8d8e0','#c02a30'),('#ff8a1f','#3a1a10'))[i%7]
    S=[[(24,26),(136,26),(134,82),(112,120),(80,146),(48,120),(26,82)],ngon(80,82,60,60,30),[(80,14),(132,42),(120,104),(80,150),(40,104),(28,42)],ngon(80,82,63,63,6,np.pi/6),[(28,28),(52,20),(80,30),(108,20),(132,28),(128,92),(80,146),(32,92)],ngon(80,82,62,62,8,np.pi/8)][(i*5+i//6)%6]
    pol=lambda k:poly(p,[(80+(x-80)*k,83+(y-83)*k) for x,y in S],5); m=pol(1); q=pol(.8); p.shadow(m,7,11,6,.6); p.over(hexc(M)*.3,np.clip(p.shift(m,0,6),0,1)); p.over(p.light(p.solid(M)*(.8+.4*p.noise(200,3)[...,None]),p.bevel(m,11)*1.3,.9,28),m)
    t=[p.xx>80,(p.xx>80)^(p.yy>80),np.abs(p.yy-66-np.abs(p.xx-80)*.6)<13,np.abs((p.xx-80)+(p.yy-82))<20,(np.abs(p.xx-80)<11)|(np.abs(p.yy-72)<11),np.sin(p.xx*.24)>0,0*p.xx>1][i%7].astype(np.float32); p.over(np.clip(p.light(mix(F[0],F[1],cv2.GaussianBlur(t,(0,0),.8)*.75),p.puff(q)*.45+p.noise(200,3)*1.5,.6,30,.5),0,1),q); p.shade(np.clip(q-cv2.GaussianBlur(p.shift(q,4,6),(0,0),4*K),0,1)*q,.6)
    E=i%10; g='#ffd65a' if i%2 else '#eef2f8'
    e=[lambda:star(p,80,82,27),lambda:line(p,[(80,52),(80,112)],9)+line(p,[(62,94),(98,94)],8),lambda:np.maximum(p.disc(80,92,18),poly(p,[(80,48),(97,88),(63,88)],3)),lambda:np.maximum(p.rrect(54,58,52,22,5),p.rrect(75,72,10,42,4)),lambda:poly(p,[(52,64),(66,80),(80,56),(94,80),(108,64),(102,104),(58,104)],2),lambda:poly(p,heart(80,80,1.55),1),lambda:np.clip(p.disc(76,82,25)-p.disc(87,76,21),0,1),lambda:poly(p,[(50,68),(110,68),(104,80),(90,84),(92,98),(102,108),(58,108),(68,98),(70,84),(50,80)],2),lambda:np.maximum(p.disc(80,82,14),np.maximum.reduce([line(p,[(80+19*np.cos(a),82+19*np.sin(a)),(80+28*np.cos(a),82+28*np.sin(a))],6) for a in np.arange(8)*np.pi/4])),lambda:poly(p,[(80,52),(104,82),(80,112),(56,82)],2)][E](); part(p,np.clip(e,0,1),g,7,.9,30,1.4)
    for x,y in S[::max(1,len(S)//6)]: ball(p,80+(x-80)*.9,83+(y-83)*.9,4,'#f4e4b8')
def reef(p,i):
    c=(('#ff7a1a','#ffffff'),('#1f7af0','#ffd23c'),('#ffcf1f','#2a2f6a'),('#ff4f7a','#ffd9c0'),('#2ac08a','#eaff9a'),('#8a4be8','#ffb0f0'),('#e3283a','#fff0d0'),('#19c4d8','#0f4a8a'),('#f4a0c0','#c02a6a'),('#6a7a9a','#d8e8f4'))[i%10]
    if i>9: c=(('#e8e0d0','#ff5a3a'),('#c04ae0','#8affe0'),('#ff9a1f','#7a2a10'),('#4fb8ff','#e0f8ff'),('#ffb0c8','#e0406a'),('#20d0a0','#ffe45a'),('#3f8ae8','#d8f0ff'),('#ffe04a','#e0702a'),('#5a5ae0','#ff9ae0'),c)[i-10]
    if i in(3,13):       # jellyfish
        for x in (50,65,80,95,110): stem(p,[(x,84),(x+7,104),(x-6,124),(x+3,144)],5,c[1])
        m=ell(p,80,72,0,48,48)*np.clip((88-p.yy)*K,0,1); glow(p,m,c[0],10,.6); part(p,m,c[0],40,.8,34,1.1); [blend(p,p.disc(x,y,6),c[1],.7) for x,y in ((62,60),(96,54),(80,76),(106,76),(50,78))]; shine(p,80,72,44); eyes(p,80,76,11,6); return
    if i in(6,16):       # crab
        for s in (-1,1):
            for k in range(3): stem(p,[(80+s*30,96+k*7),(80+s*(54-k*3),104+k*11),(80+s*(58-k*7),118+k*9)],6,c[0])
            stem(p,[(80+s*32,82),(80+s*56,62)],8,c[0]); part(p,np.clip(p.disc(80+s*60,46,18)-poly(p,[(80+s*60,46),(80+s*52,18),(80+s*76,20)],1),0,1),c[0],14,.7)
        part(p,ell(p,80,94,0,42,31),c[0],28,.7,34); [blend(p,p.disc(x,y,5),c[1],.7) for x,y in ((58,96),(102,96),(80,112))]
        for s in (-1,1): stem(p,[(80+s*13,72),(80+s*14,56)],5,c[0]); ball(p,80+s*14,52,9,'#ffffff'); ball(p,80+s*13,53,4.5,'#1a1a2a')
        smile(p,80,92,9); return
    if i in(9,19):       # octopus or turtle
        if i==9:
            for k,x in enumerate(np.linspace(32,128,6)): stem(p,[(80+(x-80)*.6,92),(x,116),(x+(-1)**k*9,136)],13,'#e0508a')
            part(p,ell(p,80,66,0,42,44),'#e0508a',36,.7,34); shine(p,80,64,40); eyes(p,80,76,13,8); smile(p,80,92,8)
        else:
            [part(p,ell(p,x,y,a,20,11),'#5fc06a',10,.5) for x,y,a in ((38,58,40),(122,58,-40),(42,116,-40),(118,116,40))]; part(p,ell(p,80,30,90,18,15),'#5fc06a',13,.6); eyes(p,80,28,7,5); part(p,ell(p,80,88,90,50,42),'#1f8a5a',30,.7); [part(p,poly(p,ngon(x,y,15,15,6),1),'#8ae06a',7,.6,sh=.2) for x,y in ((80,86),(80,58),(80,114),(54,72),(106,72),(54,100),(106,100))]
        return
    rx,ry=[(46,30),(40,38),(52,22),(38,40),(44,34)][(i*3+i//10*2)%5]; tail=[[(112,80),(146,48),(138,80),(146,112)],[(112,80),(144,58),(150,102)],[(114,80),(150,56),(132,80),(150,104)]][(i+i//10)%3]; x0=70
    part(p,poly(p,tail,3),c[1] if i%2 else c[0],10,.5); part(p,poly(p,[(x0-14,80-ry+8),(x0+8,80-ry-22),(x0+34,80-ry*.55)],3),c[1],9,.5); part(p,poly(p,[(x0-4,80+ry-8),(x0+14,80+ry+17),(x0+28,80+ry*.6)],3),c[1],8,.5)
    m=ell(p,x0+4,80,0,rx,ry); k=(i//2+i//10*2)%5; t=[np.sin((p.xx+6*np.sin(p.yy*.1))*.24)>.25,np.sin(p.yy*.33)>.3,(np.sin(p.xx*.36)*np.sin(p.yy*.36))>.35,p.yy>84,np.abs(p.xx-84)<9][k].astype(np.float32); sc=np.abs(np.sin(p.xx*.3+np.floor(p.yy/9)*1.57))*1.6
    p.shadow(m,7,11,6,.55); p.over(np.clip(p.light(mix(c[0],c[1],cv2.GaussianBlur(t,(0,0),1)),p.puff(m)*1.15+sc,.85,34,.45),0,1),m); part(p,ell(p,x0+16,86,28,15,8),c[1],7,.5); x=x0+4-rx*.58; ball(p,x,72,10,'#ffffff'); ball(p,x-1.5,73,5.5,'#10101c'); shine(p,x+2,72,7); p.over(hexc('#3a1512'),p.drawn(lambda d,q:d.arc([(x0-rx-2)*q,82*q,(x0-rx+20)*q,96*q],10,120,fill=255,width=round(2.6*q))))
def robot(p,i):
    c=('#d8a03a','#3aa0b8','#c8503a','#8a94a4','#5aa04a','#9a5ac0','#e0802a','#4a6ad0','#d85a8a','#c0c8d0')[i%10]; d='#4a4f5a'; hs,bs,es,an=i%5,(i*3)%4,(i*2+i//5)%5,(i+i//4)%4
    if an==0: stem(p,[(80,30),(80,14)],4,d); ball(p,80,12,7,'#ff3a3a')
    if an==1: [(stem(p,[(80+s*14,32),(80+s*24,14)],4,d),ball(p,80+s*24,12,5.5,'#ffd23c')) for s in (-1,1)]
    if an==2: part(p,poly(p,[(66,32),(94,32),(88,12),(72,12)],2),d,6,.8)
    if an==3: stamp(p,60,60,80,18,lambda q:cog(q,15,'#e0a83a',8))
    for s in (-1,1): stem(p,[(80+s*30,96),(80+s*48,106),(80+s*46,122)],8,d); ball(p,80+s*46,125,8,c); part(p,p.rrect(80+s*16-8,132,16,16,4),d,6,.8)
    part(p,p.rrect(70,68,20,16,3),d,4,.8); b=[p.rrect(52,80,56,56,10),poly(p,[(46,82),(114,82),(104,136),(56,136)],5),ell(p,80,108,0,34,29),poly(p,[(58,80),(102,80),(116,136),(44,136)],5)][bs]; part(p,b,c,14,.9,30)
    k=i%4
    if k==0: ringed(p,80,107,15,'#f0e4c0',3); p.over(hexc('#fff8e0'),p.disc(80,107,13)); [p.over(hexc('#201812'),line(p,[(80,107),q],3)) for q in ((80,98),(87,110))]
    if k==1: [ball(p,x,108,6,q) for x,q in ((62,'#ff4a3a'),(80,'#ffd23c'),(98,'#3ac86a'))]
    if k==2: part(p,poly(p,heart(80,106,1),1),'#ff4a6a',7,.9)
    if k==3: stamp(p,60,60,80,107,lambda q:cog(q,19,'#e0a83a',9))
    h=[p.rrect(50,30,60,42,9),ell(p,80,50,0,32,25),p.rrect(44,34,72,34,16),poly(p,[(54,30),(106,30),(114,72),(46,72)],5),poly(p,ngon(80,50,34,27,6),4)][hs]; part(p,h,c,14,.9,30); [ball(p,80+s*(34 if hs!=2 else 37),51,6,d) for s in (-1,1)]
    if es==0: eyes(p,80,48,12,8)
    if es==1: part(p,p.rrect(58,41,44,14,7),'#12202a',5,.6); [glow(p,p.disc(x,48,4),'#3affe0',4,1.4) for x in (70,90)]; [p.over(hexc('#c8fff4'),p.disc(x,48,3.6)) for x in (70,90)]
    if es==2: ringed(p,80,47,12,d,3); p.over(hexc('#0f1a2a'),p.disc(80,47,11)); glow(p,p.disc(80,47,5),'#ff5a2a',5,1.2); p.over(hexc('#ffd8a0'),p.disc(80,47,4))
    if es==3: [(ringed(p,x,47,9,'#e0b04a',2.6),p.over(hexc('#dff6ff'),p.disc(x,47,8)),p.over(hexc('#14202a'),p.disc(x+1,48,4))) for x in (68,92)]
    if es==4: [ball(p,x,47,7,'#ffd23c') for x in (68,92)]
    p.over(hexc('#201812'),p.rrect(68,60,24,4,2) if i%2 else line(p,[(70,60),(80,64),(90,60)],3))
THINGS={4:flake,5:planet,6:lamp,7:balloon,8:shield,9:reef,10:robot}
def things():
    f=THINGS[w]; art=THING[w]
    for i in range(20): p=Piece(160,160,f'{art}{i}'); p.plain=True; f(p,i); p.save(f'{art}{i+1}')
    q=Piece(160,160,'one'); f(q,{4:6,5:2,6:1,7:0,8:0,9:0,10:0}[w]); k=.66; n=round(q.W*k); a=cv2.resize(q.a,(n,n),interpolation=cv2.INTER_AREA); g=cv2.resize(q.rgb,(n,n),interpolation=cv2.INTER_AREA); p=Piece(270,280,'case'); p.slab(p.disc(122,122,84),18); p.carve(54,54,136,136,68,13,9,9,5,.3); x=y=round(122*K-n/2); z=np.s_[y:y+n,x:x+n]; p.rgb[z]=p.rgb[z]*(1-a[...,None])+g; p.a[z]=p.a[z]*(1-a)+a; p.save('btn-case')
THING={4:'flake',5:'planet',6:'glow',7:'balloon',8:'shield',9:'reef',10:'robot'}
# ---------- twelve plants for each garden; the last one is the rare one ----------
def fl(c,m,n=8,r=40,wd=18,off=0): return lambda p:g_flower(p,c,m,n,r,wd,off),bud(c)
def tul(a,b): return lambda p:f_tulip(p,a,b),bud(b)
def bel(c): return lambda p:f_bells(p,c),bud(c)
def ber(c): return lambda p:f_berry(p,c),lambda p:bush(p,.66)
def bub(c): return lambda p:f_bubble(p,c),bud(c)
def cap(c): return lambda p:c_caps(p,((108,146,30,48),(198,154,26,40),(152,104,44,88)),c),lambda p:c_caps(p,((128,164,19,26),(172,156,24,34)),c)
def cur(a,b): return lambda p:(curl(p,X,Y,98,122,25,1,a,9),curl(p,X,Y,204,116,27,-1,a,9),curl(p,X,Y,150,74,33,1,b,11),base(p,5,50)),lambda p:(curl(p,X,Y,150,128,24,1,b,10),base(p,4,46))
def lil(a,b): return lambda p:c_lily(p,a,b),bud(a)
def rose_(a,b,c): 
    def f(p):
        stem(p,[(X,Y),(X,100)]); base(p,5,66)
        for k,(n,r,wd) in enumerate(((7,36,25),(5,21,20),(3,9,14))):
            for i in range(n): t=np.radians(360/n*i+k*31); part(p,ell(p,X+np.cos(t)*r,92+np.sin(t)*r*.92,np.degrees(t)+90,wd*1.15,wd*.8),(a,b,c)[k],wd,.6)
    return f,bud(b)
def thi(a,b):
    def f(p):
        stem(p,[(X,Y),(X+3,140),(X,112)]); base(p,6,64)
        for l,c in ((62,a),(44,b)):
            for t in np.linspace(-172,-8,11): leaf(p,X,104,t,l,12,c,.6)
        part(p,ell(p,X,114,0,25,21),'#4a8a44',16,.35,rough=14)
    return f,bud(a)
def orb(c,c2):           # a round head of many little flowers
    def f(p):
        stem(p,[(X,Y),(X-2,130),(X,84)]); base(p); part(p,p.disc(X,78,44),c,36,.4)
        for k in range(26): r=43*np.sqrt((k+.5)/26); a=k*2.4; ball(p,X+r*np.cos(a),78+r*np.sin(a),6.5,(c,c2)[k%2])
    return f,bud(c)
def spike(c,c2):         # tall spikes of small bells
    def f(p):
        for x,h in ((104,104),(150,142),(196,112)):
            stem(p,[(X+(x-X)*.3,Y),(x,Y-h*.4),(x,Y-h)],6)
            for k in range(7): y=Y-h*.36-k*h*.105; q=13*(1.15-k*.12); [ball(p,x+s*q*.7,y,q*.75,(c,c2)[(k+(s>0))%2]) for s in (-1,1)]
        base(p,5,54)
    return f,bud(c)
def pads(c): 
    def f(p,k=1):
        for x,y,rx,ry in ((100,146,19,30),(199,138,20,34),(150,136,38,60)):
            x,y,rx,ry=X+(x-X)*k,Y+(y-Y)*k,rx*k,ry*k; m=ell(p,x,y,0,rx,ry); part(p,m,c[0],rx*.9,.5,rough=1); [p.over(hexc(c[1]),p.disc(x+i*rx*np.sqrt(max(0,1-j*j)),y+j*ry,2.6)*m) for i in (-.55,0,.55) for j in np.arange(-.75,.8,.25)]
        if k==1: [petals(p,x,y,c[2],'#ffe07a',7,r,r*.45) for x,y,r in ((150,72,17),(199,102,10),(100,114,9))]
    return f,lambda p:f(p,.62)
def shards_(a,b,c): 
    def f(p,k=1):
        base(p,5,58)
        for t,l,wd,q in ((-146,66,24,a),(-34,64,24,a),(-118,96,30,b),(-62,92,30,b),(-90,128,36,c)): shard(p,X+(t+90)*.18*k,Y,t,l*k,wd*k,q)
    return f,lambda p:f(p,.55)
def tree(trunk,fn,small):
    def f(p): stem(p,[(X,Y+6),(X-3,150),(X,104)],24,trunk); stem(p,[(X,150),(108,112)],12,trunk); stem(p,[(X,142),(194,106)],12,trunk); fn(p)
    return f,lambda p:(stem(p,[(X,Y),(X-2,150),(X,112)],11,trunk),small(p))
S4=((94,104,30),(206,102,31),(118,64,33),(184,62,33),(150,90,36),(150,40,30))
def mini(fn): return lambda p:[fn(p,x,y,r) for x,y,r in ((122,122,17),(178,120,17),(150,98,21))]
def crown(fn): return lambda p:[fn(p,x,y,r) for x,y,r in S4]
def cactus_cog(p,x,y,r,c='#e0a83a'): stamp(p,r*2.6,r*2.6,x,y,lambda q:cog(q,r*1.05,c,10))
def cog_fl(c,c2):        # a flower with a turning heart
    def f(p): g_flower(p,c,c2,8,42,17); stamp(p,80,80,X,88,lambda q:cog(q,24,c2,10))
    return f,bud(c)
def cloudy(p,x,y,r,c='#f4f8ff'): part(p,p.disc(x,y,r),c,r*.9,.1,10,1.0,.35,14)
def hang(p,x,y,r,c): stem(p,[(x,y-r*1.7),(x,y-r)],3,'#4a3a2c'); m=ell(p,x,y,0,r*.85,r); glow(p,m,c,9,.9); part(p,m,c,r*.8,.6,30,.8); p.over(hexc('#fff6c8'),np.exp(-(((p.xx-x)/(r*.4))**2+((p.yy-y)/(r*.5))**2))*.85); part(p,p.rrect(x-r*.5,y-r*1.08,r,r*.28,2),'#4a3a2c',3,.5)
def hangers(c,c2):       # lanterns, bells or drops hanging from an arching stalk
    def f(p):
        t=np.linspace(0,1,14); arc=lambda g,k:[(X+g*(4+80*u**1.5)*k,Y-134*np.sin(u*2.0)*k) for u in t]
        for g in (-1,1): stem(p,arc(g,1),8)
        base(p,5,60); [hang(p,X+g*(4+80*u**1.5),Y-134*np.sin(u*2.0)+26,r,q) for g,u,r,q in ((-1,.52,17,c),(1,.52,17,c2),(-1,1,19,c2),(1,1,19,c))]
    return f,bud(c)
def fan(c,c2):           # a sea fan
    def f(p,k=1):
        def grow(x,y,a,l,wd,n):
            x2,y2=x+l*np.cos(a),y+l*np.sin(a); stem(p,[(x,y),(x2,y2)],wd,c if n%2 else c2); ball(p,x2,y2,wd*.6,c2)
            if n: [grow(x2,y2,a+t,l*.78,wd*.8,n-1) for t in (-.42,.42)]
        for a,l in ((-np.pi/2,44),(-2.2,32),(-.94,32)): grow(X,Y,a,l*k,13*k+2,3)
    return f,lambda p:f(p,.6)
def anem(c,tip):
    def f(p,k=1):
        for a,l in sorted(((a,1-abs(a+90)/190) for a in np.linspace(-168,-12,13)),key=lambda z:-z[1]): t=np.radians(a); L=112*l*k; x,y=X+L*np.cos(t),Y-14*k+L*np.sin(t); stem(p,[(X+12*np.cos(t),Y-10),((X+x)/2+6*np.sin(a),(Y+y)/2-8),(x,y)],12*k,c); ball(p,x,y,9*k,tip)
        part(p,ell(p,X,Y-4,0,34*k,20*k),c,16,.3)
    return f,lambda p:f(p,.6)
def kelp(c,c2):
    def f(p,k=1):
        for x,h,o in ((112,110,0),(150,150,1),(190,120,2)):
            P=[(X+(x-X)*(.4+.6*u)+9*np.sin(u*7+o),Y-h*k*u) for u in np.linspace(0,1,12)]; stem(p,P,8,c); [leaf(p,*P[j],(-150,-30)[j%2],34*k,17*k,c2) for j in range(2,12)]
    return f,lambda p:f(p,.55)
def torch(a,b,c):        # flames on stalks
    def f(p):
        for x,y,z in ((104,112,.8),(198,108,.84),(150,78,1.1)):
            stem(p,[(X+(x-X)*.15,Y),(X+(x-X)*.8,(Y+y)/2+14),(x,y+26)],9,'#5a4a3a')
            for q,s in ((a,1),(b,.7),(c,.4)): m=np.maximum(p.disc(x,y+14*z,24*z*s),poly(p,[(x-22*z*s,y+8*z),(x-9*z*s,y-24*z*s),(x+4*z*s,y-52*z*s),(x+12*z*s,y-22*z*s),(x+22*z*s,y+8*z)],2)); s==1 and glow(p,m,a,9,.8); part(p,m,q,14*z*s,.4,20,1,.2)
        base(p,4,54,'#7a4a2a')
    return f,bud(a)
TREES={4:tree('#8fa8c0',crown(lambda p,x,y,r:(cloudy(p,x,y,r,'#e4f6ff'),shard(p,x-4,y+6,-90,r,12,'#7fd8ff'))),mini(lambda p,x,y,r:cloudy(p,x,y,r,'#e4f6ff'))),
 5:tree('#4a4a8a',crown(lambda p,x,y,r:(glow(p,p.disc(x,y,r),'#a85cff',9,.5),part(p,p.disc(x,y,r),('#3a2fa8','#6a3fe0')[int(x)%2],r*.8,.6,rough=18),part(p,star(p,x,y,r*.6),'#ffe45a',5,.9,sh=.2))),mini(lambda p,x,y,r:part(p,p.disc(x,y,r),'#5a3fd0',r*.8,.5))),
 6:tree('#6a4a2a',lambda p:([part(p,p.disc(x,y,r),('#2f6a34','#3f8a3c')[int(x)%2],r*.8,.2,rough=22) for x,y,r in S4],[hang(p,x,y,13,c) for x,y,c in ((92,122,'#ffb52e'),(208,120,'#ff5a6a'),(122,80,'#5af0d8'),(180,78,'#ffb52e'),(150,112,'#c65cff'),(150,54,'#ff7ac0'))]),mini(lambda p,x,y,r:part(p,p.disc(x,y,r),'#3f8a3c',r*.8,.2,rough=18))),
 7:tree('#a87a4a',lambda p:([cloudy(p,x,y,r) for x,y,r in S4],[part(p,p.disc(x,y,9),c,8,.3) for x,y,c in ((96,112,'#ff7a5a'),(206,108,'#ffc21f'),(124,66,'#5ab0ff'),(178,64,'#ff8ac8'),(150,100,'#6ad07a'),(150,38,'#ffc21f'))]),mini(cloudy)),
 8:tree('#3a2c2a',lambda p:[(glow(p,p.disc(x,y,r),'#ff5a0a',9,.6),[leaf(p,x,y+r*.6,a,r*1.7,r*.75,c,.5) for a,c in ((-150,'#d8300a'),(-30,'#d8300a'),(-120,'#ff7a1a'),(-60,'#ff7a1a'),(-90,'#ffd23c'))]) for x,y,r in S4],mini(lambda p,x,y,r:[leaf(p,x,y+8,a,r*1.6,r*.8,c,.5) for a,c in ((-130,'#ff5a1a'),(-50,'#ff5a1a'),(-90,'#ffc21f'))])),
 9:tree('#c86a7a',lambda p:[[(stem(p,[(x,y+r),(x+r*np.cos(np.radians(a)),y+r*np.sin(np.radians(a)))],8,c),ball(p,x+r*np.cos(np.radians(a)),y+r*np.sin(np.radians(a)),7,'#fff0d8')) for a in (-160,-125,-90,-55,-20)] for (x,y,r),c in zip(S4,('#ff5a6e','#ff9a3c','#c65cf0','#ff7ac0','#19c4d8','#ffc21f'))],mini(lambda p,x,y,r:ball(p,x,y,r*.7,'#ff5a6e'))),
 10:tree('#7a5426',lambda p:[cactus_cog(p,x,y,r,c) for (x,y,r),c in zip(S4,('#e0a83a','#c87a3a','#b8c0cc','#e0a83a','#c87a3a','#ffd23c'))],mini(lambda p,x,y,r:cactus_cog(p,x,y,r*.8)))}
GREENS={4:[fl('#eaf8ff','#ffd23c',12,42,13),bel('#8fd8ff'),ber('#e8203a'),lil('#7fd0ff','#ffffff'),tul('#b8e4ff','#ffffff'),orb('#dff4ff','#8fc8ff'),shards_('#5fc0f0','#a0e4ff','#ffffff'),fl('#d6ccff','#6a5ad0',6,40,24,30),spike('#6a9aff','#d8e8ff'),cur('#4ab0c8','#c8f4ff'),rose_('#b8d8ff','#dcecff','#ffffff')],
 5:[lil('#ff4fd0','#ffe0fa'),bub('#8a5cff'),cap('#28e0ff'),fl('#ffd23c','#3a2fa8',5,42,26,-90),cur('#3a4ad0','#28e0d0'),orb('#5a3fe0','#ffd23c'),bel('#ff5fae'),shards_('#3a4ad0','#8a5cff','#ff9af0'),spike('#28e0ff','#ff4fd0'),thi('#6a3fe0','#c8a0ff'),rose_('#2a2f8a','#6a5cf0','#ffd23c')],
 6:[hangers('#ffb52e','#ff6a4a'),fl('#ff5a3a','#ffd23c',8,42,20),cap('#ffb52e'),bel('#c65cff'),ber('#ffb52e'),lil('#ff8a2a','#ffe0a0'),thi('#d8285a','#ff8ab0'),cur('#4f8a2a','#a8d83a'),orb('#c65cf0','#ffd0ff'),tul('#8a2f9c','#d870e8'),hangers('#5af0d8','#c65cff')],
 7:[fl('#ff8a5a','#fff3da',10,42,16),fl('#fff3da','#ffb000',14,42,11),bel('#5ab0ff'),bub('#ff8ac8'),orb('#ffffff','#e4eefc'),tul('#ffc21f','#ffe28a'),spike('#ff8ac8','#ffd8ec'),rose_('#ff9a7a','#ffc0a0','#fff0dc'),ber('#ff5a5a'),cur('#5aa85a','#ffd23c'),lil('#5a9af0','#ffffff')],
 8:[torch('#ff3a0a','#ff9a1a','#ffe88a'),pads(('#5a4a48','#ff9a3a','#ff4a1a')),fl('#ff5a1a','#3a1a10',9,42,17),cap('#ff5a2a'),thi('#ff3a0a','#ffc21f'),shards_('#7a2a1a','#d8401a','#ffb03a'),ber('#ff7a1a'),cur('#8a3a1a','#ff8a2a'),spike('#e0301a','#ffc21f'),lil('#c81f1f','#ffb03a'),rose_('#7a1010','#d02a1a','#ff9a3a')],
 9:[anem('#ff6a8a','#ffe0a0'),fan('#ff5a6e','#ff9a8a'),kelp('#2a8a5a','#4ab87a'),bub('#5ae0f0'),anem('#8a5cf0','#8affe0'),fl('#ff9a3c','#fff0c8',5,42,25,-90),fan('#ffb02e','#ffe08a'),cur('#1f9a8a','#8af0c0'),orb('#ff8ac0','#fff0f8'),kelp('#a8482a','#e8803a'),fan('#8a4be0','#d8a0ff')],
 10:[cog_fl('#ff7a3a','#e0a83a'),cog_fl('#3aa0b8','#c8d0dc'),bub('#d8a03a'),tul('#b8602a','#f0a860'),hangers('#ffd23c','#ff8a3a'),spike('#c88a2a','#ffe08a'),cur('#8a6a2a','#e0a83a'),cog_fl('#d8405a','#ffd23c'),orb('#c0c8d4','#e0a83a'),bel('#d8a03a'),cog_fl('#7a4ac0','#e0a83a')]}
def greens():
    earth()
    for i,(full,half) in enumerate(GREENS[w]+[TREES[w]]):
        for n,f in (('plant',full),('bud',half)): p=Piece(300,260,f'{n}w{w}{i}'); p.plain=True; f(p); p.save(f'{n}{(w-1)*12+i+1}')
def earth():      # this world's garden ground
    s=Piece.save; Piece.save=lambda self,n,*a:(setattr(self,'plain',True),s(self,n,*a))[1]
    try: A.ground(f'-w{w}')
    finally: Piece.save=s
JOBS={'base':base_set,'special':special,'things':things,'greens':greens,'earth':earth}
if __name__=='__main__':
    for k in sys.argv[1:] or JOBS: JOBS[k]()
