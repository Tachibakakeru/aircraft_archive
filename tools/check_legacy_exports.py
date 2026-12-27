"""Check the 24 replacement airframes, including both axes of compound hinges.
Run from repo root with: python tools/check_legacy_exports.py [ids...]
"""
import json
from pathlib import Path
import struct
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1] / 'models'
LENGTH = dict(a343=63.69, a346=75.36, a380=72.73, b736=31.24, b737=33.63,
              b738=39.47, b739=42.11, b744=70.66, b752=47.32, b762=48.51,
              b763=54.94, b764=61.37, b772=63.73, b773=73.86, b788=56.72,
              b789=62.81, crj700=32.48, crj900=36.24, e170=29.90, e190=36.24,
              atr42=22.67, citation=16.0, pa28=7.25, ask21=8.35)
CLASSIC = {'a343','a346','a380','b744','b752'}

def check(k):
    model = json.loads((ROOT / (k+'.json')).read_bytes())
    stem='a321_gear' if k=='a321' else k+'eo' if k in ('a319n','a320n','a321n') else k
    assert (ROOT/'blender'/(stem+'.blend')).stat().st_size > 10240
    buf = (ROOT/'glb'/(stem+'.glb')).read_bytes()
    magic, version, size, n = struct.unpack_from('<4sIII',buf)
    assert magic == b'glTF' and version == 2 and size == len(buf)
    doc = json.loads(buf[20:20+n])
    anim = doc['animations'][0]
    def read(index, width):
        a = doc['accessors'][index]
        view = doc['bufferViews'][a['bufferView']]
        assert a['componentType']==5126 and not view.get('byteStride')
        start = 28+n+view.get('byteOffset',0)+a.get('byteOffset',0)
        return np.frombuffer(buf,'<f4',a['count']*width,start).reshape(-1,width).astype(float)
    tracks = {}
    for ch in anim['channels']:
        target = ch['target']
        tracks[doc['nodes'][target['node']]['name'],target['path']] = anim['samplers'][ch['sampler']]
    assert doc['meshes'] and tracks
    surfaces = {s['id']:s for s in model['surfaces']}
    count = rails = arms = vanes = 0
    lcf = k=='dreamlifter' and model['meta'].get('revision',0)>=456
    for key,r in surfaces.items():
        vane = lcf and key.startswith('flap_')
        if 'travel' in r and (vane or key.startswith('rail_flap_') or r['channel']=='cabin_doors'):
            sm=tracks[key,'translation']
            time=read(sm['input'],1).ravel()*(60 if k in CLASSIC else 24)-1
            if r['channel']=='flaps':
                if vane:vanes+=1
                else:rails+=1
                profile=[(0,0),(49,1),(96,.61),(134,0)] if k in CLASSIC else [(0,0),(60,1),(120,0)]
            else:
                arms+=1
                profile=[(0,0),(120,0),(141,1),(159,1),(180,0)]
            assert time[-1]>=profile[-1][0]-.002 and np.diff(time).max()<1.001
            pos=np.interp(time,*zip(*profile))
            start=np.array(r['pv'])
            if r.get('parent'):start-=surfaces[r['parent']]['pv']
            delta=read(sm['output'],3)-(start+pos[:,None]*r['travel'])*LENGTH[k]/12
            diff=np.linalg.norm(delta,axis=1).max()
            assert diff<.00025,(k,key,'track',diff)
        tail = lcf and r['channel']=='swingtail'
        if not tail and r['channel']!='gear' and not (k=='concorde' and r['channel']=='nose'): continue
        for axis, width in [('rotation',4),('translation',3)]:
            if axis=='rotation' and not r['angle']:continue
            if axis=='translation' and not r.get('travel'):continue
            sm=tracks[key,axis]
            fps=60 if k in CLASSIC else 30 if k=='atr42' else 24
            time=read(sm['input'],1).ravel()*fps-1
            end=135.6 if k in CLASSIC else 135 if k=='citation' else 120
            assert np.diff(time).max()<1.001 and time[-1]>=end
            if tail:
                assert time[-1]>=4.97*fps-.001
                u=np.minimum(time/fps-2.4,4.97-time/fps)/.94
            elif k=='atr42':
                u=np.minimum(time/40,(80-time)/30)
            else:
                u=np.minimum(time,end-time)/60
            phase=np.interp(np.clip(u,0,1),*zip(*r['motion']))
            actual=read(sm['output'],width)
            if axis=='translation':
                origin=np.array(r['pv'])
                if 'parent' in r:origin-=surfaces[r['parent']]['pv']
                ref=(origin+phase[:,None]*r['travel'])*LENGTH[k]/12
                diff=np.linalg.norm(actual-ref,axis=1).max()
                assert diff<.00025,(k,key,axis,diff)
            else:
                h=phase*r['angle']/2
                ref=np.column_stack((np.sin(h)[:,None]*r['ax'],np.cos(h)))
                for arr in [ref,actual]:arr/=np.linalg.norm(arr,axis=1)[:,None]
                diff=np.rad2deg(2*np.arccos(np.clip(np.abs((actual*ref).sum(axis=1)),0,1))).max()
                assert diff<.005,(k,key,axis,diff)
            count+=1
    if lcf:
        assert vanes==12 and rails==8,(k,vanes,rails)
    assert count or k in ('pa28','ask21')
    print(k,len(doc['meshes']),'meshes',len(tracks),'animation tracks',count,'gear/nose/tail checks',rails,'rails',arms,'arms',vanes,'LCF flap elements')
    return count

if __name__=='__main__':
    total=0
    failed=[]
    for k in sys.argv[1:] or LENGTH:
        try:
            total+=check(k)
        except (AssertionError,KeyError) as err:
            print(k,repr(err))
            failed.append(k)
    print(total,'gear/nose channels')
    if failed:raise SystemExit('Check: '+', '.join(failed))
