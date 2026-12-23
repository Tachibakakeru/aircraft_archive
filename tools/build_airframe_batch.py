"""Blender -b -P tools/build_airframe_batch.py -- [--export] <ids...>"""
import sys,runpy,traceback,json
from pathlib import Path
import bpy
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from rotorcraft_specs import TYPES as helicopters
from export_blender_glb import export
import build_dreamlifter_blender as d

def prune_quantized_faces(path):
    """Very short edges can collapse only after v2 packing. Keep intact
    vertices, UV order, component membership and all rig data."""
    import numpy as np
    from base64 import b64decode,b64encode
    model=json.loads(path.read_bytes())
    groups=list(model['parts'].values())+[s['e'] for s in model['surfaces']]
    removed=0
    for group in groups:
        for e in group:
            pts=np.frombuffer(b64decode(e['q']),'<u2').reshape(-1,3)*e['qs']
            faces=np.frombuffer(b64decode(e['i']),'<u%d'%e['iw']).reshape(-1,3)
            a,b,c=pts[faces.T]
            keep=np.linalg.norm(np.cross(b-a,c-a),axis=1)>=1e-11
            if not keep.all():
                assert keep.any(),path.name
                removed+=int((~keep).sum())
                e['i']=b64encode(faces[keep].tobytes()).decode()
    if removed:
        path.write_text(json.dumps(model,separators=(',',':')),encoding='utf-8')
        print('Omitted',removed,'collapsed faces',path.name)


args=sys.argv[sys.argv.index('--')+1:]
failed=[]
for id in args:
    if id.startswith('--'):continue
    if id in helicopters:script='rotorcraft'
    elif id in ('ventus3','arcus','as33me','ask21b'):script='sailplanes'
    elif id in ('kodiak100','explorer','sling2'):script='ga_blender'
    else:script='light_aircraft'
    d.RIG.clear()
    d.OBJECTS.clear()
    d.BY_NAME.clear()
    d.M.clear()
    try:
        sys.argv=['blender','--',id]
        if '--export-only' not in args:
            runpy.run_path(str(HERE/f'build_{script}.py'),run_name='__main__')
            prune_quantized_faces(HERE.parent/'models'/(id+'.json'))
        else:
            bpy.ops.wm.open_mainfile(filepath=str(HERE.parent/f'models/blender/{id}.blend'))
        if '--export' in args or '--export-only' in args:
            export()
        print('READY',id,flush=True)
    except Exception:
        traceback.print_exc()
        print('FAILED',id,flush=True)
        failed.append(id)
if failed:raise RuntimeError(failed)
