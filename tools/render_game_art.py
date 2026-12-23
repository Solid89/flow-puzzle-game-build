"""Pre-renders the Potion Works game pieces with the same materials and lighting as tex/render2.py.
Every length is in the 1000-wide design units of art/screens; K is how many real pixels one unit gets.
Run from the project root: python3 tools/render_game_art.py [piece ...]   -> game/art/*.webp"""
import os,sys,zlib,numpy as np,cv2
from pathlib import Path
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from PIL import Image,ImageDraw
OUT=Path(__file__).resolve().parent.parent/'game/art'; K=1.3
LD=np.array([-.5,-.65,.57],np.float32); LD/=np.linalg.norm(LD)
HV=LD+[0,0,1]; HV=(HV/np.linalg.norm(HV)).astype(np.float32)
WOOD=('wood','#3b1d0c','#9a5a2a'); SLATE=('stone','#0f2a30','#35636b'); RIM='#c98a3c'; IVORY='#fff6dc'; FLOOR=('wood','#24120a','#5a3218'); DONE='#7f2bc0'
WN=os.environ.get('W','')        # W=2 draws the same pieces for Tiny Railway, in oak and grass, saved as name-2.webp; W=3 for Prism Caves, in purple rock
W2=WN=='2'
if W2: WOOD=('wood','#8a5524','#dca45e'); SLATE=('felt','#2f6b25','#79b948'); RIM='#c58a48'; FLOOR=('wood','#4a2a10','#8a5626'); DONE='#d0202c'
if WN=='3': WOOD=('stone','#2a2040','#8273a6'); SLATE=('stone','#1d1732','#54487a'); RIM='#c9b8ee'; FLOOR=('stone','#171226','#3c3158'); DONE='#128fa6'
_M={'4':(('ice','#7fb6dc','#e4f6ff'),('ice','#2f79a8','#a4dcf2'),'#e8f6ff',('ice','#1d4a68','#3f83ab'),'#1b7fd0'),'5':(('metal','#303a5a','#aab6d8'),('metal','#0c1228','#2c3862'),'#c8d2f0',('metal','#10152a','#2c3660'),'#3346e0'),
 '6':(('stone','#4c4a42','#a7a394'),('moss','#17301a','#5d8a34'),'#d9a441',('stone','#23221d','#55534a'),'#8a2f9c'),'7':(('felt','#c9b995','#fff3d6'),('felt','#4f94cf','#a8d8f5'),'#f4e2b8',('felt','#6b5d42','#a89874'),'#e0603a'),
 '8':(('metal','#1d1715','#6f625c'),('lava','#1a1211','#4c3a36'),'#8d8078',('metal','#0e0b0a','#352e2b'),'#c93a12'),'9':(('sand','#b98f55','#f6dca6'),('sand','#0a5570','#2c97a6'),'#f0cf94',('sand','#5c4322','#96733f'),'#e0506a'),
 '10':(('metal','#6b4612','#f0c96c'),('metal','#23262c','#6d737e'),'#e6bd62',('metal','#2c1c06','#7a5a26'),'#0e8a7c')}   # worlds 4 to 10, as in tex/screens.py; their other pieces are in render_worlds.py
if WN in _M: WOOD,SLATE,RIM,FLOOR,DONE=_M[WN]
COLORS=['#e3173e','#1673f0','#0ea653','#ffb000','#9a35dd','#ff5f0d','#12c4d4','#ff4fae']
def hexc(c): return np.array([int(c[i:i+2],16) for i in (1,3,5)],np.float32)/255
def mix(a,b,t): t=t[...,None]; return hexc(a)*(1-t)+hexc(b)*t
class Piece:
    """a transparent picture: rgb is premultiplied, a is coverage"""
    def __init__(s,w,h,seed):
        s.plain=False; s.w,s.h=w,h; s.W,s.H=round(w*K),round(h*K); s.rng=np.random.default_rng(zlib.crc32(seed.encode()))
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
        # the other worlds, as in tex/render2.py
        if kind=='enamel': g=s.noise(150); return mix(a,b,np.clip(g*1.1-.05,0,1)),g*4+s.noise(9),.75,45
        if kind=='metal': br=s.noise(240,2,3); return mix(a,b,np.clip((br-.5)*2.2+s.noise(200)*.7,0,1)),br*1.2,.55,22
        if kind=='felt': f=s.noise(3,oct=2); return mix(a,b,np.clip((f-.5)*1.8+s.noise(90)*.9-.2,0,1)),f*3.2,0,5
        if kind=='sand': f=s.noise(3,oct=2); r=np.sin((s.yy*.8+s.xx*.25+s.noise(180)*150)/13)*.5+.5; return mix(a,b,np.clip((f-.5)*1.6+r*.5+.15,0,1)),f*2.5+r*5,.06,8
        if kind=='moss': n=s.noise(45,oct=5); f=s.noise(6,oct=3); return mix(a,b,np.clip((n-.35)*3+(f-.5),0,1)),n*14+f*6,.05,8
        if kind=='lava':
            e=s.voro(70); cr=np.clip(1-e/8,0,1); n=s.noise(30,oct=5); g=cv2.GaussianBlur(cr,(0,0),4*K)
            return mix(a,b,n)+cr[...,None]*hexc('#ff7a1a')*1.9+g[...,None]*hexc('#ff4a0a')*.7,np.clip(e/22,0,1)*12+n*7,.12,14
        if kind=='ice':
            n=s.noise(130,oct=5); cr=np.clip(1-s.voro(30)/3,0,1); w=s.rng
            sc=s.drawn(lambda d,k:[d.line([(x*k,y*k),((x+u)*k,(y+v)*k)],fill=int(c),width=round(1.2*k)) for x,y,u,v,c in zip(w.uniform(0,s.w,160),w.uniform(0,s.h,160),w.uniform(-80,80,160),w.uniform(-30,30,160),w.uniform(40,255,160))])
            return np.clip(mix(a,b,np.clip((n-.3)*2.2,0,1))+(sc*.35+cr*.35)[...,None],0,1),n*9+s.noise(14)*3,.75,60
    def slab(s,m,depth=14,rad=20,mat=WOOD):
        alb,th,sp,pw=s.material(*mat); s.shadow(m,8,depth+14,10,.5)
        for dz in range(depth,0,-1): s.over(alb*.32,s.shift(m,0,dz))
        s.over(s.light(alb,s.bevel(m,rad)+th,sp,pw),m); s.wood=alb
    def sink(s,m,k=.6):       # simple dark bed (under the valves)
        s.shade(m,k); lip=np.clip(m-cv2.GaussianBlur(s.shift(m,5,8),(0,0),5*K),0,1); s.shade(lip*m,.6)
    def facing(s,alb,nx,ny,nz,amb,spec=0,pw=30):   # light a surface whose direction we already know
        L=np.sqrt(nx*nx+ny*ny+nz*nz); d=(nx*LD[0]+ny*LD[1]+nz*LD[2])/L; h=(nx*HV[0]+ny*HV[1]+nz*HV[2])/L
        return np.clip(alb*(amb+(1-amb)*1.5*np.clip(d,0,1))[...,None]+(spec*np.clip(h,0,1)**pw)[...,None],0,1)
    def carve(s,x,y,w,h,r,top=18,side=11,bottom=12,lip=6,dark=.2,floor=FLOOR):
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
        if WN: name+='' if s.plain else '-'+WN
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
    p=Piece(1110,1170,f'board{n}'); O,S=80,840; b=p.rrect(O-42,O-42,S+84,S+84,60); p.shadow(b,24,40,24,.65); alb,th,sp,pw=p.material(*WOOD)
    for dz in range(12,0,-1): p.over(alb*(.34+.2*(1-dz/12)),p.shift(b,0,dz))
    p.over(p.light(alb,p.bevel(b,26)+th,sp,pw),b); p.wood=alb; p.carve(O-14,O-14,S+28,S+28,34,18,13,13,6,.2); well=p.rrect(O-14,O-14,S+28,S+28,34)
    c=S/n; t=np.zeros((p.H,p.W),np.float32)
    for j in range(n):
        for i in range(n): t=np.maximum(t,p.rrect(O+i*c+6,O+j*c+6,c-12,c-12,c*.16))
    alb,th,sp,pw=p.material(*SLATE); p.shadow(t,5,9,4,.5); p.over(p.light(alb,p.bevel(t,13)+th,sp,pw),t)
    p.shade(cv2.GaussianBlur(p.shift(1-well,13,20),(0,0),8*K)*well,.6); p.save(f'board{n}',62 if WN else 86)   # the frame is taller, so it shades the first tiles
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
    w=30; roll=lambda x:np.concatenate([x[H-w:H],x[:H],x[:w]]); q=Piece(872,1080,'slate'); q.over(p.light(roll(alb)*.71,roll(th),sp,pw)[w:w+H],np.ones((H,q.W),np.float32)); q.save('slate',50 if WN else 84)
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
            p.over(p.light(p.solid('#17a650' if n=='now' else DONE)*(.85+.3*p.noise(30)[...,None]),np.sqrt(np.clip(110**2-d*d,0,None))*1.0,.9,50,.42),f)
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
def f_berry(p,c='#2b7bf2'):
    bush(p,1)
    for x,y in ((100,150),(130,100),(168,82),(196,118),(150,136),(205,166),(118,176),(170,170)): ball(p,x,y,12,c)
def f_bubble(p,c='#17c6cf'):
    B=((104,104,25),(196,96,28),(150,66,33),(84,148,17),(214,146,19))
    for x,y,r in B: stem(p,[(X,Y),((X+x)/2+(x-X)*.12,(Y+y)/2),(x,y)],7,'#2b8a7a')
    base(p,5,54,'#2f9a78')
    for x,y,r in B: ball(p,x,y,r,c); shine(p,x,y,r)
def f_bells(p,c='#4b5cf5'):
    t=np.linspace(0,1,14); arc=lambda g:[(X+g*(4+78*u**1.5),Y-128*np.sin(u*2.0)) for u in t]
    for g in (-1,1): stem(p,arc(g),8)
    base(p,5,60)
    for g,u,z in ((-1,.55,1),(1,.5,1),(-1,1,1.05),(1,.97,1.1)):
        x,y=X+g*(4+78*u**1.5),Y-128*np.sin(u*2.0)+6; w=20*z; h=44*z
        H=[(0,.25),(.12,.55),(.4,.72),(.75,.85),(1,1.12)]; part(p,p.drawn(lambda d,q:d.polygon([((x+w*b)*q,(y+h*a)*q) for a,b in H]+[((x-w*b)*q,(y+h*a)*q) for a,b in H[::-1]],fill=255)),c,w*.8,.6); ball(p,x,y+h*1.02,5.5*z,'#ffd23c')
def f_tulip(p,c1='#ff6a1f',c2='#ff9140'):
    for x,y,z in ((104,118,.86),(198,112,.9),(150,82,1.12)):
        stem(p,[(X+(x-X)*.15,Y),(X+(x-X)*.8,(Y+y)/2+14),(x,y+16)],9)
        for dx,a,c in ((-15,-14,c1),(15,14,c1),(0,0,c2)): part(p,ell(p,x+dx*z,y,a+90,33*z,16*z),c,15*z,.5)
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
def garden(): [ground(k) for k in SEASON if k in ('','-spring','-autumn','-winter')]
SEASON={'':('#1c3a18','#5f9434'),'-spring':('#2c6420','#93d052'),'-autumn':('#4a3412','#b98528'),'-winter':('#86a3c2','#f8fcff'),
    # the summer ground of worlds 4 to 10: frost, moon dust, deep moss, cloud, ash, sand, copper filings
    '-w4':('#4f86a4','#cfeaf2'),'-w5':('#1d1c4a','#6a64b8'),'-w6':('#0f2c26','#3f7a58'),'-w7':('#8fb4dc','#fffaf4'),'-w8':('#1c1614','#6a564e'),'-w9':('#a9803e','#f2d69a'),'-w10':('#4a2e12','#b07a3c')}
BLOOMS={'-w4':('#ffffff','#a8e0ff','#d8ccff','#ffd8ea'),'-w5':('#ffe45a','#5af0ff','#ff8ae0','#ffffff'),'-w6':('#ffb52e','#ff7a4a','#c65cff','#ffe0a0'),'-w7':('#ff9ac0','#ffd23c','#8ac0ff','#ffb08a'),'-w8':('#ff5a1a','#ffb02e','#ff3a1a','#ffd86a'),'-w9':('#ff7a8a','#ffffff','#8a6cf0','#3ad0c0'),'-w10':('#ffd23c','#c8d0dc','#ff8a4a','#5ac0c8')}
def ground(season):   # mossy ground with twelve stone-ringed beds: centres (158+278c, 196+272r); the gold one is for the rare plant
    W,H=872,1154; p=Piece(W,H,'garden'); g=p.noise(110,oct=5); f=p.noise(4,oct=3); rg=np.random.default_rng(4); C=[(158+c*278,196+r*272) for r in range(4) for c in range(3)]
    p.over(p.light(mix(*SEASON[season],np.clip((g-.3)*1.5+(f-.5)*.9+.1,0,1)),g*26+f*9,.05,12),np.ones((p.H,p.W),np.float32))
    for i,(x,y) in enumerate(C):
        gold=i==2; o=p.disc(x,y,112); p.shadow(o,4,9,9,.6)
        for k in range(15):
            a=360/15*k+i*7; r=99; m=ell(p,x+np.cos(np.radians(a))*r,y+np.sin(np.radians(a))*r,a+90,22+rg.uniform(-2,2),16+rg.uniform(-2,2)); part(p,m,'#dba53c' if gold else ('#8d9398','#767f86','#9fa29c')[rg.integers(3)],14,.8 if gold else .15,24,1.6,.55,5)
            if season=='-winter': part(p,ell(p,x+np.cos(np.radians(a))*r-2,y+np.sin(np.radians(a))*r-7,a+90,19,9),'#f4faff',8,.35,20,1.1,.25,3)
        s=p.disc(x,y,84); n1=p.noise(16,oct=4); p.over(p.light(mix('#1d0f08','#5b3519',np.clip((n1-.3)*1.7,0,1)),n1*22+p.noise(5)*5,.04,10),s); p.shade(np.clip(s-cv2.GaussianBlur(p.shift(s,7,11),(0,0),8*K),0,1)*s,.7)
        m=np.exp(-(((p.xx-x)/52)**2+((p.yy-y-22)/34)**2)**2); p.over(np.clip(p.rgb*1.22,0,1),m*.6)
    for _ in range({'':34,'-spring':110,'-autumn':120,'-winter':26}.get(season,34)):
        x,y=rg.uniform(20,W-20),rg.uniform(20,H-20)
        if min(np.hypot(x-a,y-b) for a,b in C)<131: continue
        if season=='-autumn': leaf(p,x,y,rg.uniform(0,360),rg.uniform(22,32),rg.uniform(13,18),('#d8451c','#f0a01e','#b5271c','#e8c23a')[rg.integers(4)]); continue
        if season=='-winter': [leaf(p,x,y,t,20,11,'#2f7a4a') for t in (200,340)]; [ball(p,x+a,y+b,5,'#d8202f') for a,b in ((-4,2),(5,2),(0,-5))]; continue
        c=BLOOMS.get(season,('#fff3da','#ffd23c','#f884b4','#b98cf5'))[rg.integers(4)]
        for k in range(5): part(p,p.disc(x+np.cos(k*1.257)*7,y+np.sin(k*1.257)*7,5),c,5,.2,sh=.3)
        ball(p,x,y,4,'#e09a1c')
    p.save('garden'+season,72)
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
# ---------- the map page of every world, in that world's own materials ----------
#      frame material                  rim       backdrop             specks in the backdrop
THEME={2:(('stone','#4f463c','#a39480'),'#c58a48',('#7ab8dd','#2f6d8f'),('#ffffff',26,60,.10)),3:(('stone','#2a2040','#7a6a9c'),'#b9a7e0',('#2c1b55','#08040f'),('#c79bff',70,5,.5)),
 4:(('ice','#7fb6dc','#e4f6ff'),'#e8f6ff',('#a9d6ee','#3d7ca9'),('#ffffff',150,5,.75)),5:(('metal','#303a5a','#aab6d8'),'#c8d2f0',('#1a2260','#02030c'),('#ffffff',190,2.6,.9)),
 6:(('stone','#4c4a42','#a7a394'),'#d9a441',('#4a1f52','#12081c'),('#ffcf6a',46,6,.55)),7:(('felt','#c9b995','#fff3d6'),'#f4e2b8',('#5a9be0','#f0b98a'),('#ffffff',30,75,.13)),
 8:(('metal','#1d1715','#6f625c'),'#8d8078',('#5a1708','#0c0302'),('#ff8a2a',110,3.4,.8)),9:(('sand','#b98f55','#f6dca6'),'#f0cf94',('#0f8fa3','#032a44'),('#c9fbff',60,9,.28)),
 10:(('metal','#6b4612','#f0c96c'),'#e6bd62',('#5a4020','#130c05'),('#ffd98a',40,4,.3))}
SIGNMAT={2:('enamel','#7d1518','#c22a26')}      # a red enamel station sign; every other sign is made of the frame's material
def stamp(p,w,h,x,y,fn,seed='s'):   # draw something small on its own and lay it on the big picture with its middle at (x,y)
    q=Piece(w,h,seed); fn(q); x0,y0=round((x-w/2)*K),round((y-h/2)*K); X0,Y0=max(0,x0),max(0,y0); X1,Y1=min(p.W,x0+q.W),min(p.H,y0+q.H)
    if X1<=X0 or Y1<=Y0: return
    a=q.a[Y0-y0:Y1-y0,X0-x0:X1-x0]; z=np.s_[Y0:Y1,X0:X1]; p.rgb[z]=p.rgb[z]*(1-a[...,None])+q.rgb[Y0-y0:Y1-y0,X0-x0:X1-x0]; p.a[z]=p.a[z]*(1-a)+a
def glow(p,m,c,blur,k): p.over(hexc(c),np.clip(cv2.GaussianBlur(m.astype(np.float32),(0,0),blur*K)*k,0,1))
def around(b,step,inset):     # evenly spaced places along the edge of a box, with the direction of the edge
    x,y,w,h=b; x+=inset; y+=inset; w-=2*inset; h-=2*inset; out=[]
    for ax,ay,dx,dy,L in ((x,y,1,0,w),(x+w,y,0,1,h),(x+w,y+h,-1,0,w),(x,y+h,0,-1,h)):
        n=max(1,round(L/step)); out+=[(ax+dx*L*(i+.5)/n,ay+dy*L*(i+.5)/n,dx) for i in range(n)]
    return out
def rivet(q,c): m=q.disc(q.w/2,q.h/2,8); q.shadow(m,2,3,2,.6); q.over(q.light(q.solid(c),q.bevel(m,8)*1.1,.9,30),m)
def shard(q,x,y,a,l,w,c):     # a pointed crystal with one bright and one dark side
    u=np.array([np.cos(np.radians(a)),np.sin(np.radians(a))]); v=np.array([-u[1],u[0]]); b=np.array([x,y]); P=[b-v*w*.38,b+u*l*.68-v*w*.5,b+u*l,b+u*l*.62+v*w*.5,b+v*w*.38]; mid=b+u*l*.55+v*w*.08
    poly=lambda Z:q.drawn(lambda d,k:d.polygon([tuple(z*k) for z in Z],fill=255)); m=poly(P); q.shadow(m,5,8,5,.5); q.over(hexc(c)*.62,m); q.over(np.clip(hexc(c)*1.05+.18,0,1),poly([P[0],P[1],P[2],mid])*.92); q.over(np.clip(hexc(c)*.5+.5,0,1),poly([P[1],P[2],mid])*.6)
    q.over(np.ones(3,np.float32),q.drawn(lambda d,k:d.line([tuple(P[0]*k),tuple(P[1]*k),tuple(P[2]*k)],fill=255,width=round(1.6*k)))*.7)
def cluster(q,flip=1):
    for a,l,w,c in ((-150,62,24,'#6a4df0'),(-30,58,24,'#e23fb4'),(-118,84,30,'#21b9e8'),(-62,78,28,'#ffb52e'),(-90,102,34,'#b04cff')): shard(q,80,118,a if flip>0 else -a,l,w,c)
def cog(q,R,c,n=12):
    x,y=q.w/2,q.h/2; T=[]
    for i in range(n):
        for f,rr_ in ((-.32,.8),(-.2,1),(.2,1),(.32,.8)): t=2*np.pi*(i+f)/n; T.append((x+R*rr_*np.cos(t),y+R*rr_*np.sin(t)))
    m=q.drawn(lambda d,k:d.polygon([(a*k,b*k) for a,b in T],fill=255)); hole=np.zeros_like(m)
    for i in range(5): t=2*np.pi*i/5; hole=np.maximum(hole,q.disc(x+R*.47*np.cos(t),y+R*.47*np.sin(t),R*.155))
    q.shadow(m,7,11,6,.6); q.over(hexc(c)*.3,q.shift(m,0,6)); alb,th,sp,pw=q.material('brass',c,'#ffe3a0'); q.over(q.light(alb,q.bevel(m,9)*1.2+th*.6,.8,28),m); q.shade(hole,.8); q.shade(np.clip(1-np.abs(np.hypot(q.xx-x,q.yy-y)-R*.7)/1.8,0,1),.4); ball(q,x,y,R*.2,'#c98436')
def lantern(q):
    m=ell(q,60,78,0,30,34); glow(q,m,'#ffae2e',16,.8); part(q,m,'#ffb63a',26,.6,30,.8); q.over(hexc('#fff3b0'),np.exp(-(((q.xx-60)/13)**2+((q.yy-82)/17)**2))*.9)
    for t in (-.62,0,.62): q.shade(np.clip(1-np.abs(q.xx-60-t*30*np.sqrt(np.clip(1-((q.yy-78)/34)**2,0,1)))/1.6,0,1)*m,.5)
    part(q,q.rrect(38,38,44,12,5),'#4a3a2c',5,.5); part(q,q.rrect(42,106,36,10,5),'#4a3a2c',5,.5); part(q,q.rrect(57,8,6,32,3),'#4a3a2c',3,.5)
def vine(q,f=1):
    pts=[(20+i*12,60+f*14*np.sin(i*.75)) for i in range(18)]; stem(q,pts,7,'#4d7a2a')
    for i in range(1,17,2): x,y=pts[i]; leaf(q,x,y,-60-30*(i%4),34,19,'#5c9a34'); leaf(q,x,y,55+25*(i%4),32,18,'#457d2b')
    for i in (4,11): petals(q,*pts[i],'#c67bf0','#ffd23c',5,9,5)
def cloud(q):
    m=np.zeros_like(q.a)
    for x,y,r in ((62,82,30),(98,60,40),(142,66,36),(176,86,27),(118,88,34)): m=np.maximum(m,q.disc(x,y,r))
    m=np.clip(m+q.rrect(40,84,160,34,17),0,1); m=np.clip((cv2.GaussianBlur(m,(0,0),2*K)-.5)*4+.5+(q.noise(4,oct=2)-.5)*.6,0,1)*(cv2.GaussianBlur(m,(0,0),2*K)>.3); part(q,m.astype(np.float32),'#f4f7fb',30,.02,8,1.0,.45,14)
def coral(q,c='#ff5a6e'):
    def grow(x,y,a,l,w,n):
        x2,y2=x+l*np.cos(a),y+l*np.sin(a); stem(q,[(x,y),(x2,y2)],w,c); ball(q,x2,y2,w*.62,c)
        if n: [grow(x2,y2,a+t,l*.76,w*.8,n-1) for t in (-.5,.42)]
    grow(80,142,-np.pi/2,38,15,3)
def starfish(q):
    m=q.drawn(lambda d,k:d.polygon([((50+(R*np.cos(t)))*k,(50+R*np.sin(t))*k) for i in range(10) for R,t in [((40 if i%2==0 else 17),np.pi*(i/5-.42))]],fill=255)); m=np.clip((cv2.GaussianBlur(m,(0,0),3.4*K)-.5)*7+.5,0,1); part(q,m,'#ff9a3c',14,.2,14,1.2,.5,7)
    for i in range(5):
        for z in (9,18,27): t=np.pi*(2*i/5-.42); q.over(hexc('#ffe2ac'),q.disc(50+z*np.cos(t),50+z*np.sin(t),2.5))
def shell(q):
    for i,a in enumerate((-160,-20,-140,-40,-115,-65,-90)): t=np.radians(a); part(q,ell(q,50+24*np.cos(t),74+30*np.sin(t),a,30,10),('#f7c8c0','#ffe3da')[i%2],9,.5,30)
    ball(q,50,76,9,'#e8a89c')
def dress(p,n,b,sign):        # what makes each world's frame its own; b is the box of the frame
    x,y,w,h=b; f=THEME[n][0]; C=((x+16,y+16),(x+w-16,y+16),(x+16,y+h-16),(x+w-16,y+h-16)); put=lambda W,H,X,Y,fn,sd='o':stamp(p,W,H,X,Y,fn,f'{sd}{X:.0f}{Y:.0f}'); e=p.edge(*b,60 if sign else 60); line=lambda at,wd:np.clip((wd-np.abs(e+at))*K+.5,0,1)
    if n==2:
        if sign: p.over(hexc('#ffe9b8'),line(9,2.4)); [put(30,30,X,Y,lambda q:rivet(q,'#f0d9a0')) for X,Y in ((x+w*.5-300,y+15),(x+w*.5+300,y+15),(x+w*.5-300,y+h-14),(x+w*.5+300,y+h-14))]
        else:     # a track with sleepers and two steel rails runs all the way round
            for X,Y,d in around(b,46,20): put(70,70,X,Y,lambda q,d=d:part(q,q.rrect(26,9,16,50,3) if d else q.rrect(9,26,50,16,3),'#7a4a22',5,.12,12,1.2,.5,6),'t')
            for at in (10,30): m=line(at,3.6); p.shadow(m,3,5,3,.6); p.over(hexc('#3c4148'),p.shift(m,0,2)); p.over(p.light(p.solid('#c3ccd6'),p.bevel(m,3.6)*1.6,.95,26),m)
    if n==3:
        for X,Y in C if not sign else C[2:]: put(160,160,X+(10 if X<p.w/2 else -10),Y-30 if Y>p.h/2 or sign else Y+30,lambda q,g=(1 if Y>p.h/2 or sign else -1):(cluster(q,1) if g>0 else cluster_down(q)))
    if n==4:
        for i in range(int(w/20)):     # icicles under the sign, or hanging into the window
            X=x+36+i*(w-72)/(w/20-1); l=p.rng.uniform(16,58); Y=y+(h+4 if sign else 46)
            put(40,90,X,Y+38,lambda q,l=l:(lambda m:(q.shadow(m,3,4,3,.35),q.over(q.light(q.solid('#c9ecff'),q.bevel(m,7)*1.8,.95,40,.55),m*.93)))(q.drawn(lambda d,k:d.polygon([(11*k,7*k),(29*k,7*k),(20*k,(7+l)*k)],fill=255))),f'i{i}')
        def snow(q,W):
            m=q.rrect(20,22,W,18,9)
            for X in np.arange(30,W+14,24): m=np.maximum(m,q.disc(X,30+q.rng.uniform(-4,4),q.rng.uniform(11,17)))
            m=np.clip((cv2.GaussianBlur(m,(0,0),3*K)-.5)*5+.5,0,1); part(q,m,'#f7fcff',14,.25,20,1.1,.4,4)
        put(w-30,70,x+w/2,y+8,lambda q:snow(q,w-70))
    if n==5:
        for c,at in (('#23e0ff',9),('#ff3fc0',27)) if not sign else (('#23e0ff',8),): m=line(at,2.2); glow(p,m,c,7,1.7); p.over(hexc(c),line(at,3)); p.over(np.ones(3,np.float32),line(at,1.2)*.95)
        for X,Y in C: put(80,80,X,Y,lambda q:(lambda m:(glow(q,m,'#ffe14a',7,.8),q.over(q.light(q.solid('#ffd23c'),q.bevel(m,10)*1.6,.9,30),m)))(star(q,40,38,22)))
    if n==6:
        if sign: [put(250,120,X,Y,lambda q,g=g:vine(q,g)) for X,Y,g in ((x+118,y+6,1),(x+w-118,y+6,-1),(x+120,y+h-6,-1),(x+w-120,y+h-6,1))]
        else:
            [put(250,120,X,Y,lambda q,g=g:vine(q,g)) for X,Y,g in ((x+130,y+14,1),(x+w/2,y+14,-1),(x+w-130,y+14,1),(x+140,y+h-14,-1),(x+w-140,y+h-14,1))]
            [put(120,130,X,y+96,lantern) for X in (x+74,x+w-74)]
    if n==7:
        for X,Y,d in around(b,26,12): put(40,40,X,Y,lambda q,d=d:part(q,q.rrect(11,17,18,6,3) if d else q.rrect(17,11,6,18,3),'#3f86cf',3,.05,8,1.2,.5,1),'t')
        for X,Y in ((x+58,y+h-4),(x+w-58,y+h-4)) if sign else ((x+50,y+22),(x+w-50,y+30),(x+60,y+h-22),(x+w-70,y+h-18)): put(236,140,X,Y,cloud)
    if n==8:
        e2=p.voro(150); cr=np.clip(1-e2/3.2,0,1)*np.clip(.5-e*K,0,1)*(p.a>.9)*(p.hot if hasattr(p,'hot') else 1); glow(p,cr,'#ff4a0a',7,1.5); p.over(hexc('#ff7a18'),cr); p.over(hexc('#ffe08a'),np.clip(cr*1.8-1,0,1))
        for X,Y,_ in around(b,150 if not sign else 210,15): put(36,36,X,Y,lambda q:rivet(q,'#9a8d85'))
    if n==9:
        S=((x+44,y+h-26,coral),(x+w-40,y+h-26,lambda q:coral(q,'#ff8a3c'))) if sign else ((x+30,y+h-60,coral),(x+w-28,y+h-60,lambda q:coral(q,'#c65cf0')),(x+100,y+h-40,lambda q:coral(q,'#ffb02e')))
        for X,Y,fn in S: put(160,160,X,Y,fn)
        put(100,100,x+w-30,y+20,starfish); put(100,100,x+34,y+22,shell)
        if not sign: put(100,100,x+w-120,y+h-22,shell); put(100,100,x+w/2,y+h-22,starfish)
    if n==10:
        for X,Y,R,c in ((x+20,y+h-22,46,'#a8701c'),(x+w-18,y+22,44,'#a8701c'),(x+w-72,y+4,24,'#8d99a6')) if sign else ((x+18,y+24,58,'#a8701c'),(x+88,y+2,30,'#8d99a6'),(x+w-14,y+h-30,62,'#a8701c'),(x+w-94,y+h-6,34,'#b5622a'),(x+14,y+h-26,44,'#8d99a6'),(x+w-16,y+26,42,'#b5622a')): put(2*R+40,2*R+40,X,Y,lambda q,R=R,c=c:cog(q,R,c,10 if R<36 else 14))
        for X,Y,_ in around(b,120 if not sign else 190,15): put(36,36,X,Y,lambda q:rivet(q,'#fff0c0'))
def cluster_down(q):
    for a,l,w,c in ((150,62,24,'#6a4df0'),(30,58,24,'#e23fb4'),(118,84,30,'#21b9e8'),(62,78,28,'#ffb52e'),(90,102,34,'#b04cff')): shard(q,80,42,a,l,w,c)
def world(n):
    fm,rim,(b0,b1),(sc,cnt,sr,sk)=THEME[n]; sm=SIGNMAT.get(n,fm)
    p=Piece(920,290,f'sign{n}'); p.slab(p.rrect(20,20,860,210,60),22,26,sm); p.hot=np.clip(p.edge(46,42,808,160,44)*K+.5,0,1); p.carve(46,42,808,160,44,18,13,12,floor=sm,dark=.17); dress(p,n,(20,20,860,210),True); p.save(f'sign{n}',84)
    p=Piece(1110,1360,f'frame{n}'); b=p.rrect(38,40,924,1210,60); p.shadow(b,30,60,28,.6); alb,th,sp,pw=p.material(*fm); p.wood=alb
    for dz in range(34,0,-1): p.over(alb*(.34+.2*(1-dz/34)),p.shift(b,0,dz))
    p.over(p.light(alb,p.bevel(b,26)+th,sp,pw),b); p.carve(68,70,864,1146,36,24,15,15,7,.3,None); dress(p,n,(38,40,924,1210),False); p.save(f'frame{n}',80)
    bm=sm
    for nm,q in (('prev',-1),('next',1)):
        def tri(d,k,q=q): d.line([(k*(101-q*13),k*70),(k*(101+q*17),k*100),(k*(101-q*13),k*130)],fill=255,width=round(k*17),joint='curve'); [d.ellipse([k*(x-8.5),k*(y-8.5),k*(x+8.5),k*(y+8.5)],fill=255) for x,y in ((101-q*13,70),(101-q*13,130))]
        p=Piece(220,230,nm); p.slab(p.disc(101,100,62),mat=bm); d=np.hypot(p.xx-101,p.yy-100); p.over(p.light(p.solid(rim),np.sqrt(np.clip(1-((d-56)/7)**2,0,1))*8,.8,30),np.clip((7-np.abs(d-56))*K,0,1)); p.putty(p.drawn(tri)); p.save(f'{nm}{n}')
    p=Piece(660,170,'wide'); p.slab(p.rrect(20,16,600,112,50),mat=bm); e=p.edge(20,16,600,112,50); m=np.clip((3-np.abs(e+9))*K+.5,0,1); p.over(p.light(p.solid(rim),p.bevel(m,3)*1.5,.8,30),m); p.save(f'wide{n}')
    p=Piece(270,280,'lock'); d=np.hypot(p.xx-120,p.yy-120); o=p.disc(120,120,98); p.shadow(o,16,24,10,.6)
    for dz in range(12,0,-1): p.over(hexc(rim)*.32,p.shift(o,0,dz))
    p.over(p.light(p.solid(rim),np.sqrt(np.clip(1-((d-88)/11)**2,0,1))*13+p.noise(6)*1.6,.7,32),o); f=p.disc(120,120,79); alb,th,sp,pw=p.material(*fm); p.over(p.light(alb*.4,th,sp*.5,pw),f); p.shade(np.clip(f-cv2.GaussianBlur(p.shift(f,5,8),(0,0),6*K),0,1)*f,.75)
    p.putty(p.drawn(lambda d,k:(d.arc([98*k,76*k,142*k,124*k],180,360,fill=255,width=round(11*k)),d.rectangle([98*k,98*k,109*k,116*k],fill=255),d.rectangle([131*k,98*k,142*k,116*k],fill=255),rr(d,k,86,112,68,50,11))),IVORY)
    q=np.maximum(p.disc(120,133,7),p.drawn(lambda d,k:d.polygon([(117*k,133*k),(123*k,133*k),(126*k,151*k),(114*k,151*k)],fill=255))); p.over(hexc('#1c1712'),q); p.save(f'lock{n}')
    p=Piece(560,1000,f'back{n}'); im=mix(b0,b1,np.clip(p.yy/1000+(p.noise(110)-.5)*.5,0,1))*(.88+.24*p.noise(5,oct=2)[...,None]); p.over(np.clip(im,0,1),np.ones((p.H,p.W),np.float32)); m=np.zeros_like(p.a)
    for _ in range(cnt): z=sr*p.rng.uniform(.35,1.15)*.6; x,y=p.rng.uniform(0,560),p.rng.uniform(0,1000); m=np.maximum(m,np.exp(-((p.xx-x)**2+(p.yy-y)**2)/(2*(z*.7)**2)).astype(np.float32)*p.rng.uniform(.4,1))
    p.over(hexc(sc),m*sk); p.save(f'back{n}',72)
for _n in THEME: P[f'world{_n}']=(lambda n:lambda:world(n))(_n)
# ---------- things to win, buy and find: borders, ornaments, worms ----------
def ring(name,fn):      # goes round a bed in place of the stones; centre (130,130) of 260x260
    p=Piece(260,260,name); d=np.hypot(p.xx-130,p.yy-130); m=np.clip((19-np.abs(d-100))*K*.4+.5,0,1); n=p.noise(14); p.over(p.light(mix('#1d0f08','#4a2b14',n),n*18,.04,10),m); fn(p,d); p.save(name)
def spots(n,r=100,off=0): return sorted(((130+r*np.cos(a),130+r*np.sin(a),a) for a in (2*np.pi*k/n+off for k in range(n))),key=lambda q:q[1])
def e_candy(p,d):
    m=np.clip((18-np.abs(d-100))*K+.5,0,1); h=np.sqrt(np.clip(18**2-(d-100)**2,0,None)); a=np.arctan2(p.yy-130,p.xx-130); w=np.clip(np.sin(a*14+(d-100)*.075)*7+.5,0,1)
    p.shadow(m,5,8,6,.55); p.over(p.light(mix('#fffaf0','#e01a36',w)*(.92+.12*p.noise(20)[...,None]),h*1.1,.95,45),m)
def e_gem(p,d):
    for k,(x,y,a) in enumerate(spots(15)): c=('#b04cff','#21b9e8','#e23fb4','#6a4df0','#2fd08a')[(k*2)%5]; shard(p,x-7,y+14,-104,31,15,c); shard(p,x+6,y+15,-74,38,17,c)
def e_shell(p,d):
    for k,(x,y,a) in enumerate(spots(13)):
        c=(('#f7b7a8','#ffd9cc'),('#ffe0a6','#fff3d6'),('#c9b2f0','#e9dcff'))[k%3]
        for i,t in enumerate((-64,64,-34,34,0)): b=a+np.radians(t); part(p,ell(p,x+np.cos(b)*9,y+np.sin(b)*9,np.degrees(b),15,6.5),c[i%2],6,.6,30,1.4,.35,.6)
        ball(p,x-np.cos(a)*9,y-np.sin(a)*9,6,c[0])
def e_caps(p,d): caps(p,[(x,y-4,(19,16)[k%2],20) for k,(x,y,a) in enumerate(spots(13))])
def e_gear(p,d):
    for k,(x,y,a) in enumerate(spots(12)): stamp(p,110,110,x,y,lambda q,k=k:cog(q,27,('#a8701c','#8d99a6','#b5622a')[k%3],9),f'g{k}')
@piece
def edges():
    for n,f in (('candy',e_candy),('gem',e_gem),('shell',e_shell),('caps',e_caps),('gear',e_gear)): ring('edge-'+n,f)
poly=lambda p,Z,r=2:np.clip((cv2.GaussianBlur(p.drawn(lambda d,k:d.polygon([(x*k,y*k) for x,y in Z],fill=255)),(0,0),r*K)-.5)*r*K*1.6+.5,0,1)
def eyes(p,x,y,g=9,r=6):
    for s in (-1,1): p.over(p.solid('#ffffff'),p.disc(x+s*g,y,r)); p.over(p.solid('#1a1210'),p.disc(x+s*g+1,y+1,r*.55)); p.over(p.solid('#ffffff'),p.disc(x+s*g-1,y-1.5,r*.2))
def smile(p,x,y,r=8): p.over(p.solid('#3a1512'),p.drawn(lambda d,k:d.arc([(x-r)*k,(y-r)*k,(x+r)*k,(y+r)*k],20,160,fill=255,width=round(2.6*k))))
def gnome(p,hat='#d8202f',coat='#2769c9',beard='#fbf6ea',skin='#f3b48c',boot='#4a2a14',belt='#e0a83a',sp=.3):
    for x in (66,104): part(p,ell(p,x,170,0,20,11),boot,10,.4)
    part(p,poly(p,[(50,166),(56,112),(114,112),(120,166)],5),coat,24,sp); part(p,p.rrect(51,142,68,11,3),boot,5,.4); part(p,p.rrect(76,139,18,17,3),belt,5,.9,30)
    for x,a in ((46,60),(124,120)): part(p,ell(p,x,134,a,23,11),coat,10,sp); ball(p,x-6 if x<80 else x+6,150,9,skin)
    part(p,p.disc(85,96,27),skin,20,.3); part(p,poly(p,[(55,92),(115,92),(108,124),(85,150),(62,124)],5),beard,18,.2,rough=9); part(p,poly(p,[(48,88),(122,88),(104,52),(92,14),(82,10),(68,50)],5),hat,26,sp); part(p,p.rrect(47,80,76,14,7),beard if beard!=hat else belt,7,.2); ball(p,85,101,9,skin); eyes(p,85,97,17,4.6)
def flamingo(p):
    stem(p,[(78,124),(74,150),(80,178)],5,'#e8763c'); stem(p,[(96,124),(98,150),(94,178)],5,'#e8763c')
    t=np.linspace(0,1,22); stem(p,[(112+18*np.sin(u*5.6)-u*8,112-u*78) for u in t],13,'#ff6fa3'); part(p,ell(p,84,112,-14,42,27),'#ff5f98',26,.4); part(p,ell(p,74,108,-22,30,16),'#ff8db7',14,.35); leaf(p,58,108,168,34,18,'#ff4f8c')
    ball(p,96,34,15,'#ff6fa3'); part(p,poly(p,[(105,30),(130,42),(124,56),(106,44)],2),'#2b2226',6,.6); eyes(p,99,30,0,4)
def snowman(p):
    for x,y,r in ((85,146,36),(85,94,27),(85,54,21)): part(p,p.disc(x,y,r),'#f3f9ff',r*.9,.35,20,1.0,.45,5)
    for g in (-1,1): stem(p,[(85+g*24,92),(85+g*50,74),(85+g*62,78)],5,'#5a3418'); stem(p,[(85+g*50,74),(85+g*56,60)],4,'#5a3418')
    part(p,p.rrect(60,70,50,12,6),'#d8202f',6,.2,rough=5); part(p,p.rrect(94,74,13,34,5),'#d8202f',6,.2,rough=5); part(p,poly(p,[(84,54),(112,60),(84,62)],1.4),'#ff7a1f',5,.4); eyes(p,83,47,8,3.8)
    for y in (92,104,138): ball(p,82,y,4,'#20242a')
    part(p,p.rrect(56,34,58,8,4),'#23262e',4,.5); part(p,p.rrect(66,6,38,31,5),'#23262e',10,.5); part(p,p.rrect(66,26,38,7,2),'#d8202f',3,.3)
def lamp(p): part(p,p.rrect(80,112,10,68,4),'#4a3a2c',5,.5); part(p,ell(p,85,178,0,28,9),'#4a3a2c',8,.5); part(p,p.rrect(60,106,50,9,4),'#4a3a2c',4,.5); stamp(p,120,130,85,56,lantern)
@piece
def ornaments():
    for n,f in (('gnome',gnome),('gold',lambda p:gnome(p,'#ffc52e','#e09a1c','#fff0b8','#f0b030','#a8701c','#fff3c0',.9)),('flamingo',flamingo),('snowman',snowman),('lantern',lamp)): p=Piece(170,195,'o'+n); f(p); p.save('orn-'+n)
def worm(p,c,c2,extra,n=9):      # a stack of soft rings with a face; the foot stands in the hole at (75,190)
    P=[(75+13*np.sin(k*.72+.4),188-k*13) for k in range(n)]
    for k,(x,y) in enumerate(P): cc=c2[k%len(c2)] if k%2 else c; part(p,ell(p,x,y,0,21,12.5),cc,13,.6,34,1.3,.3,1.2)
    x,y=P[-1]; y-=17; ball(p,x,y,26,c); shine(p,x-2,y-4,22); eyes(p,x,y-2,10,7.5); smile(p,x,y+6,8)
    for s in (-1,1): p.over(p.solid('#ff6f7f'),ell(p,x+s*17,y+7,0,5,3.5)*.55)
    extra(p,x,y)
def w_leaf(p,x,y): stem(p,[(x,y-24),(x+2,y-36)],4,'#4d8a2a'); leaf(p,x+2,y-34,-150,24,14,'#74c93f'); leaf(p,x+2,y-34,-30,24,14,'#74c93f')
def w_hat(p,x,y): part(p,ell(p,x,y-22,0,27,6),'#23262e',5,.6); part(p,p.rrect(x-16,y-54,32,33,4),'#23262e',10,.6); part(p,p.rrect(x-16,y-32,32,8,2),'#c8202f',3,.3)
def w_specs(p,x,y):
    for s in (-1,1): m=np.clip((2-np.abs(np.hypot(p.xx-x-s*11,p.yy-y+2)-11))*K+.5,0,1); p.shadow(m,1,2,1,.5); p.over(p.light(p.solid('#8a4a1e'),p.bevel(m,2),.8,30),m)
def w_bow(p,x,y):
    for s in (-1,1): part(p,poly(p,[(x+8,y-26),(x+8+s*21,y-38),(x+8+s*21,y-14)],2),'#ff3f8f',7,.5)
    ball(p,x+8,y-26,5.5,'#ffd23c')
def w_ant(p,x,y):
    for s in (-1,1): stem(p,[(x+s*8,y-20),(x+s*15,y-40)],4,'#2a6f8a'); glow(p,p.disc(x+s*15,y-42,7),'#fff36a',5,.9); ball(p,x+s*15,y-42,7,'#ffe14a')
def w_crown(p,x,y):
    part(p,poly(p,[(x-20,y-18),(x-23,y-44),(x-10,y-31),(x,y-49),(x+10,y-31),(x+23,y-44),(x+20,y-18)],1.4),'#ffc21f',6,.9,28)
    for a,c in ((-12,'#e3173e'),(0,'#1673f0'),(12,'#0ea653')): ball(p,x+a,y-24,3.6,c)
def w_wiz(p,x,y): part(p,ell(p,x,y-19,0,30,7),'#3a2a9a',6,.4); part(p,poly(p,[(x-21,y-20),(x+21,y-20),(x+12,y-42),(x+16,y-60),(x-2,y-48)],3),'#4b37c8',14,.4); p.over(p.light(p.solid('#ffd23c'),p.bevel(star(p,x,y-33,8),4),.8,30),star(p,x,y-33,8))
def w_patch(p,x,y): p.over(p.solid('#191316'),p.disc(x-10,y-2,9.5)); p.over(p.solid('#191316'),p.drawn(lambda d,k:d.line([((x-26)*k,(y-9)*k),((x+22)*k,(y-14)*k)],fill=255,width=round(3*k)))); part(p,ell(p,x,y-19,-4,25,10)*np.clip((y-14-p.yy)*K+.5,0,1),'#d8202f',9,.3)
def w_tash(p,x,y):
    for s in (-1,1): part(p,ell(p,x+s*9,y+8,s*18,12,4.6),'#5a2e14',4,.4)
    part(p,p.rrect(x-24,y+22,48,10,5),'#1673f0',5,.2,rough=4)
R7=['#ff5f0d','#ffb000','#0ea653','#1673f0']
WORMS=[('#f58a93',['#f7a6ab'],lambda p,x,y:None),('#8ccf2b',['#5f9f22'],w_leaf),('#c98a5c',['#a86a40'],w_hat),('#f2c14a',['#fff0b8'],w_specs),('#c78bff',['#ff9ad0'],w_bow),('#35c6d8',['#1c8fb0'],w_ant),('#ff4f6e',R7,w_leaf),('#ffb52e',['#e08a12'],w_crown),('#7a6af0',['#a99cff'],w_wiz),('#f3ece0',['#33303a'],w_patch)]
@piece
def worms():
    for i,(c,c2,f) in enumerate(WORMS): p=Piece(150,200,f'worm{i}'); worm(p,c,c2,f if i!=6 else w_tash,8); p.save(f'worm{i+1}')
    p=Piece(170,80,'mound'); n=p.noise(12); p.over(p.light(mix('#24120a','#6b3f1d',n),n*24,.05,10),ell(p,85,46,0,72,26)); p.shade(ell(p,85,36,0,38,12),.85); p.save('mound-back')
    p=Piece(170,80,'mound'); n=p.noise(12); m=ell(p,85,46,0,72,26)*np.clip((p.yy-38-6*np.cos((p.xx-85)/28))*K*.5+.5,0,1)
    p.over(p.light(mix('#2b160b','#7a4a24',n),n*24+p.bevel(m,16),.05,10),m); [ball(p,x,y,r,'#6b3f1d') for x,y,r in ((40,54,7),(60,62,6),(104,63,7),(128,55,6),(84,66,5))]; p.save('mound-front')
@piece
def shopbits():
    def bulb(p): glow(p,p.disc(122,110,36),'#ffd640',12,.5); part(p,p.rrect(105,140,34,32,6),'#b9c0c8',8,.8); [p.shade(p.rrect(105,y,34,2.5,1),.4) for y in (150,159)]; part(p,p.disc(122,108,36),'#ffd640',34,.9,34); shine(p,122,108,36)
    p=Piece(244,244,'hint'); bulb(p); p.save('gift-hint')
    p=Piece(270,280,'shop'); p.slab(p.disc(122,122,84),18); p.carve(54,54,136,136,68,13,9,9,5,.3); coins(p); p.save('btn-shop')
    p=Piece(340,200,'play'); m=p.rrect(20,16,280,136,62); p.shadow(m,8,24,10,.5); c='#23b457'
    for dz in range(16,0,-1): p.over(hexc(c)*.36,p.shift(m,0,dz))
    p.over(p.light(p.solid(c)*(.8+.4*p.noise(26)[...,None]),p.bevel(m,40),.9,40),m); p.putty(p.drawn(lambda d,k:d.polygon([(126*k,38*k),(208*k,84*k),(126*k,130*k)],fill=255)),edge=4,tall=6,soft=4); p.save('btn-play')
# ---------- the sky over the garden ----------
def cut(p,m,c,r=10,sp=.5): part(p,m,c,r,sp)
@piece
def sky():
    def sun(p):
        glow(p,p.disc(100,100,44),'#ffd23c',14,.6)
        for k in range(12): t=np.pi*k/6; part(p,poly(p,[(100+48*np.cos(t-.16),100+48*np.sin(t-.16)),(100+76*np.cos(t),100+76*np.sin(t)),(100+48*np.cos(t+.16),100+48*np.sin(t+.16))],1.5),'#ff9e1c',6,.6)
        ball(p,100,100,42,'#ffc21f')
    def moon(p):
        glow(p,p.disc(94,100,50),'#cfe2ff',14,.45); m=p.disc(94,100,58)*(1-p.disc(122,86,50)); part(p,m,'#fff0bf',20,.5,26,1.2,.5,5); [part(p,star(p,x,y,r),'#ffd84a',6,.8) for x,y,r in ((134,84,17),(150,124,11))]
    def clockf(p):
        part(p,p.disc(100,100,64),'#c98a3c',12,.8); p.over(p.light(p.solid('#fff6dc'),p.noise(20)*4,.1,10),p.disc(100,100,52)); [p.over(p.solid('#3a2412'),p.disc(100+43*np.cos(t),100+43*np.sin(t),3.4)) for t in np.arange(12)*np.pi/6]; stem(p,[(100,100),(100,66)],7,'#3a2412'); stem(p,[(100,100),(124,112)],7,'#c8202f'); ball(p,100,100,7,'#c98a3c')
    def flake(p):
        for k in range(6):
            t=np.pi*k/3; P=lambda r,a=0:(100+r*np.cos(t+a),100+r*np.sin(t+a)); stem(p,[(100,100),P(72)],9,'#bfe6ff'); [stem(p,[P(42),P(64,a)],7,'#e6f6ff') for a in (-.36,.36)]
        ball(p,100,100,12,'#e6f6ff')
    def maple(p): [leaf(p,100,112,a,l,w,c,.3) for a,l,w,c in ((170,62,30,'#c8321c'),(10,62,30,'#c8321c'),(-150,70,32,'#e05a1e'),(-30,70,32,'#e05a1e'),(-90,82,38,'#f08a24'))]; stem(p,[(100,112),(104,164)],7,'#8a4a1e')
    for n,f in (('day',sun),('night',moon),('auto',clockf),('spring',lambda p:petals(p,100,100,'#ff9ccb','#ffe07a',5,42,32,-90)),('summer',lambda p:petals(p,100,100,'#ffb412','#8a4312',14,52,14)),('autumn',maple),('winter',flake)):
        p=Piece(200,200,'sky'+n); f(p); p.save('sky-'+n)
    for n,f in (('leaf1',lambda p:leaf(p,8,30,0,46,22,'#e0641e')),('leaf2',lambda p:leaf(p,8,30,0,46,22,'#d8a020')),('petal',lambda p:part(p,ell(p,30,30,25,18,11),'#ffb3d6',9,.4))): p=Piece(60,60,n); f(p); p.save('air-'+n)
    p=Piece(120,120,'swap'); p.putty(p.drawn(lambda d,k:[(d.line([(x0*k,y*k),(x1*k,y*k)],fill=255,width=round(10*k)),d.polygon([(x1*k,(y-17)*k),((x1+g*22)*k,y*k),(x1*k,(y+17)*k)],fill=255)) for x0,x1,y,g in ((28,72,42,1),(92,48,78,-1))]),soft=1.4,edge=2.4,tall=3); p.save('icon-swap')
# ---------- Tiny Railway ----------
@piece
def bridge():      # a wooden bridge lying left to right over one square: centre (100,100) of 200x200, one square is 168
    p=Piece(200,200,'bridge'); m=p.rrect(14,34,172,132,7); p.shadow(m,5,12,9,.75); p.shadow(m,0,-5,6,.5)
    for dz in range(9,0,-1): p.over(hexc('#5a3214'),p.shift(m,0,dz))
    alb,th,sp,pw=p.material('wood','#a56a2e','#e8b26c')
    for k in range(9): q=p.rrect(14+k*19.2,36,18,128,3); p.over(p.light(alb*(.82+.25*p.rng.random()),p.bevel(q,5)*1.1+th,.2,24),q); p.shade(np.clip(q-cv2.GaussianBlur(q,(0,0),2),0,1),.3)
    for y in (38,162):
        q=p.rrect(12,y-8,176,16,6); p.shadow(q,3,7,4,.6); part(p,q,'#8e4a1c',8,.4,30,1.4,.5,3)
        for x in (24,100,176): part(p,p.rrect(x-9,y-12,18,24,5),'#b7352a',8,.5,30,1.3,.5,1); p.over(p.solid('#ffe9b8'),p.disc(x,y,2.6))
    p.save('bridge')
def wheels(p,xs,r=15,c='#c8202f'):
    part(p,p.rrect(20,112,160,12,4),'#2c2a2e',5,.5); [stem(p,[(a,118),(a+g*9,118)],7,'#4a4a52') for a,g in ((17,-1),(183,1))]
    for x in xs:
        part(p,p.disc(x,132,r),'#33323a',5,.6); part(p,p.disc(x,132,r*.68),c,4,.6); p.shade(np.clip(1-np.abs(np.hypot(p.xx-x,p.yy-132)-r*.68)/1.6,0,1),.5); [p.over(p.solid('#fff0c8')*.8,p.drawn(lambda d,k,t=t:d.line([((x+r*.6*np.cos(t))*k,(132+r*.6*np.sin(t))*k),((x-r*.6*np.cos(t))*k,(132-r*.6*np.sin(t))*k)],fill=255,width=round(2*k)))*.7) for t in (0,np.pi/3,2*np.pi/3)]; ball(p,x,132,r*.24,'#e0b04a')
def box(p,x,y,w,h,c,r=6,sp=.4): part(p,p.rrect(x,y,w,h,r),c,8,sp,30,1.1,.5,2)
def win(p,x,y,w=20,h=22,c='#ffe08a'): box(p,x-3,y-3,w+6,h+6,'#5a3214',5); p.over(p.light(p.solid(c),p.bevel(p.rrect(x,y,w,h,3),4),.7,30,.75),p.rrect(x,y,w,h,3))
def steam(p,c,c2,met='#e0b04a',sp=.6):
    wheels(p,(48,84,146),15,c2); part(p,poly(p,[(28,112),(30,96),(8,126),(28,126)],2),c2,6,.5); part(p,p.rrect(28,62,98,48,22),c,22,sp); [box(p,x,60,7,52,met,3,.9) for x in (56,96)]
    box(p,116,40,52,74,c,7,sp); box(p,108,30,68,14,c2,6); win(p,130,54,24,24); part(p,poly(p,[(42,64),(38,30),(66,30),(60,64)],2),'#3a3a42',12,.6); box(p,34,22,36,11,met,5,.9); ball(p,84,58,11,met); ball(p,28,84,9,'#fff3b0'); stem(p,[(48,132),(84,132),(112,126)],5,'#c3ccd6')
def coach(p,c,c2,roof,n=4,glassc='#ffe08a'):
    wheels(p,(46,76,126,156)); box(p,20,50,160,64,c,8); box(p,20,88,160,8,c2,3); box(p,14,38,172,16,roof,8); [win(p,32+i*(132/(n-1))-(8 if n<5 else 6),60,20 if n<5 else 15,20,glassc) for i in range(n)]
def tub(p,c,c2): wheels(p,(56,144)); part(p,poly(p,[(18,72),(182,72),(170,114),(30,114)],2),c,10,.4); box(p,14,66,172,11,c2,4)
def flat(p): wheels(p,(48,152)); box(p,16,102,168,13,'#a86a34',4)
def t_coal(p): [part(p,p.disc(x,y,r),'#26272c',r*.7,.8,20,1.2,.3,9) for x,y,r in ((50,62,17),(80,54,19),(112,50,20),(146,60,18),(66,66,15),(130,66,15))]; tub(p,'#4a6a86','#2f4a62')
def t_logs(p):
    flat(p)
    for y,xs in ((90,(0,)),(66,(0,)),(42,(0,))): w=150-(90-y)*.7; x=100-w/2; box(p,x,y-12,w,25,'#8a5428',11); part(p,ell(p,x+w-7,y,0,9,12),'#eac58a',5,.1); p.shade(np.clip(1-np.abs(np.hypot((p.xx-x-w+7)*1.3,p.yy-y)-6)/1.4,0,1),.4)
    [box(p,x,34,7,72,'#3a3a42',3) for x in (58,136)]
def t_milk(p): flat(p); part(p,p.rrect(24,48,152,58,28),'#f4f8fc',26,.7,30,1.1); [box(p,x,46,8,62,'#9fb0c0',3,.8) for x in (56,136)]; box(p,86,36,28,16,'#9fb0c0',5,.8); [p.over(p.solid('#2b2b33'),np.clip(ell(p,x,y,a,w,h),0,1)*.9) for x,y,a,w,h in ((84,72,10,11,8),(110,86,-20,9,6),(112,64,30,6,5))]
def t_box(p): wheels(p,(46,76,126,156)); box(p,20,42,160,72,'#2f8a48',5); [p.shade(p.rrect(20,y,160,2.4,1),.45) for y in (54,66,78,90,102)]; box(p,74,46,52,66,'#256e3a',4); stem(p,[(78,108),(122,50)],6,'#8ed08a'); box(p,14,34,172,13,'#6b3f1d',5)
def t_blue(p): wheels(p,(56,90,150),15,'#e0b04a'); part(p,poly(p,[(8,112),(14,84),(46,58),(90,46),(180,46),(180,114)],6),'#1f6fe0',26,.9); box(p,30,92,150,7,'#fff6dc',3); win(p,64,60,20,18,'#bfe6ff'); [win(p,x,60,16,18) for x in (108,136,160)]; ball(p,20,100,8,'#fff3b0')
def t_apple(p):
    for x,y in ((40,62),(66,54),(94,48),(122,52),(150,60),(54,68),(82,64),(110,62),(138,68)): ball(p,x,y,14,'#dc2430'); leaf(p,x+1,y-12,-50,12,7,'#5fae34')
    tub(p,'#b5763a','#8a5226'); [p.shade(p.rrect(24,y,152,2.4,1),.45) for y in (88,101)]
def t_circus(p):
    wheels(p,(46,154),18,'#e0b04a'); box(p,22,50,156,64,'#fff6dc',6); [p.over(p.light(p.solid('#d8202f'),p.bevel(q,6),.4,30),q) for q in (p.rrect(28+i*26,52,13,60,2) for i in range(6))]; part(p,poly(p,[(12,54),(100,12),(188,54)],3),'#1f6fe0',14,.5); ball(p,100,14,9,'#ffd23c'); box(p,12,48,176,10,'#ffd23c',5,.8)
def t_giraffe(p):
    box(p,86,16,20,70,'#f2b73a',9); part(p,ell(p,82,24,-8,24,13),'#f2b73a',11,.4); [stem(p,[(x,16),(x+2,7)],4,'#8a5226') for x in (92,102)]; p.over(p.solid('#1a1210'),p.disc(82,20,3)); [p.over(p.solid('#9a5a1e'),ell(p,x,y,a,6,5)*.9) for x,y,a in ((92,30,0),(100,42,30),(91,54,10),(100,66,0))]
    wheels(p,(56,144)); box(p,24,68,152,46,'#2fa0a8',5); [box(p,x,68,8,46,'#1f7a82',3) for x in (44,78,112,146)]; box(p,18,62,164,10,'#ffd23c',4,.7)
def t_plow(p): wheels(p,(88,152)); part(p,poly(p,[(4,130),(16,58),(58,46),(72,130)],4),'#ffae1c',16,.8); [stem(p,[(14+i*15,122),(24+i*12,64)],5,'#33323a') for i in range(3)]; box(p,64,50,112,64,'#e0641e',7); box(p,58,40,124,14,'#33323a',6); win(p,86,62); win(p,132,62)
def t_crane(p): stem(p,[(96,92),(30,18)],12,'#ffc21f'); [stem(p,[(96-22*i+6,92-24.6*i),(96-22*i-20,92-24.6*i-14)],4,'#c98a1c') for i in range(3)]; stem(p,[(28,20),(28,58)],3,'#33323a'); part(p,p.disc(28,66,9)*(1-p.disc(28,63,4)),'#c3ccd6',4,.9); flat(p); box(p,84,54,82,50,'#ffc21f',7,.6); win(p,100,64); box(p,142,46,30,58,'#c98a1c',6)
def t_cheese(p): flat(p); part(p,poly(p,[(28,102),(172,102),(172,56),(150,36)],4),'#ffcf3a',12,.4); part(p,poly(p,[(28,102),(172,102),(172,72)],3),'#ffdf6e',9,.3); [(p.shade(p.disc(x,y,r),.35),p.over(p.solid('#e8a818'),p.disc(x+1,y+1.5,r-1.5))) for x,y,r in ((92,92,7),(126,86,9),(154,92,6),(146,60,8))]
def t_fish(p):
    flat(p); m=p.rrect(24,40,152,62,12); part(p,m,'#4fb8e8',14,.8,34,1,.5,1); [stem(p,[(x,98),(x+4,84),(x-2,70)],5,'#2fa05a') for x in (42,158)]
    for x,y,c,g in ((78,64,'#ff7a1f',1),(122,82,'#ffd23c',-1)): part(p,poly(p,[(x-g*12,y),(x-g*26,y-10),(x-g*26,y+10)],1.4),c,5,.4); part(p,ell(p,x,y,0,17,10),c,9,.6); p.over(p.solid('#141014'),p.disc(x+g*8,y-2,2.4))
    p.over(np.ones(3,np.float32),p.rrect(32,46,136,5,2)*.55); box(p,20,34,160,11,'#e0b04a',5,.9)
def t_night(p): coach(p,'#232a6a','#e0b04a','#141a44',3,'#ffd76a'); [p.over(p.solid('#ffe9a8'),star(p,x,y,5)) for x,y in ((62,104),(100,104),(138,104))]
def t_balloon(p):
    for x,y,c in ((60,40,'#e3173e'),(100,24,'#ffb000'),(140,40,'#1673f0'),(80,58,'#0ea653'),(122,58,'#ff4fae')): stem(p,[(x,y),(100,106)],2.4,'#e8e0d0'); part(p,ell(p,x,y,90,23,19),c,18,.9,34); shine(p,x,y,20)
    tub(p,'#9a35dd','#6f1fb0')
def t_cake(p):
    flat(p)
    for y,w,c in ((84,128,'#f9a8c8'),(60,94,'#fff3e0'),(38,60,'#f9a8c8')): box(p,100-w/2,y-4,w,27,'#c98a5c',7,.2); box(p,100-w/2-3,y-9,w+6,13,c,7,.6); [ball(p,100-w/2+6+i*(w-12)/5,y+3,5.5,c) for i in range(6)]
    ball(p,100,24,10,'#dc2430')
def t_caboose(p): wheels(p,(46,76,126,156)); box(p,26,56,148,58,'#c8242c',6); box(p,18,44,164,15,'#7a1518',6); box(p,72,18,58,30,'#c8242c',5); box(p,66,10,70,12,'#7a1518',5); win(p,82,24,14,14); win(p,106,24,14,14); [win(p,x,68) for x in (44,90,136)]
def t_gems(p): [shard(p,x,y,a,l,24,c) for x,y,a,l,c in ((52,84,-108,52,'#21b9e8'),(150,84,-70,52,'#2fd08a'),(78,84,-98,68,'#e23fb4'),(124,84,-80,66,'#6a4df0'),(100,86,-90,80,'#b04cff'))]; tub(p,'#5a4a7a','#b9a7e0')
TRAINS=[lambda p:steam(p,'#d8202f','#2a2a32'),t_coal,t_logs,t_milk,t_box,t_blue,t_apple,t_circus,t_giraffe,lambda p:coach(p,'#ffc21f','#d8202f','#8a4a1e'),t_plow,t_crane,t_cheese,t_fish,t_night,t_balloon,t_cake,t_caboose,t_gems,lambda p:steam(p,'#ffc52e','#a8701c','#fff0b0',.95)]
@piece
def trains():
    for i,f in enumerate(TRAINS): p=Piece(200,160,f'train{i}'); f(p); p.save(f'train{i+1}')
@piece
def yard():
    p=Piece(270,280,'yard'); p.slab(p.disc(122,122,84),18); p.carve(54,54,136,136,68,13,9,9,5,.3); q=Piece(200,160,'t'); steam(q,'#d8202f','#2a2a32'); h,w=round(q.H*.55),round(q.W*.55); z=np.s_[round(76*K):round(76*K)+h,round(68*K):round(68*K)+w]; a=cv2.resize(q.a,(w,h),interpolation=cv2.INTER_AREA)[...,None]; p.rgb[z]=p.rgb[z]*(1-a)+cv2.resize(q.rgb,(w,h),interpolation=cv2.INTER_AREA); p.save('btn-yard')
# the railway garden: twelve more plants, the last one rare
def g_flower(p,c,mid,n,r,w,off=0): stem(p,[(X,Y),(X-3,140),(X,90)]); base(p); petals(p,X,88,c,mid,n,r,w,off)
def g_lav(p):
    for x,h in ((104,92),(128,122),(152,132),(176,118),(198,88)): stem(p,[(X+(x-X)*.3,Y),(x,Y-h*.5)],5); [ball(p,x+(-6 if k%2 else 6),Y-h*.42-k*h*.075,7.5-k*.45,('#8a5cf0','#a982ff')[k%2]) for k in range(9)]
    base(p,5,44)
def g_pump(p):
    curl(p,X,Y,92,112,16,1,'#6fae1f',6); leaf(p,X,150,-152,64,40,G); leaf(p,X,150,-32,64,40,G)
    for dx,w in ((-34,22),(34,22),(-18,26),(18,26),(0,26)): part(p,ell(p,X+dx,154,90,38,w),'#ff8a1c',20,.4)
    stem(p,[(X,118),(X+6,100)],10,'#5f8a2c')
def g_hyd(p):
    stem(p,[(X,Y),(X,120)]); base(p,5,66)
    for k in range(34): a=k*2.4; R=50*np.sqrt((k+.5)/34); x,y=X+R*np.cos(a),88+R*.88*np.sin(a); [part(p,p.disc(x+5*np.cos(t),y+5*np.sin(t),5.4),('#5aa8ff','#7a8cff','#8fd0ff')[k%3],5,.3,sh=.25) for t in np.arange(4)*np.pi/2+a]; ball(p,x,y,2.6,'#fff6c8')
def g_pine(p):
    base(p,6,56); part(p,ell(p,X,134,90,46,32),'#f0a91c',28,.4); m=ell(p,X,134,90,46,32); [p.shade(np.clip(1-np.abs(((p.xx-X)*g+(p.yy-134))%17-8.5)/1.6,0,1)*m,.35) for g in (-1,1)]
    for a,l in ((-140,44),(-40,44),(-118,60),(-62,60),(-90,72)): leaf(p,X,96,a,l,19,'#4d9a34')
def g_fir(p):
    stem(p,[(X,Y+6),(X,150)],20,'#7a4a26')
    for y,w,h in ((170,72,58),(134,58,54),(100,44,50)): part(p,poly(p,[(X-w,y),(X+w,y),(X,y-h-14)],5),'#8fc4c0',22,.75,26,1.2,.5,16)
    for x,y,c in ((104,160,'#e3173e'),(136,164,'#ffb000'),(172,160,'#1673f0'),(198,164,'#9a35dd'),(120,126,'#12c4d4'),(152,130,'#e3173e'),(180,124,'#ffb000'),(134,92,'#ff4fae'),(164,92,'#0ea653')): ball(p,x,y,7.5,c)
    q=star(p,X,34,24); glow(p,q,'#ffe14a',8,.7); part(p,q,'#ffd23c',8,.9)
PLANTS2=[(lambda p:g_flower(p,'#e8242c','#241a1c',5,40,34,-90),bud('#e8242c')),(lambda p:g_flower(p,'#fdfaf2','#ffc21f',15,42,11),bud('#fdfaf2')),(lambda p:f_bells(p,'#ff8a2a'),bud('#ff8a2a')),(lambda p:f_berry(p,'#e8203a'),lambda p:bush(p,.62)),
  (g_lav,bud('#8a5cf0')),(lambda p:f_bubble(p,'#eef4fb'),bud('#dfe9f4')),(g_pump,lambda p:(leaf(p,X,150,-152,50,32,G),leaf(p,X,150,-32,50,32,G),ball(p,X,166,20,'#9ab53a'))),(lambda p:f_tulip(p,'#e8489f','#ff9ccb'),bud('#ff7ab8')),(g_hyd,bud('#5aa8ff')),
  (g_pine,lambda p:(base(p,6,50),part(p,ell(p,X,150,90,26,19),'#a9b53a',16,.4))),(lambda p:g_flower(p,'#5a2350','#ffd23c',8,42,15),bud('#6a2a60')),(g_fir,lambda p:(stem(p,[(X,Y+4),(X,164)],12,'#7a4a26'),part(p,poly(p,[(X-36,172),(X+36,172),(X,104)],5),'#8fc4c0',18,.7,26,1.2,.5,12)))]
@piece
def plants2():
    for i,(full,half) in enumerate(PLANTS2):
        for n,f in (('plant',full),('bud',half)): p=Piece(300,260,f'{n}b{i}'); f(p); p.save(f'{n}{i+13}')
# ---------- Prism Caves ----------
def ngon(x,y,rx,ry,n,o=0): return [(x+rx*np.cos(o+2*np.pi*k/n),y+ry*np.sin(o+2*np.pi*k/n)) for k in range(n)]
def facets(p,pts,c,t=.55,alpha=1,sh=.55,glass=0):   # a cut stone seen from above: sloping sides round a flat top, each side lit by the way it faces
    P=np.array(pts,float); m0=P.mean(0); Q=m0+(P-m0)*t; f=lambda Z:p.drawn(lambda d,k:d.polygon([tuple(z*k) for z in Z],fill=255)); m=f(P); n=len(P); c=hexc(c)
    if sh: p.shadow(m,6,10,6,sh)
    p.over(c*.5,m*alpha)
    for i in range(n):
        a,b,A,B=P[i],P[(i+1)%n],Q[i],Q[(i+1)%n]; mid=(a+b)/2; e=b-a; v=np.array([e[1],-e[0]])/(np.hypot(*e)+1e-6); v=v if v@(mid-m0)>0 else -v; l=v@np.array([-.61,-.79]); z=(A+B)/2
        for Z,g in (((a,b,z),0),((a,A,z),.12),((b,B,z),-.1)): w=l+g; p.over(np.clip(c*(.72+.5*w)+max(0,w)**2*.42+glass,0,1),f(Z)*alpha)
    p.over(np.clip(c*1.02+.12+glass,0,1),f(Q)*alpha); w=np.array([-.61,-.79]); half=[q for q in Q if (q-m0)@w>-1]; 
    p.over(np.ones(3,np.float32),f(sorted(half,key=lambda q:np.arctan2(*(q-m0-w*8)[::-1])))*.3 if len(half)>2 else m*0)
    p.over(np.ones(3,np.float32),p.drawn(lambda d,k:[d.line([tuple(q*k) for q in (*Z,Z[0])],fill=255,width=round(1.5*k)) for Z in (P,Q)]+[d.line([tuple(a*k),tuple(b*k)],fill=170,width=round(1.1*k)) for a,b in zip(P,Q)])*.5)
def gleam(p,x,y,r=9): p.over(np.ones(3,np.float32),p.drawn(lambda d,k:d.polygon([((x+(r if j%2==0 else r*.2)*np.cos(j*np.pi/4))*k,(y+(r if j%2==0 else r*.2)*np.sin(j*np.pi/4))*k) for j in range(8)],fill=255)))
MIXES={5:(0,3),4:(0,1),2:(3,1),6:(1,2),7:(0,4)}      # which two colours make each mixed one
@piece
def prism():      # W=3. The crystal that mixes two colours, centre (100,100) of 200x200; its socket; and the dots of mixed colours, ringed in the two they are made of
    p=Piece(200,200,'socket'); m=p.disc(100,100,74); p.sink(m,.55); p.over(p.light(p.solid(RIM),np.sqrt(np.clip(1-((np.hypot(p.xx-100,p.yy-100)-71)/6)**2,0,1))*7,.8,30),np.clip((6-np.abs(np.hypot(p.xx-100,p.yy-100)-71))*K,0,1)); p.save('socket')
    p=Piece(200,200,'prism'); facets(p,ngon(100,100,61,61,8,np.pi/8),'#cfc4ee',.5,.62,.35,.1); gleam(p,74,66,15); gleam(p,128,122,8); p.save('prism')
    r=168*.29
    for j,(a,b) in MIXES.items():
        p=Piece(200,210,'dot'); d=np.hypot(p.xx-80,p.yy-80); o=p.disc(80,80,r*1.3); p.shadow(o,18,26,10,.6); u=np.clip((p.xx-80)*2+.5,0,1)
        ring=(hexc(COLORS[a])*(1-u[...,None])+hexc(COLORS[b])*u[...,None])*(1-np.clip(2.6-np.abs(p.xx-80),0,1)*.75)[...,None]
        p.over(p.light(np.clip(ring*1.08,0,1),np.sqrt(np.clip(1-((d-r*1.09)/(r*.21))**2,0,1))*r*.24,.9,35,.5),o); p.shade(np.clip(2.2-np.abs(d-r*.9),0,1),.6)
        p.over(p.light(p.solid(COLORS[j])*(.85+.3*p.noise(26)[...,None]),np.sqrt(np.clip((r*.88)**2-d*d,0,None)),1.0,55,.38),p.disc(80,80,r*.88)); p.save(f'dot{j}-mix')
def heart(x,y,s,n=18): t=np.linspace(0,2*np.pi,n,endpoint=False)+.17; return [(x+s*16*np.sin(a)**3,y-s*(13*np.cos(a)-5*np.cos(2*a)-2*np.cos(3*a)-np.cos(4*a))) for a in t]
def pear(x,y,r,h,n=14): return [(x,y-h)]+[(x+r*np.cos(a),y+r*np.sin(a)) for a in np.linspace(-.45,np.pi+.45,n)]
def dome(p,m,c,r=50): p.shadow(m,6,10,6,.55); p.over(np.clip(p.light(c,p.puff(m)*1.05,.95,45,.45),0,1),m)
def m_geode(p):
    m=ell(p,80,82,-14,66,56)*np.clip(p.noise(14)*6-.6,0,1).max(); part(p,m,'#6f6678',26,.2,14,1.2,.6,14); q=ell(p,82,84,-14,48,38); part(p,q,'#e9dcff',5,.4); p.over(hexc('#3c1a66'),ell(p,83,85,-14,40,30))
    for k in range(13): a=2*np.pi*k/13; shard(p,83+38*np.cos(a),85+28*np.sin(a),np.degrees(a)+180,17+7*(k%3),13,('#9a4bff','#c07aff','#7a2fe0')[k%3])
def m_opal(p):
    m=ell(p,80,80,0,58,50); h=(p.noise(26)*3+p.xx/90)%1; c=np.stack([.62+.38*np.cos(2*np.pi*(h+o)) for o in (0,.33,.67)],-1); dome(p,m,(c*.62+.38).astype(np.float32)); shine(p,80,80,52)
def m_amber(p):
    m=ell(p,80,82,20,58,46); dome(p,m,mix('#d9700a','#ffbe3a',p.noise(30))); leaf(p,58,98,-38,48,17,'#7a4a12',.1); shine(p,80,80,48)
def m_melon(p):
    for k,c in ((60,'#1f9a55'),(50,'#dff7e2'),(43,'#ff5f96')): facets(p,ngon(80,82,k,k,6,.26),c,.82 if k==43 else .9,1,.5 if k==60 else 0)
def m_eye(p):
    m=p.disc(80,80,54); d=np.hypot((p.xx-80)*1.0,(p.yy-80)); a=np.arctan2(p.yy-80,p.xx-80); dome(p,m,mix('#e85a08','#ffd24a',np.clip(.5+.5*np.sin(a*30+p.noise(20)*9)*.6+(d-30)/90,0,1))); p.over(hexc('#160a08'),ell(p,80,80,90,42,9)); shine(p,80,80,50)
def m_grand(p):
    glow(p,p.disc(80,84,44),'#ffffff',16,.5)
    for i,c in enumerate(COLORS[:1]+['#ff7a18','#ffc21f','#19b45a','#1f86ff','#8f3fe0']): part(p,poly(p,[(86,74+i*3),(150,72+i*11),(150,83+i*11),(86,77+i*3)],1),c,4,.5,sh=.25)
    stem(p,[(6,104),(52,88)],6,'#ffffff'); facets(p,[(76,18),(130,126),(20,126)],'#d8ccff',.42,.9,.55,.12); gleam(p,64,62,16)
def m_pearl(p): m=p.disc(80,80,52); dome(p,m,np.clip(mix('#d8cfee','#fffaf2',p.noise(50))+.05*np.sin(p.yy/14)[...,None],0,1)); shine(p,80,80,50)
sh=lambda L:lambda p:[shard(p,*z) for z in L]
GEMS=[lambda p:facets(p,heart(80,78,3.5),'#ff5fa0',.52),lambda p:facets(p,pear(80,92,42,78),'#14bcc4',.5),lambda p:facets(p,ngon(80,80,56,56,14),'#ffc21f',.5),lambda p:facets(p,[(44,18),(116,18),(132,34),(132,126),(116,142),(44,142),(28,126),(28,34)],'#18b566',.6),m_geode,
 lambda p:facets(p,[(80,12),(130,62),(80,148),(30,62)],'#2f86ff',.45),lambda p:facets(p,[(80+(62 if k%2==0 else 34)*np.cos(k*np.pi/5-np.pi/2),84+(62 if k%2==0 else 34)*np.sin(k*np.pi/5-np.pi/2)) for k in range(10)],'#ff6a1a',.5),
 sh([(64,140,-108,104,38,'#e23fb4'),(98,140,-72,116,42,'#21b9e8')]),m_pearl,lambda p:facets(p,ngon(80,80,46,62,16),'#9a3fe0',.55),sh([(50,138,-118,80,30,'#58c83a'),(110,138,-62,84,30,'#a6e03a'),(80,142,-90,122,38,'#2fae4a')]),
 lambda p:facets(p,[(28,28),(132,28),(132,132),(28,132)],'#e0203f',.5),lambda p:(facets(p,ngon(80,80,60,60,6,np.pi/6),'#a9dcf8',.6),facets(p,ngon(80,80,30,30,6,0),'#e6f7ff',.4,1,.2)),m_amber,m_opal,
 lambda p:facets(p,[(80+34*np.sin(t)*1.05,80-66*np.cos(t)) for t in np.linspace(0,2*np.pi,14,endpoint=False)],'#3346c8',.5),m_melon,m_eye,lambda p:(cluster(p),part(p,p.rrect(28,118,104,20,9),'#e0b04a',9,.9,34)),m_grand]
@piece
def gems():
    for i,f in enumerate(GEMS): p=Piece(160,160,f'gem{i}'); f(p); p.save(f'gem{i+1}')
    p=Piece(270,280,'case'); p.slab(p.disc(122,122,84),18); p.carve(54,54,136,136,68,13,9,9,5,.3); facets(p,[(100,88),(144,88),(168,113),(122,164),(76,113)],'#21c4e8',.5); gleam(p,104,104,11); p.save('btn-case')
# the cave garden: twelve more plants, the last one rare
def c_caps(p,L,c='#19b9d8'):
    for x,y,r,h in L:
        glow(p,ell(p,x,y,0,r,r*.7),c,10,.55); part(p,p.rrect(x-r*.24,y,r*.48,h,r*.22),'#d9d2f4',r*.3,.25); part(p,ell(p,x,y,0,r,r*.9)*np.clip((y+r*.3-p.yy)*K*.5+.5,0,1),c,r*.8,.8,34)
        for dx,dy,q in ((-.42,-.1,.14),(.05,-.48,.17),(.46,-.06,.13)): p.over(hexc('#eaffff'),p.disc(x+dx*r,y+dy*r,r*q))
def c_lily(p,c='#a85cff',c2='#e6d0ff'):
    stem(p,[(X,Y),(X-3,140),(X,96)]); base(p)
    for n,l,w,k,o in ((6,68,27,c,-90),(6,44,20,c2,-60)):
        for i in range(n): shard(p,X,92,360/n*i+o,l,w,k)
    ball(p,X,92,12,'#ffd23c')
def c_curl(p): curl(p,X,Y,98,122,25,1,'#8a4be0',9); curl(p,X,Y,204,116,27,-1,'#8a4be0',9); curl(p,X,Y,150,74,33,1,'#e05ad0',11); base(p,5,50,'#5a4aa8')
def c_shards(p,k=1):
    base(p,5,58,'#3f8f6a')
    for a,l,w,c in ((-146,66,24,'#19c9b0'),(-34,64,24,'#19c9b0'),(-118,96,30,'#38e0a0'),(-62,92,30,'#38e0a0'),(-90,128,36,'#8ff0c0')): shard(p,X+(a+90)*.18*k,Y,a,l*k,w*k,c)
def c_thistle(p):
    stem(p,[(X,Y),(X+3,140),(X,112)]); base(p,6,64)
    for l,c in ((58,'#c8184a'),(42,'#ff4f7a')):
        for a in np.linspace(-172,-8,11): leaf(p,X,104,a,l,11,c,.6)
    part(p,ell(p,X,114,0,25,21),'#4a8a44',16,.35,rough=14)
def c_opal(p):
    stem(p,[(X,Y),(X,100)]); base(p,5,66)
    for k,(n,r,w) in enumerate(((7,36,25),(5,21,20),(3,9,14))):
        for i in range(n): t=np.radians(360/n*i+k*31); part(p,ell(p,X+np.cos(t)*r,92+np.sin(t)*r*.92,np.degrees(t)+90,w*1.15,w*.8),(('#8fd8ff','#ffb8e0','#c8b0ff','#a8f0d8')[i%4],('#ffe0f0','#d8f4ff')[i%2],'#fff6dc')[k],w,.7)
def c_tree(p):
    stem(p,[(X,Y+6),(X-3,150),(X,108)],22,'#5a4a7a'); stem(p,[(X,150),(108,114)],11,'#5a4a7a'); stem(p,[(X,142),(194,108)],11,'#5a4a7a')
    for x,y in ((104,112),(198,108),(150,86)): glow(p,p.disc(x,y,26),'#ffffff',14,.4)
    for x,y,s in ((106,118,.62),(196,114,.62),(150,104,.95)):
        for a,l,w,c in ((-168,58,22,'#e3173e'),(-12,58,22,'#1673f0'),(-140,72,25,'#ff7a18'),(-40,72,25,'#12c4d4'),(-114,84,27,'#ffc21f'),(-66,84,27,'#19b45a'),(-90,94,29,'#b04cff')): shard(p,x,y,a,l*s,w*s,c)
PLANTS3=[(lambda p:c_caps(p,((108,146,30,48),(198,154,26,40),(152,104,44,88))),lambda p:c_caps(p,((128,164,19,26),(172,156,24,34)))),(c_lily,bud('#a85cff')),(lambda p:f_bells(p,'#12b8b0'),bud('#12b8b0')),(lambda p:f_berry(p,'#ffc21f'),lambda p:bush(p,.64)),
  (lambda p:f_tulip(p,'#cdb8f4','#f4ecff'),bud('#e0d2ff')),(c_curl,lambda p:(curl(p,X,Y,150,128,24,1,'#e05ad0',10),base(p,4,46,'#5a4aa8'))),(lambda p:f_bubble(p,'#ff6a3c'),bud('#ff6a3c')),(c_shards,lambda p:c_shards(p,.55)),(c_thistle,bud('#d8285a')),
  (c_opal,bud('#ffd0ea')),(lambda p:g_flower(p,'#24307a','#ff6fc4',6,42,24,-90),bud('#33429a')),(c_tree,lambda p:(stem(p,[(X,Y),(X-2,150),(X,116)],11,'#5a4a7a'),[shard(p,X,130,a,l,20,c) for a,l,c in ((-150,42,'#ff7a18'),(-30,42,'#12c4d4'),(-90,56,'#b04cff'))]))]
@piece
def plants3():
    for i,(full,half) in enumerate(PLANTS3):
        for n,f in (('plant',full),('bud',half)): p=Piece(300,260,f'{n}c{i}'); f(p); p.save(f'{n}{i+25}')
if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True); 
    for k in (sys.argv[1:] or P): P[k]()
