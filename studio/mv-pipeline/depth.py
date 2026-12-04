import os
import onnxruntime as ort, numpy as np, cv2, glob, os
S=os.environ.get('MV_DIR', '/tmp/mv')
sess=ort.InferenceSession(S+'/models/onnx/model.onnx',providers=['CPUExecutionProvider'])
inp=sess.get_inputs()[0].name
for f in sorted(glob.glob(S+'/kf/m*.png')):
    im=cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2RGB)
    h,w=im.shape[:2]
    x=cv2.resize(im,(518,910),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255.
    x=(x-[0.485,0.456,0.406])/[0.229,0.224,0.225]
    x=x.transpose(2,0,1)[None].astype(np.float32)
    d=sess.run(None,{inp:x})[0].squeeze()
    d=cv2.resize(d,(w,h),interpolation=cv2.INTER_CUBIC)
    d=(d-d.min())/(d.max()-d.min()+1e-6)
    d=cv2.GaussianBlur(d,(0,0),3)
    np.save(S+'/depth/'+os.path.basename(f)[:-4]+'.npy',d.astype(np.float32))
    cv2.imwrite(S+'/depth/'+os.path.basename(f)[:-4]+'.jpg',(d*255).astype(np.uint8))
    print(f, d.shape)
