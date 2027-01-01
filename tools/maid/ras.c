#include <math.h>
#include <string.h>
#include <stdlib.h>
/* fills attributes of triangles in the picture. P: screen x,y (and 1/z when persp) per vertex; A: k attributes per vertex */
void ras(const float*P,const float*A,int k,const int*T,int nt,const int*id,int W,int H,float*Z,float*out,int*oid,int persp){
 for(int t=0;t<nt;t++){const float*a=P+3*T[3*t],*b=P+3*T[3*t+1],*c=P+3*T[3*t+2];float ar=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);if(fabsf(ar)<1e-9f)continue;
  if(persp&&(a[2]<=0||b[2]<=0||c[2]<=0))continue;
  int x0=(int)floorf(fminf(a[0],fminf(b[0],c[0]))),x1=(int)ceilf(fmaxf(a[0],fmaxf(b[0],c[0]))),y0=(int)floorf(fminf(a[1],fminf(b[1],c[1]))),y1=(int)ceilf(fmaxf(a[1],fmaxf(b[1],c[1])));if(x0<0)x0=0;if(y0<0)y0=0;if(x1>=W)x1=W-1;if(y1>=H)y1=H-1;
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float px=x+.5f,py=y+.5f;float u=((b[0]-px)*(c[1]-py)-(b[1]-py)*(c[0]-px))/ar,v=((c[0]-px)*(a[1]-py)-(c[1]-py)*(a[0]-px))/ar,w=1-u-v;float e=persp?-1e-5f:-1e-4f;if(u<e||v<e||w<e)continue;
   float z=persp?u*a[2]+v*b[2]+w*c[2]:1;int i=y*W+x;if(persp){if(z<=Z[i])continue;Z[i]=z;u*=a[2]/z;v*=b[2]/z;w*=c[2]/z;}else if(Z[i]>0)continue;else Z[i]=1;
   if(oid)oid[i]=id[t];for(int j=0;j<k;j++)out[i*k+j]=u*A[k*T[3*t]+j]+v*A[k*T[3*t+1]+j]+w*A[k*T[3*t+2]+j];}}}
