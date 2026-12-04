import os
import cv2
U='' + os.environ.get('UPLOADS', '/tmp/uploads') + '/'
S='' + os.environ.get('MV_DIR', '/tmp/mv') + '/kf/'
# key: (file, crop-centre x as fraction of width)
M={'m01':('b2d45b58-image.jpg',0.60),'m02':('2d79cbbe-image.png',0.53),'m03':('32ba03ae-image.png',0.55),
   'm04':('9b349227-image.png',0.50),'m05':('90581a32-image.jpg',0.5),'m06':('2e80f521-image.jpg',0.5),
   'm07':('7fa6af9e-image.jpg',0.5),'m08':('354d2e5a-image.jpg',0.60),'m09':('30fa01f0-image.jpg',0.49)}
for k,(f,cx) in M.items():
    im=cv2.imread(U+f); h,w=im.shape[:2]
    cw=min(w,int(round(h*9/16))); ch=min(h,int(round(cw*16/9)))
    x0=int(min(max(cx*w-cw/2,0),w-cw)); y0=max(0,(h-ch)//2)
    c=im[y0:y0+ch,x0:x0+cw]
    cv2.imwrite(S+k+'.png',c); print(k,c.shape)
