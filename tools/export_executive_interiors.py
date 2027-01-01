"""Build editable interior modules and one animated GLB per jet.
blender -b --python-exit-code 1 -P tools/export_executive_interiors.py [-- g700 ...]
"""
import bpy
import json
import math
from pathlib import Path
import struct
import sys

import numpy as np
from mathutils import Vector, Quaternion

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from airlift_equipment import unpack
from export_blender_glb import export


def blender(vec):
    x, y, z = vec
    return Vector((x, -z, y))


def interior(path, poses=None):
    data = json.loads(path.read_bytes())
    k=path.stem
    yaw550={'an26':7,'an32':7,'an72':7,'an74':7,'an132':7,'at802f':6,'c208':10,'c208b':10}
    yaw_station=(data.get('refit548') and data.get('yawView554',True)) or (data.get('deck550') and k in yaw550)
    if yaw_station:
        if not poses:
            raise ValueError('Use --poses <yaw_poses.cjs output> to preserve the rudder trim station for '+k)
        pose=json.loads((poses/(k+'.json')).read_bytes())
        kit=json.loads((ROOT/'models/yaw-kit.json').read_bytes())[k]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    drive={}
    if k=='emb203':
        if not poses:
            raise ValueError("EMB-203 needs --poses <flight_poses.cjs output> for linked propeller animation")
        drive=json.loads((poses/(k+'.json')).read_bytes())['drive']
    scene.frame_start, scene.frame_end = 1, len(drive['power']) if drive else 121
    scene.render.fps = 30
    scene.world = bpy.data.worlds.new('Daylight')
    scene.world.color = (.56, .64, .76)
    scene['suite'] = data['suite']
    scene['note'] = 'Display study in metres. Independent interior. Ground indications only.'
    mats, pivots = {}, {}

    def link(name, block=None):
        obj = bpy.data.objects.new(name, block)
        scene.collection.objects.link(obj)
        return obj

    def material(name, color):
        # A trim plate and a display can share their name suffix while
        # using different finishes. Retain both colours in portable files.
        color = tuple(color) + ((1.0,) if len(color)==3 else ())
        key = (name,color)
        if key not in mats:
            m = mats[key] = bpy.data.materials.new(name)
            m.diffuse_color = color
            m.use_nodes = True
            p = m.node_tree.nodes.get('Principled BSDF')
            p.inputs['Base Color'].default_value = color
            if name == 'electro':
                # A light, translucent tint in the portable sample. Dynamic tint
                # is a web material effect, the physical rocker is a rig joint.
                p.inputs['Alpha'].default_value = .18
            metal = name in ('chrome', 'alloy', 'champagne')
            p.inputs['Metallic'].default_value = .68 if metal else 0
            p.inputs['Roughness'].default_value = .27 if metal else .51
            if name.startswith('LCD') or name in ('cream', 'lamp', 'cyan', 'green', 'amber'):
                p.inputs['Emission Color'].default_value = color
                p.inputs['Emission Strength'].default_value = .75
        return mats[key]

    signed = {'ailerons','yaw','steer','rudder'}
    if data.get('ga') or data.get('archive') or data.get('refit548') or data.get('deck550'):
        exterior = json.loads((ROOT/'models'/path.name).read_bytes())
        signed.update(c['id'] for c in exterior['controls'] if c['min'] < 0)
    rest = {j['id']:blender(j['pv']) for j in data['rig']}
    for j in data['rig']:
        joint = link(j['id'])
        pivots[j['id']] = joint
        joint['channel'] = j['channel']
        joint.empty_display_size = .027
        origin = rest[j['id']]
        if j.get('parent'):
            joint.parent = pivots[j['parent']]
            origin = origin - rest[j['parent']]
        axis = blender(j['ax'])
        # Cockpit looks along -Z. Right roll turns the wheel clockwise.
        if j['channel']=='ailerons' and j['angle']*j['ax'][2]>0:
            j['angle']=-j['angle']
        keys=[(1,0,0),(34,1,1),(60,1,0),(90,-1,-1),(121,0,0)]
        if path.stem=='pc12pro' and j['channel'] in ('rudder','ailerons'):
            # A separate pedal input with no manual roll demonstrates
            # the spring link used by FlightControls.rollTravel.
            u=.16 if j['channel']=='ailerons' else 1
            keys[-1:]=[(100,0,0),(106,u,0),(114,-u,0),(121,0,0)]
        aft=data.get('thrust',{}).get('aft',0)
        combined=j['channel']=='power' and aft and 'needle' not in j['id'].lower()
        if combined:
            keys=[(1,0,0),(34,1,1),(60,1,0),(90,0,0),(94,0,0),(104,-aft,0),(109,-aft,0),(118,0,0),(121,0,0)]
        if j['channel']=='reverse':
            # Wait for the forward levers to reach idle before lifting the triggers.
            keys=[(1,0,0),(90,0,0),(104,1,0),(109,1,0),(121,0,0)]
        elif j['channel']=='toga':
            keys=[(1,0,0),(7,0,0),(11,1,0),(15,0,0),(121,0,0)]
        if abs(j['angle'])>math.pi:
            # Do not let quaternion interpolation take the short path
            # across zero for the DC-10 engine needles.
            keys[1:1]=[(17,.5,0)]
            keys[4:4]=[(75,.5,0)]
        if j['channel'] in drive:
            keys=[(f,u,0) for f,u in enumerate(drive[j['channel']],1)]
        for frame, u, pitch in keys:
            if j['channel'] not in signed and not combined:
                u = max(0, u)
            joint.location = origin + (pitch if j['channel']=='ailerons' else u)*blender(j['slide'] or [0,0,0])
            if 'bridgeZ' in j:
                joint.location += blender([0, -u*j.get('drop',0), u*j['bridgeZ']])
                if 'payout' in j:
                    joint.scale.z=1+u*j['payout']
                    joint.keyframe_insert(data_path='scale', frame=frame)
            joint.rotation_mode = 'QUATERNION'
            joint.rotation_quaternion = (Quaternion((1,0,0),j.get('pitch',0)*pitch+j.get('trimBias',0)*u)
                                         @ Quaternion(axis, j['angle']*u))
            joint.keyframe_insert(data_path='rotation_quaternion', frame=frame)
            if j['slide'] or 'bridgeZ' in j:
                joint.keyframe_insert(data_path='location', frame=frame)

    for e in data['meshes']:
        v, f = unpack(e)
        joint = e.get('joint')
        if joint:
            v = v - next(j['pv'] for j in data['rig'] if j['id']==joint)
        mesh = bpy.data.meshes.new(e['name'])
        coords = v[:, [0,2,1]] * [1,-1,1]
        # A glTF scale track switches the lamps without relying on Blender's
        # viewport-only hide flag. Scale about the lens, not the aircraft origin.
        gear_lamp=(data.get('deck549') or data.get('deck551') or data.get('deck552') or data.get('deck553') or data.get('lamps554') or path.stem=='h225') and e['name'].startswith(('Undercarriage down lamps ', 'Undercarriage transit lamps '))
        if gear_lamp:
            lamp_centre=coords.mean(axis=0)
            coords-=lamp_centre
        mesh.from_pydata(coords.tolist(), [], f.tolist())
        mesh.update()
        mesh.polygons.foreach_set('use_smooth', np.ones(len(f), dtype=bool))
        mesh.set_sharp_from_angle(angle=math.radians(47))
        for i,station in enumerate(e.get('repeatZ',[0])):
            obj = link(e['name']+(f' #{i+1}' if i else ''), mesh)
            obj.location.y = -station
            if gear_lamp:
                obj.location=lamp_centre
                # Follow the actual selector stops (down, transit, up, transit, down).
                down=' down ' in e['name']
                for frame in (1,2,33,34,60,61,89,90,121):
                    lit=(frame==1 or frame>=90) if down else (1<frame<34 or 60<frame<90)
                    obj.scale=(1.,)*3 if lit else (.0001,)*3
                    obj.keyframe_insert('scale',frame=frame)
            if joint:
                obj.parent = pivots[joint]
        mesh.materials.append(material(e['name'].split(' ')[-1], e['c']))

    # A static avionics reference in portable files. The interactive version
    # draws live LCD textures in JS instead of baking a particular flight state.
    for d in data['displays']:
        if d['kind'].startswith('pa') and data['id'] in ('warrior2','dakota','arrow3'):
            # The PA-28 mesh already contains physical instruments. The
            # interactive overlay is drawn by the viewer only.
            continue
        x,y,z=d['centre']
        w,h=d['w'],d['h']
        vs,fs,colors=[],[],[]
        def tile(c, u, v, du, dv, layer=0):
            index=len(vs)
            for i,l in [(0,0),(1,0),(1,1),(0,1)]:
                vs.append((x+(u+du*i-.5)*w,-z-layer*.00015,y+(v+dv*l-.5)*h))
            fs.append(tuple(range(index,index+4)))
            colors.append(c)
        if d['kind']=='vario':
            for i in range(41):
                angle=(i-20)*.112
                for j in range(3 if i%4==0 else 1):
                    r=.414-.025*j
                    tile(2,.491-r*math.cos(angle),.49+r*math.sin(angle),.018,.02)
            tile(3,.124,.491,.38,.018,1)
            tile(3,.47,.47,.06,.06,1)
        elif d['kind'] in ('attitude','hsi'):
            for i in range(36):
                a=math.pi*i/18
                tile(2,.491+.43*math.sin(a),.491+.43*math.cos(a),.018,.018)
            if d['kind']=='attitude':
                for j in range(30):
                    size=math.sqrt(.36**2-(.0118*j)**2)
                    tile(0,.5-size,.5+.0118*j,size*2,.012)
                    tile(1,.5-size,.488-.0118*j,size*2,.012)
                tile(2,.25,.494,.5,.012,1)
            else:
                tile(3,.493,.166,.014,.67)
                tile(2,.33,.48,.34,.025,1)
        elif d['kind']=='dial' or d['kind'].startswith('engine'):
            for i in range(56):
                angle=2.28+i*.089
                for j in range(3 if i%5==0 else 1):
                    r=.422-.023*j
                    tile(2,.494+r*math.cos(angle),.49-r*math.sin(angle),.012,.023)
            for i in range(28):
                tile(3,.486-.009*i,.49-.0105*i,.023,.024,1)
        elif d['kind'] in ('pfd','standby'):
            tile(0,.17,.5,.66,.48)
            tile(1,.17,.14,.66,.36)
            for i in range(7):
                tile(2,.42,.31+i*.062,.16,.006,1)
            for i in range(10):
                for u in (.05,.885):
                    tile(2,u,.18+i*.079,.066,.009)
            tile(3,.29,.48,.42,.017,2)
        elif d['kind'] in ('nav','sail'):
            for i in range(16):
                tile(2,.48+.12*math.sin(i*.4),.09+i*.049,.021,.033)
            tile(3,.44,.05,.12,.02)
        elif d['kind']=='sys':
            for i in range(4):
                tile(3,.16,.19+.2*i,.68,.009)
                tile(2,.34+.09*i,.19+.2*i,.028,.13)
        elif d['kind']=='eng':
            for i in range(data['engines']):
                for j in range(22):
                    a=math.pi*(j*.075-.31)
                    tile(3,(i+.49)/data['engines']+min(.12,.43/data['engines'])*math.sin(a),.55+.188*math.cos(a),.012,.021)
        elif d['kind']=='mcp':
            for i in range(4):
                for j in range(5):
                    tile(3,.06+.25*i+.023*j,.29,.014,.43)
        else:
            for i in range(2):
                for j in range(4):
                    tile(4,.035+i*.48,.041+j*.238,.44,.21)
                    tile(2,.12+i*.48,.13+j*.238,.24,.019,1)
        mesh=bpy.data.meshes.new('LCD '+d['kind'])
        mesh.from_pydata(vs, [], fs)
        for index,c in enumerate(((.04,.28,.7),(.34,.14,.055),(.7,.9,1),(.1,.8,.52),(.03,.1,.17))):
            mesh.materials.append(material('LCD '+str(index),[*c,1]))
        for face,c in zip(mesh.polygons,colors):
            face.material_index=c
        link(mesh.name,mesh)

    for i,view in enumerate(data['views']):
        cam=link('View '+str(i+1), bpy.data.cameras.new('Lens'))
        cam.location=blender(view['eye'])
        cam.rotation_euler=(blender(view['target'])-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.data.sensor_fit='VERTICAL'
        cam.data.angle=math.radians(view['fov'])
        cam.data.clip_start=.007
        if i==0:
            scene.camera=cam
    scene.frame_set(1)
    out=ROOT/'models/blender'/(path.stem+'_interior.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
    export(cameras=bool(drive or data.get("deck555")))
    data_glb=(ROOT/'models/glb'/out.with_suffix('.glb').name).read_bytes()
    magic,version,size,length=struct.unpack('<4sIII',data_glb[:16])
    assert (magic,version,size)==(b'glTF',2,len(data_glb))
    payload=json.loads(data_glb[20:20+length])
    channels=payload['animations'][0]['channels']
    animated={payload['nodes'][c['target']['node']]['name'] for c in channels}
    assert not set(pivots)-animated, set(pivots)-animated
    assert len(payload['meshes'])>=len(data['meshes'])
    if yaw_station:
        # Match the trim segment of the existing exterior clips. The web
        # viewer constructs this station at runtime, so it isn't in rig[].
        from sync_yaw import run_part
        start=5 if k in ('dh8a','dh8b','dh8c','dhc6-400','l410ng') else 6
        run_part(k,kit,pose,ROOT/'models',True,data.get('yawStart551',yaw550.get(k,start)))
    print('OK',path.stem,flush=True)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    poses=None
    if '--poses' in args:
        i=args.index('--poses')
        poses=Path(args[i+1])
        del args[i:i+2]
    folder=ROOT/'models/interiors'
    for path in ([folder/(k+'.json') for k in args] or sorted(folder.glob('*.json'))):
        interior(path,poses)
