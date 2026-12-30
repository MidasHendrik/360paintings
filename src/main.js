import{THREE}from'./engine.js';import vangogh from'./worlds/vangogh.js';import seurat from'./worlds/seurat.js';import irises from'./worlds/irises.js';import becduhoc from'./worlds/becduhoc.js';import ALIGN from'./worlds/align.js';import{Sound}from'./sound.js';import LIST from'./paintings.js';import{Remote}from'./remote.js';
const $=s=>document.querySelector(s),cv=$('#c');let R=null;try{/* no transparency: otherwise the page shines through the edges of the paint */const gl=cv.getContext('webgl2',{alpha:false,antialias:true,depth:true,powerPreference:'high-performance'});R=new THREE.WebGLRenderer({canvas:cv,context:gl,antialias:true});R.outputColorSpace=THREE.LinearSRGBColorSpace}catch(e){console.warn('no WebGL',e)}
const cam=new THREE.PerspectiveCamera(50,1,.08,1400),Q=new URLSearchParams(location.search);
const NONE={mx:0,my:0,lx:0,ly:0},FAST=Q.has('fast');let jx=0,jy=0;
const WORLDS={vangogh,seurat,irises,becduhoc},STEPS=[{dpr:2,m:1},{dpr:1.5,m:1.15},{dpr:1.25,m:1.35},{dpr:1,m:1.5},{dpr:.8,m:1.8},{dpr:.65,m:2.2}]/* mostly the number of strokes costs time, so strokes get larger together with fewer pixels */;
let live=0,W=null,q=Q.has('quality')?+Q.get('quality'):0,auto=!Q.has('quality'),yaw=0,pitch=0,px=0,pz=0,vx=0,vz=0,eye=1.6,gy=0,bob=0,key={},last=0,busy=false,paused=true,sat=true,glide=null;const snd=Sound();
// on narrow screens the view gets wider, so that the painting still fits
const fovFor=f=>{const a=innerWidth/innerHeight;return a<1.25?2*Math.atan(Math.tan(f*Math.PI/360)*1.25/Math.max(a,.6))*180/Math.PI:f};
const size=()=>{if(!R)return;R.setPixelRatio(Math.min(devicePixelRatio||1,STEPS[q].dpr));R.setSize(innerWidth,innerHeight,false);cam.aspect=innerWidth/innerHeight;
 if(W){cam.far=W.far||1400;cam.fov=fovFor(W.fov)}cam.updateProjectionMatrix()};addEventListener('resize',size);
const strokes=async id=>SOLO?Uint8Array.from(atob(STROKES[id]),c=>c.charCodeAt(0)).buffer:(await fetch('/strokes/'+id+'.bin')).arrayBuffer();
const frame=()=>new Promise(r=>setTimeout(r,0));
// ---- the gallery
let sel=0,mode='menu',prog=0,remote=null;const SOLO=typeof IMAGES!=='undefined',src=p=>SOLO?IMAGES[p.id]:'/paintings/'+p.id+'.jpg',wait=ms=>new Promise(r=>setTimeout(r,ms));
$('#names').innerHTML=LIST.map((p,i)=>`<li><button data-i="${i}"><b>${p.artist}</b><span>${p.title}, ${p.year}</span><small>${p.credit}</small></button></li>`).join('');$('#hang').innerHTML=LIST.map(p=>`<img class="work" src="${src(p)}" alt="${p.artist}, ${p.title}" draggable="false">`).join('');const works=[...document.querySelectorAll('.work')];
// the paintings hang above each other: one in the middle, a strip of the next and the previous one in sight
let at=0,to=0,dragAt=-1e9,rail=null;const hang=()=>{const b=$('#hang').getBoundingClientRect(),slim=b.left<innerWidth*.3,H=slim?b.height:innerHeight,mid=slim?b.top+H/2:H/2,gap=H*.045;let y=0;
 const s=LIST.map(p=>{const w=Math.min(b.width*.9,H*.7*p.ratio);return[w,w/p.ratio]});rail={mid,x:b.left+b.width/2,s,y:s.map((q,i)=>i?y+=(s[i-1][1]+q[1])/2+gap:0)};works.forEach((e,i)=>{e.style.width=s[i][0]+'px';e.style.height=s[i][1]+'px'});place()};
const place=()=>{const i=Math.max(0,Math.min(LIST.length-1,Math.floor(at))),j=Math.min(LIST.length-1,i+1),y=rail.y[i]+(rail.y[j]-rail.y[i])*(at-i)+(at<0?at*rail.s[0][1]:at>LIST.length-1?(at-LIST.length+1)*rail.s[i][1]:0);works.forEach((e,n)=>e.style.transform=`translate(${rail.x-rail.s[n][0]/2}px,${rail.mid-rail.s[n][1]/2+rail.y[n]-y}px)`)};
const mark=n=>{sel=n;const p=LIST[n],s=document.body.style;for(const k of['wall','ink','accent','on'])s.setProperty('--'+k,p[k]);document.querySelectorAll('#names button').forEach((b,i)=>b.setAttribute('aria-current',i===n));works.forEach((b,i)=>b.classList.toggle('on',i===n))};
function show(n){mark(Math.max(0,Math.min(LIST.length-1,n)));to=sel;dragAt=-1e9}
// the finger on the phone moves the row directly
function pull(v){if(!isFinite(v))return;to=Math.max(-.18,Math.min(LIST.length-.82,v));dragAt=performance.now();const n=Math.max(0,Math.min(LIST.length-1,Math.round(to)));if(n!==sel)mark(n)}
function slide(dt){if(performance.now()-dragAt>1500)to=sel;const d=to-at;if(!d)return;at=Math.abs(d)<.0005?to:at+d*(1-Math.exp(-dt*(performance.now()-dragAt<200?22:9)));place()}
addEventListener('resize',()=>{if(mode==='menu')hang()});
const cls=(...a)=>{const b=document.body.classList;b.remove('enter','fade','in','hint');b.add(...a.filter(Boolean))};
// step inside: the painting grows to the full height, the world is built behind it, and appears from the same spot
async function open(n){if(busy)return;if(!R){note('This browser cannot show 3D. Turn on hardware acceleration in its settings, or try another browser.');return}const i=typeof n==='number'?n:Math.max(0,LIST.findIndex(p=>p.id===n));busy=true;mode='load';prog=0;show(i);at=to=i;place();const p=LIST[i];$('#bar').style.transform='scaleX(0)';
 const a=works[i],b=a.getBoundingClientRect(),H=innerHeight*Math.tan(p.fov*Math.PI/360)/Math.tan(fovFor(p.fov)*Math.PI/360);$('#pct').textContent='0%';cls('enter');a.style.transform=`translate(${(innerWidth-H*p.ratio)/2}px,${(innerHeight-H)/2}px) scale(${H*p.ratio/b.width},${H/b.height})`;snd.start(p.id);await wait(FAST?30:1200);
 if(W){W.world.dispose();W=null}try{W=await WORLDS[p.id](R,async f=>{prog=f;$('#bar').style.transform=`scaleX(${f})`;$('#pct').textContent=Math.round(f*100)+'%';await frame()})}catch(e){console.error(e);note('This browser could not build the world: '+e.message);busy=false;menu();return}
 W.world.U.uLive.value=[1,1.7,.5][live];home();W.world.spot([W.start.x,W.ground(W.start.x,W.start.z)+W.start.eye,W.start.z],W.start.yaw,W.start.pitch,W.fov,p.ratio,Q.has('raw')?null:ALIGN[p.id]);W.world.photo(works[i],Q.has('raw')?0:W.keep??.85);if(W.trace&&!Q.has('raw'))W.world.trace(await strokes(p.id),W.trace);size();const c=getComputedStyle(document.body).backgroundColor.match(/[\d.]+/g);W.world.U.uWall.value.set(c[0]/255,c[1]/255,c[2]/255);begin=FAST?99:0;W.world.enter(begin);draw(0);draw(0);if(!FAST)await wait(250);paused=false;slow=warm=0;last=performance.now();busy=false;mode='play';cls('enter','fade');if(!FAST)await wait(450);if(mode!=='play')return;cls('in');if(!FAST)await wait(5200);if(mode==='play')hint(!(remote&&remote.n))}
let begin=99;
function home(){const s=W.start;px=s.x;pz=s.z;yaw=s.yaw;pitch=s.pitch;vx=vz=0;gy=W.ground(px,pz);eye=s.eye;sat=true}
let hintT=0;const hint=on=>{document.body.classList.toggle('hint',on);clearTimeout(hintT);if(on)hintT=setTimeout(()=>hint(false),9000)};
function menu(){if(busy)return;paused=true;mode='menu';key={};document.exitPointerLock&&document.pointerLockElement&&document.exitPointerLock();cls();at=to=sel;hang();snd.quiet(true)}
// mouse: captured where the browser allows it, otherwise drag
let locked=false,canLock=!!cv.requestPointerLock,drag=null,wasLocked=false;
const turn=(dx,dy)=>{const k=.0021;yaw-=dx*k;pitch=Math.max(-1.35,Math.min(1.35,pitch-dy*k))};
cv.addEventListener('mousedown',e=>{if(paused)return;drag=[e.clientX,e.clientY];if(canLock&&!locked){try{const p=cv.requestPointerLock();p&&p.catch&&p.catch(()=>{canLock=false})}catch(_){canLock=false}}});
document.addEventListener('pointerlockerror',()=>canLock=false);document.addEventListener('pointerlockchange',()=>{locked=document.pointerLockElement===cv;if(locked)wasLocked=true;else if(wasLocked&&!paused){wasLocked=false;menu()}});
addEventListener('mouseup',()=>drag=null);addEventListener('mousemove',e=>{if(paused)return;if(locked)turn(Math.max(-150,Math.min(150,e.movementX)),Math.max(-150,Math.min(150,e.movementY)));else if(drag){turn(-(e.clientX-drag[0])*1.4,-(e.clientY-drag[1])*1.4);drag=[e.clientX,e.clientY]}});
addEventListener('keydown',e=>{if(e.metaKey||e.ctrlKey)return;if(mode==='menu'){if(/ArrowDown|ArrowRight|KeyS/.test(e.code))show(sel+1);if(/ArrowUp|ArrowLeft|KeyW/.test(e.code))show(sel-1);if(e.code==='Enter'&&e.target===document.body)open(sel);return}if(e.code==='Escape'&&!e.repeat){menu();return}if(paused)return;key[e.code]=1;if(/Arrow|Space/.test(e.code))e.preventDefault();if(e.code==='KeyP'){home()}if(e.code==='KeyM')snd.mute();if(e.code==='KeyQ'){auto=false;q=(q+1)%STEPS.length;size();note('Quality '+(STEPS.length-q)+' of '+STEPS.length)}if(e.code==='KeyL'){live=(live+1)%3;W.world.U.uLive.value=[1,1.7,.5][live];note('Movement: '+['normal','strong','calm'][live])}if(e.code==='KeyH')hint(!document.body.classList.contains('hint'))});
addEventListener('keyup',e=>key[e.code]=0);addEventListener('blur',()=>{key={}});
let noteT=0;const note=t=>{$('#note').textContent=t;$('#note').className='on';clearTimeout(noteT);noteT=setTimeout(()=>$('#note').className='',Math.max(1600,t.length*70))};
function walk(dt){const j=remote?remote.input():NONE,hold=Math.hypot(j.mx,j.my);if(j.lx||j.ly){const e=1-Math.exp(-dt*14);jx+=(j.lx-jx)*e;jy+=(j.ly-jy)*e}else{const e=1-Math.exp(-dt*18);jx-=jx*e;jy-=jy*e}yaw-=jx*1.9*dt;pitch=Math.max(-1.35,Math.min(1.35,pitch-jy*1.15*dt));
 const f=(key.KeyW||key.ArrowUp?1:0)-(key.KeyS||key.ArrowDown?1:0)-j.my*1.5,s=(key.KeyD||key.ArrowRight?1:0)-(key.KeyA||key.ArrowLeft?1:0)+j.mx*1.5,l=hold?1:Math.hypot(f,s)||1,sp=W.speed*(key.ShiftLeft||key.ShiftRight?2.3:1),sn=Math.sin(yaw),cs=Math.cos(yaw),wet=Math.max(0,-W.ground(px,pz)),k=sp*(1-.55*Math.min(1,wet/.6));
 const tx=(-sn*f+cs*s)/l*k,tz=(-cs*f-sn*s)/l*k,e=1-Math.exp(-dt*7);vx+=(tx-vx)*e;vz+=(tz-vz)*e;let nx=px+vx*dt,nz=pz+vz*dt;if(f||s)sat=false;
 for(const[bx,bz,r]of W.blocks){const dx=nx-bx,dz=nz-bz,d=Math.hypot(dx,dz),m=r+.32;if(d<m){nx=bx+dx/(d||1)*m;nz=bz+dz/(d||1)*m}}const rr=Math.hypot(nx,nz);if(rr>W.radius){nx*=W.radius/rr;nz*=W.radius/rr}
 if(!W.free(nx,nz)){if(W.free(nx,pz))nz=pz;else if(W.free(px,nz))nx=px;else{nx=px;nz=pz}}px=nx;pz=nz;const v=Math.hypot(vx,vz);bob+=v*dt*2.3;const g=W.ground(px,pz);gy+=(g-gy)*(1-Math.exp(-dt*9));if(!sat)eye+=(W.eye-eye)*(1-Math.exp(-dt*1.6));
 cam.position.set(px,gy+eye+Math.sin(bob*2)*.018*Math.min(1,v/2),pz);snd.move(v,wet>0,px,pz)}
const markPx=()=>2*Math.tan(cam.fov*Math.PI/360)/1080*W.mark*STEPS[q].m;
function draw(dt){let run=1;if(begin<7){begin+=dt;run=W.world.enter(begin)}walk(dt);cam.rotation.set(pitch,yaw,0,'YXZ');cam.updateMatrixWorld();W.world.U.uPlayer.value.copy(cam.position);W.world.update(cam,dt*run,markPx());W.world.render(cam)}
let slow=0,warm=0,acc=0,cnt=0;
function loop(t){requestAnimationFrame(loop);const raw=(t-last)/1000;last=t;if(mode==='menu')slide(Math.min(Math.max(raw,0),.05));if(!W||busy)return;if(paused)return;draw(Math.min(raw,.05));
 if(auto&&raw<.5&&begin>=7){warm+=raw;if(warm>1){acc+=raw;cnt++;if(acc>1.2){const a=acc/cnt;acc=cnt=0;if(a>.0205){if(++slow>=2&&q<STEPS.length-1){q++;slow=0;warm=.3;size()}}else slow=0}}}}
$('#names').addEventListener('click',e=>{const b=e.target.closest('button');if(b)show(+b.dataset.i)});$('#enter').addEventListener('click',()=>open(sel));works.forEach((e,i)=>e.addEventListener('click',()=>{if(mode==='menu')i===sel?open(i):show(i)}));
let wheel=0;addEventListener('wheel',e=>{if(mode!=='menu'||performance.now()-wheel<450||Math.abs(e.deltaY)<8)return;wheel=performance.now();show(sel+Math.sign(e.deltaY))},{passive:true});
$('#keys').hidden=!SOLO;$('#keys').textContent='Walk with W A S D, look with the mouse, Esc brings you back here.';$('#hint').textContent='Click to look around with the mouse, W A S D to walk. P painter\'s spot, L more or less movement, M sound, Q quality, Esc paintings';
const wake=()=>{try{navigator.wakeLock&&navigator.wakeLock.request('screen').catch(()=>{})}catch(e){}};
if(!SOLO&&!Q.has('solo'))remote=Remote({state:()=>({s:mode,l:sel,f:Math.round(prog*20)/20}),changed:n=>document.body.classList.toggle('phone',n>0),command:d=>{if(d.c==='sel'&&mode==='menu')show(d.n|0);else if(d.c==='drag'&&mode==='menu')pull(+d.v);else if(d.c==='enter'&&mode==='menu'){wake();open(Math.max(0,Math.min(LIST.length-1,d.n|0)))}else if(d.c==='menu'&&mode==='play')menu();else if(d.c==='home'&&mode==='play')home()}});
show(0);size();requestAnimationFrame(loop);menu();if(document.fonts)document.fonts.ready.then(hang);
window.__pw={open,get mode(){return mode},get sel(){return sel},get row(){return at},get remote(){return remote},at(x,z,y,p,e){px=x;pz=z;yaw=y;pitch=p;gy=W.ground(x,z);if(e)eye=e;sat=true;vx=vz=0},still(){paused=true},draw,get info(){let n=0;R.info.autoReset=false;R.info.reset();draw(.016);const i={calls:R.info.render.calls,tris:R.info.render.triangles,q};R.info.autoReset=true;return i},get W(){return W},get pos(){return[px,pz,eye,yaw,pitch]},R,intro(t){begin=t;W.world.enter(t)}};
if(Q.get('world'))setTimeout(()=>open(Q.get('world')),50);
