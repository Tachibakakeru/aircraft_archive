"""Append metre-space cockpit geometry. Child pivots use rest-pose world coordinates."""
import numpy as np
from detail_an225 import pack


def add(m, kit, name, channel=None, pivot=None, angle=0, axis=(1,0,0), slide=None, parent=None):
    if channel:
        assert pivot is not None and not any(j['id']==name for j in m['rig']), name
        joint=dict(id=name, channel=channel, pv=pivot, ax=axis, angle=angle, slide=slide)
        if parent:
            assert any(j['id']==parent for j in m['rig']), parent
            joint['parent']=parent
        m['rig'].append(joint)
    for mat,(v,f) in kit.groups.items():
        mesh=pack(name+' '+mat,mat,np.asarray(v)*7,f)
        if channel:
            mesh['joint']=name
        m['meshes'].append(mesh)
