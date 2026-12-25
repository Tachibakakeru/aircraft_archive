"""D-36 overwing installation checks, on the encoded v2 geometry."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import coaler_d36 as a
from check_transport_motion import Rig,pose,geometry
import numpy as np
def joint_contact(k,p,b,t):
    if k.startswith('bonnet_') and (p,b,t)==('Cowl ear','hull','Cowl journal'):return True
    if k.startswith('bonnet_') and (p,b,t)==('Cowl ear','hull','Journal post'):return True
    if k.startswith('bucket_') and (p,b,t)==('Bucket ear','hull','Reverser pivot'):return True
    return False

def inspect(args):
    m=json.loads((a.OUT/'models/an72.json').read_bytes())
    rig=Rig(m)
    n=int(args[0])
    rig.sweep(n)
    hits=rig.report(joint_contact)
    for h in sorted(hits):print(h,flush=True)
    assert not hits
if __name__=='__main__':inspect(sys.argv[sys.argv.index('--')+1:])
