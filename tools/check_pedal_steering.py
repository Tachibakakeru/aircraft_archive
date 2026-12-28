"""Blender -b -P tools/check_pedal_steering.py from the repository root.

Sweep full fork travel on updated and extended steering rigs.
Allow only existing attachment contacts at the pivot. Inclined pivots
and telescopic joints are checked by mesh pair instead of triangle index.
"""
from pathlib import Path
from base64 import b64decode
import sys, math, json
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_fleet44_motion import pose,geometry,tree,ROOT
def face_names(entries):
    # BVH face indices follow geometry()'s concatenated triangle order.
    return np.repeat([e.get('name', '') for e in entries],
                     [len(b64decode(e['i']))//(3*e['iw']) for e in entries])

ranges = dict(tbm910=28, tbm960=28, kodiak100=55, c182t=35, m700=30,
              archerlx=20, archerdx=20, kingair360=12, kingair360er=12, p2012stol=30,
              praetor500e=62, praetor600e=62, citationxls=20,
              citationm2=26, citationcj3=26, citationcj4=26,
              f6x=60, f10x=60, denali=17, pc12pro=53.82)
# These are display travel limits. No ground input is implied by this sweep.
attachments = {
    'kingair360': {('Oleo', 'Hydraulic ram')},
    'kingair360er': {('Oleo', 'Hydraulic ram')},
}
for k in ('praetor500e','praetor600e','f6x','f10x','denali','pc12pro'):
    attachments[k]={('Kingpin','Ram')}
for k in ('citationxls','citationm2','citationcj3','citationcj4'):
    attachments[k]={('Shock body','Wheel well clevis'),('Shock body','Trunnion')}
for k,angle in ranges.items():
    m=json.loads((ROOT/(k+'.json')).read_bytes())
    rig={s['id']:s for s in m['surfaces']}
    key=next(s['id'] for s in rig.values() if s['channel']=='steer')
    fork=rig[key]
    if k=='c182t':
        names=[e['name'] for e in fork['e']]
        assert 'Steering collar' in names and 'Oleo' in names
        assert sum(n.startswith('Torque scissors') for n in names)==4
    fork['angle']=math.copysign(math.radians(angle),fork['angle'])
    # Some meshes (notably Citation nose doors) are authored closed.
    # Test their actual gear-down transforms, including parent motion.
    fixed=sum(m['parts'].values(),[])
    v,f=geometry(fixed)
    vertices=[v];faces=[f];offset=len(v)
    for name,s in rig.items():
        if name in (key,'wheel_N') or not s['e']:continue
        t=pose(rig,name,{})
        v,f=geometry(s['e'])
        vertices.append(v@t[:3,:3].T+t[:3,3])
        faces.append(f+offset)
        offset+=len(v)
        fixed.extend(s['e'])
    bvh=tree(np.vstack(vertices),np.vstack(faces))
    for part in [key,'wheel_N']:
        hits={};levels=[]
        by_name=k in attachments and part==key
        if by_name:
            moving,static=face_names(rig[part]['e']),face_names(fixed)
        v,f=geometry(rig[part]['e'])
        for i in range(-100,101):
            t=pose(rig,part,{'steer':i/100})
            pos=v@t[:3,:3].T+t[:3,3]
            if k=='pc12pro' and part=='wheel_N' and abs(i)==100:
                # Recover the turning centre from the projected front axle
                # and the main wheels. Radii are for steering WITH braking.
                scale=m['meta']['overall']/12
                axle=t[:3,:3]@np.array(rig[part]['ax'])
                x,_,z=(t@np.array([*rig[part]['pv'],1]))[:3]
                mains=np.array([rig['wheel_'+side]['pv'] for side in 'LR'])
                cx=mains[:,0].mean()
                cz=z+(cx-x)*axle[2]/axle[0]
                radius=max(abs(mains[:,2]-cz))*scale
                tip,_=geometry(m['parts']['wingtip'])
                wing=max(np.hypot(tip[:,0]-cx,tip[:,2]-cz))*scale
                print(k,i,'outside main / wing tip (m)',round(radius,4),round(wing,4),flush=True)
                assert abs(radius-5.03)<.01, (k,i,radius)
                assert abs(wing-10.86)<.05, (k,i,wing)
            h=tree(pos,f).overlap(bvh)
            if by_name:
                hits[i]={(moving[a],static[b]) for a,b in h}
                assert hits[i]<=attachments[k], (k,part,i,hits[i])
            else:
                hits[i]={j for _,j in h}
            levels.append(pos[:,1].min())
        if part=='wheel_N':
            assert not any(hits.values()), (k,part,'tyre contacts fixed geometry')
            # Normalized length 12. The 6X's inclined pin describes a
            # shallow arc (0.00238), measured with both tyres at full lock.
            tolerance=.0025 if k=='f6x' else .002
            assert np.ptp(levels)<tolerance, (k,part,'vertical motion',np.ptp(levels))
        else:
            assert not (set.union(*hits.values())-hits[0]), (k,part,'new contact')
        print(k,part,'floor delta', round(np.ptp(levels),5),'fixed overlaps neutral',len(hits[0]),'max',max(map(len,hits.values())),'new',len(set.union(*hits.values())-hits[0]),flush=True)
