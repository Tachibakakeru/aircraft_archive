"""Rebuild the v557 nacelle changes from the preceding site assets. Run in Blender.
Airframe +X forward, Y up, Z starboard. All fabrication below is in metres.
Dimensions of the internal fittings are representative, see docs/reverse557.md.
"""
import sys, math, json, struct
from pathlib import Path
from base64 import b64encode
from math import pi, radians as rad
import bpy
from mathutils import Vector, Matrix, Quaternion
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'tools'))
from check_engine_access import geometry, tree
from export_blender_glb import export
M = ROOT/'models'
W = ROOT/'models_src/reverse557'
LENGTH = dict(a318=31.45,a332=58.82,a333=63.67,a332p2f=58.82,a333p2f=63.66,
              belugaxl=63.10,a338=58.82,a339=63.66,an148=29.13,an158=31.63,an178=32.23)
X = np.array([1.,0.,0.])
WHITE = [.825,.861,.91]
STEEL = [.255,.31,.36]
GREY = [.117,.145,.18]
BLACK = [.024,.036,.048]
SATIN = [.538,.612,.66]
PRIMER = [.48,.078,.031]
TAG = 'TR557 '
def vec(t):
    return np.array([0.,math.cos(t),math.sin(t)])

def enc(arr, dtype='<u2'):
    return b64encode(np.asarray(arr,dtype=dtype).tobytes()).decode()

class Engine:
    def __init__(self, k, m):
        self.k,self.m = k,m
        self.scale = LENGTH[k]/12
        self.fixed = m['parts']['engine']
        self.serial = 0
        self.remove = []
        self.rev = [s for s in m['surfaces'] if s.get('channel')=='reverse']
        self.extra = []
        self.origin = {side:np.array(next(s['pv'] for s in m['surfaces']
                       if s.get('rpm') and s['id'].endswith('_'+side)))*self.scale for side in 'LR'}

    def mesh(self, target, name, points, faces, col):
        self.serial+=1
        v = np.array(points)/self.scale
        low = v.min(axis=0)
        unit = np.ptp(v,axis=0)/65535
        code = np.rint((v-low)/np.maximum(unit,1.e-14))
        assert len(v)<65535 and len(faces)>0
        entry=dict(name=TAG+name+' %04d'%self.serial, c=col+[1], t=False, iw=2,
                   q=enc(code),qo=low.tolist(),qs=unit.tolist(),i=enc(faces))
        target.append(entry)
        return entry

    def skin(self, target, name, rows, color, loop=False, close=False, caps=False):
        rows=np.array(rows)
        h,w=rows.shape[:2]
        faces=[]
        for i in range(h-1+close):
            for j in range(w-1+loop):
                a,b=i*w+j,i*w+(j+1)%w
                d,c=(i+1)%h*w+j,(i+1)%h*w+(j+1)%w
                faces.extend(((a,b,c),(a,c,d)))
        if isinstance(caps, list):
            # Non-convex section ends cannot use a triangle fan. Preserve
            # the winding of the surface on both ends of the sweep.
            z = (h-1)*w
            for i,j,k in caps:
                faces.extend(((i,k,j),(z+i,z+j,z+k)))
        elif caps:
            z=(h-1)*w
            for j in range(1,w-1):
                faces.extend(((0,j+1,j),(z,z+j,z+j+1)))
        return self.mesh(target,name,rows.reshape(-1,3),faces,color)

    def rod(self, target, name, start, end, r, col, n=16, r2=None):
        axis=end-start
        axis/=np.linalg.norm(axis)
        u=np.cross(axis,X if abs(axis[0])<.9 else vec(0))
        u/=np.linalg.norm(u)
        t=np.arange(n)*math.tau/n
        ring=np.outer(np.cos(t),u)+np.outer(np.sin(t),np.cross(axis,u))
        return self.skin(target,name,[start+r*ring,end+(r2 or r)*ring],col,True,False,True)

    def sector(self,target,name,o,profile,col,a=0,b=math.tau,n=96,closed=False):
        full=b-a>math.tau-1.e-6
        normals=np.array([vec(t) for t in np.linspace(a,b,n+1)[:n+int(not full)]])
        rows=[o-x*X+r*normals for x,r in profile]
        if not full and closed:
            caps = True
            if getattr(self,'profile_caps',False) and len(profile)>4:
                from mathutils.geometry import tessellate_polygon
                poly = [Vector((x,r,0)) for x,r in reversed(profile)]
                direction = sum(a.cross(b).z for a,b in zip(poly,poly[1:]+poly[:1]))
                caps = []
                for i,j,k in tessellate_polygon([poly]):
                    area = (poly[j]-poly[i]).cross(poly[k]-poly[i]).z
                    caps.append((i,j,k) if area*direction>0 else (i,k,j))
                assert len(caps)==len(poly)-2, name
            return self.skin(target,name,np.array(rows).transpose(1,0,2)[:,::-1],col,True,False,caps)
        return self.skin(target,name,rows[::-1],col,full,closed)

    def joint(self, name, origin, axis, angle, **kwargs):
        s=dict(id=name,part='engine',channel='reverse',pv=(origin/self.scale).tolist(),
               ax=axis.tolist(),angle=angle,start=0,e=[],**kwargs)
        self.extra.append(s)
        return s['e']

    def cut(self, names):
        removed=[e for e in self.fixed if e['name'].startswith(names)]
        self.remove.extend(e['name'] for e in removed)
        self.fixed[:]=[e for e in self.fixed if not e['name'].startswith(names)]

    def pivot(self):
        # Two trunnion ends for every independent panel. The outer radial
        # skin is curved; the hinge line is a chord, not an arc.
        small=self.k=='a318'
        H=self.fixed
        for s in self.rev:
            G=s['e']
            o=self.origin[s['id'][-2]]
            p=np.array(s['pv'])*self.scale
            T=-np.array(s['ax'])
            R=np.cross(T,X)
            angle=math.atan2(R[2],R[1])
            r=(p-o)@R
            half=rad(32.5 if s['id'][-1] in '03' else 38) if small else .535
            rim=1.024 if small else 1.430

            # Working cheek, spindle, fixed socket and two webs to the beam.
            for sign in (-1,1):
                U=sign*T
                w=.368 if small else .770
                eye=p+U*(w-.099)
                root=o+X*(p[0]-o[0])+rim*vec(angle+sign*(.285 if small else half-.10))
                self.rod(G,'Forged cheek',root,eye,.022 if small else .041,GREY)
                self.rod(G,'Moving hub',p+U*(w-.115),p+U*(w-.070),.029 if small else .042,STEEL)
                self.rod(G,'Pivot pin',p+U*(w-.084),p+U*(w-.003),.015 if small else .023,SATIN)
                c=p+U*(w+.025)
                self.rod(H,'Bearing',p+U*w,p+U*(w+.045),.026 if small else .035,GREY)
                a=angle+sign*(half+(.084 if small else .116))
                for dx in (-1,1):
                    # Rail roots sit inside the stationary longitudinal beam.
                    reach=dx*(.080 if small else .118)
                    radius=(1.013+.114*reach) if small else (1.450+.044*reach)
                    end=o+X*(p[0]-o[0]+reach)+radius*vec(a)
                    if small:
                        elbow=c-.167*R+U*(.195 if half<.6 else .28)+X*.102
                        if dx==1:self.rod(H,'Rail strut',c,elbow,.016,STEEL)
                        self.rod(H,'Rail web',elbow,end,.015,STEEL,r2=.009)
                    else:self.rod(H,'Rail web',c,end,.024,STEEL,r2=.009)
            # Body-mounted actuator eye and moving clevis. The viewer's
            # existing two-end tether follows the real hinge, even mid-stroke.
            depth=.916 if small else 1.345
            fixed_x=-1.766 if small else -3.112
            offset=.202 if small else .54
            toe=o+(p[0]-o[0]+offset)*X+depth*R
            base=o+fixed_x*X+depth*R
            d=(base-toe)[0]
            self.rod(H,'Frame lug',base+X*(.012 if small else .023),base+R*(.159 if small else .173)+X*(.065 if small else .03),.015 if small else .024,GREY)
            self.rod(G,'Cylinder clevis',toe,toe+R*(.084 if small else .13),.021 if small else .032,STEEL)
            J=self.joint('jack_'+s['id'],toe,X,0,tether=[s['id'],None,d/self.scale])
            self.rod(J,'Piston',toe+X*.004,base-.39*d*X,.012 if small else .019,SATIN)
            self.rod(J,'Actuator',base-.44*d*X,base-X*.013,.021 if small else .034,GREY)
            self.rod(J,'Gland',base-.46*d*X,base-.41*d*X,.024 if small else .037,STEEL)
            if not small:
                for sign in [-1,1]:
                    self.sector(G,'Door side rib',o,[(3.183,1.452),(3.24,1.399),(3.76,1.407),(3.79,1.449)],
                                GREY,angle+sign*.397-.012,angle+sign*.397+.012,3,True)

        if small:
            for o in self.origin.values():
                # Continuous shingled seal. The door heel first moves aft
                # and inwards, underneath this lip. Leave the throat open.
                self.sector(H,'Aft labyrinth lip',o,[(2.612,1.004),(2.661,1.001),
                            (2.671,.992),(2.659,.977),(2.654,.980),(2.632,.996),
                            (2.615,1.000)],STEEL,n=144,closed=True)
                for low,high in [(-16,16),(83,95),(173,187),(265,277)]:
                    self.sector(H,'Beam splice',o,[(2.598,.997),(2.632,.995),(2.675,.986),
                                     (2.671,.966),(2.598,.976)],GREY,rad(low+.2),rad(high-.2),8,True)

    def antonov(self):
        # Existing D-436 ring and 12 blocker axles per engine. Bearing
        # housings sit outside the 142 mm long model journals, anchored
        # into the fixed aft collector. Do not pin to the translating shell.
        for s in self.rev:
            if not s['id'].startswith('blocker_'):continue
            p=np.array(s['pv'])*self.scale
            T=np.array(s['ax'])
            R=np.cross(X,T)
            p=p+R*.008
            for sign in (-1,1):
                U=sign*T
                self.rod(self.fixed,'Journal',p+U*.073-X*.011,p+U*.094-X*.011,.010,GREY)
                self.rod(self.fixed,'Aft bracket',p+U*.084-X*.011,p+U*.084-X*.041+R*.068,.009,STEEL)
                self.rod(self.fixed,'Boss',p+U*.074-X*.012,p+U*.077-X*.012,.0103,SATIN)


    def build(self):
        if self.k.startswith('an'):self.antonov()
        elif self.k in ('a333p2f','a338','a339'):from cascade557 import cascade;cascade(self)
        else:self.pivot()
        self.m['surfaces'].extend(self.extra)
        self.m['meta']['reverseDetail']=557

def transform(s, amount, matrices):
    t=max(0,(amount-s['start'])/(1-s['start']))
    if s.get('motion'):t=float(np.interp(amount,*np.array(s['motion']).T))
    p=Vector(s['pv'])
    if 'tether' in s:
        j,_,length=s['tether']
        start=matrices[j]@p
        delta=(Vector(s['fixedEnd']) if 'fixedEnd' in s else p+Vector(X)*length)-start
        if s.get('rigidAt')=='end':
            start += delta.normalized()*(delta.length-length)
        scale = 1 if s.get('rigidAt') else delta.length/length
        return Matrix.LocRotScale(start,Vector(X).rotation_difference(delta),(scale,1,1))@Matrix.Translation(-p)
    return Matrix.Translation(p+Vector(s.get('travel',(0,0,0)))*(amount if s.get('linearTravel') else t))@Matrix.Rotation(s['angle']*t,4,Vector(s['ax']))@Matrix.Translation(-p)

def scan(engine,steps):
    from collections import defaultdict
    H=engine.fixed
    def bvh(items):
        v,f=geometry(items)
        ids=[e['name'] for e in items for _ in range(len(geometry([e])[1]))]
        return tree(v,f),ids
    fixed,fi=bvh(H)
    rev=engine.rev+engine.extra
    chunks=[]
    for s in rev:
        v,f=geometry(s['e'])
        ids=[e['name']for e in s['e']for _ in range(len(geometry([e])[1]))]
        chunks.append((s,v,f,ids))
    hits=defaultdict(set)
    for i in range(steps+1):
        t=i/steps
        matrices={}
        peers=[]
        for s,v,f,ids in chunks:
            mat=matrices[s['id']]=transform(s,t,matrices)
            points=v@np.array(mat)[:3,:3].T+np.array(mat)[:3,3]+np.array(s['e'][0].get('slide',[0.,0.,0.]))*t
            moving=tree(points,f)
            lo,hi=points.min(axis=0),points.max(axis=0)
            for a,b in moving.overlap(fixed):
                hits[ids[a],fi[b]].add(i)
            for l,h,other,names,key in peers:
                if (lo>h).any() or (hi<l).any():continue
                for a,b in moving.overlap(other):
                    if 'tether' in s and key==s['tether'][0] and 'clevis' in names[b]:continue
                    hits[ids[a],names[b]].add(i)
            peers.append((lo,hi,moving,ids,s['id']))
    print(engine.k,steps+1,'steps',len(hits),'contact pairs',flush=True)
    import re
    groups={}
    for pair,ii in hits.items():groups.setdefault(tuple(re.sub(r' [0-9]+$','',x)for x in pair), (pair,min(ii),max(ii)))
    for pair,low,high in list(groups.values())[:20]:print(*pair,low,high,flush=True)
    return hits

def clearance(k):
    """Compare every sampled reverse position against independently posed neighbours."""
    from base64 import b64decode
    m=json.loads((M/(k+'.json')).read_bytes())
    poses=json.loads((W/(k+'-mat.json')).read_bytes())
    def mesh(name,v,f):
        return name,v.min(axis=0),v.max(axis=0),tree(v,f)
    wing=m['parts']['wing'] or next(s['e'] for s in m['surfaces'] if s['id']=='kneel-wing')
    other=[mesh('wing',*geometry(wing))]
    rev=[]
    if m['meta'].get('rev559'):
        fixed=next(s['e'] for s in m['surfaces'] if s['id']=='kneel-engine') if k=='an225' else m['parts']['engine']
        new=[item for item in fixed if item['name'].startswith('RV559 ')]
        if new:rev.append(mesh('nacelle559',*geometry(new)))
    if m['meta'].get('nacelleDetail')==558:
        # Also check the new fixed fittings against the full cowl sweep.
        from nacelle558 import FIXED_PREFIXES
        new = [item for item in m['parts']['engine']
               if item['name'].removeprefix(TAG).startswith(FIXED_PREFIXES)]
        assert new
        rev.append(mesh('nacelle558',*geometry(new)))
    for s in m['surfaces']:
        if s.get('channel') not in ('reverse','engine_access','slats','flaps','fan_cowl'):continue
        v,f=geometry(s['e'])
        spans=[]
        offset=0
        for e in s['e']:
            end=offset+len(b64decode(e['q']))//6
            if 'slide' in e:
                spans.append((slice(offset,end),np.array(e['slide']),e.get('slideStart',0),e.get('slideEnd',1)))
            offset=end
        frames=poses[s['id']]
        assert len(frames)==21
        for i,q in enumerate(frames):
            matrix=np.array(q).reshape(4,4)
            points=v.copy()
            for section,delta,start,end in spans:
                points[section]+=delta*np.clip((i/20-start)/(end-start),0,1)
            p=points@matrix[:3,:3]+matrix[3,:3]
            (rev if s['channel']=='reverse' else other).append(mesh((s['id'],i),p,f))
    lower=np.array([x[1] for x in other])
    upper=np.array([x[2] for x in other])
    for name,lo,hi,moving in rev:
        for index in np.nonzero(((hi>=lower)&(lo<=upper)).all(axis=1))[0]:
            sid,_,_,bvh=other[index]
            assert not moving.overlap(bvh),(k,name,sid)
    print('ADJ',k,len(rev),len(other),'clear',flush=True)

def main(args):
    global W
    detail = '--v558' in args
    if detail:
        from nacelle558 import refine, TARGETS
        W = ROOT/'models_src/reverse558'
    keys = [x for x in args if x in LENGTH] or (TARGETS if detail else LENGTH)
    for k in keys:
        if detail:
            assert k in TARGETS, k
            if '--clearance' not in args:
                for ext in ('json','blend','glb'):
                    assert (W/'original'/f'{k}.{ext}').is_file(), 'Stage v556 originals first (docs/reverse558.md)'
        if '--clearance' in args:
            clearance(k)
            continue
        src=W/'original'/(k+'.json')
        if not src.exists():
            src.parent.mkdir(exist_ok=True,parents=True)
            src.write_bytes((M/(k+'.json')).read_bytes())
        m=json.loads(src.read_bytes())
        assert not m['meta'].get('reverseDetail')
        e=Engine(k,m)
        e.profile_caps=detail
        e.build()
        if detail:
            refine(e)
        hits=scan(e,100 if '--quick' not in args else 10)
        if '--export' in args:
            assert not hits,k
            stage(e)


def read_motion(blob):
    offset=20+struct.unpack_from('<I',blob,12)[0]
    doc=json.loads(blob[20:offset])
    def unpack(idx):
        acc=doc['accessors'][idx]
        view=doc['bufferViews'][acc['bufferView']]
        width={'SCALAR':1,'VEC3':3,'VEC4':4}[acc['type']]
        return np.frombuffer(blob,'<f',acc['count']*width,offset+8+view.get('byteOffset',0)
                             +acc.get('byteOffset',0)).reshape(-1,width)
    tracks={}
    for anim in doc['animations']:
        for c in anim['channels']:
            s=anim['samplers'][c['sampler']]
            t=c['target']
            tracks[doc['nodes'][t['node']]['name'],t['path']]=(unpack(s['input']).ravel(),unpack(s['output']))
    return doc,tracks

def timeline(k,tracks,fps,driver=None):
    if k.startswith('an'):
        t,v=tracks['sleeve_L','translation']
    elif k in ('a338','a339'):
        t,v=tracks['Translating sleeve L','translation']
    else:
        t,v=tracks['bucket_L0' if k=='a318' else 'reverse_L0','rotation']
    if v.shape[1]==4:
        amt=np.arctan2(np.linalg.norm(v[:,:3],axis=1),np.abs(v[:,3]))
    else:amt=abs(v[:,0]-v[0,0])
    assert amt.max()>.1 and amt[-1]<1e-5
    # Align time to Blender frame 1. On a retained pivot the last sample
    # before retraction can be shy of the physical stop (notably BelugaXL).
    # Follow the driver's actual angle instead of stretching it to 100%.
    offset=1-round(float(t[0])*fps)
    full=abs(driver['angle'])/2 if driver else amt.max()
    assert abs(full-amt.max())<.001
    return [(round(float(ti)*fps)+offset,float(a)) for ti,a in zip(t,np.clip(amt/full,0,1))]

def stage(engine):
    k=engine.k
    source=W/'original'
    for ext,folder in [('blend','blender'),('glb','glb')]:
        fn=k+'.'+ext
        if not (source/fn).exists():(source/fn).write_bytes((M/folder/fn).read_bytes())
    bpy.ops.wm.open_mainfile(filepath=str(source/(k+'.blend')),load_ui=False,use_scripts=False)
    sc=bpy.context.scene
    sc.frame_set(1)
    xyz=lambda p:Vector((p[0],-p[2],p[1]))*engine.scale
    prefix='Panel ' if k.endswith('p2f') else ''
    root=sc.objects.get('Loading attitude') if k=='an178' else None
    def add(o,parent=None):
        sc.collection.objects.link(o)
        parent=parent or root
        if parent:
            o.parent=parent
            o.matrix_parent_inverse=parent.matrix_world.inverted()
    for n in engine.remove:
        ob=sc.objects.get(prefix+n)
        assert ob and ob.type=='MESH',(k,n)
        bpy.data.objects.remove(ob,do_unlink=True)
    for name in getattr(engine,'discard',[]):
        ob=sc.objects[name]
        assert not ob.children,(k,name)
        bpy.data.objects.remove(ob,do_unlink=True)
    def emit(entries,parent=None):
        for e in entries:
            if not e['name'].startswith(TAG):continue
            v,f=geometry([e])
            mesh=bpy.data.meshes.new(e['name'])
            mesh.from_pydata([xyz(p) for p in v],[],f.tolist())
            mesh.update()
            mesh.polygons.foreach_set('use_smooth',[True]*len(mesh.polygons))
            mesh.set_sharp_from_angle(angle=.82)
            key=TAG+' '.join(str(round(x,3)) for x in e['c'][:3])
            mat=bpy.data.materials.get(key)
            if not mat:
                mat=bpy.data.materials.new(key)
                mat.diffuse_color=e['c']
                mat.use_nodes=True
                bs=mat.node_tree.nodes.get("Principled BSDF")
                bs.inputs['Base Color'].default_value=e['c']
                bs.inputs['Metallic'].default_value=.12 if e['c'][0]>.75 else .46
                bs.inputs['Roughness'].default_value=.38
            mesh.materials.append(mat)
            obj=bpy.data.objects.new(e['name'],mesh)
            obj['partId']='engine'
            add(obj,parent)
    emit(engine.fixed)
    for s in engine.rev:
        obj=sc.objects[s['id']]
        emit(s['e'],obj)
    for s in engine.extra:
        joint=bpy.data.objects.new(s['id'],None)
        add(joint)
        joint.location=xyz(s['pv'])
        joint.rotation_mode='QUATERNION'
        joint.empty_display_size=.06
        joint['channel']='reverse'
        bpy.context.view_layer.update()
        emit(s['e'],joint)
    for jid, entries in getattr(engine,'rotors',{}).items():emit(entries,sc.objects[jid])
    _,old=read_motion((source/(k+'.glb')).read_bytes())
    driver=engine.rev[0] if engine.extra and engine.rev else None
    frames=timeline(k,old,sc.render.fps/sc.render.fps_base,driver)
    for frame,t in frames:
        matrices={}
        for s in engine.rev+engine.extra:
            mat=matrices[s['id']]=transform(s,t,matrices)
            if s not in engine.extra:continue
            ob=sc.objects[s['id']]
            pt=Vector(s['pv'])
            ob.location=xyz(mat@pt)
            q=mat.to_quaternion()
            ob.rotation_quaternion=Quaternion((q.w,q.x,-q.z,q.y))
            ob.scale=mat.to_scale()
            for path in ('location','rotation_quaternion','scale'):
                ob.keyframe_insert(data_path=path,frame=frame)
    sc.frame_set(1)
    bpy.context.preferences.filepaths.save_version=0
    for d in ('blender','glb'):(W/d).mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(W/'blender'/(k+'.blend')),compress=True,relative_remap=False)
    export()
    doc,tracks=read_motion((W/'glb'/(k+'.glb')).read_bytes())
    assert all(any(j==s['id'] for j,p in tracks) for s in engine.extra)
    assert sum(n['name'].startswith(TAG) for n in doc['nodes'])==engine.serial
    (W/(k+'.json')).write_text(json.dumps(engine.m,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    print('READY',k,engine.serial,len(tracks),flush=True)

if __name__=='__main__':
    main(sys.argv[sys.argv.index('--')+1:])
