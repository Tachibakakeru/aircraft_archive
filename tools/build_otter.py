"""Rebuild the DHC-6-400 production model in Blender with --stage for isolated fitting."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from otter_frame import *

# A9EA: travel increases with full flap.
ROLL=dict(up=[(0,1),(1,25/17.5)],down=[(0,1),(1,17.5/16)])
def animate_roll(r,limits):
    import numpy as np
    r['object'].animation_data_clear()
    frames=[]
    for frame in range(136):
        t=frame/60
        roll=np.interp(t,[0,.78,.9,1.2,1.54,1.69,2.24],[0,1,1,0,-1,-1,0])
        flap=np.interp(t,[0,.82,1.6,2.24],[0,1,.61,0])
        a=np.interp(roll,*zip(*r['motion']))
        gain=np.interp(flap,*zip(*limits['up' if a>0 else 'down']))
        frames.append((t,float(a*gain)))
    c.keyframe_joint(r,frames)

def build():
    stage='--stage' in sys.argv
    init(stage)
    gear()
    shell()
    interior()
    anchors=dict(gear=P(MAIN,TRACK,R),cockpit=P(2.888,.884,2.313),
        windshield=P(2.488,.419,2.52),fuselage=P(6.88,.922,1.945))
    if not "--pod" in sys.argv:
        import otter_power
        otter_power.install()
        anchors['engine']=P(4.233,otter_power.EY,otter_power.EZ)
        if '--power' not in sys.argv:
            import otter_surfaces
            otter_surfaces.install()
        anchors.update(vstab=P(14.456,.067,4.168),hstab=P(14.341,1.45,3.019))
        anchors.update(wing=P(6.328,4.47,3.071),wingtip=P(6.897,9.719,3.218))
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
    labels=dict(LABELS,reverse=('地面反槳','Ground reverse pitch','地上リバースピッチ'),cargo_aft=('後行李艙','Aft baggage','後部手荷物室'),
        lower_hold=('機鼻行李艙','Nose baggage','機首手荷物室'),crew_door=('左右駕駛門','Flight deck doors','左右の操縦室ドア'),
        cargo_fwd=('左後貨門','Port cargo door','左後部貨物扉'),
        cabin_doors=('左後登機梯','Airstair','左後部タラップ'),service_door=('右側客門','Starboard cabin door','右客室ドア'),
        roll_trim=('左副翼配平','Left aileron trim','左補助翼トリム'),
        trim=('左升降舵配平','Left elevator trim','左昇降舵トリム'),
        ailerons=('下垂式副翼','Drooping ailerons','ドループ式補助翼'))
    signed={'steer','rudder','ailerons','elevators','trim','yaw_trim','roll_trim'}
    controls=[(k,tr(*v),-1 if k in signed else 0) for k,v in labels.items()
              if any(r['channel']==k for r in d.RIG.values())]
    def timeline():
        end=animate(True)
        for key,r in d.RIG.items():
            if key.startswith('aileron_'):animate_roll(r,ROLL)
            if r['channel'] in ('cargo_fwd','cargo_aft'):
                r['object'].animation_data_clear()
                start=3.24 if r['channel']=='cargo_fwd' else 4.14
                c.keyframe_joint(r,[(0,0),(start,0),(start+.35,1),(start+.5,1),(start+.85,0),(5,0)])
            linear_gear_motion(r['object'])
        return end
    d.export_model('dhc6-400','dhc6-400','SKY ARCHIVE / Viking Air DHC-6-400',controls,anchors,timeline,
        takeoff=dict(batch=312,revision=5,rigidBatches=True,wheelRadius=R*12/L,wheelCycleTurns=6,
            engines=2,takeoffFlaps=.5,rollTravel=ROLL,aftDoorOverlap=True,betaProp=True,viewExtent=round(6.12*B/L,3),propellerBlades=3,fixedGear=True,concept=False))
    if stage:
        from build_airframe_batch import prune_quantized_faces
        prune_quantized_faces(QA/'models/dhc6-400.json')

if __name__=='__main__':build()
