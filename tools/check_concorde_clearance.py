"""Blender background validation of the assembled production Concorde."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_transport_motion import Rig, ROOT


def check():
    model = json.loads((ROOT / 'concorde.json').read_bytes())
    rig = Rig(model)
    rig.sweep(100)
    # Check initial and final movement of the doors at 0.1% intervals.
    doors = {k for k in rig.dependencies['gear'] if 'door' in k}
    for i in range(1,41):
        for u in (i/1000, 1-i/1000):
            rig.sample({'gear':u}, 'gear', u, doors)
    # Middle and outer elevons on one side move in unison. Their extreme
    # positions against the inboard surface also cover the roll mixer.
    for pitch in (-1,0,1):
        for u in np.linspace(-1,1,41):
            rig.sample({'elevons':pitch, 'ailerons':float(u)}, 'outer motion', u,
                       rig.dependencies['elevons'] | rig.dependencies['ailerons'])
    # Gear doors clear a straightened nose fork. The wheel may still spin.
    for u in np.linspace(0,1,51):
        rig.sample({'gear':float(u),'wheels':float((u*7)%1)}, 'gear + rotation',u,
                   rig.dependencies['gear'])
    # Also exercise all of the ground openings together.
    channels = ['cabin_doors','service_door','engine_access','cargo_aft','lower_hold']
    for u in np.linspace(0,1,21):
        rig.sample(dict.fromkeys(channels,float(u)), 'service', u,
                   set.union(*(rig.dependencies[k] for k in channels)))
    # Exact component identities only: do not ignore any tyre, brake, door,
    # wing, linkage, body or installation contact by a broad name prefix.
    interfaces = {
        ('nose_gear','Fork','taxi-steer','Nose axle'),
        ('taxi-nose_gear-0','Nose hub','taxi-steer','Nose axle')
    }
    for side in (-1,1):
        leg = f'main_gear_{side}'
        for axle in (0,1):
            interfaces.add((leg,'Main wheel axle',f'taxi-{leg}-{axle}',leg+' hub'))
    issues = rig.report(lambda *p: p in interfaces)
    assert not issues, sorted(issues)
    assert interfaces == set(rig.contacts), 'check axle attachments'
    print('Concorde: 6 verified mounting interfaces, no other contacts in sampled travel.')


if __name__ == '__main__':
    check()
