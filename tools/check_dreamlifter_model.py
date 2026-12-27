"""Check the exported Dreamlifter: dimensions, hinges, ground contact and stowed gear envelope (stdlib only)."""
import json
import math
from pathlib import Path
from check_concorde_model import vertices

ROOT = Path(__file__).resolve().parents[1]
M = 71.68 / 12          # archive units → metres


def rotate(p, s, amount):
    motion = s.get('motion')
    if motion:
        for (begin, initial), (end, target) in zip(motion, motion[1:]):
            if begin <= amount <= end:
                amount = initial + (target-initial)*(amount-begin)/(end-begin)
                break
    a = s['angle'] * amount
    c, sn = math.cos(a), math.sin(a)
    ax, pv = s['ax'], s['pv']
    v = [p[k] - pv[k] for k in range(3)]
    cr = (ax[1]*v[2]-ax[2]*v[1], ax[2]*v[0]-ax[0]*v[2], ax[0]*v[1]-ax[1]*v[0])
    d = sum(ax[k]*v[k] for k in range(3))
    return tuple(pv[k] + s.get('travel',(0,0,0))[k]*amount + v[k]*c + cr[k]*sn + ax[k]*d*(1-c) for k in range(3))


def check():
    model = json.loads((ROOT/'models/dreamlifter.json').read_text(encoding='utf8'))
    by_id = {s['id']: s for s in model['surfaces']}
    assert sum('rpm' in s for s in model['surfaces']) == 4
    channels = {c['id'] for c in model['controls']}
    rest = [p for es in model['parts'].values() for e in es for p in vertices(e)]
    for s in model['surfaces']:
        assert s['part'] in model['parts'], s['id']
        assert s['e'] or any(child.get('parent')==s['id'] for child in model['surfaces']), s['id']
        assert s['channel'] in channels or (s['part'] == 'engine' and s['rpm'] > 0), s['id']
        assert abs(sum(v*v for v in s['ax'])-1) < 1e-6, s['id']
        assert 'parent' not in s or s['parent'] in by_id, s['id']
        rest += [p for e in s['e'] for p in vertices(e)]
    lo = [min(p[k] for p in rest)*M for k in range(3)]
    hi = [max(p[k] for p in rest)*M for k in range(3)]
    assert abs(hi[0]-lo[0]-71.68) < .1 and abs(hi[2]-lo[2]-64.4) < .2 and abs(hi[1]-21.54) < .1, (lo, hi)
    assert abs(lo[1]) < .03, lo                                   # tyres touch the ground
    counts = {c: sum(s['channel'] == c for s in model['surfaces']) for c in channels}
    assert counts['fan_cowl'] == 8 and all(
        s['part'] == 'engine' and abs(abs(s['angle'])-math.radians(52)) < 1e-6
        for s in model['surfaces'] if s['channel'] == 'fan_cowl'
    )
    # v456 has three elements per assembly plus the eight telescoping rails.
    triple = model['meta'].get('revision',0)>=456
    if triple:
        assert counts['swingtail']==4 and len(by_id['latch_pins']['e'])==21
        for side in ('L','R'):
            for i in (0,1):
                key=f'flap_{side}_{i}'
                for segment in ('_middle','_aft'):
                    assert by_id[key+segment]['parent']==key
    assert counts['flaps'] == (20 if triple else 14) and counts['gear'] == 31 and counts['spoilers'] == 12 and counts['slats'] == 28, counts
    assert counts['ailerons'] == 4 and counts['elevators'] == 4 and counts['rudder'] == 2, counts
    tyres = 0
    for s in model['surfaces']:
        if s['channel'] not in ('gear','steer','wheels'):
            continue
        for e in s['e']:
            pts = list(vertices(e))
            tyre = ' tyre' in e.get('name','').lower()
            tyres += tyre
            for amount in (.25, .5, .75, 1):
                for p in pts:
                    q, node = rotate(p, s, amount) if s['channel']=='gear' else p, s
                    while 'parent' in node:
                        node = by_id[node['parent']]
                        if node['channel']=='gear': q = rotate(q, node, amount)
                    x, y, z = (v*M for v in q)
                    assert amount < 1 or y < (4.977 if x > 25 else 4.70), (s['id'], x, y, z)   # nothing pokes through the wing / fairing top
                    if amount == 1 and tyre:                      # tyres stow inside nose / wing-to-body fairing
                        nose = 'nose' in node['id']
                        assert y > (2.2 if nose else 1.75) and abs(z) < (2.9 if nose else 4.35), (s['id'], x, y, z)
    assert tyres == 18, tyres
    print(f"Dreamlifter OK: {len(model['surfaces'])} hinges, {sum(counts.values())} channel bindings, 18 tyres, "
          f"{hi[0]-lo[0]:.2f} × {hi[2]-lo[2]:.2f} × {hi[1]:.2f} m")


if __name__ == '__main__':
    check()
