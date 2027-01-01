"""Edges between two pieces, drawn in the picture where the model has them (a) and where he painted them (b): every point near moves along, by one or two centimetres, and stays as far from the eye as it was"""
import numpy as np
from geo import *
def dense(L,step=6.):
    L=np.array(L,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))];t=np.linspace(0,1,max(2,int(s[-1]/step)));return L,s/s[-1]
def warp(V,a,b,fall):
    a,b=np.array(a,float),np.array(b,float);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))];t=np.linspace(0,s[-1],max(2,int(s[-1]/6)));A=np.stack([np.interp(t,s,a[:,i]) for i in(0,1)],1);B=np.stack([np.interp(t,s,b[:,i]) for i in(0,1)],1);q=px(V);o=np.zeros_like(q)
    for i in range(0,len(q),4000):
        d2=((q[i:i+4000,None]-A[None])**2).sum(2);w=1/(d2+90)**2;o[i:i+4000]=(w@(B-A))/w.sum(1,keepdims=True)*np.exp(-np.maximum(np.sqrt(d2.min(1))-4,0)**2/fall**2)[:,None]
    V=V.copy();d=-V[:,2];V[:,0]+=o[:,0]/F*d;V[:,1]-=o[:,1]/F*d;return V
# piece(s), where it is, where it belongs, how far it is felt (points of the picture)
JOBS=[
 (('greenR',),[(820,825),(864,797),(892,789),(919,789),(912,850),(919,928),(909,994),(898,1039)],[(825,814),(848,802),(862,808),(873,820),(892,856),(905,925),(907,994),(900,1040)],75),
 (('cuffR',),[(684,976),(723,969),(762,978),(801,1004),(821,1032),(825,1057),(812,1082),(784,1090)],[(688,984),(728,979),(758,988),(782,1007),(796,1034),(795,1062),(785,1083),(772,1090)],45),
 (('blue',),[(973,1518),(1022,1565),(1050,1642),(1085,1680),(1119,1749),(1185,1792),(1246,1853),(1281,1870),(1312,1870),(1338,1826),(1369,1784),(1419,1745)],[(980,1524),(1020,1600),(1069,1665),(1092,1704),(1122,1753),(1177,1797),(1246,1865),(1285,1905),(1312,1922),(1338,1888),(1369,1838),(1412,1758)],120),
 (('blue','blueroll'),[(1354,1098),(1336,1130),(1334,1184),(1365,1217),(1382,1273),(1400,1340),(1410,1420)],[(1328,1110),(1318,1140),(1322,1186),(1343,1217),(1370,1273),(1392,1340),(1408,1420)],60),
 (('collar',),[(1014,656),(1028,689),(1053,708),(1084,714),(1120,708),(1162,686)],[(1028,652),(1038,670),(1052,689),(1083,700),(1116,696),(1156,679)],34),
 (('collar',),[(1000,695),(990,720),(1000,760)],[(1008,697),(984,735),(990,764)],22),
 (('jacket',),[(987,683),(1000,728),(998,744),(1020,764)],[(1009,692),(984,732),(976,750),(992,768)],34),
 (('jug',),[(563,1120),(563,1160),(573,1240),(600,1280),(640,1304)],[(560,1120),(557,1165),(566,1248),(592,1293),(630,1309)],34),
 (('basket','basketrim','basketloop'),[(69,1468),(88,1488),(135,1622),(230,1645),(330,1650),(430,1648),(530,1635),(600,1560),(637,1462)],[(112,1478),(118,1502),(152,1630),(240,1654),(330,1664),(430,1662),(524,1646),(594,1580),(622,1472)],60),
 (('basket','basketrim','basketloop'),[(120,1496),(200,1502),(304,1507),(420,1506),(520,1498),(600,1485)],[(134,1512),(208,1528),(304,1538),(420,1534),(520,1514),(603,1488)],20),
]
# this piece goes under that one where he painted that one: (lower, upper, outline of the upper in the painting, where it may act)
UNDER=[('greenR','jacket','jacket',(840,760,960,1060))]
def under(S):
    import cv2,parts,paint
    from scipy.ndimage import distance_transform_edt as edt,map_coordinates
    for lo,up,poly,(x0,y0,x1,y1) in UNDER:
        if lo not in S:continue
        Z,_,_=paint.view({up:S[up]});m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.array(getattr(parts,poly),np.int32)],1);d_=edt(m);V,T,*r=S[lo];V=np.asarray(V,float).copy();q=px(V);at=lambda a,o=1:map_coordinates(a,[np.clip(q[:,1]-.5,0,H-1),np.clip(q[:,0]-.5,0,W-1)],order=o);w=np.clip((at(d_)+1)/7,0,1)*(q[:,0]>x0)*(q[:,0]<x1)*(q[:,1]>y0)*(q[:,1]<y1);z=at(Z,0);d=-V[:,2];need=np.where(z>0,1/np.maximum(z,1e-4)+.006,0);nd=np.maximum(d,d+(need-d)*w);print('under',lo,'deepest',(nd-d).max().round(3),'points',(nd>d).sum());V*=1;k=nd/d;V[:,0]*=k;V[:,1]=E+(V[:,1]-E)*k;V[:,2]*=k;S[lo]=(V,T,*r)
def inside(S,a,b,gap=.006,reach=.05):
    """what is worn under something stays under it"""
    if a not in S:return
    import paint
    from scipy.spatial import cKDTree
    A=np.asarray(S[a][0],float).copy();B,Tb=S[b][:2];B=np.asarray(B,float);N=paint.normals(B,np.asarray(Tb));c=B.mean(0);rad=(B-c)*[1,0,1];
    if (N*rad).sum(1).mean()<0:N=-N
    for _ in range(3):
        d,i=cKDTree(B).query(A,k=6);n=N[i].mean(1);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9;h=((A-B[i].mean(1))*n).sum(1);side=np.linalg.norm(A-B[i].mean(1)-h[:,None]*n,axis=1);m=(d[:,0]<reach)&(h>-gap)&(h<.045)&(side<.02)&(np.abs(n[:,1])<.8);A[m]-=n[m]*(h[m]+gap)[:,None]
    print('inside',a,b,m.sum());S[a]=(A,*S[a][1:])
def run(S):
    for names,a,b,f in JOBS:
        for n in names:
            if n in S:V,T,*r=S[n];S[n]=(warp(np.asarray(V,float),a,b,f),T,*r)
    under(S)
    inside(S,'redskirt','blue');inside(S,'redskirt','blueroll')
