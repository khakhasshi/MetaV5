# Keep the frame's light rig and expand its coverage for the full bicycle.
C=studio
for o in list(studio.objects):
    if o.type=='CAMERA':bpy.data.objects.remove(o,do_unlink=True)
    elif o.type=='LIGHT':
        o.location=pt(980,907)+1.72*(o.location-pt(826,841))
        o.data.energy*=3.16;o.data.size*=1.63;o.data.size_y*=1.55
for node in s.world.node_tree.nodes:
    if node.type=='VALTORGB':
        node.color_ramp.elements[0].color=(3.5,3.54,3.56,1)
        node.color_ramp.elements[1].color=(1.94,2,2.06,1)
    if node.type=='BACKGROUND' and not node.inputs[0].is_linked:node.inputs[1].default_value=.31
def camera(n,offset,span,target):
    d=bpy.data.cameras.new(n);o=obj(n,d);d.type='ORTHO';d.ortho_scale=span
    d.clip_start=1;d.clip_end=25000
    o.location=target+V(offset).normalized()*5800
    o.rotation_euler=(-V(offset)).to_track_quat('-Z','Y').to_euler()
    return o
front=camera('01   /   Profile',(.024,-1,.035),2150,pt(982,965))
hero=camera('02   /   Perspective',(.61,-1,.325),2190,pt(982,967))
reverse=camera('03   /   Reverse',(-.65,1,.39),2310,pt(983,924))
detail=camera('04   /   Transmission',(-.27,-1,.18),880,pt(562,1150))
cockpit=camera('05   /   Cockpit',(.82,-1,.52),1050,pt(1292,578))
s.camera=hero
# Feathered contact patches on the floor, transparent between wheels.
shadow=material('Studio  /  contact','17181c',0,1)
nt=shadow.node_tree;nd=nt.nodes;sh=nd.get('Principled BSDF')
tex=nd.new('ShaderNodeTexCoord');dist=nd.new('ShaderNodeVectorMath');dist.operation='DISTANCE';dist.inputs[1].default_value=(.5,.5,0)
nt.links.new(tex.outputs['UV'],dist.inputs[0]);ramp=nd.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].color=(.85,.85,.85,1);ramp.color_ramp.elements[1].position=.5;ramp.color_ramp.elements[1].color=(0,0,0,1)
ramp.color_ramp.elements.new(.155).color=(.26,.26,.26,1);ramp.color_ramp.interpolation='EASE'
nt.links.new(dist.outputs['Value'],ramp.inputs[0]);nt.links.new(ramp.outputs[0],sh.inputs['Alpha'])
for x in (352,1623):
    for size,dep in [(820,410),(310,140)]:
        p=pt(x,1501-.0005*size)
        o=mesh('Floor  /  contact',[p+X*(i*size)+Y*(j*dep) for i,j in [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]],[(0,1,2,3)],shadow,False)
        uv=o.data.uv_layers.new()
        for i,t in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=t
        o.visible_shadow=False
for o in studio.objects:o.hide_set(True)
# Keep the editable frame and assemble components under separate parents.
bpy.context.view_layer.update()
bike=obj('META V5  /  整车',None,main);bike.empty_display_size=40;assembly.parent=bike
for col in new+[pedals]:
    pivot={rw:axle,fw:fa,fork:head,bars:head,drive:axle,saddle:seat,brakes:bb,cranks:bb,chain:bb,hoses:head,pedals:bb}[col]
    ref=obj(col.name+'  /  组',None,col);ref.location=pivot;ref.empty_display_size=18;ref.parent=bike
    for ob in col.objects:
        if ob==ref:continue
        if ob.type=='MESH' and ob.location.length<.001:
            ctr=sum((V(x) for x in ob.bound_box),V())/8
            ob.data.transform(Matrix.Translation(-ctr));ob.location=ctr
        ob.location-=pivot;ob.parent=ref
for o in jigs.objects:
    if not o.parent:o.parent=bike
bpy.context.view_layer.layer_collection.children[pedals.name].exclude=True
for f in set(fonts.values()):
    if f.filepath.startswith("<builtin>") or f.name=="Bfont":continue
    bpy.data.fonts.remove(f,do_unlink=True)
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        sp=a.spaces.active;sp.overlay.show_overlays=False;sp.clip_end=35000
        sp.region_3d.view_location=pt(982,965);sp.region_3d.view_rotation=Quaternion(Z,.22)@Quaternion(X,1.45);sp.region_3d.view_distance=1760;sp.region_3d.view_perspective='ORTHO'
s.render.engine='CYCLES';s.cycles.samples=5 if draft else 24;s.cycles.adaptive_threshold=.05 if draft else .022
s.cycles.use_denoising=True;s.cycles.max_bounces=5;s.cycles.device='GPU'
cp=bpy.context.preferences.addons['cycles'].preferences;cp.compute_device_type='METAL'
for d in cp.get_devices_for_type('METAL'):d.use=d.type=='METAL'
s.render.resolution_x=1550 if draft else 2880;s.render.resolution_y=round(s.render.resolution_x*.625)
s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
bpy.context.view_layer.update()
print('Objects',len(s.objects),'external',bpy.utils.blend_paths(absolute=True),flush=True)
output=root/('.work' if draft else 'Bike')
output.mkdir(exist_ok=True)
if not draft:bpy.ops.wm.save_as_mainfile(filepath=str(root/'MetaV5_Bike.blend'))
for n,cam in [('Profile',front),('Perspective',hero),('Reverse',reverse),('Transmission',detail),('Cockpit',cockpit)]:
    if n.lower() not in args:continue
    s.camera=cam;s.render.filepath=str(output/(n+'.png'));bpy.ops.render.render(write_still=True)
if 'pedals' in args:
    bpy.context.view_layer.layer_collection.children[pedals.name].exclude=False
    s.camera=camera('Pedals',(.44,-1,.65),624,pt(805,1132,-52))
    s.render.filepath=str(output/'Pedals.png');bpy.ops.render.render(write_still=True)
