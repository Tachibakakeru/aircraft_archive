"""A350-900 articulated flight deck. X starboard, Y forward, Z up, in metres.

Run from the repository: blender -b -P tools/build_a359_cockpit_blender.py
Uses the system Python with Pillow for the packed, original panel graphics.
"""
import math
from pathlib import Path
import subprocess
import sys
import tempfile

import bpy
import bmesh
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
scene = bpy.context.scene
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
scene.unit_settings.system = "METRIC"
bpy.context.preferences.filepaths.save_version = 0
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"


def material(name, rgb, metal=0, rough=.52):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*rgb, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*rgb, 1)
    shader.inputs["Metallic"].default_value = metal
    shader.inputs["Roughness"].default_value = rough
    return mat


lining = material("Warm grey window liner", (.36,.41,.43))
blue = material("Airbus blue-grey panels", (.095,.145,.205))
edge = material("Charcoal glare shield", (.022,.03,.037))
rubber = material("Black rubber", (.011,.015,.019))
metal = material("Satin alloy", (.38,.43,.46), .63)
light = material("Ivory markings", (.74,.80,.82))
red = material("Red switch", (.54,.038,.025))
shell = material("Moulded seat shell", (.24,.32,.39), rough=.38)
gasket = material("Window gasket and instrument seals", (.024,.028,.034))
strap = material("Woven graphite harness",(.037,.040,.044),rough=.94)
glass = material("Tinted windshield", (.32,.65,.75), rough=.12)
glass.node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value = .095
glass.surface_render_method = "BLENDED"

with tempfile.TemporaryDirectory() as temp:
    subprocess.run(["python", str(ROOT/"tools/a359_display_faces.py"), temp], check=True)
    faces = {}
    for path in sorted(Path(temp).glob("*.png")):
        mat = material(path.stem, (.2,.2,.2))
        tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(path))
        tex.image.pack()
        shader = mat.node_tree.nodes.get("Principled BSDF")
        mat.node_tree.links.new(tex.outputs["Color"], shader.inputs["Base Color"])
        if path.stem in ("chart","performance","flight","flight_right","system","flightplan","standby"):
            mat.node_tree.links.new(tex.outputs["Color"], shader.inputs["Emission Color"])
            shader.inputs["Emission Strength"].default_value = .73
            shader.inputs["Specular IOR Level"].default_value = .12
            shader.inputs["Roughness"].default_value = .32
        if path.stem == "seatcloth":
            shader.inputs["Roughness"].default_value = .92
        faces[path.stem] = mat
seat = faces["seatcloth"]


def obj(name, mesh=None, parent=None):
    item = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(item)
    item.parent = parent
    return item


def group(name, xyz, tilt=0, parent=None):
    item = obj(name, parent=parent)
    item.location = xyz
    item.rotation_euler.x = math.radians(tilt)
    item.empty_display_size = .035
    return item


def control_axis(item, name, axis, first, last):
    """A separate, one-second GLB clip for each bounded demonstration axis."""
    limit = item.constraints.new("LIMIT_ROTATION")
    limit.owner_space = "LOCAL"
    limit.use_transform_limit = True
    for index, letter in enumerate("xyz"):
        setattr(limit, "use_limit_"+letter, True)
        setattr(limit, "min_"+letter, math.radians(min(first,last)) if index==axis else 0)
        setattr(limit, "max_"+letter, math.radians(max(first,last)) if index==axis else 0)
    for frame, angle in ((0,first),(24,last),(25,last)):
        item.rotation_euler[axis] = math.radians(angle)
        item.keyframe_insert(data_path="rotation_euler", frame=frame)
    item.animation_data.action.name = name


box_meshes = {}


def box(name, xyz, size, mat, radius=.012, parent=None):
    key = (size,mat.name,radius)
    if key not in box_meshes:
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts:
            for axis in range(3):
                v.co[axis] *= size[axis]
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(radius,min(size)*.45),
                        segments=3, affect="EDGES", profile=.5)
        mesh = bpy.data.meshes.new(name)
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        for poly in mesh.polygons:
            poly.use_smooth = max(abs(n) for n in poly.normal)<.998
        if mat == seat:
            uv = mesh.uv_layers.new()
            for poly in mesh.polygons:
                major = max(range(3),key=lambda axis: abs(poly.normal[axis]))
                u,v = [(1,2),(0,2),(0,1)][major]
                for loop in poly.loop_indices:
                    pt = mesh.vertices[mesh.loops[loop].vertex_index].co
                    uv.data[loop].uv = (pt[u]*9,pt[v]*9)
        mesh.materials.append(mat)
        box_meshes[key] = mesh
    item = obj(name,box_meshes[key],parent)
    item.location = xyz
    return item


def quad(name, points, mat, parent=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(points, [], [(0,1,2,3)])
    mesh.materials.append(mat)
    uv = mesh.uv_layers.new()
    for loop, xy in zip(uv.data, [(0,0),(1,0),(1,1),(0,1)]):
        loop.uv = xy
    return obj(name, mesh, parent)


def plate(name, width, height, mat, parent, z=.017):
    x,y = width/2,height/2
    return quad(name,[(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],mat,parent)


def beam(name, start, end, width, depth, mat, parent=None):
    a,b = Vector(start),Vector(end)
    item = box(name,(a+b)/2,(width,depth,(b-a).length),mat,width*.23,parent)
    item.rotation_euler = (b-a).to_track_quat("Z","Y").to_euler()
    return item


def lettering(name, xyz, size, parent, mat=light):
    curve = bpy.data.curves.new(name,"FONT")
    curve.body = name
    curve.size = size
    curve.align_x = "CENTER"
    curve.materials.append(mat)
    item = obj(name,curve,parent)
    item.location = xyz
    return item


def loft(name, rings, mat, parent=None, smooth=False):
    """Closed mesh through matching profile rings, with outward winding."""
    count = len(rings[0])
    last = (len(rings)-1)*count
    polys = [list(range(count)), list(range(last,last+count))]
    for row in range(len(rings)-1):
        for j in range(count):
            a = row*count+j
            b = row*count+(j+1)%count
            polys.append((a,b,b+count,a+count))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([p for ring in rings for p in ring],[],polys)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat)
    for poly in mesh.polygons:
        poly.use_smooth = smooth and len(poly.vertices)==4
    return obj(name,mesh,parent)


def grip(name, xyz, rings, mat, parent, axis="Z"):
    # Each ring gives height, centre offset and elliptical grip radii.
    sections = []
    for height,offset,rx,ry in rings:
        ring = []
        for i in range(24):
            t = math.tau*i/24
            u,v = rx*math.cos(t),offset+ry*math.sin(t)
            ring.append((height,v,u) if axis=="X" else (u,v,height))
        sections.append(ring)
    item = loft(name,sections,mat,parent,True)
    item.location = xyz
    return item


dial_meshes = {}


def knob(name, xyz, radius, height, parent, mat=metal, fluted=True):
    """Turned selector with a collar, scalloped grip and crowned face."""
    key = (radius,height,mat.name,fluted)
    if key in dial_meshes:
        item = obj(name,dial_meshes[key],parent)
    else:
        rings = []
        for level,scale in [(0,.78),(.12,1.04),(.30,.94),(.82,1),(.97,.88),(1,.73)]:
            ring = []
            for i in range(40):
                t = math.tau*i/40
                r = radius*scale*(.88 if fluted and i%2 and .30<=level<=.82 else 1)
                ring.append((r*math.cos(t),r*math.sin(t),height*level))
            rings.append(ring)
        item = loft(name,rings,mat,parent)
        dial_meshes[key] = item.data
    item.location = xyz
    return item


box("Deck floor",(0,.03,-.055),(3.18,2.73,.11),edge,.055)
box("Footwell forward bulkhead",(0,1.33,.37),(2.93,.16,.76),edge,.045)
box("Instrument panel body",(0,1.19,.82),(2.96,.44,.49),blue,.095)
# Airbus' central raised eyebrow steps down to a slender brow over each OIS.
stations = [(-1.54,1.11,.81),(-1.39,1.145,.80),(-.72,1.15,.80),
            (-.65,1.16,.79),(-.57,1.235,.78),(-.50,1.25,.78),
            (.50,1.25,.78),(.57,1.235,.78),(.65,1.16,.79),(.72,1.15,.80),
            (1.39,1.145,.80),(1.54,1.11,.81)]
loft("Sculpted continuous glare shield",[
    [(x,y,z-.028),(x,y+.014,z),(x,y+.06,z+.008),(x,1.48,z-.04),
     (x,1.44,1.074),(x,y+.056,1.062),(x,y+.05,z-.027)] for x,z,y in stations],edge)
box("Centre pedestal body",(0,-.02,.31),(.67,1.86,.61),blue,.072)

# Two front, two intermediate and two aft panes follow the curved cockpit sill.
sill = [(0,1.59,1.17),(1.16,1.39,1.17),(1.54,.62,1.10),(1.62,-.68,1.07)]
roof = [(0,1.16,1.92),(.96,1.02,1.98),(1.36,.40,2.02),(1.44,-.68,2.02)]
for side, station in [(-1,"Captain"),(1,"First officer")]:
    lows = [(side*x,y,z) for x,y,z in sill]
    highs = [(side*x,y,z) for x,y,z in roof]
    for i in range(3):
        a,b,c,d = lows[i],lows[i+1],highs[i+1],highs[i]
        quad(f"{station} windshield {i+1}",[a,b,c,d],glass)
        for start,end in [(a,b),(b,c),(c,d),(d,a)]:
            beam("Laminated window seal",start,end,.09,.058,gasket)
        beam("Padded sill",a,b,.075,.08,blue)
        beam("Upper window rail",d,c,.095,.095,lining)
        if side == 1 or i:
            beam("Moulded windshield pillar",a,d,.116 if i else .105,.107,edge)
        quad("Lower cockpit liner",[a,b,(b[0],b[1],.02),(a[0],a[1],.02)],blue)
        quad("Roof liner",[d,c,(0,c[1],c[2]+.10),(0,d[1],d[2]+.10)],lining)
    beam("Aft pillar",lows[-1],highs[-1],.11,.11,lining)
    # The continuous headliner and side bins extend behind the two seats.
    rear_top = (side*1.42,-1.34,2.01)
    rear_sill = (side*1.61,-1.34,1.07)
    quad("Aft sidewall",[highs[-1],rear_top,rear_sill,lows[-1]],lining)
    quad("Aft lower lining",[lows[-1],rear_sill,(side*1.58,-1.34,0),
                              (side*1.58,-.68,0)],blue)
    quad("Aft ceiling",[highs[-1],rear_top,(0,-1.34,2.10),(0,-.68,2.12)],lining)
    beam("Upper side trim",(side*1.46,-1.32,1.82),(side*1.46,-.70,1.82),.09,.08,lining)
    beam("Forward window grab rail",(side*1.095,1.16,1.53),(side*1.02,1.054,1.82),.025,.031,metal)
    beam("Wiper arm",(side*.04,1.55,1.18),(side*.67,1.42,1.225),.018,.015,edge)
    beam("Wiper blade",(side*.40,1.46,1.23),(side*.94,1.375,1.225),.026,.018,rubber)
    demist=group("Forward demister",(side*.91,1.191,1.141))
    box("Duct recess",(0,0,0),(.38,.054,.014),rubber,.006,demist)
    for dx in range(16):
        box("Outlet vane",((dx-7.5)*.022,0,.006),(.005,.043,.006),edge,parent=demist)
    box(station+" lower console",(side*1.36,.01,.397),(.43,1.77,.78),blue,.055)
    box("Forward sidestick shelf",(side*1.36,.401,.831),(.43,.928,.107),blue,.028)
    box("Aft console cap",(side*1.36,-.739,.831),(.43,.276,.107),blue,.032)
    for dx in (-.167,.167):
        box("Stowage rim",(side*1.36+dx,-.332,.831),(.096,.538,.107),blue,.022)
    box("Recessed bin floor",(side*1.36,-.332,.792),(.246,.541,.014),rubber,.006)
    for j in range(9):
        box("Bin liner rib",(side*1.36,-.535+j*.05,.801),(.224,.005,.004),edge,parent=None)
    speaker=group(station+" sidewall speaker",(side*1.335,.647,.94),69)
    box("Speaker surround",(0,0,0),(.238,.125,.027),blue,parent=speaker)
    plate("Perforated grille",.214,.104,faces["speaker"],speaker)
    vent=group("Windshield demister outlet",(side*1.51,.46,1.082),6)
    vent.rotation_euler.z=math.radians(-side*12)
    box("Demister grille frame",(0,0,0),(.064,.39,.027),edge,.011,vent)
    for j in range(18):
        box("Demister slat",(0,(j-8.5)*.020,.015),(.049,.004,.009),blue,.002,vent)
    tiller = group(station+" steering tiller",(side*1.40,.00,.891))
    knob("Tiller base",(0,0,0),.057,.036,tiller,edge)
    tiller = group(station+" rotating handle",(0,0,0),parent=tiller)
    control_axis(tiller,"steer" if side<0 else "steer-right",2,67,-67)
    grip("Steering hand grip",(0,0,.052),[(-.083,0,.018,.023),(-.055,.024,.026,.027),
         (0,.039,.020,.023),(.053,.024,.024,.028),(.083,0,.016,.016)],edge,tiller,"X")
    lettering("PEDAL DISC",(0,.052,.070),.009,tiller)
    # Seat parts are under one node so the complete seat can follow its tracks.
    seat_root = group(station+" seat",(side*.81,-.48,0))
    for dx in (-.19,.19):
        box("Seat track",(side*.81+dx,-.51,.025),(.038,.98,.04),metal)
    box("Seat pedestal",(0,0,.26),(.34,.39,.43),edge,.05,seat_root)
    box("Seat cushion",(0,0,.52),(.54,.56,.145),seat,.059,seat_root)
    back = group("Reclining back",(0,-.24,.59),8,seat_root)
    loft("Contoured rear seat shell",[
        [(-w,-depth,z),(-w*.73,-depth-.035,z),(w*.73,-depth-.035,z),(w,-depth,z),
         (w,.012,z),(-w,.012,z)] for z,w,depth in
        [(-.06,.19,.07),(.06,.248,.087),(.42,.26,.093),(.57,.224,.077),(.65,.17,.06)]],shell,back)
    box("Contoured back",(0,0,.29),(.50,.135,.65),seat,.059,back)
    box("Head restraint",(0,0,.70),(.33,.15,.21),seat,.059,back)
    badge=group("Seat identification",(0,-.115,.52),90,back)
    box("Seat badge backing",(0,0,0),(.147,.042,.007),blue,.004,badge)
    lettering("A350",(0,-.009,.005),.030,badge)
    for dx in (-.18,.18):
        box("Seat back bolster",(dx,.063,.27),(.075,.07,.51),seat,.032,back)
        beam("Shoulder harness",(dx*.73,.081,.56),(dx*.53,.097,.06),.044,.011,strap,back)
        beam("Lap belt",(dx*1.29,.05,.603),(dx*.28,-.065,.608),.046,.012,strap,seat_root)
    box("Harness buckle",(0,-.065,.611),(.065,.044,.020),metal,parent=seat_root)
    for dx in (-.16,.16):
        beam("Rear shell moulding",(dx,-.121,.07),(dx*1.13,-.130,.43),.013,.008,shell,back)
    box("Seatback document pocket",(0,-.122,.145),(.329,.029,.154),edge,.013,back)
    for rib in range(9):
        dx=(rib-4)*.029
        beam("Pocket webbing",(dx,-.14,.078),(dx+.035,-.14,.207),.007,.006,strap,back)
    box("Stowed tray handle",(side*.77,.981,.673),(.40,.068,.039),edge)
    for i in range(3):
        box("Side ventilation slot",(side*1.34,.38+i*.076,.893),(.14,.032,.016),edge)
    for dx in (-.285,.285):
        box("Arm rest",(dx,0,.745),(.078,.38,.065),edge,.03,seat_root)
        box("Arm bracket",(dx,-.12,.65),(.035,.05,.15),metal,parent=seat_root)
    for dx in (-.106,.106):
        pedal = group(station+" pedal",(side*.8+dx,.85,.16),-21)
        beam("Rudder pedal support",(0,.16,-.13),(0,.026,.109),.057,.047,edge,pedal)
        box("Alloy pedal face",(0,0,.085),(.155,.038,.19),metal,parent=pedal)
        for i in range(4):
            for j in (-1,1):
                box("Pedal aperture",(j*.035,-.020,.027+.039*i),(.050,.007,.025),edge,.010,pedal)
    heel = group(station+" footrest",(side*.80,.65,.037),7)
    box("Heel plate",(0,0,0),(.40,.36,.02),rubber,.009,heel)
    for i in range(8):
        box("Heel plate rib",(0,(i-3.5)*.039,.012),(.35,.007,.006),edge,.002,heel)
    for i in range(4):
        box("Stick boot",(side*1.33,.22,.89+.015*i),(.20-.024*i,.21-.024*i,.02),rubber,.009)
    pitch = group(station+" sidestick",(side*1.33,.22,.95))
    stick = group(station+" lateral pivot",(0,0,0),parent=pitch)
    prefix = "captain" if side<0 else "officer"
    control_axis(pitch,prefix+"-pitch",0,-16,16)
    control_axis(stick,prefix+"-roll",1,-20,20)
    grip("Sculpted sidestick",(0,0,0),[(0,0,.030,.035),(.05,-.003,.023,.028),
         (.12,-.022,.028,.037),(.174,-.032,.039,.044),(.211,-.025,.036,.038),
         (.221,-.024,.026,.032)],edge,stick)
    knob("Priority button",(-side*.018,-.025,.219),.012,.009,stick,red,False)

for x,kind in [(-1.14,"chart"),(-.59,"flight"),(0,"system"),(.59,"flight"),(1.14,"performance")]:
    mount = group("Main display "+kind,(x,.925-abs(x)*.09,.902),74)
    mount.rotation_euler.z = math.radians(-x*12)
    box("Avionics fascia",(0,0,-.036),(.558,.381,.067),blue,.012,mount)
    box("Display bezel",(0,0,0),(.53,.329,.035),edge,.017,mount)
    for dx in (-.256,.256):
        for dy in (-.174,.174):
            knob("Captive panel screw",(dx,dy,.001),.0045,.0024,mount,metal,False)
    for j in range(9):
        box("Display ventilation",( -.156+j*.039,.174,.002),(.024,.003,.002),edge,.0008,mount)
    screen = plate("LCD active area",.494,.296,faces[kind],mount,.019)
    if x > 0 and kind == "flight":
        # The navigation half is inboard on both sides; keep text upright.
        screen.data.materials[0] = faces["flight_right"]

lower = group("Lower centre display",(0,.684,.685),29)
box("Inclined centre stack",(0,0,-.051),(.784,.366,.10),blue,.022,lower)
box("MFD bezel",(0,0,0),(.55,.34,.035),edge,parent=lower)
plate("MFD screen",.508,.30,faces["flightplan"],lower,.019)
isis = group("Standby instrument",(-.329,.047,.003),parent=lower)
box("ISIS bezel",(0,0,0),(.086,.087,.022),edge,.008,isis)
plate("Standby attitude",.068,.064,faces["standby"],isis)
gear = group("Landing gear selector",(.296,.884,.886),74)
box("Selector gate",(0,0,0),(.045,.157,.018),blue,parent=gear)
box("Gear handle slot",(0,-.015,.014),(.017,.083,.008),edge,parent=gear)
beam("Gear selector arm",(0,-.043,.016),(0,-.052,.049),.011,.013,metal,gear)
knob("Gear handle wheel",(0,-.052,.046),.014,.013,gear,edge)
fcu = group("Flight control unit",(0,.785,1.146),81)
box("FCU faceplate",(0,0,0),(.615,.154,.062),blue,.012,fcu)
for i,(legend,value) in enumerate(zip(("SPD","HDG","ALT","V/S"),("290","270","35000","+0000"))):
    x=(-.232,-.102,.095,.233)[i]
    box("Readout",(x,.036,.034),(.105,.037,.008),edge,parent=fcu)
    lettering(value,(x,.024,.042),.026,fcu)
    lettering(legend,(x,.059,.035),.010,fcu)
    knob(legend+" selected value",(x,-.017,.032),.024,.033,fcu)
    box("Index stripe",(x,-.005,.065),(.004,.014,.002),edge,parent=fcu)
for y,legend in ((.042,"AP1"),(.001,"AP2"),(-.040,"A/THR")):
    box(legend,(0,y,.037),(.046,.029,.017),edge,.004,fcu)
    lettering(legend,(0,y-.004,.047),.011,fcu)
for side in (-1,1):
    efis = group("EFIS control panel",(side*.447,.786,1.146),81)
    box("EFIS surround",(0,0,0),(.273,.154,.062),blue,parent=efis)
    for i,caption in enumerate(("CSTR","WPT","VOR","NDB","ARPT")):
        x=(i-2)*.048
        box("Overlay key",(x,.045,.036),(.039,.024,.013),edge,.004,efis)
        lettering(caption,(x,.042,.044),.009,efis)
    for i,legend in enumerate(("BARO","MODE","RANGE")):
        x=(i-1)*.087
        knob(legend+" selector",(x,-.027,.033),.018,.017,efis)
        lettering(legend,(x,.001,.034),.011,efis)
    wing = group("Outboard glareshield fascia",(side*1.022,.80,1.103),81)
    box("Outboard fascia",(0,0,0),(.72,.07,.045),blue,parent=wing)
    for dx,caption in ((-.23,"MASTER WARN"),(-.12,"MASTER CAUT"),(.21,"CHRONO")):
        box("Annunciator bezel",(side*dx,0,.025),(.057,.039,.009),edge,.003,wing)
        lettering(caption,(side*dx,-.003,.031),.007,wing)
    knob("Brightness",(side*.295,0,.023),.014,.021,wing)

# Twin keyboards and recessed cursor-control hand rests flank the thrust quadrant.
quadrant = group("Thrust quadrant",(0,.18,.641),12)
box("Quadrant housing",(0,0,0),(.29,.34,.085),blue,.033,quadrant)
for dx in (-.066,.066):
    box("Thrust lever gate",(dx,0,.044),(.036,.253,.01),rubber,parent=quadrant)
for mark,y in (("TOGA",.104),("FLX MCT",.058),("CL",.011),("IDLE",-.106)):
    lettering(mark,(0,y,.052),.011 if len(mark)>4 else .015,quadrant)
    for sign in (-1,1):
        box("Detent scale mark",(sign*.038,y,.048),(.018,.003,.002),light,parent=quadrant)
for side in (-1,1):
    keyboard = group("Keyboard and cursor control",(side*.245,.25,.64),12)
    box("Keyboard surround",(0,0,0),(.164,.35,.036),blue,parent=keyboard)
    for row,letters in enumerate(("1234567890","QWERTYUIOP","ASDFGHJKL","ZXCVBNM.-")):
        for col,ch in enumerate(letters):
            x,y=(col-(len(letters)-1)/2)*.015,.122-row*.023
            box("Key "+ch,(x,y,.022),(.013,.019,.009),edge,.003,keyboard)
            lettering(ch,(x,y-.005,.028),.009,keyboard)
    knob("Trackball socket",(0,-.028,.022),.034,.009,keyboard,edge,False)
    grip("Trackball",(0,-.028,.030),[(0,0,.025,.025),(.008,0,.023,.023),
         (.016,0,.018,.018),(.021,0,.009,.009),(.023,0,.002,.002)],metal,keyboard)
    box("Palm rest",(0,-.105,.046),(.12,.105,.075),edge,.032,keyboard)
    lever=group(("Left" if side<0 else "Right")+" thrust lever",(side*.066,.15,.62))
    control_axis(lever,"thrust-left" if side<0 else "thrust-right",0,29,-37)
    loft("Broad thrust lever blade",[
        [(x,-.011,0),(x,.043,0),(x,.079,.144),(x,.058,.184),(x,-.016,.178)]
        for x in (-.019,.019)],edge,lever)
    grip("Thrust grip",(0,.021,.188),[(-.06,0,.026,.04),(-.054,0,.036,.055),
         (.033,.002,.039,.059),(.054,.002,.035,.053),(.060,0,.025,.04)],edge,lever,"X")
    latch=group(("Left" if side<0 else "Right")+" reverse grip",(0,.074,.162),parent=lever)
    control_axis(latch,"reverse-left" if side<0 else "reverse-right",0,0,35)
    beam("Reverse latch link",(0,0,0),(0,.036,-.041),.018,.016,metal,latch)
    box("Reverse latch",(0,.038,-.040),(.096,.024,.025),rubber,.009,parent=latch)
    box("Trigger inlay",(0,.037,-.027),(.068,.003,.001),light,.0004,parent=latch)
for side, name in [(-1,"Speed brake"),(1,"Flap selector")]:
    x = side*.24
    guide = group(name+" quadrant",(x,-.475,.62))
    box("Recessed console module",(0,0,0),(.185,.290,.018),blue,parent=guide)
    box(name+" slot",(0,0,.012),(.030,.192,.009),edge,parent=guide)
    marks = ("RET","1/2","FULL") if side<0 else ("0","1","2","3","FULL")
    lettering(name.upper(),(0,.119,.013),.014,guide)
    for step,mark in enumerate(marks):
        yy=.087-.17*step/(len(marks)-1)
        lettering(mark,(.052,yy,.013),.012,guide)
        box("Gate index",(.025,yy,.012),(.013,.003,.003),light,parent=guide)
    handle = group(name+" lever",(x,-.475,.632))
    beam("Lever shaft",(0,0,0),(0,.025,.085),.017,.021,metal,handle)
    box(name+" grip",(0,.025,.089),(.077,.041,.035),light if side>0 else edge,parent=handle)
for side in (-1,1):
    radio = group("Radio management panel",(side*.236,-.163,.628),3)
    box("Radio chassis",(0,0,0),(.195,.299,.027),blue,parent=radio)
    plate("Frequency and key legends",.183,.282,faces["radios"],radio)
    for i in range(4):
        knob("Audio level",((i-1.5)*.039,-.112,.019),.011,.018,radio)
centre = group("Centre pedestal controls",(0,-.19,.63))
box("ECAM control panel",(0,0,0),(.248,.24,.023),blue,parent=centre)
for row,legends in enumerate((("ENG","BLEED","PRESS","ELEC"),("HYD","FUEL","APU","COND"),
                             ("DOOR","WHEEL","F/CTL","ALL"))):
    for col,legend in enumerate(legends):
        x,y=(col-1.5)*.050,.036-row*.038
        box("System key",(x,y,.018),(.043,.024,.012),edge,.003,centre)
        lettering(legend,(x,y-.003,.025),.008,centre)
for side in (-1,1):
    x=side*.054
    knob("Master switch collar",(x,-.029,.625),.024,.01,None)
    box("Engine master",(x,-.029,.659),(.030,.042,.052),edge)
    lettering("ENG "+("1" if side<0 else "2"),(x,-.067,.625),.013,None)
lettering("ECAM CONTROL",(0,.080,.015),.015,centre)
trim = group("Rudder trim panel",(0,-.473,.63))
box("Centre trim fascia",(0,0,0),(.253,.293,.017),blue,parent=trim)
lettering("RUD TRIM",(0,.113,.013),.016,trim)
box("Trim indication",(0,.071,.014),(.097,.037,.009),edge,parent=trim)
# Keep indication and spring-loaded control separate for the interactive GLB.
for offset in range(-4,5):
    box("Trim ticks",(offset*.01,.078,.0195),(.0015,.008 if offset%4==0 else .004,.001),light,parent=trim)
indicator=group("RUD TRIM index",(0,.065,.020),parent=trim)
box("RUD TRIM position",(0,0,0),(.004,.012,.002),light,parent=indicator)
for f,x in [(0,-.04),(24,.04),(25,.04)]:
    indicator.location.x=x
    indicator.keyframe_insert(data_path="location",frame=f)
indicator.animation_data.action.name="yaw_trim"
selector=group("RUD TRIM actuator",(0,.004,.014),parent=trim)
control_axis(selector,"yaw-selector",2,43,-43)
knob("Trim selector",(0,0,0),.025,.025,selector)
box("Selector paddle",(0,0,.026),(.012,.047,.008),light,parent=selector)
box("Trim pointer",(0,.012,.0305),(.002,.017,.001),edge,parent=selector)
for x,txt in [(-.060,"L"),(.060,"R")]:
    lettering(txt,(x,.004,.014),.013,trim)
reset=group("RUD TRIM reset",(0,-.066,.016),parent=trim)
box("Trim reset button",(0,0,0),(.040,.024,.012),edge,parent=reset)
for f,z in [(0,.016),(12,.016),(24,.012),(25,.012)]:
    reset.location.z=z
    reset.keyframe_insert(data_path="location",frame=f)
reset.animation_data.action.name="yaw-reset"
# A normalized 40% command must land at 40% of the visible scale.
for control in (indicator,selector,reset):
    anim=control.animation_data
    for curve in anim.action.layers[0].strips[0].channelbag(anim.action_slot).fcurves:
        for key in curve.keyframe_points:
            key.interpolation='LINEAR'
lettering("RESET",(0,-.097,.012),.012,trim)
for unit,w,h in [(centre,.248,.24),(trim,.253,.293)]:
    for dx in (-1,1):
        for dy in (-1,1):
            knob("Dzus fastener",(dx*(w/2-.011),dy*(h/2-.012),.013),.005,.003,unit,metal,False)
aft = group("Aft pedestal utility panel",(0,-.737,.628))
box("Aft equipment surround",(0,0,0),(.63,.300,.024),blue,parent=aft)
for x in (-.23,.23):
    box("Outer mounting rail",(x,0,.014),(.012,.273,.009),metal,parent=aft)
park = group("Parking brake selector",(-.134,.017,.017),parent=aft)
box("Parking brake placard",(0,0,0),(.13,.113,.011),edge,parent=park)
for i in range(6):
    mark=box("Caution stripe",(-.054+i*.020,.048,.009),(.011,.014,.003),light,parent=park)
    mark.rotation_euler.z=-.42
knob("Parking brake spindle",(0,0,.01),.029,.020,park,edge)
box("Parking brake grip",(0,0,.039),(.092,.034,.024),metal,parent=park)
lettering("PARK BRK",(-.134,-.068,.016),.013,aft)
for i,legend in enumerate(("FLOOD","INTEG","DOME")):
    x=.006+i*.071
    knob(legend,(x,.020,.015),.015,.021,aft)
    lettering(legend,(x,-.017,.015),.011,aft)

ovh = group("Overhead systems panel",(0,.19,1.975),169)
box("Overhead enclosure",(0,0,-.04),(.83,1.24,.118),blue,.042,ovh)
# Panel coordinates are local to the sloping overhead, labels face the pilots.
def module(name, x, y, w, h):
    root = group(name+" module",(x,y,.023),parent=ovh)
    box("Removable faceplate",(0,0,0),(w,h,.012),blue,.004,root)
    lettering(name,(0,h/2-.019,.007),.016,root)
    for dx in (-1,1):
        for dy in (-1,1):
            knob("Panel fastener",(dx*(w/2-.010),dy*(h/2-.010),.007),.0038,.002,root,metal,False)
    return root


def overhead_key(root, x, y, caption, width=.047):
    box("Pushbutton socket",(x,y,.011),(width+.006,.039,.008),rubber,.003,root)
    box(caption+" pushbutton",(x,y,.019),(width,.033,.015),edge,.003,root)
    lettering(caption,(x,y+.030,.007),.008,root)
    box("Legend divider",(x,y,.028),(width*.72,.0017,.001),blue,parent=root)


for row, systems in enumerate((
        (("HYD",("GREEN","YELLOW")),("FUEL",("L TK","CTR","R TK")),("AIR",("PACK 1","PACK 2"))),
        (("ANTI ICE",("WING","ENG 1","ENG 2")),("CAB PRESS",("MODE","MAN")),
         ("APU",("MASTER","START"))))):
    for col,(name,captions) in enumerate(systems):
        root=module(name,(col-1)*.253,.47-row*.15,.246,.144)
        for i,caption in enumerate(captions):
            overhead_key(root,(i-(len(captions)-1)/2)*.072,-.012,caption)

fire = module("FIRE",-.056,.137,.630,.202)
for i,zone in enumerate(("ENG 1","APU","ENG 2")):
    x=(i-1)*.191
    y=.015 if i!=1 else -.003
    lettering(zone,(x,y+.046,.008),.012,fire)
    box("Fire switch socket",(x,y,.018),(.103,.066,.021),edge,.004,fire)
    box(zone+" fire guard",(x,y,.037),(.091,.058,.026),red,.005,fire)
    box("Guard hinge",(x,y+.030,.043),(.095,.008,.009),metal,parent=fire)
    lettering("FIRE",(x,y-.005,.052),.014,fire)
    if i!=1:
        for dx,caption in [(-.036,"AGENT 1"),(.036,"AGENT 2")]:
            overhead_key(fire,x+dx,-.069,caption,.033)
    else:
        overhead_key(fire,x+.068,-.069,"AGENT",.033)

cargo=module("CARGO",.320,.137,.106,.202)
for i,t in enumerate(("FWD","AFT")):
    overhead_key(cargo,0,.018-i*.074,t,.037)
elec=module("ELEC",0,-.084,.750,.223)
for i,name in enumerate(("BAT 1","EMER 1","EMER 2","BAT 2","EXT PWR","BUS TIE","GALLEY","COMM 1","COMM 2")):
    overhead_key(elec,(i-4)*.077,.030,name)
for i,name in enumerate(("GEN 1A","GEN 1B","APU GEN","GEN 2A","GEN 2B")):
    x=(i-2)*.118
    overhead_key(elec,x,-.060,name)
    box("Electrical synoptic branch",(x,-.020,.008),(.002,.017,.001),light,parent=elec)
box("Electrical synoptic bus",(0,-.012,.008),(.485,.002,.001),light,parent=elec)

for col,(name,captions) in enumerate((("EXT LT",("STROBE","BEACON","NAV")),
                                      ("INT LT",("DOME","FLOOD")),("SIGNS",("BELTS","EXIT LT")))):
    root=module(name,(col-1)*.253,-.332,.246,.254)
    for i,caption in enumerate(captions):
        x=(i-(len(captions)-1)/2)*.073
        lettering(caption,(x,.039,.008),.010,root)
        knob("Toggle escutcheon",(x,0,.009),.014,.006,root)
        beam(caption+" toggle",(x,0,.015),(x,-.016,.049),.010,.012,light,root)
        lettering("AUTO",(x,-.040,.008),.008,root)
for side in (-1,1):
    fairing=loft("Overhead console cheek",[
        [(side*x,y,z) for x,z in [(.413,-.07),(.64,-.095),(.56,-.018),(.42,.031)]]
        for y in (-.60,.58)],lining,ovh)
    box("Map light housing",(side*.52,-.31,-.016),(.078,.091,.019),edge,parent=ovh)
    knob("Reading lamp lens",(side*.52,-.31,-.004),.023,.009,ovh,light,False)

# Save an immediately useful opening angle in the editable source.
eye = Vector((-.20,-2.02,1.64))
target = Vector((0,.79,1.03))
for area in bpy.context.screen.areas:
    if area.type == "VIEW_3D":
        region = area.spaces.active.region_3d
        region.view_rotation = (target-eye).to_track_quat("-Z","Y")
        region.view_distance = (target-eye).length
        region.view_location = target
        area.spaces.active.shading.color_type = "MATERIAL"
bpy.ops.object.select_all(action="DESELECT")
camera_data = bpy.data.cameras.new("Observer lens")
camera = obj("Observer camera",camera_data)
camera.location = eye
camera.rotation_euler = (target-eye).to_track_quat("-Z","Y").to_euler()
camera_data.lens = 29
scene.camera = camera
scene.world.use_nodes = True
world = scene.world.node_tree
panorama = world.nodes.new("ShaderNodeTexEnvironment")
panorama.image = bpy.data.images.load(str(ROOT/"assets/a359-airfield.jpg"))
panorama.image.pack()
world.links.new(panorama.outputs["Color"], world.nodes["Background"].inputs["Color"])
for name,position,energy,size in [("Daylight",(0,2.1,3.2),180,2.8),("Cabin fill",(-.8,-1.3,1.83),36,1.5)]:
    lamp = bpy.data.lights.new(name,"AREA")
    lamp.energy, lamp.shape, lamp.size = energy,"DISK",size
    fixture = obj(name,lamp)
    fixture.location = position
    fixture.rotation_euler = (Vector((0,.55,.72))-Vector(position)).to_track_quat("-Z","Y").to_euler()
scene.render.engine = "CYCLES"
scene.cycles.samples = 16
scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = 1200,780
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "JPEG"
scene.render.filepath = "//../../assets/a359-cockpit-preview.jpg"
blend = ROOT/"models/blender/a359-cockpit.blend"
scene.frame_start, scene.frame_end = 0,25
scene.render.fps = 24
scene.frame_set(12)
bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True)
bpy.ops.export_scene.gltf(filepath=str(ROOT/"models/glb/a359-cockpit.glb"),export_format="GLB",
                          export_yup=True,export_animations=True,export_animation_mode="ACTIONS",
                          export_merge_animation="NONE",export_apply=True)
if "--no-render" not in sys.argv:
    bpy.ops.render.render(write_still=True)
