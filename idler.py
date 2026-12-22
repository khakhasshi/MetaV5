"""Fixed spider and smooth roller. All dimensions mm in the frame's local axes."""
import bpy,bmesh
from math import pi,cos,sin
def toolkit(col,body,prefix):
    def part(name,parent,v,f,mat,bev):
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],f);mesh.update()
        bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(mesh);bm.free()
        obj=bpy.data.objects.new(prefix+name,mesh);col.objects.link(obj);obj.parent=parent
        mesh.materials.append(next(m for m in bpy.data.materials if m.name.startswith('%02d  '%mat)))
        b=obj.modifiers.new('Machined edges','BEVEL');b.width=bev;b.segments=3;b.harden_normals=True
        obj.modifiers.new('Surface','WEIGHTED_NORMAL')
        return obj
    def ring(name,parent,c,d,r,inner,width,mat,bev=.25,count=64):
        v=[];f=[]
        for i in range(count):
            a=i*2*pi/count
            for rad,h in [(inner,-1),(r(i) if callable(r) else r,-1),(r(i) if callable(r) else r,1),(inner,1)]:
                v.append((c.real+rad*cos(a),d+h*width/2,c.imag+rad*sin(a)))
            for k in range(4):
                u=i*4+k;w=i*4+(k+1)%4;f.append((u,w,(w+4)%(count*4),(u+4)%(count*4)))
        return part(name,parent,v,f,mat,bev)
    def plate(name,parent,poly,d,width,mat,bev):
        v=[(p.real,d+sign*width/2,p.imag) for sign in (-1,1) for p in poly];l=len(poly)
        return part(name,parent,v,[list(range(l)),list(range(l,2*l))]+[(i,(i+1)%l,(i+1)%l+l,i+l) for i in range(l)],mat,bev)
    def disk(name,c,d,r,width,mat,bev=.35,n=64):
        return plate(name,body,[c+r*complex(cos(i*2*pi/n),sin(i*2*pi/n)) for i in range(n)],d,width,mat,bev)
    return ring,plate,disk
def install(s,col,M,body,rotor):
    ring,plate,disk=toolkit(col,body,'Idler  /  ')
    y=M.lateral[4];n=M.teeth[4];R=M.radii[4]
    I=M.I;mount=M.S+30j
    plate('Carrier',body,[I-10+5j,I+11j,mount+6+10j,mount+11,mount+5-10j,I-3-10j],-62.1,2.8,5,1.2)
    disk('Mount',mount,-40,7,43,8)
    disk('Mount cap',mount,-64,6.3,2.4,8)
    disk('Mount drive',mount,-65.2,2.9,.4,7,.08,6)
    disk('Spindle',I,-66,6,15,8)
    ring('Spacer',body,I,-64,10,6,3,8)
    ring('Bearing',rotor,0j,y,12,6.05,5.2,8)
    ring('Seal',rotor,0j,y-2.6,10.5,7,1,2,.14)
    ring('Boss',rotor,0j,y,14.6,11.9,4.4,5)
    disk('Axle cap',I,y-4,7.6,2.9,5,.5)
    disk('Hex recess',I,y-5.45,3.6,.45,7,.12,6)

    # Narrow replaceable rolling surface, an outer guide lip, and an open inboard exit.
    ring('Core',rotor,0j,y,18.85,13.8,4.1,8)
    ring('Track',rotor,0j,y,R-3.78,18.4,2.55,4,.18,128)
    ring('Flange base',rotor,0j,y-3.1,18.2,12.1,3.6,5)
    ring('Guide lip',rotor,0j,y-5.1,24.5,12,1.55,5,.42)
    ring('Trim',rotor,0j,y-5.88,21.6,20.65,.19,2,.05)
    for j in range(6):
        a=j*pi/3;u=complex(cos(a),sin(a))
        plate('Recess %02d'%j,rotor,[u*complex(x,z) for x,z in [(14,-2),(15,-3),(18,-2),(19,2),(17,3),(14,2)]],y-5.93,.18,7,.08)
