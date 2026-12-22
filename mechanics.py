"""Planar rear linkage and chain tangent solution in the frame's XZ plane (mm)."""
from cmath import exp,phase
from math import sqrt,acos,pi,sin,hypot
P=lambda x,y:complex(x-791,1156-y)
A=-439+28j;L=36+72j;T=22+252j;B=210+389j
K=28+146j;S=-17+76j;H=(-12+252.421378566155j)
G=A+47-99j;J=A-24-175j
HEAD=480+645j;FRONT=832+28j
teeth=[32,28,11,12];sense=[1,1,-1,1]
radii=[6.35/sin(pi/n) for n in teeth]
lateral=[-68,-45.82,-45.82,-45.82]
N=124
def pose(t):
    w=exp(-1j*t)
    c=K-(T-L)*w-S
    r=abs(L-S);l=abs(T-K)
    a=phase(c)+acos((abs(c)**2+r*r-l*l)/(2*abs(c)*r))
    u=S+r*exp(1j*a)
    return u,u+(T-L)*w,w,u+(A-L)*w
def rear(z):
    left,right=0.,.422
    for _ in range(40):
        t=(left+right)*.5
        u,v,w,q=pose(t)
        if q.imag<A.imag+z:left=t
        else:right=t
    assert abs(q.imag-A.imag-z)<1e-6
    h=K+(H-K)*(v-K)/(T-K)
    return q,v,h,q+(G-A)*w,phase((u-S)/(L-S)),phase((v-K)/(T-K)),phase(w),phase((h-B)/(H-B))
order=[0,1,2,3]
I=None
def idler(center=complex(-64,84)):
    global I,order,N
    if I is None:
        teeth.append(12);sense.append(1);lateral.append(-68)
        radii.append(12*12.7/(2*pi))
    N=124;I=center
    order=[0,4,1,2,3]

def belt(q,g,cage):
    pts=[0j,q,g,g+(J-G)*exp(1j*cage)]+([I] if I else [])
    angle=[];run=[]
    for i,p in enumerate(pts):
        j=order[(order.index(i)+1)%len(order)]
        v=pts[j]-p
        delta=radii[i]-radii[j]*sense[j]*sense[i]
        angle.append(phase(v)-sense[i]*acos(delta/abs(v)))
        run.append(hypot(sqrt(abs(v)**2-delta**2),lateral[j]-lateral[i])/12.7)
    # Angle branches stay continuous when a straight run crosses the negative X axis.
    incoming=[0.]*len(order)
    for k,i in enumerate(order):
        prior=order[k-1]
        incoming[i]=angle[prior]+(pi if sense[i]!=sense[prior] else 0)
    incoming=[phase(exp(1j*a)) for a in incoming]
    data={};total=0.
    for i in order:
        p,a=pts[i],incoming[i]
        arc=((sense[i]*(angle[i]-a))%(2*pi))*teeth[i]/(2*pi)
        for k,n in zip(('x','z','a','s','b','d'),(p.real,p.imag,a,total,total+arc,run[i])):
            data[k+str(i)]=n
        total+=arc+run[i]
    return total,data
def solve(z):
    q,u,h,g,lo,rr,hi,shock=rear(z)
    left,right=-.88,.48
    for _ in range(42):
        mid=.5*(left+right)
        if belt(q,g,mid)[0]>N:left=mid
        else:right=mid
    length,d=belt(q,g,mid)
    assert abs(length-N)<1e-5,(length,z)
    d.update(lo=-lo,rock=-rr,hi=-hi,damper=-shock,travel=abs(H-B)-abs(h-B),cage=-mid)
    return d
if __name__=='__main__':
    for z in range(0,151,5):
        d=solve(z)
        print(z,*[round(d[k],4) for k in ('lo','cage','rock','travel','a0','a1','a2','a3','s1','s2','s3')])
