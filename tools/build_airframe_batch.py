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

from packed_geometry import prune_quantized_faces

# Importing the mesh cleanup helper must never rerun a production build.
args=sys.argv[sys.argv.index('--')+1:] if __name__=='__main__' else []
failed=[]
original_wheel=d.wheel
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
    elif id in ('dc10','dc1010','dc1040','md11',):script='dc10_md11'
    elif id in ('q400',):script='q400'
    elif id in ('bae146','b461','b463','rj70','rj85','rj100'):script='bae146'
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
    elif id in ('b37m','b38m','b39m','b3xm'):script='737max_blender'
    elif id in ('e190e2','e195e2'):script='e195e2_blender'
    elif id=='e175':script='e175_blender'
    elif id in ('a338','a339','c919','a35k','a359'):script='c919_a35k_blender'
    elif id in ('b779','b77f','b78x','c909','b763f'):script='widebody_c909'
    elif id in 'g400 g500 g600 g700 g800 cl3500 cl650 global5500 global6500 global7500 global8000'.split():script='business_jets'
    elif id in ('c5a','c5b','c5c','c5m'):script='c5m_blender'
    elif id in ('a319n','a320n','a321n','a321xlr','a321'):script='neo454'
    elif id=='dreamlifter':script='lcf454'
    elif id in fleet44:script='fleet44'
    elif id in ('h125','h130','h135','h140','h145','h160','h175','h215','h225','bell505','bell407','bell429','bell412','bell525','aw109','aw119','aw169','aw189','heli','aw09','r22','r44','r44cadet','r66','md500e','md530f','s92'):script='h125'
    elif id in helicopters:script='rotorcraft'
    elif id in ('ventus3','arcus','as33me','ask21b','ask21'):script='sailplanes'
    elif id in ('explorer','sling2','kodiak100','da50','m700','tbm910','tbm960','denali','pc12pro'):script='tourers'
    elif id in ('c172','c182','c182t','c206','c208','c208b','da20','da40','sr20','sr22','sr22t','kodiak900','rv10','rv14','slingtsi','velise','pa28','archerlx','archerdx','p2010','pmentor'):script='ga_blender'
    elif id in JETS:script='bizjets'
    else:script='light_aircraft'
    import airliner_detail as detail
    d.wheel=detail.wheel if script in ('737max_blender','business_jets','widebody_c909','e175_blender','e195e2_blender','c919_a35k_blender') else original_wheel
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
            stem='a321_gear' if id=='a321' else id+'eo' if id in ('a319n','a320n','a321n') else id
            bpy.ops.wm.open_mainfile(filepath=str(HERE.parent/f'models/blender/{stem}.blend'))
        if '--export' in args or '--export-only' in args:
            export()
        print('READY',id,flush=True)
    except Exception:
        traceback.print_exc()
        print('FAILED',id,flush=True)
        failed.append(id)
if failed:raise RuntimeError(failed)
