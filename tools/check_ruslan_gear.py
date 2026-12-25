"""Check the An-124-100 undercarriage without substituting the catalogue model.

Blender -b -P tools/check_ruslan_gear.py -- [--fixture] [steps]
"""
import sys
from pathlib import Path
import json
import itertools
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_transport_motion import Rig,ROOT,pose,geometry
from ruslan_gear import MAIN, NOSE, PITCH, TRACK, L, ANGLE

SCALE=L/12
QA=ROOT.parent/'models_src/qa317/ruslan'
AXLES=[u+v for u in ('L','R') for v in '01234']+['NL','NR']

def fit(rig,m):
    """Measure in the flight deck frame first. Then transform the whole
    airframe, including the axle centres, about the middle row at ground."""
    angles=m['meta']['tilt']
    x=(L/2-MAIN)
    mv=(np.array([rig.s['wheel_'+k]['pv'] for k in AXLES])*SCALE)
    assert np.allclose(mv[:10,0].reshape(2,5),x+np.arange(2,-3,-1)*1.65,atol=.00005)
    assert np.allclose(mv[10:,0],x+22.9,atol=.00005)
    assert np.allclose(abs(mv[:10,2]),4,atol=.00005)
    assert np.allclose(mv[:10,1],.635,atol=.00005)
    assert np.allclose(mv[10:,1],.56,atol=.00005)
    for k in AXLES:
        w='wheel_'+k
        tyre=[geometry([e])[0]*SCALE for e in rig.s[w]['e'] if 'tyre' in e['name']]
        assert len(tyre)==2,k
        front=k[0]=='N'
        assert np.allclose([np.ptp(t,axis=0) for t in tyre],
                (1.12,1.12,.45) if front else (1.27,1.27,.51),atol=.0001),k
        assert abs(abs(np.subtract(*(t[:,2].mean() for t in tyre)))-(.816 if front else .995))<.0002,k
        p=np.r_[rig.s[w]['pv'],1.]
        target=pose(rig.s,w,dict(gear=1))@p
        if front:
            assert (target[0]-p[0])*SCALE>1.5,k
        else:
            assert abs(target[2])*SCALE<3.10,k
        assert abs(target[1]-p[1])*SCALE>.99,k
    for tag in ('NL','NR'):
        for j in '01':
            for panel in ('cuff_','cover_'):
                k=panel+tag+j
                for q in ({},{'gear':1},{'loading':1} if panel=='cuff_' else {}):
                    assert np.allclose(pose(rig.s,k,q),np.eye(4)),(k,q)
                assert abs(pose(rig.s,k,{'gear':.5})[1,2])>.99,k
            key='insert_'+tag+j
            assert np.allclose(pose(rig.s,key,{'gear':1}),np.eye(4))
            assert abs(pose(rig.s,key,{})[2,3])*SCALE>.16
    angle=lambda t:np.interp(t,*zip(*angles))*ANGLE
    peak=0
    ground=(1e6,'',0)
    feet=0
    # Centre-to-ground errors at 601 poses. Include tire vertices in the
    # second test so the mesh, not just the analytical circle, is measured.
    for t in np.linspace(0,1,601):
        q={'loading':t}
        a=angle(t)
        normal=np.array([-np.sin(a),np.cos(a),0])
        def world(v):
            return (v*SCALE-[x,.635,0])@normal+.635
        for k in AXLES:
            w='wheel_'+k
            p=pose(rig.s,w,q)@np.r_[rig.s[w]['pv'],1.]
            peak=max(peak,abs(world(p[:3])-(.56 if k.startswith('N') else .635)))
        for side in 'LR':
            s='shoe_'+side
            low=world(rig.at(s,q)[0]).min()
            if t>=19/60:feet=max(feet,abs(low-.003))
            if low<ground[0]:ground=(low,s,t)
        if round(t*600)%5==0:
            for k in rig.s:
                if not rig.follows(k,'loading'):continue
                low=world(rig.at(k,q)[0]).min()
                if low<ground[0]:ground=(low,k,t)
    print('Pitch',round(float(np.degrees(angle(1))),4),'max axle error %.3f mm'%(peak*1000),
          'jack errors %.3f mm'%(feet*1000),'lowest point',ground,flush=True)
    assert peak<.001 and feet<.001 and ground[0]>-.001

def coupling(a,part,b,target):
    """Only bearings, pins and their mechanically connected neighbours."""
    key,tag=a.split('_',1) if '_' in a else (a,'')
    if key=='brace':
        leg=tag[:-1]
        if tag[-1]=='0':
            return ((b=='brace_'+leg+'1' and target=='Drag brace' and part in ('Knee','Drag brace'))
                    or (b=='hull' and target=='Stay mount' and part in ('Stay bush','Drag brace')))
        return b=='gear_'+leg and target=='Drag tongue' and part in ('Stay bush','Drag brace')
    if key in ('gear','kneel') and b=='hull':
        return part in ('Upper barrel','Trunnion sleeve') and target in ('Bearing web','Trunnion')
    if key=='gear' and b=='kneel_'+tag:
        return (part,target)==('Upper barrel','Trunnion sleeve')
    if key in ('gear','oleo') and b=='steer_'+tag:
        return part in ('Torque link','Piston') and target=='Fork'
    if key in ('oleo','steer') and b=='wheel_'+tag:
        return ((part=='Axle' and target in ('Axle cap','Flange','Main hub','Nose hub')) or
                (part=='Brake pack' and target in ('Brake vent','Flange','Main hub')))
    if key=='lift' and tag.endswith('3') and b=='shoe_'+tag[0]:
        return (part,target)==('Jack tube','Ankle')
    return False

def hidden(rig):
    q={'gear':1}
    shield=rig.enclosure([k for k in rig.s if k=='visor' or
                         k.startswith(('lower_','upper_','cover_','cuff_','insert_'))],q)
    dirs=[d for d in itertools.product((-1,0,1),repeat=3) if any(d)]
    leaks={}
    n=0
    for k in AXLES:
        hits=rig.exposed('wheel_'+k,shield,q,dirs)
        n+=len(rig.data['wheel_'+k][0])*len(dirs)
        if any(hits):leaks[k]=dict((d,v) for d,v in zip(dirs,hits) if v)
    print('12 bogies x 26 directions:',n,'rays. Leaks',leaks,flush=True)
    assert not leaks

def check_rig(rig,steps):
    rig.sweep(steps)
    hits=rig.report(coupling)
    for p in sorted(hits):print(p)
    assert not hits
    for u in 'LR':
        assert (f'lift_{u}3','Jack tube',f'shoe_{u}','Ankle') in rig.contacts

def linkage(rig):
    """Both independently keyed ends should track the same centre pin."""
    peak=0
    for leg in AXLES[:10]:
        key='brace_'+leg
        pin=geometry([e for e in rig.s[key+'0']['e'] if e['name'].startswith('Knee')])[0].mean(0)
        for t in np.linspace(0,1,481):
            q={'gear':t}
            delta=(pose(rig.s,key+'0',q)-pose(rig.s,key+'1',q))@np.r_[pin,1.]
            peak=max(peak,np.linalg.norm(delta)*SCALE)
    print('Knee split v2 %.3f mm'%(1000*peak),flush=True)
    assert peak<.002
    for ch,lo in [('gear',0),('steer',-1)]:
        group=[k for k in rig.s if rig.follows(k,ch)]
        low=min((rig.at(k,{ch:t})[0][:,1].min()*SCALE,k,t)
                for t in np.linspace(lo,1,241) for k in group)
        print('Lowest',ch,low,flush=True)
        assert low[0]>-.001

def blend_timing(path,rig,angles):
    """Verify saved world transforms by reading back the actual fixture."""
    import bpy
    bpy.ops.wm.open_mainfile(filepath=str(path/'blender/an124.blend'))
    sc=bpy.context.scene
    err=0
    assert sc.frame_end==541
    names=['wheel_'+k for k in AXLES]+['shoe_L','shoe_R']
    origin=np.array([L/2-MAIN,.635,0])
    for start,end,ch in [(0,1,'gear'),(2.26,1.26,'gear'),(5,6.8,'loading'),(9,7.2,'loading')]:
        for t in np.linspace(0,1,61):
            frame=1+60*(start+(end-start)*t)
            sc.frame_set(int(frame),subframe=frame-int(frame))
            a=np.interp(t,*zip(*angles))*ANGLE if ch=='loading' else 0
            M=np.array([[np.cos(a),np.sin(a),0],[-np.sin(a),np.cos(a),0],[0,0,1]])
            for k in names:
                w=bpy.data.objects[k].matrix_world.translation
                target=pose(rig.s,k,{ch:t})@np.r_[rig.s[k]['pv'],1.]
                expected=origin+M@(target[:3]*SCALE-origin)
                err=max(err,np.linalg.norm(expected-[w.x,w.z,-w.y]))
    print('Wheel and shoe centres, v2 vs Blender, worst %.3f mm'%(err*1000))
    assert err<.001

if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:]
    path=QA/'models' if '--fixture' in a else ROOT
    m=json.loads((path/'an124.json').read_bytes())
    rig=Rig(m)
    linkage(rig)
    if "--fixture" in a:blend_timing(path,rig,m["meta"]["tilt"])
    if "--timing-only" in a:sys.exit(0)
    fit(rig,m)
    hidden(rig)
    check_rig(rig,next((int(k) for k in a if k.isdigit()),120))
