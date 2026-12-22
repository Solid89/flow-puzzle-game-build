import json,numpy as np,cv2,sys
from scipy.spatial import cKDTree
from PIL import Image,ImageDraw,ImageFont
W,H=1000,1900; S=840; OX=80; OY=480
rng=np.random.default_rng(5)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def noise(sx,sy=None,oct=4):
    sy=sy or sx; out=0; a=1; t=0
    for o in range(oct):
        n=rng.random((max(2,int(H/sy*2**o))+2,max(2,int(W/sx*2**o))+2),np.float32)
        out=out+a*cv2.resize(n,(W,H),interpolation=cv2.INTER_CUBIC); t+=a; a*=.55
    return np.clip(out/t,0,1)
def voro(count):
    p=rng.random((count,2))*[W,H]; d,i=cKDTree(p).query(np.stack([xx+noise(60)*30,yy+noise(60)*30],-1),k=2)
    return (d[...,1]-d[...,0]).astype(np.float32),i[...,0]
def col(c): return np.array([int(c[i:i+2],16) for i in (1,3,5)],np.float32)/255
def mix(a,b,t): t=t[...,None]; return col(a)*(1-t)+col(b)*t
def rrect(x0,y0,x1,y1,r):
    m=np.zeros((H,W),np.uint8); x0,y0,x1,y1,r=map(int,(x0,y0,x1,y1,r))
    cv2.rectangle(m,(x0+r,y0),(x1-r,y1),255,-1); cv2.rectangle(m,(x0,y0+r),(x1,y1-r),255,-1)
    for c in ((x0+r,y0+r),(x1-r,y0+r),(x0+r,y1-r),(x1-r,y1-r)): cv2.circle(m,c,r,255,-1,cv2.LINE_AA)
    return m
def bevel(m,r):
    d=cv2.distanceTransform((m>127).astype(np.uint8),cv2.DIST_L2,5); t=np.clip(d/r,0,1)
    return np.sqrt(1-(1-t)**2)*r
LD=np.array([-.5,-.65,.57],np.float32); LD/=np.linalg.norm(LD)
HV=LD+[0,0,1]; HV=(HV/np.linalg.norm(HV)).astype(np.float32)
def light(alb,h,spec,pw,amb=.42):
    h=cv2.GaussianBlur(h.astype(np.float32),(0,0),1)
    gx=cv2.Sobel(h,cv2.CV_32F,1,0)/8; gy=cv2.Sobel(h,cv2.CV_32F,0,1)/8
    n=np.dstack([-gx,-gy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2,keepdims=True)
    dif=np.clip(n@LD,0,1); sp=np.clip(n@HV,0,1)**pw
    return np.clip(alb*(amb+(1-amb)*1.35*dif)[...,None]+(spec*sp)[...,None],0,1)
def over(base,top,m): a=(m.astype(np.float32)/255)[...,None] if m.dtype==np.uint8 else m[...,None]; return base*(1-a)+top*a
def shadow(img,m,dx,dy,blur,k):
    s=cv2.warpAffine(m,np.float32([[1,0,dx],[0,1,dy]]),(W,H)); s=cv2.GaussianBlur(s,(0,0),blur)
    return img*(1-k*s.astype(np.float32)/255)[...,None]
def material(kind,a,b):
    z=np.zeros((H,W),np.float32)
    if kind=='wood':
        g=np.sin((yy+noise(260,90)*170+noise(40,12)*9)/7.5)*.5+.5; g=g**3*.75+noise(500,4)*.45
        return mix(a,b,np.clip(g,0,1)),-g*1.6,.18,30
    if kind=='stone':
        n=noise(90,oct=6); e,_=voro(45); cr=np.clip(1-e/5,0,1)
        return mix(a,b,np.clip((n-.3)*2+noise(5,oct=2)*.3-.1,0,1))*(1-cr*.45)[...,None],n*16+noise(7)*3-cr*5,.08,10
    if kind=='ice':
        n=noise(130,oct=5); s=z.copy()
        for _ in range(260):
            x,y=rng.integers(0,W),rng.integers(0,H); cv2.line(s,(int(x),int(y)),(int(x+rng.integers(-80,80)),int(y+rng.integers(-30,30))),float(rng.random()),1,cv2.LINE_AA)
        e,_=voro(30); cr=np.clip(1-e/3,0,1)
        return np.clip(mix(a,b,np.clip((n-.3)*2.2,0,1))+(s*.45+cr*.4)[...,None],0,1),n*9+noise(14)*3,.75,60
    if kind=='metal':
        br=noise(240,2,3); n=noise(200)
        return mix(a,b,np.clip((br-.5)*2.2+n*.7,0,1)),br*1.2,.55,22
    if kind=='felt':
        f=noise(3,oct=2); n=noise(90)
        return mix(a,b,np.clip((f-.5)*1.8+n*.9-.2,0,1)),f*3.2,0,5
    if kind=='sand':
        f=noise(3,oct=2); r=np.sin((yy*.8+xx*.25+noise(180)*150)/13)*.5+.5
        return mix(a,b,np.clip((f-.5)*1.6+r*.5+.15,0,1)),f*2.5+r*5,.06,8
    if kind=='moss':
        n=noise(45,oct=5); f=noise(6,oct=3)
        return mix(a,b,np.clip((n-.35)*3+(f-.5),0,1)),n*14+f*6,.05,8
    if kind=='lava':
        e,i=voro(70); cr=np.clip(1-e/9,0,1); n=noise(30,oct=5)
        return mix(a,b,n),np.clip(e/22,0,1)*12+n*7,.12,14,cr
def path_field(pts,width):
    # rounded corners, then per-pixel distance along and across the line
    P=[np.array(p,float) for p in pts]; Q=[P[0]]; R=width*.95
    for i in range(1,len(P)-1):
        a,b,c=P[i-1],P[i],P[i+1]; u=(a-b)/np.linalg.norm(a-b); v=(c-b)/np.linalg.norm(c-b)
        if abs(u@v+1)<1e-3: continue
        r=min(R,np.linalg.norm(a-b)/2,np.linalg.norm(c-b)/2)
        for t in np.linspace(0,1,24): Q.append((b+u*r)*(1-t)**2+b*2*t*(1-t)+(b+v*r)*t*t)
    Q.append(P[-1]); D=[]; 
    for a,b in zip(Q,Q[1:]):
        L=np.linalg.norm(b-a); D+=list(a+(b-a)*np.linspace(0,1,max(2,int(L)+1))[:-1,None])
    D=np.array(D+[Q[-1]]); x0,y0=np.maximum(D.min(0)-width,0).astype(int); x1,y1=np.minimum(D.max(0)+width,[W-1,H-1]).astype(int)
    G=np.stack([xx[y0:y1,x0:x1],yy[y0:y1,x0:x1]],-1); d,i=cKDTree(D).query(G)
    dist=np.full((H,W),1e3,np.float32); s=np.zeros((H,W),np.float32); u=s.copy()
    T=np.gradient(D,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; rel=G-D[i]
    dist[y0:y1,x0:x1]=d; s[y0:y1,x0:x1]=i; u[y0:y1,x0:x1]=rel[...,0]*-T[i][...,1]+rel[...,1]*T[i][...,0]
    return dist,s,u
def draw_line(img,pts,c,style,cell):
    w=cell*.21; dist,s,u=path_field(pts,w*2); base=np.ones((H,W,1),np.float32)*col(c)
    m=np.clip(w-dist+.5,0,1); prof=np.sqrt(np.clip(1-(dist/w)**2,0,1))*w
    z0=np.zeros((H,W),np.float32); n=noise(22); f=noise(4,oct=2); h=prof; spec,pw,alpha,glow=.5,40,1,None
    if style=='liquid':
        alb=base*(.72+.5*n[...,None]); gl=np.exp(-((u+w*.45)/(w*.13))**2); b=z0.copy()
        for px,py in zip(*[rng.integers(0,v,900) for v in (W,H)]): cv2.circle(b,(int(px),int(py)),int(rng.integers(2,7)),1.0,1,cv2.LINE_AA)
        alb=np.clip(alb+(gl*.55+b*.35)[...,None],0,1); spec,pw=1.0,90; alpha=.93
    elif style=='lacquer':
        g=np.sin((u+noise(120,30)*40)/2.6)*.5+.5; alb=base*(.78+.3*g[...,None]); j=np.clip(2.5-np.abs((s%(cell*.5))-cell*.25),0,1); alb*=(1-.4*j)[...,None]; h=prof-j*4; spec,pw=.55,50
    elif style=='crystal':
        e,i=voro(1400); tone=(rng.random(1400)[i]).astype(np.float32); h=np.minimum(w-dist,w*.55)*1.5+tone*7
        alb=base*(.6+.75*tone[...,None])+.12*tone[...,None]; spec,pw,alpha=.95,30,.94; glow=.5
    elif style=='snow':
        stripe=((s+u)%46<20).astype(np.float32); alb=base*(1-stripe[...,None]*.75)+stripe[...,None]*.75; h=prof+f*3; spec,pw=.9,70
    elif style=='neon':
        core=np.exp(-(dist/(w*.33))**2); alb=base*.9+core[...,None]*.8; spec,pw=.9,120; glow=.9
    elif style in ('rope','yarn'):
        per=30 if style=='rope' else 17
        ph=((s+u*1.25)%per)/per; strand=np.sin(ph*np.pi); h=prof*.8+strand*(9 if style=='rope' else 5)
        alb=base*(.5+.62*strand[...,None])*(1+(f[...,None]-.5)*(.5 if style=='rope' else .9)); spec,pw=(.25,20) if style=='rope' else (0,5)
        if style=='yarn': h=h+f*5; m=np.clip(w+(f-.5)*11-dist+.5,0,1)
    elif style=='molten':
        hot=np.clip(1-dist/w,0,1); v=noise(28,oct=5); alb=base*(.55+.5*v[...,None])+(hot*np.clip((v-.45)*4,0,1))[...,None]*np.array([1,.8,.35],np.float32); h=prof+v*9; spec,pw=.8,25; glow=.65
    elif style=='jelly':
        e,i=voro(2600); dots=np.clip((e-7)/4,0,1); alb=base*(1.0+.22*dots[...,None]); h=prof*1.1+dots*3; spec,pw,alpha=1.0,60,.88
    elif style=='hose':
        rib=np.abs(np.sin(s*np.pi/15)); joint=np.clip(8-np.abs((s%cell)-cell/2),0,1)
        brass=col('#e6bd62'); alb=base*(.6+.45*rib[...,None]); alb=alb*(1-joint[...,None])+brass*joint[...,None]; h=prof+rib*4+joint*7; spec,pw=.65,35
    mm=(m*255).astype(np.uint8)
    img=shadow(img,mm,16,22,11,.55); img=shadow(img,mm,4,6,3,.45)
    if glow:
        g=cv2.GaussianBlur(m.astype(np.float32),(0,0),w*.8); img=np.clip(img+g[...,None]*col(c)*glow,0,1)
    lit=light(np.clip(alb,0,1),h*m,spec,pw,.62 if glow else .4)
    return over(img,lit,(m*alpha).astype(np.float32))
def ball(img,x,y,r,c,ring):
    d=np.hypot(xx-x,yy-y); outer=np.clip(r*1.2-d+.5,0,1)
    om=(outer*255).astype(np.uint8); img=shadow(img,om,18,26,10,.6)
    rh=np.sqrt(np.clip(1-((d-r)/(r*.22))**2,0,1))*r*.22
    img=over(img,light(np.ones((H,W,1),np.float32)*col(ring),rh+(noise(5)*1.5),.9,35),outer.astype(np.float32))
    m=np.clip(r*.93-d+.5,0,1); h=np.sqrt(np.clip((r*.93)**2-d*d,0,None))
    alb=col(c)*(.85+.3*noise(26)[...,None])
    return over(img,light(alb,h,1.0,55,.38),m.astype(np.float32))
