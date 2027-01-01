"""Lays every surface out flat on two sheets of 2048 points, the parts people look at largest"""
import numpy as np,pickle,xatlas,time,sys
WD='/home/claude/milk/w/'
SC=dict(skin=1.55,jacket=.98,cap=1.15,collar=1.1,greenL=.98,cuffL=1.,greenR=.95,cuffR=.95,redskirt=.42,blue=.82,blueroll=.85,bluestring=.6,shoes=.35,jug=1.25,pan=1.1,milk=.8,loaf=1.25,breads=1.2,basket=1.05,basketrim=.8,basketloop=.8,basketcloth=.8,tankard=1.15,pewter=1.,table=.80,towel=1.1,hangbasket=.62,hangrim=.5,pail=.75,wood=.45,wood2=.18,lead=.25,glass=.2,tiles=.62,stove=.62,stoveholes=.5,firepot=.6,ash=.4,stick=.5,dark=.5,pictureframe=.35,picture=.25)
SC.update(dict(wallB=.62,floor=.24,wallL=.40,wallR=.13,wallF=.13,ceiling=.10,beams=.12,tiles2=.3,yardwall=.13,yardfloor=.13,houseback=.10,fronts0=.04,fronts1=.04,fronts2=.04,fronts3=.04,gables0=.035,gables1=.035,gables2=.035,gables3=.035,gables=.035,roofs=.03,street=.03,canal=.012,quay=.02,neighbours=.05,treetops=.06,trees=.05,cat=.75,henbody=.6,henhead=.7,hencomb=.6,henlegs=.4,hood=.16,soot=.08,hearth=.26,hearthbrick=.35,mantel=.25,leaves=.16,panes=.05,sashes=.05,shutters=.05,chimneys=.04,bridge=.035,boat=.08,coping=.10,gate=.14,pump=.25,door=.25,wash0=.18,wash1=.18,wash2=.18,wash3=.18,vine=.12,line=.1,embers=.25,ashes=.15,chain=.2,cloak=.25,chest=.34,bench=.34,cabbage=.45,barrel=.30,shelf=.6,jars=.5,bowl=.6,apples=.6,chair=.4,tub=.2,wash=.25,pots=.2,yardbench=.15,pumpwater=.2,broom=.25,doorframe=.25,easel=.3,canvasback=.2))
def atlas(S,names,res=2048,pad=3):
    at=xatlas.Atlas();t=time.time()
    for n in names:V,T,_=S[n][:3];at.add_mesh((V*SC.get(n,.7)*1000).astype(np.float32),T.astype(np.uint32))
    co=xatlas.ChartOptions();co.max_iterations=2;co.max_cost=3.;co.normal_deviation_weight=1.6;po=xatlas.PackOptions();po.resolution=res;po.padding=pad;po.bilinear=True;po.create_image=False
    lo,hi=.2,2.5;tp=None
    at.generate(co,po);print('first',at.width,at.height,at.atlas_count,round(at.texels_per_unit,3),'use',at.utilization,round(time.time()-t))
    return at
if __name__=='__main__':
    D=pickle.load(open(WD+'scene.pkl','rb'));out={}
    for g in('her','things','shell','rest'):
        S=D[g];names=list(S);at=atlas(S,names,res=dict(shell=2800,rest=2700,things=2600).get(g,2300));U={}
        for i,n in enumerate(names):m,idx,uv=at[i];U[n]=(m.astype(np.int32),idx.astype(np.int32),uv.astype(np.float32))
        out[g]=dict(names=names,U=U,w=at.width,h=at.height,tpu=at.texels_per_unit);print(g,'charts',at.chart_count,'points',sum(len(u[0]) for u in U.values()))
    pickle.dump(out,open(WD+'uv.pkl','wb'))
