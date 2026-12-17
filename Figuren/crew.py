import os;ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # project root
import bpy
from mathutils import Vector
sc=bpy.context.scene
cam=sc.camera
sc.render.resolution_x=1024;sc.render.resolution_y=602;sc.cycles.samples=4
for k,pos,to in [('crew',(25,-61.5,1.58),(27.5,-57.5,1.06)),('office',(-43,-61,1.66),(-46,-59.2,1.03)),('crew2',(-.4,-52.7,1.6),(-2.94,-49.2,1.02))]:
 cam.location=pos;cam.rotation_euler=(Vector(to)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=37
 sc.render.filepath=ROOT+'/Figuren/'+k+'.png';bpy.ops.render.render(write_still=True)
