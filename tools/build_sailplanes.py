"""Long-span sailplanes. Each type has its own fuselage, plan and rig."""
import sys
from pathlib import Path
from importlib import import_module

sys.path.insert(0,str(Path(__file__).resolve().parent))

def build(id):
    if id=='ask21':
        return import_module('ask21b_frame').build(False,original=True)
    if id not in ('ask21b','as33me','ventus3','arcus'):
        raise ValueError(id)
    import_module(id+'_frame').build('--stage' in sys.argv)

if __name__=='__main__':build(sys.argv[-1])
