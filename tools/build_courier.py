"""Rebuild the Cessna 408 SkyCourier production model in Blender with --stage for isolated fitting."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from courier_frame import *

def build():
    stage='--stage' in sys.argv
    init(stage)
    gear()
    shell()
    interior()
    anchors=dict(gear=P(MAIN,TRACK,R),cockpit=P(2.922,1.061,2.233),
        windshield=P(2.175,.58,2.351),fuselage=P(9.152,1.106,1.849))
    if not "--pod" in sys.argv:
        import courier_power
        courier_power.install()
        anchors['engine']=P(4.233,courier_power.EY,courier_power.EZ)
        if '--power' not in sys.argv:
            import courier_surfaces
            courier_surfaces.install()
        anchors.update(vstab=P(14.252,.072,4.614),hstab=P(15.457,1.45,5.79))
        anchors.update(wing=P(6.58,5.814,3.425),wingtip=P(6.91,10.919,3.702))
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
    labels=dict(LABELS,reverse=('地面反槳','Ground reverse pitch','地上リバースピッチ'),cargo_aft=('左側貨門','Port cargo door','左舷貨物扉'),
        crew_door=('左右駕駛門','Flight deck doors','左右の操縦室ドア'),
        roll_trim=('右副翼配平','Right aileron trim','右補助翼トリム'),
        trim=('升降舵配平','Elevator trim','昇降舵トリム'))
    signed={'steer','rudder','ailerons','elevators','trim','yaw_trim','roll_trim'}
    controls=[(k,tr(*v),-1 if k in signed else 0) for k,v in labels.items()
              if any(r['channel']==k for r in d.RIG.values())]
    def timeline():
        end=animate(True)
        for r in d.RIG.values():
            linear_gear_motion(r['object'])
        return end
    d.export_model('c408','c408','SKY ARCHIVE / Textron Cessna 408 SkyCourier',controls,anchors,timeline,
        takeoff=dict(batch=312,revision=5,rigidBatches=True,wheelRadius=R*12/L,wheelCycleTurns=6,
            engines=2,takeoffFlaps=10/35,betaProp=True,viewExtent=round(6.12*B/L,3),propellerBlades=4,fixedGear=True,concept=False))
    if stage:
        from build_airframe_batch import prune_quantized_faces
        prune_quantized_faces(QA/'models/c408.json')

if __name__=='__main__':build()
