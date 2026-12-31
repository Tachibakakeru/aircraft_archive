"""Blender background. Sweep the equipment and check attachments in aircraft coordinates."""
import sys, json, struct, re
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_transport_motion import Rig,tree,geometry,ROOT,decode,bound
from airlift_equipment import LENGTH,INSTALL,GALAXY


def portable(k,m,rig,moving):
    import bpy
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'blender'/f'{k}.blend'))
    scene=bpy.context.scene
    buf=(ROOT/'glb'/f'{k}.glb').read_bytes()
    magic,version,size,n=struct.unpack_from('<4sIII',buf)
    assert (magic,version,size)==(b'glTF',2,len(buf)),k
    gl=json.loads(buf[20:20+n])
    assert gl['buffers'][0]['byteLength']<=len(buf)-n-28
    for v in gl['bufferViews']:assert v.get('byteOffset',0)+v['byteLength']<=gl['buffers'][0]['byteLength']
    names={node['name'] for node in gl['nodes'] if 'name' in node}
    def values(a):
        spec=gl['accessors'][a]
        view=gl['bufferViews'][spec['bufferView']]
        off=n+28+view.get('byteOffset',0)+spec.get('byteOffset',0)
        assert spec['componentType']==5126
        width={'VEC3':3,'VEC4':4}[spec['type']]
        return np.frombuffer(buf,'<f4',spec['count']*width,off).reshape(-1,width)
    tracks={}
    for anim in gl['animations']:
        for c in anim['channels']:
            target=c['target']
            name=gl['nodes'][target['node']]['name']
            if name in moving:
                tracks[name,target['path']]=values(anim['samplers'][c['sampler']]['output'])
    for name in moving:
        s=rig.s[name]
        prop='translation' if 'travel' in s else 'scale' if 'payout' in s else 'rotation'
        if 'led' in s.get('panel',{}):continue
        path=tracks[name,prop]
        assert np.allclose(path[0],path[-1],atol=1e-5),(k,name)
        if prop=='translation':
            # The momentary button's closest sampled key is 6/12 (peak at .52).
            peak=np.interp(.5,*zip(*s['motion'])) if 'button' in s.get('panel',{}) else 1
            assert np.allclose(np.ptp(path,axis=0),peak*np.abs(s['travel'])*LENGTH[k]/12,atol=.0001),(k,name)
        elif prop=='scale':
            assert np.allclose(path.max(axis=0),[1,1+s['payout'],1],atol=.001),(k,name)
        else:assert np.ptp(path,axis=0).max()>(.45 if 'zone' in s.get('panel',{}) else .6),(k,name)
    first=next(key for key in moving if not rig.s[key].get('gauge') and rig.s[key]['channel'] in ('hoist','crane','load_panel'))
    clip=int(bpy.data.objects[first].animation_data.action.frame_range[0])
    for f in (0,12,26,38,48,58,60,72,108,120):
        scene.frame_set(clip+f)
        t=min(f,120-f)
        q={'crane':np.clip((t-12)/26,0,1),'hoist':np.clip((t-38)/20,0,1),'load_panel':min(1,t/12)}
        for name in moving:
            vs=rig.at(name,q)[0]*LENGTH[k]/12
            start=0
            for entry in rig.s[name]['e']:
                key=entry['name']
                assert key in names,(k,key)
                obj=bpy.data.objects[key]
                a=np.zeros(len(obj.data.vertices)*3,dtype=np.float32)
                obj.data.vertices.foreach_get('co',a)
                M=np.array(obj.matrix_world)
                vertices=a.reshape(-1,3)@M[:3,:3].T+M[:3,3]
                xyz=vertices[:,[0,2,1]]*[1,1,-1]
                error=abs(xyz-vs[start:start+len(xyz)]).max()
                assert error<.001,(k,f,key,error)
                start+=len(xyz)
    for e in [e for group in m['parts'].values() for e in group]+[e for s in m['surfaces'] for e in s['e']]:
        if e['name'].startswith('Lift') and e['name'][4:5].isdigit():
            assert e['name'] in names and e['name'] in bpy.data.objects,(k,e['name'])

def inspect(k):
    src=ROOT.parent/'models_src/qa458' if '--trial' in sys.argv else ROOT
    m=json.loads((src/(k+'.json')).read_bytes())
    rig=Rig(m)
    moving=[n for n in rig.data if rig.s[n]['channel'] in ('crane','hoist','load_panel') or rig.s[n].get('gauge')]
    if '--trial' not in sys.argv:portable(k,m,rig,moving)
    static=[e for row in m['parts'].values() for e in row]
    if k=='an225': static+=rig.s['kneel-fuselage']['e']
    v,f=geometry(static)
    names=np.repeat([e['name'].split('.')[0] for e in static],[len(geometry([e])[1]) for e in static])
    hits=set()
    def seat(key,label,fixture):
        # Cap/socket, LED/bezel, switch/pivot or ceiling light/housing.
        meta=rig.s[key].get('panel',{})
        if not meta:return False
        if '/' in meta.get('button',''):return fixture in ('Mriya handling dark','Load control box')
        if 'zone' in meta:return ' desk dark' in label and ' service rack ivory' in fixture
        if ' desk lamp' in label:return ' service rack steel' in fixture
        return ' station grey' in fixture

    # Only fixed triangles in the possible swept volume need to enter the tree.
    part=[rig.at(n,dict(hoist=t,crane=t))[0] for t in (0,1) for n in moving]
    pts=np.vstack(part)
    mask=((v[f].min(1)<pts.max(0)+.02)&(v[f].max(1)>pts.min(0)-.02)).all(1)
    names=names[mask]
    solid=tree(v,f[mask])
    for t in np.linspace(0,1,31):
        for u in (0, .5, 1, t):
            q=dict(crane=t,hoist=u,load_panel=t)
            for key in moving:
                if u and not key.endswith(('hook','line','drum')):continue
                a,b,l=rig.at(key,q)
                for i,j in tree(a,b).overlap(solid):
                    if not seat(key,str(l[i]),str(names[j])):
                        hits.add((str(l[i]),str(names[j])))
                if key.endswith('line'):
                    s=rig.s[key]
                    hook=rig.at(key[:-4]+'hook',q)[0]
                    assert abs(a[:,1].min()-hook[:,1].max()+(.111*(.85 if k=='h225' else 1 if k in ('an225','an124','an22','an70') else .587))*12/LENGTH[k])<.0003
                    assert abs(a[:,1].max()-s['pv'][1])<.0001
                    assert hook[:,1].min()*LENGTH[k]/12>(INSTALL[k][2] if k in INSTALL else 0)
    added=[e for e in static if e['name'].startswith('Lift') and e['name'][4:5].isdigit()]
    deck=bound(*decode(added)[:3])
    for ch in ('loading','cargo_aft','cabin_doors','crew_door'):
        for key in rig.dependencies.get(ch,()):
            if key=='kneel-fuselage' or key in moving:continue
            for t in np.linspace(0,1,15):
                rig.pair(key,bound(*rig.at(key,{ch:t})),'hull',deck,t,ch)
    hits.update(rig.contacts)
    rig.contacts.clear()
    for t in np.linspace(0,1,21):
        rig.sample(dict(crane=t,hoist=t,load_panel=t,cabin_doors=t,cargo_aft=t),'handling',t,moving)
    # Each drum touches its own two suspended cable ends; the hook block
    # captures them below. Do not waive a bridge or rail penetration.
    for key,left,other,right in rig.contacts:
        if other.endswith('line') and (' drum ' in left or ' lower block ' in left):
            if key[:-4]==other[:-4] and ' wire ' in right:continue
        if other=='hull' and seat(key,left,right):continue
        if key=='kneel-fuselage' and seat(other,right,left):continue
        hits.add((key,left,other,right))
    print('TEST',k,len(moving),sorted({tuple(re.sub(r"Lift[0-9]+", "Lift",str(i)) for i in hit) for hit in hits}),flush=True)
    return hits

if __name__=='__main__':
    args=[a for a in sys.argv if a in LENGTH]
    fails={k:inspect(k) for k in args or LENGTH}
    assert not any(fails.values()),'unreviewed intersections'
