# Local occlusion in the coat, plus dust and reduced reflectance near the road.
def coatshade(mesh,bvh,key):
 mesh.update()
 layer=mesh.color_attributes.new(name='Fellton',type='FLOAT_COLOR',domain='POINT')
 rays=[]
 for j in range(44):
  a=j*2.39996323;h=(j+.5)/22-1;r=sqrt(1-h*h);rays.append(Vector((r*cos(a),r*sin(a),h)))
 values=[]
 for v in mesh.vertices:
  p=v.co;n=v.normal;origin=p+n*.004;shade=0
  for q in rays:
   w=n.dot(q)
   if w<=0:continue
   hit=bvh.ray_cast(origin,q,.68)[3]
   if hit is not None:shade+=w*(1-hit/.68)
  f=(1-.84*min(1,shade/11))*(.48+.52*min(1,p.z/.27))*(.87+.13*max(0,n.z))
  c={'draft':(.614,.483,.395),'clydesdale':(.69,.618,.548),'percheron':(.805,.755,.676)}[key]
  values.extend([t*f for t in c]+[1])
 layer.data.foreach_set('color',np.asarray(values,dtype='f'))
 mesh.color_attributes.active_color=layer
def coatcycles(mesh):
 mat=mesh.materials[0];nt=mat.node_tree;bs=nt.nodes.get('Principled BSDF');base=bs.inputs['Base Color'].links[0].from_socket
 attr=nt.nodes.new('ShaderNodeVertexColor');attr.layer_name='Fellton'
 mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
 nt.links.new(base,mix.inputs[1]);nt.links.new(attr.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],bs.inputs['Base Color'])
 tex=nt.nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=240;tex.inputs['Detail'].default_value=3
 pos=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(pos.outputs['Object'],tex.inputs['Vector'])
 bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.0007;bump.inputs['Strength'].default_value=.38
 nt.links.new(tex.outputs['Fac'],bump.inputs['Height'])
 if bs.inputs['Normal'].links:nt.links.new(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal'])
 nt.links.new(bump.outputs[0],bs.inputs['Normal'])
