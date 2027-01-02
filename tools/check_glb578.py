"""Check every v2 rotating shaft against GLB quaternion increments.
Run from the repository root. This checks animation direction, not physical RPM.
"""
from pathlib import Path
import json
import numpy as np

M=Path('models')
get=lambda p:json.loads(p.read_bytes())
def glbread(k):
 name={'a321':'a321_gear','a319n':'a319neo','a320n':'a320neo','a321n':'a321neo'}.get(k,k)
 p=M/'glb'/(name+'.glb')
 if not p.exists():return {},None
 buf=p.read_bytes();n=int.from_bytes(buf[12:16],'little')
 return json.loads(buf[20:20+n]),memoryview(buf)[28+n:]
def scan(k,rr):
 g,b=glbread(k)
 if not g:return ['file']*len(rr)
 def floats(i,d):
  a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];off=v.get('byteOffset',0)+a.get('byteOffset',0)
  return np.frombuffer(b,'<f4',a['count']*d,off).reshape(-1,d)
 out=[]
 for r in rr:
  rec=[]
  for a in g.get('animations',[]):
   for c in a['channels']:
    t=c['target']
    if t['path']=='rotation'and g['nodes'][t['node']].get('name')==r['id']:
     sam=a['samplers'][c['sampler']];q=floats(sam['output'],4).astype(float)
     u,v=q[:-1],q[1:]
     w=v[:,:3]*u[:,3:]-u[:,:3]*v[:,3:]-np.cross(v[:,:3],u[:,:3])
     dot=w@np.array(r['ax'])*np.sign(r['rpm'])*np.sign((u*v).sum(1))
     rec.append((round(float(dot.min()),5),round(float(dot.max()),5),len(q)))
  out.append(rec or 'missing')
 return out

def main():
    report={}
    bad=[]
    for row in get(Path("data/fleet.json"))["aircraft"]:
        k=row['id']
        ss=get(M/(k+'.json')).get("surfaces",[])
        rotors=[s for s in ss if s.get('rpm')]
        report[k]=scan(k,rotors) if rotors else []
        for s,t in zip(rotors,report[k]):
            if isinstance(t,str) or len(t)!=1 or t[0][0]<-.0001 or t[0][1]<=0:
                bad.append((k,s['id'],t))
    print(len(report),'aircraft,',sum(map(len,report.values())),'animated shafts')
    if bad:raise AssertionError(bad)
if __name__=="__main__":main()
