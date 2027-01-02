"""Blender -b -P tools/gear_scan573.py -- poses scan [ids]"""
import json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from scan_flight_motion import scan
root=Path('models_src/gear573')
folder,output,*keys=sys.argv[sys.argv.index('--')+1:]
out=root/output
out.mkdir(exist_ok=True,parents=True)
for k in keys or [a['id'] for a in json.loads(Path('data/fleet.json').read_bytes())['aircraft']]:
    file=k+'.json'
    poses=json.loads((root/folder/file).read_bytes())['outer']
    res=scan(k,False,poses,{'gear','steer','wheels'})
    (out/file).write_text(json.dumps(res),encoding='utf8')
    print(k,res['poses'],len(res['contacts']),flush=True)
