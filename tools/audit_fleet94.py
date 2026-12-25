"""Inventory of real wheel-bearing pivots and apertures in the 50 + 44 releases.
An articulated mechanism still needs manual reference and swept mesh checks.
"""
from pathlib import Path
from collections import Counter
import json, math, hashlib, argparse, base64

ROOT=Path(__file__).resolve().parents[1]

def load(path):
    return json.loads((ROOT/path).read_bytes())

def groups():
    current=load('tools/fleet44_references.json')
    previous=load('tools/airframe_references.json')
    assert len(current)==44 and len(previous)==50 and not set(current)&set(previous)
    return [(k,44,row['source']) for k,row in current.items()]+[(k,50,link) for k,link in previous.items()]

def inspect(k,batch,ref,name):
    d=load('models/'+k+'.json')
    s={r['id']:r for r in d['surfaces']}
    ctrl=[c['id'] for c in d['controls']]
    paths=[]
    for key,node in s.items():
        if node['channel']!='wheels':continue
        # These sailplane builds retract the main wheel only. The fixed
        # tailwheel (and optional nose roller) still spins on the ground.
        fixed=bool(d['meta'].get('sailplane') and key in ('tailwheel','nosewheel')
                   and not node.get('parent') and not any(node.get('travel',[])))
        path=[]
        while 'parent' in node:
            node=s[node['parent']]
            if node['channel']=='gear':
                values=[t for _,t in node.get('motion',[(0,0),(1,1)])]
                path.append((node['id'],round(math.degrees(abs(node['angle']*(values[-1]-values[0]))),2)))
        paths.append(dict(wheel=key,joints=path,fixed=fixed))
    moving=[w for w in paths if not w['fixed']]
    if 'gear' not in ctrl:gear='fixed'
    elif not moving:gear='inspect'
    elif any(not any(angle>=25 for _,angle in p['joints']) for p in moving):gear='translation'
    else:gear='pivot'
    doors=[r['id'] for r in s.values() if r['channel']=='gear' and
           any(word in r['id'] for word in ('door','bay','shield','cover','apron'))]
    body=hashlib.sha256()
    for e in d['parts']['fuselage']:
        for a in ['q','i']:body.update(base64.b64decode(e[a]))
        body.update(repr((e['qo'],e['qs'])).encode())
    return dict(id=k,batch=batch,name=name,source=ref,gear=gear,wheels=paths,doors=doors,
                controls=ctrl,body=body.hexdigest(),concept=bool(d['meta'].get('concept')))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('out',type=Path)
    dest=parser.parse_args().out
    names={r['id']:r['name'] for r in load('data/fleet.json')['aircraft']}
    rows=[inspect(k,b,url,names[k]) for k,b,url in groups()]
    for b in (44,50):
        print(b,Counter(r['gear'] for r in rows if r['batch']==b))
        print('inspect',*[r['id'] for r in rows if r['batch']==b and r['gear'] in ('translation','inspect')])
    dest.write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf8')

if __name__=='__main__':main()
