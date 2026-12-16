import cv2,numpy as np,sys
tags=sys.argv[2:]; out=sys.argv[1]; rows=[]
for t in tags:
    ims=[]; Vs=[]; d5=[]; S=[]
    for f in (170,200,230,260):
        im=cv2.imread('out_%s_clearA/f_%04d.png'%(t,f)); im=cv2.flip(im,1)   # comb ist gespiegelt
        s=cv2.resize(im,(270,480),interpolation=cv2.INTER_AREA); h=cv2.cvtColor(s,cv2.COLOR_BGR2HSV); v=h[...,2].astype(float)/2.55
        Vs.append(v.mean()); d5.append(np.percentile(v,5)); S.append(h[...,1].mean()/2.55); ims.append(s)
    r=np.concatenate(ims,1); txt='%s  V %.1f  dunkel5 %.1f  Sat %.1f'%(t,np.mean(Vs),np.mean(d5),np.mean(S))
    cv2.putText(r,txt,(8,28),0,0.8,(0,0,0),4); cv2.putText(r,txt,(8,28),0,0.8,(255,255,255),2); rows.append(r); print(txt)
cv2.imwrite(out,np.concatenate(rows,0),[cv2.IMWRITE_JPEG_QUALITY,88])
