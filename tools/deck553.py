"""Executive deck controls in metres. Configuration evidence and limits in docs/deck553.md."""
from math import atan2, sin, cos, tau
from executive_interiors import Parts
from thrust_geometry import add
from deck548 import view, rocker

SIDES=(-1,1)
# Mount relative to each lower instrument shelf. Profiles share components
# within a series, not a complete cockpit or a normalized screen overlay.
MOUNTS={
    'citationm2':('cj',.206,.541,-.501),
    'cj1':('legacy',.199,.536,-.503),
    'cj2':('legacy',.199,.536,-.503),
    'cj3':('legacy',.203,.541,-.503),
    'citationcj3':('cj',.206,.541,-.501),
    'cj4':('proline',.203,.55,-.505),
    'citationcj4':('cj',.207,.55,-.505),
    'citationlat':('g5000',.244,.604,-.51),
    'citationlong':('g5000',.252,.604,-.51),
    'c750':('cx',.225,.557,-.495),
    'c750p':('cx',.225,.57,-.495),
    'cl3500':('challenger',.25,.60,-.506),
    'cl650':('challenger',-.25,.60,-.506),
    'global5500':('vision',.265,.613,-.506),
    'global6500':('vision',.265,.613,-.506),
    'global7500':('bd7',.269,.612,-.508),
    'global8000':('bd7',.269,.612,-.508),
    'g400':('symmetry',.244,.607,-.503),
    'g500':('symmetry',.244,.607,-.503),
    'g600':('symmetry',.244,.607,-.503),
    'g700':('symmetry',.254,.602,-.503),
    'g800':('symmetry',.254,.602,-.503),
    'f2000lxs':('easy',.268,.598,-.505),
    'f900lx':('easy',.275,.597,-.505),
    'f6x':('easy3',.262,.602,-.505),
    'f8x':('easy3',.274,.603,-.505),
    'phenom100ex':('prodigy',.212,.542,-.5),
    'phenom300ev':('prodigy',.212,.55,-.5),
    'praetor500e':('fusion',.237,.59,-.505),
    'praetor600e':('fusion',.237,.59,-.505),
}
TYPES=set(MOUNTS)
DRUM={'citationm2','cj1','cj2','cj3','citationcj3'}


def classic_console(k,a):
    """Representative early 525 installations, not universal serial-number options.

    Aft of the trim drum, preserve the forward throttle and speedbrake arcs.
    Plate features are static; actuator geometry is separate.
    """
    collins=k=='cj3'
    offset={'cj1':-.066,'cj2':-.058,'cj3':0}[k]
    width=.153 if collins else .147
    a.pad('bezel',(offset,.464,.266),(width,.021,.304),.008,1)
    a.pad('ink',(offset,.476,.19),(width-.039,.01,.109),.005,1)
    for s in SIDES:
        n=6 if collins else 5
        for i in range(n):
            x=offset+s*(width-.018)*.5
            a.box('grey',(x,.478,.145+.09*i/(n-1)),(.012,.006,.009))
    for i in range(6):
        a.box('green' if i!=2 else 'cyan',(offset-.014,.4815,.151+.015*i),(.059,.001,.002))
    if collins:
        for j in range(12):
            a.box('grey',(offset+(j%6-2.5)*.022,.478,.259+(j//6)*.014),(.019,.008,.01))
    for i in range(5):
        for j in range(6):
            x=offset+(j-2.5)*.021
            z=(.299 if collins else .271)+.022*i
            a.pad('charcoal',(x,.479,z),(.018,.009,.017),.003,1)
            a.box('ivory',(x,.484,z),(.006,.001,.003))
    if k=='cj1':
        # Single UNS, rectangular auxiliary keys and rotary control bank.
        for j in range(5):
            a.box('grey',(offset+(j-2)*.025,.479,.397),(.02,.009,.013))
        for y in (.16,.259,.358):
            a.pad('bay',(.088,.463,y),(.137,.021,.09),.006,1)
            for s in SIDES:
                a.pin('alloy',.088+s*.037,.474,y,.017,.015,1)
                a.pin('bezel',.088+s*.037,.489,y,.014,.008,1)
                a.box('ivory',(.088+s*.037,.497,y-.008),(.003,.001,.01))
    elif k=='cj2':
        # Extended numeric row and navigator controls on the right rail.
        for i in range(2):
            for j in range(6):
                a.box('grey',(offset+(j-2.5)*.021,.479,.383+.018*i),(.016,.009,.013))
        for z in (.193,.338):
            a.pad('charcoal',(.093,.464,z),(.132,.023,.125),.008,1)
            a.pad('ink',(.093,.479,z-.012),(.088,.012,.078),.004,1)
            for s in SIDES:
                a.pin('grey',.093+s*.049,.477,z+.042,.012,.014,1)
                a.pin('bezel',.093+s*.049,.491,z+.042,.009,.008,1)
            for j in range(5):
                a.box('grey',(.093+.015*(j-2),.48,z+.043),(.011,.012,.01))
    else:
        for s in SIDES:
            x=.122*s
            a.pad('bay',(x,.465,.268),(.074,.017,.298),.006,1)
            for j in range(5):
                z=.163+.05*j
                a.box('ink',(x,.477,z),(.049,.008,.034))
                a.pad('grey',(x,.485,z),(.032,.012,.017),.004,1)
                a.box('ivory',(x,.492,z),(.021,.002,.003))


def selector(k,m):
    family,x,y,z=MOUNTS[k]
    compact=family in ('cj','legacy','proline','prodigy')
    cessna=compact and family!='prodigy' or family in ('cx','g5000')
    r,w,d,stem=(.016,.034,.025,.048) if compact else (.020,.04,.032,.058)
    classic=family in ('cx','legacy','challenger')
    a=Parts()
    a.pad('charcoal',(x,y,z-.045),(.048,d*2+.038,.091),.007)
    a.pad('ink',(x,y,z+.001),(.015,d*2+.022,.005),.006)
    for s in SIDES:
        a.box('ivory',(x+.016,y+d*s,z+.002),(.009,.002,.002))
        a.pin('chrome',x-.017,y+(d+.008)*s,z+.001,.0025,.002)
    if family in ('easy','easy3','challenger','vision','bd7'):
        a.pin('alloy',x+.019,y,z,.005,.003)
        a.pin('rubber',x+.019,y,z+.003,.0035,.004)
    add(m,a,'Undercarriage selector detents')
    a=Parts()
    p=(x,y,z+.012)
    u=p[2]+stem
    v=y-d
    a.pin('rubber',x-.014,y,p[2],.008,.028,0)
    a.rod('chrome',p,(x,v,u),.006 if compact else .0075)
    a.pin('bezel',x-w/2,v,u,r,w,0)
    if classic:
        for i in (-.36,-.18,0,.18,.36):
            a.pin('rubber',x+w*i-.0016,v,u,r+.0014,.0032,0)
    elif family in ('symmetry','prodigy','fusion'):
        a.pin('grey',x-w*.29,v,u,r+.001,w*.58,0)
    for s in SIDES:
        a.pin('alloy' if classic else 'ivory',x+s*w*.5,v,u,.69*r,.002*s,0)
        a.pin('ink',x+s*(w*.5+.002),v,u,r*.265,.002*s,0)
    add(m,a,'Gear selector','gear',p,-2*atan2(d,stem))
    # Three teaching lamps, also mirrored by the gear status display.
    m['gearGroups551']=3
    m['gearTransit']='red' if cessna else 'amber'
    pos=y+d+.034
    pts=[(x+i*.016,pos+j*.012,z+.005) for i,j in [(0,1),(-1,0),(1,0)]]
    a=Parts()
    a.pad('charcoal',(x,pos+.005,z-.043),(.052,.03,.09),.005)
    for xx,yy,zz in pts:
        a.pad('ink',(xx,yy,zz-.003),(.015,.011,.005),.002)
    add(m,a,'Gear indicator sockets')
    for phase,col in [('down','green'),('transit',m['gearTransit'])]:
        a=Parts()
        for xx,yy,zz in pts:
            a.box(col,(xx,yy,zz),(.011,.006,.004))
        add(m,a,'Undercarriage '+phase+' lamps')
    m['focus553']=len(m['views'])
    view(m,'起落架手柄|Gear lever|脚レバー',(x+(.074 if x<0 else -.074),y+.025,z+.278),
         (x,y-.005,z),54)


def thumb(m,s):
    # Ground indication only. No speed-stability or FBW laws are simulated.
    bd=m['deck']=='BD7'
    grip=next(j for j in m['rig'] if j['channel']=='ailerons' and j['pv'][0]*s>0)
    x=grip['pv'][0]+s*(-.003 if bd else .012)
    y,z=(.908,-.207) if bd else (.914,-.217)
    label='Captain' if s<0 else 'FO'
    a=Parts()
    a.pad('bezel',(x,y-.006,z-.017),(.029,.032,.025),.008)
    start=len(m['meshes'])
    add(m,a,label+' thumb guard')
    for e in m['meshes'][start:]:e['joint']=grip['id']
    a=Parts()
    a.pin('rubber',x,y,z-.005,.008,.01)
    if bd:
        a.pad('grey',(x,y,z+.006),(.019,.028,.012),.005)
        for j in SIDES:a.box('ivory',(x,y+.009*j,z+.012),(.011,.002,.002))
    else:
        a.pin('grey',x,y,z+.003,.012,.007)
        for j in SIDES:
            a.box('ivory',(x,y+.008*j,z+.01),(.003,.005,.002))
            a.box('ivory',(x+.008*j,y,z+.01),(.005,.003,.002))
    add(m,a,label+' stick trim','trim',(x,y,z),.27,parent=grip['id'])
    view(m,'左側桿配平|Left stick trim|左スティックトリム' if s<0 else '右側桿配平|Right stick trim|右スティックトリム',
         (x-s*.055,y+.064,z+.123),(x,y-.022,z),48)


def pedestal(k,m):
    easy=m['deck']=='DAX'
    x,y,z=(-.106,.545,.076) if easy else (.103,.521,.065)
    a=Parts()
    a.pad('bezel',(x,y-.04,z),(.062,.06,.087),.007,1)
    for s in SIDES:
        a.pad('alloy',(x+.025*s,y-.007,z),(.005,.026,.054),.002,1)
        a.box('ivory',(x,y-.009,z+s*.033),(.017,.002,.003))
    add(m,a,'Manual trim gate')
    a=Parts()
    a.pin('rubber',x-.02,y,z,.009,.04,0)
    for i in ([0] if easy else [-1,1]):
        u=x+i*.009
        a.pad('grey',(u,y+.006,z),(.029 if easy else .016,.015,.042),.005,1)
        a.box('ivory',(u,y+.014,z),(.012,.002,.003))
    add(m,a,'Manual pitch trim','trim',(x,y,z),.27)
    view(m,'手動配平示意|Manual trim demo|手動トリム例',(x+.027,y+.196,z+.08),(x,y,z),49)


def trimwheel(m):
    x,y,z=-.165,.514,.038
    a=Parts()
    for s in SIDES:
        a.pad('charcoal',(x+s*.019,y-.051,z),(.011,.101,.089),.005,0)
        a.pin('alloy',x+s*.013,y,z,.008,s*.011,0)
    add(m,a,'Elevator trim bracket')
    a=Parts()
    a.pin('bezel',x-.011,y,z,.045,.022,0)
    for j in range(32):
        t=j*tau/32
        a.pin('ivory' if j%8==0 else 'rubber',x-.011,y+.045*cos(t),z+.045*sin(t),.0026,.022,0)
    add(m,a,'Elevator trim drum','trim',(x,y,z),1.4)
    view(m,'手動配平輪|Trim wheel|トリムホイール',(x-.06,y+.175,z+.11),(x,y,z),53)


# Supplement to normal pitch trim. Positions are modelling stations, not
# maintenance coordinates. Guard / stripes are static references.
BACKUP={
    'global7500':('stab',0,.519,.120),
    'global8000':('stab',0,.519,.120),
    'g500':('backup',0,.496,.355),
    'g600':('backup',0,.496,.355),
    'g700':('backup',0,.496,.355),
    'g800':('backup',0,.496,.355),
    'cj4':('secondary',-.106,.5,.326),
    'citationcj4':('secondary',-.106,.5,.326),
    'c750':('guarded',-.112,.5,.065),
    'c750p':('guarded',-.112,.5,.065),
    'phenom100ex':('phenom',.114,.502,.265),
    'phenom300ev':('phenom',.114,.502,.265),
}


def secondary(k,m):
    kind,x,y,z=BACKUP[k]
    a=Parts()
    a.pad('bezel',(x,y-.033,z),(.065,.043,.086),.007,1)
    for s in SIDES:
        a.pin('alloy',x+s*.018,y,z,.005,s*.012,0)
        a.box('ivory',(x,y-.011,z+s*.032),(.015,.002,.002))
        a.pad('charcoal',(x+s*.024,y-.007,z),(.008,.03,.05),.003,1)
        if kind=='guarded':
            a.rod('red',(x+s*.024,y+.009,z-.022),(x+s*.024,y+.009,z+.022),.002)
        if kind=='stab':
            a.box('amber',(x+s*.024,y+.008,z),(.005,.001,.025))
    add(m,a,'Secondary pitch gate')
    b=Parts()
    for i in ([-1,1] if kind in ('stab','secondary','guarded') else [0]):
        w=.016 if i else .028
        u=x+i*.009
        b.pin('rubber',u-w/2,y,z,.009,w,0)
        if kind=='phenom':
            b.pin('alloy',u,y+.004,z,.006,.016,1)
            b.pad('grey',(u,y+.021,z),(.025,.01,.02),.004,1)
        else:
            b.pad('grey',(u,y+.008,z),(w,.014,.039),.004,1)
            for s in SIDES:
                b.box('ivory',(u,y+.015,z+s*.013),(w*.65,.002,.003))
    add(m,b,'Secondary pitch trim','trim',(x,y,z),.29)
    view(m,'備用俯仰配平|Backup pitch trim|予備ピッチトリム',(x-.038,y+.161,z+.084),(x,y,z),43)


def finish(k,m):
    if k not in TYPES:return
    m.update(refit548=True,deck553=True,yawStart551=4 if k.startswith(('f','p')) else 13,
             extraLabels=[['左座腳蹬','Left seat pedals','左席ペダル'],['右座腳蹬','Right seat pedals','右席ペダル']])
    if len(m['views'])==10:
        v=m['views'][7]
        m['views'].insert(8,dict(eye=(0,1.06,v['eye'][2]-.83),
                                 target=(0,.73,v['eye'][2]+.72),fov=77))
    for s in SIDES:
        pair=sorted([j for j in m['rig'] if j['channel']=='rudder' and j['pv'][0]*s>0],key=lambda j:j['pv'][0])
        assert len(pair)==2,k
        for foot,j in zip(SIDES,pair):j['foot']=foot
    selector(k,m)
    if m['deck'] in ('DAX','E'):pedestal(k,m)
    elif m['deck'] in ('BD7','GVII','GVIII'):
        for s in SIDES:thumb(m,s)
    else:
        for s in SIDES:rocker(m,k,s)
    if k in DRUM:trimwheel(m)
    if k in BACKUP:secondary(k,m)
    view(m,'主儀表|Flight instruments|主計器',(0,.864,.116),(0,.807,-.594),82)
