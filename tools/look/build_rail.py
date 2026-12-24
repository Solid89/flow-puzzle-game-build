"""Packs the rendered pieces of Tiny Railway into game/art: python build_rail.py FOLDER_OF_PICTURES [board|garden]"""
import sys; from pathlib import Path; from PIL import Image,ImageFilter; import numpy as np; from concurrent.futures import ThreadPoolExecutor
O=Path(sys.argv[1]); what=sys.argv[2:] or ['board','garden']; A=Path(__file__).resolve().parents[2]/'game/art'; op=lambda n:Image.open(O/f'{n}.png'); pool=ThreadPoolExecutor(4); jobs=[]; put=lambda i,n,q=88:jobs.append(pool.submit(lambda:i.save(A/f'{n}.webp',quality=q,method=5,exact=False)))
def near(i,r=9): # a shadow only close to its piece, so that no box shows round the picture
    a=np.asarray(i.convert('RGBA')).copy(); m=Image.fromarray(((a[...,3]>150)*255).astype('uint8')); f=np.clip(np.asarray(m.filter(ImageFilter.GaussianBlur(r)),float)/255*2.6,0,1); f=np.where(a[...,3]>150,1,f); a[...,3]=(a[...,3]*f).astype('uint8'); return Image.fromarray(a)
if 'board' in what:
    K=['LR','DU','DR','DL','LU','RU','tR','oR','tD','oD','tL','oL','tU','oU','o']; C=168; D=C+8
    def cell(n): i=op(n).convert('RGB'); a=(i.width-C)//2; b=(i.height-C)//2; return i.crop((a-4,b-4,a+C+4,b+C+4))
    def close(k):   # how much of a picture is its track or lamp: further out the turf stays exactly as it is on a bare square
        y,x=np.mgrid[0:D,0:D]/C; x=x-D/C/2; y=y-D/C/2+.05; S={'L':(-1,0),'R':(1,0),'U':(0,-1),'D':(0,1)}; seg=lambda s:np.hypot(x-S[s][0]*np.clip(x*S[s][0]+y*S[s][1],0,9),y-S[s][1]*np.clip(x*S[s][0]+y*S[s][1],0,9)); step=lambda d,a,b:1-(lambda t:t*t*(3-2*t))(np.clip((d-a)/(b-a),0,1))
        if k[0]=='o': w=step(np.hypot(x,y),.42,.5); return np.maximum(w,step(seg(k[1]),.32,.44)) if len(k)>1 else w
        if k[0]=='t': return step(np.minimum(seg(k[1]),np.hypot(x,y)),.32,.44)
        a,b=(S[c] for c in k); d=np.abs(np.hypot(x-(a[0]+b[0])/2,y-(a[1]+b[1])/2)-.5) if a[0]+b[0] or a[1]+b[1] else np.minimum(seg(k[0]),seg(k[1])); return step(d,.32,.44)
    s=Image.new('RGB',(D*16,D*8)); e=cell('c0-empty'); E=np.asarray(e,float)
    for j in range(8):
        for i,k in enumerate(K): w=close(k)[...,None]; s.paste(Image.fromarray((np.asarray(cell(f'c{j}-{k}'),float)*w+E*(1-w)+.5).astype('uint8')),(i*D,j*D))
        s.paste(e,(15*D,j*D))
    put(s,'rails-2',89); t=e.crop((4,4,4+C,4+C)); put(t,'tile-2')
    B=[op('bridge-'+n).convert('RGBA') for n in['bare']+[str(j) for j in range(8)]+['bed']]; H=min(B[0].size); fit=lambda i:i.resize((H,H),Image.LANCZOS); b=Image.new('RGBA',(H*10,H))
    for i,p in enumerate(B): b.paste(near(fit(p),12) if i<9 else fit(p),(i*H,0))
    put(b,'bridge-2'); q=Image.new('RGBA',(H,H)); m=round(H/1.2); q.paste(t.resize((m,m)),((H-m)//2,(H-m)//2)); [q.alpha_composite(fit(p)) for p in(B[9],near(fit(B[0]),12))]; put(q,'bridge')
    L=[op(f'loco{k}').convert('RGBA') for k in range(16)]; H=L[0].height; l=Image.new('RGBA',(H*16,H)); [l.paste(near(p.resize((H,H)),8),(k*H,0)) for k,p in enumerate(L)]; put(l,'loco-2')
    i=op('rim').convert('RGBA'); put(i.crop((0,i.height-60,i.width,i.height)),'rails-front-2'); put(near(op('hud'),16),'hud-2')
    t=np.asarray(op('table').convert('RGB'),float); H,W=t.shape[:2]; y,x=np.mgrid[0:H,0:W]; d=np.hypot((x/W-.5)/.95,(y/H-.42)/.72); t*=np.clip(1.0-.95*d**1.5,.16,1)[...,None]; put(Image.fromarray(t.clip(0,255).astype('uint8')),'back2',86)
    for n in('undo','hint','restart','levels','menu','pause'): put(op('btn-'+n),f'btn-{n}-2')
    for j in range(8): put(op(f'dot{j}'),f'dot{j}-2')
    for n in('bar','wide-wood','wide-go','panel','ledge'): put(op(n),n+'-2')
    for n in('garden','yard','shop','water','seeds'): put(near(op('home-'+n),14),f'btn-{n}-2')
    put(near(op('home-levels'),14),'btn-grid-2'); put(near(op('btn-play'),14),'btn-play-2'); put(near(op('btn-next'),14),'next2'); put(near(op('btn-prev'),14),'prev2'); put(op('wide-wood'),'wide2')
    for n in('done','now','lock'): put(near(op('node-'+n),14),f'node-{n}-2')
    put(near(op('node-lock'),14),'lock2'); put(near(op('home-sign'),16),'sign2'); put(near(op('home-map'),16),'frame2')
    for n in('bare','empty','full'): put(op('road-'+n).convert('RGB'),f'road-{n}-2',80)
if 'garden' in what:
    put(op('garden-w2').convert('RGB'),'garden-w2',80)
    for n in[f'{k}{i}' for k in('plant','bud') for i in range(13,25)]+[f'train{i}' for i in range(1,21)]: put(near(op(n)),n,86)
[j.result() for j in jobs]
