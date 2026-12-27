"""A320neo family: AC 2-2-0, 2-7-0 and 7-2-0. See fleet454.md.
Use shared Airbus sections but separate engine, exits, ACF, Fowler and XLR gear.
Run through build_airframe_batch.py. No legacy access or spinner overlay needed.
"""
import sys
from airframe_parts import *
import build_a32ceo as family
from build_a32ceo import ac,bd,settings
from classic_fans import front
from review_legacy453 import cabin_panel

# Length, wheelbase, rear door, forward & rear hold, bulk, wing exits,
# additional passenger door, count of windows before and after wing exits.
TYPES={
    'a319n':(33.84,11.04,25.81,8.16,20.56,None,[13.68],None,13,20),
    'a320n':(37.57,12.64,29.53,8.16,22.69,26.29,[14.43,15.28],None,15,24),
    'a321':(44.51,16.90,36.58,8.16,29.62,33.22,[],24.79,12,18),
    'a321n':(44.51,16.90,36.47,8.16,29.62,33.22,[18.70,19.54],26.82,21,14),
    'a321xlr':(44.51,16.90,36.47,8.56,30.02,33.22,[18.70,19.54],26.82,23,14),
}

def leap(center,tag):
    p,rev,shell=front(center,tag,18,.9906,1.117,1.307,1.261,1.99,'white')
    rev('Core nozzle',[(1.977,.651),(2.665,.796),(3.19,.815),(3.809,.646),
        (3.95,.58),(3.952,.538),(3.61,.528)],'trim')
    rev('Exhaust cone',[(3.47,.453),(3.76,.443),(4.31,.337),(4.71,.07),(4.77,.009)],'graphite')
    rev('Cascade duct',[(1.973,1.121),(2.59,1.012)],'bay')
    for x in span(2.02,2.43,13):
        rev('Cascade vane',[(x,1.086),(x+.014,1.137),(x+.019,1.133)],'silver')
    profile=[(2.007,1.257),(2.146,1.253),(2.46,1.212),(2.80,1.151),(3.08,1.061),(3.14,1.021)]
    shell('Fixed reverser crown',profile,-17,17,'white',n=16)
    key='sleeve_'+tag
    slide(key,'reverse','engine',(-.466,0,0))
    shell('Translating sleeve',profile,17.4,342.6,'white',key,92)
    for side in (1,-1):
        for r,x in [(1.111,.91),(1.098,1.48)]:
            rod('Hydraulic filter',p(x,side*r,-.161),p(x+.327,side*r,-.161),.068,'trim','engine',None,24)
            for u in (.043,.28):
                rod('Retainer',p(x+u,side*r,-.161),p(x+u+.018,side*r,-.161),.071,'steel','engine',None,24)
        tube('Oil return',[p(.88,side*1.106,-.248),p(1.27,side*1.133,-.233),
             p(1.38,side*1.106,-.158),p(1.83,side*1.084,-.158)],.012,'gold','engine')
    foil('Pylon',[(p(1.39,0,1.181),1.51),(p(1.575,0,1.309),1.87),
          (p(1.909,0,1.56),2.09),(p(2.578,0,1.829),2.644),
          (p(3.36,0,2.038),2.354)],(-1,0,0),(0,1,0),'white','engine',tc=.162)

def double_slot(side,tag,inner,ceo):
    # Split the trailing 30% of the original flap's chord into a separately
    # hinged and translated element. Preserve the intervening aerodynamic slot.
    le,te,z,tc,_,_,_,_,_,flaps,_=family.Wing('a321' if ceo else 'a320').geometry()
    w=d.Surface(le,te,z,tc,(0,1,0),d.UP,side)
    for i,(a,b,f,_) in enumerate(flaps):
        if not i and not inner:continue
        key='flap_'+tag+'_'+str(i)
        surface,=[o for o in d.OBJECTS if o.name.split('.')[0]==key]
        mid=f+.66*(1-f)
        fractions=[f+(mid-f)*(.5-.5*cos(pi*j/5)) for j in range(6)]
        assert len(surface.data.vertices)==24
        for v,pt in zip(surface.data.vertices,[w.point(y,q,t) for y in (a,b)
                        for t in (1,-1) for q in (fractions if t>0 else fractions[::-1])]):
            v.co=pt
        # Compute hinge in parent-neutral coordinates. The panel shares
        # the main Fowler displacement via its own slide on a parallel axis.
        child=key+'_aft'
        pivot=w.point(a,mid)
        joint(child,pivot,w.point(b,mid)-pivot,rad(14),'flaps','wing',key,
              probe=w.point((a+b)/2,1),want=d.DOWN)
        aft=w.solid('Aft vane',[a,b],mid+.006,1,'control','wing',child,nf=12)
        ac.move_panel(aft,child,Vector(surface['slide'])+Vector((-.087,0,-.018)))

def build(k):
    L,wb,rear,front_hold,aft,bulk,exits,extra,n1,n2=TYPES[k]
    main=5.07+wb
    xlr=k=='a321xlr'
    ceo=k=='a321'
    intake=main-(6.154 if ceo else 6.57)
    delta=round(16.9-wb,2)
    tail=round(44.51-L,2)
    hull=[(s-tail if s>30 else s,w,z,r) for s,w,z,r in ac.HULL]
    fair=[(front_hold+1.076,1.43,2.66,.1),(main-4.403,2.,2.68,.53),
          (main-1.47,2.22,2.60,.92),(min(main+1.866,aft-1.71),2.20,2.67,.44),
          (aft-1.04,1.42,2.73,.09)]
    if xlr:fair=fair[:3]+[(24.4,2.06,2.64,.93),(26.7,1.54,2.64,.92),(28.,1.16,2.70,.75),(28.7,.8,2.73,.24)]
    plan=(L,wb,intake,rear,front_hold,aft,exits,n1,n2)
    bd.materials(L)
    d.M['blue']=c.material('Airframe blue',(.016,.178,.441),.17)
    d.M['gold']=c.material('Stripe',(.036,.429,.686),.14)
    d.M['seal']=d.M['ink']
    d.M['cockpit_glass']=d.M['glass']
    stations=[(s,w,z-r,z+r) for s,w,z,r in hull]
    cfg=dict(HULL=hull,FAIRING=fair,HEIGHT=11.76,LENGTH=L,HALF_SPAN=17.05 if ceo else 17.9,WING_SHIFT=delta,
             TAIL_SHIFT=tail,SHORT=not extra,UPDATED=True,A319=k=='a319n',XLR=xlr,
             MAIN_BAY=(main-.72,main+.72,2.88))
    rows=None
    if ceo:
        rows=span(6.15,12.972,11)+span(14.761,23.939,15)+span(25.69,35.55,16)
    elif extra:
        rows=span(6.15,exits[0]-.78,n1-1)+exits+span(exits[-1]+.67,extra-.978,11)+span(extra+.98,rear-1.22,n2-1)
    with settings((bd.air,dict(NEO=False,WIDE=False)),(ac,cfg),(d,dict(X=ac.station_x)),(bd,dict(ST=stations,L=L))):
        family.body(k,plan,middle=extra,bulk=bulk,window_rows=rows)
        if k=='a321n':
            import transport456
            transport456.palette()
        if xlr:ac.build_rear_tank()
        for f,tag in bd.SIDES:
            bd.air.wing(f,tag,family.Wing('a321' if ceo else 'a320'))
            if extra:double_slot(f,tag,not xlr,ceo)
            if ceo:family.short_haul(bd.P(intake,5.75*f,1.708),tag,False,'white')
            else:leap(bd.P(intake,5.75*f,1.795),tag)
            if k=='a321n':transport456.fan_detail(bd.P(intake,5.75*f,1.795),False,tag)
        family.tail(11.76)
        radius=.635 if xlr else .5842
        family.gear(wb,((.381,.22352,.25) if xlr else (.315,.185,.25),(radius,.455 if xlr else .4318,.46355)),
                    trunnion=(3.351,2.626) if xlr else (3.385,2.55))
        if k=='a321n':
            transport456.gear_detail(False)
            transport456.airbus_cabin(bd)
        P=bd.P
        anchors=dict(cockpit=P(3.58,0,5.25),windshield=P(2.42,1.013,4.407),fuselage=P(8.657,1.991,3.778),
            gear=P(main,3.78,.869),engine=P(intake+.557,5.75,1.893),wing=P(main+.766,9,3.767),
            wingtip=P(intake+11.336,17.7,5.17),vstab=P(L-3.46,0,9.46),hstab=P(L-2.146,4.89,4.863))
        if xlr:anchors['rct']=P(25.4,0,2.52)
    for label,rgb in [('liner',(.54,.58,.64)),('lock',(.84,.26,.033))]:
        d.M[label]=c.material(label,rgb,.12)
    for ob in list(d.OBJECTS):
        if ob.name.startswith('Vestibule'):cabin_panel(ob,'entry')
        if ob.name.startswith('Hold lining'):cabin_panel(ob,'hold')
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    labels=dict(bd.LABELS,trim=('水平安定面配平','Stabilizer trim','水平安定板トリム'))
    if bulk:labels['lower_hold']=('散裝貨艙門','Bulk cargo door','バルク貨物扉')
    labels['flaps']=('內單縫／外雙縫襟翼','Single inboard / double outboard','内側単隙間／外側二重隙間') if xlr else (
        ('雙縫襟翼','Double-slotted flaps','二重隙間フラップ') if extra else ('單縫襟翼','Single-slotted flaps','単隙間フラップ'))
    controls=[(a,tr(*v),-1 if a in ('steer','ailerons','rudder','elevators','trim') else 0) for a,v in labels.items()]
    label='A321-200 / IAE V2500-A5' if ceo else (k.upper() if xlr else k[:4].upper()+'neo')+' / LEAP-1A'
    if ceo:anchors['wingtip']=bd.P(intake+11.28,16.98,4.934)
    d.export_model(k,'a321_gear' if ceo else k if xlr else k+'eo','SKY ARCHIVE / '+label,controls,anchors,bd.demo,
         takeoff=dict(batch=454,revision=456 if k=='a321n' else 1,engines=2,wheelRadius=radius*c.SCALE,takeoffFlaps=.48,
                     wheelCycleTurns=5,viewExtent=7.23 if k=='a319n' else 6.94 if k=='a320n' else 6.6,
                     fixedGear=False,tailwheel=False,concept=False,groundAccess=1))
if __name__=='__main__':build(sys.argv[-1])
