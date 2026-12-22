C=studio
s.render.engine='CYCLES'
s.cycles.samples=6 if draft else 40
s.cycles.max_bounces=6
s.cycles.use_denoising=True
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=.04 if draft else .014
try:
    cp=bpy.context.preferences.addons['cycles'].preferences
    cp.compute_device_type='METAL'
    for device in cp.get_devices_for_type('METAL'):device.use=device.type=='METAL'
    s.cycles.device='GPU'
except:pass
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.world=bpy.data.worlds.new('Light tent'); s.world.use_nodes=True
nt=s.world.node_tree; nodes=nt.nodes
bg=nodes.get('Background');bg.inputs[0].default_value=(.7,.76,.82,1);bg.inputs[1].default_value=.205
def wire(a,i,b,j):nt.links.new(a.outputs[i],b.inputs[j])
mix=nodes.new('ShaderNodeMixShader');bgcam=nodes.new('ShaderNodeBackground')
path=nodes.new('ShaderNodeLightPath');wire(path,0,mix,0);wire(bg,0,mix,1);wire(bgcam,0,mix,2);wire(mix,0,nodes.get('World Output'),0)
tex=nodes.new('ShaderNodeTexCoord');dist=nodes.new('ShaderNodeVectorMath');dist.operation='DISTANCE';dist.inputs[1].default_value=(.51,.57,0)
wire(tex,'Window',dist,0);ramp=nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(1.8,1.85,1.9,1);ramp.color_ramp.elements[1].color=(1.04,1.1,1.16,1)
wire(dist,'Value',ramp,0);wire(ramp,0,bgcam,0)
center=pt(826,841)
def area(n,loc,watts,w,h,col):
    data=bpy.data.lights.new(n,'AREA');data.energy=watts*1e6;data.color=col;data.shape='RECTANGLE';data.size=w;data.size_y=h
    o=obj(n,data);o.location=center+V(loc);o.rotation_euler=(-V(loc)).to_track_quat('-Z','Y').to_euler()
area('Key   /   overhead',(-350,-520,930),22,1300,330,(1,.95,.91))
area('Rim   /   strip',(200,520,710),34,1350,270,(1,.97,.94))
area('Fill   /   front',(760,-840,130),6,350,880,(.9,.96,1))
area('Edge   /   left',(-920,-120,410),14,230,920,(1,.93,.86))
area('Strip   /   underside',(-90,-440,-820),2,1200,100,(.97,.95,1))
def cam(n,offset,width,center=center):
    d=bpy.data.cameras.new(n);o=obj(n,d)
    d.type='ORTHO';d.ortho_scale=width;d.clip_start=2;d.clip_end=12000
    o.location=center+V(offset).normalized()*3000
    o.rotation_euler=(-V(offset)).to_track_quat('-Z','Y').to_euler();return o
front=cam('01   /   Drive side',(0,-1,0),1160)
hero=cam('02   /   Three-quarter',(.69,-1,.5),1090,pt(809,871))
back=cam('03   /   Back',(-.55,1,.45),1240,pt(820,845))
detail=cam('04   /   Detail',(.36,-1,.21),435,pt(900,991))
s.camera=hero
s.render.resolution_x=1250 if draft else 2560;s.render.resolution_y=round(s.render.resolution_x*.75)
s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.film_transparent=False
for o in studio.objects:o.hide_set(True)
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        sp=a.spaces.active;sp.clip_start=.8;sp.clip_end=30000;sp.overlay.show_overlays=False
        sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.shading.studio_light='paint.sl';sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD';sp.shading.curvature_ridge_factor=1.3;sp.shading.show_specular_highlight=True
        sp.region_3d.view_distance=1130;sp.region_3d.view_location=pt(809,871);sp.region_3d.view_rotation=hero.rotation_euler.to_quaternion();sp.region_3d.view_perspective='ORTHO'
for o in bpy.context.scene.objects:
    if o.type=='MESH' and o not in list(logo.objects):
        bm=bmesh.new();bm.from_mesh(o.data);bad=sum(not e.is_manifold for e in bm.edges);bm.free()
        if bad:print('Open edges:',o.name,bad)
print('Objects',len(s.objects))
if not draft:bpy.ops.wm.save_as_mainfile(filepath=str(root/'MetaV5.blend'))
for n,o in [('Side',front),('Hero',hero),('Reverse',back),('Detail',detail)]:
    if n.lower() not in args:continue
    s.camera=o;s.render.filepath=str(root/('.work' if draft else '')/(n+'.png'))
    bpy.ops.render.render(write_still=True)
