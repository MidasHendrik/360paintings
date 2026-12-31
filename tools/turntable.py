"""Eight directions round the main subject, in one picture. python3 tools/turntable.py id x,z distance pitch eye"""
import sys,math,subprocess,cv2,numpy as np
n,c,d,p,e=sys.argv[1:6];x,z=map(float,c.split(','));d=float(d);A=[]
for i in range(8):
    a=i*math.pi/4;A.append(f't{i}:{x+math.sin(a)*d:.3f},{z+math.cos(a)*d:.3f},{a:.3f},{p},{e}')
print(subprocess.run(['python3','tools/shoot.py',n]+A,capture_output=True,text=True).stdout)
I=[cv2.resize(cv2.imread(f'out/t{i}.jpg')[40:760,280:1000],(500,500),interpolation=3) for i in range(8)];cv2.imwrite('out/turn.jpg',np.vstack([np.hstack(I[:4]),np.hstack(I[4:])]))
