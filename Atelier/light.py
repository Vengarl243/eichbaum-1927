sc.camera=camera('01 • Käfertaler Straße',(-38,-90,3.2),(-5,-52,10.05),29,False)
camera('02 • Werk im Stadtbild',(-126,-190,99),(0,-2,9),42,False)
camera('03 • Sudhaus',(-31,12,2.83),(-12,38,11.7),21,False)
camera('04 • Auslieferung',(-20,-71.55,1.46),(-12.6,-63.38,1.61),41,False)
camera('05 • Villa',(-30,-70.3,2.35),(-38,-43,6.28),31,False)
camera('06 • Werkstor',(-26,-74,1.77),(-6,-57,4.87),31,False)
sc.render.engine='CYCLES';sc.cycles.samples=20;sc.cycles.use_denoising=True;sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=2;sc.cycles.sample_clamp_indirect=4
sc.render.resolution_x=2400;sc.render.resolution_y=1350;sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.16
sc.render.image_settings.file_format='PNG';sc.render.filepath='//Kaefertaler_Strasse.png'

for cam in [o for o in sc.objects if o.type=='CAMERA']:
 if cam.name.startswith(('04','06')):
  cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(cam.location-Vector((-13,-63.4,1.3))).length;cam.data.dof.aperture_fstop=2.2;cam.data.dof.aperture_blades=8
