import sys,json,numpy as np,cv2
sys.path.insert(0,'tex')
from render import *
L=json.load(open('levels.json'))
M,Hd=L['Medium 6x6'],L['Hard 7x7']
C=['#e3173e','#1673f0','#0ea653','#ffb000','#9a35dd','#ff5f0d','#12c4d4','#ff4fae']
F='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
# name, line style, frame(kind,a,b), tile(kind,a,b), backdrop(a,b), rim
W_=[('Potion Works','liquid',('wood','#3b1d0c','#9a5a2a'),('stone','#0f2a30','#35636b'),('#0d3a44','#03141a'),'#c98a3c'),
('Tiny Railway','lacquer',('wood','#a86a2c','#f0c27c'),('felt','#2f6b25','#79b948'),('#7ab8dd','#2f6d8f'),'#c58a48'),
('Prism Caves','crystal',('stone','#2a2040','#7a6a9c'),('stone','#0e0a1c','#34284e'),('#2c1b55','#08040f'),'#b9a7e0'),
('Frost Lake','snow',('ice','#7fb6dc','#e4f6ff'),('ice','#2f79a8','#a4dcf2'),('#bfe4f7','#4a8ab6'),'#e8f6ff'),
('Star Portals','neon',('metal','#303a5a','#aab6d8'),('metal','#080c1c','#232c4c'),('#1a2260','#02030c'),'#c8d2f0'),
('Lantern Garden','rope',('stone','#4c4a42','#a7a394'),('moss','#17301a','#5d8a34'),('#4a1f52','#12081c'),'#d9a441'),
('Sky Islands','yarn',('felt','#c9b995','#fff3d6'),('felt','#4f94cf','#a8d8f5'),('#5a9be0','#f0b98a'),'#f4e2b8'),
('Ember Forge','molten',('metal','#1d1715','#6f625c'),('lava','#140e0d','#453532'),('#5a1708','#0c0302'),'#8d8078'),
('Coral Current','jelly',('sand','#b98f55','#f6dca6'),('sand','#0a5570','#2c97a6'),('#0f8fa3','#032a44'),'#f0cf94'),
('Gear City','hose',('metal','#6b4612','#f0c96c'),('metal','#23262c','#6d737e'),('#5a4020','#130c05'),'#e6bd62')]
only=[int(a) for a in sys.argv[1:]]
for k,(name,style,fr,tl,bk,rim) in enumerate(W_):
    if only and k+1 not in only: continue
    lv=Hd if k in (2,4,6,7,9) else M; n=7 if lv is Hd else 6
    img=mix(bk[0],bk[1],np.clip(yy/H+(noise(200)-.5)*.5,0,1))*(.85+.3*noise(8,oct=2)[...,None])
    board=rrect(OX-42,OY-42,OX+S+42,OY+S+42,60)
    img=shadow(img,board,30,70,30,.65)
    alb,th,sp,pw=material(*fr)[:4]
    for dz in range(38,0,-2):   # thickness of the slab
        side=cv2.warpAffine(board,np.float32([[1,0,0],[0,1,dz]]),(W,H)); img=over(img,alb*(.34+.2*(1-dz/38)),side)
    img=over(img,light(alb,bevel(board,26)+th,sp,pw),board)
    well=rrect(OX-12,OY-12,OX+S+12,OY+S+12,34)
    img=over(img,img*.38,well)
    c=S/n; tiles=np.zeros((H,W),np.uint8)
    for j in range(n):
        for i in range(n): tiles|=rrect(OX+i*c+6,OY+j*c+6,OX+(i+1)*c-6,OY+(j+1)*c-6,c*.16)
    r=material(*tl); alb,th,sp,pw=r[:4]
    img=shadow(img,tiles,5,9,4,.5)
    lit=light(alb,bevel(tiles,13)+th,sp,pw)
    if len(r)>4: lit=np.clip(lit+(cv2.GaussianBlur(r[4],(0,0),3)*1.1)[...,None]*col('#ff6a10'),0,1)
    img=over(img,lit,tiles)
    pt=lambda q:(OX+(q%n+.5)*c,OY+(q//n+.5)*c)
    for j,p in enumerate(lv): img=draw_line(img,[pt(q) for q in p],C[j],style,c)
    for j,p in enumerate(lv):
        for q in (p[0],p[-1]): img=ball(img,*pt(q),c*.29,C[j],rim)
    vg=1-.35*(((xx-W/2)/W)**2+((yy-H/2)/H)**2)*1.6
    im=Image.fromarray((np.clip(img*vg[...,None],0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(im); f=ImageFont.truetype(F,64)
    for dx,dy,cc in ((0,7,(0,0,0)),(0,3,(90,60,20)),(0,0,(255,244,214))): d.text((500+dx,82+dy),name,font=f,fill=cc,anchor='mm',stroke_width=2 if dy==0 else 0,stroke_fill=(60,35,10))
    im.save(f'tex/{k+1:02d} {name}.jpg',quality=92); print(k+1,flush=True)
