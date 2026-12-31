"""Background Blender export. Pose JSON must come from the same web revision."""
import sys,runpy,json
from pathlib import Path
folder=Path(__file__).resolve().parent
sys.path.insert(0,str(folder))
from catalog556 import aircraft
args=sys.argv[sys.argv.index('--')+1:]
poses=Path(args.pop(0))
for d in aircraft():
    k=d['id']
    if args and k not in args:continue
    sys.argv=['blender','--',k]
    runpy.run_path(str(folder/'build_an225_blender.py'),init_globals={'civil_length':d['L'],'civil_poses':json.loads((poses/(k+'.json')).read_bytes())})
    print('DONE',k,flush=True)
