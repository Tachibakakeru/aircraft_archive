"""Rebuild the Extra production model in Blender with --stage for isolated fitting."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from extrang_frame import *

def build(id):
    import extrang_frame as g
    stage='--stage' in sys.argv
    init(id,stage)
    a=g.a
    gear()
    shell()
    interior()
    anchors=dict(gear=P(a.main,a.track,a.radius),cockpit=P(3.594,.374,1.45),
        windshield=P(2.839,0,1.922),fuselage=P(5.016,.32,1.321))
    if '--pod' not in sys.argv:
        import extrang_power
        extrang_power.install(a)
        anchors['engine']=P(.611,.381,a.hub)
        if '--power' not in sys.argv:
            import extrang_surfaces
            extrang_surfaces.install(a)
            anchors.update(vstab=P(a.tail,.052,2.13),hstab=P(a.tail-.201,.922,1.453),
                wing=P(a.wing+.64,3.23,1.134),wingtip=P(a.wing+.78,a.B/2-.142,1.081))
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
        cabin_doors=('右掀式座艙罩','Canopy','右開きキャノピー'),
        rudder=('方向舵與尾輪','Rudder and tailwheel','方向舵と尾輪'),
        engine_access=('上整流罩拆卸','Remove upper cowling','上部カウルの取り外し'),
        pitch=('三葉槳距','Blade pitch','プロペラピッチ'),
        ailerons=('副翼與助力片','Ailerons and spades','補助翼とスペード'),
        trim=('右升降舵配平片','Right elevator trim tab','右昇降舵のトリムタブ'))
    signed={'steer','rudder','ailerons','elevators','trim','yaw_trim','roll_trim'}
    controls=[(k,tr(*v),-1 if k in signed else 0) for k,v in labels.items()
              if any(r['channel']==k for r in d.RIG.values())]
    def timeline():
        end=animate(True)
        for r in d.RIG.values():
            linear_gear_motion(r['object'])
        return end
    d.export_model(id,id,'SKY ARCHIVE / Extra NG D-EXNG',controls,anchors,timeline,
        takeoff=dict(batch=312,revision=5,rigidBatches=True,wheelRadius=a.radius*12/a.L,wheelCycleTurns=6,
            engines=1,takeoffFlaps=0,viewExtent=round(6.12*a.B/a.L,3),
            propellerBlades=3,fixedGear=True,tailwheel=True,tailRise=a.att,tailRotation=rad(7),concept=False))
    if stage:
        from build_airframe_batch import prune_quantized_faces
        prune_quantized_faces(QA/'models'/(id+'.json'))

if __name__=='__main__':
    for key in sys.argv:
        if key=='extrang':build(key)
