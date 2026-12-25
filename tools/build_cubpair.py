"""Rebuild the CubCrafters production model in Blender with --stage for isolated fitting."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cubpair_frame import *

def build(id):
    import cubpair_frame as g
    stage='--stage' in sys.argv
    init(id,stage)
    a=g.a
    gear()
    shell()
    interior()
    anchors=dict(gear=P(a.main,a.track,a.radius),cockpit=P(a.door,.396,a.sill+.25),
        windshield=P(a.door-.441,0,a.sill+.21),fuselage=P(a.door+2.152,.276,1.306))
    if '--pod' not in sys.argv:
        import cubpair_power
        cubpair_power.install(a)
        anchors['engine']=P(.611,.381,a.hub)
        if '--power' not in sys.argv:
            import cubpair_surfaces
            cubpair_surfaces.install(a)
            anchors.update(vstab=P(a.tail,.052,2.13),hstab=P(a.tail-.201,.922,1.58),
                wing=P(a.wing+.64,3.23,a.roof+.209),wingtip=P(a.wing+.78,a.B/2-.142,a.roof+.12))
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
    labels=dict(LABELS,
        cabin_doors=('右側上窗與下門','Window and split door','右側の上下扉'),
        service_door=('左側上掀窗','Left window','左側の跳ね上げ窓'),
        cargo_aft=('行李艙門','Luggage door','荷物室扉'),
        engine_access=('拆卸引擎上罩','Remove upper cowling','上部カウルの取り外し'),
        steer=('尾輪偏轉','Tailwheel swivel','尾輪の旋回'),
        pitch=('雙葉槳距 10–30°','Pitch 10–30°','プロペラピッチ 10–30°'),
        flaps=('襟翼','Flaps','フラップ'),
        ailerons=('副翼','Ailerons','補助翼'),
        trim=('水平安定面配平','Stabilizer trim','水平安定板トリム'))
    signed={'steer','rudder','ailerons','elevators','trim','yaw_trim','roll_trim'}
    controls=[(k,tr(*v),-1 if k in signed else 0) for k,v in labels.items()
              if any(r['channel']==k for r in d.RIG.values())]
    def timeline():
        end=animate(True)
        for r in d.RIG.values():
            linear_gear_motion(r['object'])
        return end
    d.export_model(id,id,'SKY ARCHIVE / CubCrafters '+('Carbon Cub SS' if a.ss else 'XCub CC19-180'),controls,anchors,timeline,
        takeoff=dict(batch=312,revision=5,rigidBatches=True,wheelRadius=a.radius*12/a.L,wheelCycleTurns=6,
            engines=1,takeoffFlaps=15/50 if a.ss else 16/46,viewExtent=round(6.12*a.B/a.L,3),
            propellerBlades=2,fixedGear=True,tailwheel=True,tailRise=a.att,tailRotation=rad(7),concept=False))
    if stage:
        from build_airframe_batch import prune_quantized_faces
        prune_quantized_faces(QA/'models'/(id+'.json'))

if __name__=='__main__':
    for key in sys.argv:
        if key in ('xcub','carboncub'):build(key)
