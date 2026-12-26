"""Profile and topology diagnostics on exported v2 meshes, independent of labels."""
import json,sys,hashlib,itertools
from pathlib import Path
import numpy as np
from check_airframe_profiles import inspect
from check_fleet454 import QA,ROOT,digest
from check_legacy_exports import LENGTH

def profile(k):
    cache=QA/'profiles'/(k+'.json')
    sig=digest(k)
    if cache.exists():
        v=json.loads(cache.read_bytes())
        if v['sig']==sig:return v
    sha,curve,count,flat=inspect(ROOT/f'models/{k}.json',limits=False)
    assert digest(k)==sig,(k,'changed during measurement')
    row=dict(sig=sig,mesh=sha,curve=curve.tolist(),faces=count,collapsed=flat)
    cache.parent.mkdir(exist_ok=True,parents=True)
    cache.write_text(json.dumps(row))
    return row

def measure(keys):
    data={k:profile(k) for k in keys}
    pairs=sorted((np.mean(np.abs(np.subtract(v['curve'],u['curve']))),j,k)
                 for (j,v),(k,u) in itertools.combinations(data.items(),2))
    for k,v in data.items():
        if v['collapsed']:print('collapsed',k,v['collapsed'])
    assert len({v['mesh'] for v in data.values()})==len(keys)
    for score,j,k in pairs[:25]:print(f'{score:.5f}',j,k)
    return data,pairs

if __name__=='__main__':
    ids=[r['id'] for r in json.loads((ROOT/'data/fleet.json').read_bytes())['aircraft'] if r['id'] not in LENGTH]
    measure(sys.argv[1:] or ids)
