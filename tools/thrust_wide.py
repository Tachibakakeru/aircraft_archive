"""Widebody thrust quadrants. Dimensions in metres, rig pivots in rest space.

The parent moves only the forward levers. Reverse levers rotate about their
own crosspins at IDLE. End buttons on the grip are A/T disconnects.
See models/blender/thrust-wide.md for effectivity and approximations.
"""
from math import cos, sin, radians, tau
from executive_interiors import Parts
from thrust_geometry import add


def _attached(m, kit, name):
    """Fit a fixed part of the moving handle without another input axis."""
    start = len(m['meshes'])
    add(m, kit, name)
    for mesh in m['meshes'][start:]:
        mesh['joint'] = 'Throttle'


def _barrel(b, mat, x, y, z, width, radius, waist):
    b.loft(mat, [[(x+width*u, y+radius*r*cos(j*tau/16), z+radius*r*sin(j*tau/16))
                  for j in range(16)]
                 for u,r in ((-.5,.83),(-.46,1),(-.35,1),(-.19,waist),
                             (.19,waist),(.35,1),(.46,1),(.5,.83))])


def _lift(m, idx, x, y, z, dy, dz, angle, width, rad, mat, stem,
          lateral=0., offset=0., axle=.014, waist=.81):
    """Forged web tapering to a waisted roller, with a pivot boss on both faces."""
    p = Parts()
    u = x+lateral
    p.pin(stem,u-axle*.5,y,z,.013,axle,0)
    p.pin('chrome',u-axle*.55,y,z,.006,axle*1.1,0)
    length = (dy*dy+dz*dz)**.5
    p.loft(stem,[[(u+offset*f+i*w, y+f*dy+j*h*dz/length, z+f*dz-j*h*dy/length)
                  for i,j in ((-1,1),(-1,-1),(1,-1),(1,1))]
                 for f,w,h in ((0,axle*.43,.012),(.36,axle*.41,.010),
                               (.84,axle*.33,.006),(1,axle*.4,.009))])
    _barrel(p,mat,x+offset,y+dy,z+dz,width,rad,waist)
    add(m,p,'Reverse lever '+str(idx),'reverse',(u,y,z),radians(angle),parent='Throttle')


# Raised station legends. Each lit cell is a short inlay, no label textures.
_GLYPHS = dict(I='72227', D='65556', L='44447', E='74747', C='74447',
               T='72222', O='75557', G='74557', A='25755', F='74744',
               X='55255', M='57755')


def _legend(p,x,y,z,a,s):
    step=.00118
    for j,c in enumerate(s):
        pattern=_GLYPHS[c]
        for row,bits in enumerate(pattern):
            for col in range(3):
                if int(bits)&(4 >> col):
                    h=(j*4+col-(len(s)*2-1))*step
                    d=(row-(len(pattern)-1)/2)*step
                    p.box('ivory',(x+h,y-sin(a)*d,z+cos(a)*d),
                          (.00119,.001,.0012))


def _scales(p, n, spacing, y, z, idle, travel, gates):
    # The radial index follows the handle. Recessed notches and a bright
    # witness line are on the fixed outboard rails, not on the trim wheels.
    r=.067
    for side in (-1,1):
        edge=side*spacing*n/2
        x=edge+side*.010
        def point(w,h,t):
            return (x+w,y+cos(t)*h,z+sin(t)*h)
        def strip(t,u,h):
            steps=1+int(abs(u-t)*50)
            p.loft('charcoal',[[point(w,q,t+(u-t)*j/steps) for w,q in
                     ((-.010,.009),(.010,.009),(.010,h),(-.010,h))]
                     for j in range(steps+1)])
        prev=idle+.165
        for (fraction,label),word in zip(gates,('IDLE','CL','FLX' if side<0 else 'MCT','TOGA')):
            a=idle+fraction*travel
            strip(prev,a+.047,r)
            strip(a+.047,a-.047,r-.0035)
            p.rod('ivory',point(-.009,r-.0035,a),point(.009,r-.0035,a),.00125,8)
            t=a+.106
            _legend(p,x,y+(r+.0005)*cos(t),z+(r+.0005)*sin(t),t,word)
            prev=a-.047
        strip(prev,prev-.087,r)
        for t in (idle+.13,idle+travel-.10):
            p.pin('alloy',x-.005,y+.047*cos(t),z+.047*sin(t),.003,.010,0)


def _airbus(k,m,parent):
    n=m['engines']
    old=k in ('a332','a333','a338','a339','a342','a343','a345','a346')
    _,y,z=parent['pv']
    step=.044 if n==4 else .067 if old else .061
    idle=.42 if old else .43
    parent['angle']=-radians(55)
    gates=[[0,'IDLE'],[round(30/55,5),'CL'],[round(44.2/55,5),'FLX/MCT'],[1,'TOGA']]
    m['thrust']=dict(mode='detent',gates=gates,reverse='lift')
    if k=='a343':
        m['thrust']['seconds']=1.0  # A340-313 AFM stopping-distance assumption
    p,carrier=Parts(),Parts()
    _scales(p,n,step,y,z,idle,parent['angle'],gates)
    for i in range(n):
        x=(i-(n-1)*.5)*step
        if i in (0,n-1):
            u=(1 if x>0 else -1)
            a,b=cos(idle),sin(idle)
            carrier.loft('ivory',[[(x+u*dx,y+a*r-b*v,z+b*r+a*v) for r,v in
                                    ((.067,-.001),(.085,-.006),(.085,.006),(.067,.001))]
                                   for dx in (step*.16,step*.5-.007)])
        if k=='a380' and i in (0,3):
            continue
        # A330-family side elevation at idle, not the single sliding
        # reverse latch / aft quadrant of the single-aisle family.
        h,d,reach=(.124,.021,.094) if old else (.102,.005,.068)
        hy,zz=y+h,z+d
        carrier.pin('charcoal',x-step*.325,hy,zz,.016,step*.65,0)
        carrier.rod('charcoal',(x,hy,zz),(x,hy+.012,zz+.028),.014)
        _lift(m,i+1,x,hy,zz,0.,-reach,96,step-.015,.013 if old else .0115,
              'rubber','bezel',axle=.016,waist=.91)
    add(m,p,'Pedestal detent cheeks')
    _attached(m,carrier,'Power crossheads')


def _rails(p, xs, y, z, height, depth, half):
    # Non-detented power levers. Narrow slot lips and abutments at the
    # ends of the quadrant only. No CL or automatic takeoff gate here.
    for x in xs:
        for side in (-1,1):
            u=x+side*half
            p.loft('alloy',[[(u+w,y+(height+dr)*cos(t),z+(depth+dr)*sin(t))
                              for w,dr in ((-.0015,-.002),(.0015,-.002),(.0015,.002),(-.0015,.002))]
                             for t in [j*.065 for j in range(-10,10)]])
        for t in (-.611,.671 if depth<.15 else .558):
            p.pad('rubber',(x,y+height*cos(t),z+depth*sin(t)),(2*half,.008,.011),.002,1)


def _paddle(m,b,i,x,y,z,w):
    # Front finger pad and transverse pivot, ribbing on the active face.
    b.pad('charcoal',(x,y-.008,z+.022),(w+.004,.029,.018),.004,0)
    for side in (-1,1):
        b.box('charcoal',(x+side*(w/2+.002),y+.007,z+.010),(.003,.011,.018))
    b.pin('alloy',x-w*.55,y+.010,z+.006,.004,w*1.1,0)
    p=Parts()
    p.pad('bezel',(x,y,z),(w,.023,.011),.003,0)
    for u in (-.006,0,.006):
        p.box('grey',(x,y+u,z-.0055),(w-.005,.0018,.002))
    add(m,p,'TOGA paddle '+str(i),'toga',(x,y+.010,z+.006),radians(-14),
        parent='Throttle')


def _thumb(m,b,i,x,y,z):
    # Thumb switch on the aft, outboard underside (767).
    b.pad('charcoal',(x,y,z-.019),(.023,.026,.016),.005,2)
    for side in (-1,1):
        b.box('charcoal',(x+side*.0107,y,z-.008),(.002,.019,.013))
    p=Parts()
    p.pad('bezel',(x,y,z),(.018,.021,.011),.004)
    for d in (-.005,0,.005):
        p.box('alloy',(x,y+d,z+.0055),(.014,.0017,.0015))
    add(m,p,'Thumb GA '+str(i),'toga',(x,y,z),slide=(0,0,-.004),parent='Throttle')


def _boeing(k,m,y,z):
    n=m['engines']
    jumbo=n==4
    dream=k.startswith('b78')
    early=k in ('b762','b763')
    stretch=k=='b764'
    pitch=.050 if jumbo else .061 if dream else .078 if k.startswith('b76') else .074
    xs=[pitch*(i-(n-1)/2) for i in range(n)]
    b,p=Parts(),Parts()
    if dream:
        # An arched shroud sits above the original linear pedestal opening.
        for x in xs:
            for d in (-1,1):
                u=x+d*.0265
                p.loft('bay',[[(u+w,y+h*cos(a),z+.108*sin(a)) for w,h in
                                ((-.003,.009),(.003,.009),(.003,.036),(-.003,.036))]
                               for a in [j*.075 for j in range(-12,13)]])
        _rails(p,xs,y,z,.036,.108,.024)
    elif early or stretch:
        _rails(p,xs,y,z,.103,.213,.0158)
    else:
        _rails(p,xs,y,z,.095,.221,.0138)
    for i,x in enumerate(xs,1):
        s=1 if x>0 else -1
        if dream:
            h,d,dy,dz=.095,-.012,.083,-.063
            width,rad,lat=.053,.014,-s*.013
            _paddle(m,b,i,x+s*.014,y+.137,z+.008,.021)
        elif early or stretch:
            h,d,dy,dz=.149,.004,.080,-.085
            width,rad,lat=(.070,.016,-s*.014) if stretch else (.049,.014,0)
            _thumb(m,b,i,x+s*.025,y+.165,z+.069)
            b.pad('alloy',(x,y+.162,z+.040),(.062,.026,.036),.009,0)
            if stretch:
                b.pad('charcoal',(x,y+.183,z+.043),(.054,.041,.043),.012,0)
                _paddle(m,b,i,x+s*.016,y+.198,z+.006,.024)
        else:
            h,d,dy,dz=.155,-.011,.090,-.087
            width,rad=pitch-.004,.017
            lat=(s*.011 if jumbo else -s*.014)
            if not jumbo or i in (2,3):
                _paddle(m,b,i,x+(-s*.010 if jumbo else s*.015),y+(.216 if jumbo else .207),z+.014,
                        .018 if jumbo else .028)
        # Hub on the forward casting. The switch sits to one side of the web.
        u=x+lat
        b.rod('charcoal',(u,y+h,z+d),(x,y+h-.004,z+d+.043),.012)
        b.pin('alloy',u-.009,y+h,z+d,.010,.018,0)
        _lift(m,i,x,y+h,z+d,dy,dz,42 if not early else 46,width,rad,
              'ivory' if dream else 'bone','alloy' if early else 'charcoal',
              lateral=lat,offset=-s*.010 if early else 0.,axle=.011)
    return p,b


def _douglas(k,m,y,z):
    dc=k.startswith('dc10')
    xs=(-.064,0.,.064)
    b,p=Parts(),Parts()
    _rails(p,xs,y,z,.103,.213,.016)
    for i,x in enumerate(xs,1):
        # Centre of the No.2 lever carries a single forward-facing pushbutton.
        if x:
            s=1 if x>0 else -1
            b.pin('charcoal',x+s*.031,y+.202,z+.028,.010,s*.006,0)
        u=.020 if not x else 0.
        b.rod('alloy',(x,y+.153,z+.019),(x+u,y+.166,z-.021),.010)
        _lift(m,i,x,y+.166,z-.021,.065,-.062,41,.056,.0135,
              'charcoal','alloy' if dc else 'grey',lateral=u,axle=.012,waist=.73)
    b.pin('alloy',0,y+.196,z-.018,.015,.029,2)
    button=Parts()
    button.pin('bezel',0,y+.196,z-.027,.011,.011,2)
    button.pin('grey',0,y+.196,z-.028,.008,.002,2)
    add(m,button,'Centre TOGA' if dc else 'Centre GA','toga',(0,y+.196,z-.027),
        slide=(0,0,.005),parent='Throttle')
    return p,b


def fit(k,m):
    """Apply once to a freshly built widebody interior."""
    parent=next(j for j in m['rig'] if j['id']=='Throttle' and j['channel']=='power')
    if k.startswith('a'):
        _airbus(k,m,parent)
    else:
        _,y,z=parent['pv']
        parts=_boeing if k.startswith('b') else _douglas
        p,b=parts(k,m,y,z)
        add(m,p,'Pedestal thrust tracks')
        _attached(m,b,'Power fittings')
        mode='ga' if k in ('b762','b763','md11','dc10','dc1010','dc1040') else 'button'
        m['thrust']=dict(mode=mode,gates=[[0,'IDLE'],[1,'MAX']],reverse='lift')
    # Read the index from the pilot side. Keep the opposing inspection
    # view for finger paddles partly obscured by the forward handles.
    _,y,z=parent['pv']
    early=k in ('b762','b763')
    offset=.242 if early else -.161 if k in ('md11','dc10','dc1010','dc1040') else -.135
    high=.555 if m['engines']==4 or k.startswith('b77') else .448
    m['views'].append(dict(eye=[0,y+high,z+(offset if early else .082)],
                           target=[0,y+.155,z-.015],fov=66))
    m['extraLabels'].append(['推力桿與反推','Thrust and reverse','推力と逆噴射'])
    if k=='b764':
        m['views'].append(dict(eye=[0,y+.415,z+.257],target=[0,y+.189,z+.028],fov=58))
        m['extraLabels'].append(['拇指開關','Thumb switches','親指スイッチ'])
    if not early:
        m['views'].append(dict(eye=[0,y+high,z+offset],target=[0,y+.155,z-.015],fov=66))
        m['extraLabels'].append(['反推柄前視','Reverse grips from front','逆推力レバー正面'])
