// Draws the colour lines live as round glass tubes of bubbling liquid, as painted wooden track (set .wood to the joint
// spacing), or as glowing cut crystal (set .crys),
// or in the styles of worlds 4 to 10 (set .style to the world). Set .glow for light round the lines.
// Same light direction, shine and mottling as the "liquid" style in tex/render2.py. Lengths are design units.
const COLORS=['#e3173e','#1673f0','#0ea653','#ffb000','#9a35dd','#ff5f0d','#12c4d4','#ff4fae'];
const TUBE=.21;                       // half the tube's width, as a share of one square
class Liquid{
  constructor(canvas,shadow,pad,w=920,h=920){this.vw=w;this.vh=h;this.c=canvas;this.sc=shadow;this.pad=pad;this.s2=shadow.getContext('2d');
    canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();this.gl=null});
    canvas.addEventListener('webglcontextrestored',()=>{this.start();this.onready&&this.onready()});this.start()}
  start(){
    const gl=this.c.getContext('webgl',{alpha:true,premultipliedAlpha:true,antialias:false});
    if(!gl){this.flat=this.c.getContext('2d');return}
    const sh=(t,src)=>{const s=gl.createShader(t);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))console.error(gl.getShaderInfoLog(s));gl.attachShader(p,s)},p=gl.createProgram();
    sh(gl.VERTEX_SHADER,`attribute vec4 A;attribute vec3 B;uniform vec3 uView;varying vec2 vT;varying vec3 vQ;
      void main(){vT=A.zw;vQ=B;vec2 q=(A.xy+uView.z)/uView.xy*2.-1.;gl_Position=vec4(q.x,-q.y,0.,1.);}`);
    sh(gl.FRAGMENT_SHADER,`precision highp float;varying vec2 vT;varying vec3 vQ;  // vQ = across, past-the-end, along
      uniform vec3 uCol;uniform float uW,uPx,uTime,uPulse,uSeed,uGlass,uFade,uWood,uCrys,uStyle;uniform sampler2D uTex;
      const vec3 L=vec3(-.5007,-.6509,.5708),H=vec3(-.2825,-.3672,.8862);
      float hash(float n){return fract(sin(n*12.9898+uSeed*4.1)*43758.5453);}
      vec2 bubbles(float gap,float speed,float k){       // x = rim, y = glint
        float s=vQ.z-uTime*speed,id=floor(s/gap),r=mix(2.6,7.5,pow(hash(id+k),2.));
        vec2 c=vec2((id+.5+(hash(id+k+.3)-.5)*.5)*gap,(hash(id+k+.6)-.5)*1.5*uW+sin(uTime*1.7+id)*1.5),d=vec2(s,vQ.x*uW)-c;
        float on=step(.22,hash(id+k+.8))*step(abs(vQ.y),.01);
        return on*vec2(1.-smoothstep(.5,1.7,abs(length(d)-r)),1.-smoothstep(.0,r*.45,length(d+r*.35)));}
      vec2 rnd2(vec2 c){return fract(sin(vec2(dot(c,vec2(127.1,311.7)),dot(c,vec2(269.5,183.3)))+uSeed*4.1)*43758.5453);}
      void crystal(){      // a flat-topped bar broken into bright and dark facets; draw() puts the glow round it ("crystal" in tex/render2.py)
        float d=length(vQ.xy),a=clamp((1.-d)*uW*uPx+.5,0.,1.);vec2 P=vec2(vQ.z*.62,vQ.x*uW)/(uW*.95),c0=floor(P),id=vec2(0.);float f1=9.,f2=9.;
        for(int i=-1;i<2;i++)for(int j=-1;j<2;j++){vec2 c=c0+vec2(float(i),float(j)),q=c+rnd2(c)*.9+.05-P;float e=dot(q,q);if(e<f1){f2=f1;f1=e;id=c;}else if(e<f2)f2=e;}
        vec2 h=rnd2(id+7.),T=normalize(vT),N=vec2(-T.y,T.x);float edge=sqrt(f2)-sqrt(f1),tone=h.x,slope=smoothstep(.52,.62,d);
        vec3 n=normalize(vec3((N*vQ.x+T*vQ.y)/max(d,.01)*slope*1.15+(h-.5)*.42,.95));
        vec3 col=uCol*(.5+.78*tone)+.13*tone*tone;col=col*(.5+.72*max(dot(n,L),0.))+pow(max(dot(n,H),0.),26.)*.36;
        col+=(1.-smoothstep(.0,.075,edge))*step(.45,h.y)*vec3(.5)+(1.-smoothstep(.0,.035,abs(d-.57)))*.16;col*=1.-.35*smoothstep(.86,1.,d);
        col+=exp(-pow((vQ.z-uPulse)/46.,2.))*.5;
        if(uCrys<.5)col*=.8;if(a<=0.)discard;
        a*=.96*uFade;gl_FragColor=vec4(clamp(col,0.,1.)*a,a);}
      // the lines of worlds 4 to 10, after the styles of the same name in tex/render2.py
      void other(vec3 n,vec2 T,vec2 N,float d,float a,float strip,float tip){
        float s=vQ.z,u=vQ.x*uW,w=uW,f=texture2D(uTex,vec2(s,u+uSeed*31.)/70.).r,m=texture2D(uTex,vec2(s,u+uSeed*57.)/260.).r,amb=.4,spec=.5,pw=40.;vec3 c=uCol;
        if(uStyle<4.5){        // candy cane, sugared
          float k=smoothstep(.0,.07,abs(fract((s+u)/(1.55*w))-.5)-.27);c=mix(uCol*1.08,vec3(.93,.95,.98),k);n.xy+=(f-.5)*.55*N+(m-.5)*.3*T;spec=.6;pw=55.;c*=.9+.25*f;
        }else if(uStyle<5.5){  // neon
          c=uCol*.95+exp(-pow(d/.36,2.))*.85;amb=.82;spec=.35;pw=90.;
        }else if(uStyle<7.5){  // twisted rope, or knitted yarn with a fuzzy edge
          bool y=uStyle>6.5;float ph=fract((s+u*1.25*(y?sign(u):1.))/(w*(y?.62:1.)))*3.14159,st=sin(ph);c=uCol*(.46+.66*st)*(1.+(f-.5)*(y?.95:.55));n.xy+=T*cos(ph)*(y?.35:.6);spec=y?0.:.22;pw=18.;
          a*=clamp((1.-d-(y?(1.-f)*.16:(1.-st)*.07))*w*uPx+.5,0.,1.);if(y)c*=1.-.35*exp(-pow(vQ.x/.09,2.));
        }else if(uStyle<8.5){  // molten metal, slowly running
          float v=texture2D(uTex,vec2(s-uTime*11.,u+uSeed*57.)/190.).r*.6+texture2D(uTex,vec2(s-uTime*19.,u*1.4+uSeed*19.)/95.).r*.4;c=uCol*(.5+.62*v)+clamp(1.-d,0.,1.)*clamp((v-.46)*5.5,0.,1.)*vec3(1.,.82,.4);n.xy+=(v-.5)*1.2*N;amb=.66;spec=.7;pw=26.;
        }else if(uStyle<9.5){  // jelly with little bumps
          vec2 P=vec2(s,u)/(w*.62),c0=floor(P);float f1=9.;vec2 q1=vec2(0.);for(int i=-1;i<2;i++)for(int j=-1;j<2;j++){vec2 o=c0+vec2(float(i),float(j)),q=P-o-rnd2(o)*.8-.1;float e=dot(q,q);if(e<f1){f1=e;q1=q;}}
          float b=smoothstep(.12,.05,f1);n.xy+=(T*q1.x+N*q1.y)*b*2.6;c=uCol*(1.+.22*b)+uCol*uCol*.2*(1.-d);spec=.95;pw=48.;a*=.93;
        }else{                 // ribbed hose with a brass joint in every square
          float r=abs(sin(s*3.14159/(.52*w))),k=clamp((.3*w-abs(mod(s,4.762*w)-2.381*w))*uPx,0.,1.);c=mix(uCol*(.55+.5*r),vec3(.92,.74,.38),k);n.xy+=T*cos(s*6.28318/(.52*w))*-.45*(1.-k);spec=.65;pw=34.;}
        n=normalize(n);c=c*(amb+(1.-amb)*1.35*max(dot(n,L),0.))+pow(max(dot(n,H),0.),pw)*spec*(1.-.3*tip)+exp(-pow((vQ.z-uPulse)/46.,2.))*.45;if(uStyle<4.5||uStyle>8.6)c+=strip*.16;
        a*=uFade;gl_FragColor=vec4(clamp(c,0.,1.)*a,a);}
      void main(){if(uCrys>=0.){crystal();return;}
        vec2 T=normalize(vT),N=vec2(-T.y,T.x);float d=length(vQ.xy),a=clamp((1.-d)*uW*uPx+.5,0.,1.);if(a<=0.)discard;
        vec3 n=normalize(vec3(N*vQ.x+T*vQ.y,sqrt(max(0.,1.-min(d*d,1.)))+.02));
        float m=texture2D(uTex,vec2(vQ.z-uTime*16.,vQ.x*uW+uSeed*57.)/352.).r;
        float side=dot(N,vec2(-.61,-.79)),tip=1.-smoothstep(.1,.85,abs(vQ.y));
        float strip=exp(-pow((vQ.x-side*.5)/.13,2.))*tip*(.55+.45*abs(side)),far=exp(-pow((vQ.x+side*.62)/.2,2.))*tip;
        if(uStyle>0.){other(n,T,N,d,a,strip,tip);return;}
        vec2 b=bubbles(52.,20.,0.)+bubbles(71.,33.,9.);
        vec3 col=uCol*(.72+.5*m)+strip*.55+b.x*.3+b.y*.28;
        col=col*(.4+.81*max(dot(n,L),0.))+pow(max(dot(n,H),0.),90.)*(.65+.35*(1.-tip));
        col+=uCol*far*.2+exp(-pow((vQ.z-uPulse)/46.,2.))*.55;
        if(uGlass>.5){col=uCol*(.35+.5*max(dot(n,L),0.))+strip*.5+far*.12+pow(max(dot(n,H),0.),90.)*.5;a*=.42+.5*d*d*d+strip*.4;}  // an empty tube you can see through
        if(uWood>0.){       // painted wood: wavy grain along the line and a dark joint at every uWood units ("lacquer" in tex/render2.py)
          float g=sin((vQ.x*uW+texture2D(uTex,vec2(vQ.z,vQ.x*uW+uSeed*57.)/1900.).r*62.)/2.6)*.5+.5,j=clamp(2.6-abs(mod(vQ.z,uWood)-uWood*.5),0.,1.);
          col=uCol*(.74+.36*g)*(1.-.62*j);col=col*(.36+.86*max(dot(n,L),0.))+strip*.2*(1.-j)+pow(max(dot(n,H),0.),50.)*.4*(1.-.6*tip)+exp(-pow((vQ.z-uPulse)/46.,2.))*.45;a/=.94;}
        a*=.94*uFade;gl_FragColor=vec4(clamp(col,0.,1.)*a,a);}`);
    gl.linkProgram(p);gl.useProgram(p);this.u=n=>this['_'+n]||(this['_'+n]=gl.getUniformLocation(p,n));
    for(const k in this)if(k[0]=='_')delete this[k];
    gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());
    for(const [n,size,off] of [['A',4,0],['B',3,16]]){const i=gl.getAttribLocation(p,n);gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,size,gl.FLOAT,false,28,off)}
    gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
    // mottled noise that repeats without a seam
    const S=256,px=new Uint8Array(S*S*4),grid=[16,32,64,128].map(g=>[g,Float32Array.from({length:g*g},Math.random)]),e=t=>t*t*(3-2*t);
    for(let y=0;y<S;y++)for(let x=0;x<S;x++){let v=0,a=1,t=0;for(const [g,r] of grid){const X=x*g/S,Y=y*g/S,i=X|0,j=Y|0,fx=e(X-i),fy=e(Y-j),q=(i,j)=>r[(j%g)*g+i%g];
      v+=a*((q(i,j)*(1-fx)+q(i+1,j)*fx)*(1-fy)+(q(i,j+1)*(1-fx)+q(i+1,j+1)*fx)*fy);t+=a;a*=.55}px.fill(v/t*255,(y*S+x)*4,(y*S+x)*4+4)}
    gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,S,S,0,gl.RGBA,gl.UNSIGNED_BYTE,px);
    gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);this.gl=gl}
  size(css){const d=Math.min(window.devicePixelRatio||1,3),w=Math.round(Math.min(1500,css*d,4000*this.vw/this.vh));   // phones refuse pictures taller than about 4000
   if(this.c.width!=w){const r=this.vh/this.vw;this.c.width=w;this.c.height=Math.round(w*r);this.sc.width=Math.round(w/2);this.sc.height=Math.round(w/2*r)}}
  // Centre line through the squares with rounded corners. t counts squares, so the tube can be cut anywhere.
  static curve(cells,n,size){const C=size/n,P=cells.map(c=>[(c%n+.5)*C,((c/n|0)+.5)*C]),r=.4,out=[[...P[0],0]];
    for(let i=1;i<P.length-1;i++){const [a,b,c]=[P[i-1],P[i],P[i+1]];if(a[0]+c[0]==2*b[0]&&a[1]+c[1]==2*b[1])continue;
      for(let k=0;k<=14;k++){const t=k/14,q=j=>(b[j]+(a[j]-b[j])*r)*(1-t)**2+b[j]*2*t*(1-t)+(b[j]+(c[j]-b[j])*r)*t*t;out.push([q(0),q(1),i-r+2*r*t])}}
    out.push([...P[P.length-1],P.length-1]);return out}
  static cut(pts,T){const out=[pts[0]];for(let i=1;i<pts.length;i++){const a=pts[i-1],b=pts[i];if(b[2]<T){out.push(b);continue}
    const k=(T-a[2])/(b[2]-a[2]||1);if(k>.001)out.push(a.map((v,j)=>v+(b[j]-v)*k));break}return out}
  // lines: [{color,pts,pulse,over}]. decks: the bridges [{c,x,y,w,h}]. A deck hides every line except those that go over it.
  draw(lines,W,time,moved,decks=[]){
    const view=this.vw,k=this.c.width/view;
    if(moved){const s=this.s2,q=this.sc.width/view;s.setTransform(1,0,0,1,0,0);s.clearRect(0,0,this.sc.width,this.sc.height);
      s.setTransform(q,0,0,q,(this.pad-5000)*q,this.pad*q);s.lineWidth=W*2;s.lineCap=s.lineJoin='round';
      const cast=lines=>{s.beginPath();for(const l of lines)if(!l.ghost)l.pts.forEach((p,i)=>i?s.lineTo(p[0],p[1]):s.moveTo(p[0],p[1]));
      if(lines.length)for(const [x,y,b,o] of [[16,22,11,.55],[4,6,3,.45]]){s.shadowColor=`rgba(0,0,0,${o})`;s.shadowBlur=b*2*q;s.shadowOffsetX=(x+5000)*q;s.shadowOffsetY=y*q;s.stroke()}};
      if(this.glow)for(const l of lines)if(!l.ghost&&!l.dim){s.beginPath();l.pts.forEach((p,i)=>i?s.lineTo(p[0],p[1]):s.moveTo(p[0],p[1]));s.shadowColor=COLORS[l.color]||l.color;s.shadowOffsetX=5000*q;s.shadowOffsetY=0;for(const b of [30,13]){s.shadowBlur=b*2*q;s.stroke()}}
      cast(lines);for(const d of decks){s.save();s.beginPath();s.rect(d.x+5000,d.y,d.w,d.h);s.clip();s.clearRect(d.x+5000,d.y,d.w,d.h);cast(lines.filter(l=>l.over?.includes(d.c)));s.restore()}}
    if(this.flat)return this.simple(lines,W,k,decks);
    const gl=this.gl;if(!gl)return;gl.viewport(0,0,this.c.width,this.c.height);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);
    gl.uniform3f(this.u('uView'),view,this.vh,this.pad);gl.uniform1f(this.u('uW'),W);gl.uniform1f(this.u('uPx'),k);gl.uniform1f(this.u('uTime'),time%1800);gl.uniform1f(this.u('uWood'),this.wood||0);gl.uniform1f(this.u('uCrys'),-1);gl.uniform1f(this.u('uStyle'),this.style||0);
    const e=1+2/(W*k);
    const one=l=>{const v=[],P=l.pts,N=P.length;let s=0;
      const put=(p,tx,ty,a)=>{for(const u of [-e,e])v.push(p[0]-ty*u*W+tx*a*W,p[1]+tx*u*W+ty*a*W,tx,ty,u,a,s+a*W)};
      for(let i=0;i<N;i++){const a=P[Math.max(0,i-1)],b=P[Math.min(N-1,i+1)],dx=b[0]-a[0],dy=b[1]-a[1],L=Math.hypot(dx,dy)||1,tx=dx/L,ty=dy/L;
        if(i)s+=Math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]);else put(P[0],tx,ty,-e);
        put(P[i],tx,ty,0);if(i==N-1)put(P[i],tx,ty,e)}
      gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(v),gl.STREAM_DRAW);const c=COLORS[l.color]||l.color;gl.uniform1f(this.u('uGlass'),l.glass?1:0);gl.uniform1f(this.u('uFade'),l.ghost??1);if(this.crys)gl.uniform1f(this.u('uCrys'),l.dim?0:1);   // dim: dark crystal, without a glow
     
      gl.uniform3f(this.u('uCol'),...[1,3,5].map(i=>parseInt(c.substr(i,2),16)/255));gl.uniform1f(this.u('uSeed'),+l.color+1||3);gl.uniform1f(this.u('uPulse'),l.pulse??-999);
      gl.drawArrays(gl.TRIANGLE_STRIP,0,v.length/7)};
    lines.forEach(one);
    if(decks.length){gl.enable(gl.SCISSOR_TEST);for(const d of decks){gl.scissor(Math.round((d.x+this.pad)*k),Math.round(this.c.height-(d.y+d.h+this.pad)*k),Math.round(d.w*k),Math.round(d.h*k));gl.clear(gl.COLOR_BUFFER_BIT);lines.filter(l=>l.over?.includes(d.c)).forEach(one)}gl.disable(gl.SCISSOR_TEST)}}
  // Rounded look for the rare phone without WebGL
  simple(lines,W,k,decks=[],box){const g=this.flat;
    if(!box){g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,this.c.width,this.c.height)}g.lineCap=g.lineJoin='round';
    const pass=(l,w,col,o,dx)=>{g.setTransform(k,0,0,k,(this.pad+dx)*k,(this.pad+dx*1.3)*k);g.globalAlpha=o*(l.ghost??1);g.strokeStyle=col;g.lineWidth=w;g.beginPath();l.pts.forEach((p,i)=>i?g.lineTo(p[0],p[1]):g.moveTo(p[0],p[1]));g.stroke()};
    for(const l of lines){const c=COLORS[l.color]||l.color;if(l.glass){pass(l,W*2,c,.45,0);pass(l,W*.3,'#fff',.4,-W*.33);continue}pass(l,W*2,c,1,0);pass(l,W*2,'#000',.55,0);for(let i=0;i<10;i++)pass(l,W*(1.8-i*.15),c,.35,-i*W*.028);for(let i=0;i<4;i++)pass(l,W*(.34-i*.07),'#fff',.24,-W*.33)}g.globalAlpha=1;
    for(const d of decks){g.save();g.setTransform(k,0,0,k,this.pad*k,this.pad*k);g.beginPath();g.rect(d.x,d.y,d.w,d.h);g.clip();g.clearRect(d.x,d.y,d.w,d.h);this.simple(lines.filter(l=>l.over?.includes(d.c)),W,k,[],true);g.restore()}}
}
