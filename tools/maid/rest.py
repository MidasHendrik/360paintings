"""What the painter did not show: the rest of the kitchen with its hearth, his own easel, and the yard behind the door"""
import numpy as np,room,vol
from room import put,plane,box,lathe,tube,curve,lump,orient,XL,ZB,XR,ZF,YC,DOOR
from geo import *
from tubes import *
import dress
rg=np.random.default_rng(1660);R=lambda a,b:rg.uniform(a,b)
def rot(y,x=0,z=0):
    cy,sy,cx,sx,cz,sz=np.cos(y),np.sin(y),np.cos(x),np.sin(x),np.cos(z),np.sin(z);return np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
def blob(n,parts_,m,h=.008,k=.012,pad=.03):
    """soft union of round shapes: (centre, radii, rotation) or (a, b, ra, rb)"""
    lo=np.min([np.minimum(np.array(p[0])-max(np.max(p[1]),0) if len(p)==3 else np.minimum(p[0],p[1])-max(p[2],p[3]),9) for p in parts_],0)-pad;hi=np.max([np.array(p[0])+np.max(p[1]) if len(p)==3 else np.maximum(p[0],p[1])+max(p[2],p[3]) for p in parts_],0)+pad;g=vol.Grid(lo,hi,h);q=g.pts();D=None
    for p in parts_:
        if len(p)==3:e=(q-np.array(p[0]))@p[2];r=np.array(p[1]);l=np.linalg.norm(e/r,axis=1);d=l*(l-1)/(np.linalg.norm(e/r**2,axis=1)+1e-9)
        else:a,b,ra,rb=np.array(p[0],float),np.array(p[1],float),p[2],p[3];t=np.clip(((q-a)@(b-a))/((b-a)@(b-a)),0,1);d=np.linalg.norm(q-a-t[:,None]*(b-a),axis=1)-(ra+(rb-ra)*t)
        D=d if D is None else vol.smin(D,d,k)
    V,F_=g.surf(D.reshape(g.n));put(n,vol.relax(V,F_,4),F_,m)
I3=np.eye(3)
def hearth():
    x,z=XR,-2.05;w=.98;d=.80
    box('hearth',(x-d/2,.055,z),(d/2+.18,.055,w+.16),'stone',.14)
    for s in(-1,1):box('hearth',(x-d/2+.02,.90,z+s*(w-.02)),(d/2-.02,.80,.085),'white',.12);box('hearth',(x-d+.02,1.62,z+s*(w-.02)),(.10,.10,.10),'stone',.1)
    # back of the fire in old brick, soot above it
    nb=16
    for j in range(14):
        for i in range(8):
            o=(j%2)*.11;c=z-w+.16+i*.225+o
            if c<z+w-.14:box('hearthbrick',(x-.03,.145+j*.066,c),(.022+R(0,.004),.029,.104),'brick' if j<12 else 'soot',.2)
    plane('soot',(x-.008,.11,z-w+.08),(0,0,2*w-.16),(0,2.9,0),'soot',.2)
    # hood: a beam with a shelf, and the slope up to the ceiling
    box('mantel',(x-d/2-.03,1.79,z),(d/2+.10,.075,w+.13),'beam',.12);box('mantel',(x-d/2-.05,1.885,z),(d/2+.15,.018,w+.19),'beam',.12)
    AA=np.r_[.0025,.012,.03,np.linspace(.055,.239,9),np.linspace(.241,.759,22),np.linspace(.761,.945,9),.97,.988,.9975];G=np.zeros((20,len(AA),3))
    for i in range(20):
        t=i/19
        for j in range(len(AA)):
            dd=d*(1-.38*t);ww=w*(1-.22*t)
            a=AA[j]
            if a<.24:q=(x-dd*a/.24,z-ww)
            elif a<.76:q=(x-dd,z-ww+2*ww*(a-.24)/.52)
            else:q=(x-dd*(1-a)/.24,z+ww)
            G[i,j]=(q[0],1.90+t*(YC-1.90),q[1])
    V_,F_=dress.grid(G,False);put('hood',V_,[tuple(f)[::-1] for f in F_],'white')
    k=0
    for i in range(7):
        zz=z-w+.12+i*.29;r=R(.085,.12);c=np.array([x-.60,1.905+r*.98,zz]);m=['delft','pewter','delft','jug','delft','pewter','delft'][i]
        if m=='jug':lathe('shelf',(c[0]-.05,1.903,zz),[(.035,0),(.055,.03),(.062,.07),(.05,.12),(.032,.15),(.036,.175),(.030,.175)],'jug',28)
        else:lathe('shelf',c-[.02,0,0],[(.001,.012),(r*.62,.010),(r*.70,.002),(r,-.010),(r,-.014),(r*.66,-.003),(.001,.006)],m,40,ax=(-.94,.34,0))
    # fire: logs, embers, flames come from the world itself
    for i,(a,b,r) in enumerate([((-.42,.20,-.38),(-.30,.17,.36),.055),((-.58,.17,-.30),(-.50,.20,.34),.05),((-.48,.27,-.26),(-.40,.29,.28),.045),((-.36,.25,.05),(-.62,.33,-.05),.042)]):
        p,q=np.array(a)+[x,0,z],np.array(b)+[x,0,z];c=np.linspace(0,1,14)[:,None];l=p+(q-p)*c+np.stack([.008*np.sin(c[:,0]*9+i),.006*np.cos(c[:,0]*7+i),0*c[:,0]],1);tube('logs',l,r*(1+.08*np.sin(c[:,0]*21+i)),'soot',12)
    for i in range(46):q=(x-.45+R(-.16,.14),.13+R(0,.07),z+R(-.36,.36));lump('embers',q,(R(.015,.035),R(.012,.025),R(.015,.035)),'fire',100+i,.2,1,-.9)
    lump('ashes',(x-.46,.112,z),(.30,.05,.48),'ash',77,.15,3,-.2)
    for s in(-1,1):tube('iron',curve([(x-.18,.13,z+s*.30),(x-.5,.13,z+s*.30),(x-.72,.14,z+s*.30),(x-.74,.30,z+s*.30),(x-.735,.42,z+s*.30)],24),.014,'iron',8);lathe('iron',(x-.735,.42,z+s*.30),[(.001,.05),(.018,.042),(.024,.024),(.018,.006),(.010,0)],'iron',12)
    # the pot on its chain
    c=(x-.46,.62,z+.06);lathe('kettle',c,[(.001,0),(.09,.008),(.135,.05),(.15,.10),(.145,.15),(.125,.185),(.128,.20),(.134,.205),(.126,.207),(.115,.19),(.115,.17),(.001,.165)],'iron',44);a=np.linspace(0,np.pi,26);tube('kettle',np.stack([0*a+c[0],c[1]+.18+.16*np.sin(a),c[2]+.13*np.cos(a)],1),.006,'iron',7)
    for i in range(38):y=c[1]+.345+i*.034;t=np.linspace(0,2*np.pi,11);o=(i%2);p=np.stack([c[0]+(.010*np.cos(t) if o else 0*t),y+.020*np.sin(t),c[2]+(0*t if o else .010*np.cos(t))],1);tube('chain',p,.0035,'iron',5)
    for i,(zz,l) in enumerate([(z+.80,.9),(z+.74,.75)]):tube('iron',[(x-.10,.12,zz),(x-.05,.12+l,zz+.03)],.008,'iron',6)
def cat():
    """asleep on the warm stones"""
    o=np.array([XR-1.12,.110,-1.42]);a=rot(.5);P_=lambda *p:o+a@np.array(p);B=[(P_(0,.075,0),(.155,.078,.115),a),(P_(.06,.088,.045),(.10,.072,.08),a),(P_(-.075,.072,.03),(.095,.072,.095),a),(P_(.145,.062,.075),(.050,.044,.050),a),(P_(.172,.050,.108),(.020,.017,.022),a),(P_(.124,.104,.062),P_(.118,.122,.056),.014,.005),(P_(.166,.100,.050),P_(.174,.118,.043),.014,.005),(P_(.06,.022,.115),P_(.15,.020,.125),.022,.018),(P_(-.13,.03,-.02),P_(-.08,.022,.115),.022,.02),(P_(-.08,.022,.115),P_(.05,.020,.145),.02,.014)]
    blob('cat',B,'cat',.0075,.022)
def furniture():
    # ---- a stool, palette and jar (an easel stood here once; the painting does not belong in its own world)
    o=np.array([.72,0,1.10]);a=rot(2.72);W2=lambda *p:o+a@np.array(p)
    for p,q in(((-.30,0,.02),(-.06,1.85,-.14)),((.30,0,.02),(.06,1.85,-.14)),((0,0,-.55),(0,1.80,-.16)),((-.26,.30,0),(.26,.30,0))):tube('easel',[W2(*p),W2(*((np.array(p)+q)/2)),W2(*q)],.018,'stovewood',8)
    box('easel',W2(0,.735,.0),(.34,.014,.045),'stovewood',.1,a);h=.455*1.25;wd=.41*1.25;t=rot(2.72,-.085);c=W2(0,.75+h/2,-.025);box('canvasback',c-t@np.array([0,0,.012]),(wd/2,h/2,.010),'straw',.12,t)
    V=np.array([c+t@np.array([x*wd/2,y*h/2,.0005]) for y in(-1,1) for x in(-1,1)]);room.O['easelpicture']=dict(V=V,F=[(0,1,3,2)],m='linen',uvq=True)
    for k,(x,z) in enumerate(((.42,.62),(.16,.72),(.24,.44),(.48,.46))):tube('stool',[(x+.0,0,z+1.05),( .32+(x-.32)*.7,.43,1.61+(z-.56)*.7)],.016,'stovewood',8)
    lathe('stool',(.32,.43,1.61),[(.001,0),(.155,0),(.165,.012),(.160,.03),(.001,.034)],'stovelid',40)
    G=np.zeros((2,40,3));th=np.linspace(0,2*np.pi,40,endpoint=False);rr=.15+.03*np.cos(2*th)+.012*np.cos(3*th+1);G[0]=np.stack([.30+rr*1.1*np.cos(th),0*th+.474,1.60+rr*.8*np.sin(th)],1);G[1]=G[0]+[0,-.006,0];V=np.vstack([G[0],G[1],[[.30,.474,1.60]]]);put('palette',V,[(80,(j+1)%40,j) for j in range(40)]+[(j,(j+1)%40,40+(j+1)%40,40+j) for j in range(40)],'stovelid')
    for i,m in enumerate(('dab0','dab1','dab2','dab3','dab4','dab5')):t_=-.5+i*.42;lump('dabs_'+m,(.30+.13*np.cos(t_),.4755,1.60+.095*np.sin(t_)),(.016,.006,.014),m,30+i,.25,2,-.5)
    for i in range(4):q=np.array([.40+.012*i,.48,1.66-.01*i]);tube('brushes',[q+[-.14,.002,-.02*i],q+[.16,.010,.05-.02*i]],.0032,'straw',5)
    # ---- low cupboard against the back wall, far to the right; pots on it
    c=(2.72,.43,ZB+.27);box('chest',c,(.58,.40,.25),'chestwood',.1);box('chest',(c[0],.85,c[2]),(.63,.022,.285),'chestwood',.1);box('chest',(c[0],.045,c[2]),(.61,.045,.27),'chestwood',.1)
    for s in(-1,1):
        box('chest',(c[0]+s*.285,.44,c[2]+.258),(.25,.30,.008),'chestwood',.1);box('chest',(c[0]+s*.285,.44,c[2]+.268),(.17,.21,.010),'chestdark',.1);lathe('chest',(c[0]+s*.055,.46,c[2]+.27),[(.001,.022),(.012,.016),(.012,.006),(.005,0)],'iron',12,ax=(0,0,1))
    lathe('copper',(2.45,.873,c[2]+.02),[(.09,0),(.12,.02),(.135,.07),(.13,.13),(.10,.17),(.105,.185),(.097,.185),(.09,.165),(.001,.16)],'brass',44);a=np.linspace(0,np.pi,22);tube('copper',np.stack([2.45+.10*np.cos(a),1.05+.10*np.sin(a),0*a+c[2]+.02],1),.005,'brass',6)
    lathe('bowl',(2.80,.873,c[2]+.03),[(.05,0),(.055,.01),(.12,.05),(.155,.085),(.160,.088),(.148,.084),(.10,.045),(.001,.03)],'delft',48);
    for i in range(6):t=i*1.05;lump('apples',(2.80+.07*np.cos(t)*(i<5),.935+.03*(i==5),c[2]+.03+.07*np.sin(t)*(i<5)),(.036,.034,.036),'apple',50+i,.05,3,-.95)
    lathe('candle',(3.12,.873,c[2]),[(.06,0),(.062,.006),(.02,.016),(.012,.03),(.014,.08),(.011,.14),(.020,.155),(.016,.16),(.010,.16)],'brass',28);tube('candle',[(3.12,1.03,c[2]),(3.12,1.16,c[2])],.0095,'linen',10)
    # shelf with jugs above it
    sy=1.72;box('shelf2',(2.72,sy,ZB+.11),(.62,.014,.11),'beam',.1)
    for s in(-1,1):box('shelf2',(2.72+s*.5,sy-.09,ZB+.06),(.014,.08,.05),'beam',.1)
    for i,(xx,m,s) in enumerate([(2.20,'stoneware',1.15),(2.42,'delft',.95),(2.64,'jug',1.2),(2.90,'stoneware',.9),(3.14,'delft',1.1)]):
        y=sy+.014;lathe('jars',(xx,y,ZB+.11),[(.034*s,0),(.048*s,.02*s),(.060*s,.07*s),(.055*s,.11*s),(.036*s,.145*s),(.034*s,.165*s),(.040*s,.185*s),(.034*s,.186*s),(.001,.17*s)],m,36)
        if i%2==0:tube('jars',curve([(xx+.036*s,y+.16*s,ZB+.11),(xx+.075*s,y+.145*s,ZB+.115),(xx+.082*s,y+.10*s,ZB+.115),(xx+.056*s,y+.06*s,ZB+.11)],14),.006*s,m,8)
    # ---- work table in the middle: cabbage, turnips, a knife, a bucket under it
    o=np.array([2.35,0,-.62]);a=rot(.12);Q=lambda *p:o+a@np.array(p);box('bench',Q(0,.735,0),(.62,.022,.36),'chestwood',.08,a)
    for sx in(-1,1):
        for sz in(-1,1):box('bench',Q(sx*.54,.36,sz*.29),(.028,.36,.028),'chestwood',.12,a)
    for sz in(-1,1):box('bench',Q(0,.15,sz*.29),(.52,.02,.018),'chestwood',.12,a)
    for i,(x,z,r) in enumerate([(-.32,-.08,.105),(-.12,.10,.09)]):
        for k in range(3):s=1-.10*k;lump('cabbage',Q(x,.757+r*.8,z),(r*s*(1+.1*(k==0)),r*.86*s,r*s),'leaf',200+i*9+k,.16+.05*k,4,-.85,k*1.3,.03)
    for i,(x,z) in enumerate([(.10,-.14),(.20,-.02),(.07,.02),(.31,-.12)]):lump('turnips',Q(x,.79,z),(.036,.031,.036),'white',230+i,.06,3,-.95);p=Q(x,.818,z);[tube('greens',curve([p,p+[.02*np.cos(t),.03,.02*np.sin(t)],p+[.07*np.cos(t),.035,.07*np.sin(t)]],8),.0035,'leaf',5) for t in(i,i+2.1,i+4.2)]
    box('knife',Q(.36,.760,.14),(.075,.0016,.014),'pewter',.1,rot(.6));box('knife',Q(.36,.762,.14)+rot(.6)@np.array([.12,0,0]),(.045,.008,.009),'ebony',.1,rot(.6))
    st=lambda n,c,r0,r1,h,m,nn=18:(lathe(n,c,[(r0,0),(r0*1.0,.005)]+[(r0+(r1-r0)*t,h*t) for t in np.linspace(.03,1,10)]+[(r1-.014,h),(r0+(r1-r0)*.3-.014,h*.3),(.001,h*.28)],m,72,disp=lambda q,a_:.0016*np.cos(a_*nn)**8),[lathe(n,(c[0],c[1]+h*t,c[2]),[(r0+(r1-r0)*t+.001,0),(r0+(r1-r0)*t+.005,.004),(r0+(r1-r0)*t+.005,.022),(r0+(r1-r0)*t+.001,.026)],'iron',48) for t in(.18,.72)])
    st('bucket',(3.10,.0,-.20),.125,.155,.27,'stovewood');a=np.linspace(0,np.pi,24);tube('bucket',np.stack([3.10+.155*np.cos(a),.26+.15*np.sin(a),0*a-.20+.05*np.sin(a)],1),.005,'iron',6)
    st('barrel',(.02,0,2.28),.24,.26,.74,'stovewood',22);lathe('barrel',(.02,.742,2.28),[(.255,0),(.255,.02),(.001,.022)],'stovelid',44)
    # ---- chair by the fire, with a turned frame
    o=np.array([2.62,0,-2.55]);a=rot(-1.25);Q=lambda *p:o+a@np.array(p);turn=lambda p,q,m='ebony':(lambda p,q:tube('chair',p+(q-p)*np.linspace(0,1,40)[:,None],.016+.006*np.abs(np.sin(np.linspace(0,1,40)*np.pi*7))*(np.linspace(0,1,40)>.1),m,9))(np.array(p),np.array(q))
    for x,z,h in((-.21,-.19,.96),(.21,-.19,.96),(-.22,.20,.44),(.22,.20,.44)):turn(Q(x,0,z),Q(x,h,z-(.05 if h>.5 else 0)))
    for p,q in(((-.21,.16,-.19),(.21,.16,-.19)),((-.22,.16,.20),(.22,.16,.20)),((-.21,.20,-.19),(-.22,.20,.20)),((.21,.20,-.19),(.22,.20,.20))):turn(Q(*p),Q(*q))
    box('chairseat',Q(0,.455,.005),(.235,.028,.215),'red',.06,a);box('chairseat',Q(0,.80,-.215),(.20,.12,.014),'red',.06,a@rot(0,-.05));[lathe('chair',Q(s*.21,.955,-.24),[(.001,.05),(.016,.042),(.022,.024),(.014,.006),(.018,0)],'brass',14) for s in(-1,1)]
    # ---- broom by the door, cloak on a peg
    tube('broom',[(2.42,.05,2.60),(2.56,1.48,2.66)],.011,'straw',8);G=[];[tube('broom',curve([(2.428,.34,2.613),(2.422+R(-.03,.03),.18,2.60+R(-.03,.02)),(2.41+R(-.09,.09),.0,2.58+R(-.05,.04))],6),.0035,'straw',4) for _ in range(70)]
    G=np.zeros((46,56,3))
    for i in range(46):
        t=i/45
        for j in range(56):s=j/55-.5;w_=.10+.42*t**.55;f=.035*t**.5*np.sin(s*34+2*np.sin(t*3));G[i,j]=(3.05+s*w_*1.5+.02*np.sin(t*5),1.78-1.25*t+.03*np.cos(s*9)*t,ZF-.05-.05*np.cos(s*np.pi)*(.4+t)-f)
    put('cloak',*dress.grid(G,False),'cloak');box('pegs',(3.05,1.80,ZF-.02),(.42,.035,.016),'beam',.1);[lathe('pegs',(3.05+x,1.80,ZF-.036),[(.008,0),(.007,.05),(.013,.056),(.001,.07)],'beam',10,ax=(0,0,-1)) for x in(-.3,0,.3)]
    lathe('hat',(3.35,1.72,ZF-.12),[(.001,.11),(.07,.105),(.085,.08),(.092,.0),(.17,-.012),(.172,-.018),(.09,-.010),(.001,.0)],'ebony',44,ax=(0,.25,-.97))
    # leaf of the door, open against the wall outside; its frame
    for s in(0,1):box('doorframe',(DOOR['x0']-.04 if s==0 else DOOR['x1']+.04,DOOR['y1']/2,ZF+.09),(.045,DOOR['y1']/2+.04,.14),'frame',.12)
    box('doorframe',((DOOR['x0']+DOOR['x1'])/2,DOOR['y1']+.045,ZF+.09),(.59,.05,.14),'frame',.12);box('doorframe',((DOOR['x0']+DOOR['x1'])/2,.012,ZF+.10),(.50,.012,.17),'stone',.1)
    box('door',(DOOR['x1']+.52,1.02,ZF+.235),(.48,1.0,.022),'greenwood',.1);[box('door',(DOOR['x1']+.52,y,ZF+.262),(.45,.06,.010),'greenwood',.1) for y in(.35,1.05,1.75)]
Y0,Y1,YX0,YX1=ZF+.18,ZF+7.2,-1.9,5.2
def yard():
    """a small paved yard in Delft, its wall, the gate to the street and the houses opposite"""
    plane('yardfloor',(YX0-.2,-.02,Y1+.3),(YX1-YX0+.4,0,0),(0,0,-(Y1-Y0+.3)),'clinker',.16)
    plane('houseback',(YX1+.14,-.06,ZF+.18),(YX0-YX1-.28,0,0),(0,4.66,0),'whitebrick',.16,[(YX1+.14-DOOR['x1']-.06,YX1+.14-DOOR['x0']+.06,0,DOOR['y1']+.12)])
    for (o,u) in(((YX0,0,Y0),(0,0,Y1-Y0)),((YX1,0,Y1),(0,0,Y0-Y1))):plane('yardwall',o,u,(0,2.35,0),'yardbrick',.16)
    gx0,gx1=2.55,3.55;plane('yardwall',(YX0,0,Y1),(YX1-YX0,0,0),(0,2.35,0),'yardbrick',.16,[(gx0-YX0,gx1-YX0,0,2.05)])
    for c,s in(((YX0-.05,2.40,(Y0+Y1)/2),(.14,.05,(Y1-Y0)/2)),((YX1+.05,2.40,(Y0+Y1)/2),(.14,.05,(Y1-Y0)/2)),(((YX0+YX1)/2,2.40,Y1+.05),((YX1-YX0)/2,.05,.14))):box('coping',c,s,'stone',.25)
    for s,x in((0,gx0-.04),(1,gx1+.04)):box('gate',(x,1.05,Y1+.02),(.05,1.06,.09),'greenwood',.15)
    box('gate',((gx0+gx1)/2,2.09,Y1+.02),(.58,.05,.09),'greenwood',.15);box('gate',(gx0+.02,1.0,Y1+.55),(.02,.98,.48),'greenwood',.12)
    # pump, tub with washing, bench, pots with plants, a ladder
    box('pump',(.15,.62,Y1-.45),(.11,.62,.11),'greenwood',.12);box('pump',(.15,1.27,Y1-.45),(.14,.03,.14),'greenwood',.1);tube('pump',curve([(.15,.80,Y1-.56),(.15,.80,Y1-.70),(.15,.74,Y1-.78)],12),.022,'iron',10);tube('pump',curve([(.15,1.18,Y1-.45),(.34,1.24,Y1-.45),(.50,1.02,Y1-.45),(.53,.70,Y1-.45)],18),.014,'iron',8);box('pump',(.15,.16,Y1-.84),(.24,.16,.20),'stone',.1);box('pumpwater',(.15,.322,Y1-.84),(.19,.002,.15),'water',.1)
    c=(3.9,.0,Y0+2.1);lathe('tub',c,[(.33,0),(.33,.02),(.36,.34),(.345,.34),(.33,.25),(.001,.25)],'stovewood',60,disp=lambda q,a:.0018*np.cos(a*19)**8);[lathe('tub',(c[0],y,c[2]),[(.335+y*.08,0),(.341+y*.08,.004),(.341+y*.08,.026),(.335+y*.08,.03)],'iron',48) for y in(.07,.24)];lump('wash',(c[0]-.05,.27,c[2]),(.24,.075,.21),'linen',300,.30,4,-.4,0,.06)
    tube('line',curve([(YX0+.02,2.15,Y0+3.9),(1.2,1.98,Y0+4.0),(YX1-.02,2.15,Y0+4.1)],30),.004,'straw',5)
    for k,(x0,x1,l,m) in enumerate([(-.95,-.05,1.05,'linen'),(.10,.62,.62,'linen'),(.85,1.75,.92,'linen'),(3.55,4.45,.85,'towel')]):
        G=np.zeros((40,44,3))
        for i in range(40):
            for j in range(44):x=x0+(x1-x0)*j/43;t=i/39;yl=2.15-.17*(1-((x-1.65)/3.5)**2);f=.05*t*np.sin(j*.45+k)+.03*t*np.sin(j*.21+2*t+k*2);G[i,j]=(x+.02*np.sin(t*5+k),yl-l*t+.012*np.cos(j*.5)*(1-t),Y0+4.02+f)
        put('wash%d'%k,*dress.grid(G,False),m)
    box('yardbench',(-1.55,.42,Y0+1.5),(.20,.02,.62),'stovelid',.1);[box('yardbench',(-1.55,.20,Y0+1.5+s*.48),(.17,.20,.02),'stovelid',.1) for s in(-1,1)]
    for i,(x,z,s) in enumerate([(-1.45,Y0+3.1,1.1),(-1.5,Y0+3.6,.8),(4.85,Y0+.7,1.2),(4.8,Y0+5.6,1.3),(1.35,Y1-.35,1.)]):
        lathe('pots',(x,0,z),[(.09*s,0),(.13*s,.20*s),(.145*s,.205*s),(.145*s,.235*s),(.125*s,.235*s),(.115*s,.19*s),(.001,.19*s)],'pot',30)
        for k in range(46):a=R(0,6.28);l=R(.18,.5)*s;e=R(.1,.8);p=np.array([x+.05*np.cos(a),.19*s,z+.05*np.sin(a)]);q=curve([p,p+[np.cos(a)*l*e*.4,l*.7,np.sin(a)*l*e*.4],p+[np.cos(a)*l*e,l*(1-.3*e),np.sin(a)*l*e]],7);leafs(q,.016*s)
    # a vine along the sunny wall
    for b in range(5):
        p=np.array([YX1-.05,.0,Y0+2.9+b*.06]);q=[p];a=R(-.4,.4)
        for i in range(26):a+=R(-.35,.35);p=p+np.array([0,.075*np.cos(a)*(1 if p[1]<2.2 else .1),.085*np.sin(a+b*.5-1)+.02*(b-2)]);p[0]=YX1-R(.03,.06);q.append(p.copy())
        q=curve(q,70);tube('vine',q,np.linspace(.014,.004,70),'stovewood',6)
        for i in range(8,70,1):
            for _ in range(2):c_=q[i]+[R(-.06,0),R(-.09,.09),R(-.09,.09)];leafs(np.array([c_,c_+[R(-.03,0),R(-.05,.03),R(-.03,.03)]]),R(.030,.055))
def leafs(C,w):
    """one leaf along C"""
    C=np.array(C);t=C[-1]-C[0];t/=np.linalg.norm(t)+1e-9;s=np.cross(t,[R(-1,1),.6,R(-1,1)]);s/=np.linalg.norm(s)+1e-9;n=len(C);k=np.sin(np.linspace(.15,np.pi,n)) if n>2 else np.array([1,1]);
    if n==2:c=C.mean(0);V=np.array([c-t*w,c-s*w*.6,c+t*w*1.1,c+s*w*.6]);put('leaves',V,[(0,1,2),(0,2,3)],'leaf');return
    V=np.vstack([C-s*(w*k)[:,None],C+s*(w*k)[:,None]]);put('leaves',V,[(i,i+1,n+i+1,n+i) for i in range(n-1)],'leaf')
def facades(xa,xb,to,i0,deep=9.):
    """a row of brick fronts from xa to xb, looking towards -z, then put in its place"""
    pre={n:len(O_['V']) for n,O_ in room.O.items()}
    x=xa;i=i0
    while x<xb-2.5:
        w=R(3.8,6.2);w=xb-x if xb-x-w<3.2 else w;h=R(5.6,8.2);zz=R(0,.15);mk=int(R(0,4));m='front%d'%mk;holes=[];nf=int(w//1.5);sx=w/nf
        for f in range(3):
            y0=.9+f*2.25
            if y0+1.5<h:
                for k in range(nf):holes.append((w-(k+.5)*sx-.36,w-(k+.5)*sx+.36,y0,y0+1.35))
        dk=int(R(0,nf));holes=[q for q in holes if not(q[2]<1 and abs(q[0]-(w-(dk+.5)*sx-.36))<.1)]+[(w-(dk+.5)*sx-.42,w-(dk+.5)*sx+.42,0,2.15)]
        box('fronts%d'%mk,(x+.012,h/2-.05,zz+.22),(.012,h/2+.05,.22),m,.6);box('fronts%d'%mk,(x+w-.012,h/2-.05,zz+.22),(.012,h/2+.05,.22),m,.6);plane('fronts%d'%mk,(x+w+.07,-.12,zz),(-w-.14,0,0),(0,h+.12,0),m,.55,[(a+.07,b+.07,c_+.12 if c_>0 else 0,d+.12) for a,b,c_,d in holes])
        for a,b,c_,d in holes:dr=c_==0;plane('panes',(x+w-a+.11,c_-.11,zz+.055),(-(b-a)-.22,0,0),(0,d-c_+.22,0),'greenwood' if dr else 'pane',.5);box('sashes',(x+w-(a+b)/2,(c_+d)/2,zz+.03),(.025,(d-c_)/2,.02),'white',.6);box('sashes',(x+w-(a+b)/2,c_+(d-c_)*.58,zz+.03),((b-a)/2,.025,.02),'white',.6)
        for a,b,c_,d in holes:
            if c_>0 and R(0,1)<.6:box('shutters',(x+w-a+.20,(c_+d)/2,zz-.03),(.18,(d-c_)/2*1.0,.02),['greenwood','redwood'][i%2],.6)
        n=5 if R(0,1)<.7 else 0
        if n:
            for k in range(n):ww=w*(1-(k+.0)/n*.86)/2;box('gables%d'%mk,(x+w/2,h+.30+k*.62,zz+.14),(ww,.31,.14),m,.5);box('gables',(x+w/2-ww+.12,h+.64+k*.62,zz+.13),(.16,.035,.17),'stone',.6);box('gables',(x+w/2+ww-.12,h+.64+k*.62,zz+.13),(.16,.035,.17),'stone',.6)
        rf=np.array([(x,h,zz+.25),(x+w,h,zz+.25),(x+w,h,zz+deep),(x,h,zz+deep),(x+w/2,h+3.2,zz+.3),(x+w/2,h+3.2,zz+deep)]);put('roofs',rf,[(0,4,5,3),(1,2,5,4),(0,1,4)],'rooftile');deep>5 and box('chimneys',(x+w*.5,h+3.2,zz+2.5),(.32,.75,.32),'front0',.5);x+=w;i+=1
    for n,O_ in room.O.items():
        k=pre.get(n,0)
        if len(O_['V'])>k:O_['V']=np.vstack([O_['V'][:k],to(O_['V'][k:])])
def street():
    """over the wall and through the gate: a strip of street, water, and brick fronts with stepped gables"""
    z=Y1+.2;plane('street',(-25,-.03,z+5.2),(54,0,0),(0,0,-6.4),'clinker',.6);plane('canal',(-30,-.9,z+15.5),(64,0,0),(0,0,-10.3),'water',1.5);plane('quay',(-30,-.9,z+5.2),(64,0,0),(0,.87,0),'yardbrick',.6);plane('quay',(34,-.9,z+15.5),(-64,0,0),(0,.9,0),'yardbrick',.6);plane('street',(-30,0,z+20),(64,0,0),(0,0,-4.5),'clinker',.9)
    # across the water; round both ends of the canal; and this side of the street, left and right of the yard
    facades(-26.,30.,lambda V:V+[0,0,z+19],0)
    facades(0.,26.,lambda V:np.stack([-V[:,2]-24.,V[:,1],V[:,0]+z-3.],1),1);facades(0.,26.,lambda V:np.stack([V[:,2]+28.,V[:,1],-V[:,0]+z+23.],1),2)
    facades(0.,21.5,lambda V:np.stack([-V[:,0]+YX0-.08,V[:,1],-V[:,2]+Y1+.14],1),3,.6);facades(0.,22.5,lambda V:np.stack([-V[:,0]+YX1+22.58,V[:,1],-V[:,2]+Y1+.14],1),0,.6)
    plane('quay',(-24.05,-.9,z+15.6),(0,0,-10.5),(0,.95,0),'yardbrick',.6);plane('quay',(28.05,-.9,z+5.1),(0,0,10.5),(0,.95,0),'yardbrick',.6)
    for xb_ in(-20.5,24.5):
        # a bridge with one arch at each end
        n=25;t=np.linspace(0,1,n);zz=z+5.1+10.5*t;top=.10+.85*np.sin(np.pi*t);ar=-.9+np.where((t>.16)&(t<.84),1.35*np.sqrt(np.clip(1-((t-.5)/.34)**2,0,1)),0)
        for sx in(-1.6,1.6):
            V=np.vstack([np.c_[np.full(n,xb_+sx),ar,zz],np.c_[np.full(n,xb_+sx),top+.75,zz]]);f=[(k,k+1,n+k+1,n+k) for k in range(n-1)];put('bridge',V,f if sx<0 else [q[::-1] for q in f],'yardbrick');V2=np.vstack([np.c_[np.full(n,xb_+sx-.14),top+.76,zz],np.c_[np.full(n,xb_+sx+.14),top+.76,zz]]);put('bridge',V2,[(k,k+1,n+k+1,n+k)[::-1] for k in range(n-1)],'yardbrick')
        V=np.vstack([np.c_[np.full(n,xb_-1.6),top,zz],np.c_[np.full(n,xb_+1.6),top,zz]]);put('bridge',V,[(k,k+1,n+k+1,n+k)[::-1] for k in range(n-1)],'yardbrick')
    # trees on the far quay, a moored boat
    for k,x in enumerate((-17,-9.5,-2.5,5.5,13,21)):
        tube('trees',curve([(x,0,z+17.2),(x+.1,1.6,z+17.2),(x-.1,3.1,z+17.25)],10),np.linspace(.15,.09,10),'stovewood',8);V=[((x+1.5*np.cos(t)*R(.2,1),4.3+R(-.9,1.6),z+17.2+1.3*np.sin(t)*R(.2,1)),(lambda q:(q,q*.8,q))(R(.35,.75)),I3) for t in np.linspace(0,25,26)];blob('treetops',V,'leaf',.13,.10,.3)
    G=np.zeros((9,30,3))
    for i in range(9):
        for j in range(30):t=j/29;b=.95*np.sin(np.pi*np.clip(t*.94+.03,0,1))**.6;a=(i/8-.5)*2;G[i,j]=(2.2+t*6.4,-.98+.42*abs(a)**2.2+.25*(2*t-1)**4,z+7.6+b*a)
    put('boat',*dress.grid(G,False),'stovewood')
    # the neighbours on both sides of the yard, so that no edge of the world is open
    plane('neighbours',(YX0-.12,0,Y0),(0,0,7.2),(0,5.4,0),'front1',.5,[(1.2,2.0,2.9,4.2),(4.4,5.2,2.9,4.2)]);plane('neighbours',(YX1+.12,0,Y0+7.2),(0,0,-7.2),(0,5.0,0),'front2',.5,[(1.0,1.8,2.9,4.1),(4.2,5.0,2.9,4.1)])
    for x,zs,y0 in((YX0-.20,(1.6,4.8),2.9),(YX1+.20,(2.6,5.8),2.9)):
        for q in zs:box('panes',(x,y0+.65,Y0+q),(.02,.84,.60),'pane',.5)
def hens():
    for k,(x,z,a) in enumerate([(0,0,0)]):
        o=np.zeros(3);Q=lambda *p:np.array(p,float)
        blob('henbody',[(Q(0,.20,0),(.085,.085,.125),rot(0,.25)),(Q(0,.235,-.10),(.045,.07,.08),rot(0,-.6)),(Q(0,.30,-.155),Q(0,.345,-.185),.035,.012),(Q(0,.25,.085),Q(0,.315,.135),.048,.030)],'hen',.008,.03)
        blob('henhead',[(Q(0,.345,.155),(.024,.026,.030),I3),(Q(0,.315,.135),Q(0,.34,.15),.030,.022)],'hen',.006,.015);blob('hencomb',[(Q(0,.372,.158),(.006,.014,.022),I3),(Q(0,.318,.182),(.006,.012,.007),I3)],'comb',.0035,.004);tube('hencomb',[(0,.342,.180),(0,.337,.205)],[.007,.001],'straw',6)
        for s in(-1,1):
            tube('henlegs',[(s*.035,.13,.0),(s*.037,.06,.01),(s*.037,.006,.0)],.0055,'straw',6);[tube('henlegs',[(s*.037,.006,0),(s*.037+.03*np.sin(t),.004,.035*np.cos(t))],.0035,'straw',5) for t in(-.6,0,.6,np.pi)]
AL=dict(chestwood=(.26,.15,.08),chestdark=(.15,.09,.055),apple=(.50,.20,.08),cloak=(.10,.09,.09),greenwood=(.10,.20,.16),redwood=(.35,.10,.07),clinker=(.42,.36,.27),whitebrick=(.68,.64,.56),yardbrick=(.33,.185,.115),front0=(.36,.19,.115),front1=(.30,.16,.10),front2=(.42,.27,.17),front3=(.27,.13,.085),pane=(.12,.14,.16),rooftile=(.38,.18,.12),water=(.20,.25,.25),hen=(.62,.52,.40),comb=(.6,.10,.08),cat=(.42,.30,.18),dab0=(.82,.80,.74),dab1=(.78,.62,.16),dab2=(.05,.14,.48),dab3=(.55,.12,.08),dab4=(.12,.25,.20),dab5=(.30,.18,.10))
OUT=('yardfloor','houseback','yardwall','coping','gate','pump','pumpwater','tub','wash','line','wash0','wash1','wash2','wash3','yardbench','pots','leaves','vine','street','canal','quay','fronts0','fronts1','fronts2','fronts3','gables0','gables1','gables2','gables3','panes','sashes','shutters','gables','roofs','chimneys','trees','treetops','boat','neighbours','door','bridge')
def all_():
    k=set(room.O);hearth();cat();furniture();yard();street();hens();S={n:o for n,o in room.O.items() if n not in k}
    # flat things look at the place where people walk
    for n,c in dict(yardwall=(1.65,1.2,Y0+3.5),houseback=(1.65,1.2,Y0+3.5),neighbours=(1.65,1.2,Y0+3.5),soot=(0,1.5,-2.05),street=(3,9,Y1+5),canal=(3,9,Y1+5),yardfloor=(1.65,9,Y0+3.5)).items():
        o=S[n];V=o['V'];T=np.array(vol.tri(o['F']));m=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]);f=((np.array(c)-V[T].mean(1))*m).sum(1)<0;T[f]=T[f][:,::-1];o['F']=[tuple(t) for t in T]
    return S
if __name__=='__main__':
    O=all_();print(sum(len(o['V']) for o in O.values()),sum(len(o['F']) for o in O.values()));print({k:len(o['V']) for k,o in O.items()})
