"""Rebuild A350-900 moving parts from the named FR24 meshes and original gear.

Input: models_src/a359.glb from Flightradar24/fr24-3d-models (GPL-2.0).
Airbus A350 Aircraft Characteristics, sections 2-14 and 7-2 (standard -900 tyres).
Coordinates: nose +X, up +Y, starboard +Z. Joint angles are display approximations.
"""
import json
import math
import re
from collections import defaultdict
from pathlib import Path

import numpy as np

import add_a321_gear as gear
from convert_fr24 import convert

ROOT = Path(__file__).resolve().parents[1]
SCALE = 12 / 66.8
CLEARANCE = .19
MAIN_RADIUS = .700 * SCALE
LEG = [[0,0],[.24,0],[.78,1],[1,1]]
DOOR = [[0,0],[.21,1],[.80,1],[1,0]]


def joint(name, part, channel, pivot, axis, degrees, entries, **extras):
    return dict(id=name, part=part, channel=channel, pv=list(map(float,pivot)), ax=list(map(float,axis)),
                angle=math.radians(degrees), e=entries, **extras)


def generated():
    entries = [dict(gear.encode(v,f,c),name=n) for n,v,f,c in gear.MESHES]
    gear.MESHES.clear()
    return entries


def bay_liners():
    liners=[]
    for side in (-1,1):
        verts=[(x,y,side*z) for x in (-.314,.364) for z in (.145,.555) for y in (.465,.985)]
        faces=[(1,3,7,5),(0,1,5,4),(0,2,3,1),(4,5,7,6)]
        liners.append(dict(gear.encode(verts,faces,[.23,.26,.27,1]),name="Main wheel well lining"))
    return liners


def undercarriage():
    surfaces = []
    for tag, x, z in (("nose",5.20,0),("port",.055,-.954),("starboard",.055,.954)):
        nose = tag == "nose"
        r = .525*SCALE if nose else MAIN_RADIUS
        top = .645 if nose else .79
        pivot = [x-.105 if nose else x,top,z]
        leg = tag+"-strut"
        axle_parent = leg
        gear.cylinder("Oleo barrel",pivot,(x,r+.17,z),.038 if nose else .048,gear.STEEL)
        gear.cylinder("Polished piston",(x,r+.21,z),(x,r,z),.028 if nose else .035,gear.PISTON)
        gear.cylinder("Folding brace",(x-.20,top-.08,z),(x,r+.20,z),.018,gear.STEEL)
        gear.cylinder("Torque link upper",(x,r+.22,z),(x-.068,r+.12,z),.012,gear.STEEL)
        gear.cylinder("Torque link lower",(x-.068,r+.12,z),(x,r+.025,z),.012,gear.STEEL)
        surfaces.append(joint(leg,"gear","gear",pivot,[0,0,1] if nose else [1,0,0],
                              90 if nose else math.copysign(87,z),generated(),motion=LEG))
        if nose:
            axle_parent = "nose-steer"
            surfaces.append(joint(axle_parent,"gear","steer",[x,r+.14,z],[0,1,0],58,[],parent=leg))
        else:
            gear.cylinder("Tandem bogie beam",(x-.18,r,z),(x+.18,r,z),.04,gear.STEEL)
        axle_host = surfaces[-1]
        half_track = .063 if nose else .106
        width = (.395 if nose else .530)*SCALE
        for n,dx in enumerate((0,) if nose else (-.166,.166)):
            gear.cylinder("Axle",(x+dx,r,z-half_track),(x+dx,r,z+half_track),.026,gear.STEEL)
            axle_host["e"].extend(generated())
            for side in (-1,1):
                wz = z+side*half_track
                gear.tire("Wheel",x+dx,r,wz,r,width)
                # Off-centre valve makes slow wheel rotation visible.
                yy = r*1.33
                gear.cylinder("Valve",(x+dx,yy,wz+side*width*.50),
                              (x+dx,yy,wz+side*width*.54),.004,gear.RUBBER)
                surfaces.append(joint(f"{tag}-wheel-{n}-{side}","gear","wheels",
                    [x+dx,r,wz],[0,0,1],-1080*MAIN_RADIUS/r,generated(),parent=axle_parent))
    return surfaces


def hinge(points, coord=2, trailing=False):
    """Longest forward hull edge (aft for slats), ignoring oblique end caps."""
    side = -1 if trailing else 1
    outline = []
    for v in sorted(points,key=lambda p:(p[coord],-side*p[0])):
        if outline and v[coord]==outline[-1][coord]: continue
        while len(outline)>=2:
            a,b=outline[-2:]
            if side*((b[0]-a[0])*(v[coord]-b[coord])-(v[0]-b[0])*(b[coord]-a[coord]))>0: break
            outline.pop()
        outline.append(v)
    a,b=max(zip(outline,outline[1:]),key=lambda pair:pair[1][coord]-pair[0][coord])
    return a,(b-a)/np.linalg.norm(b-a)


def open_bays(prim,bake):
    """Trim the two blind recesses behind the original closed main doors.

    Clip triangles at the aperture, interpolating the source positions and UVs.
    Retain lining outside each recess and add vertical walls and a higher ceiling.
    """
    positions=prim["pos"]
    uv=prim["uv"]
    attrs=np.column_stack((bake(positions),positions,uv)) if uv is not None else np.column_stack((bake(positions),positions))
    triangles=attrs[prim["idx"].reshape(-1,3)]
    kept=[]
    for side in (-1,1):
        z0,z1=sorted((side*.145,side*.555))
        lower=np.array([-.314,.406,z0])
        upper=np.array([.364,.985,z1])
        inside=(triangles[:,:,:3].max(1)>=lower).all(1)&(triangles[:,:,:3].min(1)<=upper).all(1)
        kept=list(triangles[~inside])
        for triangle in triangles[inside]:
            polygon=list(triangle)
            for axis,bound,direction in [(i,limit,sign) for i in range(3) for limit,sign in ((lower[i],1),(upper[i],-1))]:
                if not polygon: break
                distances=[(vertex[axis]-bound)*direction for vertex in polygon]
                if min(distances)>=0: continue
                outside=[]; remainder=[]
                for a,b in zip(polygon,polygon[1:]+polygon[:1]):
                    da,db=(a[axis]-bound)*direction,(b[axis]-bound)*direction
                    (remainder if da>=0 else outside).append(a)
                    if (da<0<db) or (db<0<da):
                        cut=a+(b-a)*(da/(da-db))
                        outside.append(cut); remainder.append(cut)
                    elif da==0: outside.append(a)
                kept.extend(np.array([outside[0],outside[i],outside[i+1]]) for i in range(1,len(outside)-1))
                polygon=remainder
        triangles=np.asarray(kept)
    area=np.cross(triangles[:,1,:3]-triangles[:,0,:3],triangles[:,2,:3]-triangles[:,0,:3])
    triangles=triangles[np.linalg.norm(area,axis=1)>1.e-11]
    flat=triangles.reshape(-1,attrs.shape[1])
    return dict(prim,pos=flat[:,3:6],uv=flat[:,6:] if uv is not None else None,idx=np.arange(len(flat)))


def separate_track_fairings(groups,bake,encode):
    """Split the stock fairings at the six track stations, retaining both textured halves."""
    tails = []
    noses = []
    for part, prims in groups.items():
        keep = []
        for prim in prims:
            node = prim["node"]
            vertices = bake(prim["pos"])
            if node in {"right_main_door_001", "right_main_door_004"}:
                # These two source nodes contain only the inner track noses.
                noses.append(prim)
            elif node in {"wing_left_2", "wing_right_2"}:
                triangles = prim["idx"].reshape(-1,3)
                span = abs(vertices[triangles,2])
                rest = np.ones(len(triangles),dtype=bool)
                for station in (2.291,3.113):
                    mask = (abs(span-station)<.062).all(axis=1)
                    assert mask.sum()==224
                    used,local=np.unique(triangles[mask].ravel(),return_inverse=True)
                    noses.append(dict(prim,pos=prim["pos"][used],idx=local.ravel(),
                                      uv=prim["uv"][used] if prim["uv"] is not None else None))
                    rest &= ~mask
                keep.append(dict(prim,idx=triangles[rest].ravel()))
            elif re.fullmatch(r"flap(?:[5-9]|10)",node):
                tails.append(prim)
            else:
                keep.append(prim)
        groups[part] = keep

    def span_center(prim):
        return bake(prim["pos"][prim["idx"]])[:,2].mean()

    fixed = []
    hinges = []
    assert len(noses)==len(tails)==6
    for i,(nose,tail) in enumerate(zip(sorted(noses,key=span_center),sorted(tails,key=span_center))):
        assert abs(span_center(nose)-span_center(tail))<.015
        front = bake(nose["pos"][nose["idx"]])
        aft = bake(tail["pos"][tail["idx"]])
        # The original rounded lips overlap. Shorten them to leave a hinge seam.
        split = (front[:,0].min()+aft[:,0].max())/2
        # Fit the roof to the underside at each span station. Preserve the nose's
        # forward attachment and the original lower silhouette of both halves.
        roof_drop = (.018,.003,.034,.034,.003,.018)[i]
        for prim,points,is_aft in ((nose,front,False),(tail,aft,True)):
            lo,hi = points.min(0),points.max(0)
            source = prim["pos"].copy()
            v = bake(source)
            taper = 1 if is_aft else np.clip((hi[0]-v[:,0])/.15,0,1)
            roof = (v[:,1]-lo[1])/(hi[1]-lo[1])
            # bake() uses one uniform scale and retains the original vertical axis.
            source[:,1] -= roof_drop*taper*roof*(np.ptp(source[:,1])/(hi[1]-lo[1]))
            entries = encode([dict(prim,pos=source)])[0]
            start,end = (lo[0],split-.001) if is_aft else (split+.001,hi[0])
            for entry in entries:
                entry["qo"][0] = float(start)
                entry["qs"][0] *= float((end-start)/(hi[0]-lo[0]))
                entry["name"] = f"Track {'aft' if is_aft else 'fixed'} {i+1}"
            if is_aft:
                hinges.append(joint(f"track-aft-{i+1}","wing","flaps",
                                    [split,lo[1],span_center(tail)],[0,0,1],36,entries))
            else:
                fixed.extend(entries)
    return fixed,hinges


def rig(groups,bake,encode,fixed_tracks):
    noses,surfaces = separate_track_fairings(groups,bake,encode)
    fixed_tracks.extend(noses)
    moving=defaultdict(list)
    reassigned=defaultdict(list)
    for part in list(groups):
        fixed=[]
        for p in groups[part]:
            node=p["node"]
            if node in ("Cube_005","Cube_014"):
                fixed.append(open_bays(p,bake))
            elif node=="Fuselage_002":
                reassigned["vstab"].append(p)
            elif re.fullmatch(r"aileron\d+|flap\d+|slat.*|sb\d+|elevator_\d|rudder|hstab.*|"
                              r"(?:fan2?|cone)_eng\d|eng_reverser|.*main_door.*|lgdoor.*|Nacelle",node):
                moving[node].append(p)
            else:
                fixed.append(p)
        if fixed: groups[part]=fixed
        else: del groups[part]
    for part,prims in reassigned.items():
        groups.setdefault(part,[]).extend(prims)
    for node,prims in sorted(moving.items(),key=lambda pair: not pair[0].startswith("hstab")):
        p=np.vstack([bake(item["pos"]) for item in prims])
        lo,hi=p.min(0),p.max(0)
        center=(lo+hi)/2
        sign=1 if center[2]>0 else -1
        if node=="Nacelle":
            # Retain the front intake ring and duct. Use the existing shell tessellation
            # to separate the four fan-cowl leaves, preserving the original texture UVs.
            for prim in prims:
                triangles=prim["idx"].reshape(-1,3)
                vertices=bake(prim["pos"])
                centers=vertices[triangles].mean(axis=1)
                x,y,z=centers.T
                spindle=np.sign(z)*1.86
                radial=np.hypot(z-spindle,y-(.353+CLEARANCE))
                shell=(x<1.76)&(radial>.286)
                subsets=[(~shell,None)]
                for engine in (-1,1):
                    for half in (-1,1):
                        subsets.append((shell&(z*engine>0)&((z-spindle)*half>=0 if half==1 else (z-spindle)*half>0),
                                        (engine,half)))
                assert sum(mask.sum() for mask,_ in subsets)==len(triangles)
                for mask,key in subsets:
                    if not mask.any(): continue
                    indices=triangles[mask].ravel()
                    used,local=np.unique(indices,return_inverse=True)
                    subset=dict(prim,idx=local,pos=prim["pos"][used],
                                uv=None if prim["uv"] is None else prim["uv"][used])
                    if key is None:
                        groups.setdefault("engine",[]).append(subset)
                    else:
                        engine,half=key
                        surfaces.append(joint(f"cowl-{engine}-{half}","engine","fan_cowl",
                            [1.60,.688+CLEARANCE,engine*1.86],[1,0,0],-half*45,encode([subset])[0]))
            continue
        entries=encode(prims)[0]
        for e in entries: e["name"]=node
        if node.startswith("hstab"):
            s=joint(f"trim-{sign}","hstab","trim",[-4.94,1.10+CLEARANCE,0],[0,0,1],7,entries)
        elif node.startswith(("fan","cone_eng")):
            # One shaft per engine so both blade layers and spinner share a centre.
            rotor=next((s for s in surfaces if s["id"]==f"rotor-{sign}"),None)
            if rotor:
                rotor["e"].extend(entries)
                continue
            s=joint(f"rotor-{sign}","engine","engine-speed",[1.84,.359+CLEARANCE,sign*1.86],
                    [1,0,0],0,entries,rpm=640)
        elif node=="eng_reverser":
            for e in entries: e["slide"]=[-.17,0,0]
            s=joint(node,"engine","reverse",center,[1,0,0],0,entries)
        elif "door" in node:
            outer=hi[2] if sign>0 else lo[2]
            edge=p[abs(p[:,2]-outer)<.015].mean(0)
            small=node.endswith("front_2") or "main_door_2" in node
            motion=[[0,1],[.8,1],[1,0]] if small else DOOR
            axis=[1,0,0]
            opening=-sign*90
            if "main_door_3" in node:
                inner=lo[2] if sign>0 else hi[2]
                edge=p[abs(p[:,2]-inner)<.015].mean(0)
                opening=sign*94
            elif node.startswith("lgdoor"):
                # Nose bay tapers in plan and climbs toward the radome.
                ends=[]
                for x in (lo[0],hi[0]):
                    section=p[abs(p[:,0]-x)<.04]
                    ends.append(section[(section[:,2]*sign).argmax()])
                edge=ends[0]
                axis=ends[1]-edge
                opening=-sign*105
            s=joint(node,"gear","gear",edge,axis,opening,entries,motion=motion)
        elif node=="rudder":
            pv,ax=hinge(p,1)
            s=joint(node,"vstab","rudder",pv,ax,25,entries)
        else:
            slat=node.startswith("slat")
            pv,ax=hinge(p,trailing=slat)
            if node.startswith("elevator"):
                s=joint(node,"hstab","elevators",pv,ax,-22,entries,parent=f"trim-{sign}")
            elif node.startswith("sb"):
                s=joint(node,"wing","spoilers",pv,ax,-43,entries)
            elif node.startswith("aileron"):
                s=joint(node,"wing","ailerons",pv,ax,-sign*22,entries)
            else:
                if not slat:
                    pv=pv+np.array([-.135,-.12,0])  # Underwing track pivot.
                for e in entries: e["slide"]=[.069,-.027,0] if slat else [-.075,0,0]
                s=joint(node,"wing","slats" if slat else "flaps",pv,ax,-19 if slat else 30,entries)
        surfaces.append(s)
    surfaces.extend(undercarriage())
    labels=[
        ("flaps","後緣襟翼","Trailing-edge flaps","後縁フラップ"),
        ("slats","前緣縫翼","Leading-edge slats","前縁スラット"),
        ("spoilers","擾流板","Spoilers","スポイラー"),("ailerons","副翼","Ailerons","エルロン"),
        ("elevators","升降舵","Elevators","エレベーター"),("trim","水平安定面配平","Stabilizer trim","水平安定板トリム"),
        ("rudder","方向舵","Rudder","ラダー"),("gear","起落架收放","Landing gear","脚の格納"),
        ("steer","前輪轉向","Nosewheel steering","前輪操向"),("wheels","機輪滾動","Wheel rotation","車輪の回転"),
        ("reverse","反推套筒","Reverser sleeves","逆推力スリーブ"),("fan_cowl","風扇整流罩","Fan cowls","ファンカウル")]
    controls=[dict(id=k,label=dict(zh=zh,en=en,ja=ja),min=-1 if k in ("ailerons","elevators","trim","rudder","steer") else 0,
                   max=1,step=.01) for k,zh,en,ja in labels]
    return surfaces,controls


if __name__=="__main__":
    path=ROOT/"models/a359.json"
    staging=path.with_suffix(".json.tmp")
    from functools import partial
    fixed_tracks=[]
    convert((ROOT/"models_src/a359.glb").as_posix(),str(staging),rig=partial(rig,fixed_tracks=fixed_tracks),clearance=CLEARANCE)
    model=json.loads(staging.read_bytes())
    model["parts"]["wing"].extend(fixed_tracks)
    model["parts"]["gear"].extend(bay_liners())
    model["meta"].update(wheelRadius=MAIN_RADIUS,wheelCycleTurns=3,source=model["meta"]["source"]+" + SKY ARCHIVE rig and landing gear")
    model["anchors"].update(gear=[.055,.2,.95],hstab=[-5.1,1.36,.87],vstab=[-5.31,2.29,0])
    motions=model["surfaces"]
    assert sum(s["channel"]=="wheels" for s in motions)==10
    assert sum(s["channel"]=="spoilers" for s in motions)==14
    assert sum("rpm" in s for s in motions)==2
    staging.write_text(json.dumps(model,separators=(",",":"),ensure_ascii=False),encoding="utf8")
    staging.replace(path)
