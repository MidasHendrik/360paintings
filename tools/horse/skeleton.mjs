/* One horse with the measures of a real one: 1.60 m at the withers, 1.62 m from the breast to the buttock, a head of .62 m.
   x forwards, y up, z to its right side, standing square. Posing only turns bones, so no bone ever changes its length.
   Source of the measures: the usual rules of horse conformation (height = length = 2.5 heads; depth of the chest just under half the height; croup as high as the withers;
   the back of the hind cannon bone straight under the point of the buttock; the front leg straight under the middle of the shoulder blade). */
import{add,sub,mul,norm,cross,dot,len,lerp,clamp}from'./body.mjs';
export const S0={ // joints, right side
 W:[-.40,1.50,.100],S:[-.035,1.080,.160],E:[-.262,.895,.150],N:[-.248,.480,.150],F:[-.252,.208,.150],G:[-.200,0,.152],
 H:[-1.42,1.270,.130],K:[-1.262,.945,.168],C:[-1.530,.588,.148],f:[-1.542,.215,.148],g:[-1.488,0,.152]};
export const NECK=[[-.12,1.28,0],[.06,1.53,0],[.19,1.73,0],[.285,1.90,0]],POLL=[.300,1.975,0],HEAD_D=norm([.60,-.80,0]),HEAD_U=norm([.80,.60,0]);
const rot=(v,k,a)=>{const c=Math.cos(a),s=Math.sin(a);return add(add(mul(v,c),cross(k,v),s),k,dot(k,v)*(1-c))};
export const turn=rot;
// where a part of the trunk is when the spine bends sideways by b (radians from buttock to breast)
const XC=-.85,LX=1.6;
/* pose: {bend, neck:[[lift,side]x3] per piece, in radians from standing, head:{D,U} or [nod,side,tilt], and per leg: {ab: outwards, a:[...]} turned forwards (+) or back (-) from standing:
   front [blade, upper arm, forearm, cannon, pastern], hind [thigh, gaskin, cannon, pastern]} */
export function pose(q={}){const b=(q.bend||0)/LX,Z=[0,0,1],Y=[0,1,0],X=[1,0,0];
 const ang=x=>b*(x-XC),spine=(x)=>Math.abs(b)<1e-5?[x,0]:[XC+Math.sin(ang(x))/b,(1-Math.cos(ang(x)))/b];
 const trunk=p=>{const[x,z]=spine(p[0]),a=ang(p[0]);return[x-Math.sin(a)*p[2],p[1],z+Math.cos(a)*p[2]]},dir=(v,x)=>{const a=ang(x);return[v[0]*Math.cos(a)-v[2]*Math.sin(a),v[1],v[0]*Math.sin(a)+v[2]*Math.cos(a)]};
 const legs={};
 for(const n of['fr','fl','hr','hl']){const z=n[1]==='r'?1:-1,front=n[0]==='f',L=q[n]||{},a=L.a||[],ab=L.ab||0,tw=L.tw||0;const m=p=>[p[0],p[1],p[2]*z],names=front?['W','S','E','N','F','G']:['H','K','C','f','g'],J0=names.map(k=>m(S0[k])),J=[trunk(J0[0])],R=[];let ax=ang(J0[0][0]);
  for(let i=0;i<names.length-1;i++){const t=a[i]||0,out=front&&i===0?0:ab,y=front&&i===0?0:tw;const M=v=>{v=rot(v,Z,t);if(y)v=rot(v,Y,-y*z);if(out)v=rot(v,X,-out*z);return dir(v,J0[0][0])};R.push(M);J.push(add(J[i],M(sub(J0[i+1],J0[i]))))}
  const at=(i,p)=>add(J[i],R[i](sub(m(p),J0[i])));legs[n]={J,J0,R,at,z,front,lift:L.lift||0}}
 // neck: three pieces, each turned in its own way; then the head
 const N=[trunk(NECK[0])],nq=q.neck||[[0,0],[0,0],[0,0]],T=[];for(let i=0;i<3;i++){const[l,s]=nq[i];let v=mul(sub(NECK[i+1],NECK[i]),q.nl||1);v=rot(v,Z,l);v=rot(v,Y,-s);v=dir(v,NECK[0][0]);T.push(norm(v));N.push(add(N[i],v))}
 const hq=q.head||[0,0,0];let D=rot(HEAD_D,Z,hq[0]),U=rot(HEAD_U,Z,hq[0]),O=rot(sub(POLL,NECK[3]),Z,hq[0]*.5+nq[2][0]*.5);if(hq[2]){U=rot(U,D,hq[2]);O=rot(O,D,hq[2]*.5)}const hs=hq[1];[D,U]=[D,U].map(v=>dir(rot(v,Y,-hs),NECK[0][0]));O=dir(rot(O,Y,-(hs*.5+nq[2][1]*.5)),NECK[0][0]);
 return{q,trunk,dir,ang,legs,neck:N,nT:T,poll:add(N[3],O),D,U}}
// the whole horse turned, sized and put on its place: {o:[x,y,z] of the middle of the trunk, yaw, pitch, roll, s}
export const MID=[-.80,1.25,0];
export function place(r){const{o,yaw=0,pitch=0,roll=0,s=1}=r,Z=[0,0,1],Y=[0,1,0],X=[1,0,0],R=v=>rot(rot(rot(v,X,roll),Z,pitch),Y,-yaw),I=v=>rot(rot(rot(v,Y,yaw),Z,-pitch),X,-roll);return{s,o,dir:R,inv:I,at:p=>add(o,R(sub(p,MID)),s)}}
