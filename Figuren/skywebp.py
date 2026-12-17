import os;ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # project root
import bpy,numpy as np,sys
im=bpy.data.images.load(ROOT+'/docs/sky.hdr')
w,h=im.size;pix=np.empty(w*h*4,'f');im.pixels.foreach_get(pix);pix=pix.reshape(h,w,4)[:,:,:3]
s=float(np.percentile(pix,99.7))
x=np.clip(pix/s,0,1);x=np.where(x<=.0031308,x*12.92,1.055*np.power(x,1/2.4)-.055)
out=np.concatenate([x,np.ones((h,w,1),'f')],2).astype('f')
o=bpy.data.images.new('sky',w,h,alpha=False,float_buffer=False);o.colorspace_settings.name='Non-Color'
o.pixels.foreach_set(out.ravel());o.filepath_raw=ROOT+'/Claude/sky.png';o.file_format='PNG';o.save()
print('SKYSCALE',s,w,h,'clipped fraction',float((pix>s).mean()))
