"""Blender background audit. Probe the exported cabin in metres from every saved eye.
A hit outside the default lens is reported separately: the user can turn in place.
Usage: blender -b -P tools/check_interior_sightlines.py -- [ids ...]
"""
import json
from pathlib import Path
import sys
import math
import re
from collections import defaultdict

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from airlift_equipment import unpack


def probe(k):
    m = json.loads((ROOT / "models/interiors" / (k + ".json")).read_bytes())
    # The viewer appends close-ups after the original numbered stations.
    existing = any('tiller' in words[1].lower() or '轉向手輪' in words[0]
                   for words in m.get('labels',m.get('extraLabels',[])))
    for joint in m['rig']:
        if joint['channel']!='steer' or not joint.get('view'):
            continue
        if existing:
            existing=False
            continue
        view=joint['view']
        m['views'].append(dict(eye=np.add(joint['pv'],view['eye']),
                               target=np.add(joint['pv'],view['target']),fov=view['fov']))
    points, faces, index, targets = [], [], [], defaultdict(list)
    count = 0

    def add(v, f, joint=None):
        nonlocal count
        points.append(v)
        faces.append(f.astype('i') + count)
        count += len(v)
        index.extend([joint] * len(f))
        if joint:
            # Aim at opaque triangle centres rather than the empty centre of a wheel.
            tri = v[f]
            area = np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)
            order = area.argsort()[::-1]
            sample = np.unique(np.r_[order[:9], order[::max(1,len(order)//10)]])
            targets[joint].extend(tri[sample].mean(axis=1))

    for e in m['meshes']:
        v, f = unpack(e)
        for z in e.get('repeatZ', [0]):
            joint = e.get('joint')
            if e['name'].startswith('Tint glass '):
                joint = 'Tint rocker'
            add(v + (0.,0.,z), f, joint)
    for d in m['displays']:
        x,y,z = d['centre']
        nr = m.get('rotor') and d['kind'] in ('eng','sys','dial','pfd','mcp')
        # Match executiveScreen's discs. A rectangular proxy blocks the corners.
        if re.fullmatch(r'dial|attitude|hsi|engine[1-6]', d['kind']):
            corners = [(0.,0.)] + [(math.cos(i*math.pi/32),math.sin(i*math.pi/32)) for i in range(64)]
            face = [(0, i+1, (i+1)%64+1) for i in range(64)]
        else:
            corners = [(-1,-1),(1,-1),(1,1),(-1,1)]
            face = [(0,1,2),(0,2,3)]
        add(np.array([[x+i*d['w']/2,y+j*d['h']/2,z] for i,j in corners]),
            np.array(face), 'Rotor speed display' if nr else None)
    tree = BVHTree.FromPolygons(np.concatenate(points).tolist(), np.concatenate(faces).tolist(), all_triangles=True)
    seen, straight, near, hits = {}, {}, {}, {}
    for i,view in enumerate(m['views'], 1):
        eye = Vector(view['eye'])
        look = (Vector(view['target'])-eye).normalized()
        right = look.cross(Vector((0,1,0))).normalized()
        up = right.cross(look)
        half = math.tan(view['fov'] * math.pi / 360)
        for joint, sample in targets.items():
            if joint in straight:
                continue
            for target in sample:
                path = Vector(target) - eye
                z = look.dot(path)
                framed = z > .01 and abs(up.dot(path)) < half*z*.93 and abs(right.dot(path)) < half*z*1.45
                if not framed and joint in seen:
                    continue
                _,normal,j,_ = tree.ray_cast(eye,path.normalized(),path.length+.004)
                if j is not None and index[j] == joint and normal.dot(path)<0:
                    seen[joint] = i
                    hits[joint] = [i, *[round(float(t),7) for t in target]]
                    if framed:
                        straight[joint] = i
                        break
        count = 0
        for u in range(-12,13):
            for v in range(-8,9):
                direction = look + (right*u+up*v)*half/8
                _, normal, j, dist = tree.ray_cast(eye,direction.normalized())
                if j is not None and (normal.dot(direction) > .001 or dist < .022):
                    count += 1
        if count:
            near[i] = count
    return dict(id=k, views=len(m['views']), targets=len(targets),
                hidden=sorted(set(targets)-set(seen)), turn=sorted(set(seen)-set(straight)),
                camera=near, best=straight, hits=hits)


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for k in args or sorted(f.stem for f in (ROOT/'models/interiors').glob('*.json')):
        print('SIGHT', json.dumps(probe(k),separators=(',',':')),flush=True)
