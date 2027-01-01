"""A Sunday on La Grande Jatte: collects the people and things and packs them (public/world/jatte.bin).
Everybody is turned to where he looks in the painting, so that light, shade and the shadow on the grass are worked out for that place."""
import numpy as np,pickle,json,cv2,sys,os,trimesh
from pack import *
from scipy.spatial import cKDTree
H=os.path.dirname(os.path.abspath(__file__));IMG=cv2.imread(H+'/../../public/paintings/jatte.jpg');SUN=(-.62,.66,.28);h_=np.pi/2
# who: points, which way he looks (0 = at us), in the shade of the front strip or not, and his own colours
S='shade'
WHO=dict(lady=(44000,-h_,S,dict(skin='skinl',hair='hairn')),gentleman=(30000,-h_,S,dict(hair='hairn',skin='skinl',black='blackg',white='whiteblue',bag='brownskirt')),rower=(34000,-h_,S,dict(hair='hairn',skin='skinn',violet='trous',bag='blackm',blued='hat2')),gent_sit=(26000,-h_,'',dict(hair='hairn',skin='skinn',black='blackm',white='white')),sewing=(32000,-h_,S,dict(hair='hairn',skin='skinn',black='blackm',plumhat='hatm',lilac='hatm',white='whites')),
 girl_umb=(24000,-h_,'',dict(lilac='lilacskirt')),girl_flowers=(22000,-h_,'',dict(violetd='blackm',hair='blondd')),mother=(26000,0,'',dict(lilac='lilac')),child_white=(22000,0,'',{}),fisher=(22000,-h_,'',dict(maroon='maroonf',hair='hair')),sitter=(17000,-.95,'',dict(maroon='maroonf',violetd='blued',blondd='hairr')),oldlady=(17000,-h_*.9,'',dict(brownc='brownd')),nurse=(17000,np.pi,'',dict(redumb='red')),
 greylady=(14000,-2.5,'',dict(blondd='hairr')),strawlady=(14000,-1.9,'',dict(lilac='greyv')),kid=(8000,-2.6,'',dict(blued='lilacskirt',blondd='hairr')),trumpeter=(14000,h_,'',dict(brownc='coatr',blued='grey')),runner=(13000,h_*.9,'',dict(orange='orangef',whiteblue='white')),ladyumb=(13000,-h_,'',dict(blued='blued')),bluegirl=(10000,.1,'',{}),darklady=(9000,h_,'',dict(blued='blue2',hat2='blue2')),
 boysit=(10000,-h_,'',dict(blued='blue2')),tophat2=(10000,-h_,'',dict(violetd='blue2',hat2='blackm',black='blackg')),dancer_f=(11000,h_,'',{}),dancer_m=(11000,-h_,'',{}),soldier=(11000,np.pi,'',{}))
def rib_in(P):
    """the ribs of a sunshade lie under the cloth, not through it"""
    c=[p for p in P if p.name=='parasol'];st=[p for p in P if p.name=='stick']
    if not c:return
    V=np.vstack([p.V for p in c]);L=max((p for p in st),key=lambda p:np.ptp(p.V,0).max()).V;m=L.mean(0);ax=np.linalg.svd(L-m)[2][0];ax=ax if (V.mean(0)-m)@ax>0 else -ax
    o=L[np.argmax(L@ax)];hV=(V-o)@ax;rV=V-o-np.outer(hV,ax);t=cKDTree(rV)
    for p in P:
        if p.name!='rib':continue
        h=(p.V-o)@ax;r=p.V-o-np.outer(h,ax);d,k=t.query(r,k=6);lim=hV[k].min(1)-.005;p.V=p.V-np.outer(np.maximum(h-lim,0),ax)
def people():
    O={}
    for n,(k,yaw,sh,re) in WHO.items():
        P=pickle.load(open(f'/home/claude/ppl/j_{n}.pkl','rb'));R=trimesh.transformations.rotation_matrix(yaw,[0,1,0])[:3,:3];low=np.percentile(np.vstack([p.V for p in P if p.name in('trousers','coat','skirt','shoes','cape')])[:,1],.6);rib_in(P)
        for p in P:
            # he leaves a face almost blank: from some way off the eyes are no more than a soft shade
            near=n in('lady','gentleman','rower','gent_sit','sewing')
            if p.name=='eye':p.m='skin';p.T=p.T if near else .45*p.T+.50
            elif p.name=='skin' and not near:p.T=.45*p.T+.55
            elif p.name=='lash':p.m='hair' if near else 'skin';p.T[:]=.75 if near else .72
            p.m=re.get(p.m,'hairn' if p.m=='hair' else p.m);p.m={'dark':'blackm','dogeye':'dog'}.get(p.m,p.m);p.V=(p.V-[0,low if n in('boysit','tophat2','rower','gent_sit','darklady','oldlady','runner') else 0,0])@R.T;p.D=p.D@R.T
        O[n]=dict(pieces=P,n=k,foot=[0,0,0],small=3000,ground=((0,0,0),(0,1,0)),**({'shade':1} if sh else {}))
    return O
if __name__=='__main__':
    B=json.load(open(H+'/jatte_cards.json'));SATS=dict(white=.8,sail=.8,wall=.9,stone=.9,straw=.95,skin=1.05,skinn=1.05,skinl=1.);cards={n:card(IMG,b,sat=SATS.get(n,1.15)) for n,b in B.items()}
    # a patch in the painting always holds some of its neighbours: the darkest step may not fall out of its own colour, and skin stays skin
    lu=lambda c:c@np.array([.3,.59,.11])
    for n,c in cards.items():
        a,b=lu(c[0]).mean(),lu(c[1]).mean()
        if a<.72*b:c[0]=c[1]*.74
    for n,k in dict(redumb=.35,orangeumb=.5,rustumb=.6,red=.5,orangef=.6,skin=.5,skinn=.6,skinl=.7,barkd=.5,straw=.7).items():m=cards[n].mean(1,keepdims=True);cards[n]=m+(cards[n]-m)*k
    cards['barkd'][3:]=cards['barkd'][2:3]*np.array([1.12,1.24])[:,None,None]
    for n in('redumb','orangeumb','rustumb'):cards[n][0]=cards[n][1]*.88
    for n in('skin','skinn','skinl'):cards[n]=np.clip(cards[n]*[1.07,.99,.92],0,1)
    for n in('blueskirt','violet','trous','coatr','blued','maroon','blueumb','brownskirt','bark','barks','blackm','pink'):m=cards[n][:,1:2];cards[n]=m+(cards[n]-m)*.72
    cards['dogeye']=np.clip(cards['dog']*2.2+.05,0,1);cards['leafn']=cards['leaf']*.62;cards['tassel']=np.clip(cards['fan']*[1.18,1.02,1.06]+.06,0,1);cards['hairn']=np.clip(cards['hair']*[[[.52]],[[.56]],[[.58]],[[.60]],[[.66]]],0,1);cards['brick']=cards['cart'];cards['roof']=cards['cart'];cards['skinf']=cards['skin'];cards['pane']=cards['lilacskirt']
    O=people();import things_jatte;A=things_jatte.all_()
    for n,o in A.items():
        rib_in(o['pieces'])
        for p in o['pieces']:
            if p.name=='lash':p.m='hair';p.T[:]=.75
            p.m={'dark':'blackm','eye':'skinf','skin':'skinf','parasol':'sail'}.get(p.m,p.m)
            if p.m not in cards:print('no card for',p.m,n);p.m='grey'
    for p in A['bouquet']['pieces']:p.m='red' if p.m=='bouqr' else p.m
    for p in A['basket']['pieces']:p.m='tassel' if p.m=='whites' else p.m
    for n in('bdog','pug','monkey','fan','basket'):A[n]['shade']=1
    for n,k in dict(oak=5000,lean=4000,pole1=1500,pole2=1500,pole3=1500,eight=9000,punt=3000).items():A[n]['small']=k
    O.update(A);build(O,cards,SUN,None,H+'/../../public/world/jatte.bin',gain=dict(skin=.5,skinn=.6,skinl=.5,skinf=.5,white=.5,sail=.5,black=.6,blackm=.6,blackg=.6,dog=.35,hair=1.,hairn=.8,blueskirt=.75,violet=.8,wall=.5,stone=.5,house=.5,housew=.5,bark=1.2,barks=1.2,barkd=1.))
