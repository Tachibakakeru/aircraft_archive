"""Dispatch the independently drawn executive jets in background Blender."""
import sys
from pathlib import Path
from importlib import import_module
sys.path.insert(0,str(Path(__file__).resolve().parent))

JETS={'pc24':'pc24_frame','hondajet':'ha420_frame',
      'phenom100ex':'phenom_frame','phenom300ev':'phenom_frame',
      'praetor500e':'praetor_frame','praetor600e':'praetor_frame',
      'f2000lxs':'falcon_classic','f900lx':'falcon_classic',
      'f6x':'falcon_x','f8x':'falcon_x','f10x':'falcon_x'}

if __name__=='__main__':
    id=sys.argv[-1]
    import_module(JETS[id]).build('--stage' in sys.argv,id)
