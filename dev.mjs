// Try it locally: node dev.mjs, then http://localhost:8123 on the computer. Phones on the same network use the address of the computer.
import http from 'node:http';import fs from 'node:fs';import {WebSocketServer} from 'ws';import {relay} from './lib/relay.js';
const T={html:'text/html',js:'text/javascript',png:'image/png',jpg:'image/jpeg',svg:'image/svg+xml',woff2:'font/woff2',mp4:'video/mp4'};
const s=http.createServer((q,r)=>{let p=new URL(q.url,'http://x').pathname;if(p==='/')p='/index.html';if(p==='/k')p='/k.html';if(!/^\/[\w./-]+$/.test(p)||p.includes('..')||!fs.existsSync('public'+p)){r.statusCode=404;return r.end()}
 const b=fs.readFileSync('public'+p),m=/bytes=(\d+)-(\d*)/.exec(q.headers.range||'');r.setHeader('content-type',T[p.split('.').pop()]||'text/plain');if(m){const e=m[2]?+m[2]:b.length-1;r.statusCode=206;r.setHeader('content-range',`bytes ${m[1]}-${e}/${b.length}`);return r.end(b.subarray(+m[1],e+1))}r.end(b)});
relay(new WebSocketServer({server:s,maxPayload:16384}));s.listen(+process.argv[2]||8123,()=>console.log('ready on port '+(process.argv[2]||8123)));
