"""Audit the v2 display meshes, ignoring paint, filenames and rig labels.
Run with normal Python and NumPy. --before can point at a folder of older JSONs.
Profile distances rank candidates for visual comparison, not design accuracy.
"""
from argparse import ArgumentParser
from base64 import b64decode
from collections import defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = Path(__file__).with_name('airframe_references.json')


def inspect(file, *, limits=True):
    model = json.loads(file.read_bytes())
    assert model['meta']['format'] == 2, file
    parts = list(model['parts'].items())
    parts.extend((item.get('part'), item['e']) for item in model['surfaces'])
    all_points, body = [], []
    count = degenerate = 0
    digest = sha256()
    for part, items in parts:
        for e in items:
            q = np.frombuffer(b64decode(e['q']), '<u2').reshape(-1, 3)
            xyz = q * e['qs'] + e['qo']
            f = np.frombuffer(b64decode(e['i']), '<u%d' % e['iw']).reshape(-1, 3)
            assert len(f) and f.max() < len(q) and np.isfinite(xyz).all(), file
            a, b, c = xyz[f[:, 0]], xyz[f[:, 1]], xyz[f[:, 2]]
            cross = np.cross(b-a, c-a)
            degenerate += int((np.sum(cross*cross, axis=1) < 1e-22).sum())
            count += len(f)
            all_points.append(xyz)
            digest.update(xyz.round(6).tobytes())
            digest.update(f.tobytes())
            if part in ('cockpit','windshield','fuselage'):
                body.append(xyz)
    cloud = np.vstack(all_points)
    if limits:assert abs(cloud[:, 1].min()) < .012 and count < 230000, file
    # Sample normalised heights and half-widths along the length. Exclude
    # rotors, wings and undercarriage to catch reuse underneath added details.
    hull = np.vstack(body) if body else cloud
    hull = (hull - hull.min(axis=0)) / np.ptp(hull, axis=0)
    grid = np.linspace(.01, .99, 50)
    curves = []
    for col in (1, 2):
        for sign in (-1, 1):
            y = np.full(len(grid), -np.inf)
            np.maximum.at(y, np.minimum(49, (50*hull[:,0]).astype(int)), sign*hull[:,col])
            valid = np.isfinite(y)
            curves.extend(np.interp(grid, grid[valid], y[valid]))
    return digest.hexdigest(), np.array(curves), count, degenerate


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument('--before', type=Path)
    p.add_argument('models', nargs='*')
    args = p.parse_args()
    ids = args.models or list(json.loads(REFERENCE.read_text('utf-8')))
    matches = defaultdict(list)
    profiles = {}
    unchanged = []
    for key in ids:
        name = key + '.json'
        digest, curves, count, flat = inspect(ROOT/'models'/name)
        matches[digest].append(key)
        profiles[key] = curves
        if args.before and inspect(args.before/name)[0] == digest:
            unchanged.append(key)
        print(f'{key:14} {count:7} triangles, {flat:4} collapsed')
    duplicates = [v for v in matches.values() if len(v)>1]
    print('Models',len(ids),'identical geometry',duplicates)
    if args.before:
        print('Unchanged geometry',unchanged)
    scores = sorted((np.mean(abs(profiles[a]-profiles[b])),a,b) for a,b in combinations(ids,2))
    for score,a,b in scores[:12]:
        print(f'{score:.5f}  {a} / {b}')
    assert not duplicates, duplicates


if __name__ == '__main__':
    main()
