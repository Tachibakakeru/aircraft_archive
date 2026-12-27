"""Blender background: -P tools/check_airlift457.py -- [--report] an225 c5m an124 c5a c5b c5c"""
import sys,json,csv,collections,struct
from pathlib import Path
import numpy as np
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_transport_motion import Rig,ROOT
from check_fleet44_motion import pose

OUT=ROOT.parent/'models_src/qa457'
TABLE=ROOT/'blender/airlift457-contacts.csv'

def portable(k,model):
    # Non-rotating pivots can have only animated children, e.g. the sleeves.
    assert (ROOT/'blender'/f'{k}.blend').stat().st_size>10240
    buf=(ROOT/'glb'/f'{k}.glb').read_bytes()
    magic,version,size,n=struct.unpack_from('<4sIII',buf)
    assert (magic,version,size)==(b'glTF',2,len(buf))
    doc=json.loads(buf[20:20+n])
    tracks=[ch['target'] for a in doc['animations'] for ch in a['channels']]
    names={(doc['nodes'][ch['node']]['name'],ch['path']) for ch in tracks}
    for joint in model['surfaces']:
        name=joint['id']
        if joint.get('angle') or joint.get('rpm'):
            assert (name,'rotation') in names,(k,name,'rotation')
        if any(joint.get('travel',[])):
            assert (name,'translation') in names,(k,name,'travel')
        for e in joint['e']:
            if 'slide' in e:
                assert any(t=='translation' and (a==e['name'] or a.startswith(e['name']+'.'))
                           for a,t in names),(k,name,e['name'])
    print(k,len(tracks),'GLB animation channels',flush=True)

def audit(k):
    m=json.loads((ROOT/(k+'.json')).read_bytes())
    portable(k,m)
    if '--portable' in sys.argv:return
    c=k.startswith('c5')
    length,span,height,nt,nr=(75.30,67.89,19.84,28,4) if c else (
        (84,88.4,18.2,32,6) if k=='an225' else (69.1,73.3,21.08,24,4))
    scale=length/12
    rig=Rig(m)
    assert sum('rpm' in s for s in m['surfaces'])==nr
    xyz=np.vstack([rig.static[0]]+[rig.at(a,{})[0] for a in rig.data])*scale
    print(k,'dimensions',np.ptp(xyz,axis=0),'ground',xyz[:,1].min(),flush=True)
    assert np.allclose(np.ptp(xyz,axis=0),[length,height,span],atol=.06)
    assert abs(xyz[:,1].min())<.005
    wheels={key for key in rig.data if any('tyre' in e['name'].lower() for e in rig.s[key]['e'])}
    assert sum('tyre' in e['name'].lower() for key in wheels for e in rig.s[key]['e'])==nt
    q={'gear':1}
    solid=rig.enclosure(rig.data.keys()-wheels,q)
    leaks=collections.Counter()
    for key in sorted(wheels):
        v,f,n=rig.at(key,q)
        tyre=v[np.unique(f[['tyre' in s.lower() for s in n]])]
        for dr in ((0,-1,0),(0,1,0),(0,0,-1),(0,0,1)):
            missing=sum(solid.ray_cast(Vector(pt),Vector(dr))[2] is None for pt in tyre)
            if missing:
                leaks[key,dr]+=missing
                if '--geometry' in sys.argv:
                    pts=np.array([pt for pt in tyre if solid.ray_cast(Vector(pt),Vector(dr))[2] is None])*scale
                    print(key,dr,pts.min(0).round(4),pts.max(0).round(4),flush=True)
    print('tyres',nt,'open rays',sum(leaks.values()),leaks.most_common(4),flush=True)
    # Sight lines in body coordinates through the load aperture and along the deck.
    solid=rig.enclosure(rig.data,{'loading':1,'cargo_aft':1})
    a,b=(41,-12) if c else (46,-9) if k=='an225' else (37,-10)
    misses=[]
    # Follow the An-225 floor as it kneels. A horizontal world ray
    # would measure the raised tip of the nose rather than the cargo opening.
    attitude=pose(rig.s,'kneel-fuselage',{'loading':1}) if k=='an225' else np.eye(4)
    for z in (-1.66,0,1.66):
        for h in (3.86,4.8,5.86):
            origin=attitude[:3,:3]@np.array([a,h,z])/scale+attitude[:3,3]
            hit=solid.ray_cast(Vector(origin),Vector(-attitude[:3,0]),(a-b)/scale)[0]
            if hit:misses.append(tuple(round(v*scale,2) for v in hit))
    print('blocked sightlines',misses,flush=True)
    assert not leaks and not misses,(leaks,misses)
    if '--geometry' in sys.argv:return
    # Sample every channel, tracking pitch-bias elevators as well as THS actuators.
    for ch,mn in rig.channels.items():
        group=set(rig.dependencies[ch])
        if ch=='trim':group.update(k for k in rig.data if 'pitchBias' in rig.s[k])
        assert group,(k,ch)
        count=24 if ch in ('spin','wheels') else 100
        grid=set(i/count for i in range(mn*count,count+1))
        for name in group:
            r=rig.s[name]
            if r['channel']==ch and len(r.get('motion',()))<=100:
                grid.update(t for t,_ in r.get('motion',()) if mn<=t<=1)
        for t in sorted(grid):
            rig.sample({ch:t},ch,t,group)
        print(ch,rig.count,len(rig.contacts),flush=True)
    for ch,other in [('flaps',dict(slats=1,spoilers=1,ailerons=-1)),('flaps',dict(ailerons=1)),
                     ('gear',dict(slats=1,flaps=1)),('fan_cowl',dict(reverse=1)),
                     ('elevators',dict(trim=1,rudder=-1)),('elevators',dict(trim=-1,rudder=1))]:
        for t in np.linspace(rig.channels[ch],1,51):
            rig.sample({ch:t,**other},ch+' combined',t,rig.dependencies[ch])
    records=sorted(rig.contacts)
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/(k+'.pairs')).write_text(json.dumps(records,indent=1),'utf8')
    print('FINAL',k,rig.count,len(records),flush=True)
    if '--report' in sys.argv:return
    with TABLE.open(encoding='utf8') as f:
        accepted={tuple(row[1:5]) for row in csv.reader(f) if row[0]==k and row[5]}
    assert accepted==set(records),set(records)^accepted

for name in sys.argv[sys.argv.index('--')+1:]:
    if not name.startswith('--'): audit(name)
