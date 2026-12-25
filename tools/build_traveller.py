"""Rebuild the Tecnam P2012 production model in Blender with --stage for isolated fitting."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from traveller_frame import *

def build(id):
    stol=id=="p2012stol"
    B=16.6 if stol else 14
    stage='--stage' in sys.argv
    init(stol,stage)
    gear()
    shell()
    interior()
    anchors=dict(gear=P(MAIN,TRACK,R),cockpit=P(2.71,.753,1.891),
        windshield=P(1.941,.412,1.949),fuselage=P(6.822,.809,1.49))
    if not "--pod" in sys.argv:
        import traveller_power
        traveller_power.install()
        anchors['engine']=P(3.629,2.26,2.34)
        if '--power' not in sys.argv:
            import traveller_surfaces
            traveller_surfaces.install()
        anchors.update(vstab=P(10.493,.072,3.209),hstab=P(11.141,1.45,1.679))
        anchors.update(wing=P(5.171,3.994,2.469),wingtip=P(5.014,B/2-.129,2.537))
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
    labels=dict(LABELS,cargo_fwd=('前行李艙','Nose locker','前方荷物室'),
        service_door=('右後緊急出口','RH emergency exit','右側非常口'),
        cabin_doors=('左後登機門與梯','Passenger door and steps','左側乗降扉・階段'),
        cargo_aft=('後行李艙','Rear baggage door','後方荷物室'),
        crew_door=('左右駕駛門','Crew doors','左右の操縦室ドア'),
        roll_trim=('左副翼配平','Left aileron trim','左補助翼トリム'),
        flaps=('開縫襟翼','Slotted flaps','隙間フラップ'),
        ailerons=('差動副翼','Differential ailerons','差動補助翼'),
        trim=('升降舵配平','Elevator trim','昇降舵トリム'))
    signed={'steer','rudder','ailerons','elevators','trim','yaw_trim','roll_trim'}
    controls=[(k,tr(*v),-1 if k in signed else 0) for k,v in labels.items()
              if any(r['channel']==k for r in d.RIG.values())]
    def timeline():
        end=animate(True)
        for r in d.RIG.values():
            linear_gear_motion(r['object'])
        return end
    d.export_model(id,id,'SKY ARCHIVE / Tecnam P2012 '+('STOL' if stol else 'Traveller'),controls,anchors,timeline,
        takeoff=dict(batch=312,revision=5,rigidBatches=True,wheelRadius=R*12/L,wheelCycleTurns=6,
            engines=2,takeoffFlaps=30/35 if stol else .5,viewExtent=round(6.12*B/L,3),propellerBlades=3 if stol else 4,fixedGear=True,concept=False))
    if stage:
        from build_airframe_batch import prune_quantized_faces
        prune_quantized_faces(QA/'models'/(id+'.json'))

if __name__=='__main__':
    for key in sys.argv:
        if key in ('p2012','p2012stol'):build(key)
