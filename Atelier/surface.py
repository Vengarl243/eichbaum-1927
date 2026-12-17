# Scanned, repeating CC0 PBR surfaces from Poly Haven.
mapping={
'Klinker':('factory_brick',1.9),'Ocker':('brick_wall_07',1.93),'Brand':('brick_wall_11',4.3),
'Biberschwanz':('clay_roof_tiles_03',3.3),'Zinnober':('clay_roof_tiles',4.1),'Schiefer':('grey_roof_tiles',3.2),
'Granit':('cobblestone_floor_05',1.64),'Strasse':('cobblestone_03',2.45),'Sockel':('large_sandstone_blocks',3.25),
'Kalk':('grey_plaster_02',1.98),'Sand':('old_sandstone_02',2.16),'Lehm':('old_sandstone_02',2.2),'Creme':('grey_plaster_02',2.25),
'Gras':('grass_path_2',2),'Kies':('leaf_scattered_gravel',2.3),'Brett':('oak_wood_planks',1),'Eiche':('oak_wood_planks',1.1),'Holz':('oak_wood_planks',1.32),
'Tor':('oak_wood_planks',1.64),'Flasche':('oak_wood_planks',1.4)}
def imagefile(path,raw=False):
 im=bpy.data.images.load(str(path),check_existing=True)
 if raw:im.colorspace_settings.name='Non-Color'
 return im
for k,(asset,scale) in mapping.items():
 tiles[k]=scale
 mat=mats[k];nt=mat.node_tree;link=nt.links.new;bs=nt.nodes.get('Principled BSDF')
 for j,(what,inp) in enumerate([('Diffuse','Base Color'),('Rough','Roughness'),('nor_gl','Normal')]):
  tex=nt.nodes.new('ShaderNodeTexImage');tex.location=(-1020,350-j*340);tex.image=imagefile(D/(asset+'_'+what+'.jpg'),j>0)
  out=tex.outputs[0]
  if j==2:
   node=nt.nodes.new('ShaderNodeNormalMap');node.location=(-270,-290);node.inputs[0].default_value=.92
   link(out,node.inputs['Color']);out=node.outputs[0]
  link(out,bs.inputs[inp])
for k in ('Glas','Schimmer','Himmel','Dunkel'):
 bs=mats[k].node_tree.nodes.get('Principled BSDF')
 bs.inputs['Base Color'].default_value=rgb(dict(Glas='192128',Schimmer='2c3638',Himmel='424b4c',Dunkel='141a1b')[k])
 bs.inputs['Roughness'].default_value=.126;bs.inputs['Metallic'].default_value=.38
for k,h in [('Kupfer','466d63'),('Zink','53575b'),('Gold','875d34'),('Messing','c69350'),('Fuchs','70361f'),('Braun','382519'),('Haut','b67c5b'),('Leder','2e1d17'),('Eisen','232423'),('Kies','786c57'),('Laub1','384620'),('Tisch','7f8275')]:
 mats[k].node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=rgb(h)
