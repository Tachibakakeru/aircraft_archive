"""Single-aisle thrust quadrants. See models/blender/thrust-narrow.md.

The sector, the forward levers and the two kinds of finger controls are
different rigid bodies. All control axes below are in the neutral deck frame.
"""
from math import sin, cos, radians, sqrt

from executive_interiors import Parts, arc
from deck_boeing import ring
from deck_classic import _slope, _numeral
from thrust_geometry import add


def _spec(k):
    if k.startswith('a3'):
        return dict(mode='detent', gates=[[0,'IDLE'],[25/45,'CL'],[35/45,'FLX/MCT'],[1,'TOGA']],
                    reverse='latch', aft=20/45)
    if k.startswith('cs'):
        return dict(mode='button', gates=[[0,'IDLE'],[1,'MAX']], reverse='latch', aft=.41)
    if k.startswith('e'):
        travel=(82 if k.endswith('e2') else 85)-22
        return dict(mode='button', gates=[[0,'IDLE'],[53/travel,'TO/GA'],[1,'MAX']],
                    rated=53/travel, reverse='latch', aft=21.5/travel)
    if k.startswith('crj'):
        return dict(mode='ga', gates=[[0,'IDLE'],[.61,'CLB'],[.83,'TOGA'],[1,'MAX']],
                    reverse='lift')
    if k=='c909':
        return dict(mode='detent', gates=[[0,'IDLE'],[1,'TO/GA']], reverse='latch', aft=.38)
    if k=='c919':
        return dict(mode='button', gates=[[0,'IDLE'],[1,'MAX']], reverse='lift', seconds=2.6)
    if k.startswith('atr'):
        return dict(mode='ga', gates=[[0,'FI'],[.78,'TO'],[1,'MAX PWR']],
                    reverse='beta', aft=.47)
    if k in ('sf34','sb20','f50'):
        # Virtual stroke; stops do not encode an engine power schedule.
        return dict(mode='ga', gates=[[0,'FLT IDLE'],[1,'MAX']], reverse='beta',
                    aft={'sf34':.43,'sb20':.49,'f50':.46}[k])
    if k in ('dh8a','dh8b','dh8c','q400'):
        return dict(mode='ga', gates=[[0,'FLIGHT IDLE'],[.92,'RATING'],[1,'MAX']],
                    reverse='beta', aft=.47)
    if k in ('bae146','b461','b463','rj70','rj85','rj100'):
        return dict(mode='ga', gates=[[0,'IDLE'],[1,'MAX']], reverse='none')
    if k in ('b717','b752','b753'):
        return dict(mode='ga', gates=[[0,'IDLE'],[1,'MAX']], reverse='lift')
    if k.startswith('b7') or k.startswith('b3'):
        return dict(mode='button', gates=[[0,'IDLE'],[1,'MAX']], reverse='lift')
    raise KeyError(k)


def _track(a, x, y, z, width, height, angles):
    """Rim machined into each cheek next to the slot, with V notches.
    Angles describe the actual projection of the centreline of the lever.
    """
    def sector(mat, t0, t1, h0, h1, w, dx=0, low=-.003):
        steps=max(1,round((t1-t0)/.048))
        rows=[]
        for i in range(steps+1):
            t=t0+(t1-t0)*i/steps
            h=height(t)
            rows.append([(x+dx+u,y+(h+r)*cos(t),z+(h+r)*sin(t))
                         for u,r in ((-w/2,low),(w/2,low),(w/2,h0+(h1-h0)*i/steps),
                                     (-w/2,h0+(h1-h0)*i/steps))])
        a.loft(mat,rows)

    stops=sorted(angles)
    half=min(.006/height(0), min(b-a for a,b in zip(stops,stops[1:]))*.24)
    sector('rubber',stops[0]-half*1.6,stops[-1]+half*1.6,.002,.002,width)
    prev=stops[0]-half*1.4
    for t in stops:
        sector('charcoal',prev,t-half,.008,.008,width*.65,low=.001)
        for side in (-1,1):
            t0,t1=sorted([t+side*half,t+side*half*.29])
            heights=(.008,.003) if side<0 else (.003,.008)
            sector('alloy',t0,t1,*heights,width*.65,low=.001)
        sector('ivory',t-half*.24,t+half*.24,.003,.003,width,.0,.0015)
        prev=t+half
    sector('charcoal',prev,prev+half*.4,.008,.008,width*.65,low=.001)
    for t in stops[1:-1]:
        # Twin index bars on the inner side of the raised intermediate stops.
        for sign in (-1,1):
            u=t+sign*half*.72
            sector('ivory',u-half*.17,u+half*.17,.0027,.0027,width*.18,
                   (.4 if x<0 else -.4)*width,.001)


def _button(body, key, centre, axis=2, sign=-1, colour='rubber', radius=.010):
    """Recessed switch with a bored ferrule; centre is on the mounting face.
    A 3 mm stroke leaves the cap proud and the moving neck inside the bore.
    """
    def origin(d):
        v=list(centre)
        v[axis]+=sign*d
        return v
    body.pin('charcoal',*origin(-.004),radius+.0025,sign*.004,axis)
    ring(body,'alloy',*origin(-.0002),radius+.002,radius*.52,sign*.005,axis)
    key.pin('ink',*origin(.0046),radius*.4,sign*.005,axis)
    key.pin(colour,*origin(.0085),radius,sign*.005,axis)
    key.pin('bezel',*origin(.0134),radius*.7,sign*.0005,axis)


def _trigger(body, movable, x, h, z, w, light, reach=.032):
    """Front finger lifts on two rails, rising along the shank.
    The fork stays outside the stem. The crosspiece clears the grip at full lift.
    """
    for side in (-1,1):
        xx=x+side*.0145
        body.box('bezel',(xx,h+.009,z+.016),(.006,.042,.010))
        body.box('alloy',(xx,h+.009,z+.010),(.005,.035,.003))
        movable.pad('alloy',(xx,h,z+.002),(.006,.014,.012),.002,0)
    movable.pad(light,(x,h,z-reach*.5), (w,.012,reach),.004,0)
    for n in range(3):
        movable.box('chrome',(x,h-.0058,z-.008-n*.006),(w*.74,.0015,.0016))
    movable.pad('rubber',(x,h+.001,z-reach), (w-.005,.015,.009),.003,0)


def _airbus(k, q):
    fusion=k.startswith('cs')
    if not fusion:
        q.power['angle']=-radians(45)
        q.tilt=.252
    y,z=q.origin[1:]
    def radius(t):
        # Intersection of a ray and the elliptical deck castings.
        a=.019 if fusion else .051
        b=cos(t)/a
        c=.015/a
        d=b*b+(sin(t)/.132)**2
        return (b*c+sqrt(d-(c*sin(t)/.132)**2))/d

    b=q.body
    for s in (-1,1):
        x=s*.0265
        _track(q.base,s*.051,y,z,.018,radius,q.angles(q.tilt))
        b.pin('rubber',x-.011,0,0,.017,.022,0)
        b.loft('alloy' if fusion else 'charcoal',[
            [(x+u,h,d+v) for u,v in arc(.018,w,.004,3)]
            for h,d,w in ((0,0,.029),(.066,0,.04),(.118,.002,.043),(.16,0,.035))])
        b.pad('bezel',(x,.085,.020),(.018,.057,.012),.004,0)
        b.box('ivory',(x,.081,.026),(.012,.003,.0015))
        b.box('bezel',(x,.106,-.014),(.034,.028,.012))
        if fusion:
            b.pad('bone',(x,.167,0),(.051,.048,.087),.017,0,.008)
            b.box('grey',(x,.173,.043),(.031,.004,.003))
            b.pin('charcoal',x+s*.024,.166,0,.011,s*.007,0)
            _trigger(b,q.rev,x,.104,-.032,.043,'bezel',.029)
            _button(b,q.keys,(x,.160,.043),sign=1,radius=.009)
        else:
            b.pin('bezel',x-.025,.16,0,.023,.05,0)
            b.pin('charcoal',x+s*.024,.16,0,.017,s*.004,0)
            b.pin('red',x+s*.027,.16,0,.011,s*.005,0)
            b.pad('bezel',(x,.13,.019),(.028,.028,.02),.006,0)
            _trigger(b,q.rev,x,.11,-.032,.042,'charcoal',.025)
    q.reverse('Finger lifts',.108,-.039,slide=(0,.017,0))
    if fusion:
        q.push(.160,.043,(0,0,-.003))
    q.eye=(-.286,.286,-.171) if fusion else (-.214,.316,-.220)
    q.look=(0,.116,-.018)


def _swing(q, x, h, z, reach, rise, width, r, mat, inward=0, flat=False):
    """Offset arms each have a stub axle in a clevis. Pin and bearing
    surfaces never pass through the moving blade."""
    b,rev=q.body,q.rev
    b.pad('alloy',(x,h,z+.017),(.016,.021,.032),.005,0)
    for s in (-1,1):
        b.pin('bezel',x+.008*s,h,z,.010,s*.0015,0)
        rev.pin('chrome',x+.010*s,h,z,.008,s*.006,0)
        rev.rod('charcoal',(x+s*.016,h,z),(x+inward+s*.014,h+rise,z-reach),.0042)
        rev.pin('alloy',x+.016*s,h,z,.003,s*.002,0)
    x+=inward
    if flat:
        rev.pad(mat,(x,h+rise,z-reach),(width,r*1.6,r*2.45),r*.65,0)
        rev.box('chrome',(x,h+rise+r*.79,z-reach),(width*.75,.0016,.004))
    else:
        rev.pin(mat,x-width*.5,h+rise,z-reach,r,width,0)
        for s in (-1,1):
            rev.pin('alloy',x+s*(width*.5-.001),h+rise,z-reach,r*.53,s*.002,0)


def _boeing(k, q):
    big=k in ('b752','b753')
    b=q.body
    y,z=q.origin[1:]
    for s in (-1,1):
        x=s*.0395
        _track(q.base,s*.063,y,z,.017,
               lambda t: 1/sqrt((cos(t)/.092)**2+(sin(t)/.222)**2),
               q.angles(.266))
        ring(b,'alloy',x-.009,0,0,.025,.0086,.018,0)
        b.loft('alloy',[[(x+u,h,d+v) for u,v in arc(.016,w,.003,3)]
                       for h,d,w in ((.017,.004,.025),(.114,.031,.048),
                                     (.173,.05,.047),(.209,.059,.035))])
        b.pin('bone',x-.036,.2,.055,.026,.072,0)
        b.pin('alloy',x+s*.035,.2,.055,.017,s*.008,0)
        b.pin('rubber',x+s*.042,.2,.055,.01,s*.006,0)
        for n in range(1 if s<0 else 2):
            b.box('charcoal',(x+.008*n,.201,.081),(.003,.013,.002))
        if big:
            b.pad('alloy',(x+s*.014,.162,.053),(.038,.025,.036),.006)
            _button(b,q.keys,(x+s*.033,.162,.053),0,s,radius=.009)
            _swing(q,x,.162,.006,.074,.059,.055,.015,'bone',-s*.008)
        else:
            # Under the outboard half of the grip, ahead of the shank.
            b.pad('alloy',(x+s*.015,.151,.042),(.040,.027,.038),.005)
            _button(b,q.keys,(x+s*.025,.151,.023),radius=.010)
            _swing(q,x,.169,.009,.073,.054,.048,.016,'bone',-s*.011)
    q.reverse('Reverser handles',.162 if big else .169,.006 if big else .009,.807)
    if big:
        q.push(.162,.053,(-.003,0,0),split=True)
    else:
        q.push(.151,.023,(0,0,.003))
    q.eye=(-.259,.318,-.19)
    q.look=(0,.166,.012)


def _regional(k, q):
    b=q.body
    y,z=q.origin[1:]
    emb=k.startswith('e')
    crj=k.startswith('crj')
    leap=k=='c919'
    for s in (-1,1):
        x=.035*s
        # The original pedestal has a flat slot surround. Build a raised
        # sector either side, including relief for the aft travel on E-Jets.
        xx=.060*s
        q.base.loft('bay', [[(u,y-.008,z-.054),(u,y-.008,z+.034)]+[
            (u,y+.047*cos(t),z+.047*sin(t))
            for t in (.73,.53,.33,.13,-.07,-.27,-.47,-.67,-.87)]
            for u in (xx-.009,xx+.009)])
        stops=q.angles()
        if emb:
            stops.append(stops[-1]*10/21.5)  # MIN REV, between IDLE and MAX REV
        _track(q.base,xx,y,z,.016,lambda t:.047,stops)
        b.loft('suede' if emb else 'alloy',[
            [(x+u,h,d+v) for u,v in arc(.019,w,.005,3)] for h,d,w in
            ((.003,0,.024),(.082,.005,.035),(.132,-.004,.047))])
        b.box('ivory',(x,.070,.022),(.015,.003,.003))
        if leap:
            b.pin('ivory',x-.032,.139,-.002,.032,.064,0)
            b.pad('bezel',(x,.139,.012),(.062,.05,.060),.014,0)
        elif crj:
            b.pad('bone',(x,.138,.005),(.061,.047,.06),.012,0)
            # Idle/shutoff release is separate from the reverse handle.
            b.pad('charcoal',(x,.086,.027),(.03,.013,.028),.005,0)
            b.box('alloy',(x,.092,.035),(.021,.002,.008))
        elif emb:
            b.pad('ivory',(x,.136,-.004),(.066,.058,.068),.019,0,.009)
            b.pad('bezel',(x,.078,-.016),(.034,.041,.013),.005,0)
        else:
            b.pad('ivory',(x,.137,.001),(.062,.05,.081),.012,0)
            b.box('grey',(x,.149,.041),(.04,.002,.002))
        b.pin('charcoal',x+s*.030,.137,.007,.010,s*.007,0)
        if emb:
            _trigger(b,q.rev,x,.075,-.034,.051,'charcoal',.036)
        elif crj:
            _swing(q,x,.095,-.033,.061,.046,.052,.013,'bone',flat=True)
        elif leap:
            _swing(q,x,.094,-.041,.063,.049,.059,.014,'charcoal')
        else:
            b.pad('alloy',(x,.083,-.015),(.034,.042,.018),.005,0)
            _trigger(b,q.rev,x,.078,-.034,.046,'grey',.033)
        if emb or crj or leap:
            b.pad('bezel',(x+s*.014,.095,.011),(.036,.024,.024),.006)
            _button(b,q.keys,(x+s*.031,.095,.011),0,s,radius=.0095)
    if emb or k=='c909':
        q.reverse('Reverse triggers',.075 if emb else .078,-.05,slide=(0,.015,0))
    else:
        q.reverse('Reverser handles',.095 if crj else .094,
                  -.033 if crj else -.041,.652 if crj else .757)
    if emb or crj or leap:
        q.push(.095,.011,(-.003,0,0),split=True)
    q.eye=(-.264,.217,-.200)
    q.look=(0,.11,-.025)


def _classic(k, q):
    y,z=q.origin[1:]
    bae=k in ('bae146','b461','b463','rj70','rj85','rj100')
    atr=k.startswith('atr')
    turb=atr or k in ('sf34','sb20','f50','dh8a','dh8b','dh8c','q400')
    r=.258 if atr else .276 if turb else .244
    h=r+(.091 if bae else .113)
    q.tilt=.231
    xs=(-.083,-.031) if turb else (-.0645,-.0215,.0215,.0645) if bae else (-.026,.026)
    for i,x in enumerate(xs):
        s=-1 if i==0 else 1
        stops=q.angles(q.tilt)
        if atr:
            stops.append(q.tilt+.52*(stops[-1]-q.tilt))  # ground idle
        _track(q.base,x+.016,y,z,.009,lambda t:r+.001,stops)
        b=q.body
        b.pad('alloy',(x,(r+.005+h)/2,0),(.014,h-r-.005,.027),.004,0)
        b.box('ink',(x,r+.024,.013),(.011,.005,.003))
        if turb:
            if atr:
                b.pin('bezel',x-.024,h,0,.030,.048,0)
                b.pin('charcoal',x-.024,h,0,.022,.004,0)
            elif k=='sf34':
                b.pin('bezel',x-.023,h,0,.029,.046,0)
                b.pin('alloy',x+s*.017,h,0,.0295,.002,0)
            elif k=='sb20':
                b.pad('rubber',(x,h,0),(.046,.054,.073),.023,0)
                b.pad('grey',(x,h+.022,0),(.039,.013,.038),.009,1)
            elif k=='f50':
                b.pad('bezel',(x,h,.003),(.046,.048,.065),.012,0)
                for d in (-1,1):
                    b.box('ivory',(x,h+.024,d*.012),(.037,.003,.004))
            else:
                b.pad('bezel',(x,h,0),(.048,.053,.061),.014,0)
                b.box('chrome',(x,h+.023,.016),(.041,.003,.004))
            b.pad('alloy',(x,h-.064,-.014),(.035,.039,.012),.005,0)
            _trigger(b,q.rev,x,h-.066,-.031,.045 if atr else .035,
                     'alloy' if atr else 'bezel',.025 if atr else .031)
            _button(b,q.keys,(x+s*.023,h,0),0,s,radius=.009)
        elif bae:
            b.pad('ivory',(x,h,0),(.04,.053,.063),.011,0)
            b.pad('ivory',(x,h-.043,.022),(.026,.019,.043),.006)
            if i in (0,3):
                # 1 and 4 have TMS disconnect buttons, not TO/GA switches.
                b.pin('alloy',x+s*.019,h,0,.011,s*.003,0)
                b.pin('bezel',x+s*.021,h,0,.008,s*.005,0)
        else:
            b.pad('bezel',(x,h,0),(.050,.064,.08),.017,0)
            b.pin('charcoal',x+s*.024,h,.004,.013,s*.006,0)
            b.box('ivory',(x,h,.040),(.005,.015,.002))
            b.box('alloy',(x,h-.051,-.020),(.016,.021,.030))
            _swing(q,x,h-.051,-.055,.055,.081,.046,.017,'charcoal',flat=True)
            b.pad('bezel',(x+s*.010,h-.047,.013),(.027,.024,.024),.006)
            _button(b,q.keys,(x+s*.023,h-.047,.013),0,s,radius=.009)
        if turb or bae:
            digit=Parts()
            _numeral(digit,i+1,h,'bezel' if bae else 'ivory')
            _slope(b,digit,(x,0,-.001 if turb else 0),0)
    if turb:
        q.reverse('Flight idle triggers',h-.066,-.045,slide=(0,.015,0))
    elif not bae:
        q.reverse('Reverser handles',h-.051,-.055,.571)
    if not bae:
        q.push(h if turb else h-.047,0 if turb else .013,(-.003,0,0),split=True)
    q.eye=(-.297 if turb else -.24,h+.223,-.125)
    q.look=(-.057 if turb else 0,h-.057,.025)


class _Quadrant:
    def __init__(self, m, k):
        self.m=m
        self.power=next(j for j in m['rig'] if j['channel']=='power' and 'needle' not in j['id'].lower())
        self.origin=self.power['pv']
        self.tilt=0
        self.spec=m['thrust']=_spec(k)
        self.base,self.body,self.rev,self.keys=(Parts() for _ in range(4))
        self.split=False

    def angles(self, rest=0):
        angles=[rest+self.power['angle']*u for u,_ in self.spec['gates']]
        if 'aft' in self.spec:
            angles.append(rest-self.power['angle']*self.spec['aft'])
        return angles

    def point(self,h,z):
        return (0,self.origin[1]+h*cos(self.tilt)-z*sin(self.tilt),
                self.origin[2]+h*sin(self.tilt)+z*cos(self.tilt))

    def mounted(self, parts):
        kit=Parts()
        _slope(kit,parts,self.origin,self.tilt)
        return kit

    def vector(self, delta):
        if delta is None:
            return
        x,h,z=delta
        return (x,h*cos(self.tilt)-z*sin(self.tilt),h*sin(self.tilt)+z*cos(self.tilt))

    def reverse(self, name, h, z, angle=0, slide=None):
        add(self.m,self.mounted(self.rev),name,'reverse',self.point(h,z),angle,
            slide=self.vector(slide),parent=self.power['id'])

    def push(self,h,z,slide,split=False):
        label='GA push' if self.spec['mode']=='ga' else 'TOGA push'
        if not split:
            add(self.m,self.mounted(self.keys),label,'toga',self.point(h,z),
                slide=self.vector(slide),parent=self.power['id'])
            return
        # The two side buttons travel towards one another. Keep independent
        # local axes even though either switch issues the same command.
        self.split=True
        mid=-.057 if self.spec['reverse']=='beta' else 0
        for s,side in ((-1,' L'),(1,' R')):
            kit=Parts()
            for mat,(verts,faces) in self.keys.groups.items():
                v,f=kit.groups[mat]
                sel=[i for i,p in enumerate(verts) if (p[0]-mid)*s>0]
                remap={src:i for i,src in enumerate(sel)}
                v.extend(verts[i] for i in sel)
                f.extend(tuple(remap[i] for i in face) for face in faces if face[0] in remap)
            p=list(self.point(h,z))
            p[0]=sum(v[0] for v in kit.groups['ink'][0])/len(kit.groups['ink'][0])
            add(self.m,self.mounted(kit),label+side,'toga',p,
                slide=(s*slide[0],0,0),parent=self.power['id'])

    def finish(self):
        m=self.m
        name=self.power['id']
        # The old handles (including their fixed reverse paddles) were batched
        # by material. Retain only the existing power control and its pivot.
        m['meshes'][:]=[e for e in m['meshes'] if e.get('joint')!=name]
        add(m,self.base,'Pedestal thrust gates')
        first=len(m['meshes'])
        add(m,self.mounted(self.body),name)
        for e in m['meshes'][first:]:
            e['joint']=name
        def view(eye,label):
            point=lambda p:[round(u+v,6) for u,v in zip(p,self.origin)]
            m['views'].append(dict(eye=point(eye),target=point(self.look),fov=55))
            m['extraLabels'].append(label)
        view(self.eye,['推力桿與定位槽','Thrust quadrant','推力レバーとゲート'])
        if self.split:
            x,h,z=self.eye
            view((self.look[0]*2-x,h-.021,.179),
                 ['右側重飛按鈕','Right go-around switch','右側の復行スイッチ'])


def _wheel_switches(m):
    # On the 146 the AP disconnect / GA switches are on the outboard
    # horns. Replace only the existing red caps, keeping the column and
    # elevator travel of each wheel independent from throttle movement.
    for side,parent in ((-1,'Captain'),(1,'First officer')):
        x,y,z=next(j['pv'] for j in m['rig'] if j['id']==parent)
        pos=(x+side*.149,y+.127,z+.047)
        old=next(e for e in m['meshes'] if e['name']==parent+' red')
        m['meshes'].remove(old)
        shell,key=Parts(),Parts()
        _button(shell,key,pos,sign=1,colour='red',radius=.01)
        first=len(m['meshes'])
        add(m,shell,parent+' GA bezel')
        for e in m['meshes'][first:]:
            e['joint']=parent
        add(m,key,parent+' GA push','toga',pos,slide=(0,0,-.003),parent=parent)
    m['views'].append(dict(eye=[-.566,.978,.098],target=[-.675,.758,-.191],fov=51))
    m['extraLabels'].append(['操縱盤重飛按鈕','Go-around on the control wheel','操縦輪の復行ボタン'])


def fit(k,m):
    q=_Quadrant(m,k)
    if k.startswith(('a3','cs')):
        _airbus(k,q)
    elif k.startswith(('b3','b73','b75')):
        _boeing(k,q)
    elif k.startswith(('c','e')):
        _regional(k,q)
    else:
        _classic(k,q)
    q.finish()
    if k in ('bae146','b461','b463','rj70','rj85','rj100'):
        _wheel_switches(m)
