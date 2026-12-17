import os;ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # project root
import bpy,numpy as np
im=bpy.data.images.load(ROOT+'/Atelier/data/sky.hdr')
pix=np.empty(len(im.pixels),'f');im.pixels.foreach_get(pix);pix=pix.reshape(im.size[1],im.size[0],4)[:,:,:3]
print('sun',np.unravel_index(pix[:,:,0].argmax(),pix.shape[:2]),pix.max(),pix[1024:].mean(axis=(0,1)),np.minimum(pix[1024:],10).mean(axis=(0,1)))
