"""Airbus H125 civil configuration, -b -P tools/build_h125.py -- [--stage] h125."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from h125_frame import *

def demo_heli():
    bpy.context.scene.render.fps=60
    for key,r in d.RIG.items():
        ob=r['object']
        ob.animation_data_clear()
        ch=r['channel']
        if 'rpm' in r:keys=[(0,0),(2.8,2.8),(6,2.8)]
        elif ch in ('wheels','gear'):
            keys=[(0,0)]+[(.27+t*.91,v) for t,v in r.get('motion',[(0,0),(1,1)])]
            keys+=[(2.68-t*.91,v) for t,v in reversed(r.get('motion',[(0,0),(1,1)]))]
        elif ch in ('collective','yaw','elevators'):
            keys=[(0,0),(.84,1),(1.76,-1 if ch in ('yaw','elevators') else .5),(2.79,0)]
        else:
            a=4.58 if ch in ('engine_access','cargo_aft') else 2.94
            keys=[(0,0)]+[(a+t*.66,v) for t,v in r.get('motion',[(0,0),(1,1)])]
            keys+=[(a+1.408-t*.66,v) for t,v in reversed(r.get('motion',[(0,0),(1,1)]))]
        c.keyframe_joint(r,keys)
        if 'travel' in r:
            for t,v in keys:
                ob.location=Vector(r['pivot'])+v*Vector(r['travel'])
                ob.keyframe_insert('location',frame=1+60*t)
        linear_gear_motion(ob)
    return 361

def build(id):
    stage='--stage' in sys.argv
    if id in ('r22','r44','r44cadet','r66'):
        from robinson_frame import Robinson
        f=Robinson(id)
        anchors=f.model(stage,'--pod' in sys.argv)
        finish_rotor(id,anchors,f.D,stage,f.R)
        return
    if id=='s92':
        import s92_frame as f
        finish_rotor(id,f.frame(stage,'--pod' in sys.argv),f.D,stage,f.R)
        return
    if id in ('md500e','md530f'):
        from md500_frame import Hughes
        f=Hughes(id)
        anchors=f.model(stage,'--pod' in sys.argv)
        finish_rotor(id,anchors,f.D,stage,f.R)
        return
    if id=='aw09':
        from kopter_frame import Kopter
        f=Kopter()
        anchors=f.model(stage,'--pod' in sys.argv)
        finish_rotor(id,anchors,f.D,stage,f.R)
        return
    if id in ('aw169','aw189','heli'):
        from leonardo_medium import Medium
        f=Medium(id)
        anchors=f.model(stage,'--pod' in sys.argv)
        finish_rotor(id,anchors,f.D,stage,f.R)
        return
    if id in ('aw109','aw119'):
        from agusta_light import Agusta
        f=Agusta(id)
        anchors=f.model(stage,'--pod' in sys.argv)
        finish_rotor(id,anchors,f.D,stage,f.R)
        return
    if id=='bell525':
        from relentless_frame import frame
        h,anchors=frame(stage,'--pod' in sys.argv)
        finish_rotor(id,anchors,h.D,stage,h.R)
        return
    if id in ('bell429','bell412'):
        from bell_utility import GlobalRanger,EPX
        f=GlobalRanger() if id=='bell429' else EPX()
        anchors=f.model(stage,'--pod' in sys.argv)
        finish_rotor(id,anchors,f.D,stage,f.R)
        return
    if id in ('bell505','bell407'):
        from bell_singles import B505,B407
        f=B505() if id=='bell505' else B407()
        anchors=f.model(stage,'--pod' in sys.argv)
        finish_rotor(id,anchors,f.D,stage,f.R)
        return
    if id in ('h215','h225'):
        from puma_frame import Puma
        f=Puma(id)
        anchors=f.model(stage,'--pod' in sys.argv)
        finish_rotor(id,anchors,f.D,stage,f.R)
        return
    if id in ('h160','h175'):
        if id=='h160':import h160_frame as f
        else:import h175_frame as f
        anchors=f.frame(stage,'--pod' in sys.argv)
        finish_rotor(id,anchors,f.D,stage,f.R)
        return
    if id in ('h140','h145'):
        from light_twins import Twin
        f=Twin(id)
        anchors=f.model(stage,'--pod' in sys.argv)
        finish_rotor(id,anchors,f.D,stage,f.R)
        return
    if id=='h135':
        import h135_frame as f
        anchors=f.fit_pod(stage)
        if '--pod' not in sys.argv:
            import h135_drive
            h135_drive.fit(anchors)
        finish_rotor(id,anchors,f.D,stage,f.R)
        return
    if id=='h130':
        import h130_frame as ec
        ec.setup(stage)
        for j,tag in SIDES:
            ec.pod(j,tag)
            ec.skid(j,tag)
        ec.interior()
        anchors=dict(fuselage=ec.P(3.58,.868,1.436),cockpit=ec.P(1.681,.926,1.624),
                     windshield=ec.P(.749,.69,1.793),gear=ec.P(3.111,1.01,.069))
        if '--pod' not in sys.argv:
            import h130_drive
            h130_drive.fit(anchors)
        finish_rotor(id,anchors,ec.D,stage)
        return
    init(stage)
    for j,tag in SIDES:baggage(j,tag,*cabin(j,tag))
    cabin_floor()
    skids()
    anchors=dict(fuselage=P(3.221,.798,1.32),cockpit=P(1.6,.886,1.52),windshield=P(.72,.51,1.598),
        gear=P(2.578,1.036,.089))
    if '--pod' not in sys.argv:
        from h125_drive import fit
        fit(anchors)
    finish_rotor(id,anchors,D,stage)

def link_hardware():
    """Adjuster hardware on the existing rotating pitch rods, in metres."""
    for ob in list(d.OBJECTS):
        if ob.get('joint')!='mainshaft' or ob.name.split('.')[0] not in ('Pitch link','Swash link'):continue
        # Rod topology has two rings orthogonal to the blade-specific link axis.
        vs=[v.co.copy() for v in ob.data.vertices]
        n=len(vs)//2
        a,b=(sum(ring,Vector())/n for ring in (vs[:n],vs[n:]))
        r=(vs[0]-a).length
        axis=(b-a).normalized()
        if (a-b).length<9*r:continue
        for t in (.24,.76):
            q=a.lerp(b,t)
            rod('Pitch locknut',q-.53*r*axis,q+.53*r*axis,1.46*r,'silvergrey','wing','mainshaft',6)
            tip=q+axis*(.55*r if t<.5 else -.55*r)
            rod('Pushrod sleeve',tip,a.lerp(b,.5),1.138*r,'steel','wing','mainshaft',20)
        q=a.lerp(b,.48)
        rod('Pitch witness band',q,q+.68*r*axis,1.17*r,'stripe','wing','mainshaft',20)

def finish_rotor(id,anchors,length,stage,radius=R):
    link_hardware()
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    labels=dict(collective=('主旋翼總距','Collective pitch','コレクティブピッチ'),yaw=('尾槳變距','Tail rotor pitch','テールローターピッチ'),
          crew_door=('左右前門','Crew doors','前部ドア'),cabin_doors=('左滑門與右延伸門','LH slider and RH extension','左スライドドアと右延長ドア'),
          cargo_aft=('兩側與後行李艙','Side and aft holds','両側と後方の荷物室'),
          engine_access=('引擎檢查罩','Engine inspection covers','エンジン点検カバー'))
    if id in ('h135','h140','h145','aw09','r22','r44','r44cadet','r66','md500e','md530f','s92'):labels['cargo_aft']=('對開式後艙門','Rear clamshell doors','左右開きの後部扉')
    if id!='h125':labels['cabin_doors']=('左右後滑門','Rear sliding doors','左右後部スライドドア')
    retract=any(r['channel']=='gear' for r in d.RIG.values())
    if id in ('h215','h225'):labels['cabin_doors']=('左右前滑門','Forward sliding doors','前方スライドドア')
    if retract:
        labels.update(gear=('起落架','Landing gear','降着装置'),wheels=('輪胎','Wheels','車輪'),
                      cargo_aft=('左右行李艙門','Baggage doors','左右の荷物室扉'))
    if id in ('bell505','bell407'):
        labels['cabin_doors']=('左側後門','LH rear door','左後方ドア') if id=='bell505' else ('客艙門','Cabin doors','客室ドア')
        labels['cargo_aft']=('行李艙門','Baggage door','手荷物室ドア')
    if id in ('bell429','bell412'):
        labels['cabin_doors']=('客艙滑門與延伸門','Sliders and extension panels','客室スライドドアと補助扉')
        labels['cargo_aft']=('後對開門','Rear clamshells','後部観音扉') if id=='bell429' else ('尾樑行李艙門','Tailboom baggage door','テールブーム荷物扉')
    if id in ('aw109','aw119','aw169','aw189','heli'):labels['cargo_aft']=('左側行李艙門','Port baggage hatch','左側荷物扉')
    if id=='bell525':labels['cabin_doors']=('前開門與後滑門','Forward hinged and rear sliding doors','前開き扉と後方スライド扉')
    if id=='bell412':labels['trim']=('配平','Trim','トリム')
    if id=='bell412':labels['elevators']=('全動水平尾翼','Synchronized elevators','全可動式水平尾翼')
    if id in ('r44','r44cadet','r66'):
        labels['cabin_doors']=('左右後門','Rear doors','左右後部ドア')
    if id=='r44cadet':labels['cabin_doors']=('後艙貨門','Rear cargo doors','荷室ドア')
    if id=='r22':labels['engine_access']=('右側傳動檢查門','RH drive inspection door','右側駆動系点検扉')
    if id=='r66':labels['cargo_aft']=('右側行李門','RH baggage hatch','右側荷物扉')
    if id in ('md500e','md530f'):labels['cabin_doors']=('左右後門','Rear doors','左右後部ドア')
    if id=='s92':
        labels.update(crew_door=('可拆式逃生窗','Removable exit panels','取り外し式非常口'),
                      cabin_doors=('右側登機梯與上門','RH airstair and upper door','右側乗降階段と上部扉'),
                      cargo_aft=('機尾上門與斜坡','Upper cargo door and ramp','後部上扉とランプ'))
    controls=[(k,tr(*v),-1 if k in ('yaw','elevators') else 0) for k,v in labels.items() if any(r['channel']==k for r in d.RIG.values())]
    desc='H125 high skid, civil doors' if id=='h125' else 'H130 / EC130 T2, twin sliders'
    if id=='h135':desc='H135 / EC135 T3H, HEMS'
    if id=='h140':desc='H140 / 2025 HEMS demonstrator study'
    if id=='h145':desc='H145 / BK117 D-3 eight passengers'
    if id=='h175':desc='EC175 B / 16-passenger offshore transport'
    if id=='h215':desc='H215 / AS332 L1, 19-passenger cabin'
    if id=='h225':desc='H225 / EC225 LP, search and rescue'
    if id=='h160':desc='H160-B / offshore passenger configuration'
    make='Airbus'
    if id=='s92':make,desc='Sikorsky','S-92A+ / 19-passenger offshore transport'
    if id in ('md500e','md530f'):make,desc='MD Helicopters',('500E / high skids' if id=='md500e' else '530F / standard skids')
    if id in ('r22','r44','r44cadet','r66'):
        make='Robinson'
        desc={'r22':'R22 Beta II','r44':'R44 Raven II','r44cadet':'R44 Cadet','r66':'R66 NxG Riviera'}[id]+' / symmetrical stabilizer'
    if id=='aw09':make,desc='Leonardo / Kopter','AW09 development configuration'
    if id in ('aw169','aw189','heli'):make,desc='Leonardo','AW169 / 8-passenger wheeled' if id=='aw169' else 'AW189 / 16-passenger offshore'
    if id in ('aw109','aw119'):make,desc='Leonardo','AW109 Trekker / A109S' if id=='aw109' else 'AW119Kx / A119 Mk II'
    if id=='bell525':make,desc='Bell','525 Relentless / 16 passenger offshore transport'
    if id=='bell429':make,desc='Bell','429 / Standard gear with rear clamshells'
    if id=='bell412':make,desc='SUBARU Bell','412EPX / Low skid gear'
    if id=='bell505':make,desc='Bell','505 / Standard skids, three-door'
    if id=='bell407':make,desc='Bell','407GXi / High skids and Flitestep'
    rates={}
    if id=='heli':
        make,desc='Leonardo','AW139 / long nose, 12 passenger'
        rates=dict(mainRpm=296.4,tailRatio=1435.7/296.4)
    if id=='s92':rates=dict(mainRpm=258)
    # 369E NASA test point and CSP-FF-1 nominal 369FF rpm. The 530F
    # tail ratio is an illustration based on the measured 500E ratio.
    if id in ('md500e','md530f'):
        rates=dict(mainRpm=477 if id=='md530f' else 492,tailRatio=2933/492)
    if id in ('r22','r44','r44cadet','r66'):
        ratio=47/11 if id=='r22' else 57/11
        rates=dict(mainRpm=530 if id=='r22' else 408,tailRatio=ratio*(1.5 if id=='r22' else 31/27))
        if id!='r66':rates['blowerRatio']=ratio/(.8536 if id=='r22' else .778)
    d.export_model(id,id,'SKY ARCHIVE / '+make+' '+desc,controls,anchors,demo_heli,
        takeoff=dict(rotorcraft=True,revision=5,rigidBatches=True,mainDiameter=radius*2,overall=length,fixedGear=not retract,
                     baggageSliderLock=True,**rates))
    if stage:
        from build_airframe_batch import prune_quantized_faces
        prune_quantized_faces(QA/'models'/(id+'.json'))
if __name__=='__main__':build(next((n for n in sys.argv if n in ('h130','h135','h140','h145','h160','h175','h215','h225','bell505','bell407','bell429','bell412','bell525','aw109','aw119','aw169','aw189','heli','aw09','r22','r44','r44cadet','r66','md500e','md530f','s92')),'h125'))
