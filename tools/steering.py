"""Taxi controls in cabin coordinates. Travel is illustrative, not a control ratio."""
from math import sin, cos, pi


def handwheel(o, fixed, x, y, z, kind='bow', radius=.067, travel=1.16):
    """Horizontal console pivot. Keep the bezel and its centre mark fixed."""
    from executive_interiors import Parts
    r=radius
    g=Parts()
    def at(t,scale=1,h=.046):
        return (x+scale*r*sin(t),y+h,z-scale*r*cos(t))
    fixed.pin('charcoal',x,y-.003,z,r*.79,.014,1)
    fixed.pin('alloy',x,y+.011,z,r*.67,.004,1)
    for i in range(-3,4):
        t=i*.36
        fixed.rod('ivory' if not i else 'bezel',at(t,.46,.016),at(t,.65,.016),.002,8)
    g.pin('bezel',x,y+.015,z,.019,.034,1)
    g.pin('grey',x,y+.049,z,.018,.005,1)
    g.rod('ivory',(x,y+.055,z),(x,y+.055,z-.016),.0026)
    if kind=='crank':
        g.rod('charcoal',(x,y+.038,z),(x-r,y+.066,z-.016),.012)
        g.pin('bezel',x-r,y+.047,z-.016,.017,.059,1)
    elif kind=='grip':
        g.line('charcoal',.015,(x,y+.044,z),(x,y+.086,z),(x+r*.73,y+.108,z+.013),(x+r*.73,y+.135,z+.013))
        g.pin('grey',x+r*.73,y+.134,z+.013,.012,.006,1)
    else:
        angle=pi if kind=='rim' else 1.38
        g.line('rubber',.011,*[at(angle*i/16) for i in range(-16,17)])
        for t in ([0,2*pi/3,-2*pi/3] if kind=='rim' else [-angle,angle]):
            g.rod('charcoal',(x,y+.042,z),at(t),.009)
        if kind=='rim':g.pin('bezel',x,y+.044,z-r,.014,.037,1)
    o.joint(g,('Captain' if x<0 else 'First officer')+' tiller','steer',
            (x,y+.015,z),(0,1,0),travel)


def latitude_tiller(o, fixed, x, y, z):
    # 680A pilot's ledge. A short fore/aft grip rather than an airliner rim.
    # The wheel authority is specified separately in build_light_aircraft.
    from executive_interiors import Parts
    # Close-up camera: smooth the visible bezel and keep its index exposed.
    for mat,bottom,top,r in [('charcoal',-.002,.009,.057),
                             ('alloy',.009,.012,.054),
                             ('bezel',.012,.015,.051)]:
        fixed.rod(mat,(x,y+bottom,z),(x,y+top,z),r,48)
    for i in range(-3,4):
        t=i*.39
        def tick(r):
            return x+r*sin(t),y+.0155,z-r*cos(t)
        fixed.rod('ivory' if i==0 else 'grey',tick(.034 if not i else .041),tick(.049),.0015,10)
    g=Parts()
    g.rod('dark',(x,y+.016,z),(x,y+.032,z),.026,36)
    g.pad('bezel',(x,y+.034,z),(.042,.023,.082),.016,1,.006)
    g.pad('rubber',(x,y+.048,z),(.039,.024,.093),.018,1,.008)
    for side in (-1,1):
        g.pad('alloy',(x,y+.045,z+side*.043),(.027,.016,.010),.005,1,.003)
    g.pad('ivory',(x,y+.060,z-.030),(.004,.002,.015),.001,1,.0005)
    o.joint(g,'Captain tiller','steer',(x,y+.016,z),(0,1,0),1.16)


def fit_station(o, group):
    # Geometry in the local flight-deck frame. Different airframes in the
    # same family have different column positions and instrument heights.
    from executive_interiors import Parts
    key=o.id
    if key not in ('acj220','l410ng','dhc6-400','an8','an10','an12','an22','an24',
                   'an26','an30','an32','an70','an71','an72','an74','an124',
                   'an132','an140','an148','an158','an178','an225'):
        return
    a=Parts()
    cx,cy,cz=next(j['pv'] for j in o.rig if j['channel']=='ailerons')
    if key=='dhc6-400':
        # NW STEER on the left of the centre control column.
        x,y,z=-.118,.545,-.249
        a.box('charcoal',(-.084,y-.026,z),(.141,.052,.106))
        handwheel(o,a,x,y,z,'crank',.037,.85)
    elif key=='acj220':
        x,y,z=cx+.073,.587,-.372
        a.pad('bay',(x,y-.082,z),(.153,.164,.139),.021,1)
        handwheel(o,a,x,y,z,'grip',.045,1.08)
    else:
        x=cx-(.51 if key in ('an124','an225') else .39)
        if group=='heavy':
            y,z=cy-.122,cz-.045
        elif group=='jet':
            y,z=cy+.14,cz+.087
        elif group=='regional':
            y,z=cy-.083,cz+(.322 if key=='an10' else -.038)
        else:
            y,z=cy-.086,cz-.046
        radius=.069 if group=='heavy' else .052
        a.pad('bay',(x,y/2,z),(.183,y,.205),.021,1)
        a.pad('charcoal',(x,y-.013,z),(.186,.026,.208),.019,1)
        kind='grip' if key=='l410ng' else 'crank' if group=='jet' else 'rim'
        handwheel(o,a,x,y,z,kind,radius,-1.24 if key=='an225' else 1.18)
    o.save(a,'Steering pedestal')


# Offsets from the original console datum: inboard, up, aft in mm, grip
# scale. Values fit the swept envelope of each installation in the exhibit.
_MOUNTS={
    'a332 a333 a338 a339 a342 a343 a345 a346 dhc6-400':(0,7,0,1),
    'a359 a35k a380 c919':(0,20,0,1),
    'cs100 cs300':(35,4,0,1),
    'an148 an158 an178':(0,4,0,.72),
    'atr42 atr422 atr423 atr4232 atr424 atr426 atr72':(-40,30,-50,.72),
    'b37m b38m b39m b3xm b736 b738 b739 b762 b763 b764 md11':(19,0,0,1),
    'b737 dc10 dc1010 dc1040':(19,0,-15,1),
    'b744 b748':(52,35,0,1),
    'b752 b753':(17,0,0,1),
    'b763f b77f dreamlifter':(43,0,0,1),
    'b772 b773 b772er b77l b77w':(43,-20,15,1),
    'b779':(56,0,0,1),
    'b788 b789 b78x':(65,20,0,1),
    'b741 b742 b743 b74s b701 b701b b702 b703 b707 b703c b704 b721 b721c b721qc b727 b722a b722f':(-40,10,-95,.72),
    'b717':(95,4,0,.72),
    'bae146 b461 b463 rj70 rj85 rj100':(17,35,-30,.72),
    'belugaxl':(0,4,0,1),
    'c5a c5b c5c c5m':(80,25,15,.72),
    'c909 c909f e170 e175 e190 e195 e190e2 e195e2':(80,4,15,1),
    'c750 c750p citationlong cl3500 cl650 f2000lxs f900lx global5500 global6500':(20,44,0,1),
    'concorde dc91 dc92 dc9 dc94 dc95':(20,25,15,1),
    'crj100 crj200 crj700 crj900 crj1000':(80,4,15,.72),
    'g400 g500':(10,7,0,1),
    'g600 g700 g800':(10,4,0,1),
    'global7500 global8000':(50,4,0,1),
    'md81 md80 md83 md87 md88 md90':(35,25,0,1),
    'dh8a dh8b dh8c q400':(-20,15,-15,1)
}
_STATIONS={k:v for keys,v in _MOUNTS.items() for k in keys.split()}


def mount(o,grip,name,pv,axis):
    import numpy as np
    from executive_interiors import Parts
    dx,dy,dz,scale=_STATIONS.get(o.id,(0,4,0,1))
    base=np.array(pv)
    direction=np.array(axis)
    pivot=base+np.array([-np.sign(base[0])*dx,dy,dz])*.001
    low=1
    for vs,fs in grip.groups.values():
        local=(np.asarray(vs)-base)*scale
        low=min(low,(local@direction).min())
        vs[:]=(local+pivot).tolist()
    # A fixed pedestal supports the bearing, with a clearance seam under
    # the rotating part. Never rotate the instrument shelf with the grip.
    mount=Parts()
    top=pivot+direction*(low-.001)
    foot=top-direction*.032
    mount.rod('charcoal',foot,top,.020)
    lead=base-direction*.034
    if np.linalg.norm(foot-lead)>.001:
        mount.rod('charcoal',lead,foot,.022)
    mount.rod('alloy',top-direction*.004,top,.0205)
    o.save(mount,name+' bearing')
    return tuple(pivot)


def closeup(key,joint):
    # Avoid looking through seats, tablet stands and sidesticks. Camera
    # vectors are relative to the bearing, not the cabin world origin.
    x,y,z=joint['pv']
    wall=abs(joint['ax'][0])>.5
    dx,dy,dz=(.39,.12,.14) if wall else (.14,.35,.14)
    if key in ('b736','b37m','b3xm','b762','b763','b764','dc10','dc1010','dc1040'):
        dx,dy,dz=.28,.19,0
    elif key in ('b773','b77w'):
        dx,dy,dz=.16,.26,-.1
    elif key=='md11':
        dx,dy,dz=.34,.31,.22
    elif key.startswith('atr'):
        dx,dy,dz=.06,.32,-.06
    elif key in ('q400','dh8a','dh8b','dh8c'):
        dx,dy,dz=-.045,.15,-.105
    elif key=='citationlat':
        dx,dy,dz=.105,.281,.073
    elif key=='an71':
        dx,dy,dz=.012,.28,.018
    return dict(eye=[dx if x<0 else -dx,dy,dz],
                target=[0,0 if wall else .047,0],fov=51)
