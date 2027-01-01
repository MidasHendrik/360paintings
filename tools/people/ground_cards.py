"""Colour cards for ground, water, leaves and sky of Bathers at Asnières: numbers only, no picture"""
import cv2,json,numpy as np,os,sys
from pack import card
H=os.path.dirname(os.path.abspath(__file__))
B=dict(grass=[[560,900,900,1030],[600,1010,760,1050]],lush=[[350,905,520,955]],shade=[[600,1075,760,1100],[440,875,500,892]],dry=[[40,565,80,640],[640,690,740,718]],sand=[[560,760,780,850],[700,800,860,850]],
 reeds=[[1330,806,1480,828]],w0=[[900,562,1150,598]],w1=[[900,640,1150,740]],w2=[[1620,690,1850,880]],w3=[[1650,1000,1850,1200]],leaf=[[440,330,500,450],[290,310,345,400]],leafd=[[1980,410,2140,470],[1750,480,1890,540]],leafr=[[1790,430,1880,480],[1880,170,2000,260]],far=[[1500,525,1640,552]],
 skyl=[[60,40,520,90],[620,40,900,160]],skym=[[620,200,1000,380]],skyr=[[1250,150,1650,360]],skyh=[[560,400,760,450],[1080,420,1480,470]],smoke=[[640,455,770,492]])
I=cv2.imread(H+'/../../public/paintings/seurat.jpg');J={k:np.round(card(I,b,9,1.15,1.12 if k.startswith('sky') or k=='smoke' else {'w0':1.5,'w1':1.7,'w2':1.8,'w3':1.6,'grass':1.35,'lush':1.3,'shade':1.3,'sand':.85,'dry':1.05,'leaf':1.15,'leafd':1.2,'leafr':1.25}.get(k,1.3)),3).tolist() for k,b in B.items()}
open(H+'/../../src/worlds/bathers_cards.js','w').write('// measured in the painting (tools/people/ground_cards.py): five steps of light, each cool, middle, warm\nexport default '+json.dumps(J,separators=(',',':'))+'\n')
R=[]
for k,b in B.items():
    c=np.array(J[k]);row=np.full((54,760,3),235,np.uint8)
    for i in range(5):
        for j in range(3):row[3+j*16:19+j*16,90+i*50:140+i*50]=c[i,j][::-1]*255
    x=350
    for q in b:a=I[q[1]:q[3],q[0]:q[2]];a=cv2.resize(a,(int(min(130,max(20,a.shape[1]*48/a.shape[0]))),48));row[3:51,x:x+a.shape[1]]=a;x+=a.shape[1]+5
    cv2.putText(row,k,(4,30),0,.5,(0,0,0),1);R.append(row)
R+=[R[0]*0]*(len(R)%2);cv2.imwrite('/tmp/cards.jpg',np.vstack([np.hstack(R[i:i+2]) for i in range(0,len(R),2)]))
