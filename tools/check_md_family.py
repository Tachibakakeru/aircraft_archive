"""Run after rebuilding all six MD-80/90 examples. Uses the shipped meshes."""
from collections import Counter
from pathlib import Path
import base64
import hashlib
import json
import numpy as np

from cabin_decks import LENGTH

ROOT = Path(__file__).resolve().parents[1] / 'models'
ROWS = dict(md81='333333', md80='223333', md83='333333', md87='33333',
            md88='333333', md90='222333')


def signature(rows):
    # Ignore mesh labels, colours, material names, and mesh ordering.
    values = [[r.get(key) for key in ('qo','qs','q','i','repeatZ')] for r in rows]
    return hashlib.sha256(''.join(sorted(map(json.dumps, values))).encode()).hexdigest()


def checked_faces(k, meshes):
    """Inspect the final quantized meshes, where thin details can collapse."""
    count = 0
    for row in meshes:
        points = np.frombuffer(base64.b64decode(row['q']), '<u2').reshape(-1, 3).astype(np.int64)
        indices = np.frombuffer(base64.b64decode(row['i']), '<u'+str(row['iw'])).reshape(-1, 3)
        assert np.isfinite(points * row['qs'] + row['qo']).all(), (k, row['name'])
        # Integer cross-products make zero-area faces detectable even on a
        # tiny part. Flat axes use a nonzero placeholder step in the exporter.
        tri = points[indices]
        normals = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0])
        assert np.all(normals.any(axis=1)), ('collapsed face', k, row['name'])
        count += len(indices)
    return count


def length(row, k):
    x = np.frombuffer(base64.b64decode(row['q']), '<u2')[::3].astype(float)
    return np.ptp(x) * row['qs'][0] * LENGTH[k] / 12


def inspect(k):
    body = json.loads((ROOT / (k+'.json')).read_bytes())
    inside = json.loads((ROOT / 'interiors' / (k+'.json')).read_bytes())
    screens = Counter(p['kind'] for p in inside['displays'])
    assert screens['mdEis'] == int(k == 'md90'), k
    assert screens['attitude'] == (3 if k in ('md81','md83') else int(k in ('md87','md90'))), k
    assert screens['standby'] == int(k in ('md80','md88')), k
    section = body['meta']['cabinSection']
    layouts = section.get('rowLayouts', [section['layout']]*section['rows'])
    assert layouts == ['2'+r for r in ROWS[k]], (k,layouts)
    stations = []
    for cls, code in [('first','22'),('economy','23')]:
        samples = {tuple(e['repeatZ']) for e in inside['meshes']
                   if e['name'].startswith('Cabin '+cls+' ')}
        assert len(samples) == int(code in layouts), (k,cls,samples)
        if samples:
            positions, = samples
            assert len(positions) == layouts.count(code), (k,code,positions)
            stations.extend(positions)
    exterior = section.get('rowStations', np.arange(len(layouts))*section['pitch']*.0254)
    assert np.allclose(np.diff(stations), np.diff(exterior)), k
    static = [m for meshes in body['parts'].values() for m in meshes]
    moving = [m for surf in body['surfaces'] for m in surf['e']]
    assert sum(m['name'].startswith('Nacelle strake ') for m in static+moving)==2
    for side in ('L','R'):
        meshes = next(s['e'] for s in body['surfaces'] if s['id']=='sleeve_'+side) if k=='md90' else static
        chine, = [m for m in meshes if m['name']=='Nacelle strake '+side]
        assert abs(length(chine,k)-dict(md87=3.08,md90=1.736).get(k,1.699)) < .001, k
    by_name = Counter(m['name'].split('.')[0] for m in static)
    assert by_name['Tank inspection plate']==8 and by_name['Lens ferrule']==2, k
    assert by_name['Radome crown']==int(k=='md80'), k
    assert bool(by_name['Tank guard'])==(k=='md83'), k
    print(k,'rows',layouts,'rig',len(inside['rig']),'views',len(inside['views']),
          'triangles',checked_faces(k,static+moving),checked_faces(k,inside['meshes']))
    cabin = [m for m in inside['meshes'] if m['name'].startswith('Cabin ')]
    flight = [m for m in inside['meshes'] if not m['name'].startswith('Cabin ')]
    return tuple(map(signature,(static+moving,flight,cabin)))


if __name__ == '__main__':
    fingerprints = [inspect(k) for k in ROWS]
    for name, column in zip(('airframe','flight deck','cabin'),zip(*fingerprints)):
        assert len(set(column)) == len(ROWS), ('Identical export',name)
    print('6 distinct examples per view, mixed cabins aligned and nacelle strakes attached')
