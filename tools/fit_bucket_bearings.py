"""Blender -b -t 3 -P tools/fit_bucket_bearings.py -- [--apply] [IDs...]
Fit the missing stationary bearing ends to the existing moving nozzle meshes.
Check contact through 101 poses before staging the three formats together.
"""
from pathlib import Path
import sys, json, math, struct
import bpy
from mathutils import Matrix, Vector
from base64 import b64encode

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from check_engine_access import geometry, tree, np
from export_blender_glb import export

MODELS = "concorde f2000lxs f900lx f6x f8x f10x".split()
M = ROOT / "models"
WORK = ROOT / "models_src/civil556/bearings"
TAG = "Reverse bearing "
ALLOY = [.31,.36,.42]
RIM = [.56,.60,.65]
BLACK = [.056,.064,.074]


def part(es, name, rings, color):
    n = len(rings[0])
    pos = np.vstack(rings)
    faces = []
    for i in range(0, len(pos)-n, n):
        for j in range(n):
            a, b = i+j, i+(j+1)%n
            faces.extend([[a,b,b+n], [a,b+n,a+n]])
    end = len(pos)-n
    for j in range(1,n-1):
        faces.extend([[0,j+1,j],[end,end+j,end+j+1]])
    lo = pos.min(0)
    scale = np.ptp(pos,axis=0)/65535
    assert min(scale)>0
    def enc(data):
        return b64encode(np.array(data,dtype='<u2').tobytes()).decode()
    es.append(dict(name=TAG+name, c=color+[1], t=False, iw=2,
                   q=enc(np.rint((pos-lo)/scale)), qo=lo.tolist(),
                   qs=scale.tolist(), i=enc(faces)))


def circle(axis):
    u = np.cross(axis, [1,0,0] if abs(axis[0]) < .92 else [0,1,0])
    u /= np.linalg.norm(u)
    t = np.arange(32) * math.tau / 32
    return np.outer(np.cos(t),u) + np.outer(np.sin(t),np.cross(axis,u))


def turn(s, vertices, f):
    origin = np.array(s['pv'])
    mat = Matrix.Rotation(s['angle']*f, 3, Vector(s['ax']))
    return (vertices-origin)@np.asarray(mat).T + origin


def fit(key, fixed, doors):
    hardware = []
    root = [e for e in fixed if e['name'].startswith('Jet pipe' if key=='concorde' else 'Beam')]
    base = tree(*geometry(root))
    pins = [geometry([e])[0] for e in fixed if e['name'].startswith('Target pin')]
    for door in doors:
        origin = np.array(door['pv'])
        axis = np.array(door['ax'],float)
        axis /= np.linalg.norm(axis)
        assert abs(axis[2])==1 and 'travel' not in door and not door.get('parent')
        v,f = geometry(door['e'])
        width = np.ptp(v,axis=0).max()
        skin = tree(v,f)
        for sign in (-1,1):
            direction = axis*sign
            def point(t):
                return origin + width*direction*t
            def turned(name, profile, col):
                disc=circle(direction)
                rings=[point(t)+rad*width*disc for t,rad in profile]
                part(hardware,name,rings,col)
            first=len(hardware)
            if key == 'concorde':
                # The two half-buckets share one axis. Keep cheeks outside
                # the sweep of both shells, with the root at the jet pipe.
                if door['angle']<0:
                    continue
                x = np.array([1.,0,0])
                ring = circle(-x)
                profile = [(.17,.46,.024),(.125,.476,.032),(.078,.517,.031),
                           (.052,.535,.027),(.004,.534,.026),(-.014,.534,.021)]
                part(hardware,'Olympus cheek',
                     [point(z)+width*(a*x+r*ring) for a,z,r in profile],ALLOY)
                turned('Olympus pin',[(.5007,.019),(.505,.028),(.554,.028),(.56,.022)],BLACK)
                turned('Olympus cap',[(.559,.021),(.564,.018),(.565,.014)],RIM)
            else:
                # Locate the individual Falcon pin and its nearest fixed beam.
                # The 900 and 8X only have buckets on the centre engine.
                pin = min(pins,key=lambda p:np.linalg.norm(p.mean(0)-point(.32)))
                start = ((pin-origin)@direction).max()/width
                hub = pin.mean(0)
                assert np.linalg.norm(np.cross(hub-origin,direction)) < width*.00001
                anchor = np.array(base.find_nearest(hub)[0])
                vec = hub-anchor
                dist = np.linalg.norm(vec)
                if dist>width*.004:
                    ring=circle(vec/dist)*width
                    part(hardware,'Falcon seat',[anchor-.006*width*vec/dist+.012*ring,
                         hub+.009*ring],ALLOY)
                # Find the first contact of a coaxial pin with the INNER wall.
                # Radius and axial stop are evaluated on each actual shell.
                rays = circle(direction)
                hits = (skin.ray_cast(point(start)+ray*rad*width,direction)
                        for rad in (.004,.008,.012) for ray in rays)
                distance = min(hit[3]/width for hit in hits if hit[0] is not None)
                stop = start+distance-.0014
                assert .004 < stop-start < .1
                turned('Falcon collar',[(start-.005,.014),(start+.002,.014),
                       (start+.003,.012),(stop,.012)],RIM)
            assert base.overlap(tree(*geometry(hardware[first:first+1]))), (key,door['id'],sign,'beam root')
    return hardware


def check(key,doors,hardware):
    support=tree(*geometry(hardware))
    gaps=[]
    for door in doors:
        v,f=geometry(door['e'])
        width=np.ptp(v,axis=0).max()
        # Compare moving triangles with the fixed assembly on BOTH sides.
        axis=np.array(door['ax'])
        origin=np.array(door['pv'])
        skin=tree(v,f)
        for sign in (-1,1):
            bearing=[e for e in hardware if e['name'].endswith(('collar','pin'))
                     and np.linalg.norm(geometry([e])[0].mean(0)-origin-axis*sign*width*.42)<width*.16]
            assert len(bearing)==1,(key,door['id'],sign,len(bearing))
            p,_=geometry(bearing)
            gaps.append(min(skin.find_nearest(x)[3] for x in p)/width)
        for t in range(101):
            assert not support.overlap(tree(turn(door,v,t/100),f)),(key,door['id'],t,'overlap')
    print(key,len(doors),len(hardware),'bearing clearance / width',min(gaps),max(gaps),flush=True)
    assert max(gaps)<.003 and min(gaps)>0


def stage(key,m,hardware,doors):
    source=M/'blender'/(key+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
    scene=bpy.context.scene
    scene.frame_set(1)
    for ob in list(scene.objects):
        if ob.name.startswith(TAG):
            bpy.data.objects.remove(ob,do_unlink=True)
    scale=(62.1 if key=='concorde' else m['meta']['overall'])/12
    def xyz(p):
        return Vector((p[0],-p[2],p[1]))*scale
    for door in doors:
        assert (scene.objects[door['id']].matrix_world.translation-xyz(door['pv'])).length<.0001
    for e in hardware:
        v,f=geometry([e])
        mesh=bpy.data.meshes.new(e['name'])
        mesh.from_pydata([xyz(p)for p in v],[],f.tolist())
        mesh.update()
        mesh.polygons.foreach_set('use_smooth',[True]*len(mesh.polygons))
        mesh.set_sharp_from_angle(angle=.82)
        mat=bpy.data.materials.get(e['name'])
        if not mat:
            mat=bpy.data.materials.new(e['name'])
            mat.diffuse_color=e['c']
            mat.use_nodes=True
            shader=mat.node_tree.nodes.get("Principled BSDF")
            shader.inputs['Base Color'].default_value=e['c']
            shader.inputs['Metallic'].default_value=.55
        mesh.materials.append(mat)
        ob=bpy.data.objects.new(e['name'],mesh)
        ob['partId']='engine'
        scene.collection.objects.link(ob)
    bpy.context.preferences.filepaths.save_version=0
    staged=WORK/'blender'/source.name
    staged.parent.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(staged),compress=True,relative_remap=False)
    export()
    blob=(WORK/'glb'/(key+'.glb')).read_bytes()
    doc=json.loads(blob[20:20+struct.unpack_from('<I',blob,12)[0]])
    assert sum(node['name'].startswith(TAG)for node in doc['nodes'])==len(hardware)
    animated={doc['nodes'][ch['target']['node']]['name']for a in doc['animations']for ch in a['channels']}
    assert all(d['id'] in animated for d in doors)
    (WORK/(key+'.json')).write_text(json.dumps(m,ensure_ascii=False,separators=(',',':')),encoding='utf8')


def run(key,apply):
    assert key in MODELS
    m=json.loads((M/(key+'.json')).read_bytes())
    g=m['parts']['engine']
    g[:]=[e for e in g if not e['name'].startswith(TAG)]
    doors=[j for j in m['surfaces']if j.get('channel')=='reverse']
    hardware=fit(key,g,doors)
    check(key,doors,hardware)
    if apply:
        g.extend(hardware)
        stage(key,m,hardware,doors)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    keys=[k for k in args if k!='--apply'] or MODELS
    for k in keys:
        run(k,'--apply' in args)
    if '--apply' in args:
        for k in keys:
            for p in (Path(k+'.json'),Path('blender')/(k+'.blend'),Path('glb')/(k+'.glb')):
                (WORK/p).replace(M/p)
