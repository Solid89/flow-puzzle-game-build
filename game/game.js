{
const $=id=>document.getElementById(id),KEY='flowpuzzle.v1',BOARD=840,PAD=40,HINTS=3;
// seconds to finish a board of each size and keep the star for time
const LIMIT={5:60,6:120,7:180,8:300,9:420,10:600},mins=s=>(s/60|0)+':'+String(s%60).padStart(2,'0');
// ---- the worlds that can be played: their levels, and what every fifth level wins ----
const SETS=[
  {w:1,name:'Potion Works',garden:'Potion Garden',rule:'valve',levels:LEVELS,shelf:'Potion shelf',art:'flask',one:'potion',won:'New potion',set:['Dragon Fizz','Moon Milk','Fern Tonic','Bottled Sun','Whisper Wine','Ember Syrup','Mermaid Dew','Heart Elixir','Goblin Gulp','Stardust',
    'Cherry Hex','Tide Tonic','Midnight Ink','Peach Fog','Frost Mint','Silver Sigh','Pixie Punch','Lemon Spark','Lava Drop','Elder Gold']},
  {w:2,name:'Tiny Railway',garden:'Railway Garden',rule:'bridge',levels:LEVELS2,wood:1,still:1,road:['#b08a5a',0],shelf:'Train yard',btn:'yard',art:'train',one:'train car',won:'New train car',set:['Little Red','Coal Tub','Log Hauler','Milk Tanker','Green Goods','Blue Bullet','Apple Cart','Circus Tent','Tall Traveler','Sunny Coach',
    'Snow Plow','Yard Crane','Cheese Wheels','Fish Tank','Night Sleeper','Balloon Car','Cake Express','Red Caboose','Crystal Car','Golden Engine']},
  {w:3,name:'Prism Caves',garden:'Crystal Garden',rule:'prism',levels:LEVELS3,crys:1,glow:1,still:1,road:['#5b4d86',6],shelf:'Gem case',btn:'case',art:'gem',one:'gem',won:'New gem',set:['Rose Heart','Sea Drop','Sun Citrine','Mint Step','Violet Geode','Sky Kite','Ember Star','Twin Shards','Moon Pearl','Royal Oval',
    'Clover Quartz','Ruby Square','Frost Hex','Honey Amber','Rainbow Opal','Midnight Marquise','Melon Slice','Dragon Eye','Crystal Crown','Grand Prism']}];   // still: its lines only move when something changes
MORE.forEach((w,i)=>SETS.push({w:i+4,btn:'case',levels:[LEVELS4,LEVELS5,LEVELS6,LEVELS7,LEVELS8,LEVELS9,LEVELS10][i],...w}));
SETS.forEach(w=>w.levels.forEach(l=>l.w=w.w));
let W=SETS[0];              // the world being played or looked at
// Worlds 4 to 10 keep their pictures in one file each, packs/world4.json and so on, fetched when the world comes near. art(name): where a picture is.
const raw={},urls={},packs={},ready=w=>w.w<4||packs[w.w]===true;
const art=n=>urls[n]??=raw[n]?URL.createObjectURL(new Blob([Uint8Array.from(atob(raw[n]),c=>c.charCodeAt(0))],{type:'image/webp'})):`art/${n}.webp`,arts=h=>h.replace(/art\/([\w-]+)\.webp/g,(_,n)=>art(n));
const bring=w=>ready(w)?Promise.resolve():packs[w.w]??=fetch(`packs/world${w.w}.json`).then(r=>r.ok?r.json():Promise.reject(r.status)).then(d=>{Object.assign(raw,d);packs[w.w]=true;looks(w)}).catch(e=>{delete packs[w.w];throw e});
const sx=(w=W)=>w.w>1?w.w:'',pic2=(n,w=W)=>art(n+(w.w>1?'-'+w.w:''));   // ids and pictures of every world but the first end in its number
const TO={right:[1,0],left:[-1,0],down:[0,1],up:[0,-1]};
const load=()=>{try{return JSON.parse(localStorage.getItem(KEY))||{}}catch{return{}}};
let save={best:{},seen:{},...load()};
const look=(l,w,joint)=>{l.wood=w.wood?joint:0;l.crys=w.crys;l.style=w.style||0;l.glow=w.glow};
const G={};                 // the level being played
let stroke=null,open=null,home=true;  // the line under the finger; the panel that is open; is the main page showing
const liquid=new Liquid($('liquid'),$('shadow'),PAD),glass=new Glass($('glass'),()=>G.dirty=true);   // glass draws Potion Works, liquid the other worlds

/* ---------- level ---------- */
function start(i,w=W){
  W=w;skin();const L=W.levels[i],n=L.size;stroke=null;clearTimeout(G.say);G.say=0;
  Object.assign(G,{i,L,n,C:BOARD/n,paths:L.lines.map(()=>[]),moves:0,last:-1,ms:0,hints:save.left?.[id(L)]??HINTS,used:0,undo:[],won:false,lostAt:0,ghost:null,late:false,soon:false});$('fx').replaceChildren();
  G.dot={};G.valve={};G.bridge={};G.prism={};G.trio={};for(const c of L.bridges||[])G.bridge[c]=1;for(const z of L.prisms||[])G.prism[z.at]=z;look(liquid,W,G.C/2);kit(L);
  L.lines.forEach((l,j)=>{const z=l.path.at(-1);G.dot[l.path[0]]=j;if(G.prism[z])G.trio[j]=z;else G.dot[z]=j});G.hue={};for(const c in G.dot)G.hue[c]=L.lines[G.dot[c]].color;   // trio: the lines that meet at one prism
  for(const v of L.valves)G.valve[v.at]=TO[v.to];
  G.show=L.lines.map(()=>({cells:[],T:0}));G.pulse=null;G.dirty=true;
  const neat=W.w>1?[100,200,200]:[100.8,201.6,201.6],at=(c,off,w,h)=>{const s=G.C/168;return`--x:${(c%n+.5)*G.C-off*s};--y:${((c/n|0)+.5)*G.C-off*s};--w:${w*s};--h:${h*s};`};
  if(W.w>1)$('board').style.backgroundImage=`url(${pic2('board'+n)})`;
  const own=(n,c,cls='',z=200,css='')=>`<div class="s ${cls}" data-c="${c}" style="${at(c,z/2,z,z)}${css}background-image:url(art/${n}-${W.w}.webp)"></div>`,way=(a,b)=>b-a==1?'right':a-b==1?'left':b>a?'down':'up';
  $('under').innerHTML=arts((L.ice||[]).map(c=>own('ice',c)).join('')+(L.currents||[]).flatMap(q=>q.map(c=>own('stream-'+way(...q),c))).join('')+(L.boulders||[]).map(b=>own('pit',b.hole,'pit')+own('boulder',b.at,'rock',200,`--dx:${(b.hole%n-b.at%n)*G.C};--dy:${((b.hole/n|0)-(b.at/n|0))*G.C};`)).join('')
    +(L.gates||[]).map((g,i)=>own(`gate${i+1}-shut`,g.gate,'gate')).join('')+(L.gears||[]).map(g=>own('wheel-'+g.kind+g.turn,g.at,'wheel')).join('')+(W.w>1?L.valves:[]).map(v=>`<div class="s" style="${at(v.at,100,200,200)}background-image:url(art/valve-${v.to}-under.webp)"></div>`).join('')+(L.bridges||[]).map(c=>`<div class="s" data-c="${c}" style="${at(c,100,200,200)}background-image:url(art/bridge.webp)"></div>`).join('')+(L.prisms||[]).map(z=>`<div class="s" style="${at(z.at,100,200,200)}background-image:url(art/socket-3.webp)"></div>`).join(''));
  $('over').innerHTML=arts((L.currents||[]).flatMap(q=>q.map(c=>own('foam-'+way(...q),c,'foam'))).join('')+(L.portals||[]).flatMap((q,i)=>q.map(c=>own('portal'+(i+1),c,'portal'))).join('')+(L.gates||[]).map((g,i)=>own(`lamp${i+1}-off`,g.lamp,'lantern')).join('')+(L.stars||[]).map(c=>own('stop',c,'stop')).join('')+L.valves.map(v=>`<div class="s valve" data-c="${v.at}" style="${at(v.at,...neat)}--dx:${TO[v.to][0]};--dy:${TO[v.to][1]};background-image:url(art/valve-${v.to}-${W.w>1?'over':1}.webp)"></div>`).join('')+(L.bridges||[]).map(c=>`<i class="s eave" hidden data-c="${c}" style="${at(c,35,70,184).replace(/--y:[^;]*/,`--y:${((c/n|0)+.5)*G.C-92*G.C/168}`)}"></i>`).join('')
    +L.lines.map((l,j)=>[l.path[0],l.path[l.path.length-1]].map(c=>G.prism[c]?'':`<div class="s dot" data-j="${j}" data-c="${c}" style="${W.w>1?at(c,80,200,210):at(c,...neat)}background-image:url(${W.w<2?`art/dot${l.color}-1.webp`:pic2('dot'+l.color+(G.prism[G.trio[j]]?.mix[2]===l.color?'-mix':''))})"></div>`).join('')).join('')
    +(L.prisms||[]).map(z=>`<div class="s prism" data-c="${z.at}" style="${at(z.at,100,200,200)}"><i></i><b></b></div>`).join(''));
  write('where',`World ${W.w}  •  Level ${L.level}`);write('par',`${L.lines.length} moves in ${mins(LIMIT[n])}`);
  hud(true);keep();
}
/* ---------- the special squares of worlds 4 to 10 ---------- */
// far: portal -> its twin. gate: gate -> its lantern. rock: boulder -> the square behind it. pit: pit -> its boulder. flow: current -> the next square. gear: 'bend' or 'straight', turn: quarter turns
function kit(L){const n=L.size;for(const k of ['ice','far','gate','star','rock','pit','flow','gear','turn'])G[k]={};G.told=false;
  for(const c of L.ice||[])G.ice[c]=1;for(const [a,b] of L.portals||[]){G.far[a]=b;G.far[b]=a}for(const g of L.gates||[])G.gate[g.gate]=g.lamp;for(const c of L.stars||[])G.star[c]=1;
  for(const b of L.boulders||[]){G.rock[b.at]=2*b.at-b.hole;G.pit[b.hole]=b.at}for(const [a,b] of L.currents||[]){G.flow[a]=b;G.flow[b]=2*b-a}for(const g of L.gears||[]){G.gear[g.at]=g.kind;G.turn[g.at]=g.turn}}
// the ways out of a gear: right and down for a bend, right and left for a straight, then a quarter turn clockwise each time
const leads=(c,b)=>{const q=[[1,0],[0,1],[-1,0],[0,-1]],t=G.turn[c];return(G.gear[c]=='bend'?[t,t+1]:[t,t+2]).some(k=>b-c===q[k%4][0]+q[k%4][1]*G.n)};
const covered=(c,but)=>G.paths.some((p,k)=>k!==but&&p.includes(c)),through=p=>p.length>1&&G.far[p.at(-1)]===p.at(-2);   // through: the line has just come out of a portal
function special(j,a,b,from,p){
  if(G.ice[a]&&from!==undefined&&b-a!==a-from)return'ice';
  if(G.gate[b]!==undefined&&!p.includes(G.gate[b]))return'gate';
  if(W.rule=='star'){const has=p.some(c=>G.star[c]);if(G.star[b]&&has)return'star2';if(G.dot[b]===j&&!has)return'star0'}
  if(G.rock[b]!==undefined&&a!==G.rock[b])return'rock';
  if(G.pit[b]!==undefined&&!p.includes(G.pit[b])&&!covered(G.pit[b],j))return'pit';
  if(G.flow[a]!==undefined&&b!==G.flow[a])return'flow';if(G.flow[b]===a)return'against';
  if(G.gear[a]&&!leads(a,b)||G.gear[b]&&!leads(b,a))return'gear';
  return null}
// a line left on ice slides on, and one left in a current is carried on, as far as nothing is in the way
function glide(j,p){for(let k=0;k<G.n;k++){const a=p.at(-1),b=G.ice[a]?2*a-p.at(-2):G.flow[a];if(b===undefined||b<0||b>=G.n**2||!nextTo(a,b)||p.includes(b)||covered(b,j)||G.far[b]!==undefined||stop(j,a,b,p.at(-2),p)!==null)return;p.push(b)}}
const face=(e,n)=>{if(e.dataset.face!==n){e.dataset.face=n;e.style.backgroundImage=`url("${art(n+'-'+W.w)}")`}};
function props(){if(W.w<4)return;const S=q=>document.querySelectorAll('#play '+q),turnOn=(e,on,fx)=>{if(e.classList.contains('on')===on)return;e.classList.toggle('on',on);if(on&&stroke){Sound.fx(...fx);if(!calm.matches)sparks(e,10,120)}};
  S('.lantern').forEach((e,i)=>{const on=covered(+e.dataset.c);turnOn(e,on,['node']);face(e,`lamp${i+1}-${on?'on':'off'}`);face(S('.gate')[i],`gate${i+1}-${on?'open':'shut'}`)});
  S('.stop').forEach((e,i)=>{const on=covered(+e.dataset.c);turnOn(e,on,['star',i%3]);face(e,on?'stop-on':'stop')});
  S('.rock').forEach((e,i)=>{const on=covered(+e.dataset.c);turnOn(e,on,['land']);S('.pit')[i].classList.toggle('on',on)});
  S('.wheel').forEach(e=>face(e,'wheel-'+G.gear[e.dataset.c]+G.turn[e.dataset.c]))}
function crank(c){G.turn[c]=(G.turn[c]+1)%(G.gear[c]=='bend'?4:2);Sound.fx('tap');props();if(!calm.matches)document.querySelector(`.wheel[data-c="${c}"]`).animate([{transform:'rotate(-90deg)'},{transform:'rotate(7deg)',offset:.75},{transform:'none'}],{duration:260,easing:'ease-out'})}
// the pictures of a line: it breaks where it goes through a portal
function strands(cells,T){const out=[];let a=0;for(let i=1;i<=cells.length;i++)if(i==cells.length||G.far[cells[i]]===cells[i-1]){if(T-a>.02&&i-a>1)out.push(Liquid.cut(Liquid.curve(cells.slice(a,i),G.n,BOARD),T-a));a=i}return out}
const ends=(j,c)=>G.dot[c]===j||!!G.prism[c],done=j=>{const p=G.paths[j];return p.length>1&&ends(j,p[p.length-1])};
const starsFor=m=>{const k=G.L.lines.length;return Math.max(1,3-(m<=k?0:m<=k+3?1:2)-G.used-(G.late?1:0))}; // extra moves cost stars, and so do each hint and running out of time
const write=(id,t)=>{const e=$(id);if(e.textContent!==String(t))e.textContent=t};   // leave unchanged text alone
function hud(fresh){
  const k=G.L.lines.length,fill=filled(),all=G.n**2,ok=G.L.lines.filter((l,j)=>done(j)).length;
  const need=G.L.lines.filter((l,j)=>!done(j)&&j!==G.last).length,s=starsFor(G.moves+need); // the best result still possible
  // judged when the finger lifts, not halfway through a line
  if(!stroke){let lost=0;document.querySelectorAll('#hud .star').forEach((e,i)=>{const on=i<s;if(on===e.classList.contains('on'))return;if(on){e.classList.add('on');clearTimeout(G.say);G.say=0;if(fresh!==true&&!calm.matches)sparks(e,9,95)}else if(fresh)dull(e);else lose(e,lost++)});
    if(lost&&!fresh&&!full())say(G.hinting=='time'?'Time is up: one star lost':G.hinting?'Hint used: one star lost':'Extra move: star lost! Undo to win it back')}
  shine();props();write('moves',G.moves);$('moves').classList.toggle('long',G.moves>99);write('left',G.hints+(save.hints||0));
  $('bar').style.setProperty('--w',784*fill/all);$('bar').style.visibility=fill?'visible':'hidden';
  if(!G.say)write('note',ok==k&&fill<all?`All joined! Now fill the last ${all-fill} square${all-fill>1?'s':''}`:`${fill} of ${all} squares filled  •  ${ok} of ${k} colors`);$('note').classList.toggle('said',!!G.say||ok==k&&fill<all);
}
// A prism glows in the colours of the lines that have reached it, and in the mixed colour once all three are there.
function shine(){document.querySelectorAll('.prism').forEach(e=>{const c=+e.dataset.c,L=G.paths.map((p,j)=>p.length>1&&p[p.length-1]===c?j:-1).filter(j=>j>=0),lit=L.length>2,col=(lit?[G.prism[c].at&&G.L.lines[L.find(j=>G.prism[G.trio[j]].mix[2]===G.L.lines[j].color)].color]:L.map(j=>G.L.lines[j].color)).map(k=>COLORS[k]);
  const on=e.classList.contains('lit'),sig=col.join();if(e.was===sig&&on===lit)return;e.was=sig;e.firstChild.style.background=!col.length?'none':col.length<2?col[0]:`linear-gradient(90deg,${col.join()})`;e.classList.toggle('some',col.length>0);e.classList.toggle('lit',lit);
  if(lit&&!on){Sound.fx('bloom',0,90);if(!calm.matches){sparks(e,14,150);e.classList.remove('pop');void e.offsetWidth;e.classList.add('pop')}}})}
function say(t){clearTimeout(G.say);write('note',t);$('note').classList.add('said');G.say=setTimeout(()=>{G.say=0;hud()},2600)}
const id=L=>L.w+'-'+L.level;    // world-level, the name progress is saved under
const clock=ms=>{const s=Math.floor(ms/1000);return String(Math.floor(s/60)).padStart(2,'0')+':'+String(s%60).padStart(2,'0')};
const state=()=>save;   // a half-played board is not kept: every visit to a level starts clean
function keep(){try{localStorage.setItem(KEY,JSON.stringify(state()))}catch{}}

/* ---------- drawing with a finger ---------- */
const nextTo=(a,b)=>{const d=Math.abs(a-b);return d==G.n||(d==1&&(a/G.n|0)==(b/G.n|0))};
// null if the line may go from square a to square b, otherwise what stops it
function stop(j,a,b,from,p){
  if(G.bridge[a]&&from!==undefined&&b-a!==a-from)return'bridge';   // straight on, over or under
  if(G.dot[b]!==undefined&&G.dot[b]!==j)return'dot';
  if(G.prism[b]){if(G.trio[j]===undefined)return'whole';if(G.paths.some((p,k)=>k!==j&&p.length>1&&p[p.length-1]===b&&G.trio[k]!==G.trio[j]))return'mixed'}
  for(const c of [a,b]){const v=G.valve[c];if(v&&b-a!==v[0]+v[1]*G.n)return c}
  return W.w>3?special(j,a,b,from,p):null;
}
function where(e){const r=$('play').getBoundingClientRect(),k=920/r.width;return[((e.clientX-r.left)*k-PAD)/G.C,((e.clientY-r.top)*k-PAD)/G.C]}
const clampCell=v=>Math.max(0,Math.min(G.n-1,Math.floor(v)));
function grab(e){
  if(stroke||open||home||G.won||e.button>0)return;
  const [x,y]=where(e),c=clampCell(y)*G.n+clampCell(x);let j=G.dot[c],path=null;
  if(x<-.3||y<-.3||x>G.n+.3||y>G.n+.3)return;
  if(G.gear[c]&&!covered(c)){e.preventDefault();return crank(c)}
  let pick=null;
  if(j!==undefined)path=[c];
  else if(G.prism[c]&&(pick=G.paths.map((p,k)=>k).filter(k=>done(k)&&G.paths[k].at(-1)===c)).length){   // several lines end here: the way the finger moves tells which one to pick up
    const far=k=>{const q=G.paths[k].at(-2);return Math.hypot(q%G.n+.5-x,(q/G.n|0)+.5-y)};j=pick.sort((a,b)=>far(a)-far(b))[0];path=G.paths[j].slice()}
  else{j=G.paths.findIndex(p=>p[p.length-1]===c);if(j<0)j=G.paths.findIndex(p=>p.includes(c));if(j>=0)path=G.paths[j].slice(0,G.paths[j].indexOf(c)+1);
    else{ // a near miss still picks up the closest dot or loose end
      let best=.85;const near=(cell,j2,p)=>{const d=Math.hypot(cell%G.n+.5-x,(cell/G.n|0)+.5-y);if(d<best){best=d;j=j2;path=p}};
      G.paths.forEach((p,k)=>p.length&&!done(k)&&near(p[p.length-1],k,p.slice()));
      for(const d in G.dot)near(+d,G.dot[d],[+d]);
      if(!path)return}}
  e.preventDefault();try{$('play').setPointerCapture(e.pointerId)}catch{}
  stroke={id:e.pointerId,j,path,x,y,snap:snap(),live:false,told:-1,pick};emerge(stroke);
  document.querySelectorAll(`.dot[data-j="${j}"]`).forEach(d=>d.classList.add('on'));
  move(e);
}
// A bridge is two places in one square: over it (left-right) and under it (up-down).
// A prism has a place for each line that ends there.
const place=(p,k,j)=>G.prism[p[k]]?p[k]+G.n**2*(2+j):G.bridge[p[k]]&&Math.abs(p[k]-p[k-1])==G.n?p[k]+G.n**2:p[k];
function filled(){const c={};for(const p of G.paths)for(const q of p)c[q]=(c[q]||0)+1;let n=0;for(const q in c)n+=c[q]>=(G.prism[q]?3:G.bridge[q]?2:1);return n}   // a bridge counts once both ways are used, a prism once all three lines are there
const snap=()=>({turn:{...G.turn},paths:G.paths.map(p=>p.slice()),moves:G.moves,last:G.last});
// a line that goes into a portal comes out of its twin; s.off: the finger is still at the first one
function emerge(s){const p=s.path,c=p.at(-1);s.off=false;if(G.far[c]===undefined||through(p))return;p.push(G.far[c]);s.off=true;if(!G.told){G.told=true;Sound.fx('bloom');say('Carry on from the other portal')}}
function step(b){
  const s=stroke,p=s.path,a=p[p.length-1],k=p.indexOf(b);
  if(k>=0){p.length=k+1;emerge(s);return true}
  if(p.length>1&&ends(s.j,a))return false;           // already joined
  const why=stop(s.j,a,b,p[p.length-2],p);if(why!==null){s.why=why;return false}
  p.push(b);emerge(s);return true;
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
      if(s.pick&&!s.live&&goal!==s.path.at(-1)){const k=s.pick.find(k=>G.paths[k].at(-2)===goal);s.pick=null;if(k!==undefined&&k!==s.j){s.j=k;s.path=G.paths[k].slice();document.querySelectorAll('.dot').forEach(d=>d.classList.toggle('on',+d.dataset.j===k))}}
      if(s.off){if(goal===s.path.at(-1))s.off=false;if(goal===s.path.at(-1)||goal===s.path.at(-2)||!s.path.includes(goal))continue}
      if(s.path.includes(goal)){if(goal!==s.path[s.path.length-1])moved=step(goal)||moved;continue}
      for(let g=0;g<2*G.n;g++){const h=s.path[s.path.length-1],dx=X-h%G.n-.5,dy=Y-(h/G.n|0)-.5;if(h===goal||s.off)break;
        const sx=cx-h%G.n?Math.sign(dx):0,sy=cy-(h/G.n|0)?Math.sign(dy)*G.n:0,o=Math.abs(dx)>Math.abs(dy)?[sx,sy]:[sy,sx];
        if(o.some(d=>d&&step(h+d)))moved=true;else break}
    }
    s.x=x;s.y=y}
  if(moved){s.live=true;s.told=-1;
    const lay=()=>{const mine=new Set(s.path.map((_,k)=>place(s.path,k,s.j)));
    G.paths=s.snap.paths.map((p,j)=>{if(j===s.j)return s.path.slice();const k=p.findIndex((_,k)=>mine.has(place(p,k,j)));return k<0?p:k<2?[]:p.slice(0,k)})};lay();
    for(const h in G.pit)if(!covered(G.pit[h])){const k=s.path.indexOf(+h);if(k>0){s.path.length=k;lay()}G.paths=G.paths.map(p=>{const k=p.indexOf(+h);return k<0?p:p.slice(0,k)})}   // without its boulder a pit is open again
    if(s.path.length>1&&done(s.j)&&!s.popped){s.popped=true;pop(s.j);Sound.fx('join',G.L.lines[s.j].color)}else if(!done(s.j))s.popped=false;
    Sound.fx('flow',s.path.length,0,.05);G.dirty=true;hud();if(full())return drop({pointerId:s.id})}
  else if(SAY[s.why]&&s.told!==s.why){s.told=s.why;Sound.fx('knock');say(SAY[s.why])}
  else if(typeof s.why=='number'&&s.told!==s.why){s.told=s.why;Sound.fx('knock');const v=document.querySelector(`.valve[data-c="${s.why}"]`);v.classList.remove('no');void v.offsetWidth;v.classList.add('no');
    const [vx,vy]=G.valve[s.why],h=s.path[s.path.length-1],back=h===s.why+vx+vy*G.n;
    say(back?'Wrong way! Start from the other dot':'Valves only go the way the arrow points')}
}
const SAY={ice:'Ice is slippery: lines go straight across',gate:'This gate opens for the line that lights its lantern',star2:'Only one star for each line',star0:'This line still needs a star',rock:'Push the boulder toward its pit',pit:'Push a boulder in to fill this pit',flow:'The current carries your line along',against:'Lines cannot go against the current',gear:'Tap the gear to turn its track',bridge:'Lines go straight across a bridge',whole:'Only mixing colors go into a crystal',mixed:'This crystal is mixing other colors'};
function pop(j){document.querySelectorAll(`.dot[data-j="${j}"]`).forEach(d=>{d.classList.remove('pop');void d.offsetWidth;d.classList.add('pop')})}
const full=()=>G.L.lines.every((l,j)=>done(j))&&filled()==G.n**2;
function drop(e){
  const s=stroke;if(!s||e.pointerId!==s.id)return;stroke=null;
  document.querySelectorAll('.dot.on').forEach(d=>d.classList.remove('on'));
  if(s.live){if(!done(s.j)&&s.path.length>1&&W.w>3){glide(s.j,s.path);G.paths[s.j]=s.path.slice();if(done(s.j)){pop(s.j);Sound.fx('join',G.L.lines[s.j].color)}}G.paths=G.paths.map(p=>p.length<2?[]:p);commit(s.snap,s.j)}
  G.dirty=true;
}
// Every stroke that changes the board is one move, even when it carries on with the same color.
function commit(before,j){
  if(JSON.stringify(before.paths)===JSON.stringify(G.paths))return hud();
  const was=before.paths[j],on=through(was)&&was.every((c,k)=>G.paths[j][k]===c);   // carrying on from a portal is still the same move
  G.undo.push(before);G.moves+=on?0:1;G.last=j;hud();keep();if(full())win();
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

document.addEventListener('click',e=>{const b=e.target.closest?.('button');if(b&&!b.closest('#undo,#restart,#hint,[id^=nodes],#beds,.lock'))Sound.fx('tap')},true);
function sound(back){acts=[];const o={music:1,fx:1,...save.sound},flip=k=>()=>{save.sound={...o,[k]:o[k]?0:1};Sound.set(save.sound);keep();speaker();sound(back)};
  show('Sound',btn(`Music: ${o.music?'on':'off'}`,flip('music'),o.music)+btn(`Sound effects: ${o.fx?'on':'off'}`,flip('fx'),o.fx)+btn('Back',back))}
const speaker=()=>{const o=save.sound;document.querySelectorAll('.sound').forEach(e=>e.style.backgroundImage=`url(art/icon-${o&&!o.music&&!o.fx?'mute':'sound'}.webp)`)};
const pause=()=>{acts=[];show('Paused',`<p>Level ${G.L.level}  •  ${clock(G.ms)}</p>`+btn('Keep playing',close,1)+btn('Sound',()=>sound(pause)),'dark')},menu=()=>{acts=[];show('Menu',btn('Keep playing',close,1)+btn('Level map',goHome)+btn('Sound',()=>sound(menu))+btn('How to play',()=>rules('all'))+'<claude-share hidden><button class="wide t">Share</button></claude-share>')};

/* ---------- panels ---------- */
let acts=[];
const btn=(t,f,go)=>`<button class="wide t${go?' go':''}" data-a="${acts.push(f)-1}">${t}</button>`;
const stars=(s,id='')=>`<span class="stars" ${id}>${[0,1,2].map(i=>`<span class="pic star${i<s?' on':''}"><i></i></span>`).join('')}</span>`;
function show(title,html,dark){html=arts(html);$('panel').innerHTML=`<h1 class="serif">${title}</h1>${html}`;$('shade').className='open '+(dark||'');$('stage').inert=true;open=title;$('panel').querySelector('.go')?.focus({preventScroll:true,focusVisible:false})}
function close(){award.n++;$('fx').replaceChildren();$('shade').className='';$('stage').inert=home;open=null;acts=[]}
$('panel').addEventListener('click',e=>{const b=e.target.closest('[data-a]');if(b)acts[b.dataset.a]()});
const SQUARE=/^(valve|stream|foam|ice|portal|lamp|gate|stop|boulder|plug|wheel)/,NEWS={valve:'one-way valve',bridge:'bridges',prism:'color crystals',ice:'sliding ice',portal:'portals',lamp:'lanterns and gates',star:'star stops',rock:'boulders',flow:'water currents',gear:'turning gears'};
function rules(kind){acts=[];
  const neat={dot0:'dot0-1',tile:'tile-1','star-on':'star-on-1','valve-right-over':'valve-right-1'},pic=(...n)=>`<div>${n.map((f,i)=>`<i style="background-image:url(art/${W.w<2&&neat[f]||f}.webp);${SQUARE.test(f)?'height:calc(150*var(--u));margin:calc(-75*var(--u)) 0 0 calc(-75*var(--u));':''}${n.length>1&&!SQUARE.test(f)?`transform:translateX(calc(${i?38:-38}*var(--u))) scale(.8)`:''}"></i>`).join('')}</div>`;
  const tag=W.w>1?'-'+W.w:'',row=(p,t)=>`<div class="rule">${p}<p>${t}</p></div>`,R={
    ice:row(pic('ice-4'),'Ice is slippery. A line goes straight across it and cannot turn.'),
    portal:row(pic('portal1-5'),'Draw into a portal and your line comes out of the one in the same color.')+row(pic('portal2-5'),'Lift your finger and carry on from there. It is still the same move.'),
    lamp:row(pic('lamp1-on-6'),'A line lights the lantern that it runs through.')+row(pic('gate1-shut-6'),'The gate in the same color opens for that line only, so light the lantern first.'),
    star:row(pic('stop-7'),'Every line picks up one star on its way. Just one, no more and no less.'),
    rock:row(pic('boulder-8'),'Push a boulder from behind and it drops into the pit in front of it.')+row(pic('plug-8'),'A pit with a boulder in it is safe to cross.'),
    flow:row(pic('stream-right-9','foam-right-9'),'Flowing water carries a line along, the way it flows, to the end of the stream.'),
    gear:row(pic('wheel-bend0-10'),'Lines have to follow the track in a gear. Tap a gear to turn it.')+row(pic('wheel-straight0-10'),'Turning a gear is free. It is not a move.'),join:`<div class="rule">${pic('dot0'+tag,'dot0'+tag)}<p>Drag from a dot to its match.</p></div>`,fill:`<div class="rule">${pic('tile'+tag)}<p>Fill every square. Lines can’t cross${W.w==2?', except at a bridge':''}.</p></div>`,
    cost:`<div class="rule">${pic('star-on')}<p>Each time you draw is one move. Extra moves and hints cost stars, and so does running out of time.</p></div>`,
    valve:`<div class="rule">${pic(...W.w>1?['valve-right-under']:[],'valve-right-over')}<p>A valve only lets a line through the way its arrow points.</p></div>`,
    bridge:`<div class="rule">${pic('bridge')}<p>Two lines share a bridge: one goes over, one goes under. Both ways must be used.</p></div>`,
    prism:`<div class="rule">${pic('prism-3')}<p>Three lines end at a crystal: two colors go in, and the color they make comes out.</p></div><div class="rule">${pic('dot5-mix-3')}<p>The ring shows which two colors to mix: red and yellow make orange.</p></div>`};
  const more={bridge:'<p>Lines always go straight across.</p>',valve:'<p>Blocked? Start from the other dot.</p>',flow:'<p>Blocked? Start from the other dot.</p>'};
  show(NEWS[kind]?'New: '+NEWS[kind]:'How to play',NEWS[kind]?R[kind]+(more[kind]||''):R.join+R.fill+(kind=='all'?R[W.rule]:'')+R.cost);
  $('panel').insertAdjacentHTML('beforeend',btn(kind=='all'?'Got it':'Start',()=>{if(kind!='all')save.seen[kind]=1;close();keep()},1))}
function win(){
  Sound.fx('win',0,120);G.won=true;G.pulse=performance.now();const set=G.i/5|0,had=bottle(set),was=earned(),lit=total();const s=starsFor(G.moves),k=id(G.L),old=save.best[k],fast=old&&G.ms>=old.ms;
  save.best[k]={stars:Math.max(s,old?.stars||0),ms:Math.min(G.ms,old?.ms??1/0)};delete save.left?.[k];const prized=weekly(Math.max(0,s-(old?.stars||0)));keep();
  const sky=Object.keys(SKIES).find(k=>SKIES[k].s>lit&&SKIES[k].s<=total()),got=bottle(set),now=earned(),fresh=now.kinds.find(k=>!was.kinds.includes(k)),loot=[fresh===undefined?'':`${PLANTS[fresh]} seed`,now.water>was.water?`+${now.water-was.water} water`:'',now.coins>was.coins?`+${now.coins-was.coins} coins`:''].filter(Boolean),
    cells=(loot.length?`<div class="gain"><img alt="" src="art/gift-${GIFT[gift(G.i)]}.webp"><p>${loot.join('<br>')}</p></div>`:'')+(got>had?`<div class="gain"><img class="${W.art}" alt="" src="art/${W.art}${set+1}.webp">${got>1?STAR:''}<p>${had?'Gold star for':W.won+':'}<br>${W.set[set]}${had?'':'!'}</p></div>`:''),extra=prized?`<div class="gain week"><img alt="" src="art/${ITEMS[prized].p}.webp"><p>Weekly prize:<br>${ITEMS[prized].n}!</p></div>`:sky?`<div class="gain week"><img alt="" src="art/sky-${sky}.webp"><p>New for your garden:<br>${SKIES[sky].n}!</p></div>`:'',prize=(cells||extra)&&`<div id="prize">${cells+extra}</div>`;
  const i=G.i,more=G.moves-G.L.lines.length,count=(n,w)=>n>0?`${n} ${w}${n>1?'s':''}`:'',cause=[count(more,'extra move'),count(G.used,'hint'),G.late?'time ran out':''].filter(Boolean).join(', ');
  setTimeout(()=>{if(G.i!==i||!G.won)return;acts=[];const last=i==W.levels.length-1;
    show(`Level ${G.L.level} complete!`,stars(0,'id="won"')+`<p id="why">${s==3?'Perfect!':`${cause}: ${3-s} star${s<2?'s':''} lost`}</p>${prize}<div class="score"><p>Moves<b>${G.moves}</b></p><p>Time<b>${clock(G.ms)}</b></p><p>Best time<b>${clock(save.best[k].ms)}</b></p></div>`
      +(last&&W.w<SETS.length?btn('See the next world',()=>{goHome();setTimeout(()=>home&&turn(W.w),900)},1):btn(last?'Level map':'Next level',goHome,1))+btn('Play again',()=>{close();start(i)}));
    if(!fast&&old)$('panel').querySelector('.score p:last-child').firstChild.data='New best';
    award([...$('won').querySelectorAll('.star')],s);if(prize){const me=award.n;setTimeout(()=>{const e=$('prize');if(award.n!=me||!e)return;e.style.opacity=1;Sound.fx('prize');if(calm.matches)return;const r=e.querySelector('img').getBoundingClientRect();
      e.animate([{transform:'scale(.2) rotate(-14deg)',opacity:0},{transform:'scale(1.18) rotate(5deg)',opacity:1,offset:.55},{transform:'none',opacity:1}],{duration:620,easing:'ease-out'});burst(r.left+r.width/2,r.top+r.height/2,24,260)},1900+(3-s)*750)}},Math.max(1250,G.lostAt+2300-performance.now()));
}
addEventListener('keydown',e=>{if(e.key=='Escape'&&['Menu','Paused','Sound',...SETS.map(w=>w.shelf),'Sky','My plants','Plant a seed','Shop','My worms'].includes(open))close()});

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
const STAR='<i class="seal"></i>';
const bottle=(k,w=W)=>{const b=w.levels.slice(k*5,k*5+5).map(l=>save.best[id(l)]);return b.every(Boolean)?b.every(x=>x.stars==3)?2:1:0},shelfFull=(w=W)=>w.set.filter((_,k)=>bottle(k,w)).length;
function about(k){const L=W.levels.slice(k*5,k*5+5),b=bottle(k),n=L.reduce((a,l)=>a+(save.best[id(l)]?.stars||0),0);
  return b==2?`${W.set[k]}: all 15 stars!`:b?`${W.set[k]}: ${n} of 15 stars. Get all 15 for a gold star`:`Finish levels ${k*5+1} to ${k*5+5} to win this ${W.one}`}
function shelf(w){W=w;skin();acts=[];save['shelf'+sx()]=shelfFull();keep();badge();
  show(W.shelf,`<p>${shelfFull()} of ${W.set.length} collected</p>`+[0,5,10,15].map(r=>`<div class="ledge flasks">${[0,1,2,3,4].map(c=>r+c).map(k=>{const b=bottle(k);return`<button data-k="${k}" class="${b?'':'none'}" aria-label="${about(k)}"><img class="${W.art}" alt="" src="art/${W.art}${k+1}.webp">${b>1?STAR:''}</button>`}).join('')}</div>`).join('')+`<p id="about">${about(Math.min(shelfFull(),W.set.length-1))}</p>`+btn('Back',close,1));}
$('panel').addEventListener('click',e=>{const b=e.target.closest('[data-k]');if(b)write('about',about(+b.dataset.k))});
function badge(){for(const w of SETS){const f=$('fresh'+sx(w)),n=f&&shelfFull(w)-(save['shelf'+sx(w)]||0);if(f){f.hidden=n<1;write(f.id,Math.max(n,0))}}
  const s=waiting().length,w=water();$('sown').hidden=!s;for(const e of SETS.map(w=>'sow'+sx(w)))if($(e)){$(e).hidden=!s&&!(w&&(thirsty()||wilting()));write(e,s||'!')}
  write('sown',s);write('wet',w)}   // the sprout button: seeds to plant, or ! when a plant could be watered

/* ---------- the garden: about one level in three gives water, a seed, coins or a chest ---------- */
// What was won is always worked out from the finished levels, and what was used from the garden itself, so the two can't disagree.
const GIFT={W:'water',S:'seeds',C:'coins',X:'chest'},GIFTS='S'+'..W...S..C..W...S..X'.repeat(5).slice(1),gift=i=>GIFT[GIFTS[i]]?GIFTS[i]:'';
const PLANTS=['Sunburst','Giggle Caps','Moonpetal','Fizzberry','Ember Tulip','Bubble Bloom','Blushing Rose','Curly Fern','Night Bells','Prickle Posy','Starflower','Golden Tree',
  'Signal Poppy','Station Daisy','Whistle Bells','Cherry Stop','Lavender Line','Steam Puff','Pumpkin Freight','Platform Tulip','Blue Junction','Pineapple Express','Midnight Dahlia','Starlight Fir',
  'Glowcap','Amethyst Lily','Echo Bells','Lantern Berry','Quartz Tulip','Cave Curl','Ember Bubble','Jade Shards','Ruby Thistle','Opal Rose','Deepwater Orchid','Prism Tree',...MOREPLANTS],BEDS=12,RARE=BEDS-1,GOLD=2,rare=k=>k%BEDS==RARE;   // twelve for each world, the last one rare
let plot=0;   // which garden is showing, in the order of the worlds
const part=k=>k/BEDS|0;
const seedLevel=[...GIFTS].flatMap((g,i)=>g=='S'?[i]:[]),need=k=>rare(k)?[4,10]:[3,6];   // water to become a bud, and to bloom
// "bonus" is what someone had won under the first, more generous rules, so that nobody loses anything.
function earned(){const x={water:0,coins:0,seeds:0,...save.bonus},kinds=[];let {water,coins}=x;
  SETS.forEach((w,p)=>{let seeds=p?0:x.seeds;w.levels.forEach((l,i)=>{const g=gift(i);if(!g||!save.best[id(l)])return;water+=g=='W'?6:g=='X'?4:0;coins+=g=='C'?40:g=='X'?60:0;seeds+=g=='S'});
    const more=Math.max(0,seeds-RARE);coins+=more*40;for(let k=0;k<seeds-more;k++)kinds.push(p*BEDS+k);if(save.best[id(w.levels.at(-1))])kinds.push(p*BEDS+RARE)});
  return{water,coins,kinds}}
const total=()=>Object.values(save.best).reduce((n,b)=>n+b.stars,0);
const seedAt=k=>(part(k)?SETS[part(k)].name+' ':'')+'level '+(1+(rare(k)?SETS[part(k)].levels.length-1:seedLevel[k%BEDS-(part(k)?0:save.bonus?.seeds||0)]));
function upgrade(){if(save.rules==2)return;save.rules=2;const old={water:0,coins:0,seeds:0},now=earned();LEVELS.slice(0,50).forEach((l,i)=>{const b=save.best[id(l)],g=('SWCSWWSCWX'+'WSWCWSWCWX'.repeat(4))[i];if(!b)return;old.water+=g=='W'?3:g=='X'?4:0;old.coins+=(g=='C'?20:g=='X'?30:0)+(b.stars==3?5:0);old.seeds+=g=='S'});
  save.bonus={water:Math.max(0,old.water-now.water),coins:Math.max(0,old.coins-now.coins),seeds:Math.max(0,old.seeds-now.kinds.length)}}
// what came in or went out in other ways: daily gifts, the shop, water for wilted plants
const purse=()=>save.purse??={water:0,coins:0};
// a plant left without water for four days wilts. It never dies: one drop brings it back.
const DAY=864e5,WILT=4,wilted=b=>!!b&&Date.now()-b[2]>WILT*DAY,wilting=()=>beds().some(wilted);
const beds=()=>{if(!Array.isArray(save.beds))save.beds=[];while(save.beds.length<PLANTS.length)save.beds.push(null);return save.beds};   // each bed: [plant, water it has had, when it last drank]
const water=()=>earned().water-beds().reduce((n,b)=>n+(b?b[1]:0),0)+purse().water,coins=()=>earned().coins+purse().coins,waiting=()=>earned().kinds.filter(k=>!beds().some(b=>b&&b[0]==k)),grown=b=>{const [a,z]=need(b[0]);return b[1]<a?0:b[1]<z?1:2},thirsty=()=>beds().some(b=>b&&grown(b)<2);
const picture=b=>['sprout','bud'+(b[0]+1),'plant'+(b[0]+1)][grown(b)],drops=n=>`${n} more drop${n>1?'s':''}`,left=b=>need(b[0])[1]-b[1];
$('beds').innerHTML=[...Array(BEDS).keys()].map(i=>`<button class="bed" data-i="${i}" style="--x:${158+i%3*278};--y:${196+(i/3|0)*272}"></button>`).join('');
function gsay(t){clearTimeout(gsay.t);const n=beds().slice(plot*BEDS,plot*BEDS+BEDS).filter(Boolean).length;write('gtally',t||`${n} of ${BEDS} plants  •  ${coins()} coins`);if(t)gsay.t=setTimeout(gsay,3200)}
const plotOf=i=>$('beds').children[i%BEDS],gold=i=>i%BEDS==GOLD;
function bed(i){if(part(i)!=plot)return;const b=beds()[i],e=plotOf(i),w=waiting(),can=!b&&w.some(k=>rare(k)==gold(i));let h='';
  if(b){const s=grown(b),[a,z]=need(b[0]),from=s?a:0,to=s?z:a;h=`<img class="s${s}${wilted(b)?' wilt':''}" alt="" src="${art(picture(b))}" style="animation-delay:${-i*1.7}s">`+(s<2?`<span class="pips">${[...Array(to-from)].map((_,k)=>`<i class="${k<b[1]-from?'on':''}"></i>`).join('')}</span>`:'')}
  if(e.was!==h){e.was=h;e.innerHTML=h}e.classList.toggle('can',can);e.setAttribute('aria-label',b?`${PLANTS[b[0]]}, ${wilted(b)?'wilted, needs water':left(b)?drops(left(b))+' to bloom':'in full bloom'}`:gold(i)?'Gold bed, empty':'Empty bed')}
function garden(){if(plot&&!opened(SETS[plot]))plot=0;if(!ready(SETS[plot]))return bring(SETS[plot]).then(garden,()=>{plot=0;garden()});for(let i=0;i<BEDS;i++)bed(plot*BEDS+i);adorn();weather();gsay();badge();
  $('swap').hidden=!opened(SETS[1]);$('swap').classList.toggle('low',beds().some((b,i)=>part(i)!=plot&&wilted(b)));$('leave').dataset.to=plot;write('gname',SETS[plot].garden);$('gname').classList.toggle('long',SETS[plot].garden.length>14);$('garden').className='world'+(plot?' g'+(plot+1):'')}
$('swap').onclick=()=>{do plot=(plot+1)%SETS.length;while(!opened(SETS[plot]));garden();if(!calm.matches)$('beds').animate([{opacity:0,transform:`translateX(${plot?30:-30}%)`},{opacity:1,transform:'none'}],{duration:320,easing:'ease-out'})};
function plant(i,k){Sound.fx('plant');beds()[i]=[k,0,Date.now()];keep();garden();gsay('Planted! Tap it to water it');const e=plotOf(i);if(calm.matches)return;sparks(e,12,120);
  e.querySelector('img').animate([{transform:'scale(.1)'},{transform:'scale(1.25)',offset:.6},{transform:'none'}],{duration:560,easing:'ease-out'})}
function pour(i){const b=beds()[i],s=grown(b),e=plotOf(i),dry=wilted(b);if(dry)purse().water--;else b[1]++;b[2]=Date.now();keep();badge();Sound.fx('pour');
  const show=()=>{bed(i);const now=grown(b);if(now>s||dry)Sound.fx(now>s&&now==2?'bloom':'grow');if(dry)gsay(`${PLANTS[b[0]]} perks up again!`);else if(!thirsty()||!water()||now>s)gsay(now==2&&s<2?`${PLANTS[b[0]]} is in full bloom!`:now>s?`${PLANTS[b[0]]} is growing!`:!water()?'Out of water. Win it or visit the shop':'');
    const im=e.querySelector('img');if(calm.matches||!im)return;if(now>s){sparks(e,now==2?30:16,now==2?230:150);im.animate([{transform:'scale(.45,.3)'},{transform:'scale(1.12,1.22)',offset:.55},{transform:'scale(.97,.95)',offset:.78},{transform:'none'}],{duration:760,easing:'ease-out'})}
    else im.animate([{transform:'none'},{transform:'scale(1.07,.9)'},{transform:'scale(.97,1.08)'},{transform:'none'}],{duration:380})};
  if(calm.matches)return show();
  for(let k=0;k<5;k++){const d=document.createElement('u');d.className='drip';d.style.left=30+k*10+'%';e.append(d);d.animate([{transform:'translateY(-520%) scale(.7)',opacity:0},{opacity:1,offset:.25},{transform:'translateY(60%)',opacity:1,offset:.85,easing:'ease-out'},{transform:'translateY(90%) scale(1.9,.2)',opacity:0}],{duration:430,delay:[60,0,110,30,90][k],fill:'both',easing:'ease-in'}).onfinish=()=>d.remove()}
  setTimeout(show,470)}
function tend(i){const b=beds()[i],e=plotOf(i),ok=waiting().filter(k=>rare(k)==gold(i)).sort((a,b)=>(part(b)==plot)-(part(a)==plot));   // this garden's own seeds come first; 12 fit
  if(b){if(grown(b)==2&&!wilted(b)){const d=Math.max(1,Math.ceil(WILT-(Date.now()-b[2])/DAY));gsay(`${PLANTS[b[0]]}: thirsty in ${d} day${d>1?'s':''}`);if(!calm.matches)e.querySelector('img').animate([{transform:'none'},{transform:'rotate(-7deg)'},{transform:'rotate(6deg)'},{transform:'rotate(-3deg)'},{transform:'none'}],700);return}
    return water()>0?pour(i):gsay('Out of water. Win it or visit the shop')}
  if(ok.length==1)return plant(i,ok[0]);
  const away=ok.slice(0,12).map(k=>SETS[part(k)]).filter(w=>!ready(w));if(away.length)return Promise.all(away.map(bring)).then(()=>tend(i),()=>gsay('No connection. Try again'));
  if(ok.length){acts=[];show('Plant a seed','<p>Tap the one you want here</p>'+ledges(ok,k=>`<button data-a="${acts.push(()=>{close();plant(i,k)})-1}" aria-label="${PLANTS[k]}"><img alt="" src="art/plant${k+1}.webp"></button>`)+btn('Not now',close));return}
  if(gold(i))return gsay(`For the rare seed from ${seedAt(plot*BEDS+RARE)}`);
  const w=SETS[plot],k=earned().kinds.filter(k=>part(k)==plot&&!rare(k)).length<RARE?seedLevel.find(l=>!save.best[id(w.levels[l])]):undefined;gsay(k===undefined?'All your seeds are planted':`Your next seed is at ${plot?w.name+' ':''}level ${k+1}`)}
$('beds').addEventListener('click',e=>{const b=e.target.closest('.bed');if(b)tend(plot*BEDS+ +b.dataset.i)});
const ledges=(a,f)=>[0,4,8].map(n=>a.slice(n,n+4)).filter(r=>r.length).map(r=>`<div class="ledge plants">${r.map(f).join('')}</div>`).join('');
function tell(k){const b=beds().find(b=>b&&b[0]==k);return b?left(b)?`${PLANTS[k]}: ${drops(left(b))} to full bloom`:`${PLANTS[k]}: in full bloom`:waiting().includes(k)?`${PLANTS[k]}: tap ${rare(k)?'the gold':'an empty'} bed to plant it`:`${PLANTS[k]}: win its seed at ${seedAt(k)}`}
$('seeds').onclick=()=>{acts=[];const from=plot*BEDS,got=earned().kinds.filter(k=>part(k)==plot),w=waiting().filter(k=>part(k)==plot);show('My plants',`<p>${got.length} of ${BEDS} seeds found</p>`+ledges([...Array(BEDS).keys()].map(k=>from+k),k=>`<button data-s="${k}" class="${got.includes(k)?'':'none'}" aria-label="${tell(k)}"><img alt="" src="art/plant${k+1}.webp"></button>`)+`<p id="about">${tell(w[0]??from+Math.min(got.length,RARE))}</p>`+btn('My worms',wormBook)+btn('Back',close,1))};
$('panel').addEventListener('click',e=>{const b=e.target.closest('[data-s]');if(b)write('about',tell(+b.dataset.s))});
$('water').onclick=()=>gsay(!water()?'Out of water. Win it or visit the shop':wilting()?beds().some((b,i)=>part(i)==plot&&wilted(b))?'Tap a drooping plant to revive it':'A plant droops in another garden':thirsty()?'Tap a plant to water it':'Plant a seed first, then water it');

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
  $('edges').innerHTML=e?[...Array(BEDS).keys()].map(i=>i==GOLD?'':`<i style="--x:${158+i%3*278};--y:${196+(i/3|0)*272};background-image:url(art/${ITEMS[e].p}.webp)"></i>`).join(''):'';
  $('yard').innerHTML=out.filter(k=>ITEMS[k].at).map(k=>`<img class="orn" alt="${ITEMS[k].n}" src="art/${ITEMS[k].p}.webp" style="--x:${ITEMS[k].at[0]};--y:${ITEMS[k].at[1]}">`).join('')}
function store(sel='hint',told){acts=[];const w=week(),k=ofWeek(),prize=ITEMS[k],all=Object.keys(ITEMS).filter(j=>ITEMS[j].c||mine(j)),it=ITEMS[sel],have=mine(sel),out=!!save.out?.[sel],short=(it.c||0)-coins(),d=daysLeft();
  const buy=()=>{purse().coins-=it.c;if(sel=='hint')save.hints=(save.hints||0)+1;else if(sel=='water')purse().water+=5;else own(sel);keep();garden();Sound.fx('prize');store(sel,sel=='hint'?`You have ${save.hints} extra hint${save.hints>1?'s':''}`:sel=='water'?`You have ${water()} drops`:'It is in your garden now!')};
  show('Shop',`<p>You have ${coins()} coins</p><div class="gain week"><img alt="" src="art/${prize.p}.webp"><p>${prize.n}, this week only<br>${w.won?'Won! It is yours to keep':`Win ${GOAL} new stars. So far: ${w.n}`}<br>${d} day${d>1?'s':''} left</p></div>`
    +ledges(all,j=>`<button data-a="${acts.push(()=>store(j))-1}" class="${j==sel?'sel':''}" aria-label="${ITEMS[j].n}${mine(j)?', yours':`, ${ITEMS[j].c} coins`}"><img class="${ITEMS[j].p.slice(0,4)}" alt="" src="art/${ITEMS[j].p}.webp">${mine(j)?'':`<span class="tag t">${ITEMS[j].c}</span>`}</button>`)
    +`<p id="about">${told||`${it.n}<br>${it.d||(have?out?'In your garden':'Put away':it.at?'Stands between the beds':'Goes round every bed')}`}</p>`
    +(have?btn(out?'Put away':'Put out',()=>{lay(sel,!out);keep();garden();store(sel)}):btn(short>0?`${short} more coins needed`:`Buy for ${it.c} coins`,short>0?()=>Sound.fx('knock'):buy,short<=0))+btn('Back',close,have||short>0))}
for(const b of ['store','store2'])$(b).onclick=()=>store();

/* ---------- the sky: seasons and night, opened by the stars won in all worlds together ---------- */
const SKIES={day:{n:'Day',s:0,d:1},night:{n:'Night',s:15,d:1},auto:{n:'Real time',s:15,d:1,t:'Dark from 7 in the evening to 6 in the morning'},summer:{n:'Summer',s:0},autumn:{n:'Autumn',s:40},winter:{n:'Winter',s:80},spring:{n:'Spring',s:130}};
const sky=()=>({s:'summer',d:'day',...save.sky}),dark=()=>{const h=new Date().getHours(),d=sky().d;return d=='night'||d=='auto'&&(h<6||h>=19)};
function weather(){const {s}=sky(),n=dark(),lamp=!!save.out?.lantern,own=s=='summer'&&plot>2?'-w'+(plot+1):s=='summer'?'':'-'+s,sig=[s,n,lamp,own].join();$('sky').classList.toggle('low',(save.skies||0)<open_());if(weather.was===sig)return;weather.was=sig;
  $('ground').src=art('garden'+own);$('sky').style.backgroundImage=`url(art/sky-${n?'night':s=='summer'?'day':s}.webp)`;
  const many=(k,f)=>[...Array(k)].map((_,i)=>f(i)).join(''),r=(a,b)=>rnd(a,b).toFixed(1);
  $('air').className='a'+(n?' dark':'');$('air').innerHTML=(n&&lamp?'<i class="lamp"></i>':'')+(n&&s!='winter'?many(11,()=>`<i class="fly" style="left:${r(4,92)}%;top:${r(5,92)}%;--t:${r(5,9)}s;--s:${r(-90,90)};--d:-${r(0,9)}s"></i>`):'')
    +(s=='summer'?'':many(s=='winter'?30:13,i=>`<i class="fall ${s=='winter'?'snow':s=='autumn'?'leaf'+(1+i%2):'petal'}" style="left:${r(-6,98)}%;--t:${r(8,15)}s;--s:${r(-120,120)};--d:-${r(0,15)}s;--z:${r(.5,1.1)}"></i>`))}
const open_=()=>Object.values(SKIES).filter(k=>k.s<=total()).length;
function skies(){acts=[];save.skies=open_();keep();const have=total(),now=sky(),next=Object.values(SKIES).filter(k=>k.s>have).sort((a,b)=>a.s-b.s)[0];
  const row=d=>`<div class="ledge plants">${Object.keys(SKIES).filter(k=>!!SKIES[k].d==d).map(k=>{const K=SKIES[k],ok=K.s<=have;return`<button data-a="${acts.push(()=>{if(!ok){Sound.fx('knock');return write('about',`${K.n} opens at ${K.s} stars. You have ${have}`)}save.sky={...sky(),[d?'d':'s']:k};keep();weather();skies();write('about',K.t||`It is ${K.n.toLowerCase()} in your garden`)})-1}" class="${ok?'':'none'}${now.s==k||now.d==k?' sel':''}" aria-label="${K.n}${ok?'':`, opens at ${K.s} stars`}"><img class="sky" alt="" src="art/sky-${k}.webp">${ok?'':`<span class="tag t">${K.s}</span>`}</button>`}).join('')}</div>`;
  show('Sky',`<p>You have ${have} stars</p>`+row(true)+row(false)+`<p id="about">${next?`${next.n} opens at ${next.s} stars`:'Choose the time and the season'}</p>`+btn('Back',close,1))}
$('sky').onclick=skies;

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
const WORLDS=SETS.map(w=>w.name);
let page=0;   // -1 garden, 0 Potion Works, 1 Tiny Railway ...
const pages=$('worlds'),turn=i=>pages.scrollTo({left:(i+1)*pages.clientWidth,   // the garden is page -1, left of Potion Works
  behavior:calm.matches?'auto':'smooth'});
pages.insertAdjacentHTML('beforeend',WORLDS.map((w,i)=>i?`<div class="world themed" id="world${i+1}"><div class="sheet">
 <div class="a pic" style="--x:60;--y:32;--w:920;--h:290;background-image:var(--sign)"></div>
 <h2 class="a t serif" style="--x:117;--y:97;--w:786;--h:76;font-size:calc(66*var(--u));line-height:calc(76*var(--u))">${w}</h2>
 <div class="a t" style="--x:117;--y:171;--w:786;--h:38;font-size:calc(30*var(--u))" id="sub${i+1}">World ${i+1}  •  Locked</div>
 <img class="a look" alt="" loading="lazy" src="art/world${i+1}.webp" style="--x:64;--y:316;--w:872;--h:1154"><div class="a dim" style="--x:64;--y:316;--w:872;--h:1154"></div>
 <div class="a pic" style="--x:0;--y:250;--w:1110;--h:1360;pointer-events:none;background-image:var(--frame)"></div>
 <div class="a t need" id="need${i+1}" style="--x:120;--y:${i<SETS.length?384:424};--w:760;--h:130;${i<SETS.length?'':'font-size:calc(40*var(--u))'}">Finish ${WORLDS[i-1]} to open</div>${i<SETS.length?`<div class="a t" id="toopen${i+1}" style="--x:120;--y:524;--w:760;--h:50;font-size:calc(36*var(--u))"></div>`:''}
 <button class="a pic lock" aria-label="${w} is locked"></button>${i<SETS.length?'<button class="wide t back peek" style="top:calc(1266*var(--u))">Try it early (for testing)</button>':''}
 <button class="a pic turn prev" data-to="${i-1}" aria-label="Previous world"></button><button class="wide t back" data-to="0">Back to ${WORLDS[0]}</button>${i<WORLDS.length-1?`<button class="a pic turn next" data-to="${i+1}" aria-label="Next world"></button>`:''}
</div></div>`:'').join(''));
// the shared pieces in the materials of worlds 4 to 10
const looks=({w:k,back,ledge:l})=>document.head.append(Object.assign(document.createElement('style'),{textContent:arts(`body.w${k}{background:${back} url(art/back${k}.webp) center/cover}.w${k} #panel{border-image-source:url(art/panel-${k}.webp)}.w${k} #panel .wide:not(.go){background-image:url(art/wide-wood-${k}.webp)}
.w${k} .ledge{background-image:linear-gradient(${l[0]},${l[1]} 18%,${l[2]} 70%,${l[3]})}#strip${k}{background-image:url(art/slate-${k}.webp)}#nodes${k} .node{background-image:url(art/node-lock-${k}.webp)}#nodes${k} .done{background-image:url(art/node-done-${k}.webp)}#nodes${k} .now{background-image:url(art/node-now-${k}.webp)}
${[['water','water'],['seeds','seeds'],['store2','shop'],['leave','levels']].map(([e,n])=>`.g${k} #${e}{background-image:url(art/btn-${n}-${k}.webp)!important}`).join('')}.g${k}{background:url(art/back${k}.webp) center/100% 100%}.g${k} .gsign{background-image:url(art/sign${k}.webp)}.g${k} .gframe{background-image:url(art/frame${k}.webp)}`)}));
// each world has its own frame, sign, buttons and sky; they are only fetched when that world is close
function dress(){for(let i=Math.max(1,page-1);i<=Math.min(WORLDS.length-1,page+2);i++){const w=$('world'+(i+1));if(w.dataset.on)continue;w.dataset.on=1;for(const k of ['sign','frame','back','lock','prev','next','wide'])w.style.setProperty('--'+k,`url(art/${k}${i+1}.webp)`)}}
pages.addEventListener('scroll',()=>{const was=page;page=Math.round(pages.scrollLeft/pages.clientWidth)-1;dress();if(was!=page){closeBy();watch(true);const m=here();if(m){W=m.w;skin();m.dirty=true}}pages.classList.toggle('grow',page<0)},{passive:true});
pages.addEventListener('click',e=>{const b=e.target.closest('[data-to],.lock');if(!b)return;if(b.dataset.to)return turn(+b.dataset.to);Sound.fx('knock');b.classList.remove('no');void b.offsetWidth;b.classList.add('no')});
// a world opens when every level of the one before it is finished (or, while testing, with the "Try it early" button)
const complete=w=>w.levels.every(l=>save.best[id(l)]),opened=w=>w.w==1||!!save.peek||complete(SETS[w.w-2]);
function gates(){
  mapOf(SETS[0]);
  closeBy();for(const w of SETS.slice(1)){if(opened(w))continue;const L=SETS[w.w-2],n=L.levels.filter(l=>save.best[id(l)]).length;write('need'+w.w,`Finish all ${L.levels.length} levels of ${L.name} to open`);write('toopen'+w.w,`${n} of ${L.levels.length} finished`)}}
// Only the map on screen and its neighbours exist, so ten worlds cost a phone no more than three.
// a world's pictures have come: show its map, and dress the screen in them if it is in view
function arrive(){closeBy();const m=here();if(home&&m){W=m.w;skin();m.dirty=true}}
function closeBy(){for(const w of SETS.slice(1)){if(!opened(w))continue;if(Math.abs(w.w-1-page)<2){if(ready(w))layMap(w);else bring(w).then(arrive,()=>setTimeout(closeBy,4000))}else if(maps[w.w]){delete maps[w.w];$('world'+w.w).innerHTML=''}}}
document.querySelectorAll('.peek').forEach(e=>e.onclick=()=>{const w=+e.closest('.world').id.slice(5);save.peek=1;keep();page=w-1;gates();garden();bring(SETS[w-1]).then(arrive,()=>{});Sound.fx('node')});
// the same screen in another world's materials: the pictures drawn for world 2 are called name-2, and so on
function skin(){if(skin.was===W.w)return;skin.was=W.w;document.body.className='w'+W.w;write('title',W.name);
  $('stage').querySelectorAll('[data-skin],[style*="art/btn-"],[style*="art/plaque-"]').forEach(e=>{const n=e.dataset.skin??=e.style.backgroundImage.match(/art\/([a-z]+-[a-z]+)/)[1];e.style.backgroundImage=`url("${W.w<2&&n.startsWith('btn')?`art/${n}-1.webp`:pic2(n)}")`});
  if(W.w>1&&!(skin.got??={})[W.w]){skin.got[W.w]=1;const t='-'+W.w;for(const n of [...{2:['bridge'],3:['prism-3','socket-3',...[2,4,5,6,7].map(k=>`dot${k}-mix-3`)],6:[1,2].flatMap(k=>[`lamp${k}-on-6`,`gate${k}-open-6`]),7:['stop-on-7'],10:[0,1,2,3].map(k=>`wheel-bend${k}-10`).concat('wheel-straight0-10','wheel-straight1-10')}[W.w]||[],...[0,1,2,3,4,5,6,7].map(k=>`dot${k}`+t),'panel'+t,'board6'+t])new Image().src=art(n)}}
function layMap(w){const k=w.w,e=$('world'+k);if($('road'+k))return;
  e.innerHTML=arts(`<div class="sheet"><div class="a pic" style="--x:60;--y:32;--w:920;--h:290;background-image:var(--sign)"></div>
 <h2 class="a t serif" style="--x:117;--y:97;--w:786;--h:76;font-size:calc(${w.name.length>13?56:66}*var(--u));line-height:calc(76*var(--u))">${w.name}</h2><div class="a t" id="tally${k}" role="status" style="--x:117;--y:171;--w:786;--h:38;font-size:calc(30*var(--u))"></div>
 <button class="a pic sound" aria-label="Sound" style="--x:784;--y:92;--w:120;--h:120"></button>
 <div class="a" id="road${k}" style="--x:64;--y:316;--w:872;--h:1154"><div id="strip${k}"><div id="track${k}"><div id="nodes${k}"></div></div></div></div>
 <div class="a pic" style="--x:0;--y:250;--w:1110;--h:1360;pointer-events:none;background-image:var(--frame)"></div>
 <button class="a pic turn prev" data-to="${k-2}" aria-label="Previous world"></button>${[['shelf'+k,w.shelf,136,'btn-'+w.btn,'fresh'+k],['sprout'+k,'Garden',292,'btn-garden','sow'+k]].map(([id,n,x,a,b])=>`<button class="a pic" id="${id}" aria-label="${n}" style="--x:${x};--y:1524;--w:243;--h:252;background-image:url(art/${a}-${k}.webp)"><span class="a pic t" id="${b}" hidden style="--x:130;--y:46;--w:76;--h:81;background-image:url(art/badge.webp);font-size:calc(31*var(--u));line-height:calc(68*var(--u));padding-right:calc(7*var(--u))">0</span></button>`).join('')}<button class="a pic" id="go${k}" style="--x:468;--y:1546;--w:330;--h:194;background-image:url(art/btn-play.webp)"></button>${k<SETS.length?`<button class="a pic turn next" data-to="${k}" aria-label="Next world"></button>`:''}</div>`);
  $('sprout'+k).onclick=()=>{plot=k-1;garden();turn(-1)};mapOf(w);speaker();badge()}
pages.addEventListener('click',e=>{if(e.target.closest('.sound'))sound(close)});

/* ---------- main page: the level map ---------- */
// A tube winds up a 3-wide slate with a level on every second square. It fills up as levels are finished.
const maps={},mapOf=w=>maps[w.w]??=makeMap(w),here=()=>page>=0&&maps[page+1]||null;   // the map on screen, if there is one
// Phones allow only a few drawing surfaces, so all worlds but the first share three. Neighbours never get the same one.
const surfaces=[];
function surface(w,EDGE,BAND){if(w.w==1)return new GlassRoad($('roadliquid'),$('roadshadow'),EDGE,872,BAND);
  const s=surfaces[w.w%3]??=(()=>{const c=['shadow','liquid'].map(()=>document.createElement('canvas'));return new Liquid(c[1],c[0],EDGE,872,BAND)})();$('track'+w.w).prepend(s.sc,s.c);return s}
function makeMap(w){
  const q=n=>$(n+sx(w)),L=w.levels,spots=L.length,stops=2*(spots-1),rows=(stops/3|0)+1,trail=[...Array(stops+1)].map((_,k)=>{const r=k/3|0,c=k%3;return(rows-1-r)*3+(r%2?2-c:c)});
  // Only the stretch in the window (1154 tall) and a margin is drawn, so a long map costs no more than a short one.
  const EDGE=31,tall=rows*270+2*EDGE,BAND=Math.min(tall,1154+2*330),map=surface(w,EDGE,BAND),FLOW='flow'+sx(w),TRAIL=Liquid.curve(trail,3,810),made=[];
  const doneCount=()=>{let i=0;while(i<spots&&save.best[id(L[i])])i++;return i},goal=()=>Math.min(stops,2*doneCount()),ready=i=>i===0||!!save.best[id(L[i-1])]||!!save.best[id(L[i])];
  let bandTop=-1,reach=-1,drawn=0,timer=0;   // reach: the medallion the potion has got to
  const m={w,flow:Math.min(save[FLOW]||0,goal()),dirty:true,goal,again(){reach=-1},size(){map.size(q('road').offsetWidth);m.dirty=true},
    tally(t){clearTimeout(timer);const n=L.reduce((a,l)=>a+(save.best[id(l)]?.stars||0),0);write('tally'+sx(w),t||`World ${w.w}  •  ${n} of ${spots*3} stars`);if(t)timer=setTimeout(m.tally,2400)},
    nodes(){ // medallions light up when the potion gets to them
      const got=Math.floor(m.flow/2+.02);if(got===reach)return;const first=reach<0;reach=got;
      const box=q('nodes');for(let i=0;i<spots;i++){const c=trail[i*2],b=save.best[id(L[i])],k=b&&(i<=got||i>doneCount())?'done':i<=got?'now':'lock';
        const html=arts(`<button class="node t ${k}" data-i="${i}" style="--x:${EDGE+(c%3+.5)*270};--y:${EDGE+((c/3|0)+.5)*270}" aria-label="Level ${L[i].level}${k=='lock'?', locked':b?`, ${b.stars} of 3 stars`:''}"><b class="serif">${L[i].level}</b>${stars(b?b.stars:0)}${i%5==4?`<img class="hang ${w.art}${bottle(i/5|0,w)?'':' none'}" alt="" src="art/${w.art}${(i+1)/5}.webp">`:''}${b||!gift(i)?'':`<img class="gift" alt="" src="art/gift-${GIFT[gift(i)]}.webp">`}</button>`);
        if(made[i]===html)continue;made[i]=html;const t=document.createElement('template');t.innerHTML=html;box.children[i]?box.children[i].replaceWith(t.content):box.append(t.content)}
      const e=box.children[got];if(!first&&e)Sound.fx('node');if(!first&&e&&!calm.matches){e.animate([{transform:'scale(.7)'},{transform:'scale(1.25)'},{transform:'none'}],{duration:480,easing:'ease-out'});sparks(e,16,190)}},
    // keep the end of the potion in the middle of the window
    look(){const a=trail[Math.floor(m.flow)],b=trail[Math.min(stops,Math.ceil(m.flow))],y=c=>(c/3|0)*270+135,f=m.flow%1;q('road').scrollTop=(24+EDGE+y(a)+(y(b)-y(a))*f)*unit()-q('road').clientHeight/2},
    suggest(){const d=doneCount();if(d<spots)return d;let k=0;L.forEach((l,i)=>{if(save.best[id(l)].stars<save.best[id(L[k])].stars)k=i});return k},
    road(now,dt){
      const to=goal(),moving=m.flow<to;if(moving){m.flow=Math.min(to,m.flow+dt/520*Math.max(1,(to-m.flow)/1.6));m.nodes();m.look();Sound.fx('stream',0,0,.11);if(m.flow>=to){save[FLOW]=m.flow;keep()}}
      const at=Math.round(Math.max(0,Math.min(tall-BAND,q('road').scrollTop/unit()-24+577-BAND/2)));
      if(bandTop<0||Math.abs(at-bandTop)>110||at!=bandTop&&(at==0||at==tall-BAND)){map.top=bandTop=at;m.dirty=true;for(const c of [map.c,map.sc])c.style.top=`calc(${at}*var(--u))`}
      if(!moving&&!m.dirty&&(calm.matches||w.still||now-drawn<32))return;
      const all=TRAIL.map(p=>[p[0],p[1]-bandTop,p[2]]),T=[w.road?{color:w.road[0],dim:1,pts:all}:{color:'#8fb3b5',glass:1,pts:all}];if(m.flow>.02)T.push({color:w.road?w.road[1]:4,pts:Liquid.cut(all,m.flow)});
      map.draw(T,36,calm.matches?0:now/1000,m.dirty);drawn=now;m.dirty=false}};
  look(map,w,45);map.onready=()=>m.size();q('track').style.height=`calc(${tall}*var(--u))`;for(const c of [map.c,map.sc])c.style.height=`calc(${BAND}*var(--u))`;
  q('go').onclick=()=>enter(m.suggest(),w);q('shelf').onclick=()=>shelf(w);m.size();
  q('nodes').addEventListener('click',e=>{const b=e.target.closest('.node');if(!b)return;const i=+b.dataset.i;if(ready(i))return enter(i,w);
    b.classList.remove('no');void b.offsetWidth;b.classList.add('no');Sound.fx('knock');m.tally(`Finish level ${L[i-1].level} first`)});
  m.nodes();m.tally();m.look();return m}
function goHome(){
  close();home=true;$('home').className='';$('stage').inert=true;page=W.w-1;gates();pages.scrollLeft=(page+1)*pages.clientWidth;garden();dress();save.w=W.w;const m=mapOf(W);m.again();m.dirty=true;
  if(calm.matches||m.flow>m.goal())m.flow=m.goal();m.nodes();m.tally();m.look();
  const L=W.levels[m.suggest()];$('go'+sx()).setAttribute('aria-label',(save.best[id(L)]?'Replay':'Play')+' level '+L.level);
}
function enter(i,w){
  start(i,w);home=false;$('home').className='gone';$('stage').inert=false;close();prev=performance.now();G.dirty=true;
  const intro=W.w>1?W.rule:G.L.valves.length?'valve':'draw';if(!save.seen[intro])rules(intro);
}

/* ---------- picture loop ---------- */
let prev=performance.now(),drawn=0;
function aim(j){ // squares the tube should run through, and how far along them (in squares)
  const s=stroke&&stroke.j===j?stroke:null,p=s&&(s.live||!G.paths[j].length)?s.path:G.paths[j];
  if(!p.length)return{cells:null,T:0};
  if(!s||(!s.live&&p!==s.path)||(p.length>1&&ends(j,p[p.length-1]))||s.off)return{cells:p,T:p.length-1};
  const h=p[p.length-1],dx=s.x-h%G.n-.5,dy=s.y-(h/G.n|0)-.5;
  for(const [d,m] of (Math.abs(dx)>Math.abs(dy)?[[Math.sign(dx),dx],[Math.sign(dy)*G.n,dy]]:[[Math.sign(dy)*G.n,dy],[Math.sign(dx),dx]])){
    const b=h+d,q=Math.min(Math.abs(m),.57);if(!d||b<0||b>=G.n**2||!nextTo(h,b))continue;
    if(b===p[p.length-2])return{cells:p,T:p.length-1-q};
    if(!p.includes(b)&&stop(j,h,b,p[p.length-2],p)===null)return{cells:[...p,b],T:p.length-1+q};
    if(q>.2)break}
  return{cells:p,T:p.length-1};
}
// a hint: one colour's way across the board, faint, for a moment
const GLIMPSE=2600,glimpse=now=>{const h=G.ghost;if(!h)return[];const t=now-h.at,l=G.L.lines[h.j];return t<=0?[]:strands(l.path,l.path.length).map(pts=>({color:l.color,over:l.path.filter((c,k)=>G.bridge[c]&&k&&Math.abs(c-l.path[k-1])==1),ghost:.5*Math.max(0,Math.min(1,t/300,(GLIMPSE-t)/700)),pts}))};
function frame(now){
  requestAnimationFrame(frame);
  const dt=Math.min(100,now-prev);prev=now;Sound.scene(!home,open=='Paused');
  if(home){here()?.road(now,dt);const next=[page+2,page].map(k=>maps[k]).find(m=>m?.dirty);if(next&&page>=0)next.road(now,0);return}
  if(!open&&!G.won&&!document.hidden)G.ms+=dt;
  if(!open&&!G.won&&!stroke){const left=LIMIT[G.n]*1e3-G.ms;
    if(left<0&&!G.late){G.late=true;G.hinting='time';hud();G.hinting=false}
    else if(left>0&&left<3e4&&!G.soon){G.soon=true;say('30 seconds left to keep your star')}
    $('time').classList.toggle('low',left>0&&left<3e4)}
  const t=W.w>1?clock(G.ms):clock(G.ms).replace(/^0/,'');$('time').classList.toggle('long',t.length>4);if($('time').textContent!==t)$('time').textContent=t;
  if(G.ghost&&now-G.ghost.at>GLIMPSE){G.ghost=null;G.dirty=true}
  let busy=G.dirty||!!stroke||!!G.pulse;
  const ease=1-Math.exp(-dt/(stroke?26:55));
  G.show.forEach((d,j)=>{const a=aim(j),to=a.cells||d.cells;
    if(d.cells!==to){let m=0;while(m<d.cells.length&&m<to.length&&d.cells[m]===to[m])m++;
      if(m<Math.min(d.cells.length,to.length)){d.T=Math.min(d.T,Math.max(0,m-1));d.cells=to}
      else if(to.length>=d.cells.length||d.T<=to.length-1)d.cells=to}
    const g=a.T-d.T;if(Math.abs(g)>.004){d.T+=g*ease;busy=true}else d.T=a.T;
    if(!a.cells&&d.T<.03){d.cells=[];d.T=0}});
  if(!busy&&!(G.ghost&&!open)&&(open||calm.matches||W.still||now-drawn<32))return;
  if(G.pulse&&now-G.pulse>1300)G.pulse=null;
  if(W.w<2){const h=G.ghost,t=h?now-h.at:0;glass.draw(G.n,G.hue,G.show.map((d,j)=>({color:G.L.lines[j].color,cells:d.cells,T:d.T})),t>0?[{color:G.L.lines[h.j].color,cells:G.L.lines[h.j].path,ghost:.5*Math.max(0,Math.min(1,t/300,(GLIMPSE-t)/700))}]:[],G.pulse?((now-G.pulse)*1.6-120)/G.C:undefined,calm.matches?0:now/1000,busy);drawn=now;G.dirty=false;return}
  const over=cells=>cells.filter((c,k)=>G.bridge[c]&&k&&Math.abs(c-cells[k-1])==1),z=G.C/168;   // the bridges this line goes over
  document.querySelectorAll('.eave').forEach(e=>{const c=+e.dataset.c,off=!G.show.some(d=>{const k=d.cells.indexOf(c);return k>0&&d.T>k-.6&&Math.abs(c-d.cells[k-1])==G.n});if(e.hidden!=off)e.hidden=off});
  liquid.draw(G.show.flatMap((d,j)=>d.T>.02?strands(d.cells,d.T).map(pts=>({color:G.L.lines[j].color,over:over(d.cells),pts,pulse:G.pulse?(now-G.pulse)*1.6-120:undefined})):[]).concat(glimpse(now)),TUBE*G.C,calm.matches?0:now/1000,busy,Object.keys(G.bridge).map(c=>({c:+c,x:(c%G.n+.5)*G.C-62*z,y:((c/G.n|0)+.5)*G.C-71*z,w:124*z,h:142*z})));
  drawn=now;G.dirty=false;
}
const fit=()=>{liquid.size($('play').offsetWidth);glass.size($('play').offsetWidth);for(const k in maps)maps[k].size();if(home)here()?.look();if(fit.w!=pages.clientWidth){fit.w=pages.clientWidth;pages.scrollLeft=(page+1)*fit.w}G.dirty=true};
liquid.onready=fit;new ResizeObserver(fit).observe(play);
addEventListener('pagehide',keep);document.addEventListener('visibilitychange',()=>{prev=performance.now();if(document.hidden)keep();else{garden();greet()}});
window.claude?.hot?.snapshot?.(state);
function boot(d){
  if(d&&d.best)save={...save,...d};
  const at=SETS[(save.w||1)-1];if(!ready(at)&&opened(at))return bring(at).then(()=>boot(d),()=>{save.w=1;boot({...save})});
  upgrade();Sound.set(save.sound);speaker();
  delete save.now;W=SETS[(save.w||1)-1];if(!opened(W))W=SETS[0];page=W.w-1;gates();start(mapOf(W).suggest());for(const k in maps)maps[k].flow=Math.min(save['flow'+sx(SETS[k-1])]||0,maps[k].goal());
  beds().forEach(b=>{if(b&&!b[2])b[2]=Date.now()});
  if(!save.day)save.day=Object.keys(save.best).length?{d:0,n:0}:{d:today(),n:0};   // a new player gets the first gift on the second day
  goHome();greet();requestAnimationFrame(frame);
}
window.claude?.hot?.ready?window.claude.hot.ready(boot):boot(window.claude?.hot?.data);
}
