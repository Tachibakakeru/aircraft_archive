"""Rebuild the An-2 in Blender. Use --stage for an isolated fit test."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from an2_frame import *

def build():
    setup('--stage' in sys.argv)
    gear()
    skin_panels()
    doors()
    flightdeck()
    import an2_radial
    an2_radial.install()
    anchors=dict(gear=P(M,1.70,R),fuselage=P(4.358,.85,2.96))
    anchors.update(cockpit=P(2.871,.876,3.664),windshield=P(2.128,.455,3.513))
    anchors.update(engine=P(.739,.558,2.834))
    import an2_surfaces
    an2_surfaces.install()
    anchors.update(wing=P(4.362,4.091,4.038),wingtip=P(4.21,8.91,4.142))
    an2_surfaces.tail()
    anchors.update(vstab=P(11.163,.123,5.036),hstab=P(10.547,2.148,4.165))
    finish(anchors)
    if '--stage' in sys.argv:
        from build_airframe_batch import prune_quantized_faces
        prune_quantized_faces(QA/'models/an2.json')
if __name__=='__main__':build()
