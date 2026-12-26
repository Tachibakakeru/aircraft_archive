"""Blender -b -P tools/build_airframe_batch.py -- [--export] <ids...>"""
import sys,runpy,traceback,json
from pathlib import Path
import bpy
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from build_bizjets import JETS
from fleet44 import TYPES as fleet44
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


# Importing the mesh cleanup helper must never rerun a production build.
args=sys.argv[sys.argv.index('--')+1:] if __name__=='__main__' else []
failed=[]
for id in args:
    if id.startswith('--'):continue
    if id in ('belugaxl','l410ng','visionjet','acj220','baron','seminole','p2006t','icona5','an8','an22','an70','an71','an72','an74','an124','an140','an148','an158','an178','an2','an14','an28','an38','extrang'):script=id
    elif id in ('a318','a319','a320'):script='a32ceo'
    elif id in ('a332','a333'):script='a333'
    elif id in ('beluga',):script='beluga'
    elif id in ('b736','b737','b738','b739'):script='737max_blender'
    elif id in ('crj700','crj900','b762','b763','b764','b772','b773','b788','b789'):script='widebody_c909'
    elif id in ('a343','a346','a380'):script='airbus_quad'
    elif id in ('e170','e190'):script='e175_blender'
    elif id in ('b752','b753'):script='b753'
    elif id in ('b744','b748'):script='b748'
    elif id in ('dc9','md80','b717',):script='dc9_family'
    elif id in ('b707',):script='b707'
    elif id in ('b727',):script='b727'
    elif id in ('dc10','md11',):script='dc10_md11'
    elif id in ('q400',):script='q400'
    elif id in ('bae146',):script='bae146'
    elif id in ('cs100','cs300'):script='a220'
    elif id in ('c929','c939'):script='comac_studies'
    elif id in ('p2012','p2012stol'):script='traveller'
    elif id in ('xcub','carboncub'):script='cubpair'
    elif id=='c408':script='courier'
    elif id=='dhc6-400':script='otter'
    elif id in ('an24','an26','an30','an32','an132'):script='an24_an26'
    elif id in ('an10','an12'):script='an10_an12'
    elif id in ('da42','da62'):script='diamond'
    elif id in ('kingair260','kingair360','kingair360er'):script='kingair'
    elif id in fleet44:script='fleet44'
    elif id in ('h125','h130','h135','h140','h145','h160','h175','h215','h225','bell505','bell407','bell429','bell412','bell525','aw109','aw119','aw169','aw189','aw09','r22','r44','r44cadet','r66','md500e','md530f','s92'):script='h125'
    elif id in helicopters:script='rotorcraft'
    elif id in ('ventus3','arcus','as33me','ask21b','ask21'):script='sailplanes'
    elif id in ('explorer','sling2','kodiak100','da50','m700','tbm910','tbm960','denali','pc12pro'):script='tourers'
    elif id in ('c172','c182','c182t','c206','c208','c208b','da20','da40','sr20','sr22','sr22t','kodiak900','rv10','rv14','slingtsi','velise','pa28'):script='ga_blender'
    elif id in JETS:script='bizjets'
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
