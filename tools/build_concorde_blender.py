"""Blender --background --python tools/build_concorde_blender.py

Original educational Concorde model, metres in Blender, nose +X, Z up.
Exports editable rigged .blend and the archive's quantized v2 JSON.
Geometry is an interpretation of published dimensions, not CAD or flight simulation.
"""
import bpy
import json
import math
from array import array
from base64 import b64encode
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
SCALE = 12 / 62.10
RIG = {}
OBJECTS = []


def profile(rows, x):
    """Shape-preserving cubic sections; no overshoot at the cylindrical cabin."""
    i = next((i for i in range(len(rows)-1) if x <= rows[i+1][0]), len(rows)-2)
    a,b = rows[i:i+2]
    h=b[0]-a[0]; t=max(0,min(1,(x-a[0])/h))
    result=[]
    for k in range(1,len(a)):
        d=(b[k]-a[k])/h
        prev=(a[k]-rows[i-1][k])/(a[0]-rows[i-1][0]) if i else d
        nxt=(rows[i+2][k]-b[k])/(rows[i+2][0]-b[0]) if i+2<len(rows) else d
        m0=2*prev*d/(prev+d) if prev*d>0 else 0
        m1=2*nxt*d/(nxt+d) if nxt*d>0 else 0
        result.append((2*t**3-3*t*t+1)*a[k]+(t**3-2*t*t+t)*h*m0
                      +(-2*t**3+3*t*t)*b[k]+(t**3-t*t)*h*m1)
    return result


def sampled(rows, step=.25):
    xs=[a[0]+(b[0]-a[0])*j/max(1,math.ceil((b[0]-a[0])/step))
        for a,b in zip(rows,rows[1:]) for j in range(max(1,math.ceil((b[0]-a[0])/step)))]
    return [(x,*profile(rows,x)) for x in xs]+[rows[-1]]


def tr(zh, en, ja):
    return dict(zh=zh, en=en, ja=ja)


def material(name, color, metal=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    p = m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Metallic'].default_value = metal
    p.inputs['Roughness'].default_value = .34
    return m


def mesh(name, verts, faces, mat, part, joint=None, smooth=False):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    ob = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(ob)
    data.materials.append(mat)
    ob['partId'] = part
    if joint:
        ob.parent = RIG[joint]['object']
        ob.matrix_parent_inverse = ob.parent.matrix_world.inverted()
        ob['joint'] = joint
    for p in data.polygons:
        p.use_smooth = smooth
    OBJECTS.append(ob)
    return ob


def joint(name, pivot, axis, angle, channel, part):
    ob = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(ob)
    ob.location = pivot
    ob.empty_display_type = 'ARROWS'
    ob.empty_display_size = .8
    bpy.context.view_layer.update()
    RIG[name] = dict(object=ob, pivot=pivot, axis=axis, angle=angle, channel=channel, part=part)


def rotor(name, centre, rpm):
    joint(name, centre, (1,0,0), 0, None, 'engine')
    RIG[name]['rpm'] = rpm
    RIG[name]['object']['demo_rpm'] = rpm
    return name


def rotor_blades(name, centre, profile, blades, thickness, mat, joint_name):
    """One mesh per blade row. Profile points are (depth, radius, sweep radians)."""
    x,y,z = centre
    vertices, faces = [], []
    n = len(profile)
    for i in range(blades):
        theta = math.tau*i/blades
        base = len(vertices)
        vertices.extend((x-depth+offset,y+r*math.cos(theta+sweep),z+r*math.sin(theta+sweep))
                        for offset in (-thickness/2,thickness/2) for depth,r,sweep in profile)
        faces.extend((tuple(base+j for j in reversed(range(n))),
                      tuple(base+n+j for j in range(n))))
        for j in range(n):
            k = (j+1) % n
            faces.append((base+j,base+k,base+k+n,base+j+n))
    return mesh(name,vertices,faces,mat,'engine',joint_name)


def keyframe_joint(rig, steps):
    obj = rig['object']
    obj.rotation_mode = 'AXIS_ANGLE'
    angle = rig['angle']
    if 'rpm' in rig:
        render = bpy.context.scene.render
        angle = math.tau * rig['rpm'] * render.fps_base / render.fps
    for progress, amount in steps:
        obj.rotation_axis_angle = (angle*amount,*rig['axis'])
        obj.keyframe_insert('rotation_axis_angle',frame=1+60*progress)


def loft(name, stations, mat, part, joint_name=None, sides=48):
    # x, lateral radius, vertical centre, vertical radius
    verts = [(x, ry*math.cos(a*2*math.pi/sides), z+rz*math.sin(a*2*math.pi/sides))
             for x, ry, z, rz in stations for a in range(sides)]
    faces = [(j*sides+k, j*sides+(k+1)%sides, (j+1)*sides+(k+1)%sides, (j+1)*sides+k)
             for j in range(len(stations)-1) for k in range(sides)]
    faces += [tuple(reversed(range(sides))), tuple(range((len(stations)-1)*sides, len(stations)*sides))]
    return mesh(name, verts, faces, mat, part, joint_name, True)


def prism(name, outline, thick, mat, part, joint_name=None):
    verts = [(x,y,z+dz) for dz in (-thick/2, thick/2) for x,y,z in outline]
    n = len(outline)
    faces = [tuple(reversed(range(n))), tuple(range(n,n*2))]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    return mesh(name, verts, faces, mat, part, joint_name)


def rod(name, a, b, radius, mat, part, joint_name=None, sides=16):
    axis = (Vector(b)-Vector(a)).normalized()
    u = axis.cross(Vector((0,0,1)))
    if u.length < .1:
        u = axis.cross(Vector((0,1,0)))
    u.normalize()
    v = axis.cross(u)
    verts = [tuple(Vector(c)+radius*(math.cos(i*math.tau/sides)*u+math.sin(i*math.tau/sides)*v))
             for c in (a,b) for i in range(sides)]
    faces = [(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)]
    faces += [tuple(reversed(range(sides))),tuple(range(sides,sides*2))]
    return mesh(name, verts, faces, mat, part, joint_name, True)


def build():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    white = material('Ivory heat-reflecting airframe',(.86,.89,.92))
    gray = material('Flight controls',(.66,.71,.77))
    glass = material('Blue-black glazing',(.025,.07,.11),.3)
    dark = material('Intake and exhaust',(.025,.029,.033))
    rubber = material('Tyres',(.018,.02,.023))
    steel = material('Gear steel',(.42,.48,.54),.75)
    stripe = material('Archive navy trim',(.025,.08,.16))
    import sys
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    import concorde_production as production
    from types import SimpleNamespace
    api=SimpleNamespace(**globals(),white=white,gray=gray,steel=steel,rubber=rubber,
                        dark=dark,glass=glass,stripe=stripe)
    production.setup(api)
    production.airframe()
    production.tail_bumper()
    production.wings()
    production.intakes()
    import concorde_wells as wells
    wells.build(api,white,gray,steel,rubber,dark)
    for side in (-1,1):
        name='main_gear_'+str(side)
        y=side*3.86
        joint(name,(-6.4,y,3.85),(1,0,0),-side*math.pi/2,'gear','gear')
        RIG[name]['motion']=[(0,0),(.30,0),(.852,1),(1,1)]
        rod(name+' barrel',(-6.4,y,3.85),(-6.4,y,1.8),.16,steel,'gear',name)
        production.leg_detail(name,-6.4,y)
        # Brace remains in the longitudinal leg plane, rather than sweeping above the wing.
        rod(name+' brace',(-4.9,y,3.85),(-6.4,y,2.1),.08,steel,'gear',name)
        sliding_start=len(OBJECTS)
        rod(name+' sliding piston',(-6.4,y,2.6),(-6.4,y,.85),.115,steel,'gear',name)
        rod(name+' bogie',(-7.05,y,.63),(-5.75,y,.63),.13,steel,'gear',name)
        for x in (-7.05,-5.75):
            for yy in (y-.418,y+.418):
                wells.tyre(api,name,x,yy,.5969,.40005,name,rubber,steel)
            rod('Main wheel axle',(x,y-.471,.5969),(x,y+.471,.5969),.098,steel,'gear',name)
            for sg in (-1,1):
                rod('Carbon pack',(x,y+sg*.154,.5969),(x,y+sg*.209,.5969),.23,dark,'gear',name,28)
        rod('Retraction collar',(-6.4,y,1.27),(-6.4,y,1.36),.155,gray,'gear',name,24)
        for ob in OBJECTS[sliding_start:]:
            ob['slide']=(0,0,.20)
            ob['slideEnd']=.30
    joint('nose_gear',(11.79,0,4.25),(0,1,0),-math.pi/2,'gear','gear')
    RIG['nose_gear']['motion']=[(0,0),(.21,0),(.852,1),(1,1)]
    rod('Nose oleo',(11.79,0,4.25),(11.79,0,.60),.12,steel,'gear','nose_gear')
    rod('Nose brace',(12.13,0,3.85),(11.79,0,1.6),.07,steel,'gear','nose_gear')
    for y in (-.29,.29):
        wells.tyre(api,'Nose',11.79,y,.3937,.27305,'nose_gear',rubber,steel)
    rod('Nose axle',(11.79,-.295,.3937),(11.79,.295,.3937),.061,steel,'gear','nose_gear')
    for xx,yy in ((11.865,.082),(11.865,-.082)):
        rod('Fork',(xx,yy,.94),(11.79,yy,.3937),.059,steel,'gear','nose_gear')
    for z in (.99,1.57,1.66,2.14,2.98):
        rod('Chrome gland',(11.79,0,z),(11.79,0,z+.043),.148,gray,'gear','nose_gear',28)
    production.leg_detail('nose_gear',11.79,0)

def world(v):
    return (v[0]*SCALE,v[2]*SCALE,-v[1]*SCALE)


def encode(ob):
    ob.data.calc_loop_triangles()
    pos=[world(ob.matrix_world @ v.co) for v in ob.data.vertices]
    lo=[min(v[k] for v in pos) for k in range(3)]
    step=[max(1e-9,(max(v[k] for v in pos)-lo[k])/65535) for k in range(3)]
    q=array('H',[max(0,min(65535,round((v[k]-lo[k])/step[k]))) for v in pos for k in range(3)])
    # Quantisation can collapse a thin cap on a curved export. Test the
    # integer lattice exactly, leaving visible triangles and UV indices alone.
    def triangle(t):
        a,b,c=(i*3 for i in t.vertices)
        x,y,z=(q[b+i]-q[a+i] for i in range(3))
        u,v,w=(q[c+i]-q[a+i] for i in range(3))
        return x*v!=u*y or y*w!=v*z or z*u!=w*x
    idx=array('H',[i for t in ob.data.loop_triangles if triangle(t) for i in t.vertices])
    entry=dict(q=b64encode(q.tobytes()).decode(),qo=lo,qs=step,
                i=b64encode(idx.tobytes()).decode(),iw=2,c=list(ob.data.materials[0].diffuse_color),t=0)
    if ob.get('modelLabel') or ob.name.startswith(('Spinner spiral ', 'Powerplant ')):
        entry['name']=ob.name
    if 'detailPart' in ob:
        entry['detailPart']=ob['detailPart']
    if 'slide' in ob:
        entry.update(slide=world(ob['slide']),slideEnd=ob.get('slideEnd', 1.0))
        if ob.name.startswith(('Bogey trunnion','Brake feed','Carbon brake','Main wheel axle','Carbon pack','Deflector ','Water deflector')) or ' bogie' in ob.name:
            entry['truckHardware']=True
    return entry


def export():
    for ob in OBJECTS:ob["modelLabel"]=True
    bpy.context.view_layer.update()
    parts={p:[] for p in ('fuselage','cockpit','nose','wing','engine','vstab','gear')}
    surfaces=[]
    for ob in OBJECTS:
        if 'joint' not in ob:
            parts[ob['partId']].append(encode(ob))
    for name,r in RIG.items():
        entry = dict(id=name,part=r['part'],channel=r['channel'],pv=world(r['pivot']),
                     ax=world(Vector(r['axis'])/SCALE),angle=r['angle'],start=r.get('start',0),
                     e=[encode(ob) for ob in OBJECTS if ob.get('joint')==name])
        if 'motion' in r: entry['motion']=r['motion']
        if 'rpm' in r:
            entry['rpm'] = r['rpm']
        surfaces.append(entry)
    controls=[dict(id='intake',label=tr('進氣斜板','Intake ramps','インテークランプ'),min=0,max=1,step=.01),
              dict(id='nose',label=tr('遮風罩與機鼻','Visor and droop nose','バイザー・可動機首'),min=0,max=1,step=.01),
              dict(id='elevons',label=tr('升降副翼・俯仰','Elevons · pitch','エレボン・ピッチ'),min=-1,max=1,step=.01),
              dict(id='ailerons',label=tr('升降副翼・滾轉','Elevons · roll','エレボン・ロール'),min=-1,max=1,step=.01),
              dict(id='rudder',label=tr('雙段方向舵','Split rudder','上下ラダー'),min=-1,max=1,step=.01),
              dict(id='gear',label=tr('起落架收起示意','Gear retraction demo','脚格納デモ'),min=0,max=1,step=.01)]
    anchors={p:world(v) for p,v in dict(fuselage=(3,0,7.1),cockpit=(23,0,6.8),nose=(27,0,5.7),
              wing=(-10,-9,4.5),engine=(-10,-5,3.5),vstab=(-23,0,10),gear=(-6.4,-3.85,1)).items()}
    out=dict(meta=dict(format=2,model='concorde',source='SKY ARCHIVE / Blender — production Concorde / educational reconstruction',
                       units='normalized: length 12; source metres',revision=455, takeoffNose=.55, elevonMix=True, viewExtent=6.25, rigidBatches=True),texture=None,parts=parts,
             anchors=anchors,surfaces=surfaces,controls=controls)
    assert sum('rpm' not in s for s in surfaces)==31 and sum('rpm' in s for s in surfaces)==4
    assert all(s['part'] in parts and s['e'] for s in surfaces)
    assert all(abs(sum(a*a for a in s['ax'])-1)<1e-6 for s in surfaces)
    (ROOT/'models/concorde.json').write_text(json.dumps(out,separators=(',',':')),encoding='utf-8')
    # Each joint has its own editable action, hinge origin and keyframes.
    bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
    for r in RIG.values():
        steps = [(0,0),(r['start'],0),(1,1)] if r.get('start') else [(0,0),(1,1)]
        keyframe_joint(r,r.get('motion',steps))
    for ob in OBJECTS:
        if 'slide' in ob:
            ob.location=(0,0,0); ob.keyframe_insert('location',frame=1)
            ob.location=ob['slide']; ob.keyframe_insert('location',frame=1+60*ob['slideEnd'])
            ob.keyframe_insert('location',frame=61)
    # Background sessions can retain Bezier handles despite the preference.
    # Match piecewise-linear web timing before baking the return stroke.
    for action in bpy.data.actions:
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for curve in bag.fcurves:
                        for key in curve.keyframe_points:
                            key.interpolation='LINEAR'
                        curve.update()
    scene=bpy.context.scene
    scene.frame_end=61
    scene.frame_set(1)
    scene.unit_settings.system='METRIC'
    bpy.context.preferences.filepaths.save_version=0
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                area.spaces.active.region_3d.view_distance=80
                area.spaces.active.region_3d.view_location=(0,0,3)
                area.spaces.active.region_3d.view_rotation=Vector((1,-1,.6)).to_track_quat('Z','Y')
    dest=ROOT/'models/blender'
    dest.mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest/'concorde.blend'))
    print(f'Concorde: {len(OBJECTS)} meshes, {len(surfaces)} animated joints, v2 exported')


if __name__=='__main__':
    build()
    export()
