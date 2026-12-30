import{relayTo,ICE}from'./link.js';import LIST from'./paintings.js';
/* The phone: scroll through the paintings, step inside, walk with the left thumb and look with the right. */
const $=i=>document.getElementById(i),pages=['pJoin','pList','pLoad','play','pWait'];let cur='pJoin',code='',link=null,pc=null,sc=null,ic=null,tv=null,tvAt=0,misses=0,q=0,ice=null,sel=0,touchAt=0;
const mem={get(k){try{return sessionStorage.getItem(k)}catch(e){return null}},set(k,v){try{sessionStorage.setItem(k,v)}catch(e){}}};
let id=mem.get('id');if(!id){id='';for(let i=0;i<12;i++)id+='abcdefghjkmnpqrstuvwxyz23456789'[Math.random()*31|0];mem.set('id',id)}
const view=p=>{if(cur===p)return;for(const x of pages)$(x).hidden=x!==p;cur=p;document.body.dataset.page=p;if(p==='pList'){lay();$('scroll').scrollTo({top:sel*$('scroll').clientHeight,behavior:'instant'})}if(p==='play'){lay();wake()}else stop()};
const cmd=o=>{const s=JSON.stringify(o);if(sc&&sc.readyState==='open'){try{sc.send(s);return}catch(e){}}link&&link.send({t:'m',d:o})},buzz=n=>{try{navigator.vibrate&&navigator.vibrate(n)}catch(e){}};
function connect(c){code=c.toUpperCase();tv=null;if(link){link.stop=true;link.ws&&link.ws.close()}view('pWait');const L=link=relayTo(()=>({t:'join',code,id}),m=>{if(L!==link)return;
 if(m.t==='ok'){misses=0;offer()}else if(m.t==='none'){if(++misses>3&&!tv){link.stop=true;link.ws.close();$('jt').textContent='That code does not exist, or the screen is off. Look at the screen again.';view('pJoin');return}setTimeout(()=>{if(L===link)L.send({t:'join',code,id})},1200)}
 else if(m.t==='m'){const d=m.d||{};if(d.sdp||d.ice)answer(d);else if(d.full){link.stop=true;link.ws.close();$('jt').textContent='Four phones are connected already.';view('pJoin')}else got(d)}})}
async function offer(){if(pc&&(pc.connectionState||pc.iceConnectionState)==='connected')return;try{if(pc)pc.close();sc=ic=null;if(!self.RTCPeerConnection)return;const p=pc=new RTCPeerConnection(ICE);ice=[];
 const s=p.createDataChannel('s'),i=p.createDataChannel('i',{ordered:false,maxRetransmits:0});s.onmessage=e=>{try{got(JSON.parse(e.data))}catch(_){}};s.onopen=()=>{if(pc===p)sc=s};i.onopen=()=>{if(pc===p)ic=i};s.onclose=()=>{if(sc===s)sc=null};i.onclose=()=>{if(ic===i)ic=null};
 p.onicecandidate=e=>{if(e.candidate)link.send({t:'m',d:{ice:e.candidate}})};p.oniceconnectionstatechange=()=>{if(/failed|disconnected|closed/.test(p.iceConnectionState)&&pc===p)sc=ic=null};await p.setLocalDescription(await p.createOffer());link.send({t:'m',d:{sdp:p.localDescription.sdp}})}catch(e){}}
async function answer(d){try{if(!pc)return;if(d.sdp){await pc.setRemoteDescription({type:'answer',sdp:d.sdp});for(const c of ice)await pc.addIceCandidate(c);ice=null}else if(ice)ice.push(d.ice);else await pc.addIceCandidate(d.ice)}catch(e){}}
function got(d){tvAt=performance.now();if(!d.s)return;const first=!tv;tv=d;
 if(d.s==='menu'){if(first||cur!=='pList'){sel=d.l;view('pList')}else if(d.l!==sel&&performance.now()-touchAt>900){sel=d.l;$('scroll').scrollTo({top:sel*$('scroll').clientHeight,behavior:'smooth'})}paint()}
 else if(d.s==='load'){view('pLoad');$('fill').style.transform=`scaleX(${d.f||0})`;sel=d.l;paint()}else{sel=d.l;paint();view('play')}}
// ---- the paintings
$('scroll').innerHTML=LIST.map(p=>`<section style="background:${p.wall};color:${p.ink}"><img src="/paintings/${p.id}.jpg" alt="${p.title}"><h2>${p.artist}</h2><p>${p.title}, ${p.year}</p></section>`).join('');
const paint=()=>{const p=LIST[sel];document.body.style.setProperty('--wall',p.wall);document.body.style.setProperty('--ink',p.ink);document.body.style.setProperty('--accent',p.accent);document.body.style.setProperty('--on',p.on);document.querySelector('meta[name=theme-color]').content=p.wall;$('ln').textContent=p.title;$('more').hidden=LIST.length<2;$('more').textContent=sel<LIST.length-1?'Scroll for the next painting':'Scroll back for the others'};
$('scroll').addEventListener('scroll',()=>{if(cur!=='pList')return;const n=Math.max(0,Math.min(LIST.length-1,Math.round($('scroll').scrollTop/$('scroll').clientHeight)));if(n!==sel&&performance.now()-touchAt<2500){sel=n;buzz(8);paint();cmd({c:'sel',n})}},{passive:true});
for(const e of['touchstart','touchmove','touchend','wheel','pointerdown'])$('scroll').addEventListener(e,()=>touchAt=performance.now(),{passive:true});
const full=()=>{try{const r=document.documentElement.requestFullscreen&&document.documentElement.requestFullscreen();r&&r.then(()=>screen.orientation&&screen.orientation.lock&&screen.orientation.lock('landscape').catch(()=>{})).catch(()=>{})}catch(e){}};
$('enter').onclick=()=>{buzz(12);full();cmd({c:'enter',n:sel})};
const leave=()=>{try{screen.orientation&&screen.orientation.unlock&&screen.orientation.unlock();document.fullscreenElement&&document.exitFullscreen().catch(()=>{})}catch(e){}};
$('back').onclick=()=>{buzz(12);leave();cmd({c:'menu'})};$('home').onclick=()=>{buzz(12);cmd({c:'home'})};
// ---- two sticks. The page draws itself sideways when the phone is upright, so it also works with rotation locked
let rot=false,W=1;function lay(){const w=innerWidth,h=innerHeight;rot=h>w;W=rot?h:w;const s=$('play').style;s.width=W+'px';s.height=(rot?w:h)+'px';s.transform=rot?`translateX(${w}px) rotate(90deg)`:'';document.body.classList.toggle('rot',rot)}addEventListener('resize',lay);lay();
const loc=e=>rot?[e.clientY,innerWidth-e.clientX]:[e.clientX,e.clientY],RAD=64,st={L:{el:$('sL')},R:{el:$('sR')}};for(const s of Object.values(st)){s.id=null;s.x=s.y=0;s.knob=s.el.firstElementChild}
const move=(s,x,y)=>{let dx=(x-s.x0)/RAD,dy=(y-s.y0)/RAD,l=Math.hypot(dx,dy);if(l>1){dx/=l;dy/=l;if(l>1.5){s.x0+=dx*(l-1.5)*RAD;s.y0+=dy*(l-1.5)*RAD;place(s)}l=1}s.knob.style.transform=`translate(${dx*RAD}px,${dy*RAD}px)`;const k=l<.1?0:Math.pow((l-.1)/.9,1.35)/l;s.x=Math.round(dx*k*100)/100;s.y=Math.round(dy*k*100)/100;push()},place=s=>{s.el.style.left=s.x0+'px';s.el.style.top=s.y0+'px'};
$('play').addEventListener('pointerdown',e=>{if(e.target.closest('button'))return;e.preventDefault();const[x,y]=loc(e),s=x<W/2?st.L:st.R;if(s.id!=null)return;s.id=e.pointerId;s.x0=x;s.y0=y;place(s);s.el.classList.add('on');buzz(8);move(s,x,y)});
addEventListener('pointermove',e=>{for(const s of Object.values(st))if(s.id===e.pointerId)move(s,...loc(e))});
const free=s=>{s.id=null;s.x=s.y=0;s.knob.style.transform='';s.el.classList.remove('on');s.el.style.left=s.el.style.top='';push()},up=e=>{for(const s of Object.values(st))if(s.id===e.pointerId)free(s)};addEventListener('pointerup',up);addEventListener('pointercancel',up);addEventListener('contextmenu',e=>e.preventDefault());
function stop(){for(const s of Object.values(st))if(s.id!=null)free(s)}
let lastT=0,due=0;function push(){if(!link)return;const now=performance.now(),gap=ic&&ic.readyState==='open'?14:33;if(now-lastT<gap){if(!due)due=setTimeout(()=>{due=0;push()},gap);return}lastT=now;const d={i:[++q,st.L.x,st.L.y,st.R.x,st.R.y]};if(ic&&ic.readyState==='open'){try{if(ic.bufferedAmount<2000)ic.send(JSON.stringify(d));return}catch(e){}}link.send({t:'m',d})}
setInterval(()=>{if(cur==='play'&&performance.now()-lastT>90)push()},50);
setInterval(()=>{if(!link||link.stop)return;cmd({p:Math.round(performance.now())});if(tv&&performance.now()-tvAt>(tv.s==='load'?40000:6000)&&cur!=='pWait')view('pWait')},700);
const enter=()=>{const c=$('code').value.trim();if(/^[a-z]{4}$/i.test(c))connect(c);else $('jt').textContent='The code has four letters.'};$('join').onclick=enter;$('code').addEventListener('input',()=>{if($('code').value.trim().length===4){$('code').blur();enter()}});$('other').onclick=()=>{if(link){link.stop=true;link.ws.close();link=null}view('pJoin')};
let wl=null;async function wake(){try{if(navigator.wakeLock&&(!wl||wl.released))wl=await navigator.wakeLock.request('screen')}catch(e){}}document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();else if(cur==='play')wake()});
{const c=(/[?&]c=([a-z]{4})\b/i.exec(location.search)||[])[1];if(c)connect(c)}
self.__k={get cur(){return cur},get tv(){return tv},get sel(){return sel},get direct(){return!!sc}};
