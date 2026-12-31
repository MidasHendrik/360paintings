# the painting without the things that stand on the beach: this is where every mark in the world takes its colour
import cv2,numpy as np
p=cv2.imread('public/paintings/lemmen.jpg');H,W=p.shape[:2];k=W/1200
o=p.astype(np.float32)
def patch(poly,dx,dy,soft=9):
    global o
    m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[np.int32(np.float32(poly)*k)],255);m=cv2.dilate(m,np.ones((9,9)));a=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),soft/2)[...,None];a=np.clip(a*1.6-.3,0,1)
    M=np.float32([[1,0,-dx*k],[0,1,-dy*k]]);s=cv2.warpAffine(o,M,(W,H),flags=1,borderMode=cv2.BORDER_REFLECT);o=o*(1-a)+s*a
# mast above the water line, sail, hull with its dark foot
patch([[374,370],[400,370],[414,470],[436,535],[456,552],[456,600],[438,618],[330,612],[305,596],[352,578],[386,560],[384,470]],-92,-9)
patch([[755,785],[790,785],[790,935],[755,935]],-42,0)
patch([[-5,835],[60,835],[60,898],[-5,905]],75,8)
cv2.imwrite('public/world/lemmen_ink.webp',np.clip(o,0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,88])
