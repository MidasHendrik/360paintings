"""The place of the painter, measured in the picture of 1920 x 2153: vanishing point, height of the eye, distance"""
import numpy as np
W,H=1920,2153;CX,HZ=615.,930.;F=3633.;E=1.145
def px(p):
    p=np.asarray(p,float);d=-p[...,2];return np.stack([CX+p[...,0]/d*F,HZ+(E-p[...,1])/d*F],-1)
def P(x,y,d):return np.array([(x-CX)/F*d,E-(y-HZ)/F*d,-d])
