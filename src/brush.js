// Broad digital brushwork for painters who work with the whole brush. Every stroke has its own place on the thing itself, takes ONE colour there, and keeps it:
// nothing of it depends on where the visitor stands, so nothing changes or slides when he moves. Hairs of the brush, a ragged end, and a ridge of paint along the side.
export const BRUSH=/*glsl*/`
uvec3 pcg3(uvec3 v){v=v*1664525u+1013904223u;v.x+=v.y*v.z;v.y+=v.z*v.x;v.z+=v.x*v.y;v^=v>>16u;v.x+=v.y*v.z;v.y+=v.z*v.x;v.z+=v.x*v.y;return v;}
void hh(ivec3 c,int k,out vec3 a,out vec3 b){uvec3 v=pcg3(uvec3(c*3+ivec3(k*7919+5,k*104729,k*1299721))+uvec3(1u<<20u));a=vec3(v&65535u)/65535.;b=vec3(v>>16u)/65535.;}
struct Dab{float on;vec2 uv;vec3 c;vec3 r;};/* covers?, place in the stroke (-1..1), middle of the stroke, three chances */
// how much paint lies here: full in the middle, dry at the end, where the hairs run out one by one
float load(Dab q){float h=vn(vec2(q.uv.y*6.+q.r.x*91.,q.uv.x*.9+q.r.y*37.));float e=1.-pow(abs(q.uv.y),4.),f=1.-pow(abs(q.uv.x),5.);return smoothstep(0.,.14,min(e,f)-.62*h*smoothstep(.15,1.,q.uv.x));}
// hairs and ridge: a little lighter and darker, lit from the upper left
vec3 bristle(vec3 c,Dab q,vec2 l,float k){float a=q.uv.x*1.1+q.r.y*37.,y=q.uv.y*7.+q.r.x*91.,h=vn(vec2(y,a)),g=vn(vec2(y+.45,a)),f=vn(vec2(y*2.7,a*2.)),s=smoothstep(.62,.95,abs(q.uv.y))*sign(q.uv.y);return c*(1.+k*((h-.5)*.20+(f-.5)*.10+((h-g)*.55+s*.10)*l.y));}
// flat: p in the plane of the ground, a hill or the sky. s: length of a cell, as: how narrow, turn: how far strokes may turn
int uWrap=0;/* round a full circle the cells begin again */
Dab dab2(vec2 p,float s,float as,float turn,float lean,int lay){vec2 g=vec2(s,s*as);ivec2 b=ivec2(floor(p/g));Dab o;o.on=0.;float best=-1.;for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){ivec2 c=b+ivec2(i,j);vec3 h,k;hh(ivec3(uWrap>0?(c.x%uWrap+uWrap)%uWrap:c.x,c.y,lay),lay,h,k);vec2 m=(vec2(c)+.5+(h.xy-.5)*vec2(.9,.8))*g,d=p-m;float t=lean+(h.z-.5)*turn,ct=cos(t),st=sin(t);vec2 u=vec2(d.x*ct+d.y*st,d.y*ct-d.x*st)/vec2(s*.80*(.75+.45*k.x),s*as*.95*(.7+.5*k.y));u.y+=(k.x-.5)*.5*(u.x*u.x-.3);if(abs(u.x)<1.&&abs(u.y)<1.&&k.z>best){Dab q;q.uv=u;q.r=vec3(h.x,k.y,h.z);q.on=1.;if(load(q)>.5){best=k.z;q.c=vec3(m,0.);o=q;o.r=vec3(h.x,k.y,k.z);}}}return o;}
// on a body: n the skin, d where the brush goes
Dab dab3(vec3 p,vec3 n,vec3 d,float s,float an,float turn,int lay){vec3 q=p/s,e=cross(n,d);ivec3 b=ivec3(floor(q-.5));Dab o;o.on=0.;float best=-1.;for(int k=0;k<8;k++)for(int j=0;j<2;j++){ivec3 c=b+ivec3(k&1,k>>1&1,k>>2&1);vec3 h,g;hh(c,lay*6+j,h,g);vec3 m=vec3(c)+.5+(h-.5)*.95,w=q-m;float t=(g.z-.5)*turn,ct=cos(t),st=sin(t);vec3 dd=d*ct+e*st,ee=e*ct-d*st;vec2 u=vec2(dot(w,dd)/(.66*(.75+.45*g.x)),dot(w,ee)*an/(.66*(.7+.55*g.y)));u.y+=(g.x-.5)*.5*(u.x*u.x-.3);if(abs(u.x)<1.&&abs(u.y)<1.&&abs(dot(w,n))<.62&&g.y+float(j)*.01>best){Dab r;r.uv=u;r.r=vec3(h.x,g.y,h.z);r.on=1.;if(load(r)>.5){best=g.y+float(j)*.01;r.c=m*s;o=r;o.r=vec3(h.x,g.x,h.z);}}}return o;}
`;
