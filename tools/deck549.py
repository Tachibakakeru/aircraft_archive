"""Controls and local installation details for the 27 refits in docs/deck549.md."""
from math import pi
from executive_interiors import Parts
from thrust_geometry import add
from deck548 import view, rocker, gear_handle

EXEC = {'ascend','citationxls','p180'}
AIRBUS = set('a319 a320 a321 a319n a320n a321n a321xlr'.split())
NG = set('b736 b737 b738 b739'.split())
MAX = set('b37m b38m b39m b3xm'.split())
CRJ = {'crj100','crj200'}
ERJ = {'erj135','erj140','erj145'}
COMAC = {'c909','c909f'}
FOKKER = {'f70','f100'}
REG = CRJ | ERJ | FOKKER | COMAC
NARROW = AIRBUS | NG | MAX


def selector(k,m):
    if k in AIRBUS:
        x,y,z=.144,.671,-.692
    elif k in NG:
        x,y,z=.158,.834,-.707
    elif k in MAX:
        x,y,z=0,.776,-.702
    elif k in COMAC | FOKKER:
        x,y,z=.191,.824,-.66
    elif k in CRJ:
        x,y,z=.0,.743,-.645
    elif k in ERJ:
        x,y,z=.196,.732,-.661
    else:
        x,y,z={'p180':.212,'ascend':.218}.get(k,.04),.754,-.566
    gear_handle(m,x,y,z)
    view(m,'起落架手柄|Landing gear selector|脚レバー',
         (x+.063,y+.056,z+.279),(x,y,z),46)
    if k in NG:
        a=Parts()
        a.box('ivory',(x+.018,y,z+.002),(.012,.002,.002))
        a.pin('rubber',x+.043,y-.061,z-.006,.009,.021)
        add(m,a,'NG OFF mark and override')


def flight(k,m):
    if k in EXEC:
        m['extraLabels']=[['左座腳蹬','Left seat pedals','左席ペダル'],
                          ['右座腳蹬','Right seat pedals','右席ペダル']]
    else:
        x,z=(.571,-.538) if k in AIRBUS else (.558,-.544) if k in NG|MAX else (.534 if k in CRJ|ERJ else .6,-.611)
        for s in (-1,1):
            view(m,'左座腳蹬|Captain pedals|左席ペダル' if s<0 else '右座腳蹬|First officer pedals|右席ペダル',
                 (x*s,.31 if k in REG else .274,z+(.12 if k in REG else .147 if k not in AIRBUS else .19)),(x*s,.171,z),85)
    selector(k,m)
    if k in NARROW:
        if k not in AIRBUS:
            rocker(m,k)
        view(m,'俯仰配平輪|Pitch trim wheels|ピッチトリムホイール',
             (-.219 if k in AIRBUS else -.297,.759,.069),(-.1,.482,-.169),62)
    else:
        rocker(m,k)
    view(m,'主儀表|Flight instruments|主計器',(0,.893,.112),(0,.79,-.65),76)


def console(k,a):
    if k=='p180':
        # Separate tracks for both power and condition levers. Clearance is
        # measured about the moving shafts, not just the top of the grip.
        for x in (-.067,-.025,.033,.069):
            a.box('ink',(x,.468,-.17),(.017,.026,.122))
        for l,r in [(-.09,-.076),(-.058,-.034),(-.016,.024),(.042,.060),(.078,.092)]:
            x=(l+r)*.5
            a.pad('charcoal',(x,.478,-.17),(r-l,.046,.131),.006,0)
            for n in range(-4,5):
                a.box('ivory' if n else 'amber',(x,.5016,-.17+.013*n),
                      ((r-l)*(.73 if n%2==0 else .4),.0015,.002))
    else:
        for d in (-1,1):
            x=d*.121
            a.pad('bay',(x,.469,-.285),(.096,.028,.073),.01,1)
            for j in range(2):
                xx=x+.042*(j-.5)
                a.pin('rubber',xx,.484,-.285,.016,.013,1)
                a.pin('alloy',xx,.497,-.285,.012,.006,1)
                a.box('ivory',(xx,.504,-.292),(.002,.002,.009))


def lounge(k,a,s,windows):
    for d in (-1,1):
        x=d*(s.width/2-.102)
        for z in windows:
            if k=='p180':
                a.pad(s.veneer,(x,.715,z),(.086,.026,.265),.021,1)
                for i in (-1,1):
                    a.pin('alloy',x,.728,z+i*.067,.023,.007,1)
                    a.pin('ink',x,.735,z+i*.067,.018,.004,1)
            else:
                a.pad('chrome',(x,.707,z),(.079,.018,.174),.015,1)
                a.pad('ink',(x,.717,z),(.062,.005,.151),.012,1)
                for j in range(4):
                    a.box('lamp',(x,.72,z+(j-1.5)*.034),(.024,.002,.005))
        if k=='ascend':
            a.box('lamp',(d*.293,s.height-.018,2+s.length/2),(.014,.011,s.length-.19))


def avanti(m):
    # Left pair controls power, lift the handles at idle for the ground range.
    # Right pair represents the propeller end of the condition lever travel.
    m['deck']='Avanti EVO'
    m['thrust']=dict(mode='ga',gates=[[0,'IDLE'],[1,'MAX']],reverse='beta',aft=.49)
    m['meshes']=[e for e in m['meshes'] if e.get('joint')!='Throttle']
    j=next(j for j in m['rig'] if j['channel']=='power')
    x0,y0,z0=-.046,.481,-.17
    j.update(pv=[x0,y0,z0],angle=-.69)
    handles,lock,cond=Parts(),Parts(),Parts()
    for s in (-1,1):
        x=x0+s*.021
        handles.rod('chrome',(x,y0+.008,z0),(x,.571,z0),.006)
        handles.pad('rubber',(x,.571,z0),(.034,.034,.044),.009)
        lock.pad('charcoal',(x,.596,z0),(.036,.014,.047),.006)
        for i in range(4):
            lock.box('grey',(x,.604,z0+.009*(i-1.5)),(.029,.002,.003))
        x=.051+s*.018
        cond.rod('chrome',(x,.49,z0),(x,.564,z0-.02),.005)
        cond.pin('ivory',x-.013,.564,z0-.02,.016,.026,0)
        cond.pin('red',x-.007,.564,z0-.02,.0164,.014,0)
    add(m,handles,'PT6A power grips')
    for e in m['meshes']:
        if e['name'].startswith('PT6A power grips'):e['joint']='Throttle'
    add(m,lock,'Beta lift','reverse',(x0,.596,z0),slide=(0,.01,0),parent='Throttle')
    add(m,cond,'Condition levers','pitch',(.051,.481,z0),.61)
    switch=Parts()
    switch.pin('bezel',-.089,.571,z0,.01,-.007,0)
    add(m,switch,'GA push','toga',(-.09,.571,z0),slide=(.004,0,0),parent='Throttle')
    view(m,'動力桿與反槳|Power and beta range|出力とベータ範囲',(-.153,.827,-.04),(-.014,.54,-.163),54)


def finish(k,m):
    if k not in EXEC | REG | NARROW:return
    m.update(refit548=True,deck549=True)
    flight(k,m)
    if k=='p180':avanti(m)
