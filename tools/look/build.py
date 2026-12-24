"""Packs the rendered pieces of the new look into game/art: python build.py FOLDER_OF_PICTURES"""
import sys; from pathlib import Path; from PIL import Image,ImageFilter; import numpy as np
O=Path(sys.argv[1]); A=Path(__file__).resolve().parents[2]/'game/art'; op=lambda n:Image.open(O/f'{n}.png'); from concurrent.futures import ThreadPoolExecutor; pool=ThreadPoolExecutor(4); jobs=[]; put=lambda i,n,q=90:jobs.append(pool.submit(lambda:i.save(A/f'{n}.webp',quality=q,method=5,exact=False)))
K=['LR','DU','DR','DL','LU','RU','tR','oR','tD','oD','tL','oL','tU','oU','o']; C=168; D=C+8
def cell(n): i=op(n).convert('RGB'); a=(i.width-C)//2; b=(i.height-C)//2; return i.crop((a-4,b-4,a+C+4,b+C+4))   # 4 pixels spare all round, so that no seam shows
# a tube shades the tile only close by; further out the tile stays exactly as it is without one, so that no square stands out
def close(k):
    y,x=np.mgrid[0:D,0:D]/C; x=x-D/C/2; y=y-D/C/2+.113; S={'L':(-1,0),'R':(1,0),'U':(0,-1),'D':(0,1)}; seg=lambda s:np.hypot(x-S[s][0]*np.clip(x*S[s][0]+y*S[s][1],0,9),y-S[s][1]*np.clip(x*S[s][0]+y*S[s][1],0,9)); step=lambda d,a,b:1-(lambda t:t*t*(3-2*t))(np.clip((d-a)/(b-a),0,1))
    if k[0] in 'to' : w=step(np.maximum(np.hypot(x,y+0*y) if len(k)==1 else np.minimum(seg(k[1]),np.hypot(x,y)),0),.25,.4); return np.maximum(w,step(np.hypot(x,y-.05),.42,.5)) if k[0]=='o' else w
    a,b=(S[c] for c in k); bend=a[0]+b[0] or a[1]+b[1]; d=np.abs(np.hypot(x-(a[0]+b[0])/2,y-(a[1]+b[1])/2)-.5) if bend else np.minimum(seg(k[0]),seg(k[1])); return step(d,.25,.4)
s=Image.new('RGB',(D*16,D*8)); e=cell('c0-empty'); E=np.asarray(e,float)
for j in range(8):
    for i,k in enumerate(K): w=close(k)[...,None]; s.paste(Image.fromarray((np.asarray(cell(f'c{j}-{k}'),float)*w+E*(1-w)+.5).astype('uint8')),(i*D,j*D))
    s.paste(e,(15*D,j*D))
put(s,'glass',91); put(e.crop((4,4,4+C,4+C)),'tile-1')
b=np.asarray(op('shade').convert('RGB'),float).mean(2); m=np.median(b[200:300,200:300]); r=np.clip(b/m,0,1); r[-14:]=r[-15]; a=Image.fromarray(((1-r)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(2)); z=Image.new('RGBA',a.size,(0,0,0,0)); z.putalpha(a); put(z,'glass-shade')
i=op('rim').convert('RGBA'); put(i.crop((0,i.height-60,i.width,i.height)),'glass-front'); put(op('hud'),'hud-1',88)
t=np.asarray(op('table').convert('RGB'),float); H,W=t.shape[:2]; y,x=np.mgrid[0:H,0:W]; d=np.hypot((x/W-.5)/.95,(y/H-.42)/.72); t*=np.clip(1.0-.95*d**1.5,.16,1)[...,None]; put(Image.fromarray(t.clip(0,255).astype('uint8')),'back1',86)
for n in('undo','hint','restart','levels','menu','pause'): put(op('btn-'+n),f'btn-{n}-1')
for n in('on','off'): i=op('star-'+n); j=Image.new('RGBA',i.size,(0,0,0,0)); j.paste(i,(6,3)); put(j,f'star-{n}-1')
for n in('right','left','up','down'): put(op('valve-'+n),f'valve-{n}-1')
for j in range(8): put(op(f'dot{j}'),f'dot{j}-1')
for n in('badge','bar','wide-wood','wide-go','panel'): put(op(n),n+'-1')
def near(i,r=9): # a shadow only close to its piece, so that no box shows round the picture
    a=np.asarray(i.convert('RGBA')).copy(); m=Image.fromarray(((a[...,3]>150)*255).astype('uint8')); f=np.clip(np.asarray(m.filter(ImageFilter.GaussianBlur(r)),float)/255*2.6,0,1); f=np.where(a[...,3]>150,1,f); a[...,3]=(a[...,3]*f).astype('uint8'); return Image.fromarray(a)
def small(i,k): j=Image.new('RGBA',i.size,(0,0,0,0)); t=i.resize((round(i.width*k),round(i.height*k)),Image.LANCZOS); j.paste(t,((i.width-t.width)//2,(i.height-t.height)//2)); return j
# the map, the garden, the plants, the bottles and the gifts
for n in[f'{k}{i}' for k in('plant','bud') for i in range(1,13)]+['sprout']+[f'flask{i}' for i in range(1,21)]+['gift-'+k for k in('water','seeds','coins','chest','hint')]+['btn-'+k for k in('garden','shelf','shop','water','seeds','next','prev','play')]+['icon-sound','icon-mute','icon-swap','node-done','node-now','node-lock','home-sign','home-map']+['sky-'+k for k in('day','night','autumn','winter','spring')]: put(op(n) if n.startswith('home') else near(small(op(n),.72 if n=='sky-day' else .85)) if n.startswith('sky') else near(op(n),14 if n[:3] in('btn','nod') else 9),n,86)
put(near(op('home-levels'),14),'btn-levels',86); put(op('ledge'),'ledge-1')
for n in('road-bare','road-empty','road-full','garden','garden-spring','garden-autumn','garden-winter'): put(op(n).convert('RGB'),n,80)
# ornaments, bed borders and worms
for n in['orn-'+k for k in('gnome','gold','flamingo','snowman','lantern')]+['edge-'+k for k in('candy','gem','shell','caps','gear')]+[f'worm{i}' for i in range(1,11)]+['mound-back','mound-front']: put(near(op(n)),n,86)
[j.result() for j in jobs]; print(sum(f.stat().st_size for f in A.iterdir() if f.stem.endswith('-1') or f.stem.startswith('glass') or f.stem=='back1')//1024,'KB')
