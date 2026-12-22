"""Pre-renders the Potion Works game pieces with the same materials and lighting as tex/render2.py.
Every length is in the 1000-wide design units of art/screens; K is how many real pixels one unit gets.
Run from the project root: python3 tools/render_game_art.py [piece ...]   -> game/art/*.webp"""
import sys,zlib,numpy as np,cv2
from pathlib import Path
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from PIL import Image,ImageDraw
OUT=Path(__file__).resolve().parent.parent/'game/art'; K=1.3
LD=np.array([-.5,-.65,.57],np.float32); LD/=np.linalg.norm(LD)
HV=LD+[0,0,1]; HV=(HV/np.linalg.norm(HV)).astype(np.float32)
WOOD=('wood','#3b1d0c','#9a5a2a'); SLATE=('stone','#0f2a30','#35636b'); RIM='#c98a3c'; IVORY='#fff6dc'
COLORS=['#e3173e','#1673f0','#0ea653','#ffb000','#9a35dd','#ff5f0d','#12c4d4','#ff4fae']
def hexc(c): return np.array([int(c[i:i+2],16) for i in (1,3,5)],np.float32)/255
def mix(a,b,t): t=t[...,None]; return hexc(a)*(1-t)+hexc(b)*t
class Piece:
    """a transparent picture: rgb is premultiplied, a is coverage"""
    def __init__(s,w,h,seed):
        s.w,s.h=w,h; s.W,s.H=round(w*K),round(h*K); s.rng=np.random.default_rng(zlib.crc32(seed.encode()))
        yy,xx=np.mgrid[0:s.H,0:s.W].astype(np.float32); s.xx,s.yy=xx/K,yy/K
        s.rgb=np.zeros((s.H,s.W,3),np.float32); s.a=np.zeros((s.H,s.W),np.float32)
    def noise(s,sx,sy=None,oct=4):
        sy=sy or sx; out=0; a=1; t=0
        for o in range(oct):
            n=s.rng.random((max(2,int(s.h/sy*2**o))+2,max(2,int(s.w/sx*2**o))+2),np.float32)
            out=out+a*cv2.resize(n,(s.W,s.H),interpolation=cv2.INTER_CUBIC); t+=a; a*=.55
        return np.clip(out/t,0,1)
    def voro(s,density):
        p=s.rng.random((max(3,int(density*s.w*s.h/1.12e6)),2))*[s.w,s.h]
        d,i=cKDTree(p).query(np.stack([s.xx+s.noise(60)*30,s.yy+s.noise(60)*30],-1),k=2); return (d[...,1]-d[...,0]).astype(np.float32)
    def edge(s,x,y,w,h,r):    # distance to the outline of a rounded box, negative inside
        qx=np.abs(s.xx-(x+w/2))-w/2+r; qy=np.abs(s.yy-(y+h/2))-h/2+r
        return np.hypot(np.maximum(qx,0),np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r
    def rrect(s,*box): return np.clip(.5-s.edge(*box)*K,0,1)   # soft-edged rounded box
    def disc(s,x,y,r): return np.clip((r-np.hypot(s.xx-x,s.yy-y))*K+.5,0,1)
    def drawn(s,fn):          # any shape, drawn 4x too big and shrunk so its edge is smooth
        q=4; im=Image.new('L',(s.W*q,s.H*q),0); fn(ImageDraw.Draw(im),K*q); return np.asarray(im.resize((s.W,s.H),Image.LANCZOS),np.float32)/255
    def bevel(s,m,r):
        d=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5)/K; t=np.clip(d/r,0,1); return np.sqrt(1-(1-t)**2)*r
    def light(s,alb,h,spec,pw,amb=.42):
        h=cv2.GaussianBlur(h.astype(np.float32),(0,0),K)*K
        n=np.dstack([-cv2.Sobel(h,cv2.CV_32F,1,0)/8,-cv2.Sobel(h,cv2.CV_32F,0,1)/8,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
        return np.clip(alb*(amb+(1-amb)*1.35*np.clip(n@LD,0,1))[...,None]+(spec*np.clip(n@HV,0,1)**pw)[...,None],0,1)
    def over(s,top,m): s.rgb=s.rgb*(1-m[...,None])+top*m[...,None]; s.a=s.a*(1-m)+m
    def shade(s,m,k): s.over(np.zeros(3,np.float32),m*k)
    def shift(s,m,dx,dy): return cv2.warpAffine(m,np.float32([[1,0,dx*K],[0,1,dy*K]]),(s.W,s.H))
    def shadow(s,m,dx,dy,blur,k): s.shade(cv2.GaussianBlur(s.shift(m,dx,dy),(0,0),blur*K),k)
    def solid(s,c): return np.ones((s.H,s.W,1),np.float32)*hexc(c)
    def material(s,kind,a,b):
        if kind=='wood':
            g=np.sin((s.yy+s.noise(260,90)*170+s.noise(40,12)*9)/7.5)*.5+.5; g=g**3*.75+s.noise(500,4)*.45
            return mix(a,b,np.clip(g,0,1)),-g*1.6,.18,30
        if kind=='stone':
            n=s.noise(90,oct=6); cr=np.clip(1-s.voro(45)/5,0,1)
            return mix(a,b,np.clip((n-.3)*2+s.noise(5,oct=2)*.3-.1,0,1))*(1-cr*.45)[...,None],n*16+s.noise(7)*3-cr*5,.08,10
        if kind=='brass':
            g=s.noise(60); f=s.noise(5); return mix(a,b,np.clip(g*.9+f*.3-.1,0,1)),f*1.6+g*3,.9,35
    def slab(s,m,depth=14,rad=20):
        alb,th,sp,pw=s.material(*WOOD); s.shadow(m,8,depth+14,10,.5)
        for dz in range(depth,0,-1): s.over(alb*.32,s.shift(m,0,dz))
        s.over(s.light(alb,s.bevel(m,rad)+th,sp,pw),m); s.wood=alb
    def sink(s,m,k=.6):       # simple dark bed (under the valves)
        s.shade(m,k); lip=np.clip(m-cv2.GaussianBlur(s.shift(m,5,8),(0,0),5*K),0,1); s.shade(lip*m,.6)
    def facing(s,alb,nx,ny,nz,amb,spec=0,pw=30):   # light a surface whose direction we already know
        L=np.sqrt(nx*nx+ny*ny+nz*nz); d=(nx*LD[0]+ny*LD[1]+nz*LD[2])/L; h=(nx*HV[0]+ny*HV[1]+nz*HV[2])/L
        return np.clip(alb*(amb+(1-amb)*1.5*np.clip(d,0,1))[...,None]+(spec*np.clip(h,0,1)**pw)[...,None],0,1)
    def carve(s,x,y,w,h,r,top=18,side=11,bottom=12,lip=6,dark=.2,floor=('wood','#24120a','#5a3218')):
        """a tray cut into the wood: rounded lip, four walls you can see, and a separate dark floor.
        The top and left walls are in shade, the bottom and right walls catch the light."""
        o=s.edge(x,y,w,h,r); f=s.edge(x+side,y+top,w-2*side,h-top-bottom,max(r-side,4)); M=np.clip(.5-o*K,0,1); F=np.clip(.5-f*K,0,1)
        gy,gx=np.gradient(o); L=np.hypot(gx,gy)+1e-6; gx,gy=cv2.GaussianBlur(gx/L,(0,0),1.2*K),cv2.GaussianBlur(gy/L,(0,0),1.2*K)
        t=np.clip(1-o/lip,0,1); a=t*1.25; s.over(s.facing(s.wood*1.12,-gx*np.sin(a),-gy*np.sin(a),np.cos(a),.36,.55,26),np.clip(t*2.2,0,1)*(1-M))
        q=np.clip(-o/np.maximum(-o+np.maximum(f,0),1e-3),0,1)                        # 0 at the lip, 1 at the floor
        s.over(s.facing(s.wood*1.15,-gx*.86,-gy*.86,.5,.42)*(1-.5*q)[...,None],M)
        if floor is None: s.rgb*=(1-F)[...,None]; s.a*=1-F                           # a hole: something else shows through
        else: alb,th,sp,pw=s.material(*floor); s.over(s.light(alb*(dark/.42),th*.8,.06,20),F)
        s.shade(F*np.exp(np.minimum(f,0)/7),.62)                                      # corners collect dark
        s.shade(cv2.GaussianBlur(s.shift(1-M,top*.8,top*1.25),(0,0),top*.42*K)*F,.8)   # shadow thrown by the top and left walls
    def puff(s,m):            # height of a shape blown up like putty: a line becomes a half-round tube, a blob a dome
        on=m>.5; ids=np.full(m.shape,-1); ids[on]=np.arange(on.sum()); y,x=np.nonzero(on); n=len(y); i=ids[y,x]; R,C=[i],[i]; V=[np.full(n,4.)]
        for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)): j=ids[y+dy,x+dx]; k=j>=0; R.append(i[k]); C.append(j[k]); V.append(np.full(k.sum(),-1.))
        u=spsolve(coo_matrix((np.concatenate(V),(np.concatenate(R),np.concatenate(C))),shape=(n,n)).tocsr(),np.ones(n))
        h=np.zeros(m.shape,np.float32); h[on]=np.sqrt(2*np.maximum(u,0))/K; return h
    def putty(s,m,c=IVORY,edge=3,tall=4,soft=2.4):   # a raised, rounded symbol you could feel with a finger
        m=np.clip((cv2.GaussianBlur(m,(0,0),soft*K)-.5)*soft*K*2.2+.5,0,1)   # no sharp corners
        ring=np.clip(cv2.GaussianBlur(cv2.dilate(np.maximum(m,s.shift(m,0,tall)),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(round(edge*2*K)|1,)*2)),(0,0),.6),0,1)
        s.shadow(ring,6,9,5,.6); s.over(hexc('#2d190a'),ring)
        for dz in range(tall,0,-1): s.over(hexc(c)*(.5-.04*dz),s.shift(m,0,dz))
        lit=s.light(np.ones((s.H,s.W,3),np.float32)*(.95+.1*s.noise(16)[...,None])*.86,s.puff(m)*.9+s.noise(12)*1.5,.3,14,.6)
        s.over(np.clip(hexc(c)*lit**np.array([.8,1.,1.35],np.float32)*1.06,0,1),m)   # shaded parts turn warm, like clay
    def save(s,name,q=88):
        a=np.clip(s.a,0,1); rgb=np.where(a[...,None]>1e-3,s.rgb/np.maximum(a,1e-3)[...,None],0)
        im=Image.fromarray((np.clip(np.dstack([rgb,a]),0,1)*255+.5).astype(np.uint8),'RGBA')
        if a.min()>.995: im=im.convert('RGB')
        im.save(OUT/f'{name}.webp',quality=q,method=6); print(f'{name} {im.size[0]}x{im.size[1]} {(OUT/f"{name}.webp").stat().st_size//1024}KB',flush=True)
def rr(d,k,x,y,w,h,r): d.rounded_rectangle([x*k,y*k,(x+w)*k,(y+h)*k],r*k,fill=255)
def arrow_arc(d,k,cx,cy,r,a0,a1,wid,at):  # round arrow, head at angle `at`
    d.arc([(cx-r)*k,(cy-r)*k,(cx+r)*k,(cy+r)*k],a0,a1,fill=255,width=round(wid*k)); rm=r-wid/2
    e=np.radians(a1 if at==a0 else a0); ex,ey=cx+rm*np.cos(e),cy+rm*np.sin(e); d.ellipse([(ex-wid/2)*k,(ey-wid/2)*k,(ex+wid/2)*k,(ey+wid/2)*k],fill=255)
    a=np.radians(at); g=1 if at==a1 else -1; x,y=cx+rm*np.cos(a),cy+rm*np.sin(a); tx,ty=-np.sin(a)*g,np.cos(a)*g; nx,ny=np.cos(a),np.sin(a)
    d.polygon([((x+tx*27)*k,(y+ty*27)*k),((x-tx*3+nx*21)*k,(y-ty*3+ny*21)*k),((x-tx*3-nx*21)*k,(y-ty*3-ny*21)*k)],fill=255)
ICON={'menu':lambda d,k:[rr(d,k,71,y,60,10,5) for y in (73,95,117)],
 'pause':lambda d,k:[rr(d,k,x,74,17,52,6) for x in (79,107)],
 'undo':lambda d,k:arrow_arc(d,k,126,126,34,200,430,11,200),
 'restart':lambda d,k:arrow_arc(d,k,122,122,34,-40,250,11,250),
 'levels':lambda d,k:[rr(d,k,87+i*26,87+j*26,20,20,5) for i in range(3) for j in range(3)]}
def star(p,x,y,r):
    a=np.arange(10)*np.pi/5-np.pi/2; q=np.where(np.arange(10)%2,r*.46,r)
    return p.drawn(lambda d,k:d.polygon([((x+u*np.cos(t))*k,(y+u*np.sin(t))*k) for t,u in zip(a,q)],fill=255))
P={}
def piece(f): P[f.__name__]=f; return f
@piece
def backdrop():
    p=Piece(1000,1900,'bg'); img=mix('#0d3a44','#03141a',np.clip(p.yy/1900+(p.noise(200)-.5)*.5,0,1))*(.85+.3*p.noise(8,oct=2)[...,None])
    v=1-.3*(((p.xx-500)/1000)**2+((p.yy-950)/1900)**2)*1.6; p.over(img*v[...,None],np.ones((p.H,p.W),np.float32)); p.save('backdrop',80)
@piece
def buttons():
    for n in ('menu','pause'):      # disc centre (101,100) in a 220x230 picture
        p=Piece(220,230,n); p.slab(p.disc(101,100,62)); p.putty(p.drawn(ICON[n])); p.save('btn-'+n)
    for n,q in (('prev',-1),('next',1)):   # turn to the world on the left or right
        def tri(d,k,q=q): d.line([(k*(101-q*13),k*70),(k*(101+q*17),k*100),(k*(101-q*13),k*130)],fill=255,width=round(k*17),joint='curve'); [d.ellipse([k*(x-8.5),k*(y-8.5),k*(x+8.5),k*(y+8.5)],fill=255) for x,y in ((101-q*13,70),(101-q*13,130))]
        p=Piece(220,230,n); p.slab(p.disc(101,100,62)); p.putty(p.drawn(tri)); p.save('btn-'+n)
    for n in ('undo','hint','restart','levels'):   # disc centre (122,122) in 270x280
        p=Piece(270,280,n); p.slab(p.disc(122,122,84),18); p.carve(54,54,136,136,68,13,9,9,5,.3)
        if n=='hint':
            g=p.disc(122,108,27); p.putty(p.drawn(lambda d,k:rr(d,k,107,132,30,31,6))); p.putty(g,'#ffd640')
            glow=cv2.GaussianBlur(g,(0,0),14*K)*.35; p.over(hexc('#ffd640'),glow*(1-g))
        else: p.putty(p.drawn(ICON[n]))
        p.save('btn-'+n)
@piece
def plaques():   # all sit 20 units in from the picture's top-left
    for n,w,h,r,rec in (('title',590,128,44,(18,13,554,102,32)),('time',250,150,38,(18,19,214,116,26)),('moves',250,150,38,(18,19,214,116,26)),
                        ('stars',350,180,44,(18,16,314,150,32)),('trough',840,96,48,(20,20,800,56,28))):
        p=Piece(w+60,h+80,n); p.slab(p.rrect(20,20,w,h,r),10 if n=='trough' else 14); x,y,a,b,c=rec; p.carve(20+x,20+y,a,b,c,*((10,8,6,5) if n=='trough' else (15,10,9))); p.save('plaque-'+n)
@piece
def small():
    for n,c,sp in (('on','#ffc41f',.9),('off','#4a4a52',.25)):
        p=Piece(140,140,'star'); m=star(p,66,68,56); p.shadow(m,5,9,5,.6); p.over(p.light(p.solid(c),p.bevel(m,18)*1.6+p.noise(9)*1.2,sp,35),m); p.save('star-'+n)
    p=Piece(784,40,'bar'); m=p.rrect(0,0,784,40,20); p.over(p.light(p.solid('#35d06a'),p.bevel(m,19),.8,30),m); p.save('bar')
    p=Piece(84,90,'badge'); m=p.disc(38,38,32); p.shadow(m,3,6,4,.5); p.over(p.light(p.solid('#e8263f'),p.bevel(m,28),.8,30),m); p.save('badge')
@piece
def panels():
    p=Piece(860,1000,'panel'); m=p.rrect(0,0,860,970,64); alb,th,sp,pw=p.material(*WOOD)
    for dz in range(30,0,-1): p.over(alb*(.34+.2*(1-dz/30)),p.shift(m,0,dz))
    p.over(p.light(alb,p.bevel(m,26)+th,sp,pw),m); p.wood=alb; p.carve(34,34,792,902,38,24,15,16,7); p.save('panel',84)
    for n,c in (('go','#23b457'),('wood',None)):
        p=Piece(660,170,n); m=p.rrect(20,16,600,112,50)
        if c:
            p.shadow(m,8,24,10,.5)
            for dz in range(14,0,-1): p.over(hexc(c)*.36,p.shift(m,0,dz))
            p.over(p.light(p.solid(c)*(.8+.4*p.noise(26)[...,None]),p.bevel(m,34),.9,40),m)
        else: p.slab(m)
        p.save('wide-'+n)
    p=Piece(230,240,'tile3'); m=p.rrect(16,14,190,190,30); alb,th,sp,pw=p.material(*SLATE); p.shadow(m,8,18,8,.6)
    for dz in range(12,0,-1): p.over(alb*.35,p.shift(m,0,dz))
    p.over(p.light(alb,p.bevel(m,13)+th,sp,pw),m); p.save('tile')
@piece
def board6(): board5(6)
@piece
def board7(): board5(7)
@piece
def board8(): board5(8)
@piece
def board9(): board5(9)
@piece
def board5(n=5):   # the square playing area is 840 wide, starting at (80,80) of a 1110x1170 picture
    p=Piece(1110,1170,f'board{n}'); O,S=80,840; b=p.rrect(O-42,O-42,S+84,S+84,60); p.shadow(b,30,70,30,.65); alb,th,sp,pw=p.material(*WOOD)
    for dz in range(38,0,-1): p.over(alb*(.34+.2*(1-dz/38)),p.shift(b,0,dz))
    p.over(p.light(alb,p.bevel(b,26)+th,sp,pw),b); p.wood=alb; p.carve(O-14,O-14,S+28,S+28,34,18,13,13,6,.2); well=p.rrect(O-14,O-14,S+28,S+28,34)
    c=S/n; t=np.zeros((p.H,p.W),np.float32)
    for j in range(n):
        for i in range(n): t=np.maximum(t,p.rrect(O+i*c+6,O+j*c+6,c-12,c-12,c*.16))
    alb,th,sp,pw=p.material(*SLATE); p.shadow(t,5,9,4,.5); p.over(p.light(alb,p.bevel(t,13)+th,sp,pw),t)
    p.shade(cv2.GaussianBlur(p.shift(1-well,13,20),(0,0),8*K)*well,.6); p.save(f'board{n}',86)   # the frame is taller, so it shades the first tiles
@piece
def dots(c=168):   # centre (80,80) in a 200x210 picture
    r=c*.29
    for j,col in enumerate(COLORS):
        p=Piece(200,210,'dot'); d=np.hypot(p.xx-80,p.yy-80); o=p.disc(80,80,r*1.2); p.shadow(o,18,26,10,.6)
        p.over(p.light(p.solid(RIM),np.sqrt(np.clip(1-((d-r)/(r*.22))**2,0,1))*r*.22+p.noise(5)*1.5,.9,35),o)
        p.over(p.light(p.solid(col)*(.85+.3*p.noise(26)[...,None]),np.sqrt(np.clip((r*.93)**2-d*d,0,None)),1.0,55,.38),p.disc(80,80,r*.93)); p.save(f'dot{j}')
@piece
def valves(c=168):   # brass one-way fitting: `under` is the dark pipe bed, `over` sits on top of the liquid. Centre (100,100) in 200x200
    for n,(dx,dy) in {'right':(1,0),'left':(-1,0),'down':(0,1),'up':(0,-1)}.items():
        def box(p,a,b,w,h,r):   # a box given along/across the flow, centred at (a,b)
            x,y=100+a*dx-b*dy,100+a*dy+b*dx; W,H=(w,h) if dx else (h,w); return p.rrect(x-W/2,y-H/2,W,H,r)
        p=Piece(200,200,'valve'+n); p.sink(box(p,0,0,156,72,14)); p.save(f'valve-{n}-under')
        p=Piece(200,200,'valve'+n)
        rails=np.maximum(box(p,0,-46,104,13,4),box(p,0,46,104,13,4)); collars=np.maximum(box(p,-58,0,26,112,10),box(p,58,0,26,112,10)); m=np.maximum(rails,collars)
        p.shadow(m,10,15,8,.6); p.shadow(m,3,5,3,.45); alb,th,sp,pw=p.material('brass','#8f5a1f','#eebf62')
        p.over(p.light(alb,np.maximum(p.bevel(rails,7),p.bevel(collars,13)*1.35)+th,sp,pw),m)
        for a in (-58,58):
            for b in (-46,46):
                x,y=100+a*dx-b*dy,100+a*dy+b*dx; q=p.disc(x,y,7.5); p.shadow(q,2,3,2,.6); p.over(p.light(p.solid('#f3d48a'),p.bevel(q,7),.9,30),q)
        pts=[(-34,-11),(-1,-11),(-1,-31),(38,0),(-1,31),(-1,11),(-34,11)]
        p.putty(p.drawn(lambda d,k:d.polygon([((100+a*dx-b*dy)*k,(100+a*dy+b*dx)*k) for a,b in pts],fill=255)),edge=4,soft=4); p.save(f'valve-{n}-over')
@piece
def home():   # the main page: name sign, the frame of the level map, and the slate that scrolls behind it
    p=Piece(920,290,'sign'); p.slab(p.rrect(20,20,860,210,60),22,26); p.carve(46,42,808,160,44,18,13,12); p.save('home-sign')
    p=Piece(1110,1360,'map'); b=p.rrect(38,40,924,1210,60); p.shadow(b,30,60,28,.65); alb,th,sp,pw=p.material(*WOOD); p.wood=alb
    for dz in range(34,0,-1): p.over(alb*(.34+.2*(1-dz/34)),p.shift(b,0,dz))
    p.over(p.light(alb,p.bevel(b,26)+th,sp,pw),b); p.carve(68,70,864,1146,36,24,15,15,7,.3,None); p.save('home-map',84)
    p=Piece(872,1080+240,'slate'); alb,th,sp,pw=p.material(*SLATE); H=round(1080*K); m=p.H-H; t=np.linspace(0,1,m,dtype=np.float32)[:,None]; t=t*t*(3-2*t)
    for x in (alb,th): u=t[...,None] if x.ndim==3 else t; x[:m]=x[H:H+m]*(1-u)+x[:m]*u     # the top continues the bottom, so it can repeat
    w=30; roll=lambda x:np.concatenate([x[H-w:H],x[:H],x[:w]]); q=Piece(872,1080,'slate'); q.over(p.light(roll(alb)*.71,roll(th),sp,pw)[w:w+H],np.ones((H,q.W),np.float32)); q.save('slate',84)
@piece
def worlds():   # a look at each locked world through the frame of the map: its approved picture, with its own backdrop above
    from PIL import Image
    root=Path(__file__).resolve().parent.parent
    for f in sorted((root/'art/worlds').glob('*.jpg'))[1:]:
        im=np.asarray(Image.open(f).convert('RGB')).astype(np.float32); W,H=960,1270; k=W/1000; pic=cv2.resize(im,(W,round(im.shape[0]*k)),interpolation=cv2.INTER_AREA)
        top=round(118*k); bot=pic[top:]; y0=H-len(bot); sky=cv2.resize(cv2.GaussianBlur(im[4:112,4:200],(0,0),1.2),(W,y0+90),interpolation=cv2.INTER_CUBIC)
        out=np.zeros((H,W,3),np.float32); out[:y0+90]=sky[:y0+90]; a=np.clip(np.arange(len(bot))/34,0,1)[:,None,None]; out[y0:]=out[y0:]*(1-a)+bot*a
        g=root/'game/art'/f'world{int(f.name[:2])}.webp'; Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save(g,quality=74,method=6); print(g.name,g.stat().st_size//1024,'KB')
@piece
def nodes():   # the level medallions: filled with potion, next to play, locked
    for n,rim,k in (('done',RIM,1),('now','#e2b04e',1),('lock','#59626a',.55)):   # centre (120,120) in 270x280
        p=Piece(270,280,'node'); d=np.hypot(p.xx-120,p.yy-120); o=p.disc(120,120,98); p.shadow(o,16,24,10,.6)
        for dz in range(12,0,-1): p.over(hexc(rim)*.32,p.shift(o,0,dz))
        p.over(p.light(p.solid(rim),np.sqrt(np.clip(1-((d-88)/11)**2,0,1))*13+p.noise(6)*1.6,.9 if n!='lock' else .35,32),o); f=p.disc(120,120,79)
        if n!='lock':
            p.over(p.light(p.solid('#17a650' if n=='now' else '#7f2bc0')*(.85+.3*p.noise(30)[...,None]),np.sqrt(np.clip(110**2-d*d,0,None))*1.0,.9,50,.42),f)
        else:
            alb,th,sp,pw=p.material(*SLATE); p.over(p.light(alb*k,th,sp,pw),f)
        p.shade(np.clip(f-cv2.GaussianBlur(p.shift(f,5,8),(0,0),6*K),0,1)*f,.75)      # the rim stands above the face
        if n=='lock':
            p.putty(p.drawn(lambda d,k:(d.arc([98*k,76*k,142*k,124*k],180,360,fill=255,width=round(11*k)),d.rectangle([98*k,98*k,109*k,116*k],fill=255),d.rectangle([131*k,98*k,142*k,116*k],fill=255),rr(d,k,86,112,68,50,11))),'#a9a493')
            q=np.maximum(p.disc(120,133,7),p.drawn(lambda d,k:d.polygon([(117*k,133*k),(123*k,133*k),(126*k,151*k),(114*k,151*k)],fill=255))); p.over(hexc('#1c1712'),q)
        p.save('node-'+n)
@piece
def flasks():   # the ten bottles of the potion shelf: a half-width for each height, blown glass, liquid, cork
    S=[('#e3173e',lambda t:np.sqrt(np.clip(1-(2*t-1)**2,0,1))*62),('#1673f0',lambda t:18+50*t**1.1),('#0ea653',lambda t:52+0*t),('#ffb000',lambda t:62*np.sin(np.pi*np.clip(.12+t*.8,0,1))**.6),
       ('#9a35dd',lambda t:34+26*np.cos(t*2*np.pi*1.5)**2),('#ff5f0d',lambda t:64-34*t),('#12c4d4',lambda t:np.where(t<.45,38*np.sqrt(np.clip(1-(t/.45*2-1)**2,.12,1)),60*np.sqrt(np.clip(1-((t-.45)/.55*2-1)**2,.05,1)))),
       ('#ff4fae',lambda t:64*np.clip(np.sin(np.pi*(.25+.75*t)),0,1)**.8+4),('#8ed81f',lambda t:40+20*t**3),('#f4e9c8',lambda t:64*np.clip(1-np.abs(2*t-1),0,1)**.8+6)]
    for i,(c,f) in enumerate(S):
        p=Piece(180,230,'flask'); top,bot=84,204; t=np.clip((p.yy-top)/(bot-top),0,1); half=np.maximum(f(t),17*np.exp(-((p.yy-top)/14)**2)); X=np.abs(p.xx-84)
        body=np.clip((half-X)*K+.5,0,1)*np.clip((p.yy-top)*K+.5,0,1)*np.clip((bot-p.yy)*K+.5,0,1); body=np.clip((cv2.GaussianBlur(body,(0,0),5*K)-.5)*7+.5,0,1); neck=p.rrect(68,46,32,52,6); m=np.maximum(body,neck)
        p.shadow(m,8,12,8,.6); p.over(hexc('#0b1d22'),np.clip(p.shift(m,0,3),0,1))
        dome=p.puff(m); glass=p.light(p.solid('#9fc6c8')*.55,dome*1.2,.9,40); p.over(glass,m)
        liq=np.clip((cv2.erode(m,np.ones((9,9)))) *np.clip((p.yy-112-2*np.sin(p.xx/9))*K+.5,0,1),0,1); b=np.zeros_like(m)
        for _ in range(9): b=np.maximum(b,p.disc(84+p.rng.uniform(-32,32),p.rng.uniform(126,192),p.rng.uniform(2,5)))
        col=p.solid(c)*(.75+.45*p.noise(34)[...,None]); p.over(p.light(col,dome*1.2,.95,45,.5),cv2.GaussianBlur(liq,(0,0),1)); p.over(np.ones(3,np.float32),b*liq*.35)
        p.over(np.ones(3,np.float32),cv2.GaussianBlur(np.clip(p.shift(m,7,5)*(1-p.shift(m,13,8)),0,1)*cv2.erode(m,np.ones((7,7))),(0,0),1.6*K)*.55)
        lip=p.rrect(62,52,44,13,6); p.over(p.light(p.solid('#b8d8d8'),p.bevel(lip,6)*1.5,.9,30),lip)
        cork=p.rrect(69,24,30,32,7); p.shadow(cork,2,3,2,.5); p.over(p.light(p.solid('#b07a42')*(.7+.6*p.noise(5)[...,None]),p.bevel(cork,9)*1.3+p.noise(4)*3,.1,12),cork)
        p.save(f'flask{i+1}')
    for n,g in (('shelf',0),):
        p=Piece(270,280,n); p.slab(p.disc(122,122,84),18); p.carve(54,54,136,136,68,13,9,9,5,.3)
        m=np.maximum(p.disc(122,136,32),p.rrect(112,84,20,34,4)); p.shadow(m,4,6,4,.6); p.over(p.light(p.solid('#9a35dd')*(.8+.4*p.noise(20)[...,None]),p.puff(m)*1.2,.95,40,.5),m)
        k=p.rrect(109,76,26,15,5); p.over(p.light(p.solid('#c08a50'),p.bevel(k,7),.2,12),k); p.over(np.ones(3,np.float32),p.disc(110,125,6)*.8); p.save('btn-'+n)
if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True); 
    for k in (sys.argv[1:] or P): P[k]()
