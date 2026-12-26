"""Compare exported local hinge rotations to the viewer's gear schedule.
Checks each stored frame, including strut doors and nested actuator pivots.
Run with Python + numpy. Applies to the two demo clocks listed below.
"""
import json
import struct
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1] / 'models'
STANDARD = 'l410ng visionjet acj220 cs100 cs300 a318 a332 a333 beluga b753 b748 dc9 md80 b717 b707 b727 dc10 md11 q400 bae146 a319 a320 baron kingair260 kingair360 kingair360er seminole da42 da62 p2006t icona5 an8 an10 an12 an24 an26 an30 an32 an132 an22 an70 an124 an71 an72 an74 an140 an148 an158 an178'.split()
CLOCKS = {'belugaxl': (1.52, 3.20), **dict.fromkeys(STANDARD, (1.0, 2.26))}


def errors(model):
    data = (ROOT / 'glb' / (model + '.glb')).read_bytes()
    size = struct.unpack_from('<I', data, 12)[0]
    doc = json.loads(data[20:20+size])

    def values(index):
        a = doc['accessors'][index]
        v = doc['bufferViews'][a['bufferView']]
        assert a['componentType'] == 5126 and not v.get('byteStride')
        offset = 28 + size + v.get('byteOffset', 0) + a.get('byteOffset', 0)
        width = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']]
        return np.frombuffer(data, '<f4', a['count'] * width, offset=offset).reshape(-1, width).astype(float)

    surfaces = json.loads((ROOT / (model + '.json')).read_bytes())['surfaces']
    legs = {r['id']: r for r in surfaces if r.get('channel') == 'gear'}
    duration, end = CLOCKS[model]
    anim, result = doc['animations'][0], {}
    for ch in anim['channels']:
        name = doc['nodes'][ch['target']['node']]['name']
        if name not in legs:continue
        slides = 'travel' in legs[name] and not legs[name]['angle']
        if ch['target']['path'] != ('translation' if slides else 'rotation'):
            continue
        r = legs[name]
        sm = anim['samplers'][ch['sampler']]
        times = values(sm['input']).ravel()
        # Source timeline starts at Blender frame 1, at 60 fps.
        t = times - times[0]
        assert t[-1] >= end and np.diff(t).max() < .017
        gear = np.clip(np.minimum(t, end - t) / duration, 0, 1)
        phase = np.interp(gear, *zip(*r['motion']))
        if slides:
            positions = values(sm['output'])
            # An absolute position check also detects an exporter dropping
            # the initial open pose. glTF is Y-up and stored in metres.
            from fleet44 import TYPES
            # In glTF, motion is relative to the parent hinge. A root
            # carriage retains the absolute origin of its rail.
            origin = np.array(r['pv'])
            if r.get('parent'):
                origin -= next(p['pv'] for p in surfaces if p['id']==r['parent'])
            expected = (origin + phase[:,None] * r['travel']) * ((76.25 if model=='b748' else TYPES[model].size[0])/12)
            err = np.max(np.linalg.norm(positions - expected, axis=1))
            assert err < .0002, (name, 'slide mismatch in metres', err)
            result[name] = 0.
            continue
        h = phase * r['angle'] * .5
        ref = np.column_stack((np.sin(h)[:, None] * r['ax'], np.cos(h)))
        q = values(sm['output'])
        q /= np.linalg.norm(q, axis=1)[:, None]
        ref /= np.linalg.norm(ref, axis=1)[:, None]
        err = 2 * np.arccos(np.clip(np.abs((q * ref).sum(axis=1)), 0, 1))
        result[name] = np.rad2deg(err.max())
    assert legs and set(result) == set(legs), (model, set(legs) - set(result))
    return result


if __name__ == '__main__':
    failed = []
    for model in sys.argv[1:] or CLOCKS:
        diff = errors(model)
        print(model, len(diff), 'hinges, peak error %.6f deg' % max(diff.values()), max(diff, key=diff.get))
        if max(diff.values()) > .005:
            failed.append(model)
    if failed:
        raise SystemExit('Out of sync: ' + ', '.join(failed))
