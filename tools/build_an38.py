"""Rebuild the An-38-100 production model in Blender with --stage for isolated fitting."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from an38_frame import *

# AMM 027. Aileron throw varies with flap detent even on the same wing.
ROLL=dict(up=[(0,1),(.5,1),(25/30,(19+40/60)/22),(1,(19+40/60)/22)],down=[(0,1),(1,1)])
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
    surface()
    hatch()
    interior()
    anchors=dict(gear=P(MAIN,TRACK,R),cockpit=P(2.329,.926,2.199),
        windshield=P(1.652,.43,2.133),fuselage=P(6.88,1.025,1.945))
    if not "--pod" in sys.argv:
        import an38_power
        an38_power.install()
        anchors['engine']=P(4.72,an38_power.EY,an38_power.EZ)
        if '--power' not in sys.argv:
            import an38_surfaces
            an38_surfaces.install()
        anchors.update(vstab=P(14.456,2.59,4.168),hstab=P(14.341,1.45,3.137))
        anchors.update(wing=P(6.328,4.47,3.071),wingtip=P(6.897,10.893,3.218))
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
    labels=dict(LABELS,reverse=('地面反槳','Ground reverse pitch','地上リバースピッチ'),cargo_aft=('機腹滑動貨門','Sliding cargo hatch','スライド式貨物扉'),
        cabin_doors=('左後登機門','Aft passenger door','左後部搭乗扉'),service_door=('右前勤務門','Forward service door','右前部乗員扉'),
        spoilers=('內外擾流板','Inboard and tip spoilers','内外スポイラー'),
        roll_trim=('左副翼配平','Left aileron trim','左補助翼トリム'),
        slats=('外翼縫翼','Outboard slats','外翼スラット'),
        ailerons=('下垂式副翼','Drooping ailerons','ドループ式補助翼'),
        rudder=('雙方向舵','Twin rudders','左右の方向舵'))
    signed={'steer','rudder','ailerons','elevators','trim','yaw_trim','roll_trim'}
    controls=[(k,tr(*v),-1 if k in signed else 0) for k,v in labels.items()
              if any(r['channel']==k for r in d.RIG.values())]
    def timeline():
        end=animate(True)
        for key,r in d.RIG.items():
            if key.startswith('aileron_'):animate_roll(r,ROLL)
            if key.startswith('droop_'):
                import numpy as np
                def angle(t):
                    return float(np.interp(np.interp(t,[0,.82,1.6,2.24],[0,1,.61,0]),*zip(*r['motion'])))
                c.keyframe_joint(r,[(i/60,angle(i/60)) for i in range(136)])
            linear_gear_motion(r['object'])
        return end
    d.export_model('an38','an38','SKY ARCHIVE / Antonov An-38-100',controls,anchors,timeline,
        takeoff=dict(batch=312,revision=5,rigidBatches=True,wheelRadius=R*12/L,wheelCycleTurns=6,
            engines=2,takeoffFlaps=.5,rollTravel=ROLL,betaProp=True,viewExtent=round(6.12*B/L,3),propellerBlades=5,fixedGear=True,concept=False))
    if stage:
        from build_airframe_batch import prune_quantized_faces
        prune_quantized_faces(QA/'models/an38.json')

if __name__=='__main__':build()
