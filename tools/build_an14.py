"""Rebuild the An-14A in Blender with --stage for isolated fitting."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from an14_frame import *

def build():
    stage='--stage' in sys.argv
    init(stage)
    gear()
    surface()
    hatch()
    interior()
    anchors=dict(gear=P(MAIN,TRACK,R),cockpit=P(1.829,.728,2.498),
        windshield=P(1.245,.429,2.317),fuselage=P(4.088,.815,2.06))
    import an14_power
    an14_power.install()
    anchors['engine']=P(1.924,an14_power.EY,an14_power.EZ)
    import an14_surfaces
    an14_surfaces.install()
    anchors.update(vstab=P(10.246,2.88,4.039),hstab=P(10.167,1.45,3.392))
    anchors.update(wing=P(3.83,4.47,3.105),wingtip=P(3.383,10.859,3.12))
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    # Keep planar end caps from imposing their triangulation on glossy skins.
    import bmesh
    for ob in d.OBJECTS:
        if not ob.name.startswith(('Fin cap','Twin fin','Rudder','Elevator','Wing centre','Spar box','Trailing flap','Leading slat')):continue
        bm=bmesh.new()
        bm.from_mesh(ob.data)
        rims=[e for e in bm.edges if any(len(f.verts)>12 for f in e.link_faces)]
        if rims:bmesh.ops.split_edges(bm,edges=rims)
        bm.to_mesh(ob.data)
        bm.free()
    labels=dict(LABELS,cargo_aft=('後艙對開門','Rear clamshell doors','後部観音扉'),
        slats=('外翼縫翼','Outboard slats','外翼スラット'),
        ailerons=('下垂式副翼','Drooping ailerons','ドループ式補助翼'),
        rudder=('雙方向舵','Twin rudders','左右の方向舵'))
    signed={'steer','rudder','ailerons','elevators','trim','yaw_trim','roll_trim'}
    controls=[(k,tr(*v),-1 if k in signed else 0) for k,v in labels.items()
              if any(r['channel']==k for r in d.RIG.values())]
    def timeline():
        end=animate(True)
        for r in d.RIG.values():linear_gear_motion(r['object'])
        return end
    d.export_model('an14','an14','SKY ARCHIVE / Antonov An-14A',controls,anchors,timeline,
        takeoff=dict(batch=312,revision=5,rigidBatches=True,wheelRadius=R*12/L,wheelCycleTurns=6,
            engines=2,takeoffFlaps=.375,viewExtent=round(6.12*B/L,3),propellerBlades=3,fixedGear=True,concept=False))
    if stage:
        from build_airframe_batch import prune_quantized_faces
        prune_quantized_faces(QA/'models/an14.json')

if __name__=='__main__':build()
