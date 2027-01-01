"""The milk jug: where it is, which way it points, and its distance function. Measured: mouth, belly and handle in the painting"""
import numpy as np
from geo import *
unit=lambda v:np.asarray(v,float)/np.linalg.norm(v)
DJ=2.0
M=P(639,1171,DJ);B=P(676,1197,DJ+.088);A=unit(M-B)           # middle of the mouth, of the belly, axis from base to mouth
up=np.array([-.12,1,0]);N=unit(up-A*(up@A));S=np.cross(N,A)      # handle side, and sideways
# profile: distance behind the mouth, radius (m)
PROF=np.array([[0,.0472],[.006,.0455],[.014,.0425],[.028,.0415],[.042,.0455],[.060,.0570],[.078,.0645],[.095,.0672],[.112,.0655],[.130,.0590],[.148,.0495],[.162,.0425],[.168,.0400]])
K=DJ/2.08
PROF=PROF*K
# handle: distance behind the mouth, height above the axis
HAN=np.array([[.008,.043],[.009,.053],[.015,.0625],[.030,.0710],[.050,.0775],[.072,.0800],[.090,.0760],[.103,.0655]])
HAN=HAN*K
HP=np.array([M-A*b+N*h for b,h in HAN])
def sdf(p):
    """metres to jug or handle"""
    p=np.atleast_2d(p);q=p-M;b=-(q@A);r=np.linalg.norm(q+np.outer(b,A),axis=1);a=PROF[:-1];c=PROF[1:]-a;w=np.stack([b,r],1)
    t=np.clip(((w[:,None]-a)*c).sum(2)/(c*c).sum(1),0,1);d=np.linalg.norm(w[:,None]-a-t[...,None]*c,axis=2).min(1)
    R=np.interp(b,PROF[:,0],PROF[:,1]);ins=(b>0)&(b<PROF[-1,0])&(r<R);body=np.where(ins,-d,d)
    a=HP[:-1];c=HP[1:]-a;t=np.clip(((p[:,None]-a)*c).sum(2)/(c*c).sum(1),0,1);h=np.linalg.norm(p[:,None]-a-t[...,None]*c,axis=2).min(1)-.0072
    return body,h
