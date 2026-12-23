# Puts the rendered pictures together for the trial page.
import json,sys; from PIL import Image,ImageFilter; import numpy as np
H='./'; P='page/'
L=next(json.loads(l.strip().rstrip(',')) for l in open('../game/levels.js') if '"level": 11,' in l)['lines']
K=['H','V','h','v','RD','LD','LU','RU','tR','oR','tD','oD','tL','oL','tU','oU','o']; C=144
cut=lambda n:(lambda i:i.crop(((i.width-C)//2,(i.height-C)//2,(i.width-C)//2+C,(i.height-C)//2+C)))(Image.open(H+f'out/{n}.png').convert('RGB'))
s=Image.new('RGB',(C*17,C*len(L)))
for j,l in enumerate(L):
    for i,k in enumerate(K): s.paste(cut(f"c{l['color']}-{k}"),(i*C,j*C))
s.save(P+'strip.webp',quality=90,method=6)
bg=Image.open(H+'out/bg.png').convert('RGB'); bg.save(P+'bg.webp',quality=90,method=6)
b=np.asarray(bg.crop((96,648,1104,1656)).filter(ImageFilter.GaussianBlur(5)),float)+2; e=np.asarray(Image.fromarray(np.tile(np.asarray(cut('c5-empty')),(7,7,1))).filter(ImageFilter.GaussianBlur(5)),float)+2
r=np.clip(b/e,0,1).mean(2); r[975:]=r[974]; print('shade by square',[[round(float(r[y*C+30:y*C+114,x*C+30:x*C+114].mean()),2) for x in range(7)] for y in range(7)])
Image.fromarray((r*255).astype('uint8')).convert('RGB').save(P+'shade.webp',quality=85)
for n in('dull','bar'): Image.open(H+f'out/{n}.png').convert('RGB').save(P+n+'.webp',quality=90,method=6)
Image.open(H+'out/digits.png').save(P+'digits.webp',quality=92,method=6)
Image.open(H+'old.png').convert('RGB').resize((800,1448),Image.LANCZOS).save(P+'old.webp',quality=88)
t=open(P+'index.html').read(); a=t.index('/*LINES*/'); z=t.index(',KEYS='); t=t[:a]+'/*LINES*/'+json.dumps([{'path':l['path']} for l in L]).replace(' ','')+t[z:]
t=t.replace('The level in the current look, solved','The level in the current look, one line left to draw').replace('The same level in the new look, solved','The same level in the new look, one line left to draw'); open(P+'index.html','w').write(t)
