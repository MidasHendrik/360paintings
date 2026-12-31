// random, noise, vectors, distance shapes, and turning a distance shape into a mesh
export const RNG=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
export const clamp=(x,a=0,b=1)=>x<a?a:x>b?b:x,mix=(a,b,t)=>a+(b-a)*t,smooth=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)};
const H=(x,y,z)=>{let h=Math.imul(x,374761393)+Math.imul(y,668265263)+Math.imul(z,2147483647-1274126177)|0;h=Math.imul(h^h>>>13,1274126177);return((h^h>>>16)>>>0)/4294967296};
export function noise(x,y,z=0){const X=Math.floor(x),Y=Math.floor(y),Z=Math.floor(z);let u=x-X,v=y-Y,w=z-Z;u=u*u*(3-2*u);v=v*v*(3-2*v);w=w*w*(3-2*w);
 return mix(mix(mix(H(X,Y,Z),H(X+1,Y,Z),u),mix(H(X,Y+1,Z),H(X+1,Y+1,Z),u),v),mix(mix(H(X,Y,Z+1),H(X+1,Y,Z+1),u),mix(H(X,Y+1,Z+1),H(X+1,Y+1,Z+1),u),v),w)*2-1}
export const fbm=(x,y,z=0)=>noise(x,y,z)*.6+noise(x*2.1+7,y*2.1,z*2.1)*.3+noise(x*4.3,y*4.3+3,z*4.3)*.15;
export const V={add:(a,b,s=1)=>[a[0]+b[0]*s,a[1]+b[1]*s,a[2]+b[2]*s],sub:(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],dot:(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],
 cross:(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],len:a=>Math.hypot(a[0],a[1],a[2]),norm:a=>{const l=Math.hypot(a[0],a[1],a[2])||1;return[a[0]/l,a[1]/l,a[2]/l]},mix:(a,b,t)=>[mix(a[0],b[0],t),mix(a[1],b[1],t),mix(a[2],b[2],t)]};
export const hex=h=>{const n=parseInt(h.slice(1),16);return[(n>>16)/255,(n>>8&255)/255,(n&255)/255]};
export const pal=s=>s.trim().split(/\s+/).map(hex);
export const pick=(a,r)=>a[Math.min(a.length-1,Math.floor(r*a.length))];

// ---- distance shapes. A part is {d(p), c: colour, a: how much the dots differ, k: softness of the join}
export const ball=(c,r)=>{const[x,y,z]=c;return p=>Math.hypot(p[0]-x,p[1]-y,p[2]-z)-r};
// ellipsoid, optionally rotated by (yaw, pitch, roll)
export function rot(e){const[a,b,c]=e,ca=Math.cos(a),sa=Math.sin(a),cb=Math.cos(b),sb=Math.sin(b),cc=Math.cos(c),sc=Math.sin(c);return[[ca*cc+sa*sb*sc,cb*sc,-sa*cc+ca*sb*sc],[-ca*sc+sa*sb*cc,cb*cc,sa*sc+ca*sb*cc],[sa*cb,-sb,ca*cb]]}
export const ell=(c,r,e)=>{const m=e&&rot(e);return p=>{let x=p[0]-c[0],y=p[1]-c[1],z=p[2]-c[2];if(m){const q=[x,y,z];x=V.dot(m[0],q);y=V.dot(m[1],q);z=V.dot(m[2],q)}
 const k0=Math.hypot(x/r[0],y/r[1],z/r[2]),k1=Math.hypot(x/(r[0]*r[0]),y/(r[1]*r[1]),z/(r[2]*r[2]));return k1<1e-9?-Math.min(...r):k0*(k0-1)/k1}};
export const cap=(a,b,ra,rb=ra)=>{const ba=V.sub(b,a),l=V.dot(ba,ba);return p=>{const x=p[0]-a[0],y=p[1]-a[1],z=p[2]-a[2],h=clamp((x*ba[0]+y*ba[1]+z*ba[2])/l);return Math.hypot(x-ba[0]*h,y-ba[1]*h,z-ba[2]*h)-ra-(rb-ra)*h}};
export const box=(c,r,rd=0,e)=>{const m=e&&rot(e);return p=>{let q=V.sub(p,c);if(m)q=[V.dot(m[0],q),V.dot(m[1],q),V.dot(m[2],q)];const x=Math.abs(q[0])-r[0]+rd,y=Math.abs(q[1])-r[1]+rd,z=Math.abs(q[2])-r[2]+rd;return Math.hypot(Math.max(x,0),Math.max(y,0),Math.max(z,0))+Math.min(Math.max(x,y,z),0)-rd}};
const smin=(a,b,k)=>{const h=Math.max(k-Math.abs(a-b),0)/k;return Math.min(a,b)-h*h*k*.25};
export function shape(parts,k=.04){const f=p=>{let d=1e9;for(const q of parts)d=smin(d,q.d(p),q.k||k);return d};
 f.parts=parts;f.at=p=>{let b=1e9,r=parts[0];for(const q of parts){const d=q.d(p)-(q.pri||0);if(d<b){b=d;r=q}}return r};
 f.grad=(p,e=.004)=>V.norm([f([p[0]+e,p[1],p[2]])-f([p[0]-e,p[1],p[2]]),f([p[0],p[1]+e,p[2]])-f([p[0],p[1]-e,p[2]]),f([p[0],p[1],p[2]+e])-f([p[0],p[1],p[2]-e])]);return f}
// surface nets: one point per cell that the surface passes through
export function mesh(f,lo,hi,s,fast){const n=[0,1,2].map(i=>Math.ceil((hi[i]-lo[i])/s)+1),[X,Y,Z]=n,g=new Float32Array(X*Y*Z),id=(x,y,z)=>x+X*(y+Y*z);
 // fast: look per block of 4 first, and skip blocks far from the surface
 if(fast){const B=4,far=B*s*.87*1.5;for(let z=0;z<Z;z+=B)for(let y=0;y<Y;y+=B)for(let x=0;x<X;x+=B){const d=f([lo[0]+(x+1.5)*s,lo[1]+(y+1.5)*s,lo[2]+(z+1.5)*s]),sk=Math.abs(d)>far;for(let k=z;k<Math.min(Z,z+B);k++)for(let j=y;j<Math.min(Y,y+B);j++)for(let i=x;i<Math.min(X,x+B);i++)g[id(i,j,k)]=sk?d:f([lo[0]+i*s,lo[1]+j*s,lo[2]+k*s])}}else
 for(let z=0;z<Z;z++)for(let y=0;y<Y;y++)for(let x=0;x<X;x++)g[id(x,y,z)]=f([lo[0]+x*s,lo[1]+y*s,lo[2]+z*s]);
 const pos=[],idx=[],map=new Int32Array(X*Y*Z).fill(-1);
 for(let z=0;z<Z-1;z++)for(let y=0;y<Y-1;y++)for(let x=0;x<X-1;x++){let c=0,a=[0,0,0],m=0;const v=[];for(let i=0;i<8;i++){v[i]=g[id(x+(i&1),y+(i>>1&1),z+(i>>2))];if(v[i]<0)m|=1<<i}if(!m||m===255)continue;
  for(let i=0;i<8;i++)for(const b of[1,2,4]){if(i&b)continue;const j=i|b;if((v[i]<0)===(v[j]<0))continue;const t=v[i]/(v[i]-v[j]);a[0]+=(i&1)+(b===1?t:0);a[1]+=(i>>1&1)+(b===2?t:0);a[2]+=(i>>2)+(b===4?t:0);c++}
  map[id(x,y,z)]=pos.length/3;pos.push(lo[0]+(x+a[0]/c)*s,lo[1]+(y+a[1]/c)*s,lo[2]+(z+a[2]/c)*s)}
 const quad=(a,b,c,d,fl)=>{if(a<0||b<0||c<0||d<0)return;fl?idx.push(a,c,b,a,d,c):idx.push(a,b,c,a,c,d)};
 for(let z=1;z<Z-1;z++)for(let y=1;y<Y-1;y++)for(let x=1;x<X-1;x++){const o=g[id(x,y,z)]<0;
  if(o!==g[id(x+1,y,z)]<0)quad(map[id(x,y-1,z-1)],map[id(x,y,z-1)],map[id(x,y,z)],map[id(x,y-1,z)],!o);
  if(o!==g[id(x,y+1,z)]<0)quad(map[id(x-1,y,z-1)],map[id(x-1,y,z)],map[id(x,y,z)],map[id(x,y,z-1)],!o);
  if(o!==g[id(x,y,z+1)]<0)quad(map[id(x-1,y-1,z)],map[id(x,y-1,z)],map[id(x,y,z)],map[id(x-1,y,z)],!o)}
 return{pos:new Float32Array(pos),idx}}
// n random points spread evenly over a mesh
export function scatter(m,n,rnd){const{pos,idx}=m,T=idx.length/3,cum=new Float32Array(T);let sum=0;const P=i=>[pos[i*3],pos[i*3+1],pos[i*3+2]];
 for(let t=0;t<T;t++){const a=P(idx[t*3]),b=P(idx[t*3+1]),c=P(idx[t*3+2]);sum+=V.len(V.cross(V.sub(b,a),V.sub(c,a)))/2;cum[t]=sum}
 const out=[];for(let i=0;i<n;i++){const r=rnd()*sum;let l=0,h=T-1;while(l<h){const k=l+h>>1;cum[k]<r?l=k+1:h=k}const a=P(idx[l*3]),b=P(idx[l*3+1]),c=P(idx[l*3+2]);let u=rnd(),v=rnd();if(u+v>1){u=1-u;v=1-v}out.push(V.add(V.add(a,V.sub(b,a),u),V.sub(c,a),v))}out.area=sum;return out}
export const areaOf=m=>scatter(m,0,()=>0).area;
