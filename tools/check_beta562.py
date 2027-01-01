"""Verify reverse and feather animation, section signs and blade clearance."""
import sys,math,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from beta562 import *
from refine_reversers557 import tree
from mathutils import Matrix

def rotation(s,amt):
    return np.array(Matrix.Rotation(s['angle']*amt,3,Vector(s['ax'])))
def contacts(m):
    # Adjacent blades on every disk; sweep all blades against fixed structures
    # at multiple spindle angles. Do not count the bearings as blades.
    parts=m['parts']
    def swept(v,f):
        return v.min(0),v.max(0),tree(v,f)
    def intersects(a,b):
        return (a[0]<=b[1]).all() and (b[0]<=a[1]).all() and bool(a[2].overlap(b[2]))
    fixed=[(name,swept(*geometry(parts[name]))) for name in ['engine','fuselage','wing'] if parts.get(name)]
    seen=set()
    groups={}
    for p,b,shaft,leaf in blade_pairs(m):
        v,f=geometry(leaf['e'])
        groups.setdefault(shaft['id'],[]).append((v,f,p,b,shaft))
    # An-70 coaxial pairs share a shaft line. Check the full axial
    # envelope before rotation, so any azimuth and independent pitch
    # combination is covered when the swept intervals are disjoint.
    if 'prop_L0a' in groups:
        for name,group in groups.items():
            if not name.endswith('a'):continue
            rear=groups[name[:-1]+'b']
            def extent(blades):
                low,high=math.inf,-math.inf
                for v,f,p,b,r in blades:
                    assert abs(r['ax'][0])>.99999
                    for step in range(-50,51):
                        s=p if step>0 else b
                        pv=np.array(s['pv'])
                        x=(v-pv)@rotation(s,abs(step)/50)[0]+pv[0]
                        low=min(low,x.min())
                        high=max(high,x.max())
                return low,high
            gap=extent(group)[0]-extent(rear)[1]
            print('COAXIAL',name,round(gap,5))
            assert gap>0
    for name,group in groups.items():
        n=len(group)
        for i in range(-50,51):
            blades=[]
            for v,f,p,b,shaft in group:
                hinge=b if i<0 else p
                pv=np.array(hinge['pv'])
                q=(v-pv)@rotation(hinge,abs(i)/50).T+pv
                here=swept(q,f)
                for other in blades:
                    if intersects(other,here):seen.add((name,'adjacent',i))
                blades.append(here)
                if i%10:continue
                origin=np.array(shaft['pv'])
                for angle in np.linspace(0,math.tau/n,6,endpoint=False):
                    position=(q-origin)@np.array(Matrix.Rotation(angle,3,Vector(shaft['ax']))).T+origin
                    if position[:,1].min()<-1.e-4:seen.add((name,'ground',i))
                    pose=swept(position,f)
                    for key,mesh in fixed:
                        if intersects(mesh,pose):seen.add((name,key,i))
    return sorted(seen)

def rest_geometry(m,doc,raw,sc):
    # Verify the actual displayed geometry of the edited blades. This catches
    # a reversed grip/inverse parent, lost dynamic parent, or reflected mesh.
    nodes=doc['nodes']
    lookup={n['name']:n for n in nodes}
    offset=28+struct.unpack_from('<I',raw,12)[0]
    def acc(index):
        a=doc['accessors'][index]
        v=doc['bufferViews'][a['bufferView']]
        assert not v.get('byteStride')
        return np.frombuffer(raw,'<f4',3*a['count'],offset+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,3)
    delta=0
    for pitch,beta,rotor,leaf in blade_pairs(m):
        link=lookup[rotor['id']]
        scale=np.linalg.norm(link['translation'])/np.linalg.norm(rotor['pv'])
        assert 0.5<scale<6
        center=np.array(link['translation'])
        for grip in (pitch,beta):
            center=center+np.array(lookup[grip['id']].get('translation',[0,0,0]))
        assert np.linalg.norm(center/scale-pitch['pv'])<.0001
        def vertices(name,origin,entries):
            a=[]
            b=[]
            for q in entries:
                n=nodes[q]
                if 'mesh' not in n:continue
                obj=sc.objects[n['name']]
                assert 'rotation' not in n
                x=origin+np.array(n.get('translation',[0.,0.,0.]))
                for prim in doc['meshes'][n['mesh']]['primitives']:
                    a.append(x+acc(prim['attributes']['POSITION'])*n.get('scale',[1,1,1]))
                mat=np.array(obj.matrix_world)
                src=np.empty(len(obj.data.vertices)*3,'f')
                obj.data.vertices.foreach_get('co',src)
                real=src.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]
                b.append(real[:,[0,2,1]]*[1,1,-1])
            ref=geometry(name)[0]*scale
            def bounds(pos):
                return np.array([pos.min(0),pos.max(0)])
            return max(np.abs(bounds(np.vstack(l))-bounds(ref)).max() for l in (a,b))
        delta=max(delta,vertices(leaf['e'],center,lookup[leaf['id']]['children']))
    if m['meta'].get('beta562') and 'fuselage/fuselage' in lookup:
        e=next(e for e in m['parts']['fuselage'] if e['name']=='fuselage/fuselage')
        delta=max(delta,vertices([e],np.zeros(3),[nodes.index(lookup[e['name']])]))
    return delta

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def verify(k,install):
    paths3=paths(k)
    file,gfile,bfile=paths3
    m=read(W/file if k in LIMITS else M/file)
    values=summary(m)
    assert values['max'][1]<0 and values['min'][2]>70 and values['min'][0]>0,(k,values)
    clashes=contacts(m)
    result=dict(angles=values,contacts=clashes)
    if k in LIMITS:
        bpy.ops.wm.open_mainfile(filepath=str(W/bfile),load_ui=False,use_scripts=False)
        sc=bpy.context.scene
        sc.frame_set(sc.frame_start)
        doc,tr=read_motion((W/gfile).read_bytes())
        orig,prior=read_motion((ORIG/gfile.name).read_bytes())
        o=read(ORIG/file.name)
        turns={r['id']:r.get('rpm') for r in o['surfaces']}
        nodes={n['name']:n for n in doc['nodes']}
        parent={doc['nodes'][i]['name']:n['name'] for n in doc['nodes'] for i in n.get('children',[])}
        poses={}
        def profile(s):
            name=s['id']
            if name in poses:return poses[name]
            ts,qs=tr[name,'rotation']
            axis=norm(s['ax'])
            turn=np.unwrap(2*np.arctan2(qs[:,:3]@axis,qs[:,3]))
            turn-=np.round(turn[0]/(2*math.pi))*2*math.pi
            obj=sc.objects[name]
            assert np.isfinite(turn).all()
            assert np.allclose(np.linalg.norm(qs,axis=1),1,atol=.00001)
            if s.get('rpm'):
                sign=np.sign(s['rpm'])
                assert (np.diff(turn)*sign).sum()>1,(name,turn[0],turn[-1])
                if s['rpm']==turns[name]:return turn
            else:
                assert parent[name]==obj.parent.name==s['parent'],(name,parent[name],obj.parent.name,s['parent'])
                assert abs((turn/s['angle']).max()-1)<.0001 and (turn/s['angle']).min()>-.001,(name,turn.min(),turn.max())
            assert obj.rotation_mode=='AXIS_ANGLE'
            ad=obj.animation_data
            fcs=ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
            frames=np.rint((ts-ts[0])*(sc.render.fps/sc.render.fps_base))+sc.frame_start
            for index,target in enumerate([turn,axis[0],-axis[2],axis[1]]):
                c=fcs.find('rotation_axis_angle',index=index)
                assert np.allclose([c.evaluate(t)for t in frames],target,atol=.00006),(name,index)
            poses[name]=turn
            return turn
        for p,b,r,leaf in blade_pairs(m):
            profile(r)
            a=profile(b)
            q=profile(p)
            assert len(a)==len(q) and np.max(np.abs(a*q))<.00001,(k,p['id'])
            if k in ('l410ng','l410uvp'):
                for i in nodes[p['id']]['children']:
                    n=doc['nodes'][i]
                    obj=sc.objects[n['name']]
                    assert obj.scale.x==-1 and n['scale']==[-1,1,1]
                    trans=obj.matrix_local.to_translation()
                    assert np.allclose([trans.x,trans.z,-trans.y],n['translation'],atol=.00001)
        assert prior.keys()<=tr.keys()
        for pair,(t,x) in prior.items():
            if pair[1]=='rotation' and pair[0] in poses:continue
            assert np.array_equal(x,tr[pair][1]) and np.array_equal(t,tr[pair][0]),pair
        error=rest_geometry(m,doc,(W/gfile).read_bytes(),sc)
        print('REST',k,round(error*1000,4),flush=True)
        assert error<.001,(k,error)
        result.update(bounds_mm=round(error*1000,4),samples=sum(map(len,poses.values())),tracks=len(poses))
        if install and not clashes:
            for path in paths3:
                assert digest(M/path) in (digest(ORIG/path.name),digest(W/path)),(k,path,'modified locally')
            for path in paths3:
                swap=W/(k+'.swap')
                swap.write_bytes((W/path).read_bytes())
                swap.replace(M/path)
                assert digest(M/path)==digest(W/path)
            result['installed']=True
    (W/(k+'-checked.json')).write_text(json.dumps(result))
    print('CHECK',k,len(clashes),clashes[:1],result.get('tracks','-'),flush=True)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for k in [s for s in args if not s.startswith('--')]or PROPS:
        assert k in PROPS
        verify(k,'--install' in args)
