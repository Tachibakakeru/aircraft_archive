"""Incremental interior build for the 23 aircraft in docs/deck551.md.
Coordinates in metres. Travels are bounded visual examples, not type data.
"""
from math import cos, sin, pi
from executive_interiors import Parts
from thrust_geometry import add
from deck548 import view, rocker

CLASSIC = set('a332 a333 a332p2f a333p2f a338 a339 a342 a343 a345 a346'.split())
SINGLE = {'a318','a320p2f','a321p2f'}
FUSION = {'cs100','cs300'}
ELECTRIC = {'a35k','a380'}
BOEING = {'b738bcf','b752','b753','b762','b763','b764'}
TYPES = CLASSIC | SINGLE | FUSION | ELECTRIC | BOEING
SIDES = (-1,1)


def selector(k,m):
    # Compact centre channel between the DUs on Fusion and the 767-400ER.
    x,y,z = ((.149,.784,-.69) if k in CLASSIC else (.144,.671,-.692) if k in SINGLE
             else (0,.780,-.692) if k in FUSION else
             {'a35k':(.214,.812,-.70),'a380':(.153,.813,-.733),
              'b738bcf':(.158,.834,-.707),'b752':(.233,.845,-.704),'b753':(.233,.845,-.704),
              'b762':(.273,.843,-.703),'b763':(.273,.843,-.703),'b764':(0,.85,-.694)}[k])
    b=k in BOEING
    r=.017 if k in FUSION else .021 if b else .023
    w=.043 if b else .032
    a=Parts()
    a.pad('bay',(x,y,z-.009),(.055,.146 if b else .126,.021),.008)
    a.pad('ink',(x,y,z+.001),(.018,.113 if b else .092,.006),.006)
    for h in SIDES:
        a.box('ivory',(x+.018,y+h*.036,z+.003),(.012,.002,.003))
        a.pin('alloy',x-.018,y+h*.047,z+.002,.003,.003)
    if b and k!='b764':
        a.box('ivory',(x+.018,y,z+.003),(.012,.002,.003))
        a.pin('charcoal',x+.02,y-.055,z,.006,.014)
    add(m,a,'Undercarriage selector detents')
    a=Parts()
    a.pin('rubber',x-.012,y,z+.013,.008,.024,0)
    p=x,y,z+.013
    depth=.063 if b else .056
    dz=z+.013+depth
    v=y-(.043 if b else .035)
    a.rod('alloy',p,(x,v,dz),.007)
    a.pin('chrome',x-w*.61,v,dz,.009,w*1.22,0)
    a.pin('bezel',x-w/2,v,dz,r,w,0)
    for s in SIDES:
        a.pin('ivory' if not b else 'alloy',x+s*w*.5,v,dz,r*.65,.002*s,0)
        a.pin('ink',x+s*w*.56,v,dz,r*.22,.003*s,0)
    add(m,a,'Gear selector','gear',p,-1.2 if b else -1.12)
    # Separate group indicators. Modern glass decks use a compact visual
    # repeater for the preview instead of emulating ECAM/EICAS pages here.
    quad=k.startswith('a34')
    if k in CLASSIC:
        pts=[(.201,.973,-.68)]+[(.201+.045*i,.934,-.68) for i in ([-1,0,1] if quad else [-.5,.5])]
    else:
        h=y+(.091 if b else .073)
        pts=[(x,h,z+.003)]+[(x+i*.017,h-.015,z+.003) for i in SIDES]
        if k=='a380':pts.extend((x+i*.008,h-.030,z+.003) for i in SIDES)
    if k in SINGLE:
        pts=[(.141+.042*i,.94,-.684) for i in range(3)]
    m['gearGroups551']=len(pts)
    classic=k in CLASSIC|SINGLE
    if not classic:
        plate=Parts()
        for xx,yy,zz in pts:
            plate.pad('ink',(xx,yy,zz-.005),(.015,.013,.008),.002)
        add(m,plate,'Gear indicator sockets')
    for phase,col in [('down','green'),('transit','red' if classic else 'amber')]:
        a=Parts()
        for xx,yy,zz in pts:
            if classic and phase=='down':
                a.loft(col,[[(xx-.011,yy+.004,v),(xx+.011,yy+.004,v),(xx,yy-.008,v)]
                            for v in (zz-.002,zz+.002)])
            else:
                a.box(col,(xx,yy+.006*classic,zz),(.022 if classic else .012,.006,.004))
        add(m,a,'Undercarriage '+phase+' lamps')
    m['focus551']=len(m['views'])
    view(m,'起落架手柄|Gear lever|脚レバー',
         (x+.081,y+.016,z+.367),(x,y+(.038 if k in CLASSIC else .015),z),58)


def electric(k,m):
    # Synchronized pair of split contacts. Attach to the moving sidestick
    # on C Series, fixed centre pedestal on XWB and Super.
    for side in SIDES if k in FUSION else [-1]:
        if k in FUSION:
            parent=next(j['id'] for j in m['rig'] if j['channel']=='ailerons' and side*j['pv'][0]>0)
            x,y,z=side*.87,.855,-.165
            w=.027
        else:
            parent=None
            x,y,z=(-.06,.485,.064) if k=='a380' else (-.05,.498,.055)
            if k=='c919':x,y,z=.0,.532,.091
            w=.054
        tag='LH' if side<0 else 'RH'
        a=Parts()
        if not parent:
            # Seat the surround on the actual pedestal height.
            h=.439 if k=='a380' else .485 if k=='c919' else .452
            a.pad('bay',(x,(h+y-w*.68)/2,z),(w*1.22,y-w*.68-h+.002,w*1.49),.007,1)
        a.pad('alloy',(x,y-w*.51,z),(w*1.14,w*.4,w*1.43),w*.135,1)
        a.pad('ink',(x,y-w*.35,z),(w,w*.14,w*1.28),w*.1,1)
        n=len(m['meshes'])
        add(m,a,tag+' trim switch socket')
        if parent:
            for e in m['meshes'][n:]:e['joint']=parent
        a=Parts()
        a.pin('rubber',x-w*.422,y-w*.14,z,w*.137,w*.844,0)
        for s in SIDES:
            u=x+s*w*.235
            a.pad('charcoal',(u,y,z),(w*.417,w*.32,w*.96),w*.09,1)
            for h in SIDES:
                a.box('ivory',(u,y+w*.168,z+h*w*.34),(w*.26,w*.05,w*.063))
        add(m,a,tag+' pitch trim switch','trim',(x,y,z),.185,parent=parent)
        if parent:
            view(m,('左座側桿配平|Left sidestick trim|左席トリム' if side<0 else
                    '右座側桿配平|Right sidestick trim|右席トリム'),
                 (x-side*.072,y+.156,z+.085),(x,y-.023,z),49)
        else:
            view(m,'俯仰配平開關|Pitch trim switches|ピッチトリムスイッチ',
                 (x-.04,y+.232,z+.066),(x,y,z),48)


def finish(k,m):
    if k not in TYPES:return
    m.update(refit548=True,deck551=True)
    m['yawStart551']=(6 if m.get('freighter') else 13 if k.startswith('b76') else
                      8 if k in ('a338','a339','a35k') else 5)
    pedals=[j for j in m['rig'] if j['channel']=='rudder']
    assert len(pedals)==4,k
    for s in SIDES:
        pair=sorted([j for j in pedals if j['pv'][0]*s>0],key=lambda j:j['pv'][0])
        for f,j in zip(SIDES,pair):j['foot']=f
        u=sum(j['pv'][0] for j in pair)/2
        z=-.538 if k in SINGLE|FUSION|{'b738bcf','b752','b753'} else -.586
        dz=.15 if k in BOEING and not k.startswith('b76') else .19 if k.startswith('b76') else .275 if k in CLASSIC else .201
        view(m,'左座腳蹬|Captain pedals|左席ペダル' if s<0 else '右座腳蹬|First officer pedals|右席ペダル',
             (u,.275,z+dz),(u,.17,z),86)
    selector(k,m)
    if k in ELECTRIC|FUSION:
        electric(k,m)
    elif k in BOEING:
        rocker(m,k)
        rocker(m,k,side=1)
    if k in SINGLE|CLASSIC|{'b738bcf'}:
        view(m,'俯仰配平輪|Pitch trim wheels|ピッチトリムホイール',
             (-.285,.772,.075),(-.104,.495,-.165),63)
    view(m,'主儀表|Flight instruments|主計器',(0,.883,.19),(0,.818,-.686),78)
