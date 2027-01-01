"""Blender -b --python-exit-code 1 -P tools/refine_tips568.py -- [model IDs]
Apply after base generators. See docs/wingtips568.md for references.
Edits only wingtip meshes. Stage all three forms and validate prior to install.
"""
from pathlib import Path
from base64 import b64decode, b64encode
import json
import struct
import sys
import shutil

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
M = ROOT / 'models'
WORK = ROOT / 'models_src/tips568'
# Length, span, outer trailing station, end chord (m). Station data from
# AC 2-2-0 and Boeing ACAP 2.2.4. End chords estimated from plan views.
SPEC = {
    'a342': (59.42, 60.30, 40.30, .87),
    'a343': (63.69, 60.30, 42.22, .87),
    'a345': (67.93, 63.45, 45.07, .96),
    'a346': (75.36, 63.45, 50.37, .96),
    'a380': (72.73, 79.75, 52.07, 1.00),
    'b764': (61.37, 51.92, 40.72, .84),
    'il963': (55.345, 60.105, 39.15, 1.03),
    'p180': (14.41, 14.35, None, None),
    'ascend': (16.05, 16.97, None, None),
    'f50': (25.25, 29., None, None),
    'da40': (8.06, 11.63, None, None),
}
# Small devices: centre of foot and outboard end, base and end chords,
# height, foot elevation, lateral radius and body thickness, in site units.
# The Foklet is a short end plate, not a long blended jet winglet.
FOILS = {
    'f50': (.582, .423, .475, .172, .210, 1.935, 6.863, .039),
    'p180': (-.114, -.416, .480, .132, .495, .976, 5.932, .048),
    'ascend': (.102, -.148, .552, .122, .252, 1.148, 6.305, .041),
    'da40': (1.568, 1.233, .847, .276, .545, 1.775, 8.588, .057),
}
SELECT = ('Winglet', 'Wingtip fence', 'Swept raked tip', 'EVO winglet',
          'Ascend winglet', 'Foklet', 'Upturned tip')


def vertices(e):
    return np.frombuffer(b64decode(e['q']), '<u2').reshape(-1, 3)*e['qs'] + e['qo']


def shape(k, v, lower):
    length, span, aft, chord = SPEC[k]
    scale = length/12
    sign = np.sign(v[:, 2].mean())
    if k in FOILS:
        x0, x1, c0, c1, rise, floor, z, depth = FOILS[k]
        # Rounded closed profiles with a small trailing radius.
        a = np.arange(32)*np.pi/16
        u = (1-np.cos(a))/2
        rows = []
        for t in np.linspace(0, 1, 19):
            r = t**(.76 if k=='ascend' else .9 if k=='p180' else 1.)
            chord = c0+(c1-c0)*r
            center = x0+(x1-x0)*t
            width = depth*(1-.58*t)*.5
            lat = span/2/scale - .46*depth
            offset = width*np.sin(a)*(1.25-.68*u)
            rows.append(np.column_stack([center+chord*(.5-u),
                                         np.full_like(u, floor+rise*t),
                                         sign*(z+(lat-z)*t+offset)]))
        rows = np.array(rows)
        rows[:, :, 2] *= span/2/scale/np.max(abs(rows[:, :, 2]))
        return rows
    # Preserve the mating ring, vertical profile and lateral station.
    # The old taper pivoted around mid-chord, pulling the aft edge forward.
    rows = v.copy().reshape(-1, 30 if k=='b764' else 40, 3)
    root = rows[0, :, 0]
    start = root.min()
    end = (length/2 - aft)/scale
    if k=='a380' and lower:
        end += .72/scale
        chord = 1.31
    for j, ring in enumerate(rows[1:], 1):
        t = j/(len(rows)-1)
        x = ring[:, 0]
        u = (x-x.min())/np.ptp(x)
        if k=='b764':
            # Horizontal raked extension, not an upright winglet.
            taper = t*(.81+.19*t)
        elif k=='a380':
            taper = 1-(1-t)**(1.55 if lower else 1.29)
        else:
            # Blend the broad modelling root into a narrower, swept blade.
            taper = .79*t + .21*(1-(1-t)**5)
        width = np.ptp(root)*(1-taper) + chord/scale*taper
        edge = start+(end-start)*t
        if k=='a380':
            edge += (.26 if lower else .65)*((1-(1-t)**4)-t)/scale
        elif k.startswith('a34') or k=='il963':
            edge += (.88 if k!='il963' else .32)*((1-(1-t)**4)-t)/scale
        # Narrow the profile thickness with the chord. Keep the span intact.
        ring[:, 1] = ring[:, 1].mean()+(ring[:, 1]-ring[:, 1].mean())*min(1,width/np.ptp(x))
        if k.startswith('a34') or k=='il963':
            # Sweep and rise develop together, keeping the heel rounded.
            y0=rows[0,:,1].mean()
            ring[:,1]+=(rows[-1,:,1].mean()-y0)*.48*(t-t**1.58)
        x[:] = edge+width*u
    return rows


def triangle_grid(rows):
    nr, n, _ = rows.shape
    faces=[]
    for j in range(nr-1):
        for i in range(n):
            a=j*n+i
            b=j*n+(i+1)%n
            faces.extend(((a,b,b+n),(a,b+n,a+n)))
    if n==32:
        for i in range(1,n-1):
            faces.extend(((0,i+1,i),((nr-1)*n,(nr-1)*n+i,(nr-1)*n+i+1)))
    else:
        # Bridge both sides of a thin airfoil instead of spanning the whole
        # cap with narrow triangles radiating from a single nose vertex.
        for i in range(n//2-1):
            j=n-1-i
            for a,b,c in [(i,i+1,j),(j,i+1,j-1)]:
                faces.extend(((c,b,a),((nr-1)*n+a,(nr-1)*n+b,(nr-1)*n+c)))
    return np.array(faces, dtype='<u2')


def packed(e, rows):
    v=rows.reshape(-1,3)
    f=triangle_grid(rows)
    lo=v.min(0)
    delta=np.ptp(v,axis=0)/65535
    q=np.rint((v-lo)/delta).astype('<u2')
    # Weld quantized seams before computing normals.
    q,idx=np.unique(q,axis=0,return_inverse=True)
    f=idx.reshape(-1)[f].astype('<u2')
    v=q*delta+lo
    a,b,c=v[f].transpose(1,0,2)
    assert np.all(np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-13)
    if np.sum(a*np.cross(b,c))<0:
        f=f[:,[0,2,1]]
    e.update(qo=lo.tolist(),qs=delta.tolist(),q=b64encode(q.tobytes()).decode(),
             i=b64encode(f.tobytes()).decode(),iw=2)
    return v, f


def update_gltf(g,buf,changes,*,local_space=False):
    # Retain accessor, node, animation and material IDs. Repack aligned views.
    edits={}
    for name,(points,normals,faces) in changes.items():
        node,=[n for n in g['nodes'] if n.get('name')==name]
        assert local_space or not any(i in node for i in ('matrix','translation','rotation','scale'))
        prim,=g['meshes'][node['mesh']]['primitives']
        attrs=prim['attributes']
        assert set(attrs)=={'POSITION','NORMAL'}
        # Mirrored parts may have shared index data before re-lofting.
        import copy
        ix=prim['indices']
        if sum(p.get('indices')==ix for m in g['meshes'] for p in m['primitives'])>1:
            index=copy.deepcopy(g['accessors'][ix])
            view=g['bufferViews'][index['bufferView']].copy()
            index['bufferView']=len(g['bufferViews'])
            g['bufferViews'].append(view)
            prim['indices']=len(g['accessors'])
            g['accessors'].append(index)
        for ix,data in [(attrs['POSITION'],points),(attrs['NORMAL'],normals),(prim['indices'],faces.flatten())]:
            a=g['accessors'][ix]
            j=a['bufferView']
            assert j not in edits and not a.get('byteOffset') and not g['bufferViews'][j].get('byteStride')
            assert sum(other.get('bufferView')==j for other in g['accessors'])==1
            a['count']=len(data)
            assert a['componentType']==(5123 if data.ndim==1 else 5126)
            for bound,fn in [('min',np.min),('max',np.max)]:
                if bound in a:a[bound]=np.atleast_1d(fn(data,axis=0)).tolist()
            edits[j]=data.tobytes()
    result=bytearray()
    for j,view in enumerate(g['bufferViews']):
        assert not view['buffer']
        off=view.get('byteOffset',0)
        raw=edits.get(j,buf[off:off+view['byteLength']])
        result.extend(bytes(-len(result)%4))
        view.update(byteOffset=len(result),byteLength=len(raw))
        result.extend(raw)
    result.extend(bytes(-len(result)%4))
    g['buffers'][0]['byteLength']=len(result)
    chunk=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode()
    chunk+=b' '*(-len(chunk)%4)
    return (struct.pack('<4sIII4s',b'glTF',2,28+len(chunk)+len(result),len(chunk),b'JSON')
            +chunk+struct.pack('<I4s',len(result),b'BIN\0')+result)

def run(k,install):
    length,span,*_=SPEC[k]
    scale=length/12
    web=M/f'{k}.json'
    blend=M/'blender'/f'{k}.blend'
    glb=M/'glb'/f'{k}.glb'
    m=json.loads(web.read_bytes())
    if m['meta'].get('tips568'):
        raise RuntimeError('Use original generator outputs as input, not the revised meshes')
    raw=glb.read_bytes()
    size=struct.unpack_from('<I',raw,12)[0]
    g=json.loads(raw[20:20+size])
    buf=raw[28+size:]
    bpy.ops.wm.open_mainfile(filepath=str(blend),load_ui=False,use_scripts=False)
    changes={}
    targets=[e for e in m['parts']['wingtip'] if e['name'].startswith(SELECT)]
    assert len(targets)==(4 if k=='a380' else 2)
    for e in targets:
        v=vertices(e)
        before=v.mean(0)
        prefix=('Panel ' if k in ('p180','ascend','f50','il963') else '')+e['name']
        candidates=[o for o in bpy.context.scene.objects if o.type=='MESH' and
                    (o.name==prefix or (prefix in ('Panel Foklet','Panel Ascend winglet','Panel EVO winglet') and o.name==prefix+'.001'))]
        ob,=[o for o in candidates if np.sign(np.mean([w.co.y for w in o.data.vertices]))==-np.sign(before[2])]
        assert not ob.parent and np.allclose(ob.matrix_world,np.eye(4)) and not ob.modifiers
        old=np.array([w.co for w in ob.data.vertices])[:,[0,2,1]]*[1,1,-1]
        assert np.allclose(old.min(0),v.min(0)*scale,atol=.002),(k,ob.name,old.min(0),v.min(0)*scale)
        lower=k=='a380' and ('001' in ob.name or '003' in ob.name)
        rows=shape(k,v,lower)
        assert rows[-1,:,0].mean()<rows[0,:,0].mean()-.002
        points,faces=packed(e,rows)
        mesh=ob.data
        assert mesh.users==1
        mesh.clear_geometry()
        mesh.from_pydata((points[:,[0,2,1]]*[1,-1,1]*scale).tolist(),[],faces.tolist(),shade_flat=False)
        mesh.update()
        assert not mesh.validate(verbose=False)
        normals=np.array([vert.normal for vert in mesh.vertices])[:,[0,2,1]]*[1,1,-1]
        assert np.allclose(np.linalg.norm(normals,axis=1),1,atol=.0001)
        changes[ob.name]=((points*scale).astype('<f4'),normals.astype('<f4'),faces)
    m['meta']['tips568']=True
    new=update_gltf(g,buf,changes)
    assert len(new)<25*1024**2
    dest=WORK/k
    dest.mkdir(parents=True,exist_ok=True)
    (dest/web.name).write_bytes(json.dumps(m,ensure_ascii=False,separators=(',',':')).encode())
    (dest/glb.name).write_bytes(new)
    bpy.context.preferences.filepaths.save_version=0
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(dest/blend.name),compress=True)
    if install:
        for p in [web,blend,glb]:
            shutil.copyfile(dest/p.name,p)
    print('PREPARED',k,len(changes),len(new)-len(raw),flush=True)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for k in ([i for i in args if not i.startswith('--')] or SPEC):
        run(k,'--install' in args)
