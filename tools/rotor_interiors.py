"""Helicopter crew stations and cabins, in metres, +X right, +Y up, -Z forward.

python tools/rotor_interiors.py [h145 ...]
See models/blender/rotor-interiors.md for the scope, sources and rebuild procedure.
"""
from importlib import import_module
import json
import sys

import numpy as np

from executive_interiors import Interior, ROOT

GROUPS = {
    'ec': 'h125 h130 h135 h140 h145',
    'super': 'h160 h175 h215 h225 s92',
    'bell': 'bell505 bell407 bell429 bell412 bell525',
    'leo': 'heli aw109 aw119 aw169 aw189 aw09',
    'rob': 'r22 r44 r44cadet r66',
    'md': 'md500e md530f'
}
BUILDERS = {k: group for group, keys in GROUPS.items() for k in keys.split()}


def shoulder_webbing(kit, mat, path, width, thickness):
    """Fold the shoulder belt over the seatback without flipping its skin.

    Measure the direction in the seat's side elevation. Slice the strap
    normal to that direction, including at the crown as the belt turns back.
    """
    route = np.asarray(path, dtype=float)
    sections = [route[0]]
    for before, corner, after in zip(route, route[1:], route[2:]):
        p = .8 * corner + .2 * before
        q = .8 * corner + .2 * after
        for t in np.linspace(0, 1, 6):
            sections.append((1-t)**2*p + 2*(1-t)*t*corner + t**2*q)
    sections.append(route[-1])
    vertices, faces = kit.groups[mat]
    start = len(vertices)
    tangent = np.diff(sections, axis=0)[:, 1:]
    tangent /= np.linalg.norm(tangent, axis=1)[:, None]
    for i, (x, y, z) in enumerate(sections):
        mid = tangent[max(i-1, 0)] + tangent[min(i, len(tangent)-1)]
        dy, dz = mid / np.linalg.norm(mid)
        for left, depth in ((-1,-1), (1,-1), (1,1), (-1,1)):
            d = depth * thickness * .5
            vertices.append((x + left*width*.5, y + d*dz, z - d*dy))
        if i:
            for j in range(4):
                a = start + i*4 + j
                b = start + i*4 + (j+1)%4
                faces.extend(((a-4,b-4,b), (a-4,b,a)))
    end = len(vertices)-4
    faces.extend(((start,start+2,start+1), (start,start+3,start+2),
                  (end,end+1,end+2), (end,end+2,end+3)))


class Rotor(Interior):
    def __init__(self,k):
        self.id=k
        self.meshes,self.rig,self.displays,self.chairs,self.views=[],[],[],[],[]

    def build(self):
        meta=import_module('rotor_'+BUILDERS[self.id]).build(self,self.id)
        assert len(self.views)==len(meta['labels'])>=8
        assert all(len(words)==3 and all(words) for words in meta['labels'])
        return dict(format=2,id=self.id,rotor=True,units='m',views=self.views,
                    displays=self.displays,rig=self.rig,meshes=self.meshes,**meta)


if __name__=='__main__':
    out=ROOT/'models/interiors'
    out.mkdir(exist_ok=True)
    for k in sys.argv[1:] or BUILDERS:
        model=Rotor(k).build()
        from deck550 import refit
        refit(k,model)
        from deck555 import finish
        finish(k,model)
        (out/(k+'.json')).write_bytes(json.dumps(model,separators=(',',':')).encode())
        print(k,model['deck'],len(model['views']),len(model['rig']),model['seats'],flush=True)
