/* Phones are held sideways here, always. Turned upright, or with rotation locked, the page draws itself a quarter turn, so that the phone is already held the way it is used inside a painting.
   Shared by the remote (phone.js) and by the site on a phone without a big screen (main.js). */
export function Sideways(el,on=true){const S={rot:false,w:innerWidth,h:innerHeight};
 S.fit=()=>{const a=innerWidth,b=innerHeight,s=el.style;S.rot=on&&b>a;S.w=S.rot?b:a;S.h=S.rot?a:b;if(on){s.position='absolute';s.left=s.top='0';s.right=s.bottom='auto';s.width=S.w+'px';s.height=S.h+'px';s.transformOrigin='0 0';s.transform=S.rot?`translateX(${a}px) rotate(90deg)`:'none';
  // the safe edges turn along: what was the top of the phone is now on the left
  const I=S.rot?['right','bottom','left','top']:['top','right','bottom','left'];['t','r','b','l'].forEach((k,i)=>s.setProperty('--'+k,`env(safe-area-inset-${I[i]},0px)`))}
  s.setProperty('--vw',S.w/100+'px');s.setProperty('--vh',S.h/100+'px');el.classList.toggle('rot',S.rot);return S};
 // where a finger is, in the turned page
 S.loc=e=>S.rot?[e.clientY,innerWidth-e.clientX]:[e.clientX,e.clientY];S.fit();addEventListener('resize',S.fit);return S}
/* Two sticks: the left half walks, the right half looks. They appear under the thumb. */
export function Sticks({side,left,right,pad,ready=()=>true,changed=()=>{},buzz=()=>{}}){const RAD=64,st={L:{el:left},R:{el:right}},all=Object.values(st);for(const s of all){s.id=null;s.x=s.y=0;s.knob=s.el.firstElementChild}
 const place=s=>{s.el.style.left=s.x0+'px';s.el.style.top=s.y0+'px'},move=(s,x,y)=>{let dx=(x-s.x0)/RAD,dy=(y-s.y0)/RAD,l=Math.hypot(dx,dy);if(l>1){dx/=l;dy/=l;if(l>1.5){s.x0+=dx*(l-1.5)*RAD;s.y0+=dy*(l-1.5)*RAD;place(s)}l=1}s.knob.style.transform=`translate(${dx*RAD}px,${dy*RAD}px)`;const k=l<.1?0:Math.pow((l-.1)/.9,1.35)/l;s.x=Math.round(dx*k*100)/100;s.y=Math.round(dy*k*100)/100;changed()};
 pad.addEventListener('pointerdown',e=>{if(!ready(e)||e.target.closest('button'))return;(e.cancelable&&e.preventDefault());const[x,y]=side.loc(e),s=x<side.w/2?st.L:st.R;if(s.id!=null)return;s.id=e.pointerId;s.x0=x;s.y0=y;place(s);s.el.classList.add('on');buzz(8);move(s,x,y)});
 addEventListener('pointermove',e=>{for(const s of all)if(s.id===e.pointerId)move(s,...side.loc(e))});
 const free=s=>{s.id=null;s.x=s.y=0;s.knob.style.transform='';s.el.classList.remove('on');s.el.style.left=s.el.style.top='';changed()},up=e=>{for(const s of all)if(s.id===e.pointerId)free(s)};addEventListener('pointerup',up);addEventListener('pointercancel',up);
 return{L:st.L,R:st.R,get on(){return st.L.id!=null||st.R.id!=null},stop(){for(const s of all)if(s.id!=null)free(s)}}}
// without the bars of the browser, where the phone allows it
export const full=()=>{try{const d=document.documentElement,r=!document.fullscreenElement&&d.requestFullscreen&&d.requestFullscreen({navigationUI:'hide'});r&&r.then(()=>screen.orientation&&screen.orientation.lock&&screen.orientation.lock('landscape').catch(()=>{})).catch(()=>{})}catch(e){}};
