"""The Red Horses: colours only. The coats as cards (five steps of light, cool, middle, warm), names for the paints of meadow and sky, and per ridge a few paints from its edge down."""
import cv2,json,numpy as np,os
from pack import card
H=os.path.dirname(os.path.abspath(__file__))+'/../../';I=cv2.imread(H+'public/paintings/marc.jpg');k=I.shape[1]/1000;b=lambda L:[[int(v*k) for v in q] for q in L]
J=dict(L=b([[200,300,290,385],[330,325,420,375],[150,250,240,290]]),M=b([[440,190,500,280],[540,200,590,270],[590,100,620,180]]),R=b([[700,230,860,320],[660,300,690,345]]));C={n:np.round(card(I,q,21,1.2,1.05),3).tolist() for n,q in J.items()}
med=lambda x,y,w=8,h=4:np.round(np.median(I[int((y-h)*k):int((y+h)*k),int((x-w)*k):int((x+w)*k)].reshape(-1,3),0)[::-1]/255,3).tolist()
P=dict(orange=med(90,555),orange2=med(240,567),red=med(40,622),red2=med(330,585),yellow=med(535,390),yellow2=med(262,440,6),yellow3=med(470,455),ochre=med(390,480),olive=med(720,455,8),olive2=med(705,500,6),olive3=med(760,530),lime=med(150,492,6),green=med(50,455),green2=med(860,420,6),dark=med(30,410,8),dark2=med(40,550,8),dark3=med(965,345,8),edge=med(520,322,14,3),navy=med(195,608,10,3),navy2=med(560,590,20),slate=med(880,600,20),slate2=med(700,550,15),lilac=med(740,475,16,2),spot=med(765,513,14,2),pink=med(830,350,10),salmon=med(975,285,8),
 lav=med(110,12,20),lav2=med(40,28,14,3),white=med(340,80,10),cream=med(210,42,20,3),amber=med(760,7,40,3),amber2=med(560,6,20,2),pale=med(640,48,14,3),straw=med(205,55,12,3))
for n in('pale','cream','straw'):P[n]=np.round(np.array(P[n])*.5+np.array(P['white'])*.5,3).tolist()
T=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/marc_hills.json'))
xs=list(range(20,1000,48))
for j,x in enumerate(xs):
    if 230<x<700:T[1][j]=[[.86,.83,.58],[.87,.82,.50],[.80,.77,.42],[.72,.71,.36],[.66,.68,.34]] if x<420 else [[.66,.70,.40],[.76,.76,.44],[.86,.82,.52],[.80,.76,.44],[.72,.71,.40]]
    if 380<x<560:T[2][j]=[[.42,.58,.40],[.66,.71,.40],[.82,.78,.42],[.86,.80,.46],[.80,.76,.44]]
for j,x in enumerate(xs):
    if 690<x<930:T[1][j][3]=P['pink'];T[1][j][4]=P['pink']
    if 470<x<610:T[1][j][4]=P['pink']
open(H+'src/worlds/marc_cards.js','w').write('// measured in the painting (tools/people/marc_cards.py): numbers only\nexport default '+json.dumps(dict(coat=C,paint=P,hill=T),separators=(',',':'))+'\n')
im=np.zeros((60*8,900,3),np.uint8)
for i,(n,c) in enumerate(P.items()):y,x=divmod(i,5);im[y*60:y*60+44,x*180:x*180+170]=np.array(c)[::-1]*255;cv2.putText(im,n,(x*180+2,y*60+56),0,.4,(255,255,255),1)
for i,n in enumerate('LMR'):
    for a in range(5):
        for u in range(3):im[420+u*18:438+u*18,i*300+a*50:i*300+a*50+50]=np.array(C[n][a][u])[::-1]*255
cv2.imwrite('/tmp/mc.jpg',im)
