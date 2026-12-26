"""Round-trip test. Blender -b -P tools/check_light_glb.py"""

from pathlib import Path
import bpy, sys, json

sys.path.insert(0, str(Path(__file__).resolve().parent))
from light_specs import TYPES
from build_bizjets import JETS

models = Path(__file__).resolve().parents[1] / "models"
ids=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else list(TYPES)
if '--stage' in ids:
    ids.remove('--stage')
    assert ids==['an124']
    models=models.parent/'models_src/qa317/airlift/models'
for model in ids:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(models / f"glb/{model}.glb"))
    scene = bpy.context.scene
    surfaces = json.loads((models / f"{model}.json").read_text("utf8"))["surfaces"]
    assert all(r["id"] in scene.objects for r in surfaces), model

    def angles(frame):
        scene.frame_set(frame)
        return {r["id"]: scene.objects[r["id"]].matrix_local.to_quaternion().copy() for r in surfaces}

    neutral = angles(1)
    moving={s['id'] for s in surfaces if s.get("travel")}
    initial={k:scene.objects[k].matrix_local.translation.copy() for k in moving}
    # A slide-only group has a stationary pivot and translated child
    # meshes. Check the GLB tracks on those actual children.
    sliding={s['id']:[scene.objects[e['name']] for e in s['e'] if 'slide' in e]
             for s in surfaces if not s['angle'] and not s.get('rpm') and
             not s.get('travel') and any('slide' in e for e in s['e'])}
    positions={ob.name:ob.matrix_local.translation.copy() for obs in sliding.values() for ob in obs}
    shifted=set()
    travelled=set()
    # Sample by elapsed seconds too. Blender converts GLB seconds to the
    # import scene's FPS, which can differ from the authoring scene.
    rate=scene.render.fps/scene.render.fps_base
    phases=[round(s*rate) for s in (.11,.38,.88,.98,1.22,1.6,2.7,3.86,4.16)]
    if model in JETS:
        # Probe the actual authored detents; late steps such as folding
        # handrails may complete their whole cycle between sparse samples.
        from bizjet_parts import jet_clock
        phases.extend(sorted({round(rate*(t+1/60)) for ch in {s.get('channel') for s in surfaces}
                              if ch for t,_ in jet_clock(ch)}))
    if model in ('da50','m700','tbm910','tbm960','denali','pc12pro'):
        phases.extend(round(t*rate) for t in (.74,.83,.91,2.94,3.28,3.52))
    if model=='kodiak100':
        # Reverse follows the pitch demo and ends before the stairs deploy.
        phases.extend(round(t*rate) for t in (2.86,3.52))
    if model in ('ask21b','as33me','arcus','ventus3'):phases.extend(round(t*rate) for t in (3.34,3.52,3.7))
    # The second stage of the S-92 ramp opens between 4.88 s and 5.69 s.
    if model=='s92':phases.extend(round(t*rate) for t in (4.8,5.28,5.65))
    if model in ('an71','an72','an74'):
        from check_an72 import imported_timing
        imported_timing(scene,surfaces,model)
        # Gate cylinders peak only five frames into the retract cycle.
        phases.extend(round((t+1)*rate/60) for t in (5,55))
    if model in ('an124','an178'):
        phases.extend(round(t*rate) for t in (5.42,5.9,6.12,6.61,7.05,8.5))
    for frame in [22,54,75,194,211]+phases:
        scene.frame_set(frame)
        for obs in sliding.values():
            for ob in obs:
                if (positions[ob.name]-ob.matrix_local.translation).length>.001:
                    shifted.add(ob.name)
        for k in moving:
            if (initial[k]-scene.objects[k].matrix_local.translation).length>.001:
                travelled.add(k)
    assert shifted==set(positions),(model,set(positions)-shifted)
    stationary=set()
    if model=='an124':
        # The centre axles are the pitch reference. Check their zero stroke
        # explicitly, as well as the other eight active main oleos.
        stationary={'oleo_L2','oleo_R2'}
        assert {s['id'] for s in surfaces if 'travel' in s and not any(s['travel'])}==stationary
    assert travelled==moving-stationary,(model,travelled^(moving-stationary))
    keys = [angles(frame) for frame in [3, 9, 19, 31, 57, 76, 112, 142, 169, 181, 193, 211, 230, 265]+phases]
    for name, q in neutral.items():
        if name in moving or name in sliding: continue
        # The last A5 socket lift is only 1.24 degrees. Check the full
        # amplitude rather than applying a larger generic motion threshold.
        if model=='icona5' and name in ('lift_L','lift_R'):
            from math import degrees
            assert abs(degrees(q.rotation_difference(angles(round(3.1*rate))[name]).angle)-1.24)<.025
        else:
            assert min(abs(q.dot(row[name])) for row in keys) < 0.9999, (model, name)
    for r in surfaces:
        if r.get("parent"):
            assert scene.objects[r["id"]].parent.name == r["parent"]
    if model=='an124':
        from check_an124_motion import imported_timing
        imported_timing(scene,json.loads((models/'an124.json').read_bytes()))
    if model in ('p2012','p2012stol'):
        from check_traveller import imported_timing
        imported_timing(scene,json.loads((models/(model+'.json')).read_bytes()))
    if model in ('h125','h130','h135','h140','h145','h160','h175','h215','h225','bell505','bell407','bell429','bell412','bell525','aw109','aw119','aw169','aw189','aw09','r22','r44','r44cadet','r66','md500e','md530f','s92'):
        from check_h125 import imported_timing
        imported_timing(scene,json.loads((models/(model+'.json')).read_bytes()))
    if model in ('ask21b','as33me','arcus','ventus3'):
        from check_glider import imported_timing
        imported_timing(scene,json.loads((models/(model+'.json')).read_bytes()))
    if model in JETS:
        from check_bizjets import imported_timing
        imported_timing(scene,json.loads((models/(model+'.json')).read_bytes()))
    if model in ('explorer','sling2','kodiak100','da50','m700','tbm910','tbm960','denali','pc12pro'):
        from check_tourers import imported_timing
        imported_timing(scene,json.loads((models/(model+'.json')).read_bytes()))
    if model in ('c929','c939'):
        from check_comac_studies import imported_timing
        imported_timing(scene,json.loads((models/(model+'.json')).read_bytes()))
    if model=='extrang':
        from check_extrang import imported_timing
        imported_timing(scene,json.loads((models/(model+'.json')).read_bytes()))
    if model in ('xcub','carboncub'):
        from check_cubpair import imported_timing
        imported_timing(scene,json.loads((models/(model+'.json')).read_bytes()))
    if model=='c408':
        from check_courier import imported_timing
        imported_timing(scene,json.loads((models/'c408.json').read_bytes()))
    if model=='dhc6-400':
        from check_otter import imported_timing
        imported_timing(scene,json.loads((models/'dhc6-400.json').read_bytes()))
    if model=='an38':
        from check_an38 import imported_timing
        imported_timing(scene,json.loads((models/'an38.json').read_bytes()))
    if model=='an28':
        from check_an28 import imported_timing
        imported_timing(scene,json.loads((models/'an28.json').read_bytes()))
    if model=='an14':
        from check_an14 import imported_timing
        imported_timing(scene,json.loads((models/'an14.json').read_bytes()))
    if model=='an2':
        from check_an2 import imported_timing
        imported_timing(scene,json.loads((models/'an2.json').read_bytes()))
    if model=='an178':
        from check_an178 import imported_timing
        imported_timing(scene,json.loads((models/'an178.json').read_bytes()))
    if model in ('an148','an158'):
        from check_an148 import imported_timing
        imported_timing(scene,surfaces,model=model)
    if model=='an140':
        from check_an140 import imported_timing
        imported_timing(scene,surfaces)
    if model in ('an71','an72','an74','an140','an148','an158','an178','an124','l410ng','visionjet','acj220','cs100','cs300','a318','a332','a333','beluga','b753','b748','dc9','md80','b717','b707','b727','dc10','md11','q400','bae146','a319','a320','baron','kingair260','kingair360','kingair360er','seminole','da42','da62','p2006t','icona5','an8','an10','an12','an70','an22','an24','an26','an30','an32','an132'):
        steering=next(r['id'] for r in surfaces if r['channel']=='steer')
        for f in range(1,int(2.26*rate)+1):
            scene.frame_set(f)
            q=scene.objects[steering].matrix_local.to_quaternion()
            assert abs(q.dot(neutral[steering]))>.999999,(model,steering,f,'fork turning in well')
        assert abs(angles(round(2.63*rate))[steering].dot(neutral[steering]))<.999,model
    if model in ('an70','an22','an24','an26','an30','an32','an132'):
        # Reconstruct the same elbow on each of the two imported arms.
        # The centred barrel is attached to the upper arm. Express its
        # centre in the local basis of each arm at downlock, then compare
        # their predictions at half-frames, including the return cycle.
        from mathutils import Vector
        scene.frame_set(1)
        knees=[]
        shafts=('N','L0','L1','L2','R0','R1','R2') if model in ('an22','an70') else 'LR'
        for side in shafts:
            a,b=[scene.objects['brace_'+side+str(n)] for n in (0,1)]
            pin=next(m for m in a.children if m.name.split('.')[0]=='Knee')
            pt=pin.matrix_world @ (sum((v.co for v in pin.data.vertices),Vector())/len(pin.data.vertices))
            knees.append((a,b,a.matrix_world.inverted()@pt,b.matrix_world.inverted()@pt))
        peak=0.
        for frame in range(272):
            f=(frame/120+1/60)*rate
            scene.frame_set(int(f),subframe=f-int(f))
            for a,b,x,y in knees:
                peak=max(peak,(a.matrix_world@x-b.matrix_world@y).length)
        print('GLB knee',model,round(peak*1000,3),'mm')
        assert peak<.003,(model,peak)
        def axle24(k,t):
            f=(t+1/60)*rate
            scene.frame_set(int(f),subframe=f-int(f))
            return scene.objects['wheel_'+k].matrix_world.translation.copy()
        for k in (shafts if model in ('an22','an70') else 'LRN'):
            a,b,c,d=[axle24(k,t) for t in (0,.5,1.1,2.28)]
            if model=='an70':
                assert a.x-c.x>.677 and c.z-a.z>1.18 and abs(c.y-a.y)<.001
                assert (b-(a+c)*.5).length>.21 and (a-d).length<.002
            else:
                sense=-1 if model=='an22' and k!='N' else 1
                assert (c.x-a.x)*sense>1.13 and c.z>a.z+1.13 and abs(c.y-a.y)<.001
                assert (b-(a+c)*.5).length>.30 and (a-d).length<.002
        if model in ('an26','an32','an132'):
            # Both cargo modes must survive export. Inspect the deck itself,
            # because a rotation around an unmoving pivot is not a slide.
            ob=scene.objects['Ramp board']
            def deck24(t):
                f=(t+1/60)*rate
                scene.frame_set(int(f),subframe=f-int(f))
                pts=[ob.matrix_world @ v.co for v in ob.data.vertices]
                return min(v.z for v in pts),max(v.z for v in pts),min(v.x for v in pts)
            down=deck24(2.95)
            shifted=deck24(4.28)
            assert abs(down[0])<.002 and shifted[1]<.6 and shifted[2]>down[2]+3, (down,shifted)
    if model in ('an10','an12'):
        # The four-engined transports retract their mains crosswise, not
        # along the fuselage as on the earlier twin. Check after GLB import.
        def centers(t):
            f=(t+1/60)*rate
            scene.frame_set(int(f),subframe=f-int(f))
            return {k:scene.objects['wheel_'+k].matrix_world.translation.copy()
                    for k in ('N','L0','L1','R0','R1')}
        down,mid,up,back=[centers(t) for t in (0,.5,1.1,2.28)]
        for k in down:
            assert abs(down[k].z-(.45 if k=='N' else .525))<.002,(k,down[k])
            assert (back[k]-down[k]).length<.002
            assert (mid[k]-(up[k]+down[k])*.5).length>.30
            if k=='N':
                assert down[k].x-up[k].x>1.39 and up[k].z>1.84
            else:
                assert abs(up[k].x-down[k].x)<.002
                assert abs(abs(up[k].y)-1.103)<.003 and abs(up[k].z-1.752)<.003,(k,up[k])
        for frame in range(137):
            p=centers(frame/60)
            for tag in 'LR':
                d=p[tag+'0']-p[tag+'1']
                assert abs(d.x-1.188)<.002 and abs(d.z)<.002,(frame,tag,d)
        for sec,active in ((.85,'L'),(1.63,'R'),(2.3,'')):
            centers(sec)
            for tag in 'LR':
                rise=scene.objects['interceptor_'+tag].matrix_local.translation.z
                assert abs(rise-(.124 if active==tag else 0))<.001,(model,tag,rise)
    if model=='an8':
        # Check world positions after re-import, including both nested bogies.
        def an8_axles(t):
            f=(t+1/60)*rate
            scene.frame_set(int(f),subframe=f-int(f))
            return {k:scene.objects['wheel_'+k].matrix_world.translation.copy()
                    for k in ('N','L0','L1','R0','R1')}
        down,mid,up,back=[an8_axles(t) for t in (0,.5,1.1,2.28)]
        for k in down:
            assert abs(down[k].z-(.45 if k=='N' else .475))<.002,(k,down[k])
            assert abs(up[k].z-(1.9 if k=='N' else 1.778))<.004,(k,up[k])
            assert (back[k]-down[k]).length<.002
            assert down[k].x-up[k].x>1.27 and (mid[k]-(up[k]+down[k])*.5).length>.32
        for frame in range(137):
            p=an8_axles(frame/60)
            for tag in 'LR':
                separation=p[tag+'0']-p[tag+'1']
                assert abs(separation.x-1.122)<.002 and abs(separation.z)<.002,(frame,tag,separation)
    if model in ('da42','da62'):
        from math import degrees
        # glTF import begins at time 0. Frame 1 may already be moving.
        initial_pose=angles(0)
        six=model=='da62'
        for sec,idx in ((.85,0),(1.63,1)):
            pose=angles(round(sec*rate))
            for k,stops in {'aileron_L':(25,15),'aileron_R':(15,25),
                            'elevator_L':(18,15) if six else (15.5,13),
                            'elevator_R':(18,15) if six else (15.5,13),
                            'rudder':(30,30) if six else (29,27)}.items():
                delta=degrees(initial_pose[k].rotation_difference(pose[k]).angle)
                assert abs(delta-stops[idx])<.1,(model,k,sec,delta,stops[idx])
        for tag in 'LRN':
            def centre(t):
                scene.frame_set(round(t*rate))
                return scene.objects['wheel_'+tag].matrix_world.translation.copy()
            a,b,c,d=[centre(t) for t in (0,.5,1.13,2.36)]
            assert (a-c).length>.77 and (b-(a+c)*.5).length>.142 and (a-d).length<.002,(model,tag,a,b,c,d)
        for door,stop in ([('front_L',83),('front_R',83)] if six else [('canopy',63)])+[('rear',78),('locker_L',83),('locker_R',83)]:
            assert abs(degrees(neutral[door].rotation_difference(angles(round(4.1*rate))[door]).angle)-stop)<.12,door
    if model=='icona5':
        from math import degrees
        initial_pose=angles(0)
        for sec,i in ((.85,0),(1.63,1)):
            sample=angles(round(sec*rate))
            for k,limit in {'aileron_L':(25,15),'aileron_R':(15,25),
                            'elevator':(19,21),'rudder':(14,11)}.items():
                assert abs(degrees(initial_pose[k].rotation_difference(sample[k]).angle)-limit[i])<.1,(model,k)
        for tag in 'LR':
            k='twist_'+tag
            for sec,limit in ((3.1,90),(3.9,90),(5,0)):
                assert abs(degrees(initial_pose[k].rotation_difference(angles(round(sec*rate))[k]).angle)-limit)<.1
            def tip(sec):
                # The exported clock starts at Blender frame 1 (1/60 s).
                frame=(sec+1/60)*rate
                scene.frame_set(int(frame),subframe=frame-int(frame))
                ob=next(o for o in scene.objects[k].children if o.name.startswith('Navigation light'))
                return ob.matrix_world @ ob.data.vertices[0].co
            base,out,folded,last=[tip(x) for x in (0,2.75,3.7,5)]
            assert .48<(out-base).length<.71 and (folded-base).length>5 and (last-base).length<.001,(base,out,folded,last)
        for tag in 'LRN':
            def wheel(sec):
                scene.frame_set(round(sec*rate))
                return scene.objects['wheel_'+tag].matrix_world.translation.copy()
            a,b,c,d=[wheel(t) for t in (0,.41,1.12,2.31)]
            assert (a-c).length>.45 and (b-(a+c)*.5).length>.06 and (a-d).length<.002
    if model=='p2006t':
        # No sampling of moving blades in the volume occupied by a door.
        initial_pose=angles(0)
        for f in range(round(3.16*rate),round(5*rate)+1):
            sample=angles(f)
            for key in ('prop_L','prop_R'):
                assert abs(sample[key].dot(initial_pose[key]))>.99999,(model,key,f)
        from math import degrees
        for sec,idx in ((.85,0),(1.63,1)):
            sample=angles(round(sec*rate))
            for k,limit in {'aileron_L':(20,17),'aileron_R':(17,20),
                            'stabilator_L':(15,4),'stabilator_R':(15,4),'rudder':(26,26)}.items():
                value=degrees(initial_pose[k].rotation_difference(sample[k]).angle)
                assert abs(value-limit[idx])<.1,(model,k,sec,value)
        for tag in 'LRN':
            def centre(t):
                scene.frame_set(round(t*rate))
                return scene.objects['wheel_'+tag].matrix_world.translation.copy()
            a,b,c,d=[centre(t) for t in (0,.5,1.13,2.36)]
            assert (a-c).length>.56 and (b-(a+c)*.5).length>.106 and (a-d).length<.002,(model,tag,a,b,c,d)
        for tag in 'LR':
            scene.frame_set(0)
            a,b=[scene.objects[k+tag] for k in ('barrel_','piston_')]
            direction=(b.matrix_world.translation-a.matrix_world.translation).normalized()
            va,vb=[o.matrix_world.to_quaternion().inverted()@direction for o in (a,b)]
            for f in range(round(2.26*rate)+1):
                scene.frame_set(f)
                stroke=b.matrix_world.translation-a.matrix_world.translation
                assert .39 < stroke.length < .74
                for ob,axis in [(a,va),(b,vb)]:
                    error=stroke.cross(ob.matrix_world.to_quaternion()@axis).length
                    assert error<.002,(model,tag,'ram alignment',f,error)
    if model=="belugaxl":
        # Verify the actual wheel centres in the re-imported GLB, not
        # just whether rotation channels exist on the exported hinges.
        wheels=[scene.objects[r['id']] for r in surfaces if r['channel']=='wheels']
        assert len(wheels)==5
        def axle_centres(seconds):
            # GLB timestamps start at frame 1/60 s, not zero. At 24 fps
            # the nearest whole frame misses downlock on a tilting bogie.
            f=(seconds+1/60)*rate
            scene.frame_set(int(f),subframe=f-int(f))
            return [ob.matrix_world.translation.copy() for ob in wheels]
        down,mid,up,returned=[axle_centres(t) for t in (0,.72,1.60,3.2)]
        for a,b,c,d in zip(down,mid,up,returned):
            assert (a-c).length>3.5 and (b-(a+c)*.5).length>.6 and (a-d).length<.01, (model, a,b,c,d,rate)
        # Background imports defer texture decoding. Inspect embedded bytes
        # and the shader connection rather than the renderer's cache flag.
        images=[node.image for mat in bpy.data.materials if mat.node_tree
                for node in mat.node_tree.nodes if node.type=='TEX_IMAGE' and node.image
                and node.outputs['Color'].is_linked]
        assert any(tuple(im.size)==(4096,2560) and im.packed_file and im.packed_file.size>0
                   for im in images),[(im.name,tuple(im.size),bool(im.packed_file)) for im in images]
    if model in ("citationlong", "citationlat"):
        hinge = scene.objects["cargo_aftL"]
        leaf = next(o for o in hinge.children if o.name.startswith("Hatch "))

        def hatch(frame):
            scene.frame_set(frame)
            return leaf.matrix_world.copy()

        closed = hatch(1)
        for frame in (223, 301):
            pose = hatch(frame)
            assert (pose.translation - closed.translation).length < 0.001
            assert abs(pose.to_quaternion().dot(closed.to_quaternion())) > 0.99999
        if model == "citationlong":
            for frame in (230, 295):
                pushed = hatch(frame)
                assert abs(pushed.to_quaternion().dot(closed.to_quaternion())) > 0.99999
                assert abs((pushed.translation - closed.translation).y + 0.235) < 0.001
        angle = hatch(265).to_quaternion().rotation_difference(closed.to_quaternion()).angle
        expected = next(s["angle"] for s in surfaces if s["id"] == "cargo_aftL")
        assert abs(angle - expected) < 0.001, (model, angle, expected)
    print("PASS", model, len(surfaces), "animated nodes", flush=True)
