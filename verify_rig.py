"""Reopen the saved rig and check the actual evaluated animation, including the generated meshes."""
import bpy,math,numpy as np,json,sys
from mathutils import Vector as V
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
import mechanics as M
if bpy.context.scene.get("Idler"):M.idler()
from mechanics import A,S,K,L,T,H,B,G,J,HEAD,FRONT,N,teeth,sense,radii,lateral
from math import pi,sin,cos
s=bpy.context.scene;obs=s.objects
def find(n):return next(o for o in obs if o.name.startswith(n))
ctrl=find('CTRL ');d=find('SOLVE   /   Transfer');fit=find('SOLVE   /   Linkage')
swing=find('LINK   /   Chain');stay=find('LINK   /   Seat');rock=find('LINK   /   Rock')
rod=find('SHOCK   /   Piston');shock=find('SHOCK   /   Air')
steer=find('STEER ');front=find('WHEEL   /   Front');rear=find('WHEEL   /   Rear');body=find('Frame   /   Pitch')
chain=find('CHAIN ');crank=find('DRIVE   /   Crank');guide=find('DRIVE   /   Guide');jockey=find('DRIVE   /   Tension 12')
def v(z):return V((z.real,0,z.imag))
def loc(ob,p=0j):return inv @ (ob.matrix_world @ v(p))
def evaluated(o):
    vert=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices
    q=np.empty(len(vert)*3,dtype=np.float32);vert.foreach_get('co',q)
    return q.reshape((-1,3))
def props(**kw):
    for k in ctrl.keys():
        if 'p'+k[:2] in kw:ctrl[k]=float(kw['p'+k[:2]])
    ctrl.update_tag();bpy.context.view_layer.update()
err={}
def measure(k,u):err[k]=max(err.get(k,0.),float(abs(u)))
def norm(a):return np.linalg.norm(a,axis=-1)
def verify(t):
    global inv
    s.frame_set(t);inv=body.matrix_world.inverted()
    q,u,h,g,lo,rr,hi,angle=M.rear(d['rear'])
    for ob,p,ref in [(rear,0j,q),(stay,A-L,q),(stay,T-L,u),(rock,T-K,u),(rock,H-K,h),(swing,L-S,L if not d["rear"] else q+(L-A)*complex(cos(hi),sin(hi))),(rod,0j,h),(shock,0j,B),(guide,0j,g),(crank,0j,0j)]:
        measure('joint_mm',(loc(ob,p)-v(ref)).length)
    measure('damper_axis_mm',(loc(shock,(H-B)*(1-fit['travel']/abs(H-B)))-loc(rod)).length)
    measure('fork_mm',(loc(front)-V((d['fx'],d['fy'],d['fz']))).length)
    measure('rear_ground_mm',rear.matrix_world.translation.z-A.imag)
    measure('fork_axis_mm',(loc(steer,complex(.4305111,-.9025853)*125)-v(HEAD+complex(.4305111,-.9025853)*125)).length)
    measure('cassette_rad',((find('DRIVE   /   Cassette').rotation_euler.y-rear.rotation_euler.y)+d['coast'])-gear_offset)
    measure('pedal_level_rad',find('PEDAL   /   R').matrix_world.to_euler().y)
    data=evaluated(chain).reshape(N,-1,3)
    # Project the template's pin centre and next pin centre into each realised link.
    endpoints=pinmatrix @ data
    pins=endpoints[:,0];mates=endpoints[:,1]
    gap=norm(mates[:,None,:]-pins[None,:,:])
    measure('chain_gap_mm',gap.min(axis=1).max())
    measure('pitch_delta_mm',abs(norm(pins-mates)-12.7).max())
    # Independently compute the intended pin positions from the joint model.
    z=M.solve(d['rear']);expected=[]
    for i in range(N):
        a=(i+d['phase'])%N
        ix=max(q for q,k in enumerate(M.order) if z['s'+str(k)]<=a);k=M.order[ix];j=M.order[(ix+1)%len(M.order)]
        def circle(k,x):
            p=complex(z['x'+str(k)],z['z'+str(k)])
            theta=z['a'+str(k)]+sense[k]*2*pi*(x-z['s'+str(k)])/teeth[k]
            q=p+radii[k]*complex(cos(theta),sin(theta))
            return np.array([q.real,lateral[k],q.imag])
        b=z['b'+str(k)];p=circle(k,min(a,b))
        if a>b:p+=(circle(j,z['s'+str(j)])-p)*((a-b)/z['d'+str(k)])
        expected.append(p)
    measure('chain_position_mm',norm(np.array(expected)[:,None,:]-pins[None,:,:]).min(axis=1).max())
s.frame_set(1)
gear_offset=find('DRIVE   /   Cassette').rotation_euler.y-rear.rotation_euler.y
template=evaluated(find('Inner plate'))
print('Template',template.shape,flush=True)
# Restrict the affine fit to the roller and rivet so alternating plate depths are irrelevant.
ids=np.where((abs(template[:,1])<1.65)|(abs(template[:,1])>3.5))[0]
pinmatrix=np.zeros((2,len(template)))
pinmatrix[:,ids]=np.array([[0,0,0,1],[12.7,0,0,1]]) @ np.linalg.pinv(np.column_stack((template[ids],np.ones(len(ids)))))
for t in range(1,241):
    verify(t)
    if t in [1,65,120,240]:print(t,err,flush=True)
props(p08=0,p01=0,p02=0,p03=0,p04=0,p05=0)
verify(1);baseline=d['rear_spin']
props(p01=360)
verify(49)
measure('ratio_rad',d['rear_spin']-baseline-2*pi*32/28)
measure('rolling_rad',d['front_spin']-d['rear_spin']*373/373)
before=evaluated(chain)
props(p05=360)
verify(70)
measure('freewheel_chain_mm',norm(before-evaluated(chain)).max())
measure('coasting_rad',d['rear_spin']-baseline-2*pi*(32/28+1))
props(p01=67,p02=35,p03=160,p04=150,p05=0)
verify(16)
props(p01=218,p02=-35,p03=0,p04=150)
verify(27)
props(p01=45,p02=0,p03=0,p04=0,p07=1)
verify(2)
measure('rollout_mm',find('Motion   /   Rollout').location.x-373*pi/4*32/28)
curves=[f for o in list(obs)+list(bpy.data.node_groups) if o.animation_data for f in o.animation_data.drivers]
bad=[f.data_path for f in curves if not f.is_valid or not f.driver.is_valid or not f.driver.is_simple_expression]
print('Native drivers',len(curves),'invalid',bad)
print('Peak residuals',err,flush=True)
assert not bad
for k,val in err.items():assert val<(.26 if 'pitch_delta' in k else .013 if k.endswith('mm') else .0001),(k,val)
print('PASS')
