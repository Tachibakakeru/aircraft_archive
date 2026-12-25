"""Blender background: check_antonov_tails.py -- [samples] [an22 an70]

Use this on the *exported* models. Independent channels are checked together.
"""
from pathlib import Path
import json, sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_transport_motion import Rig, geometry, tree, pose, ROOT


def check(k,steps=120,model=None):
    if model is None:
        model = json.loads((ROOT / (k+'.json')).read_bytes())
    # Avoid intersections completely unrelated to the rear fuselage and
    # loading ramp. Static rudder and elevator root attachments are required.
    nodes=[s for s in model['surfaces'] if s['part'] in ('vstab','hstab') or s['channel']=='cargo_aft']
    rig=Rig(dict(model,surfaces=nodes))
    fixed = model['parts']
    def solid(part):
        return tree(*geometry(fixed[part]))
    fus,hs,vs = map(solid, ('fuselage','hstab','vstab'))
    assert hs.overlap(fus), (k,'horizontal tail detached')
    assert vs.overlap(hs) or vs.overlap(fus), (k,'fin detached')
    channels = ['elevators','rudder']
    if k=='an70':
        channels.append('slats')
        assert len([s for s in nodes if s['channel']=='rudder'])==6
        assert len([s for s in nodes if s['channel']=='slats'])==2
        for tag in 'LR':
            for i in range(2):
                key='elevator_'+tag+str(i)
                aft=key+'_aft'
                assert rig.s[aft]['parent']==key
                for end,deg,combined in [(-1,20,40),(1,28,50)]:
                    q=dict(elevators=end)
                    r=pose(rig.s,key,q)[:3,:3]
                    angle=lambda m: np.degrees(np.arccos(np.clip((np.trace(m)-1)*.5,-1,1)))
                    assert abs(angle(r)-deg)<.01
                    assert abs(angle(r.T@pose(rig.s,aft,q)[:3,:3])+deg-combined)<.01
                    assert ((r@[-1.,0.,0.])[1])*end>0
    else:
        assert len([s for s in nodes if s['channel']=='rudder'])==4
    channels.append('cargo_aft')
    for ch in channels:
        group = [s['id'] for s in nodes if rig.follows(s['id'],ch)]
        if not group:continue
        for i in range(rig.channels[ch]*steps,steps+1):
            x=i/steps
            rig.sample({ch:x},ch,x,group)
    for ch in channels[1:]:
        for end in [-1,1]:
            group=[s['id'] for s in nodes if s['channel'] in ('elevators',ch)]
            for x in np.linspace(rig.channels[ch],1,steps//5+1):
                rig.sample({'elevators':end,ch:x},f'{ch}+{end}',x,group)
    issues=rig.report(lambda a,p,b,q:k=='an22' and a=='ramp' and b in ('toe_L','toe_R')
                      and (p,q)==('Toe bracket','Toe shaft'))
    for e in sorted(issues):print(k,e,flush=True)
    return issues


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['120']
    failed=[k for k in args[1:] or ['an22','an70'] if check(k,int(args[0]))]
    if failed:raise RuntimeError(failed)
