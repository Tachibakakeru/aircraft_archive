"""An-72 production wing kinematics on encoded meshes, including every track."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import coaler_wing as a
from check_transport_motion import Rig,pose,geometry
import numpy as np

def joint_contact(k,p,b,t):
    if k.startswith('aileron_') and (p,b,t)==('Aileron','hull','Aileron bearing'):return True
    if k.startswith(('ail_servo_','ail_trim_')) and (p,t)==('Roll tab','Tab spindle'):
        return b=='aileron_'+k[-1]+('1' if k.startswith('ail_trim_') else '2')
    s=k[-1]
    if k=='blown_'+s and (p,b,t)==('Blown hinge','hull','Blown knuckle'):return True
    if k=='bendlip_'+s and (p,b,t)==('Jet flap','blown_'+s,'Blown knuckle'):return True
    if k=='cart_'+s:
        if (p,b,t)==('Roller cheek','fowler_'+s,'Main Fowler'):return True
        if b.startswith('shoe_'+s) and (p,t)==('Roller shaft','Fairing lug'):return True
    if k.startswith('brake_'):
        if (p,b,t)==('Spoiler','hull','Spoiler hinge'):return True
        if (p,b,t)==('Upper mount','piston_'+k[-2:],'Trunnion'):return True
    if k.startswith('cyl_') and (p,b,t)==('Trunnion','hull','Lower mount'):return True
    if k=='flap_tip_'+s and (p,b,t)==('Aft cleat','tail_slide_'+s,'Aft axle'):return True
    if k=='vane_'+s and (p,b,t)==('Vane bracket','vane_slide_'+s,'Vane axle'):return True
    return False
def check_linkages(rig):
    # Probe geometry in the native export. These links must remain joined
    # between breakpoints as well as at every tabulated control stop.
    scale=a.L/12
    tags=sorted(k[-2:] for k in rig.s if k.startswith('brake_'))
    assert tags==[t+str(i) for t in 'LR' for i in range(1,5)]
    assert abs(np.ptp(rig.static[0][:,2])*scale-31.89)<.001
    peak=0.
    pins={}
    for side in tags:
        key='piston_'+side
        item,=[e for e in rig.s[key]['e'] if e['name'].split('.')[0]=='Trunnion']
        points=geometry([item])[0]
        pins[side]=np.r_[(points.min(0)+points.max(0))*.5,1.]
    for f in np.linspace(0,1,201):
        q={'spoilers':f}
        for tag,p in pins.items():
            err=np.linalg.norm((pose(rig.s,'brake_'+tag,q)-pose(rig.s,'piston_'+tag,q))@p)
            peak=max(peak,err*scale*1000)
    print('Spoiler pins, 8x201, max deviation mm',peak,flush=True)
    assert peak<.45
    def angle(k,t):
        r=rig.s[k]
        return np.rad2deg(r['angle']*np.interp(t,*zip(*r['motion'])))
    for side in 'LR':
        for k in range(1,5):
            key='brake_'+side+str(k)
            assert abs(angle(key,.58)-(0 if k<3 else 30))<1.e-5
            assert abs(angle(key,1)-45)<1.e-5
        for i,u in enumerate(a.w.SLATS):
            assert abs(angle('slat_'+side+str(i+1),.22)-u)<1.e-5
        for f,inner,outer in zip(a.STOPS,a.w.CENTRE,a.w.OUTBOARD):
            x=-angle('blown_'+side,f)
            y=-angle('fowler_'+side,f)
            assert np.allclose([x,x-angle('bendlip_'+side,f)],inner)
            assert np.allclose([-angle('vane_'+side,f),y,y-angle('flap_tip_'+side,f)],outer)
    print('Flap segment angles at all five stops, 6 slats, 8 boards, span OK',flush=True)

def timing(rig,directory,model):
    import bpy
    bpy.ops.wm.open_mainfile(filepath=str(directory/'models/blender'/(model+'.blend')))
    peak=(0,None)
    count=0
    for f in np.linspace(0,2.24,93):
        t=1+60*f
        bpy.context.scene.frame_set(int(t),subframe=float(t-int(t)))
        q={k:np.interp(f,*zip(*a.timeline(k))) for k in a.LABELS}
        for k,r in rig.s.items():
            x=pose(rig.s,k,q)
            for d in ((0.,0.,0.),(-.48,.14,.23)):
                s=a.L/12
                p=x@np.r_[np.array(r['pv'])+np.array(d)/s,1.]
                u=bpy.data.objects[k].matrix_world@a.Vector((d[0],-d[2],d[1]))
                err=np.linalg.norm(p[:3]*s-[u.x,u.z,-u.y])
                if err>peak[0]:peak=(err,(k,f))
                count+=1
    print('Wing Blender vs native',count,'peak mm',peak[0]*1000,peak[1],flush=True)
    assert peak[0]<.0001

def inspect(args):
    directory=Path(__file__).resolve().parents[1] if '--site' in args else a.QA/'body' if '--body' in args else a.OUT
    model=next((k for k in ('an71','an74') if k in args),'an72')
    if model!='an72':
        from coaler_gear import TYPES
        a.L=TYPES[model].size[0]
        if '--site' not in args:directory=a.QA/('polar' if model=='an74' else 'madcap')
    m=json.loads((directory/'models'/(model+'.json')).read_bytes())
    m['surfaces']=[r for r in m['surfaces'] if r['part'] in ('wing','wingtip')]
    m['parts']={k:v for k,v in m['parts'].items() if k in ('wing','wingtip')}
    m['controls']=[r for r in m['controls'] if r['id'] in a.LABELS]
    rig=Rig(m)
    n=int(args[0])
    check_linkages(rig)
    if '--blend' in args:timing(rig,directory,model)
    if not n:return
    rig.sweep(n)
    # Include opposing trim stops, open brakes and reverse flap sweeps.
    for t in np.linspace(0,1,n+1):
        for side in (-1,1):
            q=dict(ailerons=side*(2*t-1),flaps=t,spoilers=1-t if side==1 else t,ail_trim=-side)
            rig.sample(q,'combined',t,list(rig.s))
    hits=rig.report(joint_contact)
    for h in sorted(hits):print(h,flush=True)
    assert not hits
if __name__=='__main__':inspect(sys.argv[sys.argv.index('--')+1:])
