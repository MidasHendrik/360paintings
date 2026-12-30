/* Print: for pictures made of flat ink and lines. The picture is taken apart into layers (tools/stage_*.py):
   - sheets: every layer is a surface with its own distances. Every point stays on the line it had in the picture, so from the maker's spot the picture is exact
   - behind and beyond the sheets: own surfaces in the same inks (shaders that are given by the world)
   Same outside as World in engine.js and Stage in stage.js. */
import*as THREE from'three';import{clamp}from'./util.js';
THREE.ColorManagement.enabled=false;export{THREE};
export const tex=(i,wrap,near)=>{const t=new THREE.Texture(i);t.generateMipmaps=!near;t.minFilter=near?THREE.LinearFilter:THREE.LinearMipmapLinearFilter;t.anisotropy=8;t.wrapS=t.wrapT=wrap?THREE.RepeatWrapping:THREE.ClampToEdgeWrapping;t.needsUpdate=true;return t};
const V3=THREE.Vector3;
export const COMMON=/*glsl*/`precision highp float;precision highp sampler2D;
uniform float uTime,uLive,uDraw,uRun,uMove;uniform vec3 uSp,uWall;uniform vec4 uCamS;uniform vec2 uRes;
float h1(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
vec3 spot(vec3 p){vec3 r=p-uSp;float z=-r.z;return vec3(vec2(r.x/uCamS.y,r.y)/max(z,.01)/uCamS.x*.5+.5+vec2(0.,uCamS.z*.5),z);}
float atSpot(){return 1.-smoothstep(.12,.8,distance(cameraPosition,uSp));}
vec3 grow(vec3 c,vec3 s){float e=s.z<.05?1.4:min(1.4,length(max(abs(s.xy-.5)-.5,0.)));return e<=0.||uDraw>=3.?c:mix(uWall,c,smoothstep(.1,.35,uDraw-1.2*e+.3*(vn(s.xy*vec2(26.,9.))-.5)));}
float inside(vec3 s){return step(.02,s.z)*step(0.,s.x)*step(0.,s.y)*step(s.x,1.)*step(s.y,1.);}
`;
export class Print{
 constructor(R,o){this.R=R;this.o=o;this.scene=new THREE.Scene();this.t=0;this.anim=[];const u=v=>({value:v}),T=Math.tan(o.fov*Math.PI/360);
  this.U={uTime:u(0),uLive:u(1),uDraw:u(9),uRun:u(1),uMove:u(1),uSp:u(new V3(0,o.eye,0)),uWall:u(new V3()),uCamS:u(new THREE.Vector4(T,o.ratio,o.shift||0,0)),uRes:u(new THREE.Vector2(1,1)),uPlayer:u(new V3()),uPx:u(.001)}}
 mat(vs,fs,extra={},o={}){return new THREE.ShaderMaterial({glslVersion:THREE.GLSL3,vertexShader:vs,fragmentShader:fs,uniforms:{...this.U,...extra},side:THREE.DoubleSide,...o})}
 mesh(g,m,free){const o=new THREE.Mesh(g,m);o.frustumCulled=!!free;this.scene.add(o);return o}
 spot(){}photo(){}reset(){this.o.reset&&this.o.reset()}
 enter(t){const U=this.U,s=(a,b)=>{const x=clamp((t-a)/(b-a));return x*x*(3-2*x)};if(t>=6.2){U.uDraw.value=9;U.uRun.value=1;return 1}U.uDraw.value=t<.5?0:Math.min(2.98,.0001+(t-.5)*.5+Math.pow(clamp((t-1.8)/3.2),1.5)*1.9);U.uRun.value=s(2.6,5.4);return s(2.6,5)}
 update(cam,dt,px){this.t+=dt*(.45+.55*this.U.uLive.value);const U=this.U;U.uTime.value=this.t;U.uPx.value=px/6;this.R.getDrawingBufferSize(U.uRes.value);for(const f of this.anim)f(this.t,dt,cam)}
 render(cam){this.R.render(this.scene,cam)}
 dispose(){this.scene.traverse(o=>{o.geometry&&o.geometry.dispose();if(o.material){for(const k in o.material.uniforms){const v=o.material.uniforms[k].value;v&&v.isTexture&&v.dispose()}o.material.dispose()}})}
}
// layers with distances, from tools/stage_*.py. back: also the other side, as thick as given
export function sheet(q,P,o={}){const raw=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)),D=new Uint16Array(raw(q.d).buffer),T=raw(q.t),K=raw(q.m),{w,h,st}=q,on=i=>K[i>>3]>>(i&7)&1,n=w*h,two=q.tm>.05&&!o.front,pos=new Float32Array(n*(two?6:3)),uv=new Float32Array(n*(two?4:2)),fc=new Float32Array(n*(two?2:1)),ix=[];
 for(let f=0;f<(two?2:1);f++)for(let j=0;j<h;j++)for(let i=0;i<w;i++){const k=j*w+i,e=f*n+k,x=q.x+i*st,y=q.y+j*st,d=q.lo+D[k]/65535*(q.hi-q.lo)+(f?T[k]/255*q.tm:0);pos[e*3]=(x-500)/P.F*d;pos[e*3+1]=P.E+(P.HZ-y)/P.F*d;pos[e*3+2]=-d;uv[e*2]=x/1000;uv[e*2+1]=1-y/P.H;fc[e]=f}
 for(let f=0;f<(two?2:1);f++)for(let j=0;j<h-1;j++)for(let i=0;i<w-1;i++){const b=j*w+i,a=f*n+b;if(on(b)&&on(b+1)&&on(b+w)&&on(b+w+1))ix.push(a,a+w,a+1,a+1,a+w,a+w+1)}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(pos,3));g.setAttribute('uv',new THREE.BufferAttribute(uv,2));g.setAttribute('face',new THREE.BufferAttribute(fc,1));g.setIndex(ix);g.computeVertexNormals();g.grid={D,T,on,w,h,st,q};return g}
