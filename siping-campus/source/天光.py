import cv2,numpy as np
from pathlib import Path
src=Path(__file__).resolve().parent
sky=cv2.imread(str(src.parent/'材质/sky.hdr'),-1)[:,:,::-1]
assert sky.shape==(2048,4096,3)
print(np.unravel_index(sky.argmax(),sky.shape),np.percentile(sky[:1000],[1,10,50,75,95,99,100]))
np.dstack([np.minimum(sky,95),np.ones((2048,4096),'f')]).astype('f2').tofile(src.parent/'.work/sky.bin')
