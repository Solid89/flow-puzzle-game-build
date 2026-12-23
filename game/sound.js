// All the music and sound effects, made on the spot: no recordings. Everything is tuned to one key (D major pentatonic),
// so effects always sit well with the music. The music is composed as it plays, so there is no loop to get tired of.
{
const hz=m=>440*2**((m-69)/12),rnd=(a,b)=>a+Math.random()*(b-a),pick=a=>a[Math.random()*a.length|0],SCALE=[62,64,66,69,71,74,76,78,81,83,86,88,90,93];
// bass note, then the notes above it
const CH={D:[50,54,57,61,64],Bm:[47,54,57,61,62],G:[43,54,57,59,62],A:[45,52,57,59,62],Em:[52,55,59,62,66],Fm:[54,57,61,64,66]},SONG=[['D','Bm','G','A'],['D','Fm','G','Em'],['Bm','G','D','A'],['Em','G','D','D']];
const BAR=6.4,BASES=[45,50,55,60,65,70,75,80,85];
// one struck string of a felt-damped piano: overtones die away faster than the note itself
function string(ctx,m){
  const sr=32000,n=sr*4.6|0,b=ctx.createBuffer(1,n,sr),d=b.getChannelData(0),f=hz(m);
  for(let k=1;k<=9;k++){const fk=f*k*Math.sqrt(1+.0004*k*k);if(fk>7000)break;const w=2*Math.PI*fk/sr,c=2*Math.cos(w),a=k**-1.7*Math.exp(-k*f/2400),fast=Math.exp(-1/(sr*.5/(1+.5*k))),slow=Math.exp(-1/(sr*1.9*(220/f)**.35/(1+.4*k)));
    let y1=Math.sin(-w),y2=Math.sin(-2*w),e=a*.6,g=a*.4;for(let i=0;i<n;i++){const y=c*y1-y2;y2=y1;y1=y;d[i]+=y*(e+g);e*=fast;g*=slow}}
  let lp=0;for(let i=0;i<sr*.05;i++){lp+=(Math.random()*2-1-lp)*.09;d[i]+=lp*.35*Math.exp(-i/(sr*.012))}   // the felt touching the string
  const up=sr*.007,out=sr*.5;for(let i=0;i<up;i++)d[i]*=.5-.5*Math.cos(Math.PI*i/up);for(let i=0;i<out;i++)d[n-1-i]*=i/out;
  return b}
// one held note of the soft bed under the music, made once and then only played back: two slightly detuned mellow waves
function hold(ctx,m){const sr=16000,n=sr*(BAR+2.8)|0,b=ctx.createBuffer(1,n,sr),d=b.getChannelData(0),w=2*Math.PI*hz(m)/sr;
  for(const q of [.9977,1.0023])for(const [k,a] of [[1,1],[3,-.111*Math.min(1,900/(3*hz(m)))],[5,.02]]){const c=2*Math.cos(w*q*k);let y1=0,y2=-Math.sin(w*q*k)*a*.8;for(let i=0;i<n;i++){const y=c*y1-y2;y2=y1;y1=y;d[i]+=y}}
  const up=sr*2.6,down=sr*3.4;for(let i=0;i<n;i++)d[i]*=Math.min(1,i/up,(n-i)/down);return b}
function room(ctx){const sr=ctx.sampleRate,n=sr*2|0,b=ctx.createBuffer(2,n,sr);for(let c=0;c<2;c++){const d=b.getChannelData(c);let lp=0;for(let i=0;i<n;i++){const t=i/n;lp+=(Math.random()*2-1-lp)*(.42*(1-t)**2+.03);d[i]=lp*Math.exp(-5.2*t)*Math.min(1,i/(sr*.012))}}return b}
function Engine(ctx){
  const gain=(v,to)=>{const g=ctx.createGain();g.gain.value=v;if(to)g.connect(to);return g},filter=(type,f,to,q=.5)=>{const x=ctx.createBiquadFilter();x.type=type;x.frequency.value=f;x.Q.value=q;x.connect(to);return x};
  const limit=ctx.createDynamicsCompressor();limit.threshold.value=-14;limit.ratio.value=5;limit.attack.value=.004;limit.release.value=.25;limit.connect(ctx.destination);
  const music=gain(0,limit),fx=gain(0,limit),tone=filter('lowpass',3600,music),wet=ctx.createConvolver();wet.buffer=room(ctx);wet.connect(gain(.9,tone));
  const fxWet=ctx.createConvolver();fxWet.buffer=wet.buffer;fxWet.connect(gain(.5,fx));const hall=gain(.55,wet),fxHall=gain(.35,fxWet);
  const keys={},holds={},hiss=ctx.createBuffer(1,ctx.sampleRate,ctx.sampleRate);{const d=hiss.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=Math.random()*2-1}
  const place=(p,...to)=>{const s=ctx.createStereoPanner?ctx.createStereoPanner():gain(1);if(s.pan)s.pan.value=p;to.forEach(x=>s.connect(x));return s};
  function key(t,m,v,p=0,f){const base=BASES.reduce((a,b)=>Math.abs(b-m)<Math.abs(a-m)?b:a),s=ctx.createBufferSource();if(!keys[base])return;s.buffer=keys[base];s.playbackRate.value=2**((m-base)/12);s.connect(gain(v,place(p,...(f?[fx,fxHall]:[tone,hall]))));s.start(t)}
  // struck glass: a few overtones that are not in tune with each other, each fading at its own speed
  function glass(t,m,v,long=1,p=0,f=true){const f0=hz(m),to=place(p,...(f?[fx,fxHall]:[tone,hall]));[[1,1,1],[2.74,.22,.45],[5.3,.06,.2]].forEach(([r,a,l])=>{if(f0*r>8000)return;const o=ctx.createOscillator(),g=gain(0,to),T=.55*long*l;o.frequency.value=f0*r;o.connect(g);g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v*a,t+.004);g.gain.setTargetAtTime(0,t+.004,T/2.6);o.start(t);o.stop(t+T*3)})}
  // a bubble: a round tone that slides up as it closes
  function bubble(t,f,v,p=0,len=.07){const o=ctx.createOscillator(),g=gain(0,place(p,fx,fxHall));o.connect(g);o.frequency.setValueAtTime(f,t);o.frequency.exponentialRampToValueAtTime(f*1.75,t+len);g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+.006);g.gain.setTargetAtTime(0,t+.012,len/3);o.start(t);o.stop(t+len*4)}
  function thump(t,f,v,len=.1){const o=ctx.createOscillator(),g=gain(0,fx);o.connect(g);o.frequency.setValueAtTime(f,t);o.frequency.exponentialRampToValueAtTime(f*.55,t+len);g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+.004);g.gain.setTargetAtTime(0,t+.008,len/3);o.start(t);o.stop(t+len*4)}
  function air(t,f0,f1,v,len,q=1.2,rise=.004){const s=ctx.createBufferSource(),g=gain(0,fx),b=filter('bandpass',f0,g,q);s.buffer=hiss;b.frequency.setValueAtTime(f0,t);b.frequency.exponentialRampToValueAtTime(f1,t+len);g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+rise);g.gain.setTargetAtTime(0,t+rise,len/3);s.connect(b);s.start(t,rnd(0,.4));s.stop(t+rise+len*2)}
  const wood=(t,f,v)=>{thump(t,f,v,.05);air(t,f*4,f*3,v*.35,.03,2)};
  const FX={
    tap:t=>wood(t,230,.2),knock:t=>{wood(t,150,.24);wood(t+.09,135,.16)},
    flow:(t,n)=>bubble(t,rnd(300,330)*1.035**Math.min(n,18),.16,rnd(-.2,.2)),
    join:(t,c)=>{glass(t,SCALE[4+c],.13,1.1);bubble(t,260,.07)},
    undo:t=>{bubble(t,420,.13);bubble(t+.07,310,.13)},wash:t=>{air(t,900,260,.2,.3,.8,.05);for(let i=0;i<4;i++)bubble(t+i*.06,420-i*55,.09)},
    hint:t=>[74,78,81].forEach((m,i)=>glass(t+i*.09,m,.075,1.2,i*.3-.3)),
    crack:t=>{thump(t,120,.3,.12);air(t,1500,600,.2,.07,1);for(let i=0;i<5;i++)glass(t+.02+rnd(0,.24),rnd(86,95),.022,.3,rnd(-.6,.6))},
    win:t=>{for(let i=0;i<9;i++)bubble(t+i*.055,240*1.07**i,.05,rnd(-.4,.4));[50,62,66,69,74,78].forEach((m,i)=>key(t+.32+i*.1,m,.34-.02*i,i*.12-.3,1))},
    star:(t,n)=>{thump(t,150,.22,.09);glass(t,[74,78,81][n],.13,1.5,n*.35-.35);key(t,[62,66,69][n],.26,0,1)},
    fall:t=>{air(t,700,300,.13,.25,.8,.08);glass(t,64,.09,.6)},land:t=>{wood(t,140,.2);glass(t+.01,62,.045,.4)},
    prize:t=>[69,74,78,81,86].forEach((m,i)=>{glass(t+i*.085,m,.07,1.5,i*.2-.4);if(i%2==0)key(t+i*.085,m-12,.2,0,1)}),
    stream:t=>bubble(t,rnd(220,420),.09,rnd(-.4,.4),rnd(.05,.1)),node:t=>{glass(t,74,.09,1.4);glass(t+.1,81,.07,1.6);key(t,62,.24,0,1)},
    worm:t=>{bubble(t,250,.12);bubble(t+.09,340,.11);bubble(t+.17,300,.08)},
    plant:t=>{thump(t,95,.24,.07);air(t,420,240,.14,.08,.8);thump(t+.13,85,.16,.06);air(t+.13,380,220,.1,.07,.8)},
    pour:t=>{for(let i=0;i<8;i++)bubble(t+.18+i*.05+rnd(0,.03),rnd(480,900),.08,rnd(-.4,.4),.045)},
    grow:t=>[62,66,69,74].forEach((m,i)=>glass(t+i*.08,m,.065,1.1,i*.2-.3)),bloom:t=>{[62,69,74,78,81,86].forEach((m,i)=>{glass(t+i*.09,m,.065,1.7,i*.16-.4);key(t+i*.09,m,.2-.015*i,i*.12-.3,1)})}};
  let song=pick(SONG),bar=0,tune=[],last=null;
  // one bar: a soft bed of sound, a slow broken chord, and now and then a short tune that comes back slightly changed
  function compose(t,calm){
    const c=CH[song[bar]],bass=c[0],up=c.slice(1);
    up.forEach((m,i)=>{const s=ctx.createBufferSource();s.buffer=holds[m]??=hold(ctx,m);s.connect(gain(.017,place(i*.4-.6,pad)));s.start(t)});
    const slot=BAR/8,late=()=>rnd(0,.03);key(t+late(),bass,.42,-.15);
    [up[0],up[2],up[1],up[3],up[2]].forEach((m,i)=>{if(Math.random()<(calm?.5:.72))key(t+slot*(i+1)+late(),m,rnd(.17,.27),i*.12-.25)});
    if(bar%2==0&&(bar==0||Math.random()<.7)){if(bar==0){let k=4+(Math.random()*4|0);tune=[...Array(3+(Math.random()*2|0))].map((_,i)=>{k=Math.max(3,Math.min(10,k+pick([-2,-1,-1,1,1,2])));return[k,[2,3,5,6][i]]})}
      tune.forEach(([k,s],i)=>{const m=SCALE[bar&&i==tune.length-1?Math.max(3,k-1):k];if(!calm||i%2==0)key(t+slot*s+late(),m,rnd(.24,.34),.2)})}
    else if(!calm&&Math.random()<.5)glass(t+slot*pick([4,5,6]),pick([78,81,83,86]),.028,2.6,rnd(-.5,.5),false);
    if(++bar==4){bar=0;song=pick(SONG.filter(s=>s!==song))}
    return BAR+(bar==0?1.6:0)}
  const pad=filter('lowpass',620,tone);pad.connect(gain(.6,hall));
  return{ctx,music,fx,keys,compose,play:(n,t,a)=>FX[n](t,a),names:Object.keys(FX)}}
const LOUD={music:.42,fx:1};let e=null,ready=false,at=0,on={music:1,fx:1},quiet=false,soft=false,touched=false,seen={};
const level=()=>{if(!e)return;const t=e.ctx.currentTime;e.music.gain.setTargetAtTime(on.music?LOUD.music*(soft?.45:1):0,t,.5);e.fx.gain.setTargetAtTime(on.fx?LOUD.fx:0,t,.02)};
function wake(){ // phones only allow sound after a touch
  const A=window.AudioContext||window.webkitAudioContext;if(!A||!on.music&&!on.fx||document.hidden)return;
  if(!e){try{e=Engine(new A())}catch{return}level();const todo=[...BASES];(function next(){const m=todo.shift();if(m===undefined){ready=true;return}e.keys[m]=string(e.ctx,m);setTimeout(next,30)})()}
  if(e.ctx.state!='running')e.ctx.resume?.().catch(()=>{})}
setInterval(()=>{if(!e||!ready||!on.music||e.ctx.state!='running')return;const t=e.ctx.currentTime;if(at<t)at=t+.4;while(at<t+1.6)at+=e.compose(at,quiet)},400);
for(const t of ['pointerup','touchend','click','keydown'])addEventListener(t,()=>{touched=true;wake()},{capture:true,passive:true});
document.addEventListener('visibilitychange',()=>{if(e)document.hidden?e.ctx.suspend().catch(()=>{}):e.ctx.resume().catch(()=>{})});
window.Sound={Engine,string,BASES,LOUD,wake,get state(){return e?e.ctx.state:'none'},
  set(o){on={...on,...o};level();if(e&&!on.music&&!on.fx)setTimeout(()=>!on.music&&!on.fx&&e.ctx.suspend().catch(()=>{}),600);else if(touched)wake()},
  scene(playing,paused){quiet=playing;if(soft!=paused){soft=paused;level()}},   // fewer notes while someone is thinking
  fx(n,a,wait=0,gap=0){if(!e||!on.fx||e.ctx.state!='running')return;const t=e.ctx.currentTime;if(gap&&t<(seen[n]||0)+gap)return;seen[n]=t;e.play(n,t+wait/1000,a)}};
}
