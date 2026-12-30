"""D:\blender.exe -b -P tools/export_civil539.py -- <poses> [ids]"""
import sys,runpy,json
from pathlib import Path
folder=Path(__file__).parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
poses=Path(args.pop(0))
for d in json.loads((folder/'civil539.json').read_bytes()):
    if not args or d['id'] in args:
        sys.argv=['blender','--',d['id']]
        runpy.run_path(str(folder/'build_an225_blender.py'),init_globals={'civil_length':d['L'],'civil_poses':json.loads((poses/(d['id']+'.json')).read_bytes())})
        print('DONE',d['id'],flush=True)
