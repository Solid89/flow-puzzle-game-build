import sys,json,numpy as np,cv2
sys.path.insert(0,'tex')
from render2 import *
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
    nc=len(lv); done=nc-2; shown=[p for p in lv[:done]]+[lv[done][:max(2,len(lv[done])//2)]]
    for j,p in enumerate(shown): img=draw_line(img,[pt(q) for q in p],C[j],style,c)
    for j,p in enumerate(lv):
        for q in (p[0],p[-1]): img=ball(img,*pt(q),c*.29,C[j],rim)
    fa,fth,fsp,fpw=material(*fr)[:4]
    def slab(img,m,depth=14,dark=0):
        img=shadow(img,m,8,depth+14,10,.5)
        for dz in range(depth,0,-2): img=over(img,fa*.32,cv2.warpAffine(m,np.float32([[1,0,0],[0,1,dz]]),(W,H)))
        return over(img,light(fa*(1-dark),bevel(m,20)+fth,fsp,fpw),m)
    R=lambda x,y,w,h,r: rrect(x,y,x+w,y+h,r)
    def disc(x,y,r): m=np.zeros((H,W),np.uint8); cv2.circle(m,(x,y),r,255,-1,cv2.LINE_AA); return m
    img=slab(img,disc(105,110,62)); img=slab(img,disc(895,110,62))
    img=slab(img,R(205,48,590,128,44)); img=slab(img,R(55,235,250,150,38)); img=slab(img,R(695,235,250,150,38)); img=slab(img,R(325,220,350,180,44))
    for m in (R(77,262,206,104,24),R(717,262,206,104,24),R(345,240,310,140,30),R(225,66,550,92,30)): img=over(img,img*.42,m)
    def star(cx,cy,r):
        a=np.arange(10)*np.pi/5-np.pi/2; rr=np.where(np.arange(10)%2,r*.46,r)
        m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.int32(np.c_[cx+rr*np.cos(a),cy+rr*np.sin(a)])],255,cv2.LINE_AA); return m
    for x,y,r,on in ((402,310,44,1),(500,294,56,1),(598,310,44,0)):
        m=star(x,y,r); img=shadow(img,m,5,9,5,.6)
        img=over(img,light(np.ones((H,W,1),np.float32)*col('#ffc41f' if on else '#4a4a52'),bevel(m,18)*1.6,.9 if on else .25,35),m)
    for x in (148,382,618,852):
        img=slab(img,disc(x,1660,84),18)
        img=over(img,img*.62,disc(x,1660,66))
    img=slab(img,R(80,1390,840,96,48),10); img=over(img,img*.35,R(100,1410,800,56,28))
    filled=sum(len(p) for p in shown); bar=R(106,1415,int(788*filled/(n*n)),46,23)
    img=over(img,light(np.ones((H,W,1),np.float32)*col('#35d06a'),bevel(bar,22),.8,30),bar)
    badge=disc(446,1592,32); img=shadow(img,badge,3,6,4,.5); img=over(img,light(np.ones((H,W,1),np.float32)*col('#e8263f'),bevel(badge,28),.8,30),badge)
    vg=1-.3*(((xx-W/2)/W)**2+((yy-H/2)/H)**2)*1.6
    im=Image.fromarray((np.clip(img*vg[...,None],0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(im)
    B='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    def T(x,y,t,sz,font=B,fill=(255,246,220)):
        f=ImageFont.truetype(font,sz); d.text((x,y+4),t,font=f,fill=(0,0,0),anchor='mm'); d.text((x,y),t,font=f,fill=fill,anchor='mm',stroke_width=2,stroke_fill=(45,25,10))
    T(500,97,name,44,F); T(500,137,f'World {k+1}  •  Level 12',26)
    for dy in (-22,0,22): d.rounded_rectangle([75,106+dy,135,116+dy],5,fill=(255,246,220),outline=(45,25,10),width=2)
    for x in (874,902): d.rounded_rectangle([x,84,x+16,136],5,fill=(255,246,220),outline=(45,25,10),width=2)
    T(180,290,'TIME',24); T(180,336,'01:24',44); T(820,290,'MOVES',24); T(820,336,str(done+1),48)
    T(500,362,f'3 stars: {nc} moves',24)
    T(500,1520,f'{filled} of {n*n} squares filled   •   {done} of {nc} colors',28)
    ink=(255,246,220)
    def arrow(cx,cy,a0,a1,head):
        d.arc([cx-32,cy-32,cx+32,cy+32],a0,a1,fill=ink,width=11)
        a=np.radians(head); x,y=cx+27*np.cos(a),cy+27*np.sin(a); s=1 if head==a1 else -1
        tx,ty=-np.sin(a)*s,np.cos(a)*s
        d.polygon([(x+tx*26,y+ty*26),(x+np.cos(a)*21,y+np.sin(a)*21),(x-np.cos(a)*21,y-np.sin(a)*21)],fill=ink)
    arrow(148,1664,200,70,200)
    d.ellipse([354,1620,410,1676],fill=(255,222,80),outline=(45,25,10),width=3); d.rounded_rectangle([366,1672,398,1702],6,fill=ink,outline=(45,25,10),width=3)
    arrow(618,1660,320,250,250)
    for i in range(3):
        for j in range(3): d.rounded_rectangle([816+i*26,1624+j*26,836+i*26,1644+j*26],5,fill=ink,outline=(45,25,10),width=2)
    T(446,1592,'3',32)
    for x,t in ((148,'Undo'),(382,'Hint'),(618,'Restart'),(852,'Levels')): T(x,1785,t,32)
    im.save(f'tex/screen {k+1:02d} {name}.jpg',quality=90); print(k+1,flush=True)
