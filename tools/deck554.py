"""Small aircraft controls. Metres, +Y up. Throws and electrical travel are illustrative."""
from math import cos, sin, pi, atan2
import numpy as np
from airlift_equipment import unpack
from executive_interiors import Parts
from thrust_geometry import add
from deck548 import view

TYPES=set('c172 c182 c182t c206 da40 da42 da50 da62 archerdx archerlx pilot100i seminole m350 m500 m700 sr20 sr22 sr22t baron bonanza kingair260 kingair360 kingair360er kodiak100 kodiak900 pc12pro tbm910 tbm960 da20 pa28 p2010 pmentor p2006t rv10 rv14 sling2 slingtsi xcub carboncub'.split())
YAW={k:t for t,keys in (
    (4,'da50 m700 kodiak100 pc12pro tbm910 tbm960'),
    (5,'da42 da62 seminole baron kingair260 kingair360 kingair360er p2006t'),
    (10,'c182 c182t c206 archerdx archerlx sr22 sr22t kodiak900 pa28 p2010 rv10 rv14'),
    (13,'pilot100i m350 m500')) for k in keys.split()}
# Lateral position and drop below glare shield, by panel layout.
GEAR={'da42':(-.119,.333),'da50':(-.019,.317),'da62':(-.019,.329),
      'seminole':(-.134,.35),'m350':(-.125,.336),'m500':(-.123,.351),'m700':(-.115,.332),
      'baron':(-.147,.335),'bonanza':(-.139,.331),'kingair260':(-.161,.37),
      'kingair360':(-.161,.364),'kingair360er':(-.161,.364),'pc12pro':(-.143,.356),
      'tbm910':(-.139,.324),'tbm960':(-.138,.339)}
ROLL=set('baron kingair260 kingair360 kingair360er kodiak100 pc12pro tbm910 tbm960'.split())
CESSNA={'c172','c182','c182t','c206'}
CIRRUS={'sr20','sr22','sr22t'}
WHEEL='升降舵配平輪|Pitch trim wheel|ピッチトリムホイール'


def wheel(k,m,c,top):
    a,b=Parts(),Parts()
    if k in ('p2010','p2006t'):
        x,y,z,r=(-.012,.316,-.046,.048) if k=='p2010' else (-.008,.369,-.133,.049)
        a.pad('charcoal',(x+.019,y-.048,z),(.011,.132,.083),.005)
        for n in range(-3,4):
            a.box('ivory',(x+.021,y+.018,z+n*.01),(.012,.002,.002))
    elif k in CESSNA:
        x,y,z,r=-.051,c-.528,-.305,.058
        a.pad('charcoal',(x+.019,y,z-.031),(.009,.076,.086),.004)
    elif k.startswith(('kingair','kodiak','tbm')) or k in ('m350','m500','m700'):
        r=.075 if k.startswith('kingair') else .059
        x,y,z=-.115,top-.004,-.188 if k.startswith('k') else -.158
        if k=='m350':x=.115
        a.pad('charcoal',(x+(-.024 if k=='m350' else .021),y-.015,z),(.018,.059,.069),.006)
    else:
        x,y,z,r=.046,top+.056,-.08,.042
        if k in ('baron','bonanza'):x=-.046
        if k.startswith('da'):x=.005
        a.pad('charcoal',(x+.019,y-.026,z),(.01,.08,.062),.004)
    a.pin('alloy',x-.023 if k=='m350' else x+.013,y,z,.009,.01,0)
    b.pin('rubber',x-.01,y,z,r,.02,0)
    for side in (-1,1):
        b.pin('grey',x+side*.01,y,z,.64*r,side*.001,0)
        b.pin('chrome',x+side*.011,y,z,.17*r,side*.001,0)
    for i in range(24):
        t=i*pi/12
        b.pin('ivory' if i==0 else 'charcoal',x-.011,y+r*sin(t),z+r*cos(t),.0025,.022,0)
    b.rod('ivory',(x-.011,y,z+.21*r),(x-.011,y,z+.95*r),.002)
    add(m,a,'Pitch wheel carrier')
    add(m,b,'Pitch trim wheel','trim',(x,y,z),-1.34)
    offset=.092 if k=='m350' else -.041 if k in ('p2010','p2006t') else -.092
    eye=(-.049,.549,-.113) if k=='p2006t' else (x+offset,y+.127,z+.171)
    view(m,WHEEL,eye,(x,y+.009,z),53)


def selector(k,m,c):
    x,drop=GEAR[k]
    y,z=c-drop,-.433
    d,stem=(.023,.044) if k.startswith('da') else (.026,.049)
    a,b=Parts(),Parts()
    a.pad('charcoal',(x,y+.015,z-.034),(.055,.128,.069),.006)
    a.pad('ink',(x,y,z+.001),(.014,d*2+.018,.004),.005)
    for s in (-1,1):
        a.box('ivory',(x+.017,y+d*s,z+.002),(.009,.002,.002))
        a.pin('chrome',x-.019,y+(d+.01)*s,z+.001,.0025,.002)
    p=(x,y,z+.012)
    u,v=p[2]+stem,y-d
    a.pin('bezel',x,y,z+.002,.01,.007)
    b.rod('chrome',p,(x,v,u),.006)
    b.pin('bezel',x-.016,v,u,.016,.032,0)
    for i in (-1,0,1):
        b.pin('rubber',x+.008*i-.002,v,u,.017,.004,0)
    for s in (-1,1):
        b.pin('ivory',x+s*.016,v,u,.011,.002*s,0)
        b.pin('ink',x+s*.018,v,u,.004,.002*s,0)
    m.update(gearGroups551=3,lamps554=True,gearTransit='red' if k.startswith(('m','da')) else 'amber')
    pts=[(x+i*.016,y+.054+j*.013,z+.005) for i,j in [(0,1),(-1,0),(1,0)]]
    for xx,yy,zz in pts:a.pad('ink',(xx,yy,zz-.003),(.015,.011,.005),.002)
    add(m,a,'Gear indicator sockets')
    add(m,b,'Gear selector','gear',p,-2*atan2(d,stem))
    for phase,col in [('down','green'),('transit',m['gearTransit'])]:
        a=Parts()
        for pt in pts:a.box(col,pt,(.011,.006,.004))
        add(m,a,'Undercarriage '+phase+' lamps')
    view(m,'起落架手柄|Gear lever|脚レバー',(x+.017,y+.079,z+.196),(x,y-.013,z),74)


def electric(k,m):
    # Fit the movable switch to the actual grip, including the yoke's pitch slide.
    yoke=m.get('light') and k not in CIRRUS and not k.startswith('da')
    for j in [q for q in m['rig'] if q['channel']=='ailerons']:
        side=1 if j['pv'][0]>0 else -1
        if side>0 and yoke and not k.startswith(('kingair','pc12')):continue
        if k in CIRRUS:
            x,y,z=j['pv'][0]-side*.052,j['pv'][1]+.15,-.212
        else:
            pts=np.vstack([unpack(e)[0] for e in m['meshes'] if e.get('joint')==j['id']])
            if yoke:
                toward=side if k=='pc12pro' else -1
                edge=pts[:,0]*toward
                pts=pts[edge>edge.max()-.036]
            y=pts[:,1].max()
            x,_,z=pts[pts[:,1]>y-.004].mean(0)
        if k.startswith('tbm'):x+=.024
        a,b=Parts(),Parts()
        p=(x,y+.014,z)
        a.pin('ink',x,y-.006,z,.014,.013,1)
        a.pin('alloy',x,y+.006,z,.006,.008,1)
        start=len(m['meshes'])
        add(m,a,j['id']+' trim socket')
        for e in m['meshes'][start:]:e['joint']=j['id']
        if yoke or k=='pmentor':
            for s in (-1,1):
                b.pad('charcoal',(x+s*.006,y+.016,z),(.011,.009,.029),.003)
                b.box('ivory',(x+s*.006,y+.021,z-.006),(.008,.002,.002))
        else:
            b.pin('grey',x,y+.011,z,.011,.009,1)
            for t in (-1,1):b.box('ivory',(x,y+.02,z+t*.006),(.009,.002,.002))
        add(m,b,j['id']+' trim','trim',p,.28,parent=j['id'])
        if side<0:
            view(m,'駕駛盤配平|Yoke trim|操縦輪トリム' if yoke else '操縱桿配平|Stick trim|操縦桿トリム',
                 (x+.05,y+.109,z+.117),(x,y-.012,z),48)
        if k in ('xcub','carboncub'):break


def lateral(k,m,c):
    if k in ('kodiak100','pc12pro','tbm910','tbm960'):
        # Electric roll trim on the pedestal. Deflection indicates command, not tab angle.
        x,y,z={'pc12pro':(.043,.453,-.161),'kodiak100':(.047,.448,-.105),
               'tbm910':(.04,.453,-.106),'tbm960':(.041,.453,-.117)}[k]
        a,b=Parts(),Parts()
        a.pad('charcoal',(x,y-.026,z),(.062,.028,.046),.006)
        for side in (-1,1):
            a.box('ivory',(x+side*.026,y-.011,z),(.003,.002,.017))
            b.box('ivory',(x+side*.014,y+.006,z),(.004,.002,.014))
        a.pin('alloy',x,y-.012,z,.005,.005,1)
        b.pad('bezel',(x,y,z),(.041,.011,.023),.004)
        add(m,a,'Roll trim bezel')
        add(m,b,'Roll trim switch','roll_trim',(x,y,z),-.219,(0,0,1))
        view(m,'副翼配平開關|Roll trim switch|エルロントリムスイッチ',(x-.031,y+.154,z+.078),(x,y,z),48)
        return
    x=.123 if k.startswith('kingair') else .11
    if k=='baron':x=-.05
    y,z=c-.319,-.424
    a,b=Parts(),Parts()
    a.pad('charcoal',(x,y,z-.039),(.084,.069,.078),.007)
    a.pin('grey',x,y,z,.018,.007)
    for i in range(-3,4):
        a.pin('ivory',x+.027*sin(i*.45),y+.027*cos(i*.45),z,.0017,.002)
    b.pin('rubber',x,y,z+.008,.016,.018)
    b.box('ivory',(x,y+.006,z+.026),(.003,.018,.002))
    add(m,a,'Aileron trim index')
    add(m,b,'Roll trim knob','roll_trim',(x,y,z),-1.35,(0,0,1))
    view(m,'副翼配平|Aileron trim|エルロントリム',(x-.039,y+.05,z+.184),(x,y,z),48)


def finish(k,m):
    if k not in TYPES:return
    m.update(deck554=True,refit548=True,yawView554=k in YAW,focus554=len(m['views']))
    if k in YAW:m['yawStart551']=YAW[k]
    if m.get('light'):
        m['extraLabels']=[['左座腳蹬','Left pedals','左席ペダル'],['右座腳蹬','Right pedals','右席ペダル']]
    for j in m['rig']:
        if j['channel']=='rudder':j['foot']=-1 if j['angle']>0 else 1
    c=m['height']*.677
    top=min(.417,c-.399)
    if k=='da20':
        view(m,'中央台配平開關|Console trim switch|中央トリムスイッチ',(.038,.362,.094),(0,.221,-.017),49)
    elif k=='pa28':view(m,WHEEL,(-.048,.34,-.061),(-.025,.149,-.165),54)
    elif m.get('ga') and k not in ('p2006t','p2010') or k in CIRRUS or k=='pc12pro':
        electric(k,m)
    else:
        wheel(k,m,c,top)
        if k not in ('p2010','p2006t','pilot100i','seminole','da42','da62','da50','kodiak900'):
            electric(k,m)
    if k in GEAR:selector(k,m,c)
    if k in ROLL:lateral(k,m,c)
    if 'P' in m.get('engineType',''):
        eye,target= ((.07,c-.356,-.119),(0,c-.403,-.358)) if k in CESSNA else ((-.019,top+.29,-.11),(0,top+.068,-.268))
        view(m,'螺旋槳變距|Propeller control|プロペラ制御',eye,target,52)
