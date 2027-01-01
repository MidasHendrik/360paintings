import{relayTo,ICE}from'./link.js';import LIST from'./paintings.js';import{Sideways,Sticks,full}from'./sideways.js';
/* The phone: scroll through the paintings, step inside, walk with the left thumb and look with the right. */
const $=i=>document.getElementById(i),side=Sideways(document.getElementById('stage')),pages=['pJoin','pList','pLoad','play','pWait'];let cur='pJoin',code='',link=null,pc=null,sc=null,ic=null,tv=null,tvAt=0,misses=0,q=0,ice=null,sel=0,touchAt=0;
const mem={get(k){try{return sessionStorage.getItem(k)}catch(e){return null}},set(k,v){try{sessionStorage.setItem(k,v)}catch(e){}}};
let id=mem.get('id');if(!id){id='';for(let i=0;i<12;i++)id+='abcdefghjkmnpqrstuvwxyz23456789'[crypto.getRandomValues(new Uint32Array(1))[0]%31];mem.set('id',id)}
const view=p=>{if(cur===p)return;for(const x of pages)$(x).hidden=x!==p;cur=p;document.body.dataset.page=p;if(p==='pList'){side.fit();at=sel;turn();wake()}if(p==='play')wake();else stop()};
const cmd=o=>{const s=JSON.stringify(o);if(sc&&sc.readyState==='open'){try{sc.send(s);return}catch(e){}}link&&link.send({t:'m',d:o})},buzz=n=>{try{navigator.vibrate&&navigator.vibrate(n)}catch(e){}};
function connect(c){code=c.toUpperCase();tv=null;if(link){link.stop=true;link.ws&&link.ws.close()}view('pWait');const L=link=relayTo(()=>({t:'join',code,id}),m=>{if(L!==link)return;
 if(m.t==='ok'){misses=0;offer()}else if(m.t==='none'){if(++misses>4&&!tv){link.stop=true;link.ws.close();$('jt').textContent='That code does not exist, or the screen is off. Look at the screen again.';view('pJoin');return}setTimeout(()=>{if(L===link)L.ws.close()},700)}
 else if(m.t==='m'){const d=m.d||{};if(d.sdp||d.ice)answer(d);else if(d.full){link.stop=true;link.ws.close();$('jt').textContent='Four phones are connected already.';view('pJoin')}else got(d)}})}
async function offer(){if(pc&&(pc.connectionState||pc.iceConnectionState)==='connected')return;try{if(pc)pc.close();sc=ic=null;if(!self.RTCPeerConnection)return;const p=pc=new RTCPeerConnection(ICE);ice=[];
 const s=p.createDataChannel('s'),i=p.createDataChannel('i',{ordered:false,maxRetransmits:0});s.onmessage=e=>{try{got(JSON.parse(e.data))}catch(_){}};s.onopen=()=>{if(pc===p)sc=s};i.onopen=()=>{if(pc===p)ic=i};s.onclose=()=>{if(sc===s)sc=null};i.onclose=()=>{if(ic===i)ic=null};
 p.onicecandidate=e=>{if(e.candidate)link.send({t:'m',d:{ice:e.candidate}})};p.oniceconnectionstatechange=()=>{if(/failed|disconnected|closed/.test(p.iceConnectionState)&&pc===p)sc=ic=null};await p.setLocalDescription(await p.createOffer());link.send({t:'m',d:{sdp:p.localDescription.sdp}})}catch(e){}}
async function answer(d){try{if(!pc)return;if(d.sdp){await pc.setRemoteDescription({type:'answer',sdp:d.sdp});for(const c of ice)await pc.addIceCandidate(c);ice=null}else if(ice)ice.push(d.ice);else await pc.addIceCandidate(d.ice)}catch(e){}}
function got(d){tvAt=performance.now();if(!d.s)return;const first=!tv;tv=d;
 if(d.s==='menu'){if(first||cur!=='pList'){sel=d.l;view('pList')}else if(d.l!==sel&&hold==null&&performance.now()-touchAt>900)sel=d.l;paint()}
 else if(d.s==='load'){view('pLoad');$('fill').style.transform=`scaleX(${d.f||0})`;sel=d.l;paint()}else{sel=d.l;paint();view('play')}}
// ---- the paintings
// no pictures here: those are on the big screen. The names move with the finger, and so does the row of paintings
$('wheel').innerHTML=LIST.map(p=>`<section><h2>${p.artist}</h2><p>${p.title}${p.year?', '+p.year:''}</p></section>`).join('');const names=[...$('wheel').children],END=LIST.length-1;let at=0,hold=null,y0=0,at0=0,trail=[],sentAt=0;
const paint=()=>{const p=LIST[sel],s=document.body.style;for(const k of['wall','ink','accent','on'])s.setProperty('--'+k,p[k]);document.querySelector('meta[name=theme-color]').content=p.wall;$('ln').textContent=p.title;$('prev').classList.toggle('off',sel<1);$('next').classList.toggle('off',sel>=END)};
const turn=()=>{const H=side.h,h=names[0].offsetHeight||H*.5,mid=H/2-h/2;names.forEach((e,i)=>{const d=i-at;e.style.transform=`translateY(${mid+d*h*.95}px)`;e.style.opacity=Math.max(0,1-Math.abs(d)*1.25)})};
let s0=0;const span=()=>Math.min(side.h*.5,340);
$('pList').addEventListener('pointerdown',e=>{if(hold!=null||e.target.closest('button'))return;hold=e.pointerId;y0=side.loc(e)[1];at0=at;s0=sel;trail=[[performance.now(),y0]];touchAt=performance.now()});
addEventListener('pointermove',e=>{if(e.pointerId!==hold||cur!=='pList')return;const now=performance.now();touchAt=now;const y=side.loc(e)[1];trail.push([now,y]);while(trail.length>2&&now-trail[0][0]>120)trail.shift();
 let v=at0-(y-y0)/span();if(v<0)v*=.3;if(v>END)v=END+(v-END)*.3;at=v;turn();const n=Math.max(0,Math.min(END,Math.round(v)));if(n!==sel){sel=n;buzz(8);paint()}if(now-sentAt>30){sentAt=now;cmd({c:'drag',v:Math.round(v*1000)/1000})}});
const let_go=e=>{if(e.pointerId!==hold)return;hold=null;touchAt=performance.now();const a=trail[0],b=trail.at(-1),sp=b&&b[0]>a[0]?(b[1]-a[1])/(b[0]-a[0]):0,from=s0;let n=Math.round(at);if(Math.abs(sp)>.35&&n===from)n=from-Math.sign(sp);n=Math.max(0,Math.min(END,n));if(n!==sel)buzz(8);sel=n;paint();cmd({c:'sel',n})};addEventListener('pointerup',let_go);addEventListener('pointercancel',let_go);
{let t0=performance.now();const go=t=>{requestAnimationFrame(go);const dt=Math.min(.05,(t-t0)/1000);t0=t;if(cur!=='pList'||hold!=null||at===sel)return;const d=sel-at;at=Math.abs(d)<.001?sel:at+d*(1-Math.exp(-dt*11));turn()};requestAnimationFrame(go)}
$('enter').onclick=()=>{buzz(12);full();cmd({c:'enter',n:sel})};
const leave=()=>{try{screen.orientation&&screen.orientation.unlock&&screen.orientation.unlock();document.fullscreenElement&&document.exitFullscreen().catch(()=>{})}catch(e){}};
$('back').onclick=()=>{buzz(12);leave();cmd({c:'menu'})};$('home').onclick=()=>{buzz(12);cmd({c:'home'})};
// ---- two sticks
addEventListener('resize',()=>{if(cur==='pList')turn()});addEventListener('contextmenu',e=>(e.cancelable&&e.preventDefault()));
const st=Sticks({side,left:$('sL'),right:$('sR'),pad:$('play'),changed:()=>push(),buzz});function stop(){st.stop()}
let lastT=0,due=0;function push(){if(!link)return;const now=performance.now(),gap=ic&&ic.readyState==='open'?14:33;if(now-lastT<gap){if(!due)due=setTimeout(()=>{due=0;push()},gap);return}lastT=now;const d={i:[++q,st.L.x,st.L.y,st.R.x,st.R.y]};if(ic&&ic.readyState==='open'){try{if(ic.bufferedAmount<2000)ic.send(JSON.stringify(d));return}catch(e){}}link.send({t:'m',d})}
setInterval(()=>{if(cur==='play'&&performance.now()-lastT>90)push()},50);
setInterval(()=>{if(!link||link.stop)return;cmd({p:Math.round(performance.now())});if(tv&&performance.now()-tvAt>(tv.s==='load'?40000:6000)&&cur!=='pWait')view('pWait')},700);
const enter=()=>{const c=$('code').value.trim();if(/^[a-z]{6}$/i.test(c))connect(c);else $('jt').textContent='The code has six letters.'};$('join').onclick=enter;$('code').addEventListener('input',()=>{if($('code').value.trim().length===6){$('code').blur();enter()}});$('other').onclick=()=>{if(link){link.stop=true;link.ws.close();link=null}view('pJoin')};
let wl=null;async function wake(){try{if(navigator.wakeLock&&(!wl||wl.released))wl=await navigator.wakeLock.request('screen')}catch(e){}}document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();else if(cur==='play'||cur==='pList')wake()});
{const c=(/[?&]c=([a-z]{6})\b/i.exec(location.search)||[])[1];if(c)connect(c)}
self.__k={get cur(){return cur},get tv(){return tv},get sel(){return sel},get at(){return at},get direct(){return!!sc}};
