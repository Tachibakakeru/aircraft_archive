"""Stage approved Falcon 8X model convention (not a confirmed shaft specification). Run in Blender."""
import sys, json
from pathlib import Path
import numpy as np
from base64 import b64decode
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
import power578 as exporter
exporter.W=root/'models_src/power580/candidate'
exporter.DIRECTION={'f8x':1}
exporter.CLOCK=set()
def load(p):
    return json.loads(p.read_bytes())
m=load(root/'models/f8x.json')
fans=[s for s in m['surfaces'] if s.get('rpm')]
assert {s['id'] for s in fans}=={'fan_L','fan_R','fan_C'}
for s in fans:
    v=[]
    for e in s['e']:
        if not e['name'].startswith('Fan blade'):continue
        q=np.frombuffer(b64decode(e['q']),'<u2').reshape(-1,3)
        pts=(q*e['qs']+e['qo']-np.array(s['pv'])).reshape(-1,5,3)
        # Tip front two samples can be a single quantization step apart.
        assert np.diff(pts[:,:,0],axis=1).max() <= 1.01*e['qs'][0]
        assert np.all(pts[:,0,0] > pts[:,-1,0])
        leading,trailing=pts[:,0],pts[:,-1]
        v.extend(np.cross(trailing,leading)[:,0]/np.linalg.norm(trailing[:,1:],axis=1))
    assert len(v)==198 and min(v)>0 and s['ax'][0]<-.999 and abs(s['rpm'])==541
    print('blade sections',s['id'],len(v),min(v),max(v))
    s['rpm']=-541
exporter.bake('f8x')
assert load(exporter.W/'f8x/f8x.json')==m
