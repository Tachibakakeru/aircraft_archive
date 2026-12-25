"""Check fin, elevator, tabs, inverted slats and hinge motion in the v2 export."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_an72 as a
from check_transport_motion import Rig,pose,geometry
import numpy as np

def joint_contact(k,p,b,t):
    # Only the through-pins, not the guide slot walls or tail cone.
    if k.startswith("elevator_"):
        side=k[-1]
        if (p,b,t)==('Elevator','hull','Elevator hinge'):return True
        if p=='Tab pin' and (b,t) in (('servo_'+side,'Servo tab'),('trim_'+side,'Elevator trim')):return True
    if k=='rudder_first':
        if (p,b,t)==('Power rudder','hull','Rudder bearing'):return True
        if p=='Rudder bearing' and (b,t) in (('rudder_upper','Rear rudder upper'),('rudder_lower','Rear rudder lower')):return True
    return (k,p,b,t)==('rudder_lower','Tab journal','yaw_balance','Rudder trim')

def timing(rig):
    import bpy
    bpy.ops.wm.open_mainfile(filepath=str(a.QA/'models/blender/an72.blend'))
    peak=(0,None)
    count=0
    for f in np.linspace(0,2.24,113):
        t=1+60*f
        bpy.context.scene.frame_set(int(t),subframe=float(t-int(t)))
        q={'rudder':np.interp(f,[0,.82,1.6,2.24],[0,1,-1,0]),
           'flaps':np.interp(f,[0,.82,1.6,2.24],[0,1,.61,0])}
        for ch in ('trim','yaw_trim','elevators'):
            q[ch]=np.interp(f,[0,.78,.9,1.2,1.54,1.69,2.24],[0,1,1,0,-1,-1,0])
        for k,r in rig.s.items():
            for d in ((0.,0.,0.),(-.48,.14,.23)):
                x=pose(rig.s,k,q)
                s=a.L/12
                p=x@np.r_[np.array(r['pv'])+np.array(d)/s,1.]
                u=bpy.data.objects[k].matrix_world@a.Vector((d[0],-d[2],d[1]))
                err=np.linalg.norm(p[:3]*s-[u.x,u.z,-u.y])
                if err>peak[0]:peak=(err,(k,f))
                count+=1
    print('Tail Blender vs native',count,'peak mm',peak[0]*1000,peak[1],flush=True)
    assert peak[0]<.0001

def inspect(steps):
    m=json.loads((a.QA/'models/an72.json').read_bytes())
    groups=('vstab','hstab')
    m['surfaces']=[r for r in m['surfaces'] if r['part'] in groups]
    m['parts']={k:[o for o in group if k in groups or o['name'].startswith(('Sting','Tail','Spine'))] for k,group in m['parts'].items()}
    rig=Rig(m)
    rig.channels={k:v for k,v in rig.channels.items() if any(o['channel']==k for o in rig.s.values())}
    if steps==0:
        timing(rig)
        return
    rig.sweep(steps)
    # Include the opposite trim stops at each combined deflection.
    for t in np.linspace(-1,1,2*steps+1):
        for side in (-1,1):
            q=dict(rudder=t,elevators=side*t,flaps=(t+1)/2,trim=-side,yaw_trim=side)
            rig.sample(q,'combined',t,list(rig.s))
    hits=rig.report(joint_contact)
    for h in sorted(hits):print(h,flush=True)
    print('static limits',rig.static[0].min(0)*a.L/12,rig.static[0].max(0)*a.L/12)
    assert not hits and len(rig.contacts)==10
    timing(rig)
if __name__=='__main__':inspect(int(sys.argv[-1]))
