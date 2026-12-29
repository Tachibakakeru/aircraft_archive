"""Verify the two classic DC-10s after web export. Run from the repository root."""
from base64 import b64decode
from itertools import chain, combinations
import sys
import json
from pathlib import Path

import numpy as np


def load(path):
    return json.loads(Path(path).read_bytes())


def mesh_stats(entries):
    faces = 0
    flat = {}
    for e in entries:
        vertices = np.frombuffer(b64decode(e['q']), '<u2').reshape(-1, 3)
        v = vertices * e['qs'] + e['qo']
        idx = np.frombuffer(b64decode(e['i']), '<u4' if e['iw'] == 4 else '<u2').reshape(-1, 3)
        assert np.isfinite(v).all() and idx.size and idx.max() < len(v), e['name']
        a, b, c = v[idx.T]
        count = int((np.cross(b - a, c - a) == 0).all(axis=1).sum())
        if count:
            flat[e['name']] = count
        faces += len(idx)
    assert not flat, (len(flat), list(flat.items())[:12])
    return faces


def geometry(entries, scale=1):
    # Compare packed topology, local shape and metric dimensions without
    # counting a change in livery or a 55.55 vs 55.54 m normalization as new.
    # Deliberately ignore locations: repeated identical subassemblies count once.
    return {(tuple(np.round(np.array(e['qs'])*65535*scale, 3)),
             e['q'], e['i']) for e in entries}


def tail_clearance(key, model):
    """Extra checks when running with Blender. Inspect the actual four leaves."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from check_transport_motion import Rig, tree, geometry as unpack

    rig = Rig(model)
    fin = tree(*unpack(model['parts']['vstab']))
    ids = [f'rudder_{i}{suffix}' for i in range(2) for suffix in ('', '_aft')]
    for t in np.linspace(-1, 1, 401):
        surfaces = {}
        for name in ids:
            v, f, _ = rig.at(name, {'rudder': float(t)})
            surfaces[name] = tree(v, f)
            assert not surfaces[name].overlap(fin), (key, name, t)
        for a, b in combinations(ids, 2):
            assert not surfaces[a].overlap(surfaces[b]), (key, a, b, t)
    print(key, 'compound rudder clearance, 401 positions passed')


def variant(key):
    pw = key == 'dc1040'
    model = load(f'models/{key}.json')
    cabin = load(f'models/interiors/{key}.json')
    assert key == model['meta']['model'] == cabin['id']
    joints = {s['id']: s for s in model['surfaces']}
    assert len(joints) == len(model['surfaces'])
    assert ('gear_center' in joints) == ('wheel_center' in joints) == pw
    assert sum(name.startswith('center_door_') for name in joints) == (4 if pw else 0)
    for j in range(2):
        base = f'rudder_{j}'
        aft = joints[base + '_aft']
        assert aft['parent'] == base and aft['channel'] == joints[base]['channel'] == 'rudder'
        assert 0 < aft['angle'] / joints[base]['angle'] < 1
    for side in 'LR':
        inner = joints['elevator_' + side]
        outer_leaf = joints['elevator_' + side + '_outer']
        assert inner['parent'] == outer_leaf['parent'] == 'trim_' + side
        assert inner['angle'] == outer_leaf['angle'] != 0
    if 'bpy' in sys.modules:
        tail_clearance(key, model)
    for side in 'LRC':
        rotor = joints['fan_' + side]
        assert sum(e['name'].startswith('Fan blade') for e in rotor['e']) == (46 if pw else 38)
        for suffix in ('-1', '1'):
            assert 'fan_cowl_' + side + suffix in joints
    for side in 'LR':
        for door in range(4):
            leaf = joints[f'entry{door}_{side}']
            assert leaf['parent'] == leaf['id'] + '_track'
            assert any('Cheatline' in e['name'] for e in leaf['e'])
    layout, rows, pitch = ('252', 9, 32) if pw else ('242', 8, 34)
    section = model['meta']['cabinSection']
    assert section['layout'] == cabin['layout'] == layout
    assert section['pitch'] == cabin['pitch'] == pitch
    assert not section['video'] and cabin['rows'] == rows
    body = model['parts']['fuselage']
    assert sum(e['name'].startswith('Cabin window pane') for e in body) == (108 if pw else 110)
    inset = 'dcnavy' if pw else 'dcgold'
    trim = 'navyseat' if pw else 'ochre'
    fabric = next(e for e in body if e['name'].endswith('economy ' + inset))
    seat = next(e for e in cabin['meshes'] if e['name'] == 'Seat row ' + trim)
    assert np.allclose(fabric['c'][:3], seat['c'][:3])
    assert cabin['seats'] == sum(map(int, layout)) * rows
    assert sum('needle' in s['id'] for s in cabin['rig']) == 12
    assert sum('Reverse lever' in s['id'] for s in cabin['rig']) == 3
    assert any(e['name'].startswith('Annex lower galley') for e in cabin['meshes'])
    # The equipment at the engineer's station must stay forward of the
    # aft bulkhead. A cord half buried in the wall looks like a dashed line.
    for e in cabin['meshes']:
        if e['name']=='Flight engineer rubber':
            z = np.frombuffer(b64decode(e['q']), '<u2')[2::3] * e['qs'][2] + e['qo'][2]
            assert z.max() < 1.782, (key, 'interphone fouls bulkhead')
    outer = mesh_stats(chain.from_iterable([*model['parts'].values(), *(s['e'] for s in joints.values())]))
    inner = mesh_stats(cabin['meshes'])
    print(key, 'exterior/interior triangles', outer, inner, 'pivots', len(joints), len(cabin['rig']))
    info = load(f'data/{key}.json')
    for p in info['parts'].values():
        for field in ['summary', 'fact', 'name']:
            assert all(p[field][la].strip() for la in ('zh', 'en', 'ja'))
        assert p['images']
        for im in p['images']:
            assert Path(im['src']).is_file() and im['author'] and im['source'] and im['license']
            if 'viewBox' in im:
                x, y, w, h, W, H = im['viewBox']
                assert min(w, h) > 0 and 0 <= x <= W-w and 0 <= y <= H-h
    length = 55.54 if pw else 55.55
    groups = {name: geometry(model['parts'][name], length / 12) for name in ('engine', 'wing')}
    for name in ('Flight instruments', 'Flight engineer', 'Seat row', 'Annex lower galley'):
        groups[name] = geometry(e for e in cabin['meshes'] if e['name'].startswith(name))
    return groups


if __name__ == '__main__':
    short, long = map(variant, ('dc1010', 'dc1040'))
    for group, a in short.items():
        b = long[group]
        assert a and b and a != b, group
        print(group, 'shared geometry groups', len(a & b), 'of', len(a), len(b))
