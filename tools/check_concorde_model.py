"""Check exported geometry, hinges and fleet registration using only the stdlib."""
import json
import math
from array import array
from base64 import b64decode
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def vertices(entry):
    q=array('H',b64decode(entry['q']))
    return [tuple(q[i+k]*entry['qs'][k]+entry['qo'][k] for k in range(3)) for i in range(0,len(q),3)]


def posed(surface, entry, amount):
    start=surface.get('start',0)
    turn=max(0,min(1,(amount-start)/(1-start))) if start else amount
    if "motion" in surface:
        motion=surface["motion"]
        for (lo,a),(hi,b) in zip(motion,motion[1:]):
            if amount<=hi:
                turn=a+(b-a)*(amount-lo)/(hi-lo)
                break
    angle=surface['angle']*turn
    c,s=math.cos(angle),math.sin(angle)
    ax=surface['ax']; pivot=surface['pv']
    slide=entry.get('slide',[0,0,0]); t=max(0,min(1,amount/entry.get('slideEnd',1)))
    for p in vertices(entry):
        v=[p[k]+slide[k]*t-pivot[k] for k in range(3)]
        cross=(ax[1]*v[2]-ax[2]*v[1],ax[2]*v[0]-ax[0]*v[2],ax[0]*v[1]-ax[1]*v[0])
        dot=sum(ax[k]*v[k] for k in range(3))
        yield tuple(pivot[k]+v[k]*c+cross[k]*s+ax[k]*dot*(1-c) for k in range(3))

def check():
    model=json.loads((ROOT/'models/concorde.json').read_text(encoding='utf8'))
    assert model['meta']['format']==2
    original=[s for s in model['surfaces'] if not s['id'].startswith(('access-','taxi-','bucket-'))]
    assert sum('rpm' not in s for s in original)==31
    assert sum('rpm' in s for s in model['surfaces'])==4
    channels={c['id'] for c in model['controls']}
    points=[]
    entries=[e for entries in model['parts'].values() for e in entries]
    for s in model['surfaces']:
        assert s['part'] in model['parts']
        assert s['e'] or any(child.get('parent')==s['id'] for child in model['surfaces'])
        assert s['channel'] in channels or (s['part']=='engine' and s['rpm']>0)
        assert abs(sum(v*v for v in s['ax'])-1)<1e-6
        assert len(s['pv'])==3 and all(math.isfinite(v) for v in s['pv'])
        entries.extend(s['e'])
    for e in entries:
        q=array('H',b64decode(e['q'])); idx=array('H',b64decode(e['i']))
        assert len(q)%3==0 and len(idx)%3==0 and max(idx)<len(q)//3
        pos=[tuple(q[i+k]*e['qs'][k]+e['qo'][k] for k in range(3)) for i in range(0,len(q),3)]
        assert all(math.isfinite(v) for p in pos for v in p)
        points.extend(pos)
    bounds=[(min(p[k] for p in points),max(p[k] for p in points)) for k in range(3)]
    assert abs(bounds[0][1]-bounds[0][0]-12)<.01, bounds
    assert abs(bounds[2][1]-bounds[2][0]-25.56*12/62.10)<.01, bounds
    assert abs(bounds[1][0])<.001, bounds
    scale=12/62.10
    assert abs(bounds[1][1]/scale-11.40)<.03, bounds
    hinges={s['id']:s for s in model['surfaces']}
    assert abs(hinges['nose_gear']['pv'][0]/scale-11.79)<.01
    assert abs(hinges['main_gear_1']['pv'][0]/scale+6.4)<.01
    assert abs(abs(hinges['main_gear_1']['pv'][2])/scale-3.86)<.01
    assert len(hinges)==71 and len(channels)==14
    assert model['meta']['elevonMix'] and model['meta']['takeoffNose']==.55
    for name,count in [('elevons',2),('ailerons',4),('rudder',2),('wheels',5)]:
        assert sum(s.get('channel')==name for s in hinges.values())==count
    for side in (-1,1):
        truck=[e for e in hinges[f'main_gear_{side}']['e'] if e.get('truckHardware')]
        assert any(e['name'].startswith('Water deflector') for e in truck)
        assert all(e.get('slideEnd')==.30 and abs(e['slide'][1]/scale-.2)<.001 for e in truck)
    for wheel in (s for s in hinges.values() if s['channel']=='wheels'):
        nose='nose' in wheel['id']
        tyres=[e for e in wheel['e'] if ' tyre' in e['name']]
        assert len(tyres)==2
        for tyre in tyres:
            pts=vertices(tyre)
            dims=[(max(v[i] for v in pts)-min(v[i] for v in pts))/scale for i in range(3)]
            d,w=(31,10.75) if nose else (47,15.75)
            assert all(abs(v-inch*.0254)<.001 for v,inch in zip(dims,[d,d,w]))
    # Full travel, not just the neutral mesh: engine spans must never be swept by elevons.
    engines=[p for e in model['parts']['engine'] for p in vertices(e)]
    nacelle_min=min(abs(p[2])/scale for p in engines)
    nacelle_max=max(abs(p[2])/scale for p in engines)
    for s in model['surfaces']:
        if s['channel'] in ('elevons','ailerons'):
            for amount in (-1,-.5,0,.5,1):
                lateral=[abs(p[2])/scale for e in s['e'] for p in posed(s,e,amount)]
                assert max(lateral)<nacelle_min or min(lateral)>nacelle_max, s['id']
        if s['id'].startswith('bumper_') or s['id']=='tail_bumper':
            for u in (0,.15,.5,.8,.9,1):
                for e in s['e']:
                    for x,z,y in posed(s,e,u):
                        x,z,y=x/scale,z/scale,y/scale
                        assert -26.4<x<-23.5 and abs(y)<.83 and 3.82<z<6.45,(x,y,z)
                        if u==1 and s['id']=='tail_bumper':
                            assert abs(y)<.334 and z>5.56,(x,y,z)
            continue
        if s['channel'] in ('gear','steer','wheels'):
            leg=s
            while leg.get('parent'):
                leg=next(item for item in model['surfaces'] if item['id']==leg['parent'])
            for amount in (0,.15,.3,.5,.75,1):
                for e in s['e']:
                    if 'slide' in s: e=dict(e,slide=s['slide'],slideEnd=s['slideEnd'])
                    for x,height,lateral in posed(leg,e,amount):
                        x,height,lateral=x/scale,height/scale,abs(lateral)/scale
                        # Upper skin envelopes: catches the old rigid brace above the wing.
                        roof=4.65
                        if lateral<1.435: roof=max(roof,5.4+1.66*math.sqrt(1-(lateral/1.435)**2))
                        if -8.1<=x<=-4.9 and lateral<2.1:
                            roof=max(roof,min(4.43,4.1+1.2*math.sqrt(1-(lateral/2.1)**2)))
                        assert height<roof+.02,(s['id'],amount,x,height,lateral)
                        if amount==1:
                            body=(lateral/1.435)**2+((height-5.4)/1.66)**2<=1.02
                            bay=-8.1<=x<=-4.9 and height<=4.45 and (lateral/2.1)**2+((height-4.1)/1.2)**2<=1.02
                            root_bay=-7.2<x<-4.65 and 1.45<lateral<4.04 and 3.62<height<4.42
                            wing=-14<x<0 and 1<lateral<4.1 and 4.16<height<4.65
                            door="door_" in s["id"] and ((-7.83<x<-4.7 and lateral<4.1 and 3.03<height<3.21) or (11.52<x<16.37 and lateral<.558 and 3.72<height<3.89))
                            assert body or bay or root_bay or wing or door,(s['id'],'outside stowed envelope',x,height,lateral)
    # Regression: old outer elevons projected in front of the wing leading edge.
    for s in model['surfaces']:
        if s['channel'] in ('elevons','ailerons'):
            assert abs(s['pv'][0]/scale+14.448)<.01
            for e in s['e']:
                assert e['qo'][0] < s['pv'][0]
    nose=next(s for s in model['surfaces'] if s['id']=='nose')
    assert abs(math.degrees(nose['angle'])-12.5)<1e-6 and nose['ax'][2]<0
    assert nose['motion']==[[0,0],[.25,0],[.55,.4],[1,1]]
    assert abs(math.degrees(nose['angle'])*nose['motion'][2][1]-5)<.001
    panes=[e for e in nose['e'] if e['name'].startswith('Sliding visor pane')]
    assert len(panes)==6 and all(e['slide'][0]>0>e['slide'][1] and e['slideEnd']==.25 for e in panes)
    assert sum(s.get('channel')=='intake' for s in hinges.values())==8
    assert sum(e['name'].startswith('Seat pan') for e in model['parts']['fuselage'])==100
    for key,count in [('cabin_doors',2),('service_door',4),('engine_access',8),('reverse',8)]:
        assert sum(s.get('channel')==key and not s['id'].endswith('-arm') for s in hinges.values())==count,key
    fleet=json.loads((ROOT/'data/fleet.json').read_text(encoding='utf-8'))
    assert next(a for a in fleet['aircraft'] if a['id']=='concorde')['has3d']
    assert (ROOT/'models/blender/concorde.blend').is_file()
    assert (ROOT/'assets/thumb_concorde.png').is_file()
    print(f'Concorde OK: {len(entries)} meshes, 31 primary hinges, metre ratios, ground contact, valid v2 indices.')

if __name__=='__main__': check()
