"""Blender -b --disable-autoexec MetaV5_Rig.blend --python-exit-code 1 -P Motion/direct.py"""
from pathlib import Path
from math import pi,sin,cos,radians,sqrt
import bpy,json
from mathutils import Vector as V
from bpy_extras.object_utils import world_to_camera_view
root=Path(__file__).resolve().parent;work=root/'.work'
s=bpy.context.scene
def obj(n):return next(o for o in s.objects if o.name.startswith(n))
ctrl=obj('CTRL ');demo=obj('DEMO ');body=obj('Frame   /   Pitch');front=obj('WHEEL   /   Front');rear=obj('WHEEL   /   Rear')
fit=obj('SOLVE   /   Linkage');fork=obj('FORK   /   Slider');trans=obj('SOLVE   /   Transfer')
s.frame_start=1;s.frame_end=390;s.render.fps=30;s.render.fps_base=1;s.render.frame_map_old=s.render.frame_map_new=100
s.timeline_markers.clear();demo.animation_data_clear()
s.render.engine='BLENDER_WORKBENCH';s.render.use_simplify=True;s.render.simplify_subdivision_render=2
sh=s.display.shading;sh.light='STUDIO';sh.studio_light='studio.sl';sh.color_type='MATERIAL';sh.show_specular_highlight=True;sh.show_cavity=True;sh.cavity_type='WORLD';sh.show_object_outline=False
s.display.matcap_ssao_distance=17;s.display.matcap_ssao_samples=5;sh.cavity_ridge_factor=.28;sh.cavity_valley_factor=1.
s.world.color=(.9,.925,.95);s.view_settings.exposure=1.31
s.display.render_aa='8';s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=12
s.render.film_transparent=False;s.render.filepath='//Frames/MetaV5_'
for o in s.objects:
    if o.name.startswith('Floor  /  contact'):o.hide_render=True
bpy.context.view_layer.layer_collection.children[next(c.name for c in s.collection.children if c.name.startswith('20 '))].exclude=False
cuts=[0,72,138,210,312,390]
titles=['整车 · Orbit','前叉 · FOX 36','传动 · Eagle','后悬挂 · VCS','联动 · Return']
collection=bpy.data.collections.new('23   /   动画机位  ·  Cameras');s.collection.children.link(collection)
cams=[]
for i,title in enumerate(titles):
    name='FILM %02d   /   '%(i+1)+title
    d=bpy.data.cameras.new(name);d.type='ORTHO';d.clip_start=1;d.clip_end=18000;d.lens=52
    cam=bpy.data.objects.new(name,d);collection.objects.link(cam);cams.append(cam)
    s.timeline_markers.new(title,frame=cuts[i]+1).camera=cam
    cam.hide_set(True)
def smooth(x):
    x=min(max(0.,x),1.);return x*x*(3-2*x)
def rise(t,a,b):return smooth((t-a)/(b-a))
def pulse(t,a,b,c):return rise(t,a,b)-rise(t,b,c)
def controls(t):
    steer=11*pulse(t,12,42,73)-19*pulse(t,65,88,102)+14*pulse(t,95,117,141)-7*pulse(t,312,345,377)
    f=25*pulse(t,22,38,60)+160*pulse(t,78,99,124)+19*pulse(t,120,129,137)+142*pulse(t,316,331,355)+19*pulse(t,351,358,370)
    r=31*pulse(t,33,49,71)+64*pulse(t,97,113,137)+38*pulse(t,155,170,199)+150*pulse(t,216,257,293)+14*pulse(t,290,299,310)+139*pulse(t,324,342,368)+16*pulse(t,363,371,381)
    # Four crank revolutions plus 154.29 degrees of freewheeling return both wheels to the same phase.
    return steer,f,r
rates=[(1-rise(t,191,220)+rise(t,303,329))*(.75+.25*rise(t,20,70)-.25*rise(t,340,386)) for t in range(390)]
roll=[rise(t,191,220)-rise(t,303,329) for t in range(390)]
rate=sum(rates);idle=sum(roll)
for t in range(391):
    steer,f,r=controls(t)
    for k,v in [('turn',1440*sum(rates[:t])/rate),('coast',(360*5-1440*32/28)*sum(roll[:t])/idle),('fork',f),('rear',r),('steer',steer)]:
        demo[k]=float(v);demo.keyframe_insert(data_path='["'+k+'"]',frame=t+1,group='Studio')
def lerp(a,b,u):return a+(b-a)*u
def key(cam,yaw,elev,span,target,frame):
    y=radians(yaw);p=radians(elev);look=V((sin(y)*cos(p),-cos(y)*cos(p),sin(p)))
    cam.location=target+look*5700;cam.rotation_euler=(-look).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=span
    for prop in ('location','rotation_euler'):cam.keyframe_insert(data_path=prop,frame=frame)
    cam.data.keyframe_insert(data_path='ortho_scale',frame=frame)
def proj(cam,p):
    q=world_to_camera_view(s,cam,p);return [round(1920*q.x,2),round(1080*(1-q.y),2)]
data=[]
for i,cam in enumerate(cams):
    for t in range(cuts[i],cuts[i+1]):
        s.frame_set(t+1);s.camera=cam
        j=t-cuts[i];u=j/(cuts[i+1]-cuts[i]);v=smooth(u)
        steer,f,r=controls(t)
        bf=body.matrix_world;back=rear.matrix_world.translation;fore=front.matrix_world.translation
        if i==0:
            yaw=12+29*v;elev=5+7*v;span=2320+142*v
            target=V((182+16*v,0,199-9*v))
        elif i==1:
            yaw=42-32*v;elev=19-14*v;span=1230-105*v
            target=V((558+70*v,0,488-47*v-.64*f))
        elif i==2:
            yaw=-19+30*v;elev=12-7*v;span=1070-144*v
            target=bf@V((-218+110*v,-47,7+26*v))
        elif i==3:
            yaw=-14+21*v;elev=10-8*v;span=754-138*v
            target=bf@V((48+40*v,-28,225+32*v+.13*r))
        else:
            yaw=-11+23*v;elev=9-4*v;span=2300+20*v
            target=V((182,0,199-40*pulse(t,316,340,370)))
        key(cam,yaw,elev,span,target,t+1)
        bpy.context.view_layer.update()
        contacts=[]
        for wheel in [rear,front]:
            m=wheel.matrix_world
            axis=m.to_3x3().col[1].normalized()
            z=V((0,0,1));down=(axis*axis.z-z).normalized()
            p=m.translation+down*(343)-z*30
            contacts.append([*proj(cam,p),*proj(cam,p+V((100,0,0)))])
        row=dict(frame=t+1,cut=i,span=round(span,3),yaw=yaw,elev=elev,front=round(f,3),rear=round(r,3),shock=round(fit['travel'],3),steer=round(steer,3),crank=round(demo['turn'],4),contacts=contacts)
        data.append(row)
        assert abs(trans['rear']-r)<.005 and abs(trans['fork']-f)<.005
        if t in (0,41,71,99,170,257,342,389):print(t+1,row,flush=True)
for o in [demo]+cams+[c.data for c in cams]:
    for lay in o.animation_data.action.layers:
        for strip in lay.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(1);s.camera=cams[0];s.sync_mode='FRAME_DROP'
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        sp=a.spaces.active;sp.overlay.show_overlays=False;sp.camera=cams[0];sp.use_local_camera=False
        sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=12
        sp.shading.type='SOLID';sp.shading.light='STUDIO';sp.shading.studio_light='studio.sl';sp.shading.color_type='MATERIAL'
for text in bpy.data.texts:
    if text.name.startswith('00 '):
        value=text.as_string().replace('1–240','1–390').replace('按参考图默认隐藏平踏，勾选集合 20 可显示','动画版默认显示平踏，可在集合 20 隐藏')
        text.clear();text.write('动画版 · 13 秒，5 个机位，空格播放。第 258 帧为后轮最大行程。相机在集合 23，控制动画在 DEMO。视频底色、接地阴影及行程数据为导出时合成。\n\n'+value)
(root/'motion.json').write_text(json.dumps(data))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'MetaV5_Motion.blend'))
