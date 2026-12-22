import bpy,bmesh
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
s=bpy.context.scene
obs=s.objects
c={int(k.name[:2]):k for k in s.collection.children}
def parts(k,*match):
    return [o for o in c[k].objects if o.type in ('MESH','CURVE') and (not match or o.name.startswith(match))]
def overlaps(left,right):
    def get(o):
        if o not in trees:
            ev=o.evaluated_get(dg);me=ev.to_mesh()
            bm=bmesh.new();bm.from_mesh(me);bm.transform(ev.matrix_world)
            trees[o]=BVHTree.FromBMesh(bm);bm.free();ev.to_mesh_clear()
        return trees[o]
    for o in left:
        for oo in right:
            if o!=oo and (pairs:=get(o).overlap(get(oo))):
                me=o.evaluated_get(dg).to_mesh();inv=obs['Frame   /   Pitch'].matrix_world.inverted()
                pp=[inv @ o.matrix_world @ me.polygons[k].center for k,j in pairs]
                print(o.name,'vs',oo.name,'range',[(round(min(p[z] for p in pp)),round(max(p[z] for p in pp))) for z in range(3)])
bpy.context.view_layer.layer_collection.children[c[20].name].exclude=False
ctrl=next(o for o in c[0].objects if o.name.startswith('CTRL'))
for i,(f,r,a,turn) in enumerate([(0,0,0,0),(160,150,0,90),(160,0,35,154),(0,150,-35,180),(91,90,18,270),(125,135,-16,65)]):
    print('sample',i,f,r,a,turn,flush=True)
    for key in list(ctrl.keys()):
        if key[:2] in ('01','02','03','04','08'):ctrl[key]=float({'01':turn,'02':a,'03':f,'04':r,'08':0}[key[:2]])
    ctrl.update_tag();s.frame_set(i+1)
    dg=bpy.context.evaluated_depsgraph_get()
    print('travel',obs['SOLVE   /   Transfer']['rear'],obs['SOLVE   /   Linkage']['travel'])
    trees={}
    overlaps(parts(13, "Rotor  /  swept"),parts(12,"Fork  /  magnesium","Fork  /  brake boss")+parts(3,"Brake  /  Seatstay","Brake  /  Chainstay"))
    overlaps(parts(11,'Tread','Tyre  /  reinforced'),parts(1)+parts(6)+parts(12))
    overlaps(parts(10,'Tread','Tyre  /  reinforced'),parts(1)+parts(3)+parts(6)+parts(4,'Rocker','Lower link')+parts(17))
    overlaps(parts(3,'Seatstay bridge','Drive  /  Seatstay','Brake  /  Seatstay'),parts(1))
    overlaps(parts(5,'Air sleeve','Stanchion','Reservoir'),parts(1))
    overlaps(parts(16),parts(3)+parts(6)+parts(4,'Rocker','Lower link')+parts(10,'Tread','Tyre  /  reinforced')+parts(14,'Crank arm','Chain guide'))
    overlaps(parts(14,'Crank arm'),parts(3)+parts(6)+parts(4,'Rocker','Lower link')+parts(1))
    overlaps(parts(20),parts(3)+parts(6)+parts(4,'Rocker','Lower link')+parts(1)+parts(10,'Tread'))
    overlaps(parts(13,'Caliper'),parts(10,'32   /   crossed')+parts(11,'32   /   crossed'))
    overlaps(parts(15,'Derailleur  /  long','Derailleur  /  cage'),parts(10,'32   /   crossed'))
    overlaps(parts(12,'Fork  /  sculpted','Fork  /  mudguard'),parts(12,'Fork  /  crown','Fork  /  shoulder'))
    overlaps(parts(19,'Front  /  hydraulic'),parts(11,'Tread','Tyre  /  reinforced'))
    overlaps(parts(16),parts(4,'Rocker','Lower link')+parts(5)+parts(1))
    overlaps(parts(5),parts(1)+parts(4,'Tie'))
    if s.get('Idler'):
        overlaps(parts(23),parts(3)+parts(6)+parts(14)+parts(20)+parts(10,'Tread','Tyre  /  reinforced'))
        overlaps(parts(16),parts(23))
