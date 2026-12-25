"""High-detail singles. Run in background Blender with -- [--stage] <id>."""
import sys
from pathlib import Path
from importlib import import_module
sys.path.insert(0,str(Path(__file__).resolve().parent))

if __name__=='__main__':
    name=sys.argv[-1]
    if name not in ('explorer','sling2','kodiak100','da50','m700','tbm910','tbm960','denali','pc12pro'):raise ValueError(name)
    if name in ('tbm910','tbm960'):
        import_module('tbm_frame').make('--stage' in sys.argv,name)
    else:import_module(name+'_frame').build('--stage' in sys.argv)
