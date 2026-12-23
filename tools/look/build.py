"""Packs the rendered pieces of the new look into game/art: python build.py FOLDER_OF_PICTURES"""
import sys; from pathlib import Path; from PIL import Image,ImageFilter; import numpy as np
O=Path(sys.argv[1]); A=Path(__file__).resolve().parents[2]/'game/art'; op=lambda n:Image.open(O/f'{n}.png'); put=lambda i,n,q=90:i.save(A/f'{n}.webp',quality=q,method=6,exact=False)
K=['LR','DU','DR','DL','LU','RU','tR','oR','tD','oD','tL','oL','tU','oU','o']; C=168; D=C+8
def cell(n): i=op(n).convert('RGB'); a=(i.width-C)//2; b=(i.height-C)//2; return i.crop((a-4,b-4,a+C+4,b+C+4))   # 4 pixels spare all round, so that no seam shows
s=Image.new('RGB',(D*16,D*8)); e=cell('c0-empty')
for j in range(8):
    for i,k in enumerate(K): s.paste(cell(f'c{j}-{k}'),(i*D,j*D))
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
print(sum(f.stat().st_size for f in A.iterdir() if f.stem.endswith('-1') or f.stem.startswith('glass') or f.stem=='back1')//1024,'KB')
