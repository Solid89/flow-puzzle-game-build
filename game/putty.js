// Makes the cream lettering look like raised putty: each letter is plumped, puffed up into a rounded height map
// and lit from the top left, like the icons in tools/render_game_art.py. Works on any text, so timers and counters match.
// The page's real text keeps its place (and is what screen readers use); the picture is laid exactly over it.
{
const L=[-.5007,-.6509,.5708],H=[-.2825,-.3672,.8862],letters=new Map(),words=new Map(),sheets=new WeakMap(),probe=document.createElement('canvas').getContext('2d',{willReadFrequently:true});
const rgb=c=>{probe.fillStyle=c;const h=probe.fillStyle;return[1,3,5].map(i=>parseInt(h.substr(i,2),16))};
function letter(font,px,ch,ink){
  const key=font+px+ch+ink;if(letters.has(key))return letters.get(key);
  const css=`700 ${px}px ${font}`,pad=Math.ceil(px*.34)+2;probe.font=css;const m=probe.measureText(ch);
  const w=Math.ceil(m.width)+pad*2,up=Math.ceil(m.fontBoundingBoxAscent),h=up+Math.ceil(m.fontBoundingBoxDescent)+pad*2;
  const make=read=>{const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d',{willReadFrequently:!!read});g.font=css;g.lineJoin=g.lineCap='round';return g};
  const put=(g,fat,dy=0)=>{g.lineWidth=fat*px;g.strokeText(ch,pad,pad+up+dy);g.fillText(ch,pad,pad+up+dy)},neat=font.includes('Game'),plump=neat?.004:.055,tall=Math.max(1,Math.round(px*(neat?.03:.055)));   // neat: Potion Works' ivory letters, crisp and without a dark edge
  // underneath: soft shadow, dark edge, and the side of the letter
  const base=make();base.fillStyle=base.strokeStyle='#2d190a';base.shadowColor='rgba(0,0,0,.65)';base.shadowBlur=px*.16;base.shadowOffsetX=px*.09;base.shadowOffsetY=px*.15;put(base,plump+(neat?.015:.13),tall/2);
  base.shadowColor='transparent';const c=rgb(ink);for(let d=tall;d>0;d--){base.fillStyle=base.strokeStyle=`rgb(${(neat?[c[0]*.66,c[1]*.55,c[2]*.42]:[c[0]*.5,c[1]*.4,c[2]*.28]).map(Math.round)})`;put(base,plump,d)}
  // the face: blow the shape up, then light every pixel
  const face=make(true);face.fillStyle=face.strokeStyle='#fff';put(face,plump);
  const im=face.getImageData(0,0,w,h),d=im.data,N=w*h,a=new Float32Array(N),u=new Float32Array(N),z=new Float32Array(N);
  for(let i=0;i<N;i++)a[i]=d[i*4+3]/255;
  const rounds=Math.min(220,Math.ceil((px*(neat?.05:.125))**2*1.6)+8);
  for(let k=0;k<rounds;k++)for(let y=1;y<h-1;y++)for(let i=y*w+1,e=i+w-2;i<e;i++)if(a[i]>.02)u[i]=a[i]*((u[i-1]+u[i+1]+u[i-w]+u[i+w])*.25+.25);
  for(let i=0;i<N;i++)u[i]=Math.sqrt(2*u[i]);
  for(let y=1;y<h-1;y++)for(let i=y*w+1,e=i+w-2;i<e;i++)z[i]=(u[i]*4+(u[i-1]+u[i+1]+u[i-w]+u[i+w])*2+u[i-w-1]+u[i-w+1]+u[i+w-1]+u[i+w+1])/16;
  for(let y=1;y<h-1;y++)for(let i=y*w+1,e=i+w-2;i<e;i++)if(a[i]){
    const nx=(z[i-1]-z[i+1])*.4,ny=(z[i-w]-z[i+w])*.4,q=1/Math.hypot(nx,ny,1),v=Math.min(1,(neat?.62:.52)+.47*Math.max(0,(nx*L[0]+ny*L[1]+L[2])*q)+.24*Math.max(0,(nx*H[0]+ny*H[1]+H[2])*q)**12);
    for(let j=0;j<3;j++)d[i*4+j]=Math.min(255,c[j]*1.06*v**[.75,1,1.4][j])}   // shaded parts turn warm, like clay
  const done=make();done.putImageData(im,0,0);   // a fresh canvas, which the graphics chip can copy quickly
  const out={base:base.canvas,face:done.canvas,pad,up,share:m.fontBoundingBoxAscent/(m.fontBoundingBoxAscent+m.fontBoundingBoxDescent)};
  if(letters.size>900)letters.clear();letters.set(key,out);return out}
// a whole word, kept so that a changing counter only has to draw what is new
function word(n,i,text,font,px,ink,k,at){   // k: real pixels per measured pixel
  const key=font+px+ink+' '+text;if(words.has(key))return words.get(key);
  const r=document.createRange(),parts=[...text].map((ch,j)=>{r.setStart(n,i+j);r.setEnd(n,i+j+1);return[letter(font,px,ch,ink),Math.round((r.getBoundingClientRect().left-at.left)*k)]});
  const pad=parts[0][0].pad,c=document.createElement('canvas');c.width=Math.max(...parts.map(([l,x])=>x+l.face.width));c.height=Math.max(...parts.map(([l])=>l.face.height));
  const g=c.getContext('2d');for(const layer of ['base','face'])for(const [l,x] of parts)g.drawImage(l[layer],x,0);
  const out={pic:c,pad,up:parts[0][0].up,share:parts[0][0].share};if(words.size>600)words.clear();words.set(key,out);return out}
function puff(el){
  const nodes=[...el.childNodes].filter(n=>n.nodeType==3&&n.data.trim());let c=sheets.get(el);
  if(!nodes.length){if(c)c.remove();el.classList.remove('puffed');return}
  const st=getComputedStyle(el),font=st.fontFamily,k=Math.max(2,Math.min(3,devicePixelRatio||1)),px=Math.round(parseFloat(st.fontSize)*k),ink=st.getPropertyValue('--ink').trim()||'#fff6dc',box=el.getBoundingClientRect(),todo=[],r=document.createRange();
  if(!box.width||px<4)return;const q=k*(el.offsetWidth||box.width)/box.width;   // undo any zoom that is playing right now
  for(const n of nodes)for(const m of n.data.matchAll(/[^\s\u00a0]+/g)){r.setStart(n,m.index);r.setEnd(n,m.index+m[0].length);const b=r.getBoundingClientRect();if(!b.width)continue;
    const w=word(n,m.index,m[0],font,px,ink,q,b);todo.push([w.pic,Math.round((b.left-box.left)*q)-w.pad,Math.round((b.top-box.top+b.height*w.share)*q)-w.up-w.pad])}
  if(!todo.length)return;
  const x=Math.min(...todo.map(t=>t[1])),y=Math.min(...todo.map(t=>t[2])),w=Math.max(...todo.map(t=>t[1]+t[0].width))-x,h=Math.max(...todo.map(t=>t[2]+t[0].height))-y;
  if(!c)sheets.set(el,c=document.createElement('canvas'));const g=c.getContext('2d');
  if(c.width<w||c.height<h||c.width>w*1.6){c.width=w;c.height=h}else g.clearRect(0,0,c.width,c.height);
  c.style.cssText=`left:${x/k}px;top:${y/k}px;width:${c.width/k}px;height:${c.height/k}px`;c.setAttribute('aria-hidden','true');
  for(const [pic,X,Y] of todo)g.drawImage(pic,X-x,Y-y);
  el.classList.add('puffed');if(c.parentNode!==el)el.append(c)}
const roots=()=>['stage','panel','home'].map(i=>document.getElementById(i)),all=()=>roots().forEach(r=>{puff(r);r.querySelectorAll('*').forEach(e=>e.localName!='canvas'&&puff(e))});
const watch=new MutationObserver(list=>{const hit=new Set();
  for(const m of list){if(m.type=='characterData'){if(m.target.parentElement)hit.add(m.target.parentElement);continue}
    const added=[...m.addedNodes],gone=[...m.removedNodes];if([...added,...gone].every(n=>n.localName=='canvas'))continue;
    hit.add(m.target);for(const n of added)if(n.nodeType==1){hit.add(n);n.querySelectorAll('*').forEach(e=>hit.add(e))}}
  hit.forEach(e=>e.isConnected&&e.localName!='canvas'&&puff(e))});
Promise.all(['Title','Label','Game'].map(f=>document.fonts.load(`700 40px ${f}`))).catch(()=>{}).then(()=>{
  roots().forEach(r=>watch.observe(r,{childList:true,characterData:true,subtree:true}));
  let t;new ResizeObserver(()=>{clearTimeout(t);t=setTimeout(()=>{letters.clear();words.clear();all()},60)}).observe(document.getElementById('stage'));all();
  let old=document.body.className;new MutationObserver(()=>{const c=document.body.className;if((c.includes('made'))!=old.includes('made')){const r=document.getElementById('stage');puff(r);r.querySelectorAll('*').forEach(e=>e.localName!='canvas'&&puff(e))}old=c}).observe(document.body,{attributeFilter:['class']})});
}
