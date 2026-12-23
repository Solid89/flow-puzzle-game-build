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
def board10(): board5(10)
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
       ('#ff4fae',lambda t:64*np.clip(np.sin(np.pi*(.25+.75*t)),0,1)**.8+4),('#8ed81f',lambda t:40+20*t**3),('#f4e9c8',lambda t:64*np.clip(1-np.abs(2*t-1),0,1)**.8+6),
       ('#8c1030',lambda t:22+42*np.abs(2*t-1)**1.3),('#0b9c8a',lambda t:20+46/(1+np.exp(-(t-.45)*14))),('#3034c4',lambda t:30+0*t),('#ff9e7a',lambda t:64*np.sqrt(np.clip(np.sin(np.pi*np.clip(t*.86+.02,0,1)),0,1))*(.45+.55*t)),('#7df0bd',lambda t:28+34*np.clip(np.sin(t*2*np.pi*2-.6),0,1)**.7),
       ('#c4d2e2',lambda t:np.interp(t,[0,.28,.72,1],[24,60,60,24])),('#d61fb4',lambda t:np.where(t<.5,50*np.sqrt(np.clip(1-(t/.5*2-1)**2,.08,1)),50*np.sqrt(np.clip(1-((t-.5)/.5*2-1)**2,.08,1)))),('#f2ee2e',lambda t:np.interp(t,[0,.5,.52,1],[22,34,62,62])),('#ff3a12',lambda t:10+56*np.sin(np.pi*np.clip(t,0,1)**1.7*.72)),('#c99a12',lambda t:np.interp(t,[0,.2,.4,.6,.8,1],[30,58,38,58,38,62]))]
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
# ---------- the garden ----------
def part(p,m,c,r=14,spec=.45,pw=26,h=1.5,sh=.5,rough=2):   # one rounded piece of a plant
    p.shadow(m,5,8,6,sh); p.over(hexc(c)*.3,np.clip(p.shift(m,0,3),0,1))
    p.over(p.light(p.solid(c)*(.8+.35*p.noise(26)[...,None]),p.bevel(m,r)*h+p.noise(6)*rough,spec,pw),m)
def leaf(p,x,y,a,l,w,c,spec=.3):   # a pointed leaf from (x,y) towards angle a, with a midrib
    a=np.radians(a); u=np.array([np.cos(a),np.sin(a)]); v=np.array([-u[1],u[0]]); t=np.linspace(0,1,24); b=np.array([x,y])
    s=np.sin(np.pi*t**.8)*w/2; L=[b+u*l*i+v*j for i,j in zip(t,s)]+[b+u*l*i-v*j for i,j in zip(t[::-1],s[::-1])]
    part(p,p.drawn(lambda d,q:d.polygon([tuple(z*q) for z in L],fill=255)),c,w*.45,spec)
    p.shade(p.drawn(lambda d,q:d.line([tuple(b*q),tuple((b+u*l*.85)*q)],fill=255,width=round(2.2*q))),.4)
def ell(p,x,y,a,rx,ry): c,s=np.cos(np.radians(a)),np.sin(np.radians(a)); X=(p.xx-x)*c+(p.yy-y)*s; Y=-(p.xx-x)*s+(p.yy-y)*c; return np.clip((1-np.hypot(X/rx,Y/ry))*min(rx,ry)*K+.5,0,1)
def stem(p,pts,w=11,c='#3f8a2c'): part(p,p.drawn(lambda d,q:(d.line([(x*q,y*q) for x,y in pts],fill=255,width=round(w*q),joint='curve'),[d.ellipse([(x-w/2)*q,(y-w/2)*q,(x+w/2)*q,(y+w/2)*q],fill=255) for x,y in pts])),c,w/2,.25)
def ball(p,x,y,r,c): part(p,p.disc(x,y,r),c,r,.9,40,1.1,rough=.6)
def shine(p,x,y,r): p.over(np.ones(3,np.float32),ell(p,x-r*.35,y-r*.42,-40,r*.27,r*.15)*.8)
G='#4c9a30'; X,Y=150,190          # foot of a plant in its 300x260 picture
def petals(p,x,y,c,mid,n,r,w,off=0):
    for i in range(n): a=360/n*i+off; t=np.radians(a); part(p,ell(p,x+np.cos(t)*r,y+np.sin(t)*r*.9,a,r*.86,w),c,w,.5)
    ball(p,x,y,r*.5,mid)
def base(p,n=5,l=62,c=G):
    for i in range(n): a=-168+i*156/(n-1); leaf(p,X,Y+4,a+(8 if a<-90 else -8),l,25,c)
def f_sun(p): stem(p,[(X,Y),(X-3,140),(X,88)]); base(p); petals(p,X,86,'#ffb412','#8a4312',11,41,14)
def f_moon(p): stem(p,[(X,Y),(X+4,130),(X,92)]); base(p); petals(p,X,90,'#9a3fe0','#ffd23c',6,36,22,30)
def f_rose(p):
    stem(p,[(X,Y),(X,100)]); base(p,5,66)
    for k,(n,r,w) in enumerate(((6,34,25),(5,20,20),(3,9,14))):
        for i in range(n): a=360/n*i+k*31; t=np.radians(a); part(p,ell(p,X+np.cos(t)*r,94+np.sin(t)*r*.92,a+90,w*1.15,w*.8),('#e8488f','#f0609f','#f884b4')[k],w,.45)
def caps(p,L):
    for x,y,r,h in L:
        part(p,p.rrect(x-r*.3,y,r*.6,h,r*.28),'#f1dfc0',r*.3,.25); part(p,ell(p,x,y,0,r,r*.78)*np.clip((y+r*.34-p.yy)*K*.5+.5,0,1),'#e02a3c',r*.8,.7,34)
        for dx,dy,s in ((-.45,-.05,.15),(.02,-.4,.19),(.48,-.02,.14),(-.05,.06,.12)): part(p,p.disc(x+dx*r,y+dy*r,r*s),'#fff3da',r*s,.3,sh=.2)
def f_caps(p): caps(p,((108,150,31,46),(196,158,26,36),(152,112,47,78)))
def bush(p,k): 
    for i,(x,y,r) in enumerate(((105,160,38),(196,160,38),(118,112,40),(184,114,40),(150,140,48),(150,88,34))): part(p,p.disc(X+(x-X)*k,Y+(y-Y)*k,r*k),('#2f7a34','#3b8c3a')[i%2],r*.8*k,.2,rough=26)
def f_berry(p):
    bush(p,1)
    for x,y in ((100,150),(130,100),(168,82),(196,118),(150,136),(205,166),(118,176),(170,170)): ball(p,x,y,12,'#2b7bf2')
def f_bubble(p):
    B=((104,104,25),(196,96,28),(150,66,33),(84,148,17),(214,146,19))
    for x,y,r in B: stem(p,[(X,Y),((X+x)/2+(x-X)*.12,(Y+y)/2),(x,y)],7,'#2b8a7a')
    base(p,5,54,'#2f9a78')
    for x,y,r in B: ball(p,x,y,r,'#17c6cf'); shine(p,x,y,r)
def f_bells(p):
    t=np.linspace(0,1,14); arc=lambda g:[(X+g*(4+78*u**1.5),Y-128*np.sin(u*2.0)) for u in t]
    for g in (-1,1): stem(p,arc(g),8)
    base(p,5,60)
    for g,u,z in ((-1,.55,1),(1,.5,1),(-1,1,1.05),(1,.97,1.1)):
        x,y=X+g*(4+78*u**1.5),Y-128*np.sin(u*2.0)+6; w=20*z; h=44*z
        H=[(0,.25),(.12,.55),(.4,.72),(.75,.85),(1,1.12)]; part(p,p.drawn(lambda d,q:d.polygon([((x+w*b)*q,(y+h*a)*q) for a,b in H]+[((x-w*b)*q,(y+h*a)*q) for a,b in H[::-1]],fill=255)),'#4b5cf5',w*.8,.6); ball(p,x,y+h*1.02,5.5*z,'#ffd23c')
def f_tulip(p):
    for x,y,z in ((104,118,.86),(198,112,.9),(150,82,1.12)):
        stem(p,[(X+(x-X)*.15,Y),(X+(x-X)*.8,(Y+y)/2+14),(x,y+16)],9)
        for dx,a,c in ((-15,-14,'#ff6a1f'),(15,14,'#ff6a1f'),(0,0,'#ff9140')): part(p,ell(p,x+dx*z,y,a+90,33*z,16*z),c,15*z,.5)
    base(p,4,58)
def curl(p,x0,y0,x,y,r,g,c,w):
    t=np.linspace(0,1,46); a=np.pi/2+g*(t*4.1*np.pi/1.55); q=r*(1-t*.82); S=[(x+g*r*0+q_*np.cos(b)*g*g,y+q_*np.sin(b)) for q_,b in zip(q,a)]; stem(p,[(x0,y0),((x0+x)/2+g*3,(y0+S[0][1])/2+6),*S],w,c); ball(p,*S[-1],w*.72,'#e7ff7a')
def f_fern(p):
    curl(p,X,Y,98,122,25,1,'#6fae1f',9); curl(p,X,Y,204,116,27,-1,'#6fae1f',9); curl(p,X,Y,150,74,33,1,'#8ccf2b',11); base(p,5,50,'#5f9f22')
def f_star(p):
    stem(p,[(X,Y),(X-4,135),(X,92)]); base(p)
    for n,l,w,c,o in ((5,66,32,'#8fd0ff',-90),(5,46,26,'#f4fbff',-54)):
        for i in range(n): leaf(p,X,88,360/n*i+o,l,w,c,.6)
    ball(p,X,88,13,'#ffd23c')
def cactus(p,k):
    def pad(x,y,rx,ry):
        x,y,rx,ry=X+(x-X)*k,Y+(y-Y)*k,rx*k,ry*k; m=ell(p,x,y,0,rx,ry); part(p,m,'#2fa05a',rx*.9,.35,rough=1)
        for i in (-.55,0,.55):
            p.shade(np.clip(1-np.abs(p.xx-x-i*rx*np.sqrt(np.clip(1-((p.yy-y)/ry)**2,0,1)))/2.4,0,1)*m,.35)
        for i in (-.3,.3):
            for j in np.arange(-.7,.8,.28): p.over(hexc('#fff3da'),p.disc(x+i*rx*np.sqrt(max(0,1-j*j)),y+j*ry,2.1)*m)
    pad(100,146,19,30); pad(199,138,20,34); pad(150,136,38,60)
def f_cactus(p):
    cactus(p,1)
    for x,y,r in ((150,72,17),(199,102,10),(100,114,9)): petals(p,x,y,'#ff5fae','#ffe07a',7,r,r*.45)
def f_tree(p):
    stem(p,[(X,Y+6),(X-3,150),(X,112)],24,'#8a5226'); stem(p,[(X,150),(112,112)],12,'#8a5226'); stem(p,[(X,142),(190,106)],12,'#8a5226')
    for i,(x,y,r) in enumerate(((94,104,34),(206,102,35),(118,66,36),(184,64,36),(150,92,40),(150,42,32))): part(p,p.disc(x,y,r),('#e59a12','#ffc02e')[i%2],r*.8,.75,26,rough=24)
    for x,y,c in ((88,112,'#e3173e'),(122,58,'#12c4d4'),(152,98,'#9a35dd'),(184,72,'#0ea653'),(212,108,'#ff4fae'),(152,34,'#1673f0')): ball(p,x,y,12,c); shine(p,x,y,12)
def bud(c):
    def f(p): stem(p,[(X,Y),(X+2,116)]); base(p,4,52); part(p,ell(p,X+2,104,90,30,19),c,19,.5); leaf(p,X+2,130,-125,42,20,G); leaf(p,X+2,130,-55,42,20,G)
    return f
def b_tree(p):
    stem(p,[(X,Y),(X-2,150),(X,108)],11,'#8a5226')
    for a,y in ((-150,146),(-30,140),(-140,122),(-40,118),(-90,112)): leaf(p,X,y,a,40,24,'#f0a91c',.6)
# in the order their seeds are won; the last one is the rare one
PLANTS=[(f_sun,bud('#ffb412')),(f_caps,lambda p:caps(p,((128,166,20,24),(172,158,25,32)))),(f_moon,bud('#9a3fe0')),(f_berry,lambda p:bush(p,.68)),(f_tulip,bud('#ff7a2a')),(f_bubble,bud('#17c6cf')),
  (f_rose,bud('#f0609f')),(f_fern,lambda p:(curl(p,X,Y,150,128,24,1,'#8ccf2b',10),base(p,4,46,'#5f9f22'))),(f_bells,bud('#4b5cf5')),(f_cactus,lambda p:cactus(p,.62)),(f_star,bud('#cfeaff')),(f_tree,b_tree)]
@piece
def plants():
    for i,(full,half) in enumerate(PLANTS):
        for n,f in (('plant',full),('bud',half)): p=Piece(300,260,f'{n}{i}'); f(p); p.save(f'{n}{i+1}')
    p=Piece(300,260,'sprout'); stem(p,[(X,Y),(X,158)],9,'#6abf3a'); leaf(p,X,160,-150,44,25,'#74c93f'); leaf(p,X,160,-30,44,25,'#74c93f'); p.save('sprout')
@piece
def garden():   # mossy ground with twelve stone-ringed beds: centres (158+278c, 196+272r); the gold one is for the rare plant
    W,H=872,1154; p=Piece(W,H,'garden'); g=p.noise(110,oct=5); f=p.noise(4,oct=3); rg=np.random.default_rng(4); C=[(158+c*278,196+r*272) for r in range(4) for c in range(3)]
    p.over(p.light(mix('#1c3a18','#5f9434',np.clip((g-.3)*1.5+(f-.5)*.9+.1,0,1)),g*26+f*9,.05,12),np.ones((p.H,p.W),np.float32))
    for i,(x,y) in enumerate(C):
        gold=i==2; o=p.disc(x,y,112); p.shadow(o,4,9,9,.6)
        for k in range(15):
            a=360/15*k+i*7; r=99; m=ell(p,x+np.cos(np.radians(a))*r,y+np.sin(np.radians(a))*r,a+90,22+rg.uniform(-2,2),16+rg.uniform(-2,2)); part(p,m,'#dba53c' if gold else ('#8d9398','#767f86','#9fa29c')[rg.integers(3)],14,.8 if gold else .15,24,1.6,.55,5)
        s=p.disc(x,y,84); n1=p.noise(16,oct=4); p.over(p.light(mix('#1d0f08','#5b3519',np.clip((n1-.3)*1.7,0,1)),n1*22+p.noise(5)*5,.04,10),s); p.shade(np.clip(s-cv2.GaussianBlur(p.shift(s,7,11),(0,0),8*K),0,1)*s,.7)
        m=np.exp(-(((p.xx-x)/52)**2+((p.yy-y-22)/34)**2)**2); p.over(np.clip(p.rgb*1.22,0,1),m*.6)
    for _ in range(34):
        x,y=rg.uniform(20,W-20),rg.uniform(20,H-20)
        if min(np.hypot(x-a,y-b) for a,b in C)<131: continue
        c=('#fff3da','#ffd23c','#f884b4','#b98cf5')[rg.integers(4)]
        for k in range(5): part(p,p.disc(x+np.cos(k*1.257)*7,y+np.sin(k*1.257)*7,5),c,5,.2,sh=.3)
        ball(p,x,y,4,'#e09a1c')
    p.save('garden',80)
def drop(p,x=122,y=134): part(p,np.maximum(p.disc(x,y,29),p.drawn(lambda d,q:d.polygon([(x*q,(y-56)*q),((x+26)*q,(y-12)*q),((x-26)*q,(y-12)*q)],fill=255))),'#2f9bff',29,.95,34); p.over(np.ones(3,np.float32),ell(p,x-12,y-2,70,11,4.5)*.75)
def seeds(p):
    for x,y,a in ((104,132,-60),(142,132,60),(122,108,90)): part(p,ell(p,x,y,a,23,14),'#c98436',14,.5); p.shade(ell(p,x,y,a,17,1.8),.4)
def coin(p,x,y,r):   # polished gold: thick ridged edge, raised rim, and a star struck into the middle
    o=p.disc(x,y,r); d=np.hypot(p.xx-x,p.yy-y); a=np.arctan2(p.yy-y,p.xx-x); p.shadow(o,5,9,5,.6)
    for dz in range(8,0,-1): p.over(hexc('#a86a08')*(.55+.45*(np.sin(a*44)>0))[...,None],p.shift(o,0,dz))
    star=p.drawn(lambda D,q:D.polygon([((x+R*np.cos(t))*q,(y+R*np.sin(t))*q) for k in range(10) for R,t in [((r*.56 if k%2==0 else r*.25),np.pi*(k/5-.5))]],fill=255))
    rim=np.sqrt(np.clip(1-((d-r*.88)/(r*.12))**2,0,1))*r*.13; h=rim+p.bevel(star,r*.2)*1.1
    face=mix('#ffb80a','#ffe25a',np.clip(.5-(p.xx-x+p.yy-y)/(2.4*r),0,1)); lit=p.light(face,h,.75,24,.62); p.over(lit,o)
    p.shade(np.clip(1-np.abs(d-r*.74)/2.2,0,1)*o,.32); p.shade(np.clip(cv2.GaussianBlur(p.shift(star,2,3),(0,0),1.6*K)-star,0,1),.5)
    g=np.clip(1-np.abs((p.xx-x)+(p.yy-y)*.6+r*.42)/(r*.13),0,1)*np.clip((r*.72-d)*K,0,1); p.over(np.ones(3,np.float32),cv2.GaussianBlur(g.astype(np.float32),(0,0),1.5)*.42)   # a glint across the metal
def coins(p): coin(p,103,107,33); coin(p,138,133,38)
def chest(p):
    b=p.rrect(80,118,84,48,8); l=p.rrect(76,84,92,40,18); part(p,b,'#8a4a1e',10,.2,rough=5); part(p,l,'#a65a26',18,.3,rough=5)
    for x in (92,142): part(p,p.rrect(x,84,11,82,3),'#e0a83a',5,.9,30,sh=.25)
    part(p,p.rrect(76,113,92,10,4),'#e0a83a',5,.9,30,sh=.25); part(p,p.rrect(111,107,22,28,6),'#ffd04a',8,.9,30); p.shade(p.disc(122,121,4.5),.85)
@piece
def gifts():
    for n,f in (('water',drop),('seeds',seeds),('coins',coins),('chest',chest)): p=Piece(244,244,n); f(p); p.save('gift-'+n)
    def small(p): stem(p,[(122,150),(122,118)],9,'#6abf3a'); leaf(p,122,120,-150,40,24,'#74c93f'); leaf(p,122,120,-30,40,24,'#74c93f'); part(p,ell(p,122,154,0,32,11),'#6b3f1d',11,.1)
    for n,f in (('water',drop),('seeds',seeds),('garden',small)): p=Piece(270,280,n); p.slab(p.disc(122,122,84),18); p.carve(54,54,136,136,68,13,9,9,5,.3); f(p); p.save('btn-'+n)
@piece
def speaker():
    cone=lambda d,k:d.polygon([(26*k,48*k),(42*k,48*k),(62*k,29*k),(62*k,91*k),(42*k,72*k),(26*k,72*k)],fill=255)
    def on(d,k): cone(d,k); [d.arc([(62-r)*k,(60-r)*k,(62+r)*k,(60+r)*k],-48,48,fill=255,width=round(8*k)) for r in (24,41)]
    def off(d,k): cone(d,k); [d.line([(76*k,y*k),(98*k,(120-y)*k)],fill=255,width=round(9*k)) for y in (48,72)]
    for n,f in (('sound',on),('mute',off)): p=Piece(120,120,n); p.putty(p.drawn(f),soft=1.4,edge=2.4,tall=3); p.save('icon-'+n)
if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True); 
    for k in (sys.argv[1:] or P): P[k]()
