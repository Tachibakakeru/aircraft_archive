"""Airliner crew controls. Metres, local axes in initial position. See docs/deck552.md."""
from math import cos, sin, tau
from executive_interiors import Parts
from deck548 import view, rocker
from deck551 import electric
from thrust_geometry import add

JUMBO={'b744','b748'}
TRIPLE={'b772','b772er','b773','b77l','b77w'}
DREAM={'b788','b789','b78x'}
DC={'dc1010','dc10','dc1040'}
WIDE=JUMBO | TRIPLE | DREAM | DC | {'b779','md11','a359'}
CRJ={'crj700','crj900','crj1000'}
E1={'e170','e175','e190','e195','e190f'}
E2={'e190e2','e195e2'}
WHISPER={'b461','bae146','b463','rj70','rj85','rj100'}
ATR={'atr4232','atr42','atr426','atr72'}
TYPES=WIDE | CRJ | E1 | E2 | WHISPER | ATR | {'q400','c919','b717'}
SIDES=(-1,1)


def gear_location(k):
    # Pivot projected onto each instrument face. The actual hinge sits
    # slightly forward of this point, clear of the slot.
    if k in JUMBO|TRIPLE:return .16,.822,-.699
    if k=='b779':return 0,.822,-.699
    if k in DREAM:return 0,.814,-.703
    if k=='a359':return .214,.812,-.70
    if k in DC:return .261,.837,-.711
    if k=='md11':return 0,.849,-.706
    if k in E1:return .183,.824,-.664
    if k in E2|{'c919'}:return .026,.802,-.664
    if k in CRJ:return 0,.733,-.654
    if k in WHISPER:return (.249 if k.startswith('rj') else .274),.809,-.717
    if k=='b717':return .285,.595,-.717
    if k in ('atr4232','atr42'):return .144,.716,-.709
    return .15,.78,-.718


def selector(k,m):
    x,y,z=gear_location(k)
    narrow=k not in WIDE
    classic=k in DC | WHISPER
    r=.016 if narrow else .022
    w=.055 if k in DC else .034 if narrow else .044
    d=.027 if narrow else .039
    stem=.049 if narrow else .063
    a=Parts()
    # Deep backplate seats against the individual panel, including bezels
    # set forward from the frame. White tick marks indicate lever travel.
    a.pad('charcoal',(x,y,z-.021),(.041 if narrow else .048,d*2+.039,.043),.007)
    a.pad('ink',(x,y,z+.001),(.015,d*2+.022,.005),.006)
    for j in SIDES:
        a.box('ivory',(x+.014,y+d*j,z+.002),(.008,.002,.002))
        a.pin('chrome',x-.015,y+(d+.008)*j,z+.001,.0025,.002)
    if k=='b744':
        a.box('ivory',(x+.014,y,z+.002),(.01,.002,.002))
        a.pin('alloy',x+.017,y-.049,z,.005,.006)
    if k in JUMBO|TRIPLE:
        a.pad('bezel',(x+.036,y-.046,z-.012),(.018,.026,.026),.005)
        a.pin('ivory',x+.036,y-.045,z,.005,.004)
    add(m,a,'Undercarriage selector detents')
    a=Parts()
    p=(x,y,z+.012)
    v=y-d
    u=p[2]+stem
    a.pin('rubber',x-.014,y,p[2],.008,.028,0)
    a.rod('chrome',p,(x,v,u),.0065 if narrow else .0085)
    a.pin('red' if classic else 'bezel',x-w/2,v,u,r,w,0)
    if classic:
        for i in (-.36,-.18,0,.18,.36):
            a.pin('red',x+w*i-.0016,v,u,r+.0014,.0032,0)
    for s in SIDES:
        a.pin('alloy' if classic else 'ivory',x+s*w*.5,v,u,.69*r,.002*s,0)
        a.pin('ink',x+s*(w*.5+.002),v,u,r*.265,.002*s,0)
    # Symmetric detents for the two end stops. Hydraulic OFF on -400
    # is a bezel reference, not an intermediate gear deployment command.
    from math import atan2
    add(m,a,'Gear selector','gear',p,-2*atan2(d,stem))
    loc=[(0,1),(-1,0),(1,0)]
    if k in JUMBO:loc.extend([(-.48,-1),(.48,-1)])
    if k in {'dc10','dc1040','md11'}:loc.append((0,-1))
    m['gearGroups551']=len(loc)
    m['gearTransit']='red' if k in ATR|WHISPER|DC else 'amber'
    # Close-up gauge repeats the wheel groups for educational use.
    low=k in E1 or k in ('atr426','atr72','q400','b779')
    pos=y+(-d-.041 if low else d+.037)
    if k in E1:pos=y-.056
    if k=='b717':pos=y+.039
    if k in ('atr426','atr72','q400'):pos=y+.072
    if k in DC:pos=.949
    pts=[(x+i*.016,pos+j*.012,z+.005) for i,j in loc]
    a=Parts()
    for xx,yy,zz in pts:
        a.pad('ink',(xx,yy,zz-.024),(.015,.011,.045),.002)
    add(m,a,'Gear indicator sockets')
    for phase,col in [('down','green'),('transit',m['gearTransit'])]:
        a=Parts()
        for xx,yy,zz in pts:
            a.box(col,(xx,yy,zz),(.011,.006,.004))
        if k in ATR and phase=='transit':
            a.pin('red',x+.014,y+.016,z+.002,.004,.004)
        add(m,a,'Undercarriage '+phase+' lamps')
    m['focus552']=len(m['views'])
    view(m,'起落架手柄|Gear lever|脚レバー',(x+.065,y+.031,z+(.303 if narrow else .374)),
         (x,y+.018,z),54)


def drum(m,k):
    # BAe 146 / Avro RJ: the elevator trim wheel also follows the
    # control-column thumb switches. Lower arc sits inside the shroud.
    x,y,z=-.006,.554,.183
    a=Parts()
    for s in SIDES:
        a.pad('charcoal',(x+s*.021,y-.049,z),(.012,.115,.113),.005,0)
        a.pin('alloy',x+s*.015,y,z,.011,s*.012,0)
    add(m,a,'Elevator trim bracket')
    a=Parts()
    a.pin('bezel',x-.013,y,z,.063,.026,0)
    for j in range(32):
        t=tau*j/32
        a.pin('ivory' if j%8==0 else 'rubber',x-.013,y+.063*cos(t),z+.063*sin(t),.003,.026,0)
    add(m,a,'Elevator trim drum','trim',(x,y,z),-2.27)
    view(m,'中央台配平輪|Pedestal trim wheel|中央トリムホイール',(.141,.783,.321),(x,y,z),47)


def alternate(m,k):
    # Paired switches on one trim channel. The throw indicates requested
    # trim, not a simulation of the two safety contacts or their cutouts.
    if k in JUMBO:
        x,y,z=-.252,.542,-.163
        height=.023
        width=.011
    elif k in DREAM:
        x,y,z=-.153,.461,-.059
        height=.048
        width=.007
    else:
        x,y,z=-.161,.552,-.158
        height=.055
        width=.01
    kit=Parts()
    if k in DREAM:
        kit.pad('alloy',(x,.433,z),(.037,.039,.104),.008,1)
    if k in JUMBO:
        kit.pad('charcoal',(x,.521,z),(.055,.03,.078),.007,1)
    if k in TRIPLE|{'b779'}:
        kit.pad('charcoal',(x,.536,z),(.044,.03,.081),.005,1)
    kit.pin('alloy',x-2.3*width,y,z,.006,width*4.6,0)
    for side in SIDES:
        u=x+side*width*1.14
        kit.pad('ink',(u,y-.004,z),(width*1.82,.011,.054),.005,1)
    add(m,kit,'Alternate trim stops')
    arms=Parts()
    for side in SIDES:
        u=x+side*width*1.14
        arms.rod('chrome',(u,y+.0061,z),(u,y+height,z),width*.48)
        length=.042 if k in JUMBO else .053 if k in DREAM else .079
        arms.pad('bezel' if k in JUMBO|{'b779'} else 'bone',(u,y+height,z),
                 (width*2,.016 if k in JUMBO else .023,length),.004,1)
        for i in (-1,0,1):
            arms.box('alloy',(u,y+height+(.008 if k in JUMBO else .0115),z+i*.009),
                     (width*1.75,.0016,.002))
    add(m,arms,'Alternate pitch trim','trim',(x,y,z),.22 if k in JUMBO else .32)
    view(m,'備用俯仰配平|Alternate pitch trim|予備ピッチトリム',
         (x-.078,y+height+.208,z+.12),(x,y+height,z),53)


def finish(k,m):
    if k not in TYPES:return
    t=13 if k in TRIPLE|DREAM|CRJ|{'b779'} else 6 if k in ATR|{'e190f'} else 8 if k in E1|E2|{'a359','c919'} else 5
    m.update(refit548=True,deck552=True,yawStart551=t)
    pedals=[j for j in m['rig'] if j['channel']=='rudder']
    for s in SIDES:
        pair=sorted([j for j in pedals if j['pv'][0]*s>0],key=lambda j:j['pv'][0])
        assert len(pair)==2,k
        for sign,j in zip(SIDES,pair):j['foot']=sign
        x=sum(j['pv'][0] for j in pair)*.5
        target=-.581 if k in WIDE else -.685 if k in WHISPER|ATR|{'q400','b717'} else -.604
        dz=.10 if k in CRJ|E1|E2 else .143 if k in DREAM|WHISPER|ATR|{'q400','b717'} else .19 if k in WIDE else .215
        view(m,'左座腳蹬|Captain pedals|左席ペダル' if s<0 else '右座腳蹬|First officer pedals|右席ペダル',
             (x,.222,target+dz),(x,.164,target),106 if k in CRJ|E1|E2 else 91)
    selector(k,m)
    if k in ('a359','c919'):
        electric(k,m)
    else:
        for side in SIDES:rocker(m,k,side)
    if k in JUMBO|TRIPLE|DREAM|{"b779"}:alternate(m,k)
    if k in WHISPER:drum(m,k)
    if k in ATR:
        j=next(v for v in m['rig'] if v['channel']=='propbrake')
        x,y,z=j['pv']
        view(m,'螺旋槳煞車|Propeller brake|プロペラブレーキ',(x+.063,y-.279,z+.097),(x,y-.056,z),58)
        view(m,'副翼配平|Aileron trim|エルロントリム',(-.068,.795,.245),(-.075,.464,.119),49)
    if k in ATR|{'q400'}:
        view(m,'螺旋槳狀態桿|Condition levers|コンディションレバー',(.273,.857,.062),(.062,.546,-.091),61)
    view(m,'主儀表|Flight instruments|主計器',(0,.87,.173),(0,.818,-.697),78)
