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
FLEET=('r22','cabrig2','bell412','h225')


def sync(k):
    assert k in FLEET
    path=ROOT/'blender'/f'{k}.blend'
    model=json.loads((ROOT/f'{k}.json').read_bytes())
    rig=json.loads((ROOT/'interiors'/f'{k}.json').read_bytes())['rig']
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
        commands.append((-asin(v.x)/arm['angle'],atan2(-v.y,v.z)/arm['pitch']))
    assert max(v[0] for v in commands)>.96 and min(v[1] for v in commands)<-.96

    bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False)
    scene=bpy.context.scene
    objects=bpy.data.objects
    shaft=objects['mainshaft']
    # Save the exact pre-cyclic clip for an idempotent rebuild. Do not touch
    # shaft RPM, tail, SAR animation, gear or the original scene duration.
    assert scene.frame_end>=len(commands)
    for j in blades:
        o=objects[j['id']]
        assert o.parent==shaft and o.rotation_mode=='AXIS_ANGLE'
        if 'sky_collective_base' not in o:
            base=[]
            for frame in range(1,len(commands)+1):
                scene.frame_set(frame)
                base.append(o.rotation_axis_angle[0])
            o['sky_collective_base']=base
    poses=[]
    for frame,(roll,aft) in enumerate(commands,1):
        scene.frame_set(frame)
        phase=shaft.rotation_axis_angle[0]
        c,s=cos(phase),sin(phase)
        gain=copysign(.22,mast['rpm'])/max(1,hypot(roll,aft))
        angles=[]
        for j in blades:
            o=objects[j['id']]
            base=o['sky_collective_base'][frame-1]/j['angle']
            a,b,r=j['ax']
            f=a*mast['ax'][1]-b*mast['ax'][0]
            u=base+gain*((f*c+r*s)*roll+(r*c-f*s)*aft)
            angles.append(j['angle']*max(0,min(1,u)))
        poses.append(angles)
    for i,j in enumerate(blades):
        o=objects[j['id']]
        for frame,angles in enumerate(poses,1):
            o.rotation_axis_angle[0]=angles[i]
            o.keyframe_insert('rotation_axis_angle',index=0,frame=frame)
        assert max(abs(p[i]-b) for p,b in zip(poses,o['sky_collective_base']))>.02
    scene.frame_set(1)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
    export()
    bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False)
    for frame,angles in enumerate(poses,1):
        bpy.context.scene.frame_set(frame)
        for angle,j in zip(angles,blades):
            assert abs(bpy.data.objects[j['id']].rotation_axis_angle[0]-angle)<1e-5
    # Import GLB and compare actual local blade rotations (quaternion sign independent).
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=fps
    bpy.ops.import_scene.gltf(filepath=str(ROOT/'glb'/f'{k}.glb'))
    for frame,angles in enumerate(poses,1):
        bpy.context.scene.frame_set(frame)
        for angle,j in zip(angles,blades):
            x,y,z=j['ax']
            q=Quaternion((x,-z,y),angle)
            obs=bpy.data.objects[j['id']].matrix_local.to_quaternion()
            assert abs(q.dot(obs))>.999997,(k,frame,j['id'],angle,obs)
    print('CYCLIC',k,len(blades),len(poses),flush=True)


if __name__=='__main__':
    for key in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else FLEET):
        sync(key)
