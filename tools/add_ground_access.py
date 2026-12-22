"""Fit service doors to older SKY ARCHIVE rigs, preserving original skins, UVs and animations.

Run after the airframe's normal build, with its matching JSON and .blend:
blender -b --python-exit-code 1 -P tools/add_ground_access.py -- a321n
Station dimensions are metres on the exhibition models; see models/blender/README.md.
"""
import base64
import json
import math
import os
import sys
import tempfile
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
LENGTH = dict(a321=44.51, a321n=44.51, a320n=37.57, a319n=33.84, a321xlr=44.51, a359=66.8, concorde=61.66,
              dreamlifter=71.68, atr72=27.166, atr72f=27.166, an225=84., c5m=75.3, c5a=75.3, c5b=75.3, c5c=75.3)
LABELS = {
    "reverse": ("反推裝置", "Thrust reversers", "逆推力装置"),
    "trim": ("水平尾翼配平", "Stabilizer trim", "水平安定板トリム"),
    "rudder": ("方向舵", "Rudder", "方向舵"),
    "elevators": ("升降舵", "Elevators", "昇降舵"),
    "ailerons": ("副翼", "Ailerons", "補助翼"),
    "flaps": ("襟翼", "Flaps", "フラップ"),
    "slats": ("前緣縫翼", "Slats", "前縁スラット"),
    "spoilers": ("擾流板", "Spoilers", "スポイラー"),
    "steer": ("前輪轉向", "Nosewheel steering", "前輪操向"),
    "wheels": ("機輪旋轉", "Wheel rotation", "車輪回転"),
    "cabin_doors": ("客艙與勤務門", "Cabin and service doors", "客室・サービス扉"),
    "crew_door": ("機組員入口", "Crew entry", "乗員用扉"),
    "service_door": ("後勤務門與行李艙入口", "Aft service and baggage access", "後部サービス扉・手荷物室入口"),
    "cargo_fwd": ("前貨艙門", "Forward hold door", "前方貨物扉"),
    "cargo_aft": ("後貨艙門", "Aft hold door", "後方貨物扉"),
    "bulk_door": ("散裝行李艙門", "Bulk hold door", "バルク貨物扉"),
    "fan_cowl": ("風扇整流罩", "Fan cowl doors", "ファンカウル"),
    "engine_access": ("引擎維修罩", "Engine access panels", "エンジン整備パネル"),
    "lower_hold": ("機腹行李艙門", "Ventral baggage door", "胴体下面の手荷物扉"),
}


def decode(e, scale):
    p = np.frombuffer(base64.b64decode(e["q"]), "<u2").reshape(-1,3)*e["qs"]+e["qo"]
    uv = (np.frombuffer(base64.b64decode(e["u"]), "<u2").reshape(-1,2)/65535
          if e.get("u") else np.zeros((len(p),2)))
    idx = np.frombuffer(base64.b64decode(e["i"]), "<u2" if e["iw"]==2 else "<u4")
    return np.column_stack((p/scale,uv))[idx].reshape(-1,3,5)


def encode(tris, template, scale):
    pts,idx=np.unique(tris.reshape(-1,5).round(8),axis=0,return_inverse=True)
    p=pts[:,:3]*scale
    lo=p.min(axis=0)
    step=np.maximum(np.ptp(p,axis=0)/65535,1e-10)
    def packed(a, dtype):
        return base64.b64encode(a.astype(dtype).tobytes()).decode()
    iw=2 if len(p)<=65536 else 4
    e=dict(template, qo=lo.tolist(),qs=step.tolist(),q=packed(np.rint((p-lo)/step),"<u2"),
           i=packed(idx,"<u2" if iw==2 else "<u4"),iw=iw)
    if template.get("u"):
        e["u"]=packed(np.rint(pts[:,3:]*65535),"<u2")
    return e


def partition(tris, boxes):
    """Clip a polygon soup to convex half-spaces; interpolate UVs at the shared seam."""
    outside=[]
    for dim,sign,limit in boxes:
        if not len(tris): break
        dist=sign*(tris[:,:,dim]-limit)
        inside=(dist>=-1e-8).all(axis=1)
        out=(dist<=1e-8).all(axis=1)&~inside
        if out.any(): outside.append(tris[out])
        pos=[]; neg=[]
        for tri,ds in zip(tris[~(inside|out)],dist[~(inside|out)]):
            for side,dst in ((1,pos),(-1,neg)):
                poly=[]
                for i,b in enumerate(tri):
                    a=tri[i-1]; da,db=ds[i-1]*side,ds[i]*side
                    if (da>0)!=(db>0): poly.append(a+(b-a)*da/(da-db))
                    if db>0: poly.append(b)
                for j in range(1,len(poly)-1):
                    t=np.array([poly[0],poly[j],poly[j+1]])
                    if np.linalg.norm(np.cross(t[1,:3]-t[0,:3],t[2,:3]-t[0,:3]))>1e-10:
                        dst.append(t)
        tris=np.concatenate([tris[inside],np.asarray(pos).reshape(-1,3,5)])
        if neg: outside.append(np.asarray(neg))
    return tris, np.concatenate(outside) if outside else np.empty((0,3,5))


def xyz(v):
    return Vector((v[0],-v[2],v[1]))


class Retrofit:
    def __init__(self, name):
        self.name=name
        self.length=LENGTH[name]
        self.scale=12/self.length
        self.units=self.scale if name=="a321" else 1.
        self.path=ROOT/f"models/{name}.json"
        self.source=Path(os.environ.get("SKY_GROUND_BASE",ROOT))
        self.model=json.loads((self.source/self.path.relative_to(ROOT)).read_text(encoding="utf8"))
        self.blend=ROOT/"models/blender"/(dict(a321="a321_gear",a321n="a321neo",a320n="a320neo",a319n="a319neo").get(name,name)+".blend")
        self.new_ids=set()

    def load(self):
        bpy.ops.wm.open_mainfile(filepath=str(self.source/self.blend.relative_to(ROOT)))
        self.scene=bpy.context.scene
        self.scene.frame_set(1)
        if self.name=="a321":
            self.restore_legacy_scene()
        self.bounds={}
        for ob in self.scene.objects:
            if ob.type!="MESH": continue
            coords=np.array([ob.matrix_world@Vector(p) for p in ob.bound_box])/self.units
            p=coords[:,[0,2,1]].copy(); p[:,2]*=-1
            self.bounds[ob]=np.array([p.min(0),p.max(0)])
        self.records=[]
        # Some converted aircraft attach the whole airframe to a kneeling pivot.
        for part in ("fuselage","cockpit","engine","hstab","vstab","wing"):
            holders=[(None,self.model["parts"].get(part,[]))]
            holders.extend((s["id"],s["e"]) for s in self.model["surfaces"]
                           if s.get("id")=="kneel-"+part)
            for parent,entries in holders:
                for index,e in enumerate(entries):
                    tri=decode(e,self.scale)
                    self.records.append(dict(part=part,parent=parent,holder=entries,entry=e,index=index,
                                             tri=tri,bounds=np.array([tri[:,:,:3].min((0,1)),tri[:,:,:3].max((0,1))])))

    def restore_legacy_scene(self):
        """The old A321 gear study kept the web geometry but omitted livery and wing motion."""
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"A321 livery.jpg"
            path.write_bytes(base64.b64decode(self.model["texture"].split(",",1)[1]))
            image=bpy.data.images.load(str(path))
            image.pack()
        material=bpy.data.materials.new("A321 livery")
        material.use_nodes=True
        tex=material.node_tree.nodes.new("ShaderNodeTexImage")
        tex.image=image
        shader=material.node_tree.nodes.get("Principled BSDF")
        material.node_tree.links.new(tex.outputs["Color"],shader.inputs["Base Color"])

        def apply_skin(ob,e):
            if not e.get("t") or not e.get("u"): return
            uv=np.frombuffer(base64.b64decode(e["u"]),"<u2").reshape(-1,2)/65535
            layer=ob.data.uv_layers.new()
            layer.data.foreach_set("uv",[v for loop in ob.data.loops for v in
                                         (uv[loop.vertex_index,0],1-uv[loop.vertex_index,1])])
            ob.data.materials[0]=material
        for part,es in self.model["parts"].items():
            for i,e in enumerate(es): apply_skin(self.scene.objects[f"{part}_{i}"],e)
        angles={"flap":.52,"slat":-.44,"spoiler":-.79,"aileron":.35}
        offsets={"flap":(-.22,-.05,0),"slat":(.10,-.05,0)}
        for i,s in enumerate(self.model["surfaces"]):
            if s.get("channel"): continue
            kind=s["t"]
            channel={"flap":"flaps","slat":"slats","aileron":"ailerons","spoiler":"spoilers"}[kind]
            s.update(id=f"legacy-{i}",part="wing",channel=channel,
                     angle=angles[kind]*(1 if kind=="aileron" else s["sd"]))
            self.control(channel)
            joint=bpy.data.objects.new(f"{kind} hinge {i}",None)
            self.scene.collection.objects.link(joint)
            origin=xyz(s["pv"])
            axis=xyz(s["ax"]).normalized()
            joint.location=origin
            joint.rotation_mode="AXIS_ANGLE"
            joint.rotation_axis_angle=(0,*axis)
            bpy.context.view_layer.update()
            if kind in offsets: s["travel"]=offsets[kind]
            for j,e in enumerate(s["e"]):
                ob=self.scene.objects[f"control_surface_{i}_{j}"]
                apply_skin(ob,e)
                ob.parent=joint
                ob.matrix_parent_inverse=joint.matrix_world.inverted()
            for frame,t in ((1,0),(61,1)):
                joint.location=origin+xyz(offsets.get(kind,(0,0,0)))*t
                joint.rotation_axis_angle=(angles[kind]*t*(1 if kind=="aileron" else s["sd"]),*axis)
                joint.keyframe_insert("location",frame=frame)
                joint.keyframe_insert("rotation_axis_angle",frame=frame)
        self.scene.frame_set(1)

    def object_for(self,r):
        if "ob" not in r:
            if self.name=="a321":
                # The original importer preserves unreferenced vertices in its
                # bounding boxes and uses the stable part/entry index as its name.
                r["ob"]=self.scene.objects[f"{r['part']}_{r['index']}"]
                return r["ob"]
            ob=min(self.bounds,key=lambda o: np.max(np.abs(self.bounds[o]-r["bounds"])))
            error=np.max(abs(self.bounds[ob]-r["bounds"]))
            assert error<.045,(self.name,r["part"],r["index"],ob.name,error)
            r["ob"]=ob
        return r["ob"]

    def geometry(self,name,tri,material,uv=False):
        pts,idx=np.unique(tri.reshape(-1,5).round(8),axis=0,return_inverse=True)
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata([xyz(p)*self.units for p in pts],[],idx.reshape(-1,3).tolist())
        mesh.materials.append(material)
        mesh.polygons.foreach_set("use_smooth",[True]*len(mesh.polygons))
        if uv:
            layer=mesh.uv_layers.new()
            layer.data.foreach_set("uv",[val for loop in mesh.loops for val in
                                       (pts[loop.vertex_index,3],1-pts[loop.vertex_index,4])])
        mesh.update()
        return mesh

    def control(self,channel):
        if channel in self.new_ids: return
        assert all(c["id"]!=channel for c in self.model["controls"]),channel
        lower=-1 if channel in ("steer","trim","elevators","rudder","ailerons") else 0
        self.model["controls"].append(dict(id=channel,label=dict(zip(("zh","en","ja"),LABELS[channel])),
                                           min=lower,max=1,step=.01))
        self.new_ids.add(channel)

    def hinge(self,key,channel,pivot,axis,degrees,part,parent,parent_ob):
        spec=dict(id=key,channel=channel,part=part,pv=(pivot*self.scale).tolist(),ax=axis,
                  angle=math.radians(degrees),e=[])
        if parent: spec["parent"]=parent
        self.model["surfaces"].append(spec)
        ob=bpy.data.objects.new(key,None)
        self.scene.collection.objects.link(ob)
        ob.parent=parent_ob
        if parent_ob: ob.matrix_parent_inverse=parent_ob.matrix_world.inverted()
        ob.location=xyz(pivot)*self.units
        ob.rotation_mode="AXIS_ANGLE"
        if channel: ob["channel"]=channel
        end=self.base_end
        motion=((1,0),(end,0),(end+24,1),(end+42,1),(end+66,0))
        if channel=="steer":
            motion=((1,0),(end,0),(end+12,-1),(end+36,1),(end+54,0))
        if channel=="wheels":
            motion=((1,0),(end,0),(end+54,1))
        if channel in ("trim","rudder","elevators","reverse"):
            motion=((1,0),(43,1),(61,0))
        if channel is None:
            spec["rpm"]=32
            ob["demo_rpm"]=32
            motion=((1,0),(61,32/self.scene.render.fps))
        for frame,t in motion:
            ob.rotation_axis_angle=(spec["angle"]*t,*xyz(axis))
            ob.keyframe_insert("rotation_axis_angle",frame=frame)
        bpy.context.view_layer.update()
        if channel: self.control(channel)
        return spec,ob

    def piece(self,name,tri,template,material,part,holder,parent):
        holder.append(encode(tri,dict(template,name=name),self.scale))
        ob=bpy.data.objects.new(name,self.geometry(name,tri,material,bool(template.get("u"))))
        self.scene.collection.objects.link(ob)
        ob["partId"]=part
        if parent:
            ob.parent=parent
            ob.matrix_parent_inverse=parent.matrix_world.inverted()
        return ob

    def door_arm(self,key,post,pin,spec,joint,part):
        # A horizontal link with rounded cross-section, between the two vertical pins.
        count=12
        pts=np.array([[p[0],p[1]+.022*math.cos(a),p[2]+.022*math.sin(a),0,0]
                      for p in (post,pin) for a in np.arange(count)*math.tau/count])
        faces=[]
        for j in range(count):
            k=(j+1)%count
            faces.extend(((j,k,k+count),(j,k+count,j+count)))
        for j in range(1,count-1):
            faces.extend(((0,j+1,j),(count,count+j,count+j+1)))
        color=[.30,.36,.41,1]
        steel=bpy.data.materials.get("Access hinge arm") or bpy.data.materials.new("Access hinge arm")
        steel.diffuse_color=color
        self.piece(key+" link",pts[faces],dict(c=color,t=0),steel,part,spec["e"],joint)

    def cut(self,key,channel,part,boxes,selector,mode,side,center=None):
        pieces=[]
        envelope=[]
        for r in self.records:
            if r["part"]!=part or not selector(r) or not len(r["tri"]): continue
            # Avoid splitting distant polygons on the infinite extensions of the cutter.
            src=r["tri"]
            possible=np.ones(len(src),dtype=bool)
            for dim,sign,lim in boxes:
                possible &= (sign*(src[:,:,dim]-lim)).max(axis=1)>-1e-8
            if not possible.any(): continue
            if center is not None:
                in_station=(src[:,:,0].max(1)>=boxes[0][2]) & (src[:,:,0].min(1)<=boxes[1][2])
                envelope.append(src[in_station,:,:3])
            inner,outer=partition(src[possible],boxes)
            if not len(inner): continue
            ob=self.object_for(r)
            pieces.append((r,inner,ob.data.materials[0]))
            r["tri"]=np.concatenate((src[~possible],outer))
        assert pieces,(self.name,key,"empty cut")
        # Separate the outside skin from floors, wheel wells and the inner fan
        # duct. Bounding-box cuts alone also catch these hidden surfaces.
        all_tris=np.concatenate(envelope or [tri[:,:,:3] for _,tri,_ in pieces])
        tree=BVHTree.FromPolygons(all_tris.reshape(-1,3).tolist(),
                np.arange(all_tris.size//3).reshape(-1,3).tolist(),all_triangles=True)
        outside=[]
        for rec,tri,mat in pieces:
            keep=[]
            for a,b,c in tri[:,:,:3]:
                pt=Vector((a+b+c)/3)
                normal=Vector(b-a).cross(Vector(c-a)).normalized()
                direction=Vector((0,-1,0) if mode in ("ventral","underpanel") else (0,0,side))
                if center is not None:
                    direction=Vector((0,pt.y-center[0],pt.z-center[1])).normalized()
                hit=tree.ray_cast(pt+direction*3,-direction)[0]
                keep.append(abs(normal.dot(direction))>.06 and hit is not None and
                            (hit-pt).length<.045 and (center is None or self.name!="a321"
                            or np.linalg.norm(tri[len(keep),:,1:3]-center,axis=1).min()>.94))
            keep=np.array(keep)
            if (~keep).any(): rec["tri"]=np.concatenate((rec["tri"],tri[~keep]))
            if keep.any(): outside.append((rec,tri[keep],mat))
        pieces=outside
        assert pieces,(self.name,key,"no exterior skin")
        r=max(pieces,key=lambda t:len(t[1]))[0]
        base=self.object_for(r).parent
        # Origins are in rest-world coordinates both in the JSON and in the Blender hierarchy.
        verts=np.vstack([p[:,:,:3].reshape(-1,3) for _,p,_ in pieces])
        lo,hi=verts.min(0),verts.max(0)
        mid=(lo+hi)/2
        edge=hi[2] if side==1 else lo[2]
        pivot=mid.copy()
        pivot[2]=edge+.035*side
        axis=[1,0,0]
        if mode=="plug":
            span=hi[0]-lo[0]
            pivot[0]=hi[0]-.16*span
            # The link lies behind the inside face, so it never sweeps through
            # the glazing or the outer door skin as the knuckle folds.
            attach_z=[]
            for f in (.08,.45,.81):
                hit=tree.ray_cast((hi[0]-f*(hi[0]-lo[0]),mid[1],edge+side*2),(0,0,-side))[0]
                if hit is not None: attach_z.append(side*hit.z)
            pivot[2]=side*(min(attach_z,default=side*edge)-.065)
            if self.name=="a359" and key.startswith("access-cabin-4-"):
                pivot[1]+=.23  # Clear the original aft doorway reinforcement.
            if self.name=="a321" and key.startswith("access-cabin-2-"):
                pivot[1]-=.11  # Second pair crosses the original window band.
            arm,arm_ob=self.hinge(key+"-arm",channel,pivot,[0,1,0],side*105,part,r["parent"],base)
            post=pivot.copy()
            pivot[0]-=span*.77
            self.door_arm(key,post,pivot,arm,arm_ob,part)
            spec,joint=self.hinge(key,channel,pivot,[0,1,0],-side*105,part,arm["id"],arm_ob)
        else:
            pivot[1]=hi[1]+.024 if mode!="stairs" else lo[1]-.025
            if mode=="stairs":
                bottom=verts[verts[:,1]<lo[1]+.06,2]
                pivot[2]=(bottom.max() if side>0 else bottom.min())+side*.04
            if mode=="ventral":
                pivot[2]=lo[2]+.012
                pivot[1]=hi[1]+.035
            if mode=="underpanel":
                pivot[2]=(lo[2] if side>0 else hi[2])-side*.015
                pivot[1]=lo[1]-.018
            if mode=="cowl":
                # Axis near the fixed top crown, not at the maximum nacelle width.
                top=verts[verts[:,1]>hi[1]-.045]
                pivot[2]=(top[:,2].max() if side>0 else top[:,2].min())+side*.02
            if mode=="bulk":
                # Offset arm inside the hold lets the plug clear its header.
                pivot[1]=hi[1]-(.245 if self.name=="a359" else .025)
                pivot[2]=edge-side*(.96 if self.name=="a359" else .23)
            degrees={"cargo":105,"bulk":-83,"cowl":48,"stairs":-104,"ventral":82,"underpanel":-72}[mode]
            spec,joint=self.hinge(key,channel,pivot,axis,-side*degrees,part,r["parent"],base)
        for rec,tri,mat in pieces:
            tri=tri.copy()
            # Leave a narrow clearance around the leaf so adjacent coplanar cut edges stay distinct.
            tri[:,:,:2]=mid[:2]+(tri[:,:,:2]-mid[:2])*.985
            if mode=="cowl":
                radial=tri[:,:,1:3]-center
                tri[:,:,1:3]+=.014*radial/np.maximum(.001,np.linalg.norm(radial,axis=2,keepdims=True))
            if mode=="plug": tri[:,:,2]+=side*(.028 if self.name in ("a359","a321") else .012)
            if mode in ("ventral","underpanel"): tri[:,:,2]=mid[2]+(tri[:,:,2]-mid[2])*.978
            self.piece(key+" skin",tri,rec["entry"],mat,part,spec["e"],joint)
        if mode!="cowl":
            # A shallow recessed compartment closes the opening and gives the sill visible depth.
            def area(piece):
                a=piece[1][:,:,:3]
                return np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1).sum()
            skin=max(pieces,key=area)[1]
            pts,indices=np.unique(skin[:,:,:3].reshape(-1,3).round(5),axis=0,return_inverse=True)
            tris=indices.reshape(-1,3)
            edges=np.sort(np.concatenate([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]]),axis=1)
            edges,counts=np.unique(edges,axis=0,return_counts=True)
            rim=edges[counts==1]
            # A clipped material island can have interior boundaries, e.g. at
            # decals or mismatched tessellation. Only the aperture gets jambs.
            limits=[(0,lo[0]),(0,hi[0])]
            d=2 if mode in ("ventral","underpanel") else 1
            limits.extend(((d,lo[d]),(d,hi[d])))
            rim=rim[np.any([np.max(np.abs(pts[rim,dim]-value),axis=1)<.005
                            for dim,value in limits],axis=0)]
            inset=pts.copy();inset[:,2]-=side*(.16 if mode=="stairs" else .042)
            back=inset.copy();back[:,2]-=side*min(.65,max(.32,abs(edge)*.28))
            if mode=="bulk":
                # The door stows under the hold ceiling. Set the lining back
                # beyond its full sweep and flare the jambs into the hold.
                back[:,2]-=side*(hi[1]-lo[1])
                back[:,1]=mid[1]+1.9*(back[:,1]-mid[1])
                back[:,0]=mid[0]+1.15*(back[:,0]-mid[0])
            if mode in ("ventral","underpanel"):
                inset=pts.copy();inset[:,1]+=.08
                back=inset.copy();back[:,1]+=1.28 if mode=="ventral" else .46
            n=len(pts)
            p=np.column_stack((np.vstack((inset,back)),np.zeros((2*n,2))))
            faces=np.concatenate((tris+n,np.column_stack((rim,rim[:,1]+n)),
                                  np.column_stack((rim[:,0],rim[:,1]+n,rim[:,0]+n))))
            color=[.12,.15,.17,1]
            mat=bpy.data.materials.get("Door reveal") or bpy.data.materials.new("Door reveal")
            mat.diffuse_color=color
            self.piece(key+" recess",p[faces],dict(c=color,t=0),mat,part,r["holder"],base)

    def door(self,key,channel,station,width,sill,height,side,mode="plug",part="fuselage"):
        x=self.length/2-station
        boxes=[(0,1,x-width),(0,-1,x),(1,1,sill),(1,-1,sill+height),(2,side,side*.55)]
        self.cut(key,channel,part,boxes,lambda r:True,mode,side)

    def cowls(self,selector,center,first,last,top,halfwidth,label="fan_cowl",axis_height=None):
        for tag,side in (("in",-1),("out",1)):
            boxes=[(0,1,first),(0,-1,last),(1,-1,top),(2,side,center+side*.013),
                   (2,-side,center+side*halfwidth)]
            if label=="engine_access": boxes.append((1,1,3.20))
            key=f"access-{label}-{center:.2f}-{tag}"
            self.cut(key,label,"engine",boxes,selector,"cowl",side,(axis_height or top-halfwidth,center))

    def wheel_rig(self):
        """Split rolling meshes by axle, keeping the old leg/truck hierarchy."""
        count=0
        for leg in list(self.model["surfaces"]):
            if leg.get("channel")!="gear" or len(leg["e"])<4: continue
            name=leg["id"]
            nose="nose" in name
            mount=self.scene.objects[name]
            axles={}
            for index,entry in enumerate(list(leg["e"])):
                points=decode(entry,self.scale)[:,:,:3].reshape(-1,3)
                bounds=np.array([points.min(0),points.max(0)])
                if self.name=="a321":
                    ob=self.scene.objects[f"{name}_{index}"]
                    first=6 if nose else 7
                    axle=index==first-1
                    if index<first and not (nose and axle): continue
                else:
                    ob=min((o for o in mount.children if o.type=="MESH"),
                           key=lambda o:np.abs(self.bounds[o]-bounds).max())
                    assert np.max(abs(self.bounds[ob]-bounds))<.003,ob.name
                    axle=" axle" in ob.name
                    if not (" tyre" in ob.name or " hub" in ob.name or (nose and axle)): continue
                center=bounds.mean(0)
                station=next((x for x in axles if abs(x-center[0])<.01),center[0])
                axles.setdefault(station,[]).append((entry,ob,bounds,axle))
            for i,group in enumerate(axles.values()):
                tires=[b for _,_,b,_ in group if b[0,1]<.01]
                assert len(tires)==2,(name,i,tires)
                count+=2
                center=np.mean(tires,axis=(0,1))
                parent,joint=name,mount
                if nose:
                    steer,joint=self.hinge("taxi-steer","steer",center,[0,1,0],60,"gear",name,mount)
                    parent=steer["id"]
                else:
                    self.model["meta"]["wheelRadius"]=float(center[1]*self.scale)
                roll,wheel=self.hinge(f"taxi-{name}-{i}","wheels",center,[0,0,-1],360,
                                      "gear",parent,joint)
                for entry,ob,bounds,axle in group:
                    leg["e"].remove(entry)
                    (steer if axle else roll)["e"].append(entry)
                    if "slide" in entry:
                        # Concorde shortens the truck before folding the leg. Translate
                        # the rotation centre too, so tyre spin cannot orbit the axle.
                        if "slide" not in roll:
                            roll["slide"]=entry["slide"]
                            roll["slideEnd"]=entry["slideEnd"]
                            for frame in range(1,self.base_end+1):
                                self.scene.frame_set(frame)
                                wheel.location=xyz(center)*self.units+ob.location
                                wheel.keyframe_insert("location",frame=frame)
                            self.scene.frame_set(1)
                        ob.animation_data_clear()
                        del entry["slide"],entry["slideEnd"]
                    world=ob.matrix_world.copy()
                    ob.parent=joint if axle else wheel
                    ob.matrix_parent_inverse=ob.parent.matrix_world.inverted()
                    ob.matrix_world=world
                    ob["joint"]=ob.parent.name
                # A small contrasting valve mark on each outboard hub face makes
                # motion apparent even on a perfectly round, uniform wheel.
                for side in (-1,1):
                    edge=max(side*b[1 if side>0 else 0,2] for _,_,b,_ in group)
                    r=center[1]
                    pts=np.array([[center[0]+x*r,center[1]+y*r,side*(edge+.001),0,0]
                                  for x,y in ((.26,-.055),(.43,-.055),(.43,.055),(.26,.055))])
                    color=[.08,.10,.12,1]
                    mat=bpy.data.materials.get("Wheel valve") or bpy.data.materials.new("Wheel valve")
                    mat.diffuse_color=color
                    self.piece("Wheel valve",pts[[[0,1,2],[0,2,3]]],dict(c=color,t=0),
                               mat,"gear",roll["e"],wheel)
        assert count==dict(a321=6,a321n=6,a320n=6,a319n=6,a321xlr=6,dreamlifter=18,concorde=10)[self.name],count

    def a321_tracks(self):
        """The legacy single wing mesh includes six disconnected fairings."""
        wing=next(r for r in self.records if r["part"]=="wing")
        ob=self.object_for(wing)
        mat=ob.data.materials[0]
        edges=[[] for _ in ob.data.vertices]
        for edge in ob.data.edges:
            a,b=edge.vertices
            edges[a].append(b)
            edges[b].append(a)
        group=np.full(len(edges),-1)
        indices=np.array([face.vertices[0] for face in ob.data.polygons])
        keep=np.ones(len(indices),dtype=bool)
        tracks=0
        for root in range(len(edges)):
            if group[root]>=0: continue
            stack=[root]
            while stack:
                i=stack.pop()
                if group[i]>=0: continue
                group[i]=root
                stack.extend(edges[i])
            mask=group[indices]==root
            if not mask.any(): continue
            tri=wing["tri"][mask]
            span=np.ptp(tri[:,:,:3],axis=(0,1))
            if not (2<span[0]<3 and span[2]<.4): continue
            z=tri[:,:,2].mean()
            index=(4 if z>0 else 2)+(abs(z)>6.3)
            flap=self.model["surfaces"][index]
            assert flap["channel"]=="flaps"
            px,_,pz=np.array(flap["pv"])/self.scale
            x=px+(z-pz)*flap["ax"][0]/flap["ax"][2]
            aft,fore=partition(tri,[(0,-1,x+.09)])
            aft[:,:,0]-=.025
            aft[:,:,1]-=.15
            self.piece(f"Track fixed {tracks}",fore,wing["entry"],mat,"wing",wing["holder"],None)
            self.piece(f"Track aft {tracks}",aft,wing["entry"],mat,"wing",flap["e"],
                       self.scene.objects[f"flap hinge {index}"])
            keep[mask]=False
            tracks+=1
        assert tracks==6,tracks
        wing["tri"]=wing["tri"][keep]

    def a321_controls(self):
        self.a321_tracks()
        # Original wing surfaces already have hinges. The tail and both fans
        # share static painted meshes, so split their actual skins at the axes.
        for side in (-1,1):
            fan=next(r for r in self.records if r["part"]=="engine" and r["index"]==3)
            blade=fan["tri"]
            pts=blade[blade[:,:,2].mean(1)*side>0,:,:3].reshape(-1,3)
            center=(pts.min(0)+pts.max(0))/2
            rotor,joint=self.hinge(f"fan-{side}",None,center,[1,0,0],360,"engine",None,None)
            for r in self.records:
                if r["part"]!="engine" or r["index"] not in (3,5,6): continue
                mask=r["tri"][:,:,2].mean(1)*side>0
                self.piece("Fan and spinner",r["tri"][mask],r["entry"],self.object_for(r).data.materials[0],
                           "engine",rotor["e"],joint)
                r["tri"]=r["tri"][~mask]
        trim,stab=self.hinge("stabilizer","trim",np.array([-19.4,5.69,.02]),[0,0,1],5,"hstab",None,None)
        for rec in self.records:
            if rec["part"] not in ("hstab","vstab"): continue
            part=rec["part"]
            mat=self.object_for(rec).data.materials[0]
            if part=="hstab":
                for side in (-1,1):
                    panel,rec["tri"]=partition(rec["tri"],[(2,side,.02)])
                    root=np.array([-19.47,5.64,.02])
                    axis=np.array([-.325,.105,side])
                    axis/=np.linalg.norm(axis)
                    # Clip in local chord coordinates, then restore the swept edges.
                    panel[:,:,0]+=.325*side*(panel[:,:,2]-.02)
                    leaf,body=partition(panel,[(2,side,.02+side*1.1),(0,-1,root[0])])
                    leaf[:,:,0]-=.045
                    for skin in (leaf,body): skin[:,:,0]-=.325*side*(skin[:,:,2]-.02)
                    spec,joint=self.hinge(f"elevator-{side}","elevators",root,axis.tolist(),side*22,
                                          part,trim["id"],stab)
                    self.piece("Elevator",leaf,rec["entry"],mat,part,spec["e"],joint)
                    self.piece("Stabilizer",body,rec["entry"],mat,part,trim["e"],stab)
            else:
                if rec["index"]==0:
                    axis=np.array([-.426,1.,0.])
                    spec,joint=self.hinge("rudder","rudder",np.array([-18.45,7.1,.035]),
                                          (axis/np.linalg.norm(axis)).tolist(),24,part,None,None)
                tri=rec["tri"]
                tri[:,:,0]+=.426*(tri[:,:,1]-7.1)
                leaf,body=partition(tri,[(1,1,7.15),(0,-1,-18.45)])
                for skin in (leaf,body): skin[:,:,0]-=.426*(skin[:,:,1]-7.1)
                rec["tri"]=body
                if len(leaf):
                    leaf[:,:,0]-=.045
                    self.piece("Rudder",leaf,rec["entry"],mat,part,spec["e"],joint)

    def dream_trim(self):
        rig=self.model["surfaces"]
        swing=next(s for s in rig if s.get("id")=="swing_hstab")
        mount=self.scene.objects[swing["id"]]
        children=list(mount.children)
        trim,stab=self.hinge("stabilizer","trim",np.array([-27.,7.6,0]),[0,0,1],5,
                             "hstab",swing["id"],mount)
        trim["e"],swing["e"]=swing["e"],[]
        for s in rig:
            if s.get("parent")==swing["id"] and s is not trim: s["parent"]=trim["id"]
        rig.insert(rig.index(swing)+1,rig.pop())
        for ob in children:
            ob.parent=stab
            ob.matrix_parent_inverse=stab.matrix_world.inverted()@mount.matrix_world@ob.matrix_parent_inverse

    def dream_tracks(self):
        # The original fore fairing contacted the first flap even at rest.
        # Lower the joint and taper the aft end away from the other two slots.
        tracks=[ob for ob in self.bounds if ob.name.startswith("Flap track fairing")]
        assert len(tracks)==16
        for ob in tracks:
            aft="tail" in ob.name
            if aft:
                entries=next(s["e"] for s in self.model["surfaces"] if s["id"]==ob["joint"])
            else:
                entries=self.model["parts"]["wing"]
            def distance(entry):
                pts=decode(entry,self.scale)[:,:,:3].reshape(-1,3)
                return np.max(abs(self.bounds[ob]-[pts.min(0),pts.max(0)]))
            entry=min(entries,key=distance)
            assert distance(entry)<.003
            points=ob.data.vertices
            x=(max if aft else min)(v.co.x for v in points)
            z=sum(v.co.z for v in points)/len(points)
            tri=decode(entry,self.scale)
            tri[:,:,1]=z+(tri[:,:,1]-z)*.69-.13
            if aft:
                dx=x-tri[:,:,0]
                tri[:,:,0]=x-dx*.83-.035
                tri[:,:,1]-=.21*dx
            else:
                tri[:,:,0]+=.015
            mesh=self.geometry(ob.name,tri,ob.data.materials[0])
            mesh.transform(ob.matrix_world.inverted())
            ob.data=mesh
            entry.update(encode(tri,entry,self.scale))

    def reverse_buckets(self):
        # The two curved buckets meet behind the nozzle. The shorter sides
        # near the hinge line leave clearance throughout the sweep.
        mat=bpy.data.materials.new("Olympus reverse buckets")
        mat.diffuse_color=(.17,.19,.21,1)
        for center in (-6.75,-5.,5.,6.75):
            pivot=np.array([-16.67,3.6,center])
            for side in (-1,1):
                name=f"bucket-{center}-{side}"
                spec,joint=self.hinge(name,"reverse",pivot,[0,0,1],side*36,"engine",None,None)
                rows=[]
                for t in (0,.5,1):
                    rows.append([[pivot[0]-.795*t*math.sin(a),3.6+side*.60*math.sin(a),
                                  center+.686*math.cos(a),0,0] for a in np.linspace(.035,math.pi-.035,33)])
                triangles=[]
                for a,b in zip(rows,rows[1:]):
                    for i in range(len(a)-1):
                        triangles.extend(((a[i],a[i+1],b[i]),(b[i],a[i+1],b[i+1])))
                self.piece(name+" shell",np.array(triangles),dict(c=list(mat.diffuse_color),t=0),
                           mat,"engine",spec["e"],joint)

    def sleeve(self,rec,center,front,aft,radius,stroke):
        y,z=center
        key=f"sleeve-{z:.2f}"
        spec,joint=self.hinge(key,"reverse",np.array([front,y,z]),[1,0,0],0,"engine",None,None)
        spec["travel"]=[-stroke*self.scale,0,0]
        origin=joint.location.copy()
        for frame,t in ((1,0),(43,1),(61,0)):
            joint.location=origin+Vector((-stroke*self.units*t,0,0))
            joint.keyframe_insert("location",frame=frame)
        self.scene.frame_set(1)
        # Retain the attachment to the pylon and the inner walls of the bypass duct.
        if self.name=="a321":
            # The legacy barrel has a deep keel and an overlapping bypass liner.
            # Keep both inside the sliding shell throughout its swept volume.
            for r in self.records:
                if r["part"]!="engine" or r["index"] not in (0,1): continue
                section,body=partition(r["tri"],[(0,1,aft-stroke-.02),(0,-1,front+.015),
                                                (1,-1,y+radius*.84),(2,1,z-1.35),(2,-1,z+1.35)])
                delta=section[:,:,1:3]-center
                section[:,:,1:3]=center+delta/np.maximum(1,np.linalg.norm(delta,axis=2,keepdims=True)/.983)
                r["tri"]=np.concatenate((body,section))
                self.object_for(r)
            arcs=np.linspace(math.acos(.73),math.tau-math.acos(.73),53)
            rows=[[[x,y+r*math.cos(a),z+r*math.sin(a),0,0] for a in arcs]
                  for x,r in ((front,1.073),(front-.4,1.064),(aft,1.045),(aft,1.012))]
            strip=[]
            for a,b in zip(rows,rows[1:]):
                for i in range(len(a)-1):
                    strip.extend(((a[i],a[i+1],b[i]),(b[i],a[i+1],b[i+1])))
            mat=bpy.data.materials.get("A321 sleeve") or bpy.data.materials.new("A321 sleeve")
            mat.diffuse_color=(.81,.85,.89,1)
            self.piece(key+" outer",np.array(strip),dict(c=list(mat.diffuse_color),t=0),mat,"engine",spec["e"],joint)
        else:
            skin,rec["tri"]=partition(rec["tri"],[(0,1,aft),(0,-1,front),(1,-1,y+radius*.80)])
            radial=skin[:,:,1:3]-center
            skin[:,:,1:3]+=.014*radial/np.linalg.norm(radial,axis=2,keepdims=True)
            skin[:,:,0]-=.003
            self.piece(key+" outer",skin,rec["entry"],self.object_for(rec).data.materials[0],
                       "engine",spec["e"],joint)
        # Fixed cascade vanes become visible as the outer shell translates aft.
        metal=bpy.data.materials.get("Cascade") or bpy.data.materials.new("Cascade")
        metal.diffuse_color=(.18,.20,.23,1)
        arcs=np.linspace(math.acos(.79),math.tau-math.acos(.79),53)
        tris=[]
        for x in np.linspace(front-stroke,front-.04,10):
            rows=[[[x+dx,y+r*math.cos(a),z+r*math.sin(a),0,0] for a in arcs]
                  for dx,r in ((0,radius*.88),(.028,radius*.963))]
            a,b=rows
            for i in range(len(a)-1):
                tris.extend(((a[i],a[i+1],b[i]),(b[i],a[i+1],b[i+1])))
        self.piece(key+" cascade",np.array(tris),dict(c=list(metal.diffuse_color),t=0),
                   metal,"engine",rec["holder"],None)

    def configure(self):
        door=self.door
        if self.name in ("a321","a321n","a320n","a319n","a321xlr","concorde","dreamlifter"):
            self.wheel_rig()
        if self.name=="a321": self.a321_controls()
        if self.name=="dreamlifter":
            self.dream_trim()
            self.dream_tracks()
        if self.name=="a321n":
            for rec in self.records:
                if rec["part"]!="fuselage" or rec["bounds"][1,0]-rec["bounds"][0,0]>2: continue
                ob=self.object_for(rec)
                if ob.name.startswith("Starboard cargo hatch") or (
                    ob.name.startswith("Cabin Flex door") and not 0<rec["bounds"][0,0]<3):
                    rec["tri"]=rec["tri"][:0]
                else:
                    del rec["ob"]
        if self.name in ("a321","a321n","a320n","a319n","a321xlr","a359"):
            if self.name=="a359":
                stations=[6.82,18.86,37.93,52.55]
                silo=5.12
                holds=[("cargo_fwd",11.68,2.70,3.08,1.68),("cargo_aft",47.30,2.70,3.35,1.68),
                       ("bulk_door",49.99,.98,3.73,.96)]
            elif self.name=="a321xlr":
                # AC A321 2-7-0 XLR, centres converted to forward edges.
                stations=[5.04-.405,26.82-.415,36.47-.405]
                silo=2.86
                holds=[("cargo_fwd",8.56-.91,1.82,2.25,1.24),
                       ("cargo_aft",30.02-.91,1.82,2.25,1.23),
                       ("bulk_door",33.22-.475,.95,2.49,.89)]
            elif self.name=="a319n":
                # AC A319 2-7-0. Two starboard cargo doors, no separate bulk door.
                stations=[5.04-.405,25.81-.405]
                silo=2.86
                holds=[("cargo_fwd",8.16-.91,1.82,2.25,1.24),
                       ("cargo_aft",20.56-.91,1.82,2.25,1.23)]
            elif self.name=="a320n":
                # AC A320 2-7-0. Door() takes the forward edge of the cut.
                stations=[5.04-.41,29.53-.41]
                silo=2.86
                holds=[("cargo_fwd",7.25,1.82,2.25,1.24),("cargo_aft",21.78,1.82,2.25,1.24),
                       ("bulk_door",26.29-.475,.95,2.49,.89)]
            else:
                neo=self.name=="a321n"
                stations=[4.64,27.95,36.02] if neo else [4.64,13.65,27.95,37.35]
                silo=2.86 if neo else 3.78
                holds=[("cargo_fwd",9.25,1.73,silo-.58,1.12),("cargo_aft",31,1.72,silo-.58,1.12)]
                if neo: holds.append(("bulk_door",34.85,.85,2.54,.80))
            for i,s in enumerate(stations):
                for side in (-1,1):
                    width = {"a319n":.81,"a320n":.82}.get(self.name,.95)
                    height = (1.80 if i==0 else 1.79) if self.name=="a319n" else 1.82
                    sill = silo
                    if self.name == "a321xlr":
                        width = .83 if i == 1 else .81
                        height = (1.80,1.52,1.79)[i]
                        if i == 1: sill += .28
                    door(f"access-cabin-{i+1}-{side}","cabin_doors",s,width,sill,height,side)
            for channel,s,w,z,h in holds:
                bulk=channel=="bulk_door"
                door("access-"+channel,channel,s,w,z,h,-1 if bulk and self.name=="a359" else 1,"bulk" if bulk else "cargo")
            if self.name in ("a319n","a320n","a321n","a321xlr"):
                inlet,span={"a321xlr":(15.40,5.75),"a319n":(9.54,5.75),"a320n":(11.14,5.75),"a321n":(13.30,5.23)}[self.name]
                x=self.length/2-inlet
                for center in (-span,span):
                    self.cowls(lambda r: abs(r["bounds"][0,0]-(x-2.06))<.03,
                               center,x-1.915,x-.485,2.96,1.4,axis_height=1.87)
            if self.name=="a321":
                for center in (-6.28,6.28):
                    self.cowls(lambda r:r["index"]==0,center,4.39,5.01,3.52,1.58,axis_height=2.85)
                barrel=next(r for r in self.records if r["part"]=="engine" and r["index"]==0)
                for center in ((2.875,-6.298),(2.815,6.272)):
                    self.sleeve(barrel,center,4.30,3.15,1.04,.33)
        elif self.name=="concorde":
            self.reverse_buckets()
            for i,x in enumerate((18.,1.,-14.8)):
                sill=4.98 if i==1 else 4.71
                for side in (-1,1): door(f"access-cabin-{i}-{side}","cabin_doors",30.83-x-.73,.73,sill,1.63,side)
            door("access-upper-hold","cargo_aft",49.1,.76,4.66,1.48,1,"cargo")
            self.cut("access-lower-hold","lower_hold","fuselage",
                     [(0,1,8.2),(0,-1,9.4),(1,-1,4.20),(2,1,-.46),(2,-1,.46)],
                     lambda r:True,"ventral",1)
            for side in (-1,1):
                for engine in (5.,6.75):
                    center=side*engine
                    for zone,(aft,fore) in enumerate(((-10.8,-7.8),(-14.0,-10.88))):
                        self.cut(f"access-olympus-{center}-{zone}","engine_access","engine",
                                 [(0,1,aft),(0,-1,fore),(2,1,center-.69),(2,-1,center+.69),(1,-1,3.19)],
                                 lambda r:abs(r["bounds"][0,0]+15.4)<.01,
                                 "underpanel",side)
        elif self.name=="dreamlifter":
            for rec in self.records:
                if rec["part"]!="engine": continue
                lo,hi=rec["bounds"]
                if abs(hi[0]-lo[0]-1.77)>.01: continue
                if self.object_for(rec).name.startswith("Fixed aft nacelle shell"):
                    self.sleeve(rec,((hi+lo)/2)[1:],hi[0]-.01,lo[0]-.01,1.477,.57)
            door("access-crew","crew_door",8.3,1.,4.96,1.86,-1,part="cockpit")
            door("access-forward-hold","cargo_fwd",15.3,2.64,2.71,1.67,1,"cargo")
            door("access-aft-hold","cargo_aft",44.2,2.64,2.84,1.67,1,"cargo")
        elif self.name=="atr72":
            door("access-service","service_door",20.75,.73,1.27,1.72,1)
            for index,center in ((0,4.07),(3,-4.06)):
                self.cowls(lambda r:r["index"]==index,center,3.20,3.90,3.76,.56,"engine_access")
        elif self.name in ("c5m","c5a","c5b","c5c"):
            door("access-crew","crew_door",12.1,.85,2.98,1.80,-1,"stairs")
        elif self.name=="an225":
            door("access-crew","crew_door",14.1,.86,3.32,1.75,-1)
            for r in self.records:
                if r["entry"].get("name","").endswith("-Casing"):
                    lo,hi=r["bounds"]
                    self.cowls(lambda rec:rec is r or rec["entry"].get("name")=="Engine_Stripes",
                               (lo[2]+hi[2])/2,lo[0]+.08,hi[0]-.68,hi[1]-.15,1.58)

    def run(self):
        if self.model["meta"].get("groundAccess"):
            print(self.name,"already fitted");return
        self.load()
        self.base_end=self.scene.frame_end
        self.scene.timeline_markers.new("Original demonstration end",frame=self.base_end)
        if self.base_end==61:
            # Original demonstrations end in flight. Play their actual, phased
            # gear/door tracks back to the parked pose before opening the holds.
            spins={ob.animation_data.action for ob in self.scene.objects
                   if ob.get("demo_rpm") and ob.animation_data}
            for action in bpy.data.actions:
                if action in spins: continue
                for layer in action.layers:
                    for strip in layer.strips:
                        for bag in strip.channelbags:
                            for curve in bag.fcurves:
                                values=[curve.evaluate(f) for f in range(61,0,-1)]
                                for i,value in enumerate(values):
                                    curve.keyframe_points.insert(61+i,value,options={'FAST'}).interpolation='LINEAR'
                                curve.update()
            self.base_end=121
        self.scene.timeline_markers.new("Ground access",frame=self.base_end)
        self.configure()
        self.model["meta"]["groundAccess"]=1
        for r in self.records:
            if "ob" not in r: continue
            ob=r["ob"];tri=r["tri"];e=r["entry"]
            if not len(tri):
                r["holder"].remove(e);bpy.data.objects.remove(ob,do_unlink=True);continue
            mesh=self.geometry(ob.name,tri,ob.data.materials[0],bool(e.get("u")))
            # Geometry was decoded in world coordinates; retain the original object's transform.
            mesh.transform(ob.matrix_world.inverted())
            ob.data=mesh
            e.update(encode(tri,e,self.scale))
        self.scene.frame_end=self.base_end+66
        self.scene.frame_set(1)
        # Remove duplicate/degenerate faces inherited from the legacy imports
        # before exporting their UVs and animation to glTF.
        for ob in self.scene.objects:
            if ob.type=="MESH" and ob.data.validate():
                ob.data.update()
                assert len(ob.data.polygons),ob.name
        if self.name=="a321":
            roots=[ob for ob in self.scene.objects if ob.parent is None]
            frame=bpy.data.objects.new("A321 metre scale",None)
            self.scene.collection.objects.link(frame)
            for ob in roots: ob.parent=frame
            frame.scale=(1/self.units,)*3
            bpy.context.view_layer.update()
        bpy.context.preferences.filepaths.save_version=0
        with tempfile.TemporaryDirectory(dir=self.path.parent) as temp:
            tmp=Path(temp)
            bpy.ops.wm.save_as_mainfile(filepath=str(tmp/self.blend.name),compress=True,relative_remap=False)
            glb=self.blend.stem+".glb"
            bpy.ops.export_scene.gltf(filepath=str(tmp/glb),export_format="GLB",export_extras=True,
                    export_animation_mode="SCENE",export_anim_scene_split_object=False,export_frame_range=True)
            (tmp/self.path.name).write_text(json.dumps(self.model,ensure_ascii=False,separators=(",",":")),encoding="utf8")
            for output in (ROOT/"models/glb"/glb,self.blend,self.path):
                for attempt in range(8):
                    try:
                        (tmp/output.name).replace(output)
                        break
                    except PermissionError:
                        if attempt==7: raise
                        time.sleep(.25*(attempt+1))
        print("FITTED",self.name,sorted(self.new_ids),flush=True)


if __name__=="__main__":
    for aircraft in sys.argv[sys.argv.index("--")+1:]:
        Retrofit(aircraft).run()
