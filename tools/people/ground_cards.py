"""Colour cards for ground, water, leaves and sky: numbers only, no picture. python3 ground_cards.py seurat|jatte"""
import cv2,json,numpy as np,os,sys
from pack import card
H=os.path.dirname(os.path.abspath(__file__));WHO=sys.argv[1] if len(sys.argv)>1 else 'seurat'
B=dict(seurat=dict(grass=[[560,900,900,1030],[600,1010,760,1050]],lush=[[350,905,520,955]],shade=[[600,1075,760,1100],[440,875,500,892]],dry=[[40,565,80,640],[640,690,740,718]],sand=[[560,760,780,850],[700,800,860,850]],
 reeds=[[1330,806,1480,828]],w0=[[900,562,1150,598]],w1=[[900,640,1150,740]],w2=[[1620,690,1850,880]],w3=[[1650,1000,1850,1200]],leaf=[[440,330,500,450],[290,310,345,400]],leafd=[[1980,410,2140,470],[1750,480,1890,540]],leafr=[[1790,430,1880,480],[1880,170,2000,260]],far=[[1500,525,1640,552]],
 skyl=[[60,40,520,90],[620,40,900,160]],skym=[[620,200,1000,380]],skyr=[[1250,150,1650,360]],skyh=[[560,400,760,450],[1080,420,1480,470]],smoke=[[640,455,770,492]]),
 jatte=dict(sun=[[960,770,1100,800],[740,820,840,850],[830,775,880,830]],sunf=[[1440,312,1462,336],[1300,520,1375,545],[1395,562,1408,600]],shade=[[1000,900,1230,960],[960,960,1060,1060],[1050,1180,1230,1230],[620,1230,900,1300]],shadef=[[1390,635,1470,655],[1830,630,1960,660],[1400,640,1460,652]],path=[[1060,1090,1300,1140]],path2=[[1110,1296,1230,1320]],bank=[[440,522,470,548],[665,402,690,416]],
 w0=[[260,282,470,310]],w1=[[230,350,320,400]],w2=[[30,480,120,560]],w3=[[20,740,90,780],[85,560,125,620]],reeds=[[12,625,75,690]],lily=[[95,525,150,545],[215,525,270,545]],leaf=[[300,60,440,160],[560,110,660,190]],leafg=[[1100,60,1170,130],[1300,150,1340,190]],leafd=[[760,60,880,170],[960,130,1050,170]],leafr=[[1716,300,1742,350],[1866,60,1884,140],[1660,300,1680,340]],far=[[100,205,250,225],[570,190,640,230]],poplar=[[78,110,108,170]],
 skyl=[[20,5,110,40]],skym=[[110,60,200,100]],skyh=[[20,100,64,160],[130,125,220,165]],cloud=[[148,30,190,48]],puff=[[760,186,800,206],[20,300,60,330],[60,300,80,340]]))[WHO]
SAT=dict(seurat={'w0':1.5,'w1':1.7,'w2':1.8,'w3':1.6,'grass':1.35,'lush':1.3,'shade':1.3,'sand':.85,'dry':1.05,'leaf':1.15,'leafd':1.2,'leafr':1.25,'smoke':1.12},jatte=dict(sun=1.12,sunf=1.1,path=1.05,bank=.9,skyh=.95,cloud=.9)).get(WHO,{})
I=cv2.imread(f'{H}/../../public/paintings/{WHO}.jpg');J={k:np.round(card(I,b,9,1.15,SAT.get(k,1.12 if k.startswith('sky') else 1.3 if WHO=='seurat' else 1.15)),3).tolist() for k,b in B.items()}
open(f"{H}/../../src/worlds/{'bathers' if WHO=='seurat' else WHO}_cards.js",'w').write('// measured in the painting (tools/people/ground_cards.py): five steps of light, each cool, middle, warm\nexport default '+json.dumps(J,separators=(',',':'))+'\n')
R=[]
for k,b in B.items():
    c=np.array(J[k]);row=np.full((54,760,3),235,np.uint8)
    for i in range(5):
        for j in range(3):row[3+j*16:19+j*16,90+i*50:140+i*50]=c[i,j][::-1]*255
    x=350
    for q in b:a=I[q[1]:q[3],q[0]:q[2]];a=cv2.resize(a,(int(min(130,max(20,a.shape[1]*48/a.shape[0]))),48));e=min(a.shape[1],760-x);row[3:51,x:x+max(e,0)]=a[:,:max(e,0)];x+=a.shape[1]+5
    cv2.putText(row,k,(4,30),0,.5,(0,0,0),1);R.append(row)
R+=[R[0]*0]*(len(R)%2);cv2.imwrite('/tmp/cards.jpg',np.vstack([np.hstack(R[i:i+2]) for i in range(0,len(R),2)]))
