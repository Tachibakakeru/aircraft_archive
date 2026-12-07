"""Build the ATR 72-600 exterior from the pinned GPL-3.0 ATR72 passenger airframe.

Run with the path to the FlightGear checkout documented in models/blender/README.md.
Source AC coordinates are x aft, y up, z port. Work in these coordinates until packing.
"""
import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from ac3d_lib import b64
from build_an225 import clip

ROOT = Path(__file__).resolve().parents[1]
LENGTH, SPAN, HEIGHT = 27.166, 27.050, 7.65
ATLAS = {"ATR72-pax.png": (0, 0), "ATR-wings.png": (0, 1024), "ATR-gears.png": (1024, 1024)}


def source_meshes(path):
    """AC groups carry offsets and repeated leaf names. Retain paths and UV seams."""
    lines = iter(path.read_text().splitlines())
    groups = defaultdict(list)

    def read(parent, offset):
        name, texture = "", None
        for line in lines:
            key, _, value = line.partition(" ")
            if key == "name":
                name = value.strip('"')
            elif key == "loc":
                offset = offset + np.fromstring(value, sep=" ")
            elif key == "rot":
                raise ValueError("Unexpected AC rotation in pinned source")
            elif key == "texture":
                texture = value.strip('"')
            elif key == "numvert":
                vertices = np.array([next(lines).split() for _ in range(int(value))], float) + offset
            elif key == "refs":
                polygon = []
                for _ in range(int(value)):
                    i, u, v = next(lines).split()
                    polygon.append([*vertices[int(i)], float(u), 1-float(v)])
                for k in range(1, len(polygon)-1):
                    groups[(parent+(name,), texture)].extend((polygon[0], polygon[k], polygon[k+1]))
            elif key == "kids":
                for _ in range(int(value)):
                    read(parent+((name,) if name else ()), offset)
                return
    read((), np.zeros(3))
    return [(p, tex, np.asarray(v)) for (p,tex),v in groups.items() if not p[-1].endswith("blur")]


def atlas(folder):
    result = Image.new("RGB", (2048,2048), "white")
    for name, xy in ATLAS.items():
        src = Image.open(folder/name).convert("RGB")
        if name == "ATR72-pax.png":
            # Replace the donor variant titles below the window line on both sides.
            draw = ImageDraw.Draw(src)
            for x,y,w in [(1361,373,199),(499,885,202)]:
                draw.rectangle((x,y,x+w,y+31),fill="white")
                draw.text((x+4,y), "ATR 72-600", fill="#314e6c", font=ImageFont.load_default(size=27))
        result.paste(src,xy)
    result.save(ROOT/"assets/atr72-airframe.jpg", quality=95,subsampling=0)


def entry(name, points, texture, color, transform):
    vertices, indices = np.unique(points, axis=0,return_inverse=True)
    xyz = transform(vertices[:,:3])
    low = xyz.min(0)
    step = np.maximum(np.ptp(xyz,axis=0),1e-8)/65535
    assert len(vertices) < 65536
    packed=np.rint((xyz-low)/step).astype("<u2")
    triangles=indices.reshape(-1,3)
    restored=packed[triangles]*step
    areas=np.cross(restored[:,1]-restored[:,0],restored[:,2]-restored[:,0])
    triangles=triangles[np.linalg.norm(areas,axis=1)>1e-10]
    used,indices=np.unique(triangles,return_inverse=True)
    vertices=vertices[used]
    out = dict(name=name, q=b64(packed[used]),qo=low.tolist(),
               qs=step.tolist(), i=b64(indices.astype("<u2")),iw=2,t=int(bool(texture)),c=color)
    if texture:
        size = {"ATR72-pax.png":(2048,1024),"ATR-wings.png":(1024,1024),"ATR-gears.png":(1024,256)}[texture]
        uv = (np.clip(vertices[:,3:],0,1)*(np.array(size)-1)+np.array(ATLAS[texture])+.5)/2048
        out["u"] = b64(np.rint(uv*65535).astype("<u2"))
    return out


def quad(a,b,c,d):
    return np.array([[*p,0,0] for p in (a,b,c,a,c,d)],float)


def separate(points, planes):
    """Keep a cut-out skin and its exact surrounding mesh, including both sets of UVs."""
    outside=[]
    for plane in planes:
        points,off=clip(points,plane)
        if len(off): outside.append(off)
        if not len(points): break
    return points,np.vstack(outside)


def cut_relief(points, normals, limits):
    """Subtract a convex tool from triangle soup, carrying UVs across each cut."""
    tris=points.reshape(-1,3,5)
    d=tris[:,:,:3]@normals.T-limits
    outside=(d.min(axis=1)>0).any(axis=1)
    inside=(d.max(axis=(1,2))<=0)
    keep=[tris[outside].reshape(-1,5)]
    for tri in tris[~(outside|inside)]:
        poly=tri
        for normal,limit in zip(normals,limits):
            dist=poly[:,:3]@normal-limit
            if (dist<=0).all(): continue
            positive=[]
            negative=[]
            for j,end in enumerate(poly):
                i=j-1
                if (dist[i]>0)!=(dist[j]>0):
                    hit=poly[i]+(end-poly[i])*(dist[i]/(dist[i]-dist[j]))
                    positive.append(hit)
                    negative.append(hit)
                (positive if dist[j]>0 else negative).append(end)
            for j in range(1,len(positive)-1):
                keep.append(np.array([positive[0],positive[j],positive[j+1]]))
            if len(negative)<3: break
            poly=np.asarray(negative)
    return np.vstack(keep)


def moving_envelopes(points,spec,pos,origin,scale,station,host=None):
    """Spanwise milling tools bound the swept skin, including the horn balances."""
    pivot=np.array(spec["pv"])
    axis=np.array(spec["ax"])
    limits=[y for _,y in spec.get("motion",[[-1,-1],[1,1]])]
    if spec["channel"] in ("stairs","cargo"): limits=[0,1]
    angles=np.linspace(min(limits),max(limits),25)*spec["angle"]
    dirs=np.array([(x,y,z) for x in (-1,0,1) for y in (-1,0,1) for z in (-1,0,1) if x or y or z],float)
    dirs/=np.linalg.norm(dirs,axis=1)[:,None]
    bottom,top=points[:,station].min(),points[:,station].max()
    cuts=np.linspace(bottom-.001,top+.001,max(3,int((top-bottom)/.35)+1))
    for lo,hi in zip(cuts,cuts[1:]):
        slab,_=clip(points,lambda p:p[station]-lo)
        if not len(slab):continue
        slab,_=clip(slab,lambda p:hi-p[station])
        if not len(slab):continue
        v=pos(np.unique(slab[:,:3],axis=0))-pivot
        tangential=np.cross(axis,v)
        parallel=np.outer(v@axis,axis)
        swept=np.vstack([origin+(pivot+parallel+(v-parallel)*math.cos(a)+tangential*math.sin(a))/scale for a in angles])
        if host:
            # Cut the elevator root in its own frame while both independent controls sweep.
            host_axis=np.array(host["ax"])
            host_p=np.array(host["pv"])
            local=pos(swept)-host_p
            parallel=np.outer(local@host_axis,host_axis)
            cross=np.cross(host_axis,local)
            angles_host=np.linspace(-1,13/23,11)*-host["angle"]
            maxima=[((origin+(host_p+parallel+(local-parallel)*math.cos(a)+cross*math.sin(a))/scale)@dirs.T).max(0)
                    for a in angles_host]
            yield dirs,np.max(maxima,axis=0)+.006
        else:
            yield dirs,(swept@dirs.T).max(axis=0)+.004


def fairing(xr, cy, cz):
    rings = [[(x,cy+r*math.cos(a),cz+r*.62*math.sin(a)) for a in np.arange(16)*math.tau/16]
             for x,r in xr]
    faces=[quad(a[i],a[(i+1)%16],b[(i+1)%16],b[i])
           for a,b in zip(rings,rings[1:]) for i in range(16)]
    for ring in [rings[0],rings[-1][::-1]]:
        for i in range(1,15):
            faces.append(np.array([[*p,0,0] for p in (ring[0],ring[i],ring[i+1])]))
    return np.vstack(faces)


def pod_section(mesh,x,side,angles):
    """Take the outermost textured pod skin along rays in a transverse section."""
    tris=mesh.reshape(-1,3,5)
    segments=[]
    for tri in tris:
        hits=[]
        for a,b in zip(tri,np.roll(tri,-1,axis=0)):
            if (a[0]<x)!=(b[0]<x):
                hits.append(a+(b-a)*(x-a[0])/(b[0]-a[0]))
        if len(hits)==2: segments.append(hits)
    result=[]
    for angle in angles:
        dy,dz=-math.cos(angle),side*math.sin(angle)
        candidates=[]
        for a,b in segments:
            a_side=(a[1]+.28)*dz-a[2]*dy
            b_side=(b[1]+.28)*dz-b[2]*dy
            if a_side*b_side>1e-12 or abs(a_side-b_side)<1e-10: continue
            point=a+(b-a)*a_side/(a_side-b_side)
            candidates.append(((point[1]+.28)*dy+point[2]*dz,point))
        result.append(max(candidates,key=lambda hit:hit[0])[1])
    return np.array(result)


def baggage_liner(skin,add):
    # Both jambs and the sill follow the real hatch perimeter, including the
    # narrowing crown. A rectangular box here pierces both sides of the fuselage.
    left,right=[np.unique(skin[np.isclose(skin[:,0],x),:3],axis=0) for x in
                (skin[:,0].min(),skin[:,0].max())]
    rings=[ring[np.argsort(ring[:,1])] for ring in (left,right)]
    assert len(rings[0])==len(rings[1])==8
    offset=np.array([0,-.004,-.025])
    inside=skin.reshape(-1,3,5)[:,::-1,:].reshape(-1,5).copy()
    inside[:,:3]+=offset
    perimeter=np.vstack((rings[0],rings[1][::-1]))
    edge=np.vstack([quad(a,b,b+offset,a+offset) for a,b in zip(perimeter,np.roll(perimeter,-1,axis=0))])
    add("Forward hatch inner panel",np.vstack((inside,edge)),"fuselage","cargo-door",color=(.46,.49,.51,1))
    backs=[]
    shade=(.24,.26,.27,1)
    for ring in rings:
        back=ring.copy()
        back[:,2]=-.25
        back[:,1]=.6+(ring[:,1]-.6)*.92
        backs.append(back)
        for a,b,c,d in zip(ring,ring[1:],back,back[1:]):
            add("Baggage hold jamb",quad(a,b,d,c),"fuselage",color=shade)
    for i in (0,-1):
        add("Baggage hold sill" if i==0 else "Baggage hold header",
            quad(rings[0][i],rings[1][i],backs[1][i],backs[0][i]),"fuselage",color=shade)
    add("Baggage hold lining",quad(backs[0][0],backs[1][0],backs[1][-1],backs[0][-1]),"fuselage",color=shade)


def build(source):
    folder = source/"Models"
    objects = source_meshes(folder/"ATR72-500.ac")
    anims = ET.parse(folder/"ATR72-500.xml").findall("animation")
    # Remove the ground tail prop for dimensional calibration. Set all six tyres on the apron.
    airframe = np.vstack([v for p,_,v in objects if p[-1]!="tailsupport"])
    low,high = airframe[:,:3].min(0),airframe[:,:3].max(0)
    scale = np.array([-LENGTH,HEIGHT,-SPAN])/(high-low)*12/LENGTH
    origin = (low+high)/2
    origin[1] = low[1]

    def pos(p):
        return (np.asarray(p)-origin)*scale

    parts = {k:[] for k in ("fuselage","cockpit","windshield","wing","wingtip","engine","hstab","vstab","gear")}
    hinges = {}
    anchors = defaultdict(list)
    raw_entries=[]

    def joint(name,channel,part,pivot,axis,degrees,parent=None,**extra):
        direction = np.asarray(axis)*scale
        spec = dict(id=name,channel=channel,part=part,pv=pos(pivot).tolist(),
                    ax=(direction/np.linalg.norm(direction)).tolist(),angle=math.radians(degrees),e=[],**extra)
        if parent:
            assert parent in hinges
            spec["parent"]=parent
        hinges[name]=spec
        return name

    def add(name,points,part,hinge=None,tex=None,color=(1,1,1,1)):
        raw_entries.append((name,points,part,hinge,tex,color))
        anchors[part].append(points[:,:3])

    def source_axis(name,prop):
        a = next(a for a in anims if name in [o.text for o in a.findall("object-name")]
                 and prop in a.findtext("property",""))
        def vec(node,suffix):
            x,y,z = (float(node.findtext(c+suffix,0)) for c in "xyz")
            return np.array([x,z,-y])
        axis = a.find("axis")
        if axis.find("x1-m") is not None:
            p = vec(axis,"1-m")
            return p,vec(axis,"2-m")-p
        return vec(a.find("center"),"-m"),vec(axis,"")

    # All axes below use the same right-handed AC frame as the geometry.
    wheel_floor = {p[-1]:v[:,1].min() for p,_,v in objects if p[-1].endswith(".wheels")}
    nose_drop = low[1]-wheel_floor["ngear.wheels"]
    pod=next(v for path,tex,v in objects if path==("fuselage","bellyfairing"))
    hull=next(v for path,tex,v in objects if path==("fuselage","fuselage"))
    bay_skin=np.vstack((pod,hull))
    shoulder_angle=math.radians(110)
    bay_front,bay_back=-1.24,.27
    paths = {}
    # Set the loaded main axle station from the 10.77 m published wheelbase.
    main_dx = 10.77/(abs(scale[0])*LENGTH/12) - (0.0399+11.202)
    for tag,side in (("l",1),("r",-1)):
        idx = "0" if side==1 else "1"
        rotor = tag+"prop"
        axis_point,_ = source_axis(rotor+"1","prop_rpm")
        axis_point[0] = -3.9254
        # The donor disc is undersize. Fit the independent blades about the published axes.
        target = axis_point.copy()
        target[2] = side*4.05/(abs(scale[2])*LENGTH/12)
        blade_points = np.vstack([v for path,_,v in objects if path[-1].startswith(rotor)])
        physical = abs(scale[1:])*LENGTH/12
        radius = np.linalg.norm((blade_points[:,1:3]-axis_point[1:])*physical,axis=1).max()
        factor = 1.965/radius
        def fit(points):
            return target[1:]+(points-axis_point[1:])*factor
        joint(rotor,"rotor","engine",target,(1,0,0),0,rpm=-165,**({"brakeChannel":"propbrake"} if tag=="r" else {}))
        for path,_,v in objects:
            n = path[-1]
            if n.startswith(rotor):
                v[:,1:3]=fit(v[:,1:3])
                p,ax=source_axis(n,"prop_pitch")
                p[1:]=fit(p[1:])
                paths[n]=joint(n+"-pitch","pitch","engine",p,ax,-65,rotor)
            elif n=="nosecone"+idx:
                v[:,2]+=target[2]-axis_point[2]
                paths[n]=rotor
        for surface,prop,ch,pid,deg in [("aileron","flight/aileron","ailerons","wing",14),
                                         ("elevator","flight/elevator","elevators","hstab",23*side)]:
            n=surface+idx
            curve = {"motion":[[-1,-1],[0,0],[1,13/23]]} if ch=="elevators" else {}
            paths[n]=joint(n,ch,pid,*source_axis(n,prop),deg,**curve)
        for inner in ("inner","outer"):
            n="flap."+inner+idx
            paths[n]=joint(n,"flaps","wing",*source_axis(n,"flap-pos"),33)
            # The external flap brackets move with their flap. The forward fairing stays on the wing.
            paths["flapb."+inner+idx]=n
        g=tag+"gear"
        paths[g]=joint(g,"gear","gear",(-.25+main_dx,-.425,side*1.72),(1,0,0),side*100,
                       motion=[[0,0],[.12,0],[.83,1],[1,1]])
        wheel=g+".wheels"
        axle,axis=source_axis(wheel,"rollspeed")
        axle[0]+=main_dx
        paths[wheel]=joint(wheel,"wheels","gear",axle,axis,360,g)
        name=g+"door"
        # Use intact pod sections fore and aft of the wheel opening. Skin,
        # doors and jambs share their curved boundaries even at a grazing angle.
        angles=np.r_[0,.20,np.linspace(.26,math.pi/2,38)]
        fore=pod_section(pod,bay_front,side,angles)
        rear=pod_section(pod,bay_back,side,angles)
        pin=(fore[-1,:3]+rear[-1,:3])/2
        pin[2]+=.024*side
        paths[name]=joint(name,"gear","gear",pin,rear[-1,:3]-fore[-1,:3],-108*side,
                          motion=[[0,1],[.84,1],[1,0]])
        def strip(start,end):
            return np.vstack([[a,b,d,a,d,c] for a,c,b,d in zip(start,start[1:],end,end[1:])])
        add(g+" fixed keel",strip(fore[:2],rear[:2]),"gear",tex="ATR72-pax.png")
        add(name,strip(fore[1:],rear[1:]),"gear",name,color=(.94,.95,.96,1))
        # Bridge the pod into the intact pressure shell above the bay. Keeping
        # only the old pod here leaves a slot between its crown and the fuselage.
        shoulders=np.linspace(math.pi/2,shoulder_angle,35)
        shoulder=[pod_section(bay_skin,x,side,shoulders) for x in np.linspace(bay_front,bay_back,7)]
        shoulder_mesh=np.vstack([strip(a,b) for a,b in zip(shoulder,shoulder[1:])])
        add(g+" bay shoulder",shoulder_mesh,"fuselage",color=(.97,.97,.97,1))
        for rim in (fore[1:,:3],rear[1:,:3]):
            top=rim.copy()
            top[:,1]=.17
            top[:,2]=np.linspace(rim[0,2],1.60*side,len(rim))
            wall=np.vstack([quad(a,b,d,c) for a,b,c,d in zip(rim,rim[1:],top,top[1:])])
            add(g+" bay end",wall,"gear",color=(.26,.28,.29,1))
        add(g+" bay roof",quad((bay_front,.17,fore[1,2]),(bay_back,.17,rear[1,2]),
                              (bay_back,.17,1.60*side),(bay_front,.17,1.60*side)),"gear",color=(.26,.28,.29,1))
    paths["rudder"]=joint("rudder","rudder","vstab",*source_axis("rudder","flight/rudder"),-27)
    paths["rudder.glass"]="rudder"
    p,ax=source_axis("ngear","position-norm")
    p[0]+=.16
    paths["ngear"]=joint("ngear","gear","gear",p,ax,104,
                         motion=[[0,0],[.18,0],[.8,1],[1,1]])
    paths["ngear.steer"]=joint("ngear.steer","steer","gear",*source_axis("ngear","steering"),60,"ngear")
    p,ax=source_axis("ngear.wheels","rollspeed")
    p[1]+=nose_drop
    paths["ngear.wheels"]=joint("ngear.wheels","wheels","gear",p,ax,360,"ngear.steer")
    for side,sign in [("l",1),("r",-1)]:
        for end in ("f","r"):
            n="ngeardr."+side+end
            motion=[[0,0],[.16,1],[.82,1],[1,0]] if end=="f" else [[0,1],[.82,1],[1,0]]
            paths[n]=joint(n,"gear","gear",*source_axis(n,"position-norm"),sign*(90 if end=="f" else 70),motion=motion)
    paths["cargodr"]=joint("cargo-door","cargo","fuselage",(-8.8569,1.657,.589),(2.2752,0,.0061),-102)
    stairs=joint("airstair","stairs","fuselage",(7.47,-.20,1.20),(1,0,0),142)
    for side,idx in ((1,"0"),(-1,"1")):
        for z in (3.01,5.17,7.18,9.055):
            h=1.42+.014*(z-3)
            name=f"track-{idx}-{z}"
            flap="flap."+("inner" if z<4 else "outer")+idx
            add(name+" forward",fairing([(-.67,.012),(-.46,.11),(-.17,.15),(-.085,.145)],h,z*side),"wing")
            add(name+" aft",fairing([(-.015,.14),(.22,.14),(.70,.08),(.89,.008)],h,z*side),"wing",flap)
    for path,tex,v in objects:
        n=path[-1]
        pid="fuselage"
        hinge=next((paths[k] for k in reversed(path) if k in paths),None)
        if "geardoor" in n or n=="maingearbay":
            continue
        if path==("fuselage","bellyfairing") or path==("fuselage","fuselage"):
            for side in (-1,1):
                # Replace the combined lower hull and pod up to the upper seam.
                _,v=separate(v,[lambda p:p[0]-bay_front,lambda p:bay_back-p[0],
                                 lambda p:-.28-side*p[2]/math.tan(shoulder_angle)-p[1],
                                 lambda p:side*p[2]])
        if path==("fuselage","bellyfairing"):
            # The donor fairing is double-walled where it meets the pressure
            # shell. Only its buried, inward-facing wall crosses the folded struts.
            tris=v.reshape(-1,3,5)
            normal=np.cross(tris[:,1,:3]-tris[:,0,:3],tris[:,2,:3]-tris[:,0,:3])
            inner=normal[:,2]*tris[:,:,2].mean(axis=1)<0
            _,rest=separate(tris[inner].reshape(-1,5),[lambda p:p[0]-bay_front,
                            lambda p:bay_back-p[0],lambda p:.17-p[1]])
            v=np.vstack((tris[~inner].reshape(-1,5),rest))
        if n=="cargodr": baggage_liner(v,add)
        if path[0] in ("lgear","rgear"):
            v[:,0]+=main_dx
        if n.startswith("flapb."):
            continue  # replaced by separate fixed/moving, capped fairing shells above
        if n=="wing" and path[0].startswith(("wing.inner","wing.middle")):
            tris=v.reshape(-1,3,5)
            zs=np.abs(tris[:,:,2])
            bracket=np.zeros(len(tris),bool)
            for centre in (3.01,5.17,7.18,9.055):
                bracket |= (abs(zs-centre)<.055).all(axis=1) & (tris[:,:,0]>-.27).all(axis=1)
            v=tris[~bracket].reshape(-1,5)
        if n=="wing" and path[0].startswith("wing.middle"):
            # Cut only the upper skin. The spoiler stows flush in the resulting opening.
            triangles=v.reshape(-1,3,5)
            normals=np.cross(triangles[:,1,:3]-triangles[:,0,:3],triangles[:,2,:3]-triangles[:,0,:3])
            top=normals[:,1]>0
            panel,rest=separate(triangles[top].reshape(-1,5),[lambda p:abs(p[2])-6.2,
                              lambda p:8.85-abs(p[2]),lambda p:p[0]+.76,lambda p:-.30-p[0]])
            assert len(panel)
            v=np.vstack([rest,triangles[~top].reshape(-1,5)])
            # Fit both ends of the hinge to the local wing crown.
            leading=panel[abs(panel[:,0]+.76)<1e-5]
            p=leading[leading[:,2].argmin(),:3]; q=leading[leading[:,2].argmax(),:3]
            curve=[[-1,1],[-2.5/14,0],[1,0]] if path[0].endswith("0") else [[-1,0],[2.5/14,0],[1,1]]
            h=joint("spoiler-"+path[0],"ailerons","wing",p,q-p,57,motion=curve)
            add("Roll spoiler",panel,"wing",h,tex)
        if path in (("fuselage","fuselage"),("fuselage","cylinder")):
            skin,v=separate(v,[lambda p:p[2]-.65,lambda p:p[0]-7.00,lambda p:7.90-p[0],
                               lambda p:p[1]+.20,lambda p:1.40-p[1]])
            if len(skin): add("Aft boarding door skin",skin,"fuselage",stairs,tex)
        if path[0]=="ngear":
            if n in ("ngear.wheels","ngear.comp"):
                if n=="ngear.comp":
                    v[:,1]+=nose_drop*(v[:,1].max()-v[:,1])/np.ptp(v[:,1])
                else:
                    v[:,1]+=nose_drop
                hinge=paths[n] if n=="ngear.wheels" else "ngear.steer"
        if n=="tailsupport":
            v[:,1]=-.06+(v[:,1]+.06)*(low[1]+.06)/(v[:,1].min()+.06)
            hinge=joint("tail-prop","tailprop","gear",(9.87,-.08,0),(0,0,1),0,visibleFrom=.5)
        # Trim tabs are part of the parent surface. Both mounting edges follow its local
        # trailing-edge sweep. Leave hinge and tip clearance throughout the trim arc.
        if n in ("aileron0","elevator0","elevator1","rudder"):
            vertical=n=="rudder"
            coord=1 if vertical else 2
            if n=="aileron0":
                lo,hi,x0,sweep,channel,angle,part=10.1,12.25,.55,-.033,"rolltrim",6.7,"wing"
            elif vertical:
                lo,hi,x0,sweep,channel,angle,part=2.1,3.8,12.81,.378,"yawtrim",16.7,"vstab"
            else:
                lo,hi,x0,sweep,channel,angle,part=.65,2.8,13.93,-.043,"pitchtrim",5,"hstab"
            def station(p): return abs(p[coord])
            def front(p): return p[0]-x0-sweep*(station(p)-lo)
            opening,v=separate(v,[lambda p:station(p)-lo,lambda p:hi-station(p),front])
            tab,_=separate(opening,[lambda p:station(p)-lo-.012,lambda p:hi-.012-station(p),
                                     lambda p:front(p)-.012])
            edge=opening[np.abs([front(p) for p in opening])<1e-5,:3]
            ends=[edge[abs(abs(edge[:,coord])-z)<1e-5].mean(0) for z in (lo,hi)]
            axis=ends[1]-ends[0]
            if not vertical and axis[2]<0: axis=-axis
            movement={"motion":[[-1,-1.5/5],[0,0],[1,1]]} if channel=="pitchtrim" else {}
            tabhinge=joint(n+"-trim",channel,part,ends[0],axis,angle,parent=hinge,**movement)
            add(n+" trim tab",tab,part,tabhinge,tex)
        if n=="windshield":
            pid,tex="windshield",None
        elif n=="hstab": pid="hstab"
        elif n=="vstab": pid="vstab"
        elif n=="wingroot": pid="wing"
        elif n.startswith("nav") or "wing.outer" in path[0]: pid="wingtip"
        elif path[0].startswith("wing"):
            pid="engine" if n=="cylinder" or n.startswith("engine") else "wing"
        elif n=="maingearbay": pid="gear"
        elif n=="cylinder" and v[:,0].mean() < -11 and v[:,1].mean()>.7: pid="cockpit"
        if hinge: pid=hinges[hinge]["part"]
        color=(.045,.095,.13,1) if n=="windshield" else (1,1,1,1)
        add("/".join(path),v,pid,hinge,tex,color)

    # Recesses behind the two open doors, plus inward-facing built-in stair treads.
    for name,x0,x1,y0,y1 in (("Vestibule",7,7.9,-.20,1.40),):
        shade=(.18,.20,.22,1)
        for y in (y0,y1):
            add(name+" deck",quad((x0,y,1.20),(x1,y,1.2),(x1,y,-.7),(x0,y,-.7)),"fuselage",color=shade)
        for x in (x0,x1):
            add(name+" side",quad((x,y0,1.2),(x,y1,1.2),(x,y1,-.7),(x,y0,-.7)),"fuselage",color=shade)
        add(name+" lining",quad((x0,y0,-.7),(x1,y0,-.7),(x1,y1,-.7),(x0,y1,-.7)),"fuselage",color=shade)
    for i in range(6):
        y=-.13+.273*i
        z=1.1-.12*(i/5)**2
        add("Airstair tread",quad((7.05,y,z),(7.85,y,z),(7.85,y+.13,z-.16),(7.05,y+.13,z-.16)),
            "fuselage",stairs,color=(.25,.29,.32,1))
    # Inset five-display -600 panel behind the cockpit glazing; dark matte coaming.
    add("Glare shield",quad((-11.58,.86,-.87),(-11.58,.86,.87),(-10.94,.88,.99),(-10.94,.88,-.99)),"cockpit",color=(.06,.07,.08,1))
    for z in np.linspace(-.68,.68,5):
        add("LCD "+str(round(z,2)),quad((-11.07,.85,z-.145),(-11.07,.85,z+.145),
            (-10.97,.59,z+.145),(-10.97,.59,z-.145)),"cockpit",color=(.055,.14,.19,1))
    # The donor skins interpenetrate at the horn balances. Mill only the adjoining
    # fixed skin, in stations, so all UVs and the outer ends of the wing are retained.
    relief=defaultdict(list)
    for name,v,part,hinge,tex,color in raw_entries:
        if not hinge: continue
        channel=hinges[hinge]["channel"]
        if channel=="ailerons":
            target=[name.split("/")[0]+"/wing"] if "aileron" in name else [hinge.removeprefix("spoiler-")+"/wing"]
            station=2
        elif channel=="elevators": target,station=["hstab"],2
        elif channel=="rudder": target,station=["hstab","vstab"],1
        elif channel=="cargo": target,station=["fuselage/fuselage","Baggage hold header","Baggage hold sill","Baggage hold jamb"],0
        elif channel=="stairs":
            target,station=["fuselage/fuselage","Vestibule deck","Vestibule side"],1
        else: continue
        tools=list(moving_envelopes(v,hinges[hinge],pos,origin,scale,station))
        for dest in target: relief[dest].extend(tools)
        if channel=="rudder":
            for elevator in ("elevator0","elevator1"):
                relief[elevator].extend(moving_envelopes(v,hinges[hinge],pos,origin,scale,1,hinges[elevator]))
    for name,v,part,hinge,tex,color in raw_entries:
        for normals,limits in relief.get(name,[]):
            v=cut_relief(v,normals,limits)
            if not len(v):break
        if len(v):
            (hinges[hinge]["e"] if hinge else parts[part]).append(entry(name,v,tex,color,pos))

    labels = {
        "flaps":("後緣襟翼","Trailing-edge flaps","後縁フラップ"),
        "ailerons":("副翼與滾轉擾流板","Ailerons and roll spoilers","エルロン・ロールスポイラー"),"elevators":("升降舵","Elevators","エレベーター"),
        "rudder":("方向舵","Rudder","方向舵"),"gear":("起落架與艙門","Landing gear and doors","降着装置と脚扉"),
        "steer":("前輪轉向","Nosewheel steering","前輪操向"),"wheels":("機輪旋轉","Wheel rotation","車輪回転"),
        "rolltrim":("副翼配平","Aileron trim","エルロントリム"),
        "pitchtrim":("升降舵配平","Elevator trim","エレベータートリム"),
        "yawtrim":("方向舵配平","Rudder trim","ラダートリム"),
        "propbrake":("右發螺旋槳煞車","Right propeller brake","右プロペラブレーキ"),
        "pitch":("螺旋槳變距／順槳","Propeller pitch / feather","プロペラピッチ・フェザー"),
        "cargo":("前貨艙門","Forward baggage door","前方貨物扉"),"tailprop":("地面尾撐","Ground tail prop","地上用テールプロップ"),
        "stairs":("後登機門與內建舷梯","Aft passenger airstair","後部搭乗扉・内蔵階段")}
    assert all(anchors[k] for k in parts)
    controls=[dict(id=k,label=dict(zip(("zh","en","ja"),v)),min=-1 if k in
              ("ailerons","elevators","rudder","steer","rolltrim","pitchtrim","yawtrim") else 0,max=1,step=1 if k in ("tailprop","propbrake") else .01) for k,v in labels.items()]
    anchor={k:pos(np.vstack(v).mean(0)).tolist() for k,v in anchors.items()}
    for k,p in dict(wing=(-.7,1.93,7),wingtip=(-.55,1.94,13),engine=(-3.84,1.52,4.05),
                    gear=(.04,-1.30,2),hstab=(13,5.15,2.6)).items(): anchor[k]=pos(p).tolist()
    model=dict(meta=dict(model="atr72",format=2,takeoffFlaps=15/33,wheelRadius=.39*12/LENGTH,
                         source="FlightGear ATR72 (GPL-3.0) / SKY ARCHIVE ATR 72-600 adaptation"),
               texture="assets/atr72-airframe.jpg",parts=parts,surfaces=list(hinges.values()),anchors=anchor,controls=controls)
    atlas(folder)
    (ROOT/"models/atr72.json").write_text(json.dumps(model,ensure_ascii=False,separators=(",",":")),encoding="utf8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    build(parser.parse_args().source)
