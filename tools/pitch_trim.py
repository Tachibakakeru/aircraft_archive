"""Pitch trim conventions for v2. Positive slider = nose up.
Tab stops are relative to the elevator. Neutral offsets model the
released-control response, NOT a commanded extra surface or an AFM limit.
See models/blender/pitch-trim.md for evidence and assumptions by variant.
"""
from math import radians

# side, inboard/outboard stations as fractions of tail semispan, fraction
# of elevator chord occupied by the tab, up/down stops in degrees.
TABS = {
    'c172':     [('R', .14,.698,.268,22,19)],
    'c182':     [('R', .15,.733,.287,24,15)],
    'c182t':    [('R', .15,.733,.287,24,15)],
    'c206':     [('R', .16,.752,.315,25,5)],
    # 208 MM 6-00-01, S.S. in inches over the 123-inch half span.
    'c208':     [('LR',44.12/123,105.46/123,.40,15,15)],
    'c208b':    [('LR',44.12/123,105.46/123,.40,15,15)],
    'kodiak900':[('LR',.21,.736,.308,18,12)],
    'rv10':     [('L',.212,.72,.36,0,35),('R',.212,.72,.36,23.5,35)],
    'rv14':     [('L',.29,.691,.347,12,33.5)],
    'slingtsi': [('L',.29,.662,.33,5,25)],
}

# Signed input at released stick, blended out towards the existing stops.
# Both links of the An-70 elevator must receive the same command.
SPRINGS = dict(sr20=.18,sr22=.18,sr22t=.18,da20=.16,velise=.14,explorer=.14,
               ventus3=.155,arcus=.16,as33me=.15,ask21b=.17,ask21=.17)
POWER = dict(an70=.09,an124=.14,an148=.13,an158=.13,an178=.13,an225=-.18)
LABELS = {
    'tab':('升降舵配平片','Elevator trim tab','昇降舵トリムタブ'),
    'tabs':('雙側升降舵配平片','Elevator trim tabs','左右の昇降舵トリムタブ'),
    'spring':('彈簧配平・鬆桿示意','Spring trim · stick free','スプリングトリム・中立位置'),
    'bias':('俯仰配平・舵面示意','Pitch trim · response','ピッチトリム・舵面応答'),
    'ths':('可調水平安定面配平','Stabilizer trim','水平安定板トリム'),
    'force':('縱向力配平・週期桿','Longitudinal force trim','縦方向フォーストリム'),
}

def configure(model):
    key=model['meta']['model']
    controls=model['controls']
    if key in SPRINGS or key in POWER:
        mode='spring' if key in SPRINGS and key!='as33me' else 'bias'
        targets=[s for s in model['surfaces'] if s['channel']=='elevators']
        assert targets
        for surface in targets:
            surface['pitchBias']=SPRINGS.get(key,POWER.get(key))
        if not any(c['id']=='trim' for c in controls):
            controls.insert(1+next(i for i,c in enumerate(controls) if c['id']=='elevators'),
                            dict(id='trim',min=-1,max=1,step=.01))
    elif key in TABS or key in ('da40','l410ng','bell412','belugaxl'):
        mode={'belugaxl':'ths','bell412':'force'}.get(key,'tabs' if key in
               ('rv10','l410ng','kodiak900','c208','c208b') else 'tab')
    else:
        return
    ctl=next(c for c in controls if c['id']=='trim')
    ctl.update(label=dict(zip(('zh','en','ja'),LABELS[mode])),min=-1)
    model['meta']['pitchTrim']=mode

def mix(s, value, trim):
    return value+s.get('pitchBias',0)*trim*(1-abs(value))

def demo(t):
    # A separate, bipolar demonstration late in the existing timeline.
    return max(0,1-abs(t-.7)*10)-max(0,1-abs(t-.9)*10)

def animate(model,rig,scene):
    if 'pitchTrim' not in model['meta']:return
    import numpy as np
    for s in model['surfaces']:
        if s['channel']!='trim' and 'pitchBias' not in s:continue
        ob=rig[s['id']]['object']
        assert ob.rotation_mode=='AXIS_ANGLE'
        action=ob.animation_data.action
        bag=action.layers[0].strips[0].channelbag(ob.animation_data.action_slot)
        curve=next(f for f in bag.fcurves if f.data_path=='rotation_axis_angle' and f.array_index==0)
        # A negative trim key from setting up the joint must not extend the GLB.
        bounds=s.get('motion',[(-1,-1),(0,0),(1,1)])
        def angle(frame):
            t=demo((frame-1)/(scene.frame_end-1))
            if s['channel']=='trim':
                u=t
            else:
                u=np.interp(curve.evaluate(frame)/s['angle'],*zip(*[(b,a) for a,b in bounds]))
                u=mix(s,u,t)
            return float(s['angle']*np.interp(u,*zip(*bounds)))
        values=[angle(i) for i in range(1,scene.frame_end+1)]
        curve.keyframe_points.clear()
        for i,v in enumerate(values,1):
            curve.keyframe_points.insert(i,v,options={'FAST'}).interpolation='LINEAR'
        curve.update()
        if 'pitchBias' in s:ob['pitchBias']=s['pitchBias']

def tab_joint(name,a,b,parent,up,down):
    import build_dreamlifter_blender as d
    from mathutils import Vector
    axis=Vector(b)-Vector(a)
    maximum=max(up,down)
    d.joint(name,a,axis,radians(-maximum if axis.y>0 else maximum),'trim','hstab',parent,
            motion=[(-1,-up/maximum),(0,0),(1,down/maximum)])
