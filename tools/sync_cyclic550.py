"""Transfer the actual flight-deck stick demo to rotor pitch. Run after interior export.
Blender -b --python-exit-code 1 -P tools/sync_cyclic550.py [-- ids]
"""
from math import asin, atan2, cos, sin, hypot, copysign
from pathlib import Path
import json
import sys

import bpy
from mathutils import Vector, Quaternion
sys.path.insert(0,str(Path(__file__).resolve().parent))
from export_blender_glb import export

ROOT=Path(__file__).resolve().parents[1]/'models'
from rotor_interiors import BUILDERS
FLEET=tuple(BUILDERS)


def travel(j,u):
    curve=j.get('motion',[])
    for (a,y),(b,z) in zip(curve,curve[1:]):
        if u<=b:return y+(z-y)*max(0,(u-a)/(b-a))
    return curve[-1][1] if curve else u


def read_command(j):
    """Read the actual slide or hinge, including interpolation between cockpit frames."""
    o=bpy.data.objects[j['id']]
    def basis(p):
        x,y,z=p
        return Vector((x,-z,y))
    if j.get('slide'):
        axis=basis(j['slide'])
        return (o.location-basis(j['pv'])).dot(axis)/axis.length_squared
    q=o.rotation_quaternion
    return 2*atan2(Vector((q.x,q.y,q.z)).dot(basis(j['ax'])),q.w)/j['angle']


def sync(k):
    assert k in FLEET or k=='md520n'
    path=ROOT/'blender'/f'{k}.blend'
    model=json.loads((ROOT/f'{k}.json').read_bytes())
    cabin=json.loads((ROOT/'interiors'/f'{k}.json').read_bytes())
    rig=cabin['rig']
    linked={}
    extra=[]
    if cabin.get('deck555'):
        for key in ('collective','yaw','gear'):
            group=[s for s in model['surfaces'] if s.get('channel')==key]
            if not group:continue
            linked[key]=next(j for j in rig if j['channel']==key)
            if key!='collective':
                assert all(not j.get('start') and not any(p.get('slide') for p in j['e']) for j in group)
                extra.extend(group)
    arm=next(j for j in rig if j.get('pitch') and j['channel']=='ailerons')
    blades=[j for j in model['surfaces'] if j.get('channel')=='collective' and j.get('parent')=='mainshaft']
    mast=next(j for j in model['surfaces'] if j['id']=='mainshaft')
    bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False)
    fps=bpy.context.scene.render.fps

    # Read the actual cockpit clip, including any longitudinal trim bias.
    bpy.ops.wm.open_mainfile(filepath=str(path.with_name(k+'_interior.blend')),use_scripts=False)
    scene=bpy.context.scene
    stick=bpy.data.objects[arm['id']]
    commands=[]
    for frame in range(4*fps+1):
        t=1+frame*scene.render.fps/fps
        scene.frame_set(int(t),subframe=t-int(t))
        v=stick.rotation_quaternion @ Vector((0,0,1))
        commands.append((-asin(v.x)/arm['angle'],atan2(-v.y,v.z)/arm['pitch'],
                         {key:read_command(j) for key,j in linked.items()}))
    for key in linked:
        values=[row[2][key] for row in commands]
        assert min(values)<(-.96 if key=='yaw' else .01) and max(values)>.96
        assert abs(values[-1])<1e-4
    assert max(v[0] for v in commands)>.96 and min(v[1] for v in commands)<-.96

    bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False)
    scene=bpy.context.scene
    objects=bpy.data.objects
    shaft=objects['mainshaft']
    # Preserve the v550 reference clip. The later fleet uses the deck clip for
    # collective, yaw and retractable gear too. Leave doors and shaft speed intact.
    assert scene.frame_end>=len(commands)
    for j in blades:
        o=objects[j['id']]
        assert o.parent==shaft and o.rotation_mode=='AXIS_ANGLE'
        if not linked and 'sky_collective_base' not in o:
            base=[]
            for frame in range(1,len(commands)+1):
                scene.frame_set(frame)
                base.append(o.rotation_axis_angle[0])
            o['sky_collective_base']=base
    poses=[]
    for frame,(roll,aft,controls) in enumerate(commands,1):
        scene.frame_set(frame)
        phase=shaft.rotation_axis_angle[0]
        c,s=cos(phase),sin(phase)
        gain=copysign(.22,mast['rpm'])/max(1,hypot(roll,aft))
        angles=[]
        for j in blades:
            o=objects[j['id']]
            base=controls['collective'] if linked else o['sky_collective_base'][frame-1]/j['angle']
            a,b,r=j['ax']
            f=a*mast['ax'][1]-b*mast['ax'][0]
            u=base+gain*((f*c+r*s)*roll+(r*c-f*s)*aft)
            angles.append(j['angle']*max(0,min(1,u)))
        for j in extra:
            angles.append(j['angle']*travel(j,controls[j['channel']]))
        poses.append(angles)
    moving=blades+extra
    for i,j in enumerate(moving):
        o=objects[j['id']]
        for frame,angles in enumerate(poses,1):
            o.rotation_axis_angle[0]=angles[i]
            o.keyframe_insert('rotation_axis_angle',index=0,frame=frame)
        if j in blades:
            baseline=([row[2]['collective']*j['angle'] for row in commands]
                      if linked else o['sky_collective_base'])
            assert max(abs(p[i]-b) for p,b in zip(poses,baseline))>.02
    scene.frame_set(1)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
    export()
    bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False)
    for frame,angles in enumerate(poses,1):
        bpy.context.scene.frame_set(frame)
        for angle,j in zip(angles,moving):
            assert abs(bpy.data.objects[j['id']].rotation_axis_angle[0]-angle)<1e-5
    # Import GLB and compare actual local blade rotations (quaternion sign independent).
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=fps
    bpy.ops.import_scene.gltf(filepath=str(ROOT/'glb'/f'{k}.glb'))
    for frame,angles in enumerate(poses,1):
        bpy.context.scene.frame_set(frame)
        for angle,j in zip(angles,moving):
            x,y,z=j['ax']
            q=Quaternion((x,-z,y),angle)
            obs=bpy.data.objects[j['id']].matrix_local.to_quaternion()
            assert abs(q.dot(obs))>.999997,(k,frame,j['id'],angle,obs)
    print('CYCLIC',k,len(blades),len(poses),len(moving),flush=True)


if __name__=='__main__':
    for key in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else FLEET):
        sync(key)
