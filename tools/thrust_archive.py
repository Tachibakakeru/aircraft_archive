"""Power controls for the archive interiors, in metres at the idle pose.

Station dimensions come from the grip centres in arc_*.py. A station is local
to its existing power pivot except for the duplicated C-5 left and right banks.
See models/blender/thrust-archive.md for variants, sources and approximations.
"""
from base64 import b64decode, b64encode
from math import atan2, cos, sin, radians
from typing import NamedTuple

import numpy as np

from executive_interiors import Parts, PALETTE
from thrust_geometry import add

PALETTE.update(qaGun=(.065,.075,.087), qaAl=(.52,.55,.59), qaWhite=(.91,.88,.79),
               qaBakelite=(.042,.035,.028), qaYellow=(.98,.617,.068),
               qaStop=(.78,.098,.045), qaBlue=(.18,.27,.33))
DARK, METAL, PALE, GRIP, AMBER, RED = ('qaGun','qaAl','qaWhite','qaBakelite','qaYellow','qaStop')
GALAXY = ('c5a','c5b','c5c','c5m')
D36 = ('an71','an72','an74')
D436 = ('an148','an158','an178')
EARLY = ('b707','b727','dc9','md80','concorde')
BOEING = ('dreamlifter','b763f','b77f')
FREIGHT = BOEING + ('beluga','belugaxl','atr72f')
AI = ('an8','an10','an12','an24','an26','an30','an32')


def profile(k):
    # Forward travel only. The first position is the idle boundary. Negative
    # pitch and reverse thrust use a separate stroke behind that boundary.
    mode, reverse, duration = 'manual','lift',2.1
    gates = [(0,'IDLE'),(1,'TO')]
    rated = 1.
    if k in ('an2','an14'):
        reverse = 'none'
    elif k in AI or k == 'an22':
        reverse = 'none'
        gates = [(0,'MG'),(.24,'PMG'),(.69,'NOM'),(1,'TO')]
        if k == 'an22':
            gates = [(0,'MG'),(.29,'PMG'),(1,'TO')]
    elif k in ('an28','an38','an140','an132','an70','atr72f'):
        reverse, duration = 'beta',1.45
        gates = [(0,'FI'),(1,'TO')]
        if k == 'an28':
            gates.insert(1,(.74,'NOM'))
        elif k == 'atr72f':
            mode, rated = 'ga',.78
            gates = [(0,'FI'),(.78,'TO'),(1,'MAX PWR')]
    elif k == 'belugaxl':
        mode, reverse = 'detent','latch'
        gates = [(0,'IDLE'),(.556,'CL'),(.778,'FLX/MCT'),(1,'TOGA')]
    elif k in ('md80','beluga','dreamlifter','b77f'):
        mode, rated = 'button',.94
    elif k in ('dc9','b727','b763f') or k in D436:
        mode = 'ga'
    elif k in GALAXY:
        duration = 2.8 if k == 'c5m' else 3.1
    elif k in D36:
        gates = [(0,'MG'),(.765,'NOM'),(1,'TO')]
        duration = 2.35
    elif k in ('an124','an225'):
        duration = 2.75
    elif k == 'concorde':
        mode, duration = 'detent',1.8
        # AFCS go-around is triggered by advancing the throttles. The
        # forward stops are not labelled Airbus-style TOGA detents.
        gates = [(0,'IDLE'),(1,'MAX FWD')]
    elif k == 'c929':
        # No verified detent names for the CR929 exhibition deck.
        gates = [(0,'IDLE'),(1,'MAX')]
    opt = dict(mode=mode,reverse=reverse,gates=[list(g) for g in gates],
               rated=rated,seconds=duration)
    if reverse in ('beta','latch'):
        opt['aft'] = {'atr72f':.47,'an28':.34,'an38':.34,'an140':.32,
                      'an70':.31,'an132':.36,'belugaxl':20/45}[k]
    return opt


class Handle(NamedTuple):
    x: float
    y: float
    z: float
    width: float
    spacing: float
    number: int


def handles(k,j,m,bank):
    cx,y,z = j['pv']
    if k in FREIGHT:
        h,w = {'beluga':(.145,.041),'belugaxl':(.149,.044),
               'dreamlifter':(.177,.039),'b763f':(.162,.054),
               'b77f':(.167,.059),'atr72f':(.133,.043)}[k]
        yield Handle(cx,y+h-.014,z+h*.41,w,w+.007,bank+1)
        return
    if k in GALAXY:
        cx = (-1 if bank==0 else 1)*.297
        spacing,dy,dz,w,n = .046,.254,.094,.042,4
    elif k in EARLY:
        spacing,dy,dz,w = {'b707':(.042,.17,0,.038),'b727':(.05,.151,0,.043),
                            'dc9':(.048,.143,-.012,.044),'md80':(.048,.15,-.012,.044),
                            'concorde':(.041,.146,.015,.038)}[k]
        n = m['engines']
    elif k in ('an8','an12','an22','an70','an124','an225'):
        spacing,r,t,w = {'an8':(.064,.166,31,.049),'an12':(.051,.152,30,.038),
                         'an22':(.049,.173,29,.037),'an70':(.057,.132,26,.048),
                         'an124':(.058,.190,34,.047),'an225':(.05,.217,32,.0405)}[k]
        for i in range(m['engines']):
            length = r-.036 if k=='an225' and i in (0,5) else r
            yield Handle(cx+(i-(m['engines']-1)*.5)*spacing,y+length*cos(radians(t)),
                         z+length*sin(radians(t)),w,spacing,i+1)
        return
    elif k == 'an2':
        yield Handle(-.094,y+.155,z+.056,.106,.111,1)
        return
    elif k == 'an10':
        spacing,dy,dz,w,n = .054,.167,.059,.046,4
    else:
        n = 2
        if k=='an14':
            cx = -.043
        if k in D36:
            spacing,dy,dz,w = .056,.113,-.026,.046
        elif k in D436:
            spacing,dy,dz,w = .066,.164 if k=='an158' else .154,0,.062
        elif k in ('an26','an30','an32'):
            spacing,dy,dz,w = .078,.129,-.029,.048
        else:
            spacing,dy,dz,w = {
                'an14':(.048,.089,.019,.036),'an24':(.072,.138,.034,.054),
                'an28':(.072,.138,.034,.05),'an38':(.072,.135,.034,.056),
                'an140':(.062,.12,.034,.047),'an132':(.056,.101,0,.045),
                'c929':(.094,.207,0,.08)}[k]
    for i in range(n):
        yield Handle(cx+(i-(n-1)*.5)*spacing,y+dy,z+dz,w,spacing,i+1)


def detach(m,k,parent,h):
    """Remove only the original fused flags, preserving grip and fasteners.

    The generator batches multiple closed primitives into one mesh per finish.
    Identify the separate shells by their shared vertex indices, so this also
    works where a stem and its old reverse paddle have the very same material.
    """
    def old(mat,x,y,z,span):
        if k=='b707':
            return mat in ('chrome','bezel')
        if k=='b727':
            return mat=='acNut' or (mat=='alloy' and span[1]<.09)
        if k in ('md80','dc9'):
            return mat in ('acCoal','bezel','acMilk')
        if k=='beluga':
            return mat in ('chrome','charcoal')
        if k=='belugaxl':
            return mat in ('charcoal','alloy')
        if k in BOEING:
            return ((mat=='frPecan' and span[1]<.085) or
                    (mat=='frSalt' and z<h.z-.04))
        if k in ('c5c','c5m'):
            return (mat=='dark' and z<h.z-.032) or (mat=='alloy' and y<h.y-.004)
        if k=='an140':
            return mat=='chrome' or (mat=='arGold' and y>h.y+.037)
        if k=='an28':
            return mat=='arFog'
        if k in D436:
            return mat in ('bay','uaSteel') or (mat=='alloy' and z<h.z-.021)
        return False
    for mesh in list(m['meshes']):
        if mesh.get('joint')!=parent:
            continue
        mat = mesh['name'].rsplit(' ',1)[1]
        q = np.frombuffer(b64decode(mesh['q']),'<u2').reshape(-1,3)
        points = q*mesh['qs']+mesh['qo']
        faces = np.frombuffer(b64decode(mesh['i']),'<u2').reshape(-1,3)
        label = np.arange(len(points))
        while True:
            prev = label.copy()
            low = label[faces].min(1)
            np.minimum.at(label,faces,low[:,None])
            label = label[label]
            if np.array_equal(prev,label):
                break
        keep = np.ones(len(points),bool)
        for tag in np.unique(label):
            shell = label==tag
            v = points[shell]
            if old(mat,*((v.min(0)+v.max(0))*.5),np.ptp(v,axis=0)):
                keep[shell] = False
        if not keep.any():
            m['meshes'].remove(mesh)
        elif not keep.all():
            remap = np.cumsum(keep)-1
            mesh['q'] = b64encode(q[keep].tobytes()).decode()
            mesh['i'] = b64encode(remap[faces[keep[faces[:,0]]]].astype('<u2').tobytes()).decode()


def sector(a,x,y,z,r,width,depth,start,end,mat,n):
    a.loft(mat,[[(x+dx,y+rad*cos(t),z+rad*sin(t)) for dx,rad in
                  ((-width/2,r-depth),(width/2,r-depth),(width/2,r),(-width/2,r))]
                 for t in np.linspace(start,end,n)])


def guide(a,k,j,h,side,opt):
    # A pair of cheek plates defines an open slot. The stops follow the
    # actual rotation arc, including the rearward lean on the idle setting.
    _,y,z = j['pv']
    x = h.x+side*h.spacing*.5
    start = atan2(h.z-z,h.y-y)
    travel = j['angle']
    r = (.168 if k in GALAXY else .074 if k=='c929' else
         .035 if k in ('an14','an70','an132') else .053)
    width = min(.013,h.spacing*.225)
    if k=='an132' and h.number==2 and side>0:
        # Starboard cheek borders the separate moving condition levers.
        x,width = h.x+.022,.007
    end = start+travel
    # Continue each rib down to its own console top. The drawings vary
    # considerably in how far above the pedestal the virtual pivot sits.
    deck = (.145 if k in GALAXY else .003 if k in EARLY else
            -.014 if k in FREIGHT else -.037 if k in D436 or k in
            ('c929','an8','an12','an22','an70','an124','an225') else -.021)
    # Individual end feet. The C-5 already has a full drum.
    if k not in GALAXY:
        for t in (end,start):
            top = r*cos(t)-.003
            base = min(top-.007,deck)
            a.box(DARK,(x,y+(base+top)/2,z+r*sin(t)),(width*.92,top-base,.012))
    sector(a,x,y,z,r,width,.009,start+.09,end-.09,DARK,18)
    sector(a,x,y,z,r+.001,width*.71,.002,start+.08,end-.08,METAL,16)
    beta = opt['reverse']=='beta'
    if 'aft' in opt:
        aft = start-travel*opt['aft']
        sector(a,x,y,z,r,width,.009,aft+.04,start+.06,DARK,10)
        sector(a,x,y,z,r+.002,width*.85,.004,aft,start+.06,AMBER,8)
        markers = [aft]
        if beta:
            markers.append((start+aft)/2)  # Ground idle below the flight gate
        for t in markers:
            sector(a,x,y,z,r+.006,width,.005,t+.025,t-.025,PALE,2)
    for n,(u,_) in enumerate(opt['gates']):
        t = start+u*travel
        endpoint = n in (0,len(opt['gates'])-1)
        colour = (AMBER if n and opt['mode']=='detent' else
                  RED if beta and not n else PALE)
        dt = .0016/r
        if endpoint:
            sector(a,x,y,z,r+.006,width*1.12,.006,t+dt,t-dt,colour,2)
        else:
            # Opposing shoulders to either side of the index line.
            for s in (-1,1):
                c = t+s*dt*1.86
                sector(a,x,y,z,r+.005,width,.005,c+dt*.77,c-dt*.77,GRIP,2)
            sector(a,x,y,z,r+.002,width,.002,t+dt*.7,t-dt*.7,colour,2)


def lift(m,k,j,h,bank):
    # Pivot, forward reach and cross-grip height measured from the centre
    # of the main handle. Rotate toward the palm; the primary lever stays
    # against the idle stop while the reverse grip moves through its arc.
    x,y,z,w,_,i = h
    kit = Parts()
    if k in GALAXY:
        hinge,reach,rise,angle = .044,.089,-.007,.76
    elif k in BOEING:
        hinge,reach,rise,angle = .034,.082,.018,.63
    elif k in D436:
        hinge,reach,rise,angle = .053,.089,.004,.57
    elif k in D36:
        hinge,reach,rise,angle = .037,.074,.022,.53
        if k=='an74':
            # The 200's projecting CRT hood limits the forward depth.
            reach,rise,angle = .061,.015,.32
    elif k in ('an124','an225'):
        hinge,reach,rise,angle = .042,.086,.015,.58
    else:
        hinge,reach,rise,angle = {
            'b707':(.034,.072,.032,.49),'b727':(.036,.079,.031,.48),
            'dc9':(.037,.081,.037,.46),'md80':(.037,.081,.037,.46),
            'concorde':(.036,.074,.029,.47),'belugaxl':(.034,.075,.021,.56),
            'beluga':(.04,.085,.021,.55),'c929':(.045,.093,.027,.57)}[k]
    # Reserve one side of a shared grip for the separate go switch.
    switch = has_switch(k,i)
    sign = -1 if i==1 or (k=='dreamlifter' and i==2) else 1
    width = w*(.57 if switch else .84)
    u = x-sign*w*.145 if switch else x
    # Hinge boss overlaps the metal lever, never the neighbouring engine.
    dz = -.045 if k in ('an178','beluga','c929','b727') else -.038
    pv = (u,y-hinge,z+dz)
    # The fork stays on the thrust arm while the axle turns inside it.
    # Place it forward of the palm roll to keep the entire lifted arc clear.
    mount = Parts()
    mount.rod(DARK,(x,y-hinge,z),pv,.007)
    mount.pin(DARK,u-width*.49,pv[1],pv[2],.007,width*.98,0)
    add(m,mount,f'Lever bracket {bank+1}-{i}')
    m['meshes'][-1]['joint'] = j['id']
    kit.pin(METAL,u-width*.44,pv[1],pv[2],.009,width*.88,0)
    tip = (u,y+rise,z-reach)
    if k in ('dc9','md80','b707','b727'):
        kit.rod(DARK if k in ('dc9','md80') else METAL,pv,tip,.0065)
        kit.pin(GRIP,u-width/2,tip[1],tip[2],.014,width,0)
        kit.pin(PALE if k in ('b727','md80') else METAL,u-width*.31,tip[1],tip[2],.0147,width*.62,0)
    elif k in ('concorde','beluga','belugaxl','c929'):
        mid = (u,y-hinge+.013,z+dz-.017)
        kit.line(METAL,.006,pv,mid,tip)
        kit.pad(GRIP if k!='concorde' else DARK,tip,(width,.021,.031),.006,0,.002)
        for d in (-1,0,1):
            kit.box(METAL,(u,tip[1]+.011,tip[2]+d*.006),(width*.77,.002,.0022))
    elif k in BOEING:
        # The two linked sides of the finger lift straddle a central rib.
        for s in (-1,1):
            dx = width*.228*s
            kit.line(GRIP,.0033,(u+dx,pv[1],pv[2]),(u+dx,y-.013,z-.056),
                     (u+dx,tip[1],tip[2]))
        kit.pin(PALE,u-width/2,tip[1],tip[2],.014,width,0)
        kit.pin(GRIP,u-width*.08,tip[1],tip[2],.0144,width*.16,0)
    elif k in GALAXY:
        kit.rod(DARK,pv,tip,.006)
        kit.pin(METAL,u-width/2,tip[1],tip[2],.012,width,0)
        kit.box(GRIP,(u,tip[1]+.011,tip[2]),(width*.8,.004,.012))
    elif k in D36:
        # Small, high REV flags ahead of the broad yellow pair on the An-74.
        kit.line(DARK,.006,pv,(u,y-.018,z-.057),tip)
        kit.pad(RED,tip,(width,.02,.024),.006,0,.002)
        kit.box(PALE,(u,tip[1]+.01,tip[2]),(width*.51,.002,.004))
    elif k in D436:
        kit.rod(METAL,pv,tip,.008)
        kit.pin(DARK,u-width/2,tip[1],tip[2],.013,width,0)
        kit.pin(METAL,u-width*.33,tip[1],tip[2],.0135,width*.66,0)
    else:
        kit.line(METAL,.005,pv,(u,y-.027,z-.058),tip)
        kit.pad(GRIP,tip,(width,.023,.029),.006,0,.002)
        for t in (-1,1):
            kit.box(AMBER,(u,tip[1]+.012,tip[2]+t*.006),(width*.79,.002,.003))
    add(m,kit,f'Reverse lift {bank+1}-{i}','reverse',pv,angle,parent=j['id'])


def beta(m,k,j,h,bank):
    # Ground-range latch, not a jet reverse lever. The lever travel on
    # the positive axis represents GI to TO. Raise the catch under the
    # handle before selecting reverse. No separate pitch/condition motion.
    x,y,z,w,_,i = h
    kit = Parts()
    if k=='an140':
        pv = (x,y-.01,z-.012)
        kit.rod(METAL,pv,(x,y+.04,z-.033),.006)
        kit.pin(AMBER,x-.018,y+.046,z-.033,.011,.036,0)
        kit.pin(DARK,x-.006,y+.046,z-.033,.0116,.012,0)
        add(m,kit,f'Lift to beta {i}','reverse',pv,.44,parent=j['id'])
        return
    depth = {'atr72f':.045,'an28':.046,'an38':.043,'an132':.042,'an70':.049}[k]
    pv = (x,y-depth-.008,z-.005)
    width = w*(.56 if k=='atr72f' else .83)
    u = x if k!='atr72f' else x+(.006 if i==1 else -.006)
    head = (u,y-depth,z-.041)
    kit.pin(METAL,u-.009,pv[1],pv[2],.009,.018,0)
    if k in ('an28','an38'):
        kit.rod(METAL,pv,head,.006)
        kit.pin(DARK,u-width/2,head[1],head[2],.009,width,0)
        kit.pin(PALE,u-.006,head[1],head[2],.0094,.012,0)
    else:
        kit.line(DARK,.005,pv,(u,y-depth-.01,z-.03),head)
        kit.pad(METAL if k=='atr72f' else GRIP,head,(width,.012,.025),.004,0,.002)
        kit.box(PALE,(u,head[1]+.006,head[2]),(width*.76,.002,.004))
    add(m,kit,f'Ground range {bank+1}-{i}','reverse',pv,.39,parent=j['id'])


def has_switch(k,i):
    if k=='dreamlifter':
        return i in (2,3)
    if k=='b727':
        return i!=2
    return k in ('md80','dc9','b763f','b77f','beluga','atr72f')


def command(m,k,j,h,bank):
    x,y,z,w,_,i = h
    sign = -1 if i==1 or (k=='dreamlifter' and i==2) else 1
    u = x+sign*w*.36
    kit = Parts()
    tag = ('GA' if m['thrust']['mode']=='ga' else 'TO GA')+f' contact {i}'
    if k=='beluga':
        # GO paddles on the aft side of the two moving A300-600 levers.
        p = (x,y-.025,z+.012)
        kit.rod(METAL,p,(x,y-.048,z+.044),.005)
        kit.pin(GRIP,x-w*.44,y-.048,z+.044,.012,w*.88,0)
        kit.box(PALE,(x,y-.045,z+.056),(.019,.004,.002))
        add(m,kit,tag,'toga',p,-.27,parent=j['id'])
        return
    if k in ('dc9','md80'):
        p = (u,y+.031,z+.012)
        kit.pad(GRIP,p,(w*.232,.012,.032),.004,0,.001)
        kit.box(PALE,(u,p[1]+.006,p[2]),(w*.168,.002,.01))
        slide = (0,-.005,0)
    elif k=='b763f':
        p = (x+sign*w*.478,y-.027,z-.006)
        kit.box(DARK,(u,p[1]+.006,p[2]),(.013,.012,.03))
        kit.pad(GRIP,p,(.016,.013,.034),.004,0,.002)
        kit.box(PALE,(p[0],p[1]-.006,p[2]),(.01,.002,.02))
        slide = (0,.005,0)
    elif k=='atr72f':
        p = (x+sign*(w*.5+.0048),y,z)
        sleeve = Parts()
        sleeve.pin(METAL,x+sign*(w*.5+.002),y,z,.005,sign*.0035,0)
        add(m,sleeve,f'GA plunger {i}')
        m['meshes'][-1]['joint'] = j['id']
        kit.pin(DARK,*p,.011,.004*sign,0)
        kit.pin(AMBER,p[0]+.0035*sign,p[1],p[2],.007,.002*sign,0)
        slide = (-.00145*sign,0,0)
    else:
        p = (u,y-.009,z-(.035 if k=='b727' else .027))
        kit.pad(GRIP,p,(w*.22,.027,.014),.004,0,.001)
        for t in (-1,0,1):
            kit.box(METAL,(u,p[1]+t*.006,p[2]-.007),(w*.168,.002,.0015))
        slide = (0,0,.0024)
    add(m,kit,tag,'toga',p,slide=slide,parent=j['id'])


def wheel_go(m,k):
    # 2 КРУГ is on each control wheel, not on the D-436 thrust levers.
    for j in list(m['rig']):
        if j['channel']!='ailerons':
            continue
        cx,y,z = j['pv']
        side = 1 if cx>0 else -1
        x = cx-side*(.14 if k=='an178' else .128)
        p = (x,y+.091,z+.032)
        sleeve = Parts()
        sleeve.pin(METAL,x,p[1],z+.027,.003,.006)
        add(m,sleeve,'GA shaft '+str(side))
        m['meshes'][-1]['joint'] = j['id']
        kit = Parts()
        kit.pin(DARK,*p,.009,.007)
        kit.pin(PALE,x,p[1],p[2]+.006,.006,.002)
        add(m,kit,'GA wheel '+str(side),'toga',p,slide=(0,0,-.0035),parent=j['id'])


def closeup(k,m,shafts):
    # Preserve existing numbered exhibits. Give the movable contacts a
    # larger target, including the underside switch on the 767 quadrant.
    j = shafts[0]
    stations = list(handles(k,j,m,0))
    if k in FREIGHT:
        stations = [next(handles(k,jj,m,i)) for i,jj in enumerate(shafts)]
    x = sum(s.x for s in stations)/len(stations)
    y = max(s.y for s in stations)
    z = j['pv'][2]
    span = .39 if k in ('an225','an124')+GALAXY else .32 if m['engines']>2 else .271
    eye = (x+.043,y+span,z+.063)
    target = (x,y-.045,z-.04)
    if k in ('b727','b77f','dreamlifter','atr72f','an132'):
        eye = (x-.043,y+span,z-.165)
    elif k=='b763f':
        eye = (x-.238,y+.111,z+.139)
        target = (x,y-.012,z+.029)
    elif k in ('an8','an10','an12'):
        eye = (x+.14,y+span,z+.127)
    m['views'].append(dict(eye=eye,target=target,fov=53))
    m['labels'].append(['推力桿與定位槽','Power lever gate','推力レバーとゲート'])
    if k=='an10':
        m['views'].append(dict(eye=(-eye[0],*eye[1:]),target=(-x,*target[1:]),fov=53))
        m['labels'].append(['右座四連油門','Starboard throttle bank','右席の四連スロットル'])


def fit(k,m):
    # Classic throttle spacing and stop geometry follow the engine count.
    if k in ('md81','md83','md87','md88','md90'):k='md80'
    if k in ('dc91','dc92','dc94','dc95'):k='dc9'
    if k in ('b741','b742','b743','b74s','b701','b701b','b702','b703','b703c','b704'):k='b707'
    if k in ('b721','b721c','b721qc','b722a','b722f'):k='b727'
    if k=='c939':
        return
    opt = m['thrust'] = profile(k)
    deck = Parts()
    shafts = [j for j in m['rig'] if j['channel']=='power' and j['angle']]
    for bank,j in enumerate(shafts):
        stations = list(handles(k,j,m,bank))
        detach(m,k,j['id'],stations[0])
        for h in stations:
            if h.number==1:
                guide(deck,k,j,h,-1,opt)
            guide(deck,k,j,h,1,opt)
            if opt['reverse'] in ('lift','latch'):
                lift(m,k,j,h,bank)
            elif opt['reverse']=='beta':
                beta(m,k,j,h,bank)
            if has_switch(k,h.number):
                command(m,k,j,h,bank)
    if k in D436:
        wheel_go(m,k)
    add(m,deck,'Pedestal power stops')
    closeup(k,m,shafts)
