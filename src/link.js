/* Connection shared by the screen and the phone: through the site's own relay, and directly between the two when the network allows. */
export function relayTo(hello,on){const o={ws:null,ok:false,stop:false,wait:300};
 const go=()=>{if(o.stop)return;const w=o.ws=new WebSocket((location.protocol==='https:'?'wss://':'ws://')+location.host+'/api/ws');let beat;
  w.onopen=()=>{o.wait=300;w.send(JSON.stringify(hello()));beat=setInterval(()=>{if(w.readyState===1)w.send('{"t":"ping"}')},15000)};
  w.onmessage=e=>{let m;try{m=JSON.parse(e.data)}catch(_){return}if(m.t!=='pong')on(m)};
  w.onclose=()=>{clearInterval(beat);o.ok=false;on({t:'closed'});if(!o.stop){setTimeout(go,o.wait);o.wait=Math.min(o.wait*1.8,4000)}};w.onerror=()=>{}};
 o.send=m=>{if(o.ws&&o.ws.readyState===1){o.ws.send(JSON.stringify(m));return true}return false};go();return o}
export const ICE={iceServers:[{urls:'stun:stun.l.google.com:19302'}]};
