{
const $=id=>document.getElementById(id),KEY='flowpuzzle.v1',BOARD=840,PAD=40,HINTS=3;
const TO={right:[1,0],left:[-1,0],down:[0,1],up:[0,-1]};
const load=()=>{try{return JSON.parse(localStorage.getItem(KEY))||{}}catch{return{}}};
let save={best:{},seen:{},...load()};
const G={};                 // the level being played
let stroke=null,open=null,home=true;  // the line under the finger; the panel that is open; is the main page showing
const liquid=new Liquid($('liquid'),$('shadow'),PAD);

/* ---------- level ---------- */
function start(i,was){
  const L=LEVELS[i],n=L.size;stroke=null;clearTimeout(G.say);G.say=0;
  Object.assign(G,{i,L,n,C:BOARD/n,paths:L.lines.map(()=>[]),moves:0,last:-1,ms:0,hints:HINTS,undo:[],won:false},was);
  G.dot={};G.valve={};L.lines.forEach((l,j)=>{G.dot[l.path[0]]=j;G.dot[l.path[l.path.length-1]]=j});
  for(const v of L.valves)G.valve[v.at]=TO[v.to];
  G.show=L.lines.map(()=>({cells:[],T:0}));G.pulse=null;G.dirty=true;
  const at=(c,off,w,h)=>{const s=G.C/168;return`--x:${(c%n+.5)*G.C-off*s};--y:${((c/n|0)+.5)*G.C-off*s};--w:${w*s};--h:${h*s};`};
  $('board').style.backgroundImage=`url(art/board${n}.webp)`;
  $('under').innerHTML=L.valves.map(v=>`<div class="s" style="${at(v.at,100,200,200)}background-image:url(art/valve-${v.to}-under.webp)"></div>`).join('');
  $('over').innerHTML=L.valves.map(v=>`<div class="s valve" data-c="${v.at}" style="${at(v.at,100,200,200)}--dx:${TO[v.to][0]};--dy:${TO[v.to][1]};background-image:url(art/valve-${v.to}-over.webp)"></div>`).join('')
    +L.lines.map((l,j)=>[l.path[0],l.path[l.path.length-1]].map(c=>`<div class="s dot" data-j="${j}" data-c="${c}" style="${at(c,80,200,210)}background-image:url(art/dot${l.color}.webp)"></div>`).join('')).join('');
  write('where',`World 1  •  Level ${L.level}`);write('par',`3 stars: ${L.lines.length} moves`);
  hud(true);keep();
}
const done=j=>{const p=G.paths[j];return p.length>1&&G.dot[p[p.length-1]]===j};
const starsFor=m=>{const k=G.L.lines.length;return m<=k?3:m<=k+3?2:1};
const write=(id,t)=>{const e=$(id);if(e.textContent!==String(t))e.textContent=t};   // leave unchanged text alone
function hud(fresh){
  const k=G.L.lines.length,fill=G.paths.reduce((s,p)=>s+p.length,0),all=G.n**2,ok=G.L.lines.filter((l,j)=>done(j)).length;
  const need=G.L.lines.filter((l,j)=>!done(j)&&j!==G.last).length,s=starsFor(G.moves+need); // the best result still possible
  // judged when the finger lifts, not halfway through a line
  if(!stroke){let lost=0;document.querySelectorAll('#hud .star').forEach((e,i)=>{const on=i<s;if(on===e.classList.contains('on'))return;if(on){e.classList.add('on');clearTimeout(G.say);G.say=0}else{lost++;crack(e,!fresh)}});
    if(lost&&!fresh&&!full())say('Star lost! Undo to win it back')}
  write('moves',G.moves);write('left',G.hints);
  $('bar').style.setProperty('--w',784*fill/all);$('bar').style.visibility=fill?'visible':'hidden';
  if(!G.say)write('note',ok==k&&fill<all?`All joined! Now fill the last ${all-fill} square${all-fill>1?'s':''}`:`${fill} of ${all} squares filled  •  ${ok} of ${k} colors`);
}
function say(t){clearTimeout(G.say);write('note',t);G.say=setTimeout(()=>{G.say=0;hud()},2600)}
const id=L=>'1-'+L.level;    // world-level, the name progress is saved under
const clock=ms=>{const s=Math.floor(ms/1000);return String(Math.floor(s/60)).padStart(2,'0')+':'+String(s%60).padStart(2,'0')};
const state=()=>({...save,now:G.won?{id:id(G.L)}:{id:id(G.L),paths:G.paths,moves:G.moves,last:G.last,ms:Math.round(G.ms),hints:G.hints}});
function keep(){try{localStorage.setItem(KEY,JSON.stringify(state()))}catch{}}

/* ---------- drawing with a finger ---------- */
const nextTo=(a,b)=>{const d=Math.abs(a-b);return d==G.n||(d==1&&(a/G.n|0)==(b/G.n|0))};
// null if the line may go from square a to square b, otherwise what stops it
function stop(j,a,b){
  if(G.dot[b]!==undefined&&G.dot[b]!==j)return'dot';
  for(const c of [a,b]){const v=G.valve[c];if(v&&b-a!==v[0]+v[1]*G.n)return c}
  return null;
}
function where(e){const r=$('play').getBoundingClientRect(),k=920/r.width;return[((e.clientX-r.left)*k-PAD)/G.C,((e.clientY-r.top)*k-PAD)/G.C]}
const clampCell=v=>Math.max(0,Math.min(G.n-1,Math.floor(v)));
function grab(e){
  if(stroke||open||home||G.won||e.button>0)return;
  const [x,y]=where(e),c=clampCell(y)*G.n+clampCell(x);let j=G.dot[c],path=null;
  if(x<-.3||y<-.3||x>G.n+.3||y>G.n+.3)return;
  if(j!==undefined)path=[c];
  else{j=G.paths.findIndex(p=>p.includes(c));if(j>=0)path=G.paths[j].slice(0,G.paths[j].indexOf(c)+1);
    else{ // a near miss still picks up the closest dot or loose end
      let best=.85;const near=(cell,j2,p)=>{const d=Math.hypot(cell%G.n+.5-x,(cell/G.n|0)+.5-y);if(d<best){best=d;j=j2;path=p}};
      G.paths.forEach((p,k)=>p.length&&!done(k)&&near(p[p.length-1],k,p.slice()));
      for(const d in G.dot)near(+d,G.dot[d],[+d]);
      if(!path)return}}
  e.preventDefault();try{$('play').setPointerCapture(e.pointerId)}catch{}
  stroke={id:e.pointerId,j,path,x,y,snap:snap(),live:false,told:-1};
  document.querySelectorAll(`.dot[data-j="${j}"]`).forEach(d=>d.classList.add('on'));
  move(e);
}
const snap=()=>({paths:G.paths.map(p=>p.slice()),moves:G.moves,last:G.last});
function step(b){
  const s=stroke,p=s.path,a=p[p.length-1],k=p.indexOf(b);
  if(k>=0){p.length=k+1;return true}
  if(p.length>1&&G.dot[a]===s.j)return false;           // already joined
  const why=stop(s.j,a,b);if(why!==null){s.why=why;return false}
  p.push(b);return true;
}
function move(e){
  const s=stroke;if(!s||e.pointerId!==s.id)return;
  const evs=e.getCoalescedEvents?.()??[];let moved=false;s.why=null;
  for(const ev of evs.length?evs:[e]){
    const [x,y]=where(ev),N=Math.max(1,Math.ceil(Math.hypot(x-s.x,y-s.y)/.2)),x0=s.x,y0=s.y;
    for(let i=1;i<=N;i++){
      const X=x0+(x-x0)*i/N,Y=y0+(y-y0)*i/N,cx=clampCell(X),cy=clampCell(Y);
      // stay put until the finger is clearly inside the next square, so corners are not clipped by accident
      if(Math.abs(X-cx-.5)>.43&&X>0&&X<G.n||Math.abs(Y-cy-.5)>.43&&Y>0&&Y<G.n)continue;
      const goal=cy*G.n+cx;
      if(s.path.includes(goal)){if(goal!==s.path[s.path.length-1])moved=step(goal)||moved;continue}
      for(let g=0;g<2*G.n;g++){const h=s.path[s.path.length-1],dx=X-h%G.n-.5,dy=Y-(h/G.n|0)-.5;if(h===goal)break;
        const sx=cx-h%G.n?Math.sign(dx):0,sy=cy-(h/G.n|0)?Math.sign(dy)*G.n:0,o=Math.abs(dx)>Math.abs(dy)?[sx,sy]:[sy,sx];
        if(o.some(d=>d&&step(h+d)))moved=true;else break}
    }
    s.x=x;s.y=y}
  if(moved){s.live=true;s.told=-1;
    const mine=new Set(s.path);
    G.paths=s.snap.paths.map((p,j)=>{if(j===s.j)return s.path.slice();const k=p.findIndex(c=>mine.has(c));return k<0?p:k<2?[]:p.slice(0,k)});
    if(s.path.length>1&&done(s.j)&&!s.popped){s.popped=true;pop(s.j)}else if(!done(s.j))s.popped=false;
    G.dirty=true;hud();if(full())return drop({pointerId:s.id})}
  else if(typeof s.why=='number'&&s.told!==s.why){s.told=s.why;const v=document.querySelector(`.valve[data-c="${s.why}"]`);v.classList.remove('no');void v.offsetWidth;v.classList.add('no');
    const [vx,vy]=G.valve[s.why],h=s.path[s.path.length-1],back=h===s.why+vx+vy*G.n;
    say(back?'Wrong way! Start from the other dot':'Valves only go the way the arrow points')}
}
function pop(j){document.querySelectorAll(`.dot[data-j="${j}"]`).forEach(d=>{d.classList.remove('pop');void d.offsetWidth;d.classList.add('pop')})}
const full=()=>G.L.lines.every((l,j)=>done(j))&&G.paths.reduce((s,p)=>s+p.length,0)==G.n**2;
function drop(e){
  const s=stroke;if(!s||e.pointerId!==s.id)return;stroke=null;
  document.querySelectorAll('.dot.on').forEach(d=>d.classList.remove('on'));
  if(s.live){G.paths=G.paths.map(p=>p.length<2?[]:p);commit(s.snap,s.j)}
  G.dirty=true;
}
// One move = drawing one line. Carrying on with the same color does not cost another.
function commit(before,j){
  if(JSON.stringify(before.paths)===JSON.stringify(G.paths))return hud();
  G.undo.push(before);if(j!==G.last)G.moves++;G.last=j;hud();keep();if(full())win();
}
const play=$('play');
play.addEventListener('pointerdown',grab);play.addEventListener('pointermove',move);
for(const t of ['pointerup','pointercancel','lostpointercapture'])play.addEventListener(t,drop);
for(const t of ['touchmove','gesturestart','contextmenu','dblclick'])document.addEventListener(t,e=>{if(t!='touchmove'||!open&&!e.target.closest?.('#road'))e.preventDefault()},{passive:false});

/* ---------- buttons ---------- */
const free=()=>!stroke&&!open&&!home&&!G.won;
$('undo').onclick=()=>{if(!free())return;const u=G.undo.pop();if(!u)return say('Nothing to undo');Object.assign(G,u,{dirty:true});hud();keep()};
$('restart').onclick=()=>{if(!free())return;if(!G.moves&&!G.paths.some(p=>p.length))return;G.undo.push({...snap(),ms:G.ms});Object.assign(G,{paths:G.L.lines.map(()=>[]),moves:0,last:-1,ms:0,dirty:true});hud();keep()};
$('hint').onclick=()=>{if(!free())return;
  if(!G.hints)return say('No hints left on this level');
  const same=(p,q)=>p.length==q.length&&(p.every((c,i)=>c===q[i])||p.every((c,i)=>c===q[q.length-1-i]));
  const bad=G.L.lines.map((l,j)=>j).filter(j=>!same(G.paths[j],G.L.lines[j].path));
  const j=bad.find(j=>!done(j))??bad[0],b=snap(),ans=G.L.lines[j].path,mine=new Set(ans);
  G.paths=G.paths.map((p,k)=>{if(k===j)return ans.slice();const q=p.findIndex(c=>mine.has(c));return q<0?p:q<2?[]:p.slice(0,q)});
  G.hints--;G.dirty=true;pop(j);commit(b,j)};
$('levels').onclick=()=>free()&&goHome();
$('menu').onclick=()=>free()&&show('Menu',btn('Keep playing',close,1)+btn('Level map',goHome)+btn('How to play',()=>rules('all'))+'<claude-share hidden><button class="wide t">Share</button></claude-share>');
$('pause').onclick=()=>free()&&show('Paused',`<p>Level ${G.L.level}  •  ${clock(G.ms)}</p>`+btn('Keep playing',close,1),'dark');

/* ---------- panels ---------- */
let acts=[];
const btn=(t,f,go)=>`<button class="wide t${go?' go':''}" data-a="${acts.push(f)-1}">${t}</button>`;
const stars=(s,id='')=>`<span class="stars" ${id}>${[0,1,2].map(i=>`<span class="pic star${i<s?' on':''}"><i></i></span>`).join('')}</span>`;
function show(title,html,dark){$('panel').innerHTML=`<h1 class="serif">${title}</h1>${html}`;$('shade').className='open '+(dark||'');$('stage').inert=true;open=title;$('panel').querySelector('.go')?.focus({preventScroll:true,focusVisible:false})}
function close(){$('shade').className='';$('stage').inert=false;open=null;acts=[]}
$('panel').addEventListener('click',e=>{const b=e.target.closest('[data-a]');if(b)acts[b.dataset.a]()});
function rules(kind){acts=[];
  const pic=(...n)=>`<div>${n.map((f,i)=>`<i style="background-image:url(art/${f}.webp);${f[0]=='v'?'height:calc(150*var(--u));margin:calc(-75*var(--u)) 0 0 calc(-75*var(--u));':''}${n.length>1&&f[0]!='v'?`transform:translateX(calc(${i?38:-38}*var(--u))) scale(.8)`:''}"></i>`).join('')}</div>`;
  const R={join:`<div class="rule">${pic('dot0','dot0')}<p>Drag from a dot to its match.</p></div>`,fill:`<div class="rule">${pic('tile')}<p>Fill every square. Lines can’t cross.</p></div>`,
    star:`<div class="rule">${pic('star-on')}<p>One line is one move. Fewer moves, more stars.</p></div>`,
    valve:`<div class="rule">${pic('valve-right-under','valve-right-over')}<p>A valve only lets a line through the way its arrow points.</p></div>`};
  show(kind=='valve'?'New: one-way valve':'How to play',kind=='valve'?R.valve+'<p>Blocked? Start from the other dot.</p>':R.join+R.fill+(kind=='all'?R.valve:'')+R.star);
  $('panel').insertAdjacentHTML('beforeend',btn(kind=='all'?'Got it':'Start',()=>{if(kind!='all')save.seen[kind]=1;close();keep()},1))}
function win(){
  G.won=true;G.pulse=performance.now();const s=starsFor(G.moves),k=id(G.L),old=save.best[k],fast=old&&G.ms>=old.ms;
  save.best[k]={stars:Math.max(s,old?.stars||0),ms:Math.min(G.ms,old?.ms??1/0)};keep();
  const i=G.i;setTimeout(()=>{if(G.i!==i||!G.won)return;acts=[];const last=i==LEVELS.length-1;
    show(`Level ${G.L.level} complete!`,stars(0,'id="won"')+`<div class="score"><p>Moves<b>${G.moves}</b></p><p>Time<b>${clock(G.ms)}</b></p><p>Best time<b>${clock(save.best[k].ms)}</b></p></div>`
      +(last?'<p>That is every level so far. More are on the way.</p>'+btn('Level map',goHome,1):btn('Next level',()=>goHome(i+1),1))+btn('Play again',()=>{close();start(i)}));
    if(!fast&&old)$('panel').querySelector('.score p:last-child').firstChild.data='New best';
    award($('won').querySelectorAll('.star'),s)},1250);
}
addEventListener('keydown',e=>{if(e.key=='Escape'&&['Menu','Paused'].includes(open))close()});

/* ---------- stars ---------- */
const calm=matchMedia('(prefers-reduced-motion:reduce)'),unit=()=>$('stage').offsetWidth/1000,rnd=(a,b)=>a+Math.random()*(b-a);
// five pieces, one per point, with jagged edges that meet near the middle
const PIECES=[...Array(5)].map((_,k)=>{const at=(deg,d)=>{const a=deg*Math.PI/180;return`${(47+Math.cos(a)*d).toFixed(1)}% ${(48.5+Math.sin(a)*d).toFixed(1)}%`},t=-90+72*k,jag=[7,-9,8,-6,9];
  return`polygon(47% 50%,${at(t-36+jag[k],10)},${at(t-36,20)},${at(t-36,90)},${at(t,110)},${at(t+36,90)},${at(t+36,20)},${at(t+36+jag[(k+1)%5],10)})`});
function sparks(e,n,far){const u=unit();for(let i=0;i<n;i++){const p=document.createElement('u'),a=rnd(0,6.3),d=rnd(.45,1)*far*u,s=rnd(.5,1.3);p.className='spark';e.append(p);
  p.animate([{transform:`scale(${s})`,opacity:1},{transform:`translate(${Math.cos(a)*d}px,${Math.sin(a)*d}px) scale(${s*.8})`,opacity:1,offset:.45,easing:'ease-in'},{transform:`translate(${Math.cos(a)*d*1.15}px,${Math.sin(a)*d+70*u}px) scale(.1)`,opacity:0}],{duration:rnd(500,850),easing:'cubic-bezier(.1,.7,.4,1)'}).onfinish=()=>p.remove()}}
// a lost star shakes, cracks into five pieces and drops away, leaving the dull one behind
function crack(e,show){
  e.classList.add('hit');e.classList.remove('on');setTimeout(()=>e.classList.remove('hit'),60);if(!show||calm.matches)return;
  const u=unit(),rest=1250;e.querySelectorAll('.shard').forEach(p=>p.remove());
  PIECES.forEach((shape,k)=>{const p=document.createElement('u'),a=(-90+72*k)*Math.PI/180,x=Math.cos(a),y=Math.sin(a),go=(X,Y,r)=>`translate(${X*u}px,${Y*u}px) rotate(${r}deg)`,w=rnd(-1,1);p.className='shard';p.style.clipPath=shape;e.append(p);
    p.animate([{transform:go(0,0,0)},{transform:go(-5,0,-4),offset:.05},{transform:go(5+x,y,4),offset:.1},{transform:go(-4+x*2,y*2,-3),offset:.15},{transform:go(x*5,y*5,w*3),offset:.21},
      {transform:go(x*6,y*6,w*5),offset:.33,easing:'cubic-bezier(.2,.8,.5,1)'},{transform:go(x*34,y*24-26,w*50),offset:.5,easing:'cubic-bezier(.5,0,.9,.6)'},{opacity:1,offset:.86},{transform:go(x*82+w*20,430+y*40,w*260),opacity:0}],{duration:rest+rnd(-90,90)}).onfinish=()=>p.remove()});
  setTimeout(()=>sparks(e,7,85),rest*.33);
}
// level complete: won stars slam into place one by one, then any lost ones appear, crack and fall
function award(all,s){
  const u=unit(),step=calm.matches?0:430;
  all.forEach((e,n)=>setTimeout(()=>{if(!e.isConnected)return;const i=e.querySelector('i');
    if(calm.matches)return void e.classList.toggle('on',n<s);
    e.classList.add('hit','on');
    if(n<s){i.animate([{transform:'scale(3.4) rotate(-50deg)',opacity:0},{transform:'scale(1)',opacity:1,offset:.45,easing:'ease-out'},{transform:'scale(.84)',offset:.6},{transform:'scale(1.1)',offset:.8},{transform:'none'}],{duration:560,easing:'cubic-bezier(.6,0,1,.7)'});
      setTimeout(()=>{sparks(e,s==3&&n==2?26:12,s==3&&n==2?230:150);$('panel').animate([{transform:'none'},{transform:`translateY(${9*u}px)`},{transform:`translateY(${-3*u}px)`},{transform:'none'}],{duration:220})},250)}
    else{i.animate([{opacity:0},{opacity:1}],{duration:260});setTimeout(()=>crack(e,true),430)}
    setTimeout(()=>e.classList.remove('hit'),620)},300+n*step));
}

/* ---------- main page: the level map ---------- */
// A glass tube winds up a 3-wide slate with a level on every second square. Potion fills it as levels are finished.
const spots=LEVELS.length+1,stops=2*(spots-1),rows=(stops/3|0)+1,trail=[...Array(stops+1)].map((_,k)=>{const r=k/3|0,c=k%3;return(rows-1-r)*3+(r%2?2-c:c)});
// Only the stretch in the window (1154 tall) and a margin is drawn, so a long map costs no more than a short one.
const EDGE=31,tall=rows*270+2*EDGE,BAND=Math.min(tall,1154+2*330),map=new Liquid($('roadliquid'),$('roadshadow'),EDGE,872,BAND),doneCount=()=>{let i=0;while(i<LEVELS.length&&save.best[id(LEVELS[i])])i++;return i};
let bandTop=-1,flow=0,reach=-1,next=null,wait=0,roadDirty=true; // squares the potion has reached; medallion it has reached; level to open when it arrives
const ready=i=>i===0||!!save.best[id(LEVELS[i-1])]||!!save.best[id(LEVELS[i])];
function tally(t){clearTimeout(tally.t);const n=LEVELS.reduce((a,l)=>a+(save.best[id(l)]?.stars||0),0);write('tally',t||`World 1  •  ${n} of ${LEVELS.length*3} stars`);if(t)tally.t=setTimeout(tally,2400)}
function nodes(){ // medallions light up when the potion gets to them
  const got=Math.floor(flow/2+.02);if(got===reach)return;const first=reach<0;reach=got;
  $('nodes').innerHTML=[...Array(spots)].map((_,i)=>{const c=trail[i*2],L=LEVELS[i],b=L&&save.best[id(L)],k=b&&(i<=got||i>doneCount())?'done':L&&i<=got?'now':'lock';
    return`<button class="node t ${k}" data-i="${i}" style="--x:${EDGE+(c%3+.5)*270};--y:${EDGE+((c/3|0)+.5)*270}" aria-label="${L?`Level ${L.level}${k=='lock'?', locked':b?`, ${b.stars} of 3 stars`:''}`:'More levels soon'}"><b class="serif">${L?L.level:''}</b>${stars(b?b.stars:0)}</button>`}).join('');
  const e=$('nodes').children[got];if(!first&&e&&!calm.matches){e.animate([{transform:'scale(.7)'},{transform:'scale(1.25)'},{transform:'none'}],{duration:480,easing:'ease-out'});if(LEVELS[got])sparks(e,16,190)}
}
$('track').style.height=`calc(${tall}*var(--u))`;for(const c of [map.c,map.sc])c.style.height=`calc(${BAND}*var(--u))`;
// keep the end of the potion in the middle of the window
function look(){const a=trail[Math.floor(flow)],b=trail[Math.min(stops,Math.ceil(flow))],y=c=>(c/3|0)*270+135,f=flow%1;$('road').scrollTop=(24+EDGE+y(a)+(y(b)-y(a))*f)*unit()-$('road').clientHeight/2}
const half=()=>!G.won&&G.paths.some(p=>p.length);
const suggest=()=>{const d=doneCount();if(half())return G.i;if(d<LEVELS.length)return d;let w=0;LEVELS.forEach((l,i)=>{if(save.best[id(l)].stars<save.best[id(LEVELS[w])].stars)w=i});return w};
function goHome(then){
  close();home=true;$('home').className='';$('stage').inert=true;reach=-1;next=typeof then=='number'?then:null;wait=0;roadDirty=true;
  const to=2*doneCount();if(calm.matches||flow>to)flow=to;nodes();tally();look();
  const i=suggest();write('go',half()?`Keep playing level ${LEVELS[i].level}`:save.best[id(LEVELS[i])]?`Play level ${LEVELS[i].level} again`:`Play level ${LEVELS[i].level}`);
}
function enter(i){
  if(i!==G.i||G.won)start(i);home=false;next=null;$('home').className='gone';$('stage').inert=false;close();prev=performance.now();G.dirty=true;
  const intro=G.L.valves.length?'valve':'draw';if(!save.seen[intro])rules(intro);
}
$('go').onclick=()=>enter(next??suggest());
$('nodes').addEventListener('click',e=>{const b=e.target.closest('.node');if(!b)return;const i=+b.dataset.i;if(LEVELS[i]&&ready(i))return enter(i);
  b.classList.remove('no');void b.offsetWidth;b.classList.add('no');tally(LEVELS[i]?`Finish level ${LEVELS[i-1].level} first`:'More levels are on the way')});
let roadDrawn=0;
function road(now,dt){
  const to=2*doneCount(),moving=flow<to;if(moving){flow=Math.min(to,flow+dt/520*Math.max(1,(to-flow)/1.6));nodes();look();if(flow>=to){save.flow=flow;keep()}}
  else if(next!==null&&!wait)wait=setTimeout(()=>{wait=0;if(home&&next!==null)enter(next)},650);
  const at=Math.round(Math.max(0,Math.min(tall-BAND,$('road').scrollTop/unit()-24+577-BAND/2)));
  if(bandTop<0||Math.abs(at-bandTop)>110||at!=bandTop&&(at==0||at==tall-BAND)){bandTop=at;roadDirty=true;for(const c of [map.c,map.sc])c.style.top=`calc(${at}*var(--u))`}
  if(!moving&&!roadDirty&&(calm.matches||now-roadDrawn<32))return;
  const all=Liquid.curve(trail,3,810).map(p=>[p[0],p[1]-bandTop,p[2]]),L=[{color:'#8fb3b5',glass:1,pts:all}];if(flow>.02)L.push({color:4,pts:Liquid.cut(all,flow)});
  map.draw(L,36,calm.matches?0:now/1000,roadDirty);roadDrawn=now;roadDirty=false;
}

/* ---------- picture loop ---------- */
let prev=performance.now(),drawn=0;
function aim(j){ // squares the tube should run through, and how far along them (in squares)
  const s=stroke&&stroke.j===j?stroke:null,p=s&&(s.live||!G.paths[j].length)?s.path:G.paths[j];
  if(!p.length)return{cells:null,T:0};
  if(!s||(!s.live&&p!==s.path)||(p.length>1&&G.dot[p[p.length-1]]===j))return{cells:p,T:p.length-1};
  const h=p[p.length-1],dx=s.x-h%G.n-.5,dy=s.y-(h/G.n|0)-.5;
  for(const [d,m] of (Math.abs(dx)>Math.abs(dy)?[[Math.sign(dx),dx],[Math.sign(dy)*G.n,dy]]:[[Math.sign(dy)*G.n,dy],[Math.sign(dx),dx]])){
    const b=h+d,q=Math.min(Math.abs(m),.57);if(!d||b<0||b>=G.n**2||!nextTo(h,b))continue;
    if(b===p[p.length-2])return{cells:p,T:p.length-1-q};
    if(!p.includes(b)&&stop(j,h,b)===null)return{cells:[...p,b],T:p.length-1+q};
    if(q>.2)break}
  return{cells:p,T:p.length-1};
}
function frame(now){
  requestAnimationFrame(frame);
  const dt=Math.min(100,now-prev);prev=now;
  if(home)return road(now,dt);
  if(!open&&!G.won&&!document.hidden)G.ms+=dt;
  const t=clock(G.ms);if($('time').textContent!==t)$('time').textContent=t;
  let busy=G.dirty||!!stroke||!!G.pulse;
  const ease=1-Math.exp(-dt/(stroke?26:55));
  G.show.forEach((d,j)=>{const a=aim(j),to=a.cells||d.cells;
    if(d.cells!==to){let m=0;while(m<d.cells.length&&m<to.length&&d.cells[m]===to[m])m++;
      if(m<Math.min(d.cells.length,to.length)){d.T=Math.min(d.T,Math.max(0,m-1));d.cells=to}
      else if(to.length>=d.cells.length||d.T<=to.length-1)d.cells=to}
    const g=a.T-d.T;if(Math.abs(g)>.004){d.T+=g*ease;busy=true}else d.T=a.T;
    if(!a.cells&&d.T<.03){d.cells=[];d.T=0}});
  if(!busy&&(open||calm.matches||now-drawn<32))return;
  if(G.pulse&&now-G.pulse>1300)G.pulse=null;
  liquid.draw(G.show.map((d,j)=>d.T>.02?{color:G.L.lines[j].color,pts:Liquid.cut(Liquid.curve(d.cells,G.n,BOARD),d.T),pulse:G.pulse?(now-G.pulse)*1.6-120:undefined}:null).filter(Boolean),TUBE*G.C,calm.matches?0:now/1000,busy);
  drawn=now;G.dirty=false;
}
const fit=()=>{liquid.size($('play').offsetWidth);map.size($('road').offsetWidth);if(home)look();G.dirty=roadDirty=true};
liquid.onready=map.onready=fit;new ResizeObserver(fit).observe(play);
addEventListener('pagehide',keep);document.addEventListener('visibilitychange',()=>{prev=performance.now();if(document.hidden)keep()});
window.claude?.hot?.snapshot?.(state);
function boot(d){
  if(d&&d.now)save={...save,...d};
  const w=save.now,i=w?LEVELS.findIndex(L=>id(L)==w.id):-1,L=LEVELS[i];
  // only bring back a half-played board if it still fits the level
  const fits=L&&Array.isArray(w.paths)&&w.paths.length==L.lines.length&&w.paths.every((p,j)=>!p.length||[L.lines[j].path[0],L.lines[j].path[L.lines[j].path.length-1]].includes(p[0]));
  start(Math.max(0,i),fits?{paths:w.paths,moves:w.moves,last:w.last,ms:w.ms,hints:w.hints}:undefined);
  flow=Math.min(save.flow||0,2*doneCount());goHome();requestAnimationFrame(frame);
}
window.claude?.hot?.ready?window.claude.hot.ready(boot):boot(window.claude?.hot?.data);
}
