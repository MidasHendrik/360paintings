import qrcode from'qrcode-generator';import{relayTo,ICE}from'./link.js';
/* The phone as controller. Several phones may join; whoever touches a stick last, walks.
   Remote({state() -> {s,l,f}, command(d), changed(n)})   s: 'menu' | 'load' | 'play', l: number of the painting, f: progress
   input() -> {mx,my,lx,ly}: left stick (walk) and right stick (look), each -1..1 */
export function Remote(o){const P=[],zero={mx:0,my:0,lx:0,ly:0};let code=null,last=null;
 const qr=()=>{const q=qrcode(0,'M');q.addData(location.origin+'/k?c='+code);q.make();const n=q.getModuleCount(),c=document.getElementById('qr'),s=8,m=2;c.width=c.height=(n+m*2)*s;const g=c.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,c.width,c.height);g.fillStyle='#000';for(let i=0;i<n;i++)for(let j=0;j<n;j++)if(q.isDark(i,j))g.fillRect((j+m)*s,(i+m)*s,s,s);document.getElementById('code').textContent=code;document.getElementById('url').textContent=location.host+'/k';document.body.classList.add('online')};
 const out=(p,d)=>{const s=JSON.stringify(d);if(p.s&&p.s.readyState==='open')try{p.s.send(s);return}catch(e){}link.send({t:'m',id:p.id,d})};
 const quit=p=>{const i=P.indexOf(p);if(i<0)return;P.splice(i,1);if(last===p)last=null;try{p.pc&&p.pc.close()}catch(e){}o.changed(P.length)};
 const one=v=>Math.max(-1,Math.min(1,+v||0));
 const got=(p,d)=>{p.at=performance.now();if(d.i){const[q,a,b,c,e]=d.i;if(!(q>p.q||q<p.q-500))return;p.q=q;p.v={mx:one(a),my:one(b),lx:one(c),ly:one(e)};if(a||b||c||e)last=p;return}
  if(d.p!=null){out(p,{q:d.p});return}if(typeof d.c==='string'){o.command(d);p.sent=''}};
 const rtc=async(p,d)=>{try{if(!self.RTCPeerConnection)return;if(d.sdp){if(p.pc)p.pc.close();const pc=p.pc=new RTCPeerConnection(ICE);p.ice=[];
   pc.onicecandidate=e=>{if(e.candidate)link.send({t:'m',id:p.id,d:{ice:e.candidate}})};pc.ondatachannel=e=>{const ch=e.channel;if(ch.label==='s')p.s=ch;ch.onmessage=m=>{try{got(p,JSON.parse(m.data))}catch(_){}};ch.onopen=()=>{p.sent=''}};
   await pc.setRemoteDescription({type:'offer',sdp:d.sdp});const a=await pc.createAnswer();await pc.setLocalDescription(a);link.send({t:'m',id:p.id,d:{sdp:a.sdp}});for(const c of p.ice)await pc.addIceCandidate(c);p.ice=null}
  else if(d.ice&&p.pc){if(p.ice)p.ice.push(d.ice);else await p.pc.addIceCandidate(d.ice)}}catch(e){}};
 let key='';for(let i=0;i<24;i++)key+='abcdefghjkmnpqrstuvwxyz23456789'[crypto.getRandomValues(new Uint32Array(1))[0]%31];
 const link=relayTo(()=>({t:'host',code,key}),m=>{if(m.t==='code'){code=m.code;qr()}
  else if(m.t==='join'){let p=P.find(q=>q.id===m.id);if(!p){if(P.length>=4){link.send({t:'m',id:m.id,d:{full:1}});return}p={id:m.id,q:-1,v:zero,sent:''};P.push(p)}p.at=performance.now();p.sent='';link.send({t:'m',id:m.id,d:{hi:1}});o.changed(P.length)}
  else if(m.t==='m'){const p=P.find(q=>q.id===m.id);if(!p)return;const d=m.d||{};if(d.sdp||d.ice)rtc(p,d);else got(p,d)}});
 // while a world is being built the page is busy: silence then says nothing about the phone
 let tick=performance.now();setInterval(()=>{const now=performance.now(),late=now-tick;tick=now;if(late>1000)for(const p of P)p.at=Math.max(p.at,now-300);for(const p of[...P]){const q=now-p.at;if(q>600)p.v=zero;if(q>20000)quit(p);else{const s=o.state(),j=JSON.stringify(s);if(j!==p.sent||now-(p.last||0)>1000){p.sent=j;p.last=now;out(p,s)}}}},80);
  // only connected while the QR code is in sight, or a phone is: an open connection costs, and most visitors use no phone
 let seen=performance.now();for(const e of['pointermove','keydown','wheel','pointerdown'])addEventListener(e,()=>{seen=performance.now()},{passive:true});
 setInterval(()=>{const want=P.length||!document.hidden&&o.state().s==='menu'&&performance.now()-seen<6e5;if(want)link.resume();else if(!link.stop){link.pause();document.body.classList.remove('online')}},400);
 return{input:()=>last?last.v:zero,get code(){return code},get n(){return P.length}}}
