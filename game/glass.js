// Draws Potion Works' board from pictures made in 3D (tools/look). Every square is one whole picture: the tile, and on it a bare
// spot, a marble, or a piece of glass tube lit and shaded where it lies. art/glass.webp holds a row for each colour. Lengths are design units.
class Glass{
  static KEYS=['LR','DU','DR','DL','LU','RU','tR','oR','tD','oD','tL','oL','tU','oU','o','empty'];
  static P=168;static D=176;          // pixels to a square in the picture, and from one to the next
  constructor(canvas,ready){this.c=canvas;this.g=canvas.getContext('2d');const pic=n=>{const i=new Image();i.onload=()=>{this.base=0;ready()};i.src=`art/${n}.webp`;return i};
    this.strip=pic('glass');this.shade=pic('glass-shade');this.front=pic('glass-front');this.still=document.createElement('canvas');this.part=document.createElement('canvas');this.floor=document.createElement('canvas');this.mask=document.createElement('canvas');this.paths=[];
    this.bub=Glass.bubble()}
  size(css){const w=Math.max(60,Math.round(Math.min(1260,css*840/920*Math.min(devicePixelRatio||1,3))));if(this.c.width!=w)for(const c of [this.c,this.still,this.part,this.floor,this.mask])c.width=c.height=w,this.base=0}
  static bubble(){const b=document.createElement('canvas'),q=b.getContext('2d');b.width=b.height=32;q.beginPath();q.arc(16,16,12,0,7);q.fillStyle='#ffffff38';q.fill();q.lineWidth=2.5;q.strokeStyle='#ffffffa0';q.stroke();q.beginPath();q.arc(12,11,3.6,0,7);q.fillStyle='#fff';q.fill();return b}
  // which side of square a the square b lies on
  side(a,b){return b-a==1?'R':a-b==1?'L':b>a?'D':'U'}
  key(p,i){const c=p[i],a=i?this.side(c,p[i-1]):'',b=i<p.length-1?this.side(c,p[i+1]):'';return a&&b?[a,b].sort().join(''):(c in this.dots?'o':'t')+(a||b)}
  put(g,j,k,c){const P=Glass.P,n=this.n,s=this.c.width/n,x=Math.round(c%n*s),y=Math.round((c/n|0)*s);g.drawImage(this.strip,Glass.KEYS.indexOf(k)*Glass.D+4,j*Glass.D+4,P,P,x,y,Math.round((c%n+1)*s)-x,Math.round(((c/n|0)+1)*s)-y)}
  shadeOver(g){g.globalCompositeOperation='source-atop';g.drawImage(this.shade,0,0,this.c.width,this.c.width);g.globalCompositeOperation='source-over'}
  // the point t squares along a rounded path, and the direction there
  static at(pts,t){let i=1;while(i<pts.length-1&&pts[i][2]<t)i++;const a=pts[i-1],b=pts[i]||a,k=Math.min(1,Math.max(0,(t-a[2])/(b[2]-a[2]||1))),dx=b[0]-a[0],dy=b[1]-a[1],L=Math.hypot(dx,dy)||1;return[a[0]+dx*k,a[1]+dy*k,dx/L,dy/L]}
  compose(lines,ghosts){const g=this.still.getContext('2d'),W=this.c.width,n=this.n,s=W/n,up=.113*s,R=.205*s;
    if(this.base!=n){this.base=n;const f=this.floor.getContext('2d');for(let c=0;c<n*n;c++)this.put(f,0,'empty',c);this.shadeOver(f)}
    g.globalAlpha=1;g.drawImage(this.floor,0,0);for(const c in this.dots)this.put(g,this.dots[c],'o',+c);
    this.paths=[];
    for(const {color:j,cells:p,T} of lines){if(T<.02||p.length<2)continue;
      const pts=Liquid.curve(p,n,W);this.paths.push({pts,T,j});
      if(T>p.length-1.004){p.forEach((c,i)=>this.put(g,j,this.key(p,i),c));continue}
      // the end that is still moving: the last two squares are uncovered up to T, and a round end is laid there
      const k=Math.floor(T),q=p.slice(0,k+2);for(let i=0;i<k;i++)this.put(g,j,this.key(q,i),p[i]);
      const h=this.part.getContext('2d');h.clearRect(0,0,W,W);this.put(h,j,this.key(q,k),p[k]);this.put(h,j,this.key(q,k+1),p[k+1]);
      const cut=Liquid.cut(pts,T),[x,y,dx,dy]=Glass.at(pts,T),m=this.mask.getContext('2d'),o=Glass.at(pts,Math.max(0,k-1)),F=.45*s,fade=m.createLinearGradient(x-dx*F,y-up-dy*F,x,y-up);
      // the tube itself ends sharply under its round end; its shade on the tiles fades out before that
      m.clearRect(0,0,W,W);m.lineJoin='round';m.beginPath();m.moveTo(o[0],o[1]-up);cut.forEach(a=>a[2]>k-1&&m.lineTo(a[0],a[1]-up));fade.addColorStop(0,'#000');fade.addColorStop(1,'#0000');m.strokeStyle=fade;m.lineWidth=s;m.stroke();m.strokeStyle='#000';m.lineWidth=R*2.06;m.stroke();
      h.globalCompositeOperation='destination-in';h.drawImage(this.mask,0,0);h.globalCompositeOperation='source-over';
      const e=g.createRadialGradient(x+R*.4,y-up+R*.65,R*.3,x+R*.4,y-up+R*.65,R*1.5);e.addColorStop(0,'#000a');e.addColorStop(1,'#0000');g.fillStyle=e;g.fillRect(x-R*2,y-up-R*2,R*4.5,R*4.5);
      g.drawImage(this.part,0,0);
      const from=Math.abs(dx)>Math.abs(dy)?dx>0?'L':'R':dy>0?'U':'D',P=Glass.P;g.save();g.beginPath();g.ellipse(x,y-up,R,R*1.035,0,0,7);g.clip();g.drawImage(this.strip,Glass.KEYS.indexOf('t'+from)*Glass.D+4,j*Glass.D+4,P,P,x-s/2,y-s/2,s,s);g.restore()}
    for(const {color:j,cells:p,ghost} of ghosts){g.globalAlpha=ghost;p.forEach((c,i)=>c in this.dots||this.put(g,j,this.key(p,i),c))}g.globalAlpha=1;
    this.shadeOnly(g,lines,ghosts);
    if(this.front.width)g.drawImage(this.front,0,W-this.front.height*W/this.front.width,W,this.front.height*W/this.front.width)}
  shadeOnly(g,lines,ghosts){const n=this.n,s=this.c.width/n,on=new Set(Object.keys(this.dots).map(Number));for(const l of lines)if(l.T>=.02)l.cells.slice(0,Math.round(l.T)+1).forEach(c=>on.add(c));   // the bare squares have their shade already
    g.save();g.beginPath();for(const c of on)g.rect(Math.round(c%n*s),Math.round((c/n|0)*s),s,s);g.clip();g.drawImage(this.shade,0,0,this.c.width,this.c.width);g.restore()}
  // lines: [{color,cells,T}], T squares along. ghosts: the same with ghost, how solid. pulse: how far the light has run, in squares
  draw(n,dots,lines,ghosts,pulse,time,busy){if(!this.strip.width||!this.shade.width)return;this.n=n;this.dots=dots;if(busy||ghosts.length||this.base!=n)this.compose(lines,ghosts);
    const g=this.g,W=this.c.width,s=W/n,up=.113*s;g.drawImage(this.still,0,0);
    if(time)this.paths.forEach(({pts,T},q)=>{for(let i=0,m=Math.ceil(T/.62);i<m;i++){   // bubbles drift along inside the tubes
      const id=i*7+q*31,h=v=>{const f=Math.sin(id*12.9898+v*78.233)*43758.5453;return f-Math.floor(f)},t=(i*.62+h(1)*.5+time*(.1+.08*h(2)))%T;if(t<.42||t>T-.42)continue;
      const [x,y,dx,dy]=Glass.at(pts,t),o=(h(3)-.5)*.22*s+Math.sin(time*1.6+id)*.012*s,r=s*(.022+.035*h(4)**2);g.globalAlpha=Math.min(1,(t-.42)*5,(T-.42-t)*5);g.drawImage(this.bub,x-dy*o-r,y-up+dx*o-r,r*2,r*2)}});g.globalAlpha=1;
    if(pulse!==undefined){g.globalCompositeOperation='lighter';for(const {pts,T} of this.paths){if(pulse<0||pulse>T)continue;const [x,y]=Glass.at(pts,pulse),r=.42*s,e=g.createRadialGradient(x,y-up,1,x,y-up,r);e.addColorStop(0,'#fffc');e.addColorStop(.35,'#fff6');e.addColorStop(1,'#fff0');g.fillStyle=e;g.fillRect(x-r,y-up-r,r*2,r*2)}g.globalCompositeOperation='source-over'}}
}
// The map of Potion Works: one long glass tube over dark tiles, filled with potion as far as the player has come. Its pictures are
// 540 units tall and repeat: bare tiles, empty tube, full tube. draw() uncovers the last two along the way.
class GlassRoad{
  constructor(canvas,shadow,edge,w,h){this.c=canvas;this.sc=shadow;this.edge=edge;this.vw=w;this.vh=h;this.top=0;shadow.style.display='none';
    const pic=n=>{const i=new Image();i.onload=()=>this.onready&&this.onready();i.src=`art/${n}.webp`;return i};[this.bare,this.empty,this.full]=['road-bare','road-empty','road-full'].map(pic);this.still=document.createElement('canvas')}
  size(css){const w=Math.max(60,Math.round(Math.min(1050,css*Math.min(devicePixelRatio||1,3),4000*this.vw/this.vh)));if(this.c.width!=w)for(const c of [this.c,this.still]){c.width=w;c.height=Math.round(w*this.vh/this.vw)}}
  tile(g,pic,k){const H=540*k;for(let y=-(this.top%540)*k;y<this.c.height;y+=H)g.drawImage(pic,0,Math.floor(y),this.c.width,Math.ceil(H)+1)}
  along(g,pic,pts,k,wide){const h=this.still.getContext('2d');h.globalCompositeOperation='source-over';this.tile(h,pic,k);h.globalCompositeOperation='destination-in';h.lineWidth=wide*k;h.lineCap=h.lineJoin='round';h.beginPath();pts.forEach((p,i)=>h[i?'lineTo':'moveTo']((p[0]+this.edge)*k,(p[1]+this.edge-17.7)*k));h.stroke();g.drawImage(this.still,0,0)}
  draw(T,W,time,dirty){if(!this.bare.width||!this.empty.width||!this.full.width)return;const g=this.c.getContext('2d'),k=this.c.width/this.vw,pts=T[1]?.pts;
    if(!this.base){this.base=document.createElement('canvas');this.lit=document.createElement('canvas');dirty=true}const far=pts?pts.at(-1)[2]:0;
    if(dirty){this.base.width=this.c.width;this.base.height=this.c.height;const b=this.base.getContext('2d');this.tile(b,this.bare,k);this.along(b,this.empty,T[0].pts,k,190)}
    if(dirty||far!=this.far){this.far=far;this.lit.width=this.c.width;this.lit.height=this.c.height;const b=this.lit.getContext('2d');b.drawImage(this.base,0,0);if(pts)this.along(b,this.full,pts,k,74)}   // also while the potion is flowing on
    g.drawImage(this.lit,0,0);
    if(pts&&time){this.bub??=Glass.bubble();const L=pts.at(-1)[2],h=(i,v)=>{const f=Math.sin(i*12.9898+v*78.233)*43758.5453;return f-Math.floor(f)};
      for(let i=0,m=Math.ceil(L/.3);i<m;i++){const t=(i*.3+h(i,1)*.2+time*(.05+.05*h(i,2)))%L,[x,y,dx,dy]=Glass.at(pts,t);if(y<-60||y>this.vh+60)continue;
        const o=(h(i,3)-.5)*46+Math.sin(time*1.5+i)*2,r=3.5+6*h(i,4)**2;g.globalAlpha=Math.min(1,t*8,(L-t)*8);g.drawImage(this.bub,(x+this.edge-dy*o-r)*k,(y+this.edge-17.7+dx*o-r)*k,r*2*k,r*2*k)}g.globalAlpha=1}}
}
