"""Blender -b --python-exit-code 1 -P tools/check_passenger_cabins.py [-- --trial cs100 ...]."""
import json,os,sys,struct
from pathlib import Path
import bpy
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from passenger_cabins import Cabin,LAYOUT,L
from cabin_decks import file_stem,LOWER,UPPER
from check_transport_motion import Rig,ROOT,bound,decode
from airlift_equipment import unpack

def inspect(k):
    trial='--trial' in sys.argv
    src=Path(os.environ['SKY_EQUIPMENT_BASE'])/'models' if trial else ROOT
    m=json.loads((src/f'{k}.json').read_bytes())
    if trial:Cabin(k,m).fit()
    section=m['meta']['cabinSection']
    assert len(m['meta']['equipmentViews'])==4+int(k in LOWER)+2*int(k in UPPER)
    assert section['layout'] in ['22','23','33','232','242','252','333','343']
    added=[e for e in m['parts']['fuselage'] if e.get('interior') or e['name'].startswith(('Lift1 cabin','Lift2 overhead','Lift4 economy'))]
    assert len(added)>=22 and any(e['name'].endswith(' glass') for e in added)
    m['parts']['fuselage']=[e for e in m['parts']['fuselage'] if e not in added]
    rig=Rig(m)
    deck=bound(*decode(added)[:3])
    rig.pair('inside',deck,'hull',rig.hull,0,'base')
    for key in rig.data:
        if key not in ('lift_tray','lift_bin'):rig.pair('inside',deck,key,rig.rest[key],0,'rest')
    # Check the outboard seat contours against window reveals and lining.
    # Exclude deliberate floor supports and service strip mountings.
    side=bound(*decode([e for e in added if 'cabin lining' in e['name'] and e['name'].split()[-1] in ('ivory','glass','navy','mist','daylight')])[:3])
    seats=bound(*decode([e for e in added if 'economy' in e['name']])[:3])
    rig.pair('chairs',seats,'lining',side,0,'rest')
    for view in m['meta']['equipmentViews']:
        a,b,r=view['camera']
        target=np.asarray(view['point'])
        eye=target+r*np.array([np.cos(a)*np.sin(b),np.cos(b),np.sin(a)*np.sin(b)])
        d=deck[0].ray_cast(eye,(target-eye)/r)[3]
        assert d is None or d*L[k]/12>.19,(k,'eye blocked',view['label']['en'],d)
    static=bound(*decode(added+[e for parts in m['parts'].values() for e in parts])[:3])
    for ch in ('tray','overhead_bin','gear','cabin_doors','cargo_fwd','cargo_aft','flaps','slats','service_door'):
        interior=ch in ('tray','overhead_bin')
        for key in rig.dependencies.get(ch,[]):
            for t in np.linspace(0,1,11 if trial else 101 if interior else 17):
                v,f,n=rig.at(key,{ch:t})
                if (v.min(0)>deck[2]).any() or (v.max(0)<deck[1]).any():continue
                rig.pair(key,bound(v,f,n),'inside',static if interior else deck,t,ch)
    if not trial:
        stem=file_stem(k)
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blender'/f'{stem}.blend'))
        buf=(ROOT/'glb'/f'{stem}.glb').read_bytes()
        magic,version,size,n=struct.unpack_from('<4sIII',buf)
        assert (magic,version,size)==(b'glTF',2,len(buf)) and size<25*1024**2
        gl=json.loads(buf[20:20+n])
        nodes={v['name']:v for v in gl['nodes'] if 'name' in v}
        moved=['lift_tray']+(['lift_bin'] if section.get('bin') else [])
        for item in added+[e for key in moved for e in rig.s[key]['e']]:
            name=item['name']
            pos=gl['accessors'][gl['meshes'][nodes[name]['mesh']]['primitives'][0]['attributes']['POSITION']]
            obj=bpy.data.objects[name]
            a=unpack(item)[0]*L[k]/12
            xyz=np.zeros(len(obj.data.vertices)*3,dtype=np.float32)
            obj.data.vertices.foreach_get('co',xyz)
            b=xyz.reshape(-1,3)[:,[0,2,1]]*[1,1,-1]
            assert np.allclose(b,a,atol=.0002),(k,name)
            assert np.allclose(a.min(0),pos['min'],atol=.0002) and np.allclose(a.max(0),pos['max'],atol=.0002),(k,name)
        for key in moved:
            assert key in nodes
            assert any(gl['nodes'][c['target']['node']]['name']==key and c['target']['path']=='rotation' for c in gl['animations'][0]['channels'])
    print('CABIN',k,len(added),sorted(set((a,b) for _,a,_,b in rig.contacts))[:20],flush=True)
    return len(rig.contacts)
keys=[x for x in sys.argv if x in LAYOUT] or LAYOUT
assert not sum(inspect(k) for k in keys)
