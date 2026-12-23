"""Compare archived, unposed v2 meshes. Positions are invariant to translation
and uniform scale per part. Transform/hinge layout, topology and paint are
deliberately different questions. Never label a model inaccurate by this alone.
"""
import argparse
import base64
import itertools
import json
from collections import defaultdict
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FAMILIES = [
    'a319n a320n a321n a321xlr', 'b37m b38m b39m b3xm',
    'a338 a339', 'a359 a35k', 'atr72 atr72f', 'e175 e190e2 e195e2',
    'b763f b77f b779 b78x', 'c909 c919 cl650', 'c5a c5b c5c c5m',
    'g400 g500 g600 g700 g800', 'global5500 global6500 global7500 global8000', 'cl3500 cl650',
    'c172 c182 c182t c206', 'c208 c208b', 'archerlx archerdx', 'da20 da40',
    'sr20 sr22 sr22t','p2010 pmentor','rv10 rv14','c208 kodiak900'
]


def positions(entry):
    if 'q' in entry:
        raw = np.frombuffer(base64.b64decode(entry['q']), '<u2').reshape(-1, 3)
        return raw * entry['qs'] + entry['qo']
    return np.frombuffer(base64.b64decode(entry['p']), '<f4').reshape(-1, 3)


def normalized(points, by_axis):
    low = points.min(axis=0)
    extent = points.max(axis=0) - low
    return (points-low) / np.maximum(1e-9, extent if by_axis else extent.max())


def geometry(path, by_axis=False):
    doc = json.loads(path.read_bytes())
    parts = defaultdict(list)
    for part, entries in doc['parts'].items():
        parts[part].extend(positions(e) for e in entries)
    for group in doc.get('surfaces', []):
        parts[group.get('part','wing')].extend(positions(e) for e in group['e'])
    parts = {k: np.vstack(v) for k,v in parts.items() if v}
    parts['whole'] = np.vstack(list(parts.values()))
    return {k: normalized(v, by_axis) for k,v in parts.items()}


def matches(left, right):
    return sorted(k for k in left.keys() & right.keys()
                  if left[k].shape == right[k].shape and
                  np.max(np.abs(left[k]-right[k])) < .0001)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory', type=Path, default=ROOT/'models')
    parser.add_argument('--by-axis', action='store_true',
                        help='Also match models stretched separately along each axis.')
    args = parser.parse_args()
    models = {p.stem:geometry(p, args.by_axis)
              for p in sorted(args.directory.glob('*.json'))}
    print(len(models), 'models')
    pairs = {p for family in FAMILIES for p in itertools.combinations(family.split(), 2)}
    for a,b in itertools.combinations(models, 2):
        same = matches(models[a],models[b])
        if 'whole' in same or (a,b) in pairs or (b,a) in pairs or len(same)>=4:
            print(a,b,','.join(same) or '-')
