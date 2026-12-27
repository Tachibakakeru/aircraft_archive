"""Flag identical major assemblies across unrelated aircraft. Colour is ignored.
Also report (not reject) shared structural layouts. Different hashes are not
proof of fidelity, so review photographs and cockpit controls with this report.
"""
from pathlib import Path
import collections
import base64
import hashlib
import itertools
import json
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
GROUPS = (
    'c182 c182t', 'c208 c208b', 'kingair260 kingair360 kingair360er',
    'm350 m500 m700', 'archerdx archerlx pilot100i', 'sr20 sr22 sr22t',
    'tbm910 tbm960', 'kodiak100 kodiak900', 'g400 g500 g600 g700 g800',
    'cl3500 cl650', 'global5500 global6500 global7500 global8000',
    'citationcj3 citationm2', 'citationlat citationlong',
    'phenom100ex phenom300ev', 'praetor500e praetor600e',
)
family = {k: g for g in GROUPS for k in g.split()}


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()


def cells(mesh):
    """Occupied 1 cm vertex bins in the shared interior coordinate system."""
    v = np.frombuffer(base64.b64decode(mesh['q']), '<u2').reshape(-1,3)
    xyz = np.rint((v * mesh['qs'] + mesh['qo']) * 100).astype(np.int64)
    assert np.abs(xyz).max() < 2048
    return set((xyz @ [4096**2,4096,1]).tolist())


def similar(regions):
    # Surface candidates for review, not a physical accuracy score. Compare
    # within each family too: a minor trim change can mask the same cockpit.
    for region, models in regions.items():
        closest = []
        for a,b in itertools.combinations(models,2):
            u,v = models[a],models[b]
            n = len(u & v)
            score = n / (len(u)+len(v)-n)
            if family.get(a,a) != family.get(b,b):
                closest.append((score,a,b))
            elif score >= .90:
                print(f'  Related {region}: {a} / {b} {score:.1%}')
        for score,a,b in sorted(closest,reverse=True)[:5]:
            print(f'  Review {region}: {a} / {b} {score:.1%}')


def report():
    counters = collections.defaultdict(lambda: collections.defaultdict(list))
    regions = collections.defaultdict(lambda: collections.defaultdict(set))
    for path in sorted((ROOT/'models/interiors').glob('*.json')):
        data = json.loads(path.read_bytes())
        k = path.stem
        kind = 'light' if data.get('light') else 'executive'
        assert k==data['id'] and json.loads((ROOT/'data'/path.name).read_bytes())['interior']==kind
        parts = collections.defaultdict(list)
        for mesh in data['meshes']:
            part = mesh['name'].rsplit(' ',1)[0]
            if part.startswith('Passenger row ') or part in ['Club cabin','Sidewall','Furnishing']:
                part = 'Cabin'
            if part == 'Cabin':
                regions['cabin'][k].update(cells(mesh))
            elif part in ('Avionics','Flight instruments','Pedestal','Quadrant','Throttle'):
                regions['panel + power'][k].update(cells(mesh))
            if part not in ['Cabin','Avionics','Flight instruments','Pedestal','Quadrant']:
                part = 'Cockpit other'
            parts[part].append(digest([mesh[x] for x in ('q','qo','qs','i')]))
        deck = []
        for part,mesh in parts.items():
            if part!='Cabin':
                deck.extend(mesh)
            if part!='Cockpit other':
                counters[(kind,part)][digest(sorted(mesh))].append(k)
        counters[(kind,'Complete deck')][digest(sorted(deck))].append(k)
        counters[(kind,'Both')][digest(sorted(deck+parts['Cabin']))].append(k)
    errors=[]
    for (group,part),pairs in counters.items():
        shared=[g for g in pairs.values() if len(g)>1]
        print(group,part,len(pairs),'/','%d'%sum(map(len,pairs.values())),shared)
        for ids in shared:
            if len({family.get(k,k) for k in ids})>1:
                errors.append((group,part,ids))
    similar(regions)
    assert not errors, errors


if __name__=='__main__':
    report()
