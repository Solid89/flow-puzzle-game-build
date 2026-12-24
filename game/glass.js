// Draws the boards made of whole pictures: first Potion Works, further down Tiny Railway. Potion Works' board comes from pictures made in 3D (tools/look). Every square is one whole picture: the tile, and on it a bare
// spot, a marble, or a piece of glass tube lit and shaded where it lies. art/glass.webp holds a row for each colour. Lengths are design units.
class Glass{
  static KEYS=['LR','DU','DR','DL','LU','RU','tR','oR','tD','oD','tL','oL','tU','oU','o','empty'];
  static P=168;static D=176;          // pixels to a square in the picture, and from one to the next
  constructor(canvas,ready){this.c=canvas;this.g=canvas.getContext('2d');this.up=.113;this.R=.205;const [strip,front]=this.pics();const pic=n=>{const i=new Image();i.onload=()=>{this.base=0;ready()};i.src=`art/${n}.webp`;return i};
    this.strip=pic(strip);this.shade=pic('glass-shade');this.front=pic(front);this.pic=pic;this.still=document.createElement('canvas');this.part=document.createElement('canvas');this.floor=document.createElement('canvas');this.mask=document.createElement('canvas');this.paths=[];
    this.bub=Glass.bubble()}
  pics(){return['glass','glass-front']}
  size(css){const w=Math.max(60,Math.round(Math.min(1260,css*840/920*Math.min(devicePixelRatio||1,3))));if(this.c.width!=w||this.still.width!=w)for(const c of [this.c,this.still,this.part,this.floor,this.mask])c.width=c.height=w,this.base=0}
  static bubble(){const b=document.createElement('canvas'),q=b.getContext('2d');b.width=b.height=32;q.beginPath();q.arc(16,16,12,0,7);q.fillStyle='#ffffff38';q.fill();q.lineWidth=2.5;q.strokeStyle='#ffffffa0';q.stroke();q.beginPath();q.arc(12,11,3.6,0,7);q.fillStyle='#fff';q.fill();return b}
  // which side of square a the square b lies on
  side(a,b){return b-a==1?'R':a-b==1?'L':b>a?'D':'U'}
  key(p,i){const c=p[i],a=i?this.side(c,p[i-1]):'',b=i<p.length-1?this.side(c,p[i+1]):'';return a&&b?[a,b].sort().join(''):(c in this.dots?'o':'t')+(a||b)}
  put(g,j,k,c){const P=Glass.P,n=this.n,s=this.c.width/n,x=Math.round(c%n*s),y=Math.round((c/n|0)*s);g.drawImage(this.strip,Glass.KEYS.indexOf(k)*Glass.D+4,j*Glass.D+4,P,P,x,y,Math.round((c%n+1)*s)-x,Math.round(((c/n|0)+1)*s)-y)}
  shadeOver(g){g.globalCompositeOperation='source-atop';g.drawImage(this.shade,0,0,this.c.width,this.c.width);g.globalCompositeOperation='source-over'}
  // the point t squares along a rounded path, and the direction there
  static at(pts,t){let i=1;while(i<pts.length-1&&pts[i][2]<t)i++;const a=pts[i-1],b=pts[i]||a,k=Math.min(1,Math.max(0,(t-a[2])/(b[2]-a[2]||1))),dx=b[0]-a[0],dy=b[1]-a[1],L=Math.hypot(dx,dy)||1;return[a[0]+dx*k,a[1]+dy*k,dx/L,dy/L]}
  compose(lines,ghosts){const g=this.still.getContext('2d'),W=this.c.width,n=this.n,s=W/n,up=this.up*s,R=this.R*s;
    if(this.base!=n){this.base=n;const f=this.floor.getContext('2d');for(let c=0;c<n*n;c++)this.put(f,0,'empty',c);this.ground?.(f);this.shadeOver(f)}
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
      const from=Math.abs(dx)>Math.abs(dy)?dx>0?'L':'R':dy>0?'U':'D',P=Glass.P;g.save();g.beginPath();this.tip(g,x,y-up,R,from);g.clip();g.drawImage(this.strip,Glass.KEYS.indexOf('t'+from)*Glass.D+4,j*Glass.D+4,P,P,x-s/2,y-s/2,s,s);g.restore()}
    for(const {color:j,cells:p,ghost} of ghosts){g.globalAlpha=ghost;p.forEach((c,i)=>c in this.dots||this.put(g,j,this.key(p,i),c))}g.globalAlpha=1;this.above?.(g,lines,ghosts);
    this.shadeOnly(g,lines,ghosts);
    if(this.front.width)g.drawImage(this.front,0,W-this.front.height*W/this.front.width,W,this.front.height*W/this.front.width)}
  tip(g,x,y,R){g.ellipse(x,y,R,R*1.035,0,0,7)}   // the outline of the moving end
  shadeOnly(g,lines,ghosts){const n=this.n,s=this.c.width/n,on=new Set(Object.keys(this.dots).map(Number));for(const l of lines)if(l.T>=.02)l.cells.slice(0,Math.round(l.T)+1).forEach(c=>on.add(c));   // the bare squares have their shade already
    g.save();g.beginPath();for(const c of on)g.rect(Math.round(c%n*s),Math.round((c/n|0)*s),s,s);g.clip();g.drawImage(this.shade,0,0,this.c.width,this.c.width);g.restore()}
  // lines: [{color,cells,T}], T squares along. ghosts: the same with ghost, how solid. pulse: how far the light has run, in squares
  draw(n,dots,lines,ghosts,pulse,time,busy){if(!this.strip.width||!this.shade.width)return;this.n=n;this.dots=dots;if(busy||ghosts.length||this.base!=n)this.compose(lines,ghosts);
    const g=this.g,W=this.c.width,s=W/n,up=this.up*s;g.drawImage(this.still,0,0);
    this.life(g,s,up,time);g.globalAlpha=1;
    if(pulse!==undefined){g.globalCompositeOperation='lighter';for(const {pts,T} of this.paths){if(pulse<0||pulse>T)continue;const [x,y]=Glass.at(pts,pulse),r=.42*s,e=g.createRadialGradient(x,y-up,1,x,y-up,r);e.addColorStop(0,'#fffc');e.addColorStop(.35,'#fff6');e.addColorStop(1,'#fff0');g.fillStyle=e;g.fillRect(x-r,y-up-r,r*2,r*2)}g.globalCompositeOperation='source-over'}}
  life(g,s,up,time){if(time)this.paths.forEach(({pts,T},q)=>{for(let i=0,m=Math.ceil(T/.62);i<m;i++){   // bubbles drift along inside the tubes
      const id=i*7+q*31,h=v=>{const f=Math.sin(id*12.9898+v*78.233)*43758.5453;return f-Math.floor(f)},t=(i*.62+h(1)*.5+time*(.1+.08*h(2)))%T;if(t<.42||t>T-.42)continue;
      const [x,y,dx,dy]=Glass.at(pts,t),o=(h(3)-.5)*.22*s+Math.sin(time*1.6+id)*.012*s,r=s*(.022+.035*h(4)**2);g.globalAlpha=Math.min(1,(t-.42)*5,(T-.42-t)*5);g.drawImage(this.bub,x-dy*o-r,y-up+dx*o-r,r*2,r*2)}})}
}
// The map of Potion Works: one long glass tube over dark tiles, filled with potion as far as the player has come. Its pictures are
// 540 units tall and repeat: bare tiles, empty tube, full tube. draw() uncovers the last two along the way.
class GlassRoad{
  names(){return['road-bare','road-empty','road-full']}
  constructor(canvas,shadow,edge,w,h){this.c=canvas;this.sc=shadow;this.edge=edge;this.vw=w;this.vh=h;this.top=0;shadow.style.display='none';
    const pic=n=>{const i=new Image();i.onload=()=>this.onready&&this.onready();i.src=`art/${n}.webp`;return i};[this.bare,this.empty,this.full]=this.names().map(pic);this.still=document.createElement('canvas');this.up=17.7;this.wide=74}
  size(css){const w=Math.max(60,Math.round(Math.min(1050,css*Math.min(devicePixelRatio||1,3),4000*this.vw/this.vh)));if(this.c.width!=w||this.still.width!=w)for(const c of [this.c,this.still]){c.width=w;c.height=Math.round(w*this.vh/this.vw)}}
  tile(g,pic,k){const H=540*k;for(let y=-(this.top%540)*k;y<this.c.height;y+=H)g.drawImage(pic,0,Math.floor(y),this.c.width,Math.ceil(H)+1)}
  along(g,pic,pts,k,wide){const h=this.still.getContext('2d');h.globalCompositeOperation='source-over';this.tile(h,pic,k);h.globalCompositeOperation='destination-in';h.lineWidth=wide*k;h.lineCap=h.lineJoin='round';h.beginPath();pts.forEach((p,i)=>h[i?'lineTo':'moveTo']((p[0]+this.edge)*k,(p[1]+this.edge-this.up)*k));h.stroke();g.drawImage(this.still,0,0)}
  draw(T,W,time,dirty){if(!this.bare.width||!this.empty.width||!this.full.width)return;const g=this.c.getContext('2d'),k=this.c.width/this.vw,pts=T[1]?.pts;
    if(!this.base){this.base=document.createElement('canvas');this.lit=document.createElement('canvas');dirty=true}const far=pts?pts.at(-1)[2]:0;
    if(dirty){this.base.width=this.c.width;this.base.height=this.c.height;const b=this.base.getContext('2d');this.tile(b,this.bare,k);this.along(b,this.empty,T[0].pts,k,190)}
    if(dirty||far!=this.far){this.far=far;this.lit.width=this.c.width;this.lit.height=this.c.height;const b=this.lit.getContext('2d');b.drawImage(this.base,0,0);if(pts)this.along(b,this.full,pts,k,this.wide)}   // also while the potion is flowing on
    g.drawImage(this.lit,0,0);
    if(pts&&time)this.extras(g,pts,k,time,far)}
  extras(g,pts,k,time){this.bub??=Glass.bubble();const L=pts.at(-1)[2],h=(i,v)=>{const f=Math.sin(i*12.9898+v*78.233)*43758.5453;return f-Math.floor(f)};
      for(let i=0,m=Math.ceil(L/.3);i<m;i++){const t=(i*.3+h(i,1)*.2+time*(.05+.05*h(i,2)))%L,[x,y,dx,dy]=Glass.at(pts,t);if(y<-60||y>this.vh+60)continue;
        const o=(h(i,3)-.5)*46+Math.sin(time*1.5+i)*2,r=3.5+6*h(i,4)**2;g.globalAlpha=Math.min(1,t*8,(L-t)*8);g.drawImage(this.bub,(x+this.edge-dy*o-r)*k,(y+this.edge-17.7+dx*o-r)*k,r*2*k,r*2*k)}g.globalAlpha=1}
}
// Tiny Railway: painted track over turf. A bridge is a deck laid over whatever passes below, and each line has an engine at its head.
class Rails extends Glass{
  constructor(canvas,ready){super(canvas,ready);this.up=.1;this.R=.225;this.deck=this.pic('bridge-2');this.loco=this.pic('loco-2');this.bridge={}}
  pics(){return['rails-2','rails-front-2']}
  static level(p,i){return Math.abs(p[i]-p[i?i-1:1])==1}            // is the line going across, left to right, at its square i?
  put(g,j,k,c){if(this.bridge[c]&&/[LR]/.test(k))return;super.put(g,j,k,c)}   // lines that go over a bridge are part of its deck
  plank(g,i,c,from=0,to=1){const n=this.n,s=this.c.width/n,H=this.deck.height,x=(c%n-.1)*s,y=((c/n|0)-.1)*s;g.drawImage(this.deck,(i+from)*H,0,(to-from)*H,H,x+from*1.2*s,y,(to-from)*1.2*s,1.2*s)}
  ground(f){if(this.deck.width)for(const c in this.bridge)this.plank(f,9,+c)}
  // an engine at (x,y), heading (dx,dy). Its shadow always falls the same way, so there is a picture for each of sixteen headings
  engine(g,x,y,dx,dy,s){Rails.engine(g,this.loco,x,y-.142*s,dx,dy,s)}
  static engine(g,pic,x,y,dx,dy,s){if(!pic.width||s<2)return;const a=Math.atan2(dy,dx),k=Math.round(a/(Math.PI/8)),H=pic.height;g.save();g.translate(x,y);g.rotate(a-k*Math.PI/8);g.drawImage(pic,(k+16)%16*H,0,H,H,-s/2,-s/2,s,s);g.restore()}
  decks(g,lines,ghosts){if(!this.deck.width)return;for(const q in this.bridge){const c=+q;this.plank(g,0,c);
    for(const l of [...lines,...ghosts])l.cells.forEach((b,i)=>{if(b!=c||l.cells.length<2||!Rails.level(l.cells,i))return;const T=l.ghost?99:l.T,f=Math.min(1,Math.max(0,T-i+.5));if(!f)return;g.globalAlpha=l.ghost||1;
      const back=(i?l.cells[i]-l.cells[i-1]:l.cells[1]-l.cells[0])<0,e=f==1?1:.083+f*.833;back?this.plank(g,l.color+1,c,1-e,1):this.plank(g,l.color+1,c,0,e);g.globalAlpha=1})}}
  above(g,lines,ghosts){const s=this.c.width/this.n,heads=[];
    for(const {cells:p,T} of lines){if(T<.02||p.length<2)continue;const rest=p.length-1-T,at=Math.max(0,T-.28),[x,y,dx,dy]=Glass.at(Liquid.curve(p,this.n,this.c.width),at),k=Math.min(1,(T-.3)/.4,p.at(-1) in this.dots?rest/.5:1);if(k>.05)heads.push([x,y,dx,dy,k*s,p[Math.round(at)]])}
    this.train(g,heads,()=>this.decks(g,lines,ghosts))}
  train(g,heads,decks){const low=h=>this.bridge[h[5]]&&Math.abs(h[3])>Math.abs(h[2]);heads.filter(low).forEach(h=>this.engine(g,...h));decks();heads.filter(h=>!low(h)).forEach(h=>this.engine(g,...h))}
  draw(n,dots,lines,ghosts,pulse,time,busy){if(!this.strip.width||!this.shade.width)return;this.n=n;this.dots=dots;if(busy||ghosts.length||this.base!=n)this.compose(lines,ghosts);const g=this.g;g.drawImage(this.still,0,0);
    if(pulse===undefined)return;const heads=[];   // the level is done: a train runs down every line
    for(const {cells:p} of lines){const W=this.c.width;if(p.length<2||pulse<0||pulse>p.length-1)continue;const [x,y,dx,dy]=Glass.at(Liquid.curve(p,n,W),pulse);heads.push([x,y,dx,dy,W/n,p[Math.round(pulse)]])}
    this.train(g,heads,()=>heads.some(h=>this.bridge[h[5]])&&this.decks(g,lines,[]))}
}
// The railway's map: sleepers in gravel, with finished track as far as the player has come, and a little engine out on it.
class RailRoad extends GlassRoad{
  names(){return['road-bare-2','road-empty-2','road-full-2']}
  constructor(...a){super(...a);this.up=4;this.wide=100;this.loco=new Image();this.loco.src='art/loco-2.webp'}
  extras(g,pts,k,time,far){const L=pts.at(-1)[2],on=far!=this.was;this.was=far;if(on)this.seen=time;const S=Math.min(L,5),u=on||time-this.seen<.3?0:((time-this.seen-.3)*.45)%(2*S),[x,y,dx,dy]=Glass.at(pts,L-(u>S?2*S-u:u)),b=u&&u<S?-1:1;
    if(L>.4)Rails.engine(g,this.loco,(x+this.edge)*k,(y+this.edge-18)*k,dx*b,dy*b,140*k)}
}
// Prism Caves: veins of cut crystal over cave rock. Three lines meet under each prism, so a line only fills its own side of that square.
class Veins extends Glass{
  constructor(canvas,ready){super(canvas,ready);this.up=.07;this.R=.215;this.prism={};this.star=Veins.glint()}
  pics(){return['veins-3','veins-front-3']}
  static glint(){const b=document.createElement('canvas'),q=b.getContext('2d');b.width=b.height=48;const e=q.createRadialGradient(24,24,0,24,24,13);e.addColorStop(0,'#fffa');e.addColorStop(1,'#fff0');q.fillStyle=e;q.fillRect(0,0,48,48);q.fillStyle='#fff';q.beginPath();for(let i=0;i<8;i++){const a=i*Math.PI/4,r=i%2?3:23;q.lineTo(24+r*Math.cos(a),24+r*Math.sin(a))}q.fill();return b}
  put(g,j,k,c){if(!this.prism[c]||k[0]!='t')return super.put(g,j,k,c);
    const n=this.n,s=this.c.width/n,x=(c%n+.5)*s,y=((c/n|0)+.5)*s,[a,b]={L:[-1,0],R:[1,0],U:[0,-1],D:[0,1]}[k[1]],h=s*.52;g.save();g.beginPath();g.moveTo(x,y);g.lineTo(x+(a-b)*h,y+(b+a)*h);g.lineTo(x+(a+b)*h,y+(b-a)*h);g.clip();super.put(g,j,k,c);g.restore()}
  tip(g,x,y,R,from){const [a,b]={L:[1,0],R:[-1,0],U:[0,1],D:[0,-1]}[from];[[-1,-.96],[0,-.96],[.6,-.6],[.95,0],[.6,.6],[0,.96],[-1,.96]].forEach(([u,v])=>g.lineTo(x+(u*a-v*b)*R,y+(u*b+v*a)*R))}
  // now and then a facet catches the light
  static twinkle(g,pic,pts,T,q,time,size,at){for(let i=0,m=Math.ceil(T/.8);i<m;i++){const id=i*7+q*31,h=v=>{const f=Math.sin(id*12.9898+v*78.233)*43758.5453;return f-Math.floor(f)},u=time/(2.6+2*h(1))+h(2),t=(i+.15+.7*h(3+Math.floor(u)%5))*.8,w=(u%1)*4;if(w>1||t>T-.3||t<.3)continue;
    const [x,y,dx,dy]=Glass.at(pts,t),o=(h(9+Math.floor(u)%4)-.5)*size*.9,r=size*(.22+.2*h(5))*Math.sin(w*Math.PI);at(x-dy*o,y+dx*o,r)}}
  life(g,s,up,time){if(time)this.paths.forEach(({pts,T},q)=>Veins.twinkle(g,this.star,pts,T,q,time,s*.34,(x,y,r)=>g.drawImage(this.star,x-r,y-up-r,r*2,r*2)))}
}
// The caves' map: a dull seam in the rock that has turned to glowing crystal as far as the player has come.
class CaveRoad extends GlassRoad{
  names(){return['road-bare-3','road-empty-3','road-full-3']}
  constructor(...a){super(...a);this.up=10;this.wide=84;this.star=Veins.glint()}
  extras(g,pts,k,time){Veins.twinkle(g,this.star,pts,pts.at(-1)[2],1,time,70,(x,y,r)=>y>-60&&y<this.vh+60&&g.drawImage(this.star,(x+this.edge-r)*k,(y+this.edge-this.up-r)*k,r*2*k,r*2*k))}
}
