"""Render the fictional airfield as a single panorama for the parked flight deck."""
import math
import random
import subprocess
from collections import defaultdict
from pathlib import Path

import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rng = random.Random(350)
geometry = defaultdict(lambda: ([], []))


def face(color, points):
    verts, faces = geometry[color]
    faces.append(tuple(range(len(verts), len(verts) + len(points))))
    verts.extend(points)


def block(x, y, base, width, depth, height, color, roof=None):
    bottom = [(x+i*width/2, y+j*depth/2, base) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    top = [(a,b,c+height) for a,b,c in bottom]
    for i in range(4):
        face(color, [bottom[i-1], bottom[i], top[i], top[i-1]])
    face(roof or color, top)


def strip(x,y,width,length,z,color):
    face(color, [(x-width/2,y-length/2,z),(x+width/2,y-length/2,z),
                 (x+width/2,y+length/2,z),(x-width/2,y+length/2,z)])


grass=(.135,.215,.075)
tarmac=(.078,.083,.088)
concrete=(.34,.36,.36)
paint=(.86,.84,.77)
yellow=(.96,.58,.055)
window=(.067,.18,.24)
strip(0,0,8400,8400,-.08,grass)
strip(0,1030,46,2600,0,tarmac)
strip(82,980,23,2700,0,(.19,.20,.20))
strip(205,180,210,900,.001,concrete)
for y in (-130,68,385,750):
    strip(65,y,90,24,.004,(.20,.21,.21))
    for i in range(24):
        # Tangential quarter-circle leading from the runway onto the taxiway.
        a,b = [math.pi*j/48 for j in (i,i+1)]
        face(yellow, [(30-r*math.cos(t),y-30+r*math.sin(t),.014)
                      for t,r in ((a,29.84),(a,30.16),(b,30.16),(b,29.84))])
    strip(54,y,48,.31,.014,yellow)
strip(82,980,.32,2700,.015,yellow)
for side in (-1,1):
    strip(side*21.7,1030,.80,2600,.013,paint)
    for y in range(-240,2260,60):
        block(side*24,y,0,.32,.32,.25,(.55,.51,.37),paint)
    for k in range(6):
        strip(side*(2.8+2.65*k),-155,1.6,30,.011,paint)
    for y in (180,330,480):
        strip(side*12,y,3.3,24,.011,paint)
for y in range(-103,2300,60):
    strip(0,y,.9,30,.012,paint)
for i in range(155):
    strip(rng.choice((-1,1))*rng.uniform(2.5,7),rng.uniform(50,510),
          rng.uniform(.035,.19),rng.uniform(10,65),.009,(.060,.063,.064))

# Terminal curtain wall, projecting gates, apron masts and glazed control cab.
block(165,235,0,135,28,9.4,(.47,.50,.50))
block(165,235,3.3,136,28.5,5.7,window)
block(165,235,9,141,33,1.0,(.70,.73,.73))
for x in range(99,233,4):
    block(x,220.6,3.2,.27,.36,6.2,(.45,.53,.54))
for x in range(109,227,23):
    block(x,211,3.4,3.4,20,2.5,(.56,.63,.63))
    block(x,204,0,1,1,3.5,(.33,.37,.38))
for x,y in ((66,131),(112,290),(127,90),(-68,153)):
    block(x,y,0,.24,.24,14,(.37,.41,.43))
    block(x,y,14,2.9,.7,.35,(.69,.72,.73))
block(66,202,0,6.1,6.1,23,(.58,.59,.54))
block(66,202,22,10,9,1.2,(.31,.34,.34))
block(66,202,23.2,8.8,7.8,3.5,window)
for dx in (-4.2,0,4.2):
    block(66+dx,198.1,23.2,.19,.24,3.6,(.65,.68,.66))
block(66,202,26.7,10.2,9.1,.75,(.75,.77,.74))
block(65,202,27.45,.14,.14,4,(.46,.49,.50))
for x,y in ((-110,240),(-175,275),(-90,-110),(150,-180)):
    block(x,y,0,48,28,9,(.59,.60,.56),(.41,.46,.49))
    block(x,y-14.1,.1,35,.3,6.8,(.28,.33,.34))
    for col in range(-15,16,3):
        block(x+col,y-14.3,.1,.075,.1,6.8,(.49,.51,.50))

# Continuous foothills around the field, with nearer trees breaking the horizon.
for radius, color, height in ((3400,(.32,.43,.49),140),(2350,(.28,.39,.38),75)):
    ridge=[]
    for i in range(320):
        a=2*math.pi*i/320
        z=height*(1.4+.50*math.sin(3*a)+.40*math.sin(8*a+.9)+.22*math.cos(15*a))+rng.uniform(-9,9)
        ridge.append((radius*math.sin(a),radius*math.cos(a),z))
    for i,p in enumerate(ridge):
        q=ridge[i-1]
        face(color,[(p[0],p[1],-.1),(q[0],q[1],-.1),q,p])
for i in range(920):
    a=rng.uniform(0,math.tau)
    x,y=math.sin(a)*1100,math.cos(a)*1100
    if abs(x)<100: continue
    w,h=rng.uniform(4,13),rng.uniform(8,21)
    face(rng.choice(((.15,.23,.14),(.19,.27,.16),(.20,.28,.19))),
         [(x-w,y,0),(x-w*.72,y,h*.75),(x,y,h),(x+w*.62,y,h*.86),(x+w,y,0)])

for i,(rgb,(verts,faces)) in enumerate(geometry.items()):
    mesh=bpy.data.meshes.new(f"Airfield surface {i}")
    mesh.from_pydata(verts,[],faces)
    item=bpy.data.objects.new(mesh.name,mesh)
    scene.collection.objects.link(item)
    mat=bpy.data.materials.new(mesh.name)
    mat.diffuse_color=(*rgb,1)
    mat.use_nodes=True
    shader=mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value=(*rgb,1)
    shader.inputs["Roughness"].default_value=.88
    if rgb in (tarmac,grass,concrete):
        tree=mat.node_tree
        noise=tree.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value=.6 if rgb==grass else 8
        tree.links.new(tree.nodes.new("ShaderNodeNewGeometry").outputs["Position"],noise.inputs[0])
        ramp=tree.nodes.new("ShaderNodeValToRGB")
        for stop,gain in zip(ramp.color_ramp.elements,(.50,1.30)):
            stop.color=(*(v*gain for v in rgb),1)
        tree.links.new(noise.outputs["Fac"],ramp.inputs["Fac"])
        tree.links.new(ramp.outputs["Color"],shader.inputs["Base Color"])
    mesh.materials.append(mat)

scene.world=bpy.data.worlds.new("Afternoon sky")
scene.world.use_nodes=True
tree=scene.world.node_tree
sky=tree.nodes.new("ShaderNodeTexSky")
sky.sun_elevation=math.radians(32)
sky.sun_rotation=math.radians(145)
# Project noise onto a horizontal cloud layer so it compresses at the horizon.
direction=tree.nodes.new("ShaderNodeTexCoord").outputs["Generated"]
split=tree.nodes.new("ShaderNodeSeparateXYZ")
tree.links.new(direction,split.inputs[0])
height=tree.nodes.new("ShaderNodeMath")
height.operation="MAXIMUM"
height.inputs[1].default_value=.055
tree.links.new(split.outputs["Z"],height.inputs[0])
projection=tree.nodes.new("ShaderNodeVectorMath")
projection.operation="DIVIDE"
tree.links.new(direction,projection.inputs[0])
tree.links.new(height.outputs[0],projection.inputs[1])
cloud=tree.nodes.new("ShaderNodeTexNoise")
cloud.inputs["Scale"].default_value=1.25
cloud.inputs["Detail"].default_value=5
tree.links.new(projection.outputs[0],cloud.inputs["Vector"])
coverage=tree.nodes.new("ShaderNodeValToRGB")
coverage.color_ramp.elements[0].position=.52
coverage.color_ramp.elements[1].position=.71
coverage.color_ramp.elements[1].color=(.70,.70,.70,1)
tree.links.new(cloud.outputs["Fac"],coverage.inputs[0])
cloud_mix=tree.nodes.new("ShaderNodeMixRGB")
cloud_mix.inputs[2].default_value=(8,8.2,8.5,1)
tree.links.new(coverage.outputs[0],cloud_mix.inputs[0])
tree.links.new(sky.outputs[0],cloud_mix.inputs[1])
tree.links.new(cloud_mix.outputs[0],tree.nodes["Background"].inputs["Color"])
tree.nodes["Background"].inputs["Strength"].default_value=.25
camera=bpy.data.cameras.new("Parked aircraft eye point")
camera.type="PANO"
camera.panorama_type="EQUIRECTANGULAR"
camera.clip_end=8000
eye=bpy.data.objects.new(camera.name,camera)
scene.collection.objects.link(eye)
eye.location=(0,0,5.4)
eye.rotation_euler=(math.pi/2,0,0)
scene.camera=eye
scene.render.engine="CYCLES"
scene.cycles.samples=4
scene.view_settings.exposure=-1.25
scene.render.resolution_x,scene.render.resolution_y=4096,2048
scene.render.resolution_percentage=100
scene.render.image_settings.file_format="JPEG"
scene.render.image_settings.quality=91
scene.render.filepath=str(Path(__file__).resolve().parents[1]/"assets/a359-airfield.jpg")
bpy.ops.render.render(write_still=True)
# glTF's forward (-Z) samples longitude -90 degrees in the web viewer.
subprocess.run(["python","-c",
    "from PIL import Image,ImageChops; import sys; p=sys.argv[1]; im=Image.open(p); "
    "ImageChops.offset(im,-im.width//4,0).save(p,quality=92)",scene.render.filepath], check=True)
