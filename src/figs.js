// Bodies built from measurements in a painting: every joint and every outline is a place in the picture plus a distance; sides and backs are modelled.
import{V,mix,clamp,ell,cap,hex}from'./util.js';
import{rowsBody,head}from'./dots.js';import*as S from'./street.js';
/* F, HZ: focal length and horizon in the coordinates of the paint box; EY: height of the eye; mask(name,u,v): does this place in the painting belong to the figure */
export function figures({F,HZ,EY,box:B,mask}){const CX=B.W/2;const out={};let own=null;
 // paint of the figure itself, never of what stands in front of it or behind it
 const soft=(x,y)=>{if(!own||!own.length)return B.soft(x,y);for(const q of[12,6]){const ok=(u,v)=>own.some(m=>mask(m,u,v)&&mask(m,u-q,v)&&mask(m,u+q,v)&&mask(m,u,v-q)&&mask(m,u,v+q));if(ok(x,y))return B.soft(x,y);for(let r=8;r<(q>6?45:90);r+=10)for(let i=0;i<8;i++){const a=i*.785+r,u=x+Math.cos(a)*r*1.2,v=y+Math.sin(a)*r;if(ok(u,v))return B.soft(u,v)}}return own.c||[.35,.3,.36]};
 class Fig{constructor(d,res){this.d=d;this.res=res;this.m=d/F;this.parts=[];this.lo=[1e9,1e9,1e9];this.hi=[-1e9,-1e9,-1e9];this.g=new S.Geo()}
  J(x,y,t=0){const d=this.d-t;y+=this.oy||0;return[(x-CX)/F*d,EY+(HZ-y)/F*d,-d]}
  px(p){const d=-p[2];return[CX+p[0]/d*F,HZ-(p[1]-EY)/d*F]}
  grow(p,r){for(let i=0;i<3;i++){this.lo[i]=Math.min(this.lo[i],p[i]-r-.03);this.hi[i]=Math.max(this.hi[i],p[i]+r+.03)}}
  col(c,x,y){return c&&c.cx?p=>soft(c.cl&&CX+p[0]/this.m<c.xm?c.cl:c.cx,clamp(HZ-(p[1]-EY)/this.m,c.y0||0,c.y1||1e4)): typeof c==='string'?hex(c):Array.isArray(c)&&c.length===2?B.mean(c[0]-5,c[1]-5,c[0]+5,c[1]+5):c}
  // outline: [y, left, right, half depth in m, middle in depth (m, towards the painter)]
  row(R,c,o={}){const m=this.m,Q=R.map(([y,l,r,b,t=0])=>[EY+(HZ-y)*m,(l-CX)*m,(r-CX)*m,b,-this.d+t]).sort((a,b)=>a[0]-b[0]);for(const q of Q){this.grow([q[1],q[0],q[4]],q[3]);this.grow([q[2],q[0],q[4]],q[3])}
   const top=EY+(HZ-(o.top||R[0][0]))*m,f=rowsBody(Q,o.pl&&{n:o.pl,a:o.pa,top}),ys=R.map(r=>r[0]),C=c==null?p=>{const y=clamp(HZ-(p[1]-EY)/m,ys[0]+3,ys[ys.length-1]-3);let i=0;while(i<R.length-2&&y>R[i+1][0])i++;const t=clamp((y-R[i][0])/(R[i+1][0]-R[i][0])),l=mix(R[i][1],R[i+1][1],t),r=mix(R[i][2],R[i+1][2],t),x=CX+p[0]/m,s=clamp((x-l)/(r-l||1),.2,.8);return soft(mix(l,r,s),y)}:this.col(c);
   this.parts.push({d:f,c:C,k:o.k??.03,pri:o.pri||0,kind:o.kind||0});return this}
  cap(a,b,ra,rb,c,o={}){const A=this.J(...a),Z=this.J(...b),m=this.m;this.grow(A,ra*m);this.grow(Z,rb*m);const ba=V.sub(Z,A),l=V.dot(ba,ba),C=c==null?p=>{const h=clamp(V.dot(V.sub(p,A),ba)/l);return soft(mix(a[0],b[0],h),mix(a[1],b[1],h))}:this.col(c);this.parts.push({d:cap(A,Z,ra*m,rb*m),c:C,k:o.k??.025,pri:o.pri||0,kind:o.kind||0});return this}
  ell(a,r,c,o={}){const A=this.J(...a),m=this.m,rr=[r[0]*m,r[1]*m,r[2]];this.grow(A,Math.max(...rr));this.parts.push({d:ell(A,rr,o.e),c:c==null?p=>{const q=this.px(p);return soft(clamp(q[0],a[0]-r[0]*.6,a[0]+r[0]*.6),clamp(q[1],a[1]-r[1]*.6,a[1]+r[1]*.6))}:this.col(c),k:o.k??.02,pri:o.pri||0,kind:o.kind||0});return this}
  head(a,h,yaw,o){head(this.g,{at:this.J(...a),h:h*this.m,yaw,...o,skin:this.col(o.skin),hair:this.col(o.hair)});return this}
  tube(a,b,ra,rb,c,o={}){this.g.tube(this.J(...a),this.J(...b),ra*this.m,rb*this.m,this.col(c),{n:6,...o});return this}
  line(P,r,c,o={}){for(let i=1;i<P.length;i++)this.tube(P[i-1],P[i],r,r,c,o);return this}
  // a hat: crown from its outline, brim as a flat round disc. brim: [y, left, right, half depth, tilt]
  hat(crown,brim,c,cb){this.row(crown,c,{k:.006,pri:.004});if(brim){const[y,l,r,b,tilt=0]=brim,m=this.m;this.ell([(l+r)/2,y],[(r-l)/2,.009/m,b],cb||c,{k:.006,pri:.003,e:tilt?[0,0,tilt]:undefined})}return this}
  brolly(tip,dir,R,H,c,hand,seed){this.g.stick='#3e3640';S.umbrella(this.g,this.J(...tip),dir,R,H,this.col(c),this.J(...hand),seed||0);return this}
  done(name,masks,o={}){own=masks;if(this.parts.length)this.g.sdf(this.parts,this.lo,this.hi,(this.res||Math.max(.014,.0032*this.d))*(this.d>5?1.7:this.d>4?1.2:1),.025);out[name]={...o,g:this.g,d:this.d,masks:masks||[name],foot:o.foot?this.J(...o.foot):null};return this}}
 return{fig:(d,r)=>new Fig(d,r),out}}
