"""Bathers at Asnières: collects the people and things and packs them (public/world/bathers.bin)"""
import numpy as np,pickle,json,cv2,sys,os
from pack import *
import cast_bathers as C
H=os.path.dirname(os.path.abspath(__file__));IMG=cv2.imread(H+'/../../public/paintings/seurat.jpg');SUN=(.45,.75,.36);CAM=(C.F,C.HZ,C.EY,C.CX)
SK=dict(boy='skin',redhat='pale',backboy='pale',hatman='tan',lying='pale',man1='tan',man2='tan');N=dict(boy=36000,redhat=30000,backboy=24000,hatman=36000,lying=38000,man1=14000,man2=14000)
RE=dict(man1={'white':'flannel','boot':'boot'},man2={'blue':'navy'})
def people(names=None):
    O={}
    for n in names or SK:
        P=pickle.load(open(f'/home/claude/ppl/b_{n}.pkl','rb'))
        for p in P:
            if p.name in('eye',):p.m=SK[n]
            elif p.name=='lash':p.m='hair';p.T[:]=.75
            elif p.m=='skin':p.m=SK[n]
            p.m=RE.get(n,{}).get(p.m,p.m)
        V=np.vstack([p.V for p in P]);low=np.percentile(V[:,1],.2);O[n]=dict(pieces=P,n=N[n],ground=None if n in('redhat','backboy') else ((V[:,0].mean(),low,V[:,2].mean()),(0,1,0)))
    return O
if __name__=='__main__':
    SATS=dict(skin=1.05,pale=.95,tan=1.,white=.7,linen=.8,flannel=.8,straw=.85,straw2=.85,trousers=.9,boot=.9,hat=1.2,hair=1.5,blond=1.3,trunks=1.25,orange=1.15,blue=1.4,dog=1.1)
    cards={n:card(IMG,b,sat=SATS.get(n,1.2)) for n,b in json.load(open(H+'/bathers_cards.json')).items()};O=people(sys.argv[1:] or None)
    try:
        import things_bathers;A=things_bathers.all_()
        for o in A.values():
            for p in o['pieces']:
                if p.name=='lash':p.m='hair';p.T[:]=.75
                p.m={'eye':'tan','skin':'tan'}.get(p.m,p.m)
        O.update(A)
    except ImportError:pass
    for n in('boy','redhat','backboy','hatman','lying','man1','man2','gent','lady','dog','clothes','ferry','skiff'):O[n]['small']={'ferry':14000,'skiff':5000}.get(n,3600)
    LIFT=dict(trunks=.94,white=.955)
    for n,q in dict(boy=(-.82,.55,.12),hatman=(.38,.86,.30),redhat=(.35,.72,.55),backboy=(-.25,.80,.50),lying=(.18,.90,.36)).items():O[n]['sun']=q
    for k,v in LIFT.items():cards[k]=np.clip(cards[k]*v,0,1)
    build(O,cards,SUN,CAM,H+'/../../public/world/bathers.bin',gain=dict(skin=.5,pale=.5,tan=.5,white=.55,linen=.6,flannel=.6,trousers=.4,dark=.4,boot=.5,hat2=.5,hair=1.2,straw=.7,straw2=.7))
