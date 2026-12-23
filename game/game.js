{
const $=id=>document.getElementById(id),KEY='flowpuzzle.v1',BOARD=840,PAD=40,HINTS=3;
// seconds to finish a board of each size and keep the star for time
const LIMIT={5:60,6:120,7:180,8:300,9:420,10:600},mins=s=>(s/60|0)+':'+String(s%60).padStart(2,'0');
const TO={right:[1,0],left:[-1,0],down:[0,1],up:[0,-1]};
const load=()=>{try{return JSON.parse(localStorage.getItem(KEY))||{}}catch{return{}}};
let save={best:{},seen:{},...load()};
const G={};                 // the level being played
let stroke=null,open=null,home=true;  // the line under the finger; the panel that is open; is the main page showing
const liquid=new Liquid($('liquid'),$('shadow'),PAD);

/* ---------- level ---------- */
function start(i){
  const L=LEVELS[i],n=L.size;stroke=null;clearTimeout(G.say);G.say=0;
  Object.assign(G,{i,L,n,C:BOARD/n,paths:L.lines.map(()=>[]),moves:0,last:-1,ms:0,hints:save.left?.[id(L)]??HINTS,used:0,undo:[],won:false,lostAt:0,ghost:null,late:false,soon:false});$('fx').replaceChildren();
  G.dot={};G.valve={};L.lines.forEach((l,j)=>{G.dot[l.path[0]]=j;G.dot[l.path[l.path.length-1]]=j});
  for(const v of L.valves)G.valve[v.at]=TO[v.to];
  G.show=L.lines.map(()=>({cells:[],T:0}));G.pulse=null;G.dirty=true;
  const at=(c,off,w,h)=>{const s=G.C/168;return`--x:${(c%n+.5)*G.C-off*s};--y:${((c/n|0)+.5)*G.C-off*s};--w:${w*s};--h:${h*s};`};
  $('board').style.backgroundImage=`url(art/board${n}.webp)`;
  $('under').innerHTML=L.valves.map(v=>`<div class="s" style="${at(v.at,100,200,200)}background-image:url(art/valve-${v.to}-under.webp)"></div>`).join('');
  $('over').innerHTML=L.valves.map(v=>`<div class="s valve" data-c="${v.at}" style="${at(v.at,100,200,200)}--dx:${TO[v.to][0]};--dy:${TO[v.to][1]};background-image:url(art/valve-${v.to}-over.webp)"></div>`).join('')
    +L.lines.map((l,j)=>[l.path[0],l.path[l.path.length-1]].map(c=>`<div class="s dot" data-j="${j}" data-c="${c}" style="${at(c,80,200,210)}background-image:url(art/dot${l.color}.webp)"></div>`).join('')).join('');
  write('where',`World 1  •  Level ${L.level}`);write('par',`${L.lines.length} moves in ${mins(LIMIT[n])}`);
  hud(true);keep();
}
const done=j=>{const p=G.paths[j];return p.length>1&&G.dot[p[p.length-1]]===j};
const starsFor=m=>{const k=G.L.lines.length;return Math.max(1,3-(m<=k?0:m<=k+3?1:2)-G.used-(G.late?1:0))}; // extra moves cost stars, and so do each hint and running out of time
const write=(id,t)=>{const e=$(id);if(e.textContent!==String(t))e.textContent=t};   // leave unchanged text alone
function hud(fresh){
  const k=G.L.lines.length,fill=G.paths.reduce((s,p)=>s+p.length,0),all=G.n**2,ok=G.L.lines.filter((l,j)=>done(j)).length;
  const need=G.L.lines.filter((l,j)=>!done(j)&&j!==G.last).length,s=starsFor(G.moves+need); // the best result still possible
  // judged when the finger lifts, not halfway through a line
  if(!stroke){let lost=0;document.querySelectorAll('#hud .star').forEach((e,i)=>{const on=i<s;if(on===e.classList.contains('on'))return;if(on){e.classList.add('on');clearTimeout(G.say);G.say=0;if(fresh!==true&&!calm.matches)sparks(e,9,95)}else if(fresh)dull(e);else lose(e,lost++)});
    if(lost&&!fresh&&!full())say(G.hinting=='time'?'Time is up: one star lost':G.hinting?'Hint used: one star lost':'Extra move: star lost! Undo to win it back')}
  write('moves',G.moves);write('left',G.hints+(save.hints||0));
  $('bar').style.setProperty('--w',784*fill/all);$('bar').style.visibility=fill?'visible':'hidden';
  if(!G.say)write('note',ok==k&&fill<all?`All joined! Now fill the last ${all-fill} square${all-fill>1?'s':''}`:`${fill} of ${all} squares filled  •  ${ok} of ${k} colors`);
}
function say(t){clearTimeout(G.say);write('note',t);G.say=setTimeout(()=>{G.say=0;hud()},2600)}
const id=L=>'1-'+L.level;    // world-level, the name progress is saved under
const clock=ms=>{const s=Math.floor(ms/1000);return String(Math.floor(s/60)).padStart(2,'0')+':'+String(s%60).padStart(2,'0')};
const state=()=>save;   // a half-played board is not kept: every visit to a level starts clean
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
    if(s.path.length>1&&done(s.j)&&!s.popped){s.popped=true;pop(s.j);Sound.fx('join',G.L.lines[s.j].color)}else if(!done(s.j))s.popped=false;
    Sound.fx('flow',s.path.length,0,.05);G.dirty=true;hud();if(full())return drop({pointerId:s.id})}
  else if(typeof s.why=='number'&&s.told!==s.why){s.told=s.why;Sound.fx('knock');const v=document.querySelector(`.valve[data-c="${s.why}"]`);v.classList.remove('no');void v.offsetWidth;v.classList.add('no');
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
// Every stroke that changes the board is one move, even when it carries on with the same color.
function commit(before,j){
  if(JSON.stringify(before.paths)===JSON.stringify(G.paths))return hud();
  G.undo.push(before);G.moves++;G.last=j;hud();keep();if(full())win();
}
const play=$('play');
play.addEventListener('pointerdown',grab);play.addEventListener('pointermove',move);
for(const t of ['pointerup','pointercancel','lostpointercapture'])play.addEventListener(t,drop);
for(const t of ['touchmove','gesturestart','contextmenu','dblclick'])document.addEventListener(t,e=>{if(t!='touchmove'||!open&&!e.target.closest?.('#worlds'))e.preventDefault()},{passive:false});

/* ---------- buttons ---------- */
const free=()=>!stroke&&!open&&!home&&!G.won;
$('undo').onclick=()=>{if(!free())return;const u=G.undo.pop();if(!u)return say('Nothing to undo');Sound.fx('undo');Object.assign(G,u,{dirty:true,used:(u.used||0)+G.used});G.late=G.ms>LIMIT[G.n]*1e3;clearTimeout(G.say);G.say=0;hud('undo');keep()};   // a star may come back here, but none is lost
$('restart').onclick=()=>{if(!free())return;if(!G.moves&&!G.used&&!G.late&&!G.paths.some(p=>p.length))return;Sound.fx('wash');G.undo.push({...snap(),ms:G.ms,used:G.used});Object.assign(G,{paths:G.L.lines.map(()=>[]),moves:0,last:-1,ms:0,used:0,late:false,soon:false,dirty:true});hud();keep()};
$('hint').onclick=()=>{if(!free())return;
  if(!G.hints&&!save.hints)return say('No hints left. The shop sells more');
  const same=(p,q)=>p.length==q.length&&(p.every((c,i)=>c===q[i])||p.every((c,i)=>c===q[q.length-1-i]));
  const bad=G.L.lines.map((l,j)=>j).filter(j=>!same(G.paths[j],G.L.lines[j].path));
  if(G.ghost)return;                                    // one look at a time
  const j=bad.find(j=>!done(j))??bad[0];if(j===undefined)return;
  Sound.fx('hint');if(G.hints)(save.left??={})[id(G.L)]=--G.hints;else save.hints--;G.used++;pop(j);const on=()=>document.querySelectorAll('#hud .star.on').length,had=on();G.hinting=true;hud();G.hinting=false;
  G.ghost={j,at:performance.now()+(on()<had&&!calm.matches?2100:0)};keep()};   // wait until the lost star is out of the way
   // shows the way faintly; the player still has to draw it
$('levels').onclick=()=>free()&&goHome();
$('menu').onclick=()=>free()&&menu();
$('pause').onclick=()=>free()&&pause();

document.addEventListener('click',e=>{const b=e.target.closest?.('button');if(b&&!b.closest('#undo,#restart,#hint,#nodes,#beds,.lock'))Sound.fx('tap')},true);
function sound(back){acts=[];const o={music:1,fx:1,...save.sound},flip=k=>()=>{save.sound={...o,[k]:o[k]?0:1};Sound.set(save.sound);keep();speaker();sound(back)};
  show('Sound',btn(`Music: ${o.music?'on':'off'}`,flip('music'),o.music)+btn(`Sound effects: ${o.fx?'on':'off'}`,flip('fx'),o.fx)+btn('Back',back))}
const speaker=()=>{const o=save.sound;$('sound').style.backgroundImage=`url(art/icon-${o&&!o.music&&!o.fx?'mute':'sound'}.webp)`};
$('sound').onclick=()=>sound(close);
const pause=()=>{acts=[];show('Paused',`<p>Level ${G.L.level}  •  ${clock(G.ms)}</p>`+btn('Keep playing',close,1)+btn('Sound',()=>sound(pause)),'dark')},menu=()=>{acts=[];show('Menu',btn('Keep playing',close,1)+btn('Level map',goHome)+btn('Sound',()=>sound(menu))+btn('How to play',()=>rules('all'))+'<claude-share hidden><button class="wide t">Share</button></claude-share>')};

/* ---------- panels ---------- */
let acts=[];
const btn=(t,f,go)=>`<button class="wide t${go?' go':''}" data-a="${acts.push(f)-1}">${t}</button>`;
const stars=(s,id='')=>`<span class="stars" ${id}>${[0,1,2].map(i=>`<span class="pic star${i<s?' on':''}"><i></i></span>`).join('')}</span>`;
function show(title,html,dark){$('panel').innerHTML=`<h1 class="serif">${title}</h1>${html}`;$('shade').className='open '+(dark||'');$('stage').inert=true;open=title;$('panel').querySelector('.go')?.focus({preventScroll:true,focusVisible:false})}
function close(){award.n++;$('fx').replaceChildren();$('shade').className='';$('stage').inert=home;open=null;acts=[]}
$('panel').addEventListener('click',e=>{const b=e.target.closest('[data-a]');if(b)acts[b.dataset.a]()});
function rules(kind){acts=[];
  const pic=(...n)=>`<div>${n.map((f,i)=>`<i style="background-image:url(art/${f}.webp);${f[0]=='v'?'height:calc(150*var(--u));margin:calc(-75*var(--u)) 0 0 calc(-75*var(--u));':''}${n.length>1&&f[0]!='v'?`transform:translateX(calc(${i?38:-38}*var(--u))) scale(.8)`:''}"></i>`).join('')}</div>`;
  const R={join:`<div class="rule">${pic('dot0','dot0')}<p>Drag from a dot to its match.</p></div>`,fill:`<div class="rule">${pic('tile')}<p>Fill every square. Lines can’t cross.</p></div>`,
    star:`<div class="rule">${pic('star-on')}<p>Each time you draw is one move. Extra moves and hints cost stars, and so does running out of time.</p></div>`,
    valve:`<div class="rule">${pic('valve-right-under','valve-right-over')}<p>A valve only lets a line through the way its arrow points.</p></div>`};
  show(kind=='valve'?'New: one-way valve':'How to play',kind=='valve'?R.valve+'<p>Blocked? Start from the other dot.</p>':R.join+R.fill+(kind=='all'?R.valve:'')+R.star);
  $('panel').insertAdjacentHTML('beforeend',btn(kind=='all'?'Got it':'Start',()=>{if(kind!='all')save.seen[kind]=1;close();keep()},1))}
function win(){
  Sound.fx('win',0,120);G.won=true;G.pulse=performance.now();const set=G.i/5|0,had=bottle(set),was=earned();const s=starsFor(G.moves),k=id(G.L),old=save.best[k],fast=old&&G.ms>=old.ms;
  save.best[k]={stars:Math.max(s,old?.stars||0),ms:Math.min(G.ms,old?.ms??1/0)};delete save.left?.[k];const prized=weekly(Math.max(0,s-(old?.stars||0)));keep();
  const got=bottle(set),now=earned(),fresh=now.kinds.find(k=>!was.kinds.includes(k)),loot=[fresh===undefined?'':`${PLANTS[fresh]} seed`,now.water>was.water?`+${now.water-was.water} water`:'',now.coins>was.coins?`+${now.coins-was.coins} coins`:''].filter(Boolean),
    cells=(loot.length?`<div class="gain"><img alt="" src="art/gift-${GIFT[gift(G.i)]}.webp"><p>${loot.join('<br>')}</p></div>`:'')+(got>had?`<div class="gain"><img class="flask" alt="" src="art/flask${set+1}.webp">${got>1?STAR:''}<p>${had?'Gold star for':'New potion:'}<br>${POTIONS[set]}${had?'':'!'}</p></div>`:''),extra=prized?`<div class="gain week"><img alt="" src="art/${ITEMS[prized].p}.webp"><p>Weekly prize:<br>${ITEMS[prized].n}!</p></div>`:'',prize=(cells||extra)&&`<div id="prize">${cells+extra}</div>`;
  const i=G.i,more=G.moves-G.L.lines.length,count=(n,w)=>n>0?`${n} ${w}${n>1?'s':''}`:'',cause=[count(more,'extra move'),count(G.used,'hint'),G.late?'time ran out':''].filter(Boolean).join(', ');
  setTimeout(()=>{if(G.i!==i||!G.won)return;acts=[];const last=i==LEVELS.length-1;
    show(`Level ${G.L.level} complete!`,stars(0,'id="won"')+`<p id="why">${s==3?'Perfect!':`${cause}: ${3-s} star${s<2?'s':''} lost`}</p>${prize}<div class="score"><p>Moves<b>${G.moves}</b></p><p>Time<b>${clock(G.ms)}</b></p><p>Best time<b>${clock(save.best[k].ms)}</b></p></div>`
      +(last?btn('See the next world',()=>{goHome();setTimeout(()=>home&&turn(1),900)},1):btn('Next level',goHome,1))+btn('Play again',()=>{close();start(i)}));
    if(!fast&&old)$('panel').querySelector('.score p:last-child').firstChild.data='New best';
    award([...$('won').querySelectorAll('.star')],s);if(prize){const me=award.n;setTimeout(()=>{const e=$('prize');if(award.n!=me||!e)return;e.style.opacity=1;Sound.fx('prize');if(calm.matches)return;const r=e.querySelector('img').getBoundingClientRect();
      e.animate([{transform:'scale(.2) rotate(-14deg)',opacity:0},{transform:'scale(1.18) rotate(5deg)',opacity:1,offset:.55},{transform:'none',opacity:1}],{duration:620,easing:'ease-out'});burst(r.left+r.width/2,r.top+r.height/2,24,260)},1900+(3-s)*750)}},Math.max(1250,G.lostAt+2300-performance.now()));
}
addEventListener('keydown',e=>{if(e.key=='Escape'&&['Menu','Paused','Sound','Potion shelf','My plants','Plant a seed','Shop','My worms'].includes(open))close()});

/* ---------- stars ---------- */
const calm=matchMedia('(prefers-reduced-motion:reduce)'),unit=()=>$('stage').offsetWidth/1000,rnd=(a,b)=>a+Math.random()*(b-a);
// five pieces, one per point, with jagged edges that meet near the middle
const PIECES=[...Array(5)].map((_,k)=>{const at=(deg,d)=>{const a=deg*Math.PI/180;return`${(47+Math.cos(a)*d).toFixed(1)}% ${(48.5+Math.sin(a)*d).toFixed(1)}%`},t=-90+72*k,jag=[7,-9,8,-6,9];
  return`polygon(47% 50%,${at(t-36+jag[k],10)},${at(t-36,20)},${at(t-36,90)},${at(t,110)},${at(t+36,90)},${at(t+36,20)},${at(t+36+jag[(k+1)%5],10)})`});
function sparks(e,n,far){const u=unit();for(let i=0;i<n;i++){const p=document.createElement('u'),a=rnd(0,6.3),d=rnd(.45,1)*far*u,s=rnd(.5,1.3);p.className='spark';e.append(p);
  p.animate([{transform:`scale(${s})`,opacity:1},{transform:`translate(${Math.cos(a)*d}px,${Math.sin(a)*d}px) scale(${s*.8})`,opacity:1,offset:.45,easing:'ease-in'},{transform:`translate(${Math.cos(a)*d*1.15}px,${Math.sin(a)*d+70*u}px) scale(.1)`,opacity:0}],{duration:rnd(500,850),easing:'cubic-bezier(.1,.7,.4,1)'}).onfinish=()=>p.remove()}}
const dull=e=>{e.classList.add('hit');e.classList.remove('on');setTimeout(()=>e.classList.remove('hit'),60)};
// a loose copy of a star, free to travel over the whole screen
function loose(e,html){const r=e.getBoundingClientRect(),d=document.createElement('div');d.className='loose';d.style.cssText=`left:${r.left}px;top:${r.top}px;width:${r.width}px;height:${r.height}px`;d.innerHTML=html;$('fx').append(d);
  if(calm.matches)d.animate([{opacity:1},{opacity:1,transform:`translateY(${12*unit()}px)`,offset:.4},{opacity:0,transform:`translateY(${70*unit()}px)`}],1100).onfinish=()=>d.remove();return[d,r]}
function burst(x,y,n,far){const d=document.createElement('div');d.style.cssText=`left:${x}px;top:${y}px`;$('fx').append(d);sparks(d,n,far);setTimeout(()=>d.remove(),900)}
// Star lost while playing: it leaps off its shelf to the middle of the board, shakes, cracks into five pieces and they
// rain down the screen. The dull one stays behind. Touches go straight through, so play can carry on.
function lose(e,k=0){
  dull(e);G.lostAt=performance.now()+k*350;Sound.fx('crack',0,calm.matches?0:1060+k*350);const [d,r]=loose(e,calm.matches?'<u></u>':PIECES.map(p=>`<u class="shard" style="clip-path:${p}"></u>`).join(''));if(calm.matches)return;
  const u=unit(),S=$('stage').getBoundingClientRect(),x=S.left+(500+k*170)*u,y=S.top+720*u,Z=330*u/r.width,D=(innerHeight-y+260*u)/Z,at=r.width/100,wait=k*350;
  d.animate([{transform:'none'},{transform:`translate(${(x-r.left-r.width*.47)*.4}px,${(y-r.top-r.height*.485)*.25-60*u}px) scale(${Z*.7}) rotate(-20deg)`,offset:.45,easing:'ease-in-out'},{transform:`translate(${x-r.left-r.width*.47}px,${y-r.top-r.height*.485}px) scale(${Z})`}],{duration:520,delay:wait,fill:'both',easing:'ease-out'});
  [...d.children].forEach((p,i)=>{const a=(-90+72*i)*Math.PI/180,X=Math.cos(a),Y=Math.sin(a),w=rnd(-1,1),go=(x,y,r)=>`translate(${x*at}px,${y*at}px) rotate(${r}deg)`;
    p.animate([{transform:go(0,0,0)},{transform:go(-3,0,-5),offset:.05},{transform:go(3,0,5),offset:.1},{transform:go(-3+X,Y,-5),offset:.15},{transform:go(3+X*2,Y*2,4),offset:.2},{transform:go(X*4,Y*4,w*3),offset:.24},{transform:go(X*5,Y*5,w*5),offset:.36,easing:'cubic-bezier(.1,.8,.4,1)'},
      {transform:go(X*30,Y*24-12,w*60),offset:.55,easing:'cubic-bezier(.5,0,.9,.5)'},{transform:`translate(${X*52*at}px,${D+Y*20*at}px) rotate(${w*320+90*Math.sign(w)}deg)`}],{duration:1500+rnd(-90,90),delay:520+wait,fill:'both'})});
  setTimeout(()=>d.isConnected&&burst(x,y,18,300),520+wait+540);setTimeout(()=>d.remove(),2200+wait);
}
// Level complete: three stars slam into place. Then any that were lost work loose, drop off, bounce on the button and tumble away.
function award(all,s){
  const me=++award.n,u=unit(),slow=calm.matches,later=(f,ms)=>setTimeout(()=>award.n==me&&open&&f(),ms),gap=slow?60:300,why=()=>$('why').animate([{opacity:0,transform:'scale(.6)'},{opacity:1,transform:'scale(1.12)',offset:.6},{opacity:1,transform:'none'}],{duration:slow?1:420,fill:'forwards'});
  all.forEach((e,n)=>later(()=>{e.classList.add('hit','on');Sound.fx('star',n,slow?0:250);if(slow)return;const big=s==3&&n==2;
    e.querySelector('i').animate([{transform:'scale(3.4) rotate(-50deg)',opacity:0},{transform:'scale(1)',opacity:1,offset:.45,easing:'ease-out'},{transform:'scale(.84)',offset:.6},{transform:'scale(1.1)',offset:.8},{transform:'none'}],{duration:560,easing:'cubic-bezier(.6,0,1,.7)'});
    later(()=>{const r=e.getBoundingClientRect();burst(r.left+r.width*.47,r.top+r.height*.48,big?34:10,big?330:140);if(big)why()},250)},250+n*gap));
  const t0=250+3*gap+(slow?300:620);if(s==3&&slow)later(why,t0);
  for(let k=0;k<3-s;k++)later(()=>{const e=all[2-k],[d,r]=loose(e,'<u></u>');dull(e);Sound.fx('fall');if(!k)why();if(slow)return;
    const go=$('panel').querySelector('.go').getBoundingClientRect(),dir=k?-1:1,land=go.top+22*u-r.top-r.height*.86,out=innerHeight-r.top+60*u,T=(x,y,a)=>({transform:`translate(${x*dir*u}px,${y}px) rotate(${a*dir}deg)`});
    d.animate([{...T(0,0,0)},{...T(0,0,-9),offset:.05},{...T(0,0,11),offset:.1},{...T(0,0,-14),offset:.15},{...T(4,3*u,19),offset:.2},{...T(12,16*u,44),offset:.26},{...T(10,14*u,33),offset:.31},{...T(12,17*u,41),offset:.36,easing:'cubic-bezier(.6,0,1,.7)'},
      {...T(30,land,150),offset:.55,easing:'cubic-bezier(0,.4,.5,1)'},{...T(110,land-150*u,250),offset:.7,easing:'cubic-bezier(.5,0,1,.6)'},{...T(240,out,470)}],{duration:2000,fill:'both'}).onfinish=()=>d.remove();
    later(()=>{Sound.fx('land');burst(r.left+r.width/2+30*dir*u,go.top+18*u,8,110);$('panel').animate([{transform:'none'},{transform:`translateY(${7*u}px)`},{transform:'none'}],{duration:180})},1100)},t0+k*750);
}
award.n=0;

/* ---------- the potion shelf: a bottle for every five levels, a gold star on it for all fifteen stars ---------- */
const POTIONS=['Dragon Fizz','Moon Milk','Fern Tonic','Bottled Sun','Whisper Wine','Ember Syrup','Mermaid Dew','Heart Elixir','Goblin Gulp','Stardust',
  'Cherry Hex','Tide Tonic','Midnight Ink','Peach Fog','Frost Mint','Silver Sigh','Pixie Punch','Lemon Spark','Lava Drop','Elder Gold'],STAR='<i class="seal"></i>';
const bottle=k=>{const b=LEVELS.slice(k*5,k*5+5).map(l=>save.best[id(l)]);return b.every(Boolean)?b.every(x=>x.stars==3)?2:1:0},shelfFull=()=>POTIONS.filter((_,k)=>bottle(k)).length;
function about(k){const L=LEVELS.slice(k*5,k*5+5),b=bottle(k),n=L.reduce((a,l)=>a+(save.best[id(l)]?.stars||0),0);
  return b==2?`${POTIONS[k]}: all 15 stars!`:b?`${POTIONS[k]}: ${n} of 15 stars. Get all 15 for a gold star`:`Finish levels ${k*5+1} to ${k*5+5} to win this potion`}
function shelf(){acts=[];save.shelf=shelfFull();keep();badge();
  show('Potion shelf',`<p>${shelfFull()} of ${POTIONS.length} collected</p>`+[0,5,10,15].map(r=>`<div class="ledge flasks">${[0,1,2,3,4].map(c=>r+c).map(k=>{const b=bottle(k);return`<button data-k="${k}" class="${b?'':'none'}" aria-label="${about(k)}"><img alt="" src="art/flask${k+1}.webp">${b>1?STAR:''}</button>`}).join('')}</div>`).join('')+`<p id="about">${about(Math.min(shelfFull(),POTIONS.length-1))}</p>`+btn('Back',close,1));}
$('panel').addEventListener('click',e=>{const b=e.target.closest('[data-k]');if(b)write('about',about(+b.dataset.k))});
function badge(){const n=shelfFull()-(save.shelf||0);$('fresh').hidden=n<1;write('fresh',Math.max(n,0));
  const s=waiting().length,w=water();$('sown').hidden=$('sow').hidden=!s;$('sow').hidden=!s&&!(w&&(thirsty()||wilting()));write('sow',s||'!');write('sown',s);write('wet',w)}   // the sprout button: seeds to plant, or ! when a plant could be watered
$('shelf').onclick=shelf;

/* ---------- the garden: about one level in three gives water, a seed, coins or a chest ---------- */
// What was won is always worked out from the finished levels, and what was used from the garden itself, so the two can't disagree.
const GIFT={W:'water',S:'seeds',C:'coins',X:'chest'},GIFTS='S'+'..W...S..C..W...S..X'.repeat(5).slice(1),gift=i=>GIFT[GIFTS[i]]?GIFTS[i]:'';
const PLANTS=['Sunburst','Giggle Caps','Moonpetal','Fizzberry','Ember Tulip','Bubble Bloom','Blushing Rose','Curly Fern','Night Bells','Prickle Posy','Starflower','Golden Tree'],RARE=PLANTS.length-1,GOLD=2;
const seedLevel=[...GIFTS].flatMap((g,i)=>g=='S'?[i]:[]),need=k=>k==RARE?[4,10]:[3,6];   // water to become a bud, and to bloom
// "bonus" is what someone had won under the first, more generous rules, so that nobody loses anything.
function earned(){const x={water:0,coins:0,seeds:0,...save.bonus};let {water,coins,seeds}=x;LEVELS.forEach((l,i)=>{const g=gift(i);if(!g||!save.best[id(l)])return;water+=g=='W'?6:g=='X'?4:0;coins+=g=='C'?40:g=='X'?60:0;seeds+=g=='S'});
  const more=Math.max(0,seeds-RARE);return{water,coins:coins+more*40,kinds:[...Array(seeds-more).keys(),...(save.best[id(LEVELS.at(-1))]?[RARE]:[])]}}
const seedAt=k=>1+(k==RARE?LEVELS.length-1:seedLevel[k-(save.bonus?.seeds||0)]);
function upgrade(){if(save.rules==2)return;save.rules=2;const old={water:0,coins:0,seeds:0},now=earned();LEVELS.slice(0,50).forEach((l,i)=>{const b=save.best[id(l)],g=('SWCSWWSCWX'+'WSWCWSWCWX'.repeat(4))[i];if(!b)return;old.water+=g=='W'?3:g=='X'?4:0;old.coins+=(g=='C'?20:g=='X'?30:0)+(b.stars==3?5:0);old.seeds+=g=='S'});
  save.bonus={water:Math.max(0,old.water-now.water),coins:Math.max(0,old.coins-now.coins),seeds:Math.max(0,old.seeds-now.kinds.length)}}
// what came in or went out in other ways: daily gifts, the shop, water for wilted plants
const purse=()=>save.purse??={water:0,coins:0};
// a plant left without water for four days wilts. It never dies: one drop brings it back.
const DAY=864e5,WILT=4,wilted=b=>!!b&&Date.now()-b[2]>WILT*DAY,wilting=()=>beds().some(wilted);
const beds=()=>{if(!Array.isArray(save.beds)||save.beds.length!=PLANTS.length)save.beds=PLANTS.map(()=>null);return save.beds};   // each bed: [plant, water it has had, when it last drank]
const water=()=>earned().water-beds().reduce((n,b)=>n+(b?b[1]:0),0)+purse().water,coins=()=>earned().coins+purse().coins,waiting=()=>earned().kinds.filter(k=>!beds().some(b=>b&&b[0]==k)),grown=b=>{const [a,z]=need(b[0]);return b[1]<a?0:b[1]<z?1:2},thirsty=()=>beds().some(b=>b&&grown(b)<2);
const picture=b=>['sprout','bud'+(b[0]+1),'plant'+(b[0]+1)][grown(b)],drops=n=>`${n} more drop${n>1?'s':''}`,left=b=>need(b[0])[1]-b[1];
$('beds').innerHTML=PLANTS.map((_,i)=>`<button class="bed" data-i="${i}" style="--x:${158+i%3*278};--y:${196+(i/3|0)*272}"></button>`).join('');
function gsay(t){clearTimeout(gsay.t);const n=beds().filter(Boolean).length,w=waiting().length;write('gtally',t||`${n} of ${PLANTS.length} plants  •  ${coins()} coins`);if(t)gsay.t=setTimeout(gsay,3200)}
function bed(i){const b=beds()[i],e=$('beds').children[i],w=waiting(),can=!b&&w.some(k=>(k==RARE)==(i==GOLD));let h='';
  if(b){const s=grown(b),[a,z]=need(b[0]),from=s?a:0,to=s?z:a;h=`<img class="s${s}${wilted(b)?' wilt':''}" alt="" src="art/${picture(b)}.webp" style="animation-delay:${-i*1.7}s">`+(s<2?`<span class="pips">${[...Array(to-from)].map((_,k)=>`<i class="${k<b[1]-from?'on':''}"></i>`).join('')}</span>`:'')}
  if(e.was!==h){e.was=h;e.innerHTML=h}e.classList.toggle('can',can);e.setAttribute('aria-label',b?`${PLANTS[b[0]]}, ${wilted(b)?'wilted, needs water':left(b)?drops(left(b))+' to bloom':'in full bloom'}`:i==GOLD?'Gold bed, empty':'Empty bed')}
function garden(){PLANTS.forEach((_,i)=>bed(i));adorn();gsay();badge()}
function plant(i,k){Sound.fx('plant');beds()[i]=[k,0,Date.now()];keep();garden();gsay('Planted! Tap it to water it');const e=$('beds').children[i];if(calm.matches)return;sparks(e,12,120);
  e.querySelector('img').animate([{transform:'scale(.1)'},{transform:'scale(1.25)',offset:.6},{transform:'none'}],{duration:560,easing:'ease-out'})}
function pour(i){const b=beds()[i],s=grown(b),e=$('beds').children[i],dry=wilted(b);if(dry)purse().water--;else b[1]++;b[2]=Date.now();keep();badge();Sound.fx('pour');
  const show=()=>{bed(i);const now=grown(b);if(now>s||dry)Sound.fx(now>s&&now==2?'bloom':'grow');if(dry)gsay(`${PLANTS[b[0]]} perks up again!`);else if(!thirsty()||!water()||now>s)gsay(now==2&&s<2?`${PLANTS[b[0]]} is in full bloom!`:now>s?`${PLANTS[b[0]]} is growing!`:!water()?'Out of water. Win it or visit the shop':'');
    if(calm.matches)return;const im=e.querySelector('img');if(now>s){sparks(e,now==2?30:16,now==2?230:150);im.animate([{transform:'scale(.45,.3)'},{transform:'scale(1.12,1.22)',offset:.55},{transform:'scale(.97,.95)',offset:.78},{transform:'none'}],{duration:760,easing:'ease-out'})}
    else im.animate([{transform:'none'},{transform:'scale(1.07,.9)'},{transform:'scale(.97,1.08)'},{transform:'none'}],{duration:380})};
  if(calm.matches)return show();
  for(let k=0;k<5;k++){const d=document.createElement('u');d.className='drip';d.style.left=30+k*10+'%';e.append(d);d.animate([{transform:'translateY(-520%) scale(.7)',opacity:0},{opacity:1,offset:.25},{transform:'translateY(60%)',opacity:1,offset:.85,easing:'ease-out'},{transform:'translateY(90%) scale(1.9,.2)',opacity:0}],{duration:430,delay:[60,0,110,30,90][k],fill:'both',easing:'ease-in'}).onfinish=()=>d.remove()}
  setTimeout(show,470)}
function tend(i){const b=beds()[i],e=$('beds').children[i],ok=waiting().filter(k=>(k==RARE)==(i==GOLD));
  if(b){if(grown(b)==2&&!wilted(b)){const d=Math.max(1,Math.ceil(WILT-(Date.now()-b[2])/DAY));gsay(`${PLANTS[b[0]]}: thirsty in ${d} day${d>1?'s':''}`);if(!calm.matches)e.querySelector('img').animate([{transform:'none'},{transform:'rotate(-7deg)'},{transform:'rotate(6deg)'},{transform:'rotate(-3deg)'},{transform:'none'}],700);return}
    return water()>0?pour(i):gsay('Out of water. Win it or visit the shop')}
  if(ok.length==1)return plant(i,ok[0]);
  if(ok.length){acts=[];show('Plant a seed','<p>Tap the one you want here</p>'+ledges(ok,k=>`<button data-a="${acts.push(()=>{close();plant(i,k)})-1}" aria-label="${PLANTS[k]}"><img alt="" src="art/plant${k+1}.webp"></button>`)+btn('Not now',close));return}
  if(i==GOLD)return gsay(`For the rare seed from level ${LEVELS.length}`);
  const k=earned().kinds.length<RARE?seedLevel.find(l=>!save.best[id(LEVELS[l])]):undefined;gsay(k===undefined?'All your seeds are planted':`Your next seed is at level ${k+1}`)}
$('beds').addEventListener('click',e=>{const b=e.target.closest('.bed');if(b)tend(+b.dataset.i)});
const ledges=(a,f)=>[0,4,8].map(n=>a.slice(n,n+4)).filter(r=>r.length).map(r=>`<div class="ledge plants">${r.map(f).join('')}</div>`).join('');
function tell(k){const b=beds().find(b=>b&&b[0]==k);return b?left(b)?`${PLANTS[k]}: ${drops(left(b))} to full bloom`:`${PLANTS[k]}: in full bloom`:waiting().includes(k)?`${PLANTS[k]}: tap ${k==RARE?'the gold':'an empty'} bed to plant it`:`${PLANTS[k]}: win its seed at level ${seedAt(k)}`}
$('seeds').onclick=()=>{acts=[];const got=earned().kinds,w=waiting();show('My plants',`<p>${got.length} of ${PLANTS.length} seeds found</p>`+ledges(PLANTS.map((_,k)=>k),k=>`<button data-s="${k}" class="${got.includes(k)?'':'none'}" aria-label="${tell(k)}"><img alt="" src="art/plant${k+1}.webp"></button>`)+`<p id="about">${tell(w[0]??Math.min(got.length,RARE))}</p>`+btn('My worms',wormBook)+btn('Back',close,1))};
$('panel').addEventListener('click',e=>{const b=e.target.closest('[data-s]');if(b)write('about',tell(+b.dataset.s))});
$('water').onclick=()=>gsay(!water()?'Out of water. Win it or visit the shop':wilting()?'Tap a drooping plant to revive it':thirsty()?'Tap a plant to water it':'Plant a seed first, then water it');

/* ---------- shop, weekly prize, ornaments and borders ---------- */
const ITEMS={hint:{n:'Extra hint',c:25,p:'gift-hint',d:'For any level, once its own 3 are used'},water:{n:'Five drops',c:20,p:'gift-water',d:'Water for thirsty plants'},
  gnome:{n:'Garden gnome',c:60,p:'orn-gnome',at:[297,332]},lantern:{n:'Lantern',c:70,p:'orn-lantern',at:[575,332]},flamingo:{n:'Flamingo',c:90,p:'orn-flamingo',at:[297,876]},
  shell:{n:'Seashell borders',c:100,p:'edge-shell'},caps:{n:'Toadstool borders',c:140,p:'edge-caps'},
  // only to be won, each in its own week
  gem:{n:'Crystal borders',p:'edge-gem'},gold:{n:'Golden gnome',p:'orn-gold',at:[575,876]},candy:{n:'Candy cane borders',p:'edge-candy'},snowman:{n:'Snowman',p:'orn-snowman',at:[575,604]},gear:{n:'Clockwork borders',p:'edge-gear'}};
const WEEKLY=['gem','gold','candy','snowman','gear'],GOAL=12;
const today=()=>{const d=new Date;return Math.floor(Date.UTC(d.getFullYear(),d.getMonth(),d.getDate())/DAY)};   // the day by the player's own clock
const weekNo=()=>Math.floor((today()-4)/7),daysLeft=()=>7-(today()-4)%7,ofWeek=()=>WEEKLY[weekNo()%WEEKLY.length];   // weeks start on Monday
const week=()=>{if(save.week?.k!=weekNo())save.week={k:weekNo(),n:0,won:0};return save.week},mine=k=>!!save.own?.[k];
function own(k){(save.own??={})[k]=1;lay(k,1)}
function lay(k,on){(save.out??={});for(const j in ITEMS)if(on&&j!=k&&ITEMS[j].p[0]=='e'&&ITEMS[k].p[0]=='e')delete save.out[j];if(on)save.out[k]=1;else delete save.out[k]}   // one kind of border at a time
function weekly(n){const w=week();w.n+=n;if(w.won||w.n<GOAL)return'';w.won=1;const k=ofWeek();own(k);return k}
function adorn(){const out=Object.keys(save.out||{}).filter(k=>ITEMS[k]),e=out.find(k=>!ITEMS[k].at),sig=out.join();if(adorn.was===sig)return;adorn.was=sig;
  $('edges').innerHTML=e?PLANTS.map((_,i)=>i==GOLD?'':`<i style="--x:${158+i%3*278};--y:${196+(i/3|0)*272};background-image:url(art/${ITEMS[e].p}.webp)"></i>`).join(''):'';
  $('yard').innerHTML=out.filter(k=>ITEMS[k].at).map(k=>`<img class="orn" alt="${ITEMS[k].n}" src="art/${ITEMS[k].p}.webp" style="--x:${ITEMS[k].at[0]};--y:${ITEMS[k].at[1]}">`).join('')}
function store(sel='hint',told){acts=[];const w=week(),k=ofWeek(),prize=ITEMS[k],all=Object.keys(ITEMS).filter(j=>ITEMS[j].c||mine(j)),it=ITEMS[sel],have=mine(sel),out=!!save.out?.[sel],short=(it.c||0)-coins(),d=daysLeft();
  const buy=()=>{purse().coins-=it.c;if(sel=='hint')save.hints=(save.hints||0)+1;else if(sel=='water')purse().water+=5;else own(sel);keep();garden();Sound.fx('prize');store(sel,sel=='hint'?`You have ${save.hints} extra hint${save.hints>1?'s':''}`:sel=='water'?`You have ${water()} drops`:'It is in your garden now!')};
  show('Shop',`<p>You have ${coins()} coins</p><div class="gain week"><img alt="" src="art/${prize.p}.webp"><p>${prize.n}, this week only<br>${w.won?'Won! It is yours to keep':`Win ${GOAL} new stars. So far: ${w.n}`}<br>${d} day${d>1?'s':''} left</p></div>`
    +ledges(all,j=>`<button data-a="${acts.push(()=>store(j))-1}" class="${j==sel?'sel':''}" aria-label="${ITEMS[j].n}${mine(j)?', yours':`, ${ITEMS[j].c} coins`}"><img class="${ITEMS[j].p.slice(0,4)}" alt="" src="art/${ITEMS[j].p}.webp">${mine(j)?'':`<span class="tag t">${ITEMS[j].c}</span>`}</button>`)
    +`<p id="about">${told||`${it.n}<br>${it.d||(have?out?'In your garden':'Put away':it.at?'Stands between the beds':'Goes round every bed')}`}</p>`
    +(have?btn(out?'Put away':'Put out',()=>{lay(sel,!out);keep();garden();store(sel)}):btn(short>0?`${short} more coins needed`:`Buy for ${it.c} coins`,short>0?()=>Sound.fx('knock'):buy,short<=0))+btn('Back',close,have||short>0))}
for(const b of ['store','store2'])$(b).onclick=()=>store();

/* ---------- a gift for every day ---------- */
// Seven days in a row fill the card, then it starts again. Missing a day goes back to the first.
const DAILY=[{water:3},{water:3,coins:10},{water:3,hints:1},{water:4,coins:15},{water:4,coins:20},{water:4,hints:1},{water:6,coins:50,hints:1}];
const due=()=>!!save.day&&today()>save.day.d,nextDay=()=>today()-save.day.d==1?save.day.n%7:0;
const says=g=>[g.water&&`${g.water} drops of water`,g.coins&&`${g.coins} coins`,g.hints&&'an extra hint'].filter(Boolean).join(', ').replace(/, ([^,]*)$/,' and $1');
function daily(){acts=[];const n=nextDay(),g=DAILY[n],face=g=>g.water==6?'chest':g.hints?'hint':g.coins?'coins':'water';
  show('Daily gift',`<div class="days">${DAILY.map((g,i)=>`<div class="day${i<n?' got':i==n?' now':''}"><img alt="" src="art/gift-${face(g)}.webp"><p>${i<n?'Done':'Day '+(i+1)}</p></div>`).join('')}</div><p id="about">Today: ${says(g)}</p><p class="fine">${n==6?'A full week! Tomorrow a new card starts':'Come back tomorrow for the next one'}</p>`+btn('Collect',()=>{
    save.day={d:today(),n:n+1};purse().water+=g.water;purse().coins+=g.coins||0;if(g.hints)save.hints=(save.hints||0)+1;keep();close();garden();Sound.fx('prize');if(!calm.matches)burst(innerWidth/2,innerHeight/2,26,300)},1))}
const greet=()=>{clearTimeout(greet.t);greet.t=setTimeout(()=>{if(due()&&home&&!open)daily()},700)};

/* ---------- worms: ten of them pop up in the garden now and then; tap one to make friends ---------- */
// One new worm at most each day. The rest of the time the ones already met come back to say hello.
const WORMS=['Wiggles','Sprout','Sir Squirm','Professor Noodle','Bowdine','Zip','Uncle Tash','King Crumb','Merlin','Captain Stripe'],met=()=>save.worms??=[];
const lawn=[...[0,1,2].flatMap(r=>[0,1,2].map(c=>[158+c*278,336+r*272])),[297,612]];
function wormBook(){acts=[];const m=met(),fresh=save.wormDay!=today()&&m.length<WORMS.length;show('My worms',`<p>${m.length} of ${WORMS.length} met</p>`+[0,5].map(r=>`<div class="ledge flasks">${[0,1,2,3,4].map(c=>r+c).map(k=>`<button data-w="${k}" class="${m.includes(k)?'':'none'}" aria-label="${m.includes(k)?WORMS[k]:'Not met yet'}"><img alt="" src="art/worm${k+1}.webp"></button>`).join('')}</div>`).join('')+`<p id="about">${m.length==WORMS.length?'You have met them all!':fresh?'A new worm is about today. Watch the grass and tap it!':'The next new worm comes tomorrow'}</p>`+btn('Back',close,1))}
$('panel').addEventListener('click',e=>{const b=e.target.closest('[data-w]');if(b)write('about',met().includes(+b.dataset.w)?WORMS[b.dataset.w]:'You have not met this one yet')});
function watch(first){clearTimeout(watch.t);if(home&&page<0)watch.t=setTimeout(popUp,first?2200:rnd(6000,13000))}
function popUp(){if(!home||page>=0)return;if(open||document.hidden||$('yard').querySelector('.worm'))return watch();
  const m=met(),left=WORMS.map((_,k)=>k).filter(k=>!m.includes(k)),fresh=left.length&&save.wormDay!=today(),pool=fresh?left:m;if(!pool.length)return watch();
  const k=pool[Math.random()*pool.length|0],[x,y]=lawn[Math.random()*lawn.length|0],b=document.createElement('button');b.className='worm';b.setAttribute('aria-label',fresh?'A new worm':WORMS[k]);b.style.cssText=`--x:${x};--y:${y}`;
  b.innerHTML=`<img class="mound" alt="" src="art/mound-back.webp"><span><img alt="" src="art/worm${k+1}.webp"></span><img class="mound" alt="" src="art/mound-front.webp">`;$('yard').append(b);Sound.fx('worm');
  const im=b.querySelector('span img'),T=(y,a)=>`translateY(${y}%) rotate(${a}deg)`,LIFE=5200;
  if(!calm.matches){b.animate([{opacity:0},{opacity:1,offset:.06},{opacity:1,offset:.94},{opacity:0}],LIFE);
    im.animate([{transform:T(102,0)},{transform:T(102,0),offset:.05,easing:'ease-out'},{transform:T(-3,4),offset:.16},...[-9,9,-8,8,-9,9,-5].map((a,i)=>({transform:T(i%2*4,a),offset:.24+i*.085,easing:'ease-in-out'})),{transform:T(0,0),offset:.84,easing:'ease-in'},{transform:T(102,0),offset:.94},{transform:T(102,0)}],{duration:LIFE,fill:'both'})}
  const gone=setTimeout(()=>{b.remove();watch()},LIFE);
  b.onclick=()=>{if(b.hit)return;b.hit=1;if(!m.includes(k)){m.push(k);save.wormDay=today();purse().coins+=5;keep();Sound.fx('node');gsay(`You met ${WORMS[k]}! ${m.length} of ${WORMS.length}, +5 coins`);if(!calm.matches)sparks(b,20,170)}else{Sound.fx('worm');gsay(`${WORMS[k]} says hello`);if(!calm.matches)sparks(b,7,90)}}}

/* ---------- the worlds, side by side ---------- */
const WORLDS=['Potion Works','Tiny Railway','Prism Caves','Frost Lake','Star Portals','Lantern Garden','Sky Islands','Ember Forge','Coral Current','Gear City'];
let page=0;   // -1 garden, 0 Potion Works, 1 Tiny Railway ...
const pages=$('worlds'),turn=i=>pages.scrollTo({left:(i+1)*pages.clientWidth,   // the garden is page -1, left of Potion Works
  behavior:calm.matches?'auto':'smooth'});
pages.insertAdjacentHTML('beforeend',WORLDS.map((w,i)=>i?`<div class="world themed" id="world${i+1}"><div class="sheet">
 <div class="a pic" style="--x:60;--y:32;--w:920;--h:290;background-image:var(--sign)"></div>
 <h2 class="a t serif" style="--x:117;--y:97;--w:786;--h:76;font-size:calc(66*var(--u));line-height:calc(76*var(--u))">${w}</h2>
 <div class="a t" style="--x:117;--y:171;--w:786;--h:38;font-size:calc(30*var(--u))" id="sub${i+1}">World ${i+1}  •  Locked</div>
 <img class="a look" alt="" loading="lazy" src="art/world${i+1}.webp" style="--x:64;--y:316;--w:872;--h:1154"><div class="a dim" style="--x:64;--y:316;--w:872;--h:1154"></div>
 <div class="a pic" style="--x:0;--y:250;--w:1110;--h:1360;pointer-events:none;background-image:var(--frame)"></div>
 <div class="a t need" id="need${i+1}" style="--x:120;--y:${i==1?384:424};--w:760;--h:130;${i==1?'':'font-size:calc(40*var(--u))'}">Finish ${WORLDS[i-1]} to open</div>${i==1?'<div class="a t" id="toopen" style="--x:120;--y:524;--w:760;--h:50;font-size:calc(36*var(--u))"></div>':''}
 <button class="a pic lock" aria-label="${w} is locked"></button>
 <button class="a pic turn prev" data-to="${i-1}" aria-label="Previous world"></button><button class="wide t back" data-to="0">Back to ${WORLDS[0]}</button>${i<WORLDS.length-1?`<button class="a pic turn next" data-to="${i+1}" aria-label="Next world"></button>`:''}
</div></div>`:'').join(''));
// each world has its own frame, sign, buttons and sky; they are only fetched when that world is close
function dress(){for(let i=Math.max(1,page-1);i<=Math.min(WORLDS.length-1,page+2);i++){const w=$('world'+(i+1));if(w.dataset.on)continue;w.dataset.on=1;for(const k of ['sign','frame','back','lock','prev','next','wide'])w.style.setProperty('--'+k,`url(art/${k}${i+1}.webp)`)}}
pages.addEventListener('scroll',()=>{const was=page;page=Math.round(pages.scrollLeft/pages.clientWidth)-1;dress();if(was!=page)watch(true);if(was&&!page)roadDirty=true;pages.classList.toggle('grow',page<0)},{passive:true});
pages.addEventListener('click',e=>{const b=e.target.closest('[data-to],.lock');if(!b)return;if(b.dataset.to)return turn(+b.dataset.to);Sound.fx('knock');b.classList.remove('no');void b.offsetWidth;b.classList.add('no')});
function gates(){const n=LEVELS.filter(l=>save.best[id(l)]).length,all=n==LEVELS.length,w=$('world2');write('sub2',`World 2  •  ${all?'Opening soon':'Locked'}`);write('need2',all?`You did it! ${WORLDS[1]} is still being built`:`Finish all ${LEVELS.length} levels of ${WORLDS[0]} to open`);write('toopen',all?'':`${n} of ${LEVELS.length} finished`);w.querySelector('.lock').hidden=all}

/* ---------- main page: the level map ---------- */
// A glass tube winds up a 3-wide slate with a level on every second square. Potion fills it as levels are finished.
const spots=LEVELS.length,stops=2*(spots-1),rows=(stops/3|0)+1,goal=()=>Math.min(stops,2*doneCount()),trail=[...Array(stops+1)].map((_,k)=>{const r=k/3|0,c=k%3;return(rows-1-r)*3+(r%2?2-c:c)});
// Only the stretch in the window (1154 tall) and a margin is drawn, so a long map costs no more than a short one.
const EDGE=31,tall=rows*270+2*EDGE,BAND=Math.min(tall,1154+2*330),map=new Liquid($('roadliquid'),$('roadshadow'),EDGE,872,BAND),doneCount=()=>{let i=0;while(i<LEVELS.length&&save.best[id(LEVELS[i])])i++;return i};
let bandTop=-1,flow=0,reach=-1,roadDirty=true; // squares the potion has reached; medallion it has reached
const ready=i=>i===0||!!save.best[id(LEVELS[i-1])]||!!save.best[id(LEVELS[i])];
function tally(t){clearTimeout(tally.t);const n=LEVELS.reduce((a,l)=>a+(save.best[id(l)]?.stars||0),0);write('tally',t||`World 1  •  ${n} of ${LEVELS.length*3} stars`);if(t)tally.t=setTimeout(tally,2400)}
const made=[];
function nodes(){ // medallions light up when the potion gets to them
  const got=Math.floor(flow/2+.02);if(got===reach)return;const first=reach<0;reach=got;
  const box=$('nodes');for(let i=0;i<spots;i++){const c=trail[i*2],L=LEVELS[i],b=save.best[id(L)],k=b&&(i<=got||i>doneCount())?'done':i<=got?'now':'lock';
    const html=`<button class="node t ${k}" data-i="${i}" style="--x:${EDGE+(c%3+.5)*270};--y:${EDGE+((c/3|0)+.5)*270}" aria-label="Level ${L.level}${k=='lock'?', locked':b?`, ${b.stars} of 3 stars`:''}"><b class="serif">${L.level}</b>${stars(b?b.stars:0)}${i%5==4?`<img class="hang${bottle(i/5|0)?'':' none'}" alt="" src="art/flask${(i+1)/5}.webp">`:''}${b||!gift(i)?'':`<img class="gift" alt="" src="art/gift-${GIFT[gift(i)]}.webp">`}</button>`;
    if(made[i]===html)continue;made[i]=html;const t=document.createElement('template');t.innerHTML=html;box.children[i]?box.children[i].replaceWith(t.content):box.append(t.content)}
  const e=$('nodes').children[got];if(!first&&e)Sound.fx('node');if(!first&&e&&!calm.matches){e.animate([{transform:'scale(.7)'},{transform:'scale(1.25)'},{transform:'none'}],{duration:480,easing:'ease-out'});sparks(e,16,190)}
}
$('track').style.height=`calc(${tall}*var(--u))`;for(const c of [map.c,map.sc])c.style.height=`calc(${BAND}*var(--u))`;
// keep the end of the potion in the middle of the window
function look(){const a=trail[Math.floor(flow)],b=trail[Math.min(stops,Math.ceil(flow))],y=c=>(c/3|0)*270+135,f=flow%1;$('road').scrollTop=(24+EDGE+y(a)+(y(b)-y(a))*f)*unit()-$('road').clientHeight/2}
const suggest=()=>{const d=doneCount();if(d<LEVELS.length)return d;let w=0;LEVELS.forEach((l,i)=>{if(save.best[id(l)].stars<save.best[id(LEVELS[w])].stars)w=i});return w};
function goHome(){
  close();home=true;$('home').className='';$('stage').inert=true;pages.scrollLeft=pages.clientWidth;gates();garden();dress();reach=-1;roadDirty=true;
  const to=goal();if(calm.matches||flow>to)flow=to;nodes();tally();look();
  const i=suggest();$('go').setAttribute('aria-label',(save.best[id(LEVELS[i])]?'Replay':'Play')+' level '+LEVELS[i].level);
}
function enter(i){
  start(i);home=false;$('home').className='gone';$('stage').inert=false;close();prev=performance.now();G.dirty=true;
  const intro=G.L.valves.length?'valve':'draw';if(!save.seen[intro])rules(intro);
}
$('go').onclick=()=>enter(suggest());
$('nodes').addEventListener('click',e=>{const b=e.target.closest('.node');if(!b)return;const i=+b.dataset.i;if(LEVELS[i]&&ready(i))return enter(i);
  b.classList.remove('no');void b.offsetWidth;b.classList.add('no');Sound.fx('knock');tally(`Finish level ${LEVELS[i-1].level} first`)});
let roadDrawn=0;const TRAIL=Liquid.curve(trail,3,810);
function road(now,dt){
  if(page)return;
  const to=goal(),moving=flow<to;if(moving){flow=Math.min(to,flow+dt/520*Math.max(1,(to-flow)/1.6));nodes();look();Sound.fx('stream',0,0,.11);if(flow>=to){save.flow=flow;keep()}}
  const at=Math.round(Math.max(0,Math.min(tall-BAND,$('road').scrollTop/unit()-24+577-BAND/2)));
  if(bandTop<0||Math.abs(at-bandTop)>110||at!=bandTop&&(at==0||at==tall-BAND)){bandTop=at;roadDirty=true;for(const c of [map.c,map.sc])c.style.top=`calc(${at}*var(--u))`}
  if(!moving&&!roadDirty&&(calm.matches||now-roadDrawn<32))return;
  const all=TRAIL.map(p=>[p[0],p[1]-bandTop,p[2]]),L=[{color:'#8fb3b5',glass:1,pts:all}];if(flow>.02)L.push({color:4,pts:Liquid.cut(all,flow)});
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
// a hint: one colour's way across the board, faint, for a moment
const GLIMPSE=2600,glimpse=now=>{const h=G.ghost;if(!h)return[];const t=now-h.at,l=G.L.lines[h.j];return t<=0?[]:[{color:l.color,ghost:.5*Math.max(0,Math.min(1,t/300,(GLIMPSE-t)/700)),pts:Liquid.curve(l.path,G.n,BOARD)}]};
function frame(now){
  requestAnimationFrame(frame);
  const dt=Math.min(100,now-prev);prev=now;Sound.scene(!home,open=='Paused');
  if(home)return road(now,dt);
  if(!open&&!G.won&&!document.hidden)G.ms+=dt;
  if(!open&&!G.won&&!stroke){const left=LIMIT[G.n]*1e3-G.ms;
    if(left<0&&!G.late){G.late=true;G.hinting='time';hud();G.hinting=false}
    else if(left>0&&left<3e4&&!G.soon){G.soon=true;say('30 seconds left to keep your star')}
    $('time').classList.toggle('low',left>0&&left<3e4)}
  const t=clock(G.ms);if($('time').textContent!==t)$('time').textContent=t;
  if(G.ghost&&now-G.ghost.at>GLIMPSE){G.ghost=null;G.dirty=true}
  let busy=G.dirty||!!stroke||!!G.pulse;
  const ease=1-Math.exp(-dt/(stroke?26:55));
  G.show.forEach((d,j)=>{const a=aim(j),to=a.cells||d.cells;
    if(d.cells!==to){let m=0;while(m<d.cells.length&&m<to.length&&d.cells[m]===to[m])m++;
      if(m<Math.min(d.cells.length,to.length)){d.T=Math.min(d.T,Math.max(0,m-1));d.cells=to}
      else if(to.length>=d.cells.length||d.T<=to.length-1)d.cells=to}
    const g=a.T-d.T;if(Math.abs(g)>.004){d.T+=g*ease;busy=true}else d.T=a.T;
    if(!a.cells&&d.T<.03){d.cells=[];d.T=0}});
  if(!busy&&!(G.ghost&&!open)&&(open||calm.matches||now-drawn<32))return;
  if(G.pulse&&now-G.pulse>1300)G.pulse=null;
  liquid.draw(G.show.map((d,j)=>d.T>.02?{color:G.L.lines[j].color,pts:Liquid.cut(Liquid.curve(d.cells,G.n,BOARD),d.T),pulse:G.pulse?(now-G.pulse)*1.6-120:undefined}:null).filter(Boolean).concat(glimpse(now)),TUBE*G.C,calm.matches?0:now/1000,busy);
  drawn=now;G.dirty=false;
}
const fit=()=>{liquid.size($('play').offsetWidth);map.size($('road').offsetWidth);if(home)look();if(fit.w!=pages.clientWidth){fit.w=pages.clientWidth;pages.scrollLeft=(page+1)*fit.w}G.dirty=roadDirty=true};
liquid.onready=map.onready=fit;new ResizeObserver(fit).observe(play);
addEventListener('pagehide',keep);document.addEventListener('visibilitychange',()=>{prev=performance.now();if(document.hidden)keep();else{garden();greet()}});
window.claude?.hot?.snapshot?.(state);
function boot(d){
  if(d&&d.best)save={...save,...d};
  upgrade();Sound.set(save.sound);speaker();
  delete save.now;start(suggest());
  beds().forEach(b=>{if(b&&!b[2])b[2]=Date.now()});
  if(!save.day)save.day=Object.keys(save.best).length?{d:0,n:0}:{d:today(),n:0};   // a new player gets the first gift on the second day
  flow=Math.min(save.flow||0,goal());goHome();greet();requestAnimationFrame(frame);
}
window.claude?.hot?.ready?window.claude.hot.ready(boot):boot(window.claude?.hot?.data);
}
