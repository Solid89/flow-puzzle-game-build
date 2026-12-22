// Plays the game in a phone-sized browser with real touch events.
// node tools/play_test.js <picture folder> <part>   parts: basics  stars  levels:1,2  sizes  nogpu  (run them side by side)  speed (run it alone)
const {chromium,devices}=require('playwright'),path=require('path'),http=require('http'),fs=require('fs');
const out=process.argv[2],part=process.argv[3],root=path.join(__dirname,'../game'),type={html:'text/html',js:'text/javascript',css:'text/css',webp:'image/webp'};
let bad=0;const check=(n,ok,x='')=>{if(!ok)bad++;console.log((ok?'ok   ':'FAIL ')+n+(ok?'':' '+x))};
process.on('unhandledRejection',e=>{console.log('FAIL '+part+' stopped: '+String(e).split('\n')[0]);process.exit(1)});
(async()=>{
  const srv=http.createServer((q,r)=>{const f=path.join(root,q.url=='/'?'index.html':q.url.split('?')[0]);if(!fs.existsSync(f)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':type[f.split('.').pop()]||'text/plain'});r.end(fs.readFileSync(f))}).listen(0);
  const url=`http://localhost:${srv.address().port}/`,b=await chromium.launch(part=='nogpu'?{args:['--disable-3d-apis']}:{}),LEVELS=new Function(fs.readFileSync(root+'/levels.js','utf8')+';return LEVELS')();
  // playing a level through needs no fine detail, so those parts draw at 1x and finish sooner; the last level also tests the map, at full phone sharpness
  const plain=part.startsWith('levels')&&!part.endsWith(':'+LEVELS.length);
  const ctx=await b.newContext(plain?{viewport:{width:390,height:664},deviceScaleFactor:1,isMobile:true,hasTouch:true}:{...devices['iPhone 13']}),p=await ctx.newPage(),errs=[],_=p.setDefaultTimeout(6000),skip=part.startsWith('levels')?parseInt(part.split(':')[1])-1:0;p.on('console',m=>m.type()=='error'&&errs.push(m.text()));p.on('pageerror',e=>errs.push(String(e)));p.on('response',r=>r.status()>=400&&errs.push(r.url()));
  await p.addInitScript(n=>{if(n&&!localStorage.getItem('flowpuzzle.v1'))localStorage.setItem('flowpuzzle.v1',JSON.stringify({best:Object.fromEntries([...Array(n)].map((_,i)=>['1-'+(i+1),{stars:3-i%3,ms:9000+i*4000}])),flow:2*n,seen:{draw:1}}))},skip);await p.goto(url);const cdp=await ctx.newCDPSession(p),shot=n=>out&&p.screenshot({path:`${out}/${n}.png`}),T=s=>p.textContent(s);
  const xy=(c,n)=>p.evaluate(([c,n])=>{const r=document.getElementById('play').getBoundingClientRect(),k=r.width/920,C=840/n;return[r.left+(40+(c%n+.5)*C)*k,r.top+(40+((c/n|0)+.5)*C)*k]},[c,n]);
  const touch=(type,pt)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:pt?[{x:pt[0],y:pt[1]}]:[]});
  async function drag(cells,{hold,n=5,steps=4}={}){let a=await xy(cells[0],n);await touch('touchStart',a);for(const c of cells.slice(1)){const z=await xy(c,n);for(let i=1;i<=steps;i++)await touch('touchMove',[a[0]+(z[0]-a[0])*i/steps,a[1]+(z[1]-a[1])*i/steps]);a=z}if(!hold)await touch('touchEnd')}
  const press=t=>p.locator('#panel button',{hasText:t}).tap(),wait=ms=>p.waitForTimeout(ms),A=(i,j)=>LEVELS[i].lines[j].path;
  const first=async()=>{await wait(400);await p.tap('#go');await wait(350);if(await p.locator('#shade.open').count())await press('Start');await wait(250)},note=()=>T('#note'),filled=()=>p.evaluate(()=>Math.round(parseFloat(document.getElementById('bar').style.getPropertyValue('--w'))/784*25));
  const go=async i=>{await p.tap('#levels');await wait(350);await p.locator('.node').nth(i).tap({force:true});await wait(350);if((await T('#panel h1'))?.includes('valve')&&await p.locator('#shade.open').count()){await press('Start');await wait(250)}};
  const until=(f,a,ms=6000)=>p.waitForFunction(f,a,{timeout:ms,polling:60}).then(()=>true,()=>false); // wait for something to become true, but not for ever
  if(part=='basics'){
    await wait(500);check('the main page opens first',await p.locator('#home:not(.gone)').count()==1&&(await T('#go')).startsWith('Play level 1'),await T('#go'));await shot('0-home');
    await p.locator('.node').nth(2).tap({force:true});check('a locked level stays shut',(await T('#tally'))=='Finish level 2 first'&&await p.locator('#home:not(.gone)').count()==1,await T('#tally'));
    await p.tap('#go');await wait(400);await shot('0-intro');check('first visit shows how to play',(await T('#panel h1'))=='How to play');await press('Start');await wait(250);
    await drag(A(0,1).slice(0,6));check('part line counts squares',(await note()).startsWith('6 of 25'),await note());check('one move',await T('#moves')=='1');
    await drag(A(0,1).slice(5));check('carrying on is the same move',await T('#moves')=='1'&&(await note()).includes('1 of 5'),await note());
    await drag(A(0,3));await drag(A(0,0));await drag(A(0,3).slice(0,3).concat(16),{hold:1});await wait(200);await shot('1-drawing');await touch('touchEnd');
    await p.tap('#undo');check('undo brings the line back',(await note()).startsWith('18 of 25'),await note());
    await drag([10,11,6]);check('crossing a line cuts it',await filled()==15,await filled());await p.tap('#undo');
    await drag([24,23,18]);check("stopped by another color's dot",await filled()==17,await filled());await p.tap('#undo');
    await p.reload();await wait(400);check('the main page offers to carry on',(await T('#go'))=='Keep playing level 1',await T('#go'));await p.tap('#go');await wait(400);check('a reload keeps the board',(await note()).startsWith('18 of 25')&&await T('#moves')=='3',await note()+await T('#moves'));
    await p.tap('#pause');const t0=await T('#time');await wait(1200);check('pause stops the clock',t0==await T('#time'));await shot('2-pause');await press('Keep playing');await wait(250);
    const flat=()=>p.evaluate(()=>[...document.querySelectorAll('#stage *,#panel *')].filter(e=>[...e.childNodes].some(n=>n.nodeType==3&&n.data.trim())&&e.getBoundingClientRect().width&&!e.querySelector(':scope>canvas')).map(e=>e.textContent));
    check('all lettering is raised',!(await flat()).length,JSON.stringify(await flat()));
    const ink=()=>p.evaluate(()=>{const c=document.querySelector('#time canvas');return c.toDataURL()}),i0=await ink();await wait(1100);check('raised clock keeps ticking',i0!=await ink());
    await p.tap('#menu');await wait(250);check('menu opens',(await T('#panel h1'))=='Menu');await shot('3-menu');await press('How to play');await wait(100);await shot('3-rules');await press('Got it');await wait(250);
    await p.tap('#hint');check('hint draws a line and is used up',await T('#left')=='2'&&(await note()).includes('4 of 5'),await note());
    await p.tap('#restart');check('restart clears',(await note()).startsWith('0 of 25')&&await T('#moves')=='0');await p.tap('#undo');check('restart can be undone',(await note()).includes('4 of 5'),await note());
  }else if(part=='stars'){await first();
    const on=()=>p.locator('#hud .on').count(),bits=()=>p.locator('#hud .shard').count();
    await drag(A(0,1).slice(0,3));check('no star lost yet',await on()==3);await drag(A(0,3).slice(0,3),{hold:1});check('stars wait until the finger lifts',await on()==3&&await bits()==0);
    await touch('touchEnd');check('a lost star cracks into pieces',await on()==2&&await bits()==5&&(await note()).startsWith('Star lost'),await on()+' '+await bits()+' '+await note());
    for(const n of ['a','b','c']){await wait(n=='a'?150:180);await shot('star-'+n)}await wait(1000);check('the pieces are cleared away',await bits()==0&&await p.locator('#hud .spark').count()==0);
    await p.tap('#undo');check('undo wins the star back',await on()==3);await p.tap('#restart');
    for(let j=0;j<5;j++)await drag(A(0,j));await wait(2600);await press('Next level');await wait(500);await shot('8-flowing');
    check('next level goes by way of the map',await p.locator('#home:not(.gone)').count()==1);await wait(1900);check('then opens by itself',await p.locator('#home.gone').count()==1&&(await T('#where')).endsWith('Level 2'),await T('#where'));
    await drag([14,4,0,20],{steps:1});check('a very fast flick still draws every square',(await note()).startsWith('11 of 25'),await note());await p.tap('#restart');
    for(let k=0;k<4;k++){await drag(A(1,1).slice(0,2+k%2));await drag(A(1,0).slice(0,3+k%2))}
    check('extra moves cost stars',await T('#moves')=='8'&&await on()==1,await T('#moves'));
    await drag([20,15,10,5,0,1,2,3,4,9,14]);await drag([19,24,23]);await drag([6,7,8,13,18,17]);await drag([12,11,16,21,22]);
    await wait(1700);await shot('win-a');await wait(650);await shot('win-b');await wait(300);await shot('win-c');await wait(1700);
    check('lines may be drawn from either dot',(await T('#panel h1'))=='Level 2 complete!');check('the win screen keeps only the stars earned',await p.locator('#won .on').count()==1&&await p.locator('#won .shard').count()==0);
    await p.reload();await wait(1500);check('stars are remembered on the map',(await T('#tally')).includes(`4 of ${LEVELS.length*3}`)&&await p.locator('.node.done').count()==2&&await p.locator('.node.now').count()==1,await T('#tally'));
  }else if(part.startsWith('levels')){await first();
    for(const N of part.split(':')[1].split(',')){const i=N-1;await go(i);
      if(i==2){const r=A(2,2).slice().reverse();await drag(r);check('wrong way through a valve is refused',(await note()).startsWith('Wrong way'),await note());await p.tap('#restart');await wait(2700);
        await drag([2,7,12]);check('sideways through a valve is refused',(await note()).startsWith('Valves only')&&await T('#moves')=='0',await note());await p.tap('#restart')}
      for(let j=0;j<LEVELS[i].lines.length;j++){await drag(A(i,j),{n:LEVELS[i].size,steps:2});if(j==LEVELS[i].lines.length-2){await wait(200);await shot(`5-level${N}`)}}
      await wait(450);await shot(`6-level${N}-solved`);await until(n=>document.querySelector('#panel h1')?.textContent==`Level ${n} complete!`&&document.querySelectorAll('#won .on').length==3&&!document.querySelector('#won .hit'),N);await wait(150);check(`level ${N} completes with 3 stars`,(await T('#panel h1'))==`Level ${N} complete!`&&await p.locator('#won .on').count()==3,await T('#panel h1'));await shot(`7-level${N}-done`);
      if(i<LEVELS.length-1){await press('Next level');await until(n=>document.querySelector('#home.gone')&&document.getElementById('where').textContent.endsWith('Level '+n),i+2);await wait(350);check('next level opens',await p.locator('#home.gone').count()==1&&(await T('#where')).endsWith('Level '+(i+2)),await T('#where'));if(await p.locator('#shade.open').count()){await shot('4-valve-lesson');await press('Start');await wait(250)}}
      else{await press('Level map');await wait(1500);await shot('8-levels');const top=()=>p.evaluate(()=>document.getElementById('road').scrollTop),t0=await top();await touch('touchStart',[195,250]);for(let k=1;k<=12;k++){await touch('touchMove',[195,250+k*25]);await wait(16)}await touch('touchEnd');await wait(500);
        check('the map stays put at its end',await top()<=t0+1);await touch('touchStart',[195,480]);for(let k=1;k<=12;k++){await touch('touchMove',[195,480-k*28]);await wait(16)}await touch('touchEnd');await wait(600);check('a swipe scrolls the map and opens nothing',await top()>t0+150&&await p.locator('#home:not(.gone)').count()==1,t0+' '+await top());await shot('8-scrolled');
        const gaps=await p.evaluate(async()=>{const r=document.getElementById('road'),t=document.getElementById('track'),bad=[];for(const f of [0,.2,.45,.5,.8,1,.1]){r.scrollTop=f*(r.scrollHeight-r.clientHeight);await new Promise(d=>requestAnimationFrame(()=>requestAnimationFrame(d)));const w=r.getBoundingClientRect(),T=t.getBoundingClientRect();for(const id of ['roadliquid','roadshadow']){const c=document.getElementById(id).getBoundingClientRect();if(c.top>Math.max(w.top,T.top)+1||c.bottom<Math.min(w.bottom,T.bottom)-1)bad.push(id+f)}}return bad});check('the tube is drawn wherever you scroll',!gaps.length,gaps.join());check('the map shows every level done',await p.locator('.node.done').count()==LEVELS.length&&(await T('#go')).endsWith('again'),await T('#go'))}}
  }else if(part=='speed'){await first();const cd=await ctx.newCDPSession(p);await cd.send('Emulation.setCPUThrottlingRate',{rate:6});
    // an average, because the slow-phone simulator freezes the page in bursts and any single update can catch one
    const ms=await p.evaluate(async()=>{const n=document.getElementById('note'),N=325,a=performance.now();for(let i=0;i<N;i++){n.textContent=`${i%25} of 25 squares filled  •  ${i%5} of 5 colors`;await null;await null}return (performance.now()-a)/N});
    check(`lettering is quick on a slow phone (${ms.toFixed(1)} ms an update)`,ms<8);
  }else if(part=='nogpu'){await first();await drag(A(0,1));await drag(A(0,2));await wait(200);await shot('nogpu');check('lines draw without the graphics chip',await p.evaluate(()=>{const c=document.getElementById('liquid');return c.getContext('2d')?.getImageData(c.width>>1,c.width*.13|0,1,1).data[3]>200}))
  }else{await first();await drag(A(0,1));
    for(const [n,w,h] of [['small',320,520],['tall',412,915],['tablet',820,1180],['desktop',1280,800],['sideways',844,390]]){await p.setViewportSize({width:w,height:h});await wait(200);await shot('9-'+n);
      check(`fits a ${n} screen`,await p.evaluate(()=>{const s=document.getElementById('stage').getBoundingClientRect();return s.left>=-1&&s.top>=-1&&s.right<=innerWidth+1&&s.bottom<=innerHeight+1}))}}
  check('no errors in the page',!errs.length,errs.join(' | '));
  await b.close();srv.close();process.exit(bad?1:0)})();
