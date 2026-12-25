"""Rebuild the An-28 production model in Blender with --stage for isolated fitting."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from an28_frame import *

# Relative roll throw on the drooping carrier, Titkov §3.1. Tables
# give the up and down gain separately at 0 / 15 / 25 / 40 degrees flap.
ROLL=dict(up=[(0,1),(.375,20.5/22),(.625,20/22),(1,20/22)],
          down=[(0,1),(.375,1),(.625,16.5/16),(1,17/16)])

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
        import an28_power
        an28_power.install()
        anchors['engine']=P(2.92,an28_power.EY,an28_power.EZ)
        if '--power' not in sys.argv:
            import an28_surfaces
            an28_surfaces.install()
        anchors.update(vstab=P(11.952,2.59,4.11),hstab=P(11.889,1.45,3.198))
        anchors.update(wing=P(4.521,4.47,3.142),wingtip=P(5.128,10.893,3.207))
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
    labels=dict(LABELS,reverse=('地面反槳','Ground reverse pitch','地上リバースピッチ'),cargo_aft=('後門 −貨運／＋登機','Rear −cargo / +boarding','後扉 −貨物／＋搭乗'),
        spoilers=('內外擾流板','Inboard and tip spoilers','内外スポイラー'),
        roll_trim=('左副翼配平','Left aileron trim','左補助翼トリム'),
        slats=('外翼縫翼','Outboard slats','外翼スラット'),
        ailerons=('下垂式副翼','Drooping ailerons','ドループ式補助翼'),
        rudder=('雙方向舵','Twin rudders','左右の方向舵'))
    signed={'cargo_aft','steer','rudder','ailerons','elevators','trim','yaw_trim','roll_trim'}
    controls=[(k,tr(*v),-1 if k in signed else 0) for k,v in labels.items()
              if any(r['channel']==k for r in d.RIG.values())]
    def timeline():
        end=animate(True)
        for key,r in d.RIG.items():
            if key.startswith('aileron_'):animate_roll(r,ROLL)
            if key.startswith('droop_'):
                t1=.82+(1-.625)/.39*.78
                t2=1.60+(1-.375/.61)*.64
                c.keyframe_joint(r,[(0,0),(.375*.82,.5),(.625*.82,15.5/22),(.82,1),
                     (t1,15.5/22),(1.6,(15.5-.015*18)/22),(t2,.5),(2.24,0)])
            linear_gear_motion(r['object'])
        return end
    d.export_model('an28','an28','SKY ARCHIVE / Antonov An-28',controls,anchors,timeline,
        takeoff=dict(batch=312,revision=5,rigidBatches=True,wheelRadius=R*12/L,wheelCycleTurns=6,
            engines=2,takeoffFlaps=.375,rollTravel=ROLL,betaProp=True,viewExtent=round(6.12*B/L,3),propellerBlades=3,fixedGear=True,concept=False))
    if stage:
        from build_airframe_batch import prune_quantized_faces
        prune_quantized_faces(QA/'models/an28.json')

if __name__=='__main__':build()
