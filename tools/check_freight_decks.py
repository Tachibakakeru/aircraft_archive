"""Blender -b -P tools/check_freight_decks.py [-- --trial]"""
import json,struct,sys,os
from pathlib import Path
import numpy as np
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from freight_decks import FREIGHT,Freight
from check_transport_motion import Rig,ROOT,bound,decode

def inspect(k):
    trial='--trial' in sys.argv
    src=Path(os.environ['SKY_EQUIPMENT_BASE'])/'models' if trial else ROOT
    m=json.loads((src/f'{k}.json').read_bytes())
    if trial:Freight(k,m).fit()
    ch=m['meta']['freightChannel']
    assert len(m['meta']['equipmentViews'])==2
    rig=Rig(m)
    added=[e for e in m['parts']['fuselage'] if e['name'].startswith('Lift') and e['name'][4:5].isdigit()]
    deck=bound(*decode(added)[:3])
    assert added and rig.dependencies[ch]
    for c in rig.channels:
        for key in rig.dependencies[c]:
            if c!=ch and not any(token in c for token in ['gear','cargo','door','flap','loading']):continue
            for t in np.linspace(0,1,101 if c==ch else 17):
                rig.pair(key,bound(*rig.at(key,{c:t})),'deck',deck,t,c)
    if ch=='main_cargo':
        # Hidden wing boxes and wheel well ceilings must not cross the
        # longitudinal path above the main cargo floor (also with doors shut).
        floor,half=(4.39,2.212) if k=='b763f' else (5.09,2.78)
        for e in m['parts']['wing']+m['parts']['fuselage']:
            if not e['name'].startswith(('Pressure shell','Wing torsion box','Root nose','Root trailing edge','Wheel bay shoulder')):continue
            v,f,*_=decode([e])
            tri=v[f]*FREIGHT[k]/12
            lo,hi=tri.min(1),tri.max(1)
            # A triangle straddling either side is not fully clear, even
            # when its centroid lies behind the lining.
            assert not ((lo[:,0]>-5)&(hi[:,0]<13.5)&(hi[:,1]>floor+.002)&(lo[:,1]<floor+.98)&
                        (lo[:,2]<half-.03)&(hi[:,2]>-half+.03)).any(),(k,e['name'])
    if not trial:
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blender'/f'{k}.blend'))
        buf=(ROOT/'glb'/f'{k}.glb').read_bytes()
        magic,version,size,n=struct.unpack_from('<4sIII',buf)
        assert (magic,version,size)==(b'glTF',2,len(buf))
        gl=json.loads(buf[20:20+n])
        nodes={v['name']:v for v in gl['nodes'] if 'name' in v}
        for e in added:
            obj=bpy.data.objects[e['name']]
            mesh=gl['meshes'][nodes[e['name']]['mesh']]
            assert len(mesh['primitives'])==1
            pos=gl['accessors'][mesh['primitives'][0]['attributes']['POSITION']]
            vertices=np.array([tuple(obj.matrix_world @ v.co) for v in obj.data.vertices])
            target=decode([e])[0]*FREIGHT[k]/12
            assert abs(vertices[:,[0,2,1]]*[1,1,-1]-target).max()<.0002
            assert np.allclose(target.min(0),pos['min'],atol=.0002) and np.allclose(target.max(0),pos['max'],atol=.0002)
        if ch=='main_cargo':assert 'Inner liner main_cargo' not in nodes
    print('FREIGHT',k,len(added),list(rig.contacts)[:8],flush=True)
    return len(rig.contacts)
keys=[x for x in sys.argv if x in FREIGHT] or FREIGHT
assert not sum(inspect(k) for k in keys)
