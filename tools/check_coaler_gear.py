"""An-72 motion and clearance checks on exported v2, run in background Blender."""
import sys,json,itertools
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import coaler_gear as g
from check_transport_motion import Rig,ROOT,pose,geometry
S=g.L/12
AXLES=['N','L0','L1','R0','R1']

def mating(a,p,b,t):
    if (a,p,b)==('gear_N','Front crank','rod_nose'):return t in ('Rod end','Chrome shaft')
    if (a,p,b,t)==('jack_nose','Jack eye','hull','Ram clevis'):return True
    if a.startswith('foot_'):
        return p=='Prop rod' and b=='prop_'+a[-1] and t in ('Prop ring','Prop housing')
    if a.startswith('prop_'):
        return p in ('Prop swivel','Prop housing') and (b,t)==('hull','Jack mount')
    if a.startswith('cam_'):
        return b==a[4:] and p=='Hinge spindle' and t in ('Nose door inner','Nose door lip')
    if a.startswith('gear_'):
        tag=a[5:]
        if tag=='N':
            return ((b=='hull' and t=='Front bearing' and p in ['Front upright','Trunnion drum']) or
                    (b=='steer_N' and p=='Chrome tube' and t in ('Scissors','Swivel')))
        if b=='hull':
            return t in ('Main trunnion','Trunnion bracket') and p in ('Main upright','Pivot sleeve')
        if b=='link_'+tag:
            return p in ('Main upright','Bottom swivel') and t in ('Swing arm','Brake pipe','Trailing eye')
        return ((p=='Oleo mount' and b=='jack_oil'+tag and t in ('Jack eye','Hydraulic barrel','Jack gland')) or
                (p=='Crank' and b=='rod_fold'+tag and t in ('Chrome shaft','Rod end')) or
                (p=='Knee lug' and b=='stay_'+tag+'1' and t in ('Stay eye','Lock strut')))
    if a.startswith('link_'):
        return ((p=='Stub axle' and b=='wheel_'+a[5:] and t=='Hub') or
                (p in ('Trailing eye','Shock lug') and b=='rod_oil'+a[5:] and t in ('Chrome shaft','Rod end')))
    if a.startswith('jack_'):
        if b=='hull':
            return (p in ['Jack eye','Hydraulic barrel'] and
                ((a.startswith('jack_gate') and t=='Gate bracket') or
                 (a.startswith('jack_fold') and t=='Actuator bracket')))
        return b=='rod_'+a[5:] and p in ['Hydraulic barrel','Jack gland'] and t=='Chrome shaft'
    if a.startswith('stay_'):
        return ((b=='hull' and t=='Stay bracket' and p in ['Lock strut','Stay eye']) or
            (a.endswith('0') and b==a[:-1]+'1' and p in ['Lock strut','Knee'] and t=='Lock strut'))
    if a.startswith('keel_'):
        return ((p=='Sill bearing' and b=='hull' and t=='Well ceiling') or
            (p=='Gate lug' and b.startswith('rod_gate'+a[-1]) and t in ('Chrome shaft','Rod end')))
    return (a,p,b,t)==('steer_N','Axle','wheel_N','Hub')

def cover(rig):
    shield=rig.enclosure([k for k in rig.s if k.startswith(('keel_','hood_','cover_'))],{'gear':1})
    directions=[q for q in itertools.product((-1,0,1),repeat=3) if any(q)]
    count=0
    leaks={}
    for tag in AXLES:
        k='wheel_'+tag
        count+=len(rig.data[k][0])*len(directions)
        ex=rig.exposed(k,shield,{'gear':1},directions)
        if any(ex):leaks[tag]={d:x for d,x in zip(directions,ex) if x}
    if 'N' in leaks:
        from mathutils import Vector
        for d in leaks['N']:
            pts=rig.at('wheel_N',{'gear':1})[0]
            bad=[p for p in pts if shield.ray_cast(Vector(p),Vector(d))[2] is None]
            for p in bad[:4]:
                x,h,y=p*S
                print('through bottom',d,g.L/2-x-d[0]*(h-.798-.325*y*y),y)
    print('Ray count',count,'Leaks',leaks,flush=True)
    return leaks

def fit(rig):
    wheelpoints={k:np.r_[rig.s['wheel_'+k]['pv'],1.] for k in AXLES}
    ax=np.array([v[:3]*S for v in wheelpoints.values()])
    assert np.allclose(ax[1:,0].reshape(2,2),g.X(g.MAIN)+np.array([.69,-.69]),atol=1e-5)
    assert np.isclose(ax[0,0]-ax[1:,0].mean(),8.12,atol=1e-5)
    assert np.isclose(np.ptp(ax[:,2]),4.15,atol=1e-5)
    for k in AXLES:
        w='wheel_'+k
        tyres=[geometry([e])[0]*S for e in rig.s[w]['e'] if 'tyre' in e['name']]
        assert len(tyres)==(2 if k=='N' else 1)
        assert np.allclose([np.ptp(t,axis=0) for t in tyres],
            (.72,.72,.31) if k=='N' else (1.05,1.05,.40),atol=.0001)
        assert max(abs(t[:,1].min()) for t in tyres)<.0001
        m=pose(rig.s,w,{'gear':1})
        delta=(m@wheelpoints[k]-wheelpoints[k])[:3]*S
        if k=='N':
            assert delta[0]<-.75
        else:
            assert abs(delta[2])>.85 and abs(m[1,2])>.99999
    print('Tandem pitch, track, wheelbase, tyre dimensions, ground, 90-degree axis change, aft travel OK',flush=True)

def centre(rig,k,p):
    return np.r_[geometry([e for e in rig.s[k]['e'] if e['name'].split('.')[0]==p])[0].mean(0),1.]

def links(rig):
    # Both rod eyes and the stay knee must remain on their driven pins.
    pairs={}
    for tag in AXLES[1:]:
        k='stay_'+tag
        pairs[k]=(k+'0',k+'1',centre(rig,k+'0','Knee'))
        for label,other in [('fold','gear_'),('oil','link_'),('gate','keel_')]:
            rod='rod_'+label+tag
            pairs[rod]=(rod,other+(tag[0] if label=='gate' else tag),centre(rig,rod,'Rod end'))
    if 'rod_nose' in rig.s:
        pairs['nose']=('rod_nose','gear_N',centre(rig,'rod_nose','Rod end'))
    peak=(0,None,None)
    for t in np.linspace(0,1,481):
        q={'gear':t}
        cache={}
        def M(k):
            if k not in cache:cache[k]=pose(rig.s,k,q)
            return cache[k]
        for key,(a,b,pt) in pairs.items():
            err=np.linalg.norm((M(a)-M(b))@pt)*1000*S
            if err>peak[0]:peak=err,key,t
    print('Knee and ram eye peak separation (mm)',peak,flush=True)
    return peak[0]

def combined(rig):
    """Ground contact plus simultaneous steering and gear. Match viewer.js."""
    low=1.
    for s in np.linspace(0,1,241):
        q={'gear':s}
        for tag in ('N','L0','L1'):
            low=min(low,rig.at('wheel_'+tag,q)[0][:,1].min()*S)
        low=min(low,rig.at('keel_L',q)[0][:,1].min()*S)
    last=1
    for side in 'LR':
        if 'foot_'+side not in rig.s:continue
        for sign in (1,-1):
            foot=min(rig.at('foot_'+side,{'cargo_aft':f*sign})[0][:,1].min()*S for f in np.linspace(0,1,241))
            last=min(foot,last)
            assert -.0001<foot<.004
    print('Lowest point, wheels and lower gates (mm)',low*1000,'foot pad (mm)',last*1000 if 'foot_L' in rig.s else 'N/A',flush=True)
    assert low>-.00015
    group=[k for k in rig.s if k in ('wheel_N','steer_N','gear_N','jack_nose','rod_nose')
           or k.startswith(('cover_N','cam_cover_N'))]
    for t in np.linspace(.0,.15,37):
        for sign in (-1,1):
            q={'gear':t,'steer':sign*max(0,1-t/.15)}
            rig.sample(q,'turn and gear',t,group)

def timing(rig):
    import bpy
    bpy.ops.wm.open_mainfile(filepath=str(g.QA/'models/blender/an72.blend'))
    scene=bpy.context.scene
    peak=0
    count=0
    where=None
    # Compare parent-driven pivot locations, including wheel centres.
    for t in np.linspace(0,1,61):
        for ch,s,amt in [('gear',t,t),('gear',2.26-t,t),
                         ('cargo_aft',2.45+.46*t,t),('cargo_aft',3.58+.64*t,-t)]:
            frame=1+s*60
            scene.frame_set(int(frame),subframe=frame-int(frame))
            for k,v in rig.s.items():
                if not rig.follows(k,ch):continue
                M=bpy.data.objects[k].matrix_world.translation
                p=pose(rig.s,k,{ch:amt})@np.r_[v['pv'],1.]
                delta=np.linalg.norm(p[:3]*S-[M.x,M.z,-M.y])
                if delta>peak:peak,where=delta,(s,k)
                count+=1
    print('World pivots in v2 and saved Blend',count,'max error mm',peak*1e3,where,flush=True)
    assert peak<.001

def run():
    args=sys.argv[sys.argv.index('--')+1:]
    m=json.loads(((g.QA/'models' if '--fixture' in args else ROOT)/'an72.json').read_bytes())
    rig=Rig(m)
    fit(rig)
    peak=links(rig)
    combined(rig)
    if "--fixture" in args:timing(rig)
    rig.sweep(next((int(x) for x in args if x.isnumeric()),24))
    hits=rig.report(mating)
    for p in sorted(hits):print(p,flush=True)
    leaks=cover(rig)
    assert not hits and not leaks and peak<.6
if __name__=='__main__':run()
