import json,random,lv
from PIL import Image,ImageDraw,ImageFont
COL=['#e8364f','#1f86f0','#18a866','#ffb80c','#a44de8','#ff6a1d','#20c8d0','#ff6fbf']
random.seed(11); out={}
for name,n,k,secs in [('Medium 6x6',6,5,200),('Hard 7x7',7,6,300)]:
    ps=lv.make(n,k,secs)
    if not ps: continue
    out[name]=ps
    W=1400; im=Image.new('RGB',(W,860),'#0a2434'); d=ImageDraw.Draw(im)
    f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',44)
    for side,(ox,title) in enumerate([(50,'Puzzle'),(730,'Answer')]):
        d.text((ox+310,60),f'{name} - {title}' if side==0 else title,font=f,fill='white',anchor='mm')
        oy=150; S=620; c=S/n
        d.rounded_rectangle([ox-18,oy-8,ox+S+18,oy+S+38],34,fill='#06151f'); d.rounded_rectangle([ox-18,oy-18,ox+S+18,oy+S+18],34,fill='#3d8796')
        for y in range(n):
            for x in range(n): d.rounded_rectangle([ox+x*c+4,oy+y*c+4,ox+x*c+c-4,oy+y*c+c-4],14,fill='#12374a',outline='#061a26',width=3)
        pt=lambda i:(ox+(i%n+.5)*c,oy+(i//n+.5)*c)
        for j,p in enumerate(ps):
            if side:
                q=[pt(i) for i in p]
                for dy,w,col in [(8,.36,'#041019'),(0,.36,COL[j]),(-5,.07,'#ffffff')]:
                    d.line([(x,y+dy) for x,y in q],fill=col,width=int(c*w),joint='curve')
                    for x,y in (q[0],q[-1]): pass
                    for x,y in q: r=c*w/2; d.ellipse([x-r,y+dy-r,x+r,y+dy+r],fill=col)
            for i in (p[0],p[-1]):
                x,y=pt(i); r=c*.34
                d.ellipse([x-r,y-r+8,x+r,y+r+8],fill='#041019'); d.ellipse([x-r,y-r,x+r,y+r],fill='#d9ab55')
                r2=r*.8; d.ellipse([x-r2,y-r2,x+r2,y+r2],fill=COL[j]); d.ellipse([x-r2*.55,y-r2*.7,x-r2*.05,y-r2*.25],fill='#ffffff')
    im.save(f'{name}.png')
json.dump(out,open('levels.json','w'))
