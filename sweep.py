"""Sweep the evaluated suspension against the frame. No playback scripts required."""
import bpy,sys
from mathutils.bvhtree import BVHTree
import numpy as np
s=bpy.context.scene;s.frame_set(1)
def obj(n):return next(o for o in s.objects if o.name.startswith(n))
ctrl=obj("CTRL ")
keys={k[:2]:k for k in ctrl.keys()}
for i in ['06','07','08']:ctrl[keys[i]]=0.
limit=int(ctrl.id_properties_ui(keys['04']).as_dict()['max'])
def update(t):
    ctrl[keys['04']]=float(t)
    ctrl.update_tag();bpy.context.view_layer.update()
update(0)
dg=bpy.context.evaluated_depsgraph_get()
shell=obj('Front triangle')
def meshes(*names):
    return [o for o in s.objects if o.type=='MESH' and o.name.startswith(names) and not o.hide_render]
damper=meshes('Air  /','Piston  /')
levers=meshes('Rocker  /  Drive','Rocker  /  Brake','Upper link','Lower link  /  Drive','Lower link  /  Brake','Lower link  /  web')
triangle=meshes('Drive  /  Seatstay','Brake  /  Seatstay','Drive  /  Chainstay','Brake  /  Chainstay','Drive  /  Triangle','Brake  /  Triangle','Drive  /  VCS','Brake  /  VCS')
pairs=[(a,shell) for a in damper+levers+triangle]
pairs+=[(a,b) for a in damper for b in triangle+levers]
pairs+=[(a,b) for a in levers for b in triangle if a.parent!=b.parent]
pairs+=[(a,shell) for a in meshes('Triangle  /','Rocker  /  clevis')]
pairs+=[(a,b) for a in meshes('Idler  /') for b in triangle+levers]
pairs+=[(a,b) for a in damper for b in meshes('VCS cradle')]
pairs+=[(a,b) for a in damper for b in meshes('Triangle  /','Shock mount  /') if not (a.name.startswith("Air  /  front eye") and b.name.startswith('Shock mount'))]
geometry={}
for o in set(sum(([a,b] for a,b in pairs),[])):
    e=o.evaluated_get(dg);m=e.to_mesh()
    v=np.empty((len(m.vertices),3),dtype=np.float32)
    m.vertices.foreach_get('co',v.ravel())
    m.calc_loop_triangles()
    tri=np.empty((len(m.loop_triangles),3),dtype=np.int32)
    m.loop_triangles.foreach_get('vertices',tri.ravel())
    geometry[o]=v,tri.tolist()
    e.to_mesh_clear()
def tree(o):
    if o not in cached:
        v,t=geometry[o]
        mat=np.array(o.matrix_world,dtype=np.float32)
        pts=v@mat[:3,:3].T+mat[:3,3]
        cached[o]=BVHTree.FromPolygons(pts.tolist(),t,all_triangles=True)
    return cached[o]
result={}
cached={}
step=int(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv and sys.argv[-1].isdigit() else 1
for z in sorted(set(range(0,limit+1,step))|{limit}):
    update(z)
    cached={shell:tree(shell)}
    for a,b in pairs:
        if tree(a).overlap(tree(b)):result.setdefault((a.name,b.name),[]).append(z)
for k,poses in result.items():print(*k,poses[0],poses[-1],len(poses),flush=True)
print('Stroke',limit,'step',step,'pairs',len(pairs),'overlaps',len(result),flush=True)
assert not result
