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
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
GROUPS = (
    'c182 c182t', 'c208 c208b', 'kingair260 kingair360 kingair360er',
    'm350 m500 m700', 'archerdx archerlx pilot100i', 'sr20 sr22 sr22t',
    'tbm910 tbm960', 'kodiak100 kodiak900', 'g400 g500 g600 g700 g800',
    'cl3500 cl650', 'global5500 global6500 global7500 global8000',
    'citationcj3 citationm2', 'citationlat citationlong',
    'an148 an158 an178', 'c5a c5b c5c c5m', 'an24 an26 an30 an32 an132',
    'an71 an72 an74', 'an28 an38', 'an12 an10', 'ask21 ask21b', 'p2012 p2012stol',
    'r44 r44cadet', 'md500e md530f',
    'crj100 crj200', 'erj135 erj140 erj145', 'f70 f100', 'c909 c909f',
    'cs100 cs300', 'a320p2f a321p2f a318 a319 a320 a321 a319n a320n a321n a321xlr',
    'b736 b737 b738 b739', 'b37m b38m b39m b3xm', 'b752 b753',
    'e170 e175 e190 e195 e190f', 'e190e2 e195e2', 'crj700 crj900 crj1000', 'atr42 atr72 atr422 atr423 atr4232 atr424 atr426',
    'a332 a332p2f a333 a333p2f a338 a339', 'a342 a343 a345 a346', 'a359 a35k', 'b788 b789 b78x',
    'b744 b748', 'b772 b772er b773 b77l b77w', 'b762 b763 b764',
    'dc1010 dc10 dc1040', 'b461 bae146 b463', 'rj70 rj85 rj100',
    'dhc6-400 dhc6300g', 'l410ng l410uvp', 'dh8a dh8b dh8c',
    'phenom100ex phenom300ev', 'praetor500e praetor600e',
)
family = {k: g for g in GROUPS for k in g.split()}


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()


def cells(mesh, origin=None):
    """Occupied 1 cm vertex bins in the shared interior coordinate system."""
    v = np.frombuffer(base64.b64decode(mesh['q']), '<u2').reshape(-1,3)
    points = v * mesh['qs'] + mesh['qo']
    if origin is not None:
        points -= origin
    xyz = np.rint(points * 100).astype(np.int64)
    assert np.abs(xyz).max() < 4096
    bins = set((xyz @ [8192**2,8192,1]).tolist())
    return {q + round(z * 100) for z in mesh['repeatZ'] for q in bins} if 'repeatZ' in mesh else bins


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
        for i,(score,a,b) in enumerate(sorted(closest,reverse=True)):
            if i>=5 and score<.85:continue
            print(f'  Review {region}: {a} / {b} {score:.1%}')


def report(only=()):
    counters = collections.defaultdict(lambda: collections.defaultdict(list))
    regions = collections.defaultdict(lambda: collections.defaultdict(set))
    folder=ROOT/'models/interiors'
    paths=[folder/(k+'.json') for k in sorted(set(only))] if only else sorted(folder.glob('*.json'))
    for path in paths:
        data = json.loads(path.read_bytes())
        k = path.stem
        kind = 'archive' if data.get('archive') else 'ga' if data.get('ga') else 'rotor' if data.get('rotor') else 'airliner' if data.get('airliner') else 'light' if data.get('light') else 'executive'
        assert k==data['id'] and json.loads((ROOT/'data'/path.name).read_bytes())['interior']==kind
        parts = collections.defaultdict(list)
        joints = {j['id']:j for j in data['rig']} if kind in ('rotor','ga','archive') else {}
        for mesh in data['meshes']:
            part = mesh['name'].rsplit(' ',1)[0]
            if kind in ('rotor','ga','archive'):
                if part.startswith('Cabin '):
                    part = 'Cabin'
                if kind in ('ga','archive'):
                    # Include individually named left/right and tandem panel sections.
                    if part.startswith(('Avionics','Flight instruments')):
                        part = 'Flight instruments'
                    elif part.startswith('Pedestal'):
                        part = 'Pedestal'
                if mesh.get('joint'):
                    regions[kind+' mechanisms'][k].update(cells(mesh))
                    # A small station shift can disguise a duplicate lever.
                    j = joints[mesh['joint']]
                    if kind in ('ga','archive') and j['channel'] in ('ailerons','power','rudder','flaps'):
                        regions[kind+' local '+j['channel']][k].update(cells(mesh,j['pv']))
                    elif j['channel'] in ('collective','ailerons'):
                        name = 'collective' if j['channel']=='collective' else 'cyclic'
                        regions['local '+name][k].update(cells(mesh,j['pv']))
                else:
                    region = kind+(' cabin' if part=='Cabin' else ' cockpit')
                    regions[region][k].update(cells(mesh))
            if data.get('deck551') or data.get('deck552') or data.get('deck553'):
                if part.startswith(('Undercarriage ', 'Gear selector', 'Gear indicator')):
                    part='Flight instruments'
                if part in ('Secondary pitch gate','Secondary pitch trim','Manual pitch trim','Manual trim gate','Starboard trim wheel','Port trim wheel','Elevator trim drum','Elevator trim bracket','Alternate pitch trim','Alternate trim stops'):
                    part='Pedestal'
            if data.get('deck550'):
                if part.startswith(('Cabin ', 'D lounge ')):part='Cabin'
                if part.startswith(('AT802 instrument', 'Avionics ', 'Pedestal G2')):part='Avionics'
            if kind == 'airliner' and part.startswith((
                'Annex ', 'Centre ', 'Service ', 'Tint ', 'Crown', 'Sidewall', 'Sun blind', 'Galley', 'Overhead lining',
                'Carry on', 'Hand baggage', 'Right bins', 'Left bins', 'Seat row',
                'Stowed trays', 'Aisle trays', 'Tray table', 'Tray mounts', 'Cabin light'
            )):
                part = 'Cabin'
            if data.get('freighter') and mesh['name'].startswith((
                'Cabin contour ', 'B763BCF ', 'CCF ', 'Main deck electric cargo door', 'Courier station ',
                'Transfer plates ', 'Contour unit ', 'Load restraint', 'Seat track', 'Auxiliary PDU'
            )):
                part = 'Cabin'
            if k=='cbj909' and mesh['name'].startswith(('CBJ conference suite', 'Club table', 'Conference extension')):
                part = 'Cabin'
            if part.startswith('Passenger row ') or part in ['Club cabin','Sidewall','Furnishing']:
                part = 'Cabin'
            if part == 'Cabin':
                regions['cabin'][k].update(cells(mesh))
                if data.get('widebody') and mesh['name'].startswith(('Seat row ', 'Centre bins ')):
                    # Ignore repetition count, station pitch and materials.
                    area='row' if mesh['name'].startswith('Seat') else 'centre bin'
                    regions[area][k].update(cells(dict(mesh, repeatZ=[0])))
            elif part in ('Avionics','Flight instruments','Pedestal','Quadrant','Throttle'):
                regions['panel + power'][k].update(cells(mesh))
            if part not in ['Cabin','Avionics','Flight instruments','Pedestal','Quadrant']:
                part = 'Cockpit other'
            parts[part].append(digest([mesh[x] for x in ('q','qo','qs','i')] + [mesh.get('repeatZ')]))
        assert parts.get('Cabin') and regions['panel + power'][k], k
        # Keep the original, combined airliner audit and also report this batch.
        groups = [kind, 'widebody'] if data.get('widebody') else [kind]
        deck = []
        for part,mesh in parts.items():
            if part!='Cabin':
                deck.extend(mesh)
            if part!='Cockpit other':
                for group in groups:
                    counters[(group,part)][digest(sorted(mesh))].append(k)
        for group in groups:
            counters[(group,'Complete deck')][digest(sorted(deck))].append(k)
            counters[(group,'Both')][digest(sorted(deck+parts['Cabin']))].append(k)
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
    report(sys.argv[1:])
