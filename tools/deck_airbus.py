"""A220 and A320 family flight stations, in metres. See deck-airbus.md.

The airframe length changes aft of the station. Instrument fit follows the
reference ship, not artificial panel scaling with overall aircraft length.
"""
from math import cos, sin, pi, tau

import numpy as np

from executive_interiors import Parts, arc


_FUSION = ('cs100', 'cs300')
_NEO = ('a319n', 'a320n', 'a321n', 'a321xlr')
_ROUND = ('a320', 'a321')


def _place(a, local, y, z, tilt):
    """Local panel +Z faces the crew. Negative rotation tilts it upwards."""
    c, s = cos(tilt), sin(tilt)
    for mat, (v, f) in local.groups.items():
        target, faces = a.groups[mat]
        n = len(target)
        target.extend((x, y+c*u-s*w, z+s*u+c*w) for x, u, w in v)
        faces.extend((n+i, n+j, n+k) for i, j, k in f)


def _profile(a, mat, x, z, sections):
    a.loft(mat, [[(x+u+dx, y, z+v+dz) for u, v in arc(w, d, r, 4)]
                 for y, w, d, r, dx, dz in sections])


def _dial(a, x, y, z, r, horizon=False):
    a.pad('alloy', (x,y,z+.003), (2.2*r,2.2*r,.012), .009)
    a.rod('bezel', (x,y,z+.009), (x,y,z+.018), r, 28)
    if horizon:
        for d, mat in ((1,'blue'), (-1,'honey')):
            a.loft(mat, [[(x+.83*r*cos(i*pi/16), y+d*.83*r*sin(i*pi/16), h)
                          for i in range(17)] for h in (z+.017,z+.019)])
        a.box('cream',(x,y,z+.020),(1.6*r,.002,.003))
    else:
        for i in range(12):
            t = i*tau/12
            a.rod('ivory',(x+.78*r*cos(t),y+.78*r*sin(t),z+.018),
                  (x+.9*r*cos(t),y+.9*r*sin(t),z+.018),.0012,5)
        for t, colour in ((1.9,'ivory'),(-.4,'amber')):
            a.rod(colour,(x,y,z+.019),(x+.7*r*cos(t),y+.7*r*sin(t),z+.019),.0016,6)
        a.pin('grey',x,y,z+.018,.14*r,.003)


def _knob(a, x, y, z, r=.012, finish='grey'):
    a.pin('bezel',x,y,z-.0015,r*1.24,.0065)
    a.pin(finish,x,y,z+.004,r,r*1.18)
    a.box('ivory',(x,y+.35*r,z+.004+1.18*r),(.003,r,.002))


def _key(a, x, y, z, w=.017, h=.018, light='fog'):
    a.box('bezel',(x,y,z+.0025),(w,h,.008))
    a.box(light,(x,y+h*.13,z+.007),(.55*w,h*.15,.0016))


def _display(o,a,kind,x,y,z,w,h):
    o.display(a,kind,x,y,z,w,h)
    # Backing between the glazing and bezel, including after quantization.
    a.box('bezel',(x,y,z-.0014),(w*.96,h*.96,.0015))


def _shell(o, fusion):
    a = Parts()
    # Stations at the sill and head of each window. The C Series has one
    # continuous side light per pilot, the Airbus single aisle has two.
    if fusion:
        sill = [(0,1.119,-1.317),(.827,1.068,-.953),(1.179,.981,.578)]
        head = [(0,1.649,-.857),(.751,1.621,-.562),(1.08,1.648,.647)]
        width = 1.179
    else:
        sill = [(0,1.143,-1.382),(.842,1.078,-1.014),
                (1.132,.969,-.095),(1.235,1.023,.78)]
        head = [(0,1.691,-.964),(.734,1.675,-.675),
                (1.045,1.648,.018),(1.119,1.624,.76)]
        width = 1.235
    back = 1.574
    for s in (-1,1):
        low = [(x*s,y,z) for x,y,z in sill]
        high = [(x*s,y,z) for x,y,z in head]
        for i,(p,q) in enumerate(zip(low,high)):
            if i or s>0:
                r = (.046 if fusion else .031) if not i else (.066 if i==1 else .041)
                a.rod('charcoal',p,q,r+.007,18)
                a.rod('shell' if fusion else 'fog', np.add(p,(-s*.014 if i else 0,0,.023)),
                      np.add(q,(-s*.014 if i else 0,0,.023)), r,18)
            if i:
                for border in (high, low):
                    a.rod('rubber',border[i-1],border[i],.029,14)
                # Full-depth, curved sill and crown meet the open panes.
                a.loft('shell' if fusion else 'suede',[
                    [(x+s*dx,h,z) for dx,h in ((0,y),(.044,y),(.044,-.02),
                                              (-.017,-.02),(-.027,.42),(-.021,.865*y))]
                    for x,y,z in low[i-1:i+1]])
                a.loft('shell',[
                    [(x+s*dx,h,z) for dx,h in ((0,y),(.044,y),(.055,1.909),
                                               (-.062,1.909),(-.042,y+.057))]
                    for x,y,z in high[i-1:i+1]])
        for rim,y,h in ((low,-.037,.001),(high,1.842,1.91)):
            a.loft('charcoal' if y<0 else 'shell',
                   [[(0,y,z),(x+s*.015,y,z),(x+s*.015,h,z),(0,h,z)]
                    for x,_,z in rim+[(rim[-1][0],0,back)]])
        x,y,z = low[-1]
        u,v,w = high[-1]
        a.loft('shell' if fusion else 'fog',[
            [(x,.0,b),(x+s*.037,.0,b),(x+s*.037,y,b),(u+s*.05,v,d),
             (u+s*.05,1.89,d),(u-.017*s,1.89,d),(u-.017*s,v,d),(x-.018*s,y,b)]
            for b,d in ((z,w),(back,back))])
        a.line('charcoal',.013,(s*.075,1.164,-1.29),(s*.51,1.149,-1.065),
               (s*.69,1.122,-.993))
        a.rod('charcoal',(s*.69,1.122,-.993),(s*.692,1.049,-.968),.014)
        # Document bin and sliding window latch
        a.pad('bay',(s*(width-.068),.715,.809),(.135,.361,.387),.052,0)
        a.pad('ink',(s*(width-.079),.896,.809),(.084,.006,.32),.029,1)
        a.line('alloy',.012,(s*1.088,.977,-.1),(s*1.064,1.016,-.06),
               (s*1.081,1.019,.071),(s*1.113,.971,.11))
    a.pad('shell',(0,.93,back),(width*2,1.932,.06),.146)
    a.pad('bay',(0,.901,back-.038),(.737,1.805,.049),.055)
    a.pad('suede',(0,.897,back-.068),(.684,1.754,.024),.043)
    a.pad('chrome',(.254,.909,back-.095),(.112,.024,.042),.011)
    a.pad('bay',(0,.473,-.977),(1.727,.948,.186),.087)
    o.save(a,'Flight shell')


def _seat(o, a, x, fusion, k):
    trim = 'shell' if fusion else 'suede'
    cloth = 'bone' if fusion else 'sea' if k=='a320n' else 'fog'
    for d in (-1,1):
        a.pad('alloy',(x+d*.155,.019,.445),(.052,.039,1.057),.022,1)
        a.box('bezel',(x+d*.155,.039,.445),(.016,.005,.979))
    a.pad('bay',(x,.203,.363),(.381,.347,.361),.072,1)
    a.pad(trim,(x,.379,.345),(.463,.104,.489),.056,1,.016)
    a.pad(cloth,(x,.455,.317),(.449,.114,.493),.073,1,.035)
    _profile(a,trim,x,.521,[(.398,.41,.147,.053,0,0),(.58,.452,.137,.053,0,.03),
                            (1.04,.449,.125,.044,0,.091),(1.145,.36,.097,.038,0,.11)])
    _profile(a,cloth,x,.47,[(.47,.393,.084,.037,0,0),(.645,.402,.137,.061,0,.023),
                            (.827,.411,.102,.042,0,.041),(1.088,.381,.108,.049,0,.09),
                            (1.119,.34,.081,.033,0,.1)])
    a.pad(trim,(x,1.206,.62),(.342,.214,.166),.06,2,.028)
    for d in (-1,1):
        u=x+d*.232
        a.rod('alloy',(x+.178*d,.654,.543),(u,.654,.543),.04)
        a.pad('bay',(u,.648,.346),(.05,.067,.431),.019,0)
        a.pad(trim,(u,.693,.329),(.074,.048,.441),.023,1,.012)
        # Shoulder web passes through the slot below the headrest and
        # follows the lumbar bolster to the loose tongue on the cushion.
        a.loft('charcoal',[[(x+d*u+dx,y,z+dz) for dx,dz in
                          ((-.021,0),(.021,0),(.021,.006),(-.021,.006))]
                          for u,y,z in ((.107,1.117,.542),(.113,1.06,.49),
                                        (.132,.796,.442),(.159,.636,.412),(.166,.518,.399))])
        a.pad('alloy',(x+d*.156,.61,.409),(.054,.052,.013),.007)
        a.box('rubber',(x+d*.156,.609,.401),(.038,.026,.007))
        a.loft('bay',[[(x+d*u+dx,.515+dy,z-d*dx*.53) for dx,dy in
                       ((-.018,0),(.018,0),(.018,.005),(-.018,.005))]
                       for u,z in ((.168,.406),(.108,.305),(.033,.265))])
        for i in range(5):
            a.box('bezel',(x+d*.234,.683,.227+.023*i),(.057,.003,.006))
    if k=='a320n':
        for i in range(-9,10):
            a.box('fog',(x+i*.019,.512,.251),(.0016,.002,.29))
    a.box('bay',(x,.514,.17),(.04,.008,.154))
    a.pad('chrome',(x,.515,.268),(.087,.019,.064),.008,1)
    a.pin('rubber',x,.524,.265,.028,.01,1)
    a.box('alloy',(x,.535,.265),(.047,.008,.013))
    if k=='cs300':
        a.pad('shell',(x,.852,.703),(.399,.517,.052),.043)
        a.pad('charcoal',(x,1.013,.732),(.297,.085,.021),.026)
        for d in (-1,1):
            a.box('ash',(x+d*.059,.823,.73),(.061,.009,.006))
    if k in ('a319','a321xlr'):
        a.pad('bay',(x,.946,.691),(.327,.279,.065),.034)
        a.pad('bezel',(x,.952,.727),(.147,.055,.021),.014)
        a.box('red',(x,1.021,.729),(.108,.038,.008))
        a.box('ivory',(x,1.021,.734),(.078,.007,.003))
    # Pedal beams either side of the footwell centre adjuster
    a.pad(trim,(x,.29,-.677),(.128,.584,.31),.043)
    a.pin('bezel',x,.347,-.527,.039,.024)
    a.pad('alloy',(x,.345,-.497),(.018,.057,.021),.009)
    for i in range(6):
        a.box('charcoal',(x,.139+.011*i,-.519),(.102,.006,.009))
    for d in (-1,1):
        u=x+d*.122
        a.pad('rubber',(u,.013,-.498),(.121,.027,.576),.023,1)
        fixed=a
        if not fusion and k!='a318':
            a=Parts()
        a.rod('alloy',(u,.055,-.693),(u,.211,-.552),.022)
        a.pad('charcoal',(u,.188,-.538),(.112,.189,.055),.024)
        for i in range(7):
            a.box('alloy',(u,.124+i*.021,-.509),(.094,.008,.011))
        if a is not fixed:
            o.pedal(a,x,d,(u,.055,-.693),.198)
            a=fixed


def _stations(o, fusion):
    a=Parts()
    for s in (-1,1):
        _seat(o,a,s*(.545 if fusion else .571),fusion,o.id)
        x=s*(.895 if fusion else .92)
        a.pad('shell' if fusion else 'suede',(x+s*.058,.306,.07),
              (.322,.613,.948),.064,1)
        a.pad('bay',(x+s*.048,.61,.044),(.29,.048,.94),.048,1)
        a.pad('bezel',(x,.631,-.157),(.154,.009,.164),.047,1)
        # Gimbal in a recessed socket. The ball dips below its lip, with
        # a small radial gap around the whole range of compound rotations.
        for r,h in ((.065,.64),(.059,.648),(.05,.656),(.043,.664)):
            _ring(a,'rubber',(x,h,-.157),r,.035,.011,1)
        a.pin('charcoal',x,.633,.291,.068,.006,1)
        a.pin('bezel',x,.638,.291,.057,.003,1)
        _ring(a,'alloy',(x,.642,.291),.058,.052,.005,1)
        if fusion:
            # C Series console next to the sidestick: raised thumb dial
            # and the adjuster below the four forward displays.
            a.pad('bay',(x,.637,.089),(.129,.017,.148),.023,1)
            a.pin('charcoal',x,.645,.058,.032,.022,1)
            a.pin('fog',x,.667,.058,.026,.006,1)
            for dx in (-.036,0,.036):
                a.box('bezel',(x+dx,.651,.13),(.025,.012,.023))
        if fusion:
            from steering import handwheel
            handwheel(o,a,x,.634,-.342, radius=.063)
        else:
            a.pin('bezel',x,.632,-.34,.043,.031,1)
            grip=Parts()
            grip.line('rubber',.015,(x,.661,-.34),(x,.698,-.34),(x-s*.048,.714,-.318),
                   (x-s*.048,.768,-.31))
            o.joint(grip,('Captain tiller' if s<0 else 'First officer tiller'),'steer',(x,.663,-.34),(0,1,0),1.24)
        g=Parts()
        _profile(g,'charcoal',x,-.157,[
            (.642,.029,.029,.014,0,0),(.656,.052,.052,.025,0,0),
            (.678,.042,.043,.019,0,0),(.69,.037,.041,.018,0,0),
            (.72,.055,.064,.025,-s*.003,-.002),(.774,.041,.052,.018,-s*.01,-.011),
            (.809,.055,.077,.025,-s*.014,-.015),(.83,.069,.074,.03,-s*.018,-.013),
            (.842,.055,.047,.019,-s*.018,-.009)])
        g.pad('bezel',(x-s*.017,.819,-.133),(.058,.048,.021),.013)
        g.pin('red',x-s*.029,.827,-.123,.008,.007)
        g.pad('grey',(x-s*.006,.827,-.12),(.014,.011,.008),.004)
        g.pad('rubber',(x-s*.01,.793,-.199),(.022,.036,.017),.006)
        o.joint(g,'Captain' if s<0 else 'First officer','ailerons',
                (x,.659,-.157),(0,0,1),-.267 if fusion else -.31)
        o.rig[-1]['pitch']=.238 if fusion else .25
    o.save(a,'Crew stations')


def _ring(a, mat, centre, outer, inner, thick, axis):
    rows=[]
    for r,h in ((outer,-1),(outer,1),(inner,1),(inner,-1),(outer,-1)):
        row=[]
        for i in range(32):
            p=list(centre)
            p[axis]+=h*thick*.5
            p[(axis+1)%3]+=r*cos(i*tau/32)
            p[(axis+2)%3]+=r*sin(i*tau/32)
            row.append(p)
        rows.append(row)
    # Winding follows the section all the way around, including the bore.
    a.loft(mat,rows,False)


def _glare(o, a, fusion):
    # Swept brows with a deep black lower lip above the upper row of DUs.
    material='alloy' if fusion else 'suede'
    for s in (-1,1):
        rows=[(0,1.143,-.53),(.384,1.137,-.532),(.672,1.108,-.557),
              (.816,1.082,-.607),(.934,1.059,-.708)]
        if fusion:
            rows=[(0,1.12,-.601),(.47,1.117,-.601),(.782,1.103,-.614),
                  (.883,1.084,-.664),(.926,1.052,-.715)]
        a.loft(material,[[(s*x,h,z) for h,z in ((.977,-.982),(.977,d),
                                                 (y-.008,d),(y-.008,-.982))]
                         for x,y,d in rows])
        a.loft('charcoal',[[(s*x,y+dh,z) for dh,z in ((-.015,-1.053),(-.015,d-.02),
                           (-.011,d-.002),(.003,d),(.012,d-.012),(.012,-1.053))]
                            for x,y,d in rows])
        for u,v in zip(rows,rows[1:]):
            a.rod('bezel',(u[0]*s,.977,u[2]),(v[0]*s,.977,v[2]),.009)
    z=-.598 if fusion else -.525
    a.pad('charcoal',(0,1.047,z-.015),(.867 if fusion else .872,.132,.054),.014)
    a.pad('alloy' if not fusion else 'bay',(0,1.048,z+.013),(.357,.119,.009),.008)
    _display(o,a,'mcp',0,1.078,z+.042,.315,.024)
    for x in (-.14,-.074,.076,.139):
        _knob(a,x,1.023,z+.018,.016 if fusion else .019,
              'charcoal' if fusion else 'grey')
    for i in range(3):
        for j in range(2):
            _key(a,(i-1)*.024,1.01+j*.027,z+.018,.019,.021,
                 'green' if (i+j)%2 else 'fog')
    for s in (-1,1):
        x=s*.306
        a.pad(material,(x,1.046,z+.014),(.245,.116,.011),.009)
        if fusion:
            _display(o,a,'touch',x,1.047,z+.046,.094,.079)
            for d in (-1,1):
                _knob(a,x+d*.089,1.024,z+.019,.014,'bezel')
                for i in range(2):
                    _key(a,x+d*.088,1.06+i*.021,z+.019,.032,.015)
        else:
            for j in range(5):
                _key(a,s*(.21+j*.028),1.084,z+.019,.022,.019,'green')
            for u in (.246,.317,.391):
                _knob(a,s*u,1.04,z+.019,.017)
            for u in (.211,.257,.299,.339,.379):
                _key(a,s*u,1.005,z+.019,.028,.013,'cream')
            a.box('ink',(s*.39,1.084,z+.021),(.064,.021,.007))
            _digits(a,s*.39,1.084,z+.025,'1013',.011)
        a.pad(material,(s*.54,1.044,z-.021),(.211,.096,.044),.008)
        for j,colour in enumerate(('amber','red')):
            _key(a,s*.578,1.019+.043*j,z,.032,.032,colour)
        _knob(a,s*.478,1.047,z,.012,'bezel')
        _key(a,s*.515,1.046,z,.025,.041)


def _digits(a,x,y,z,number,h):
    segments=('abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg')
    for i,digit in enumerate(number):
        u=x+(i-(len(number)-1)*.5)*h*.82
        for name,dx,dy in zip('abcdefg',(0,.26,.26,0,-.26,-.26,0),(.5,.25,-.25,-.5,-.25,.25,0)):
            if name in segments[int(digit)]:
                w,t=(.47,.09) if dx==0 else (.09,.41)
                a.box('amber',(u+dx*h,y+dy*h,z-.0005),(w*h,t*h,.0025))


def _fusion_panel(o,a):
    a.pad('edge',(0,.825,-.821),(1.568,.322,.182),.04)
    for s in (-1,1):
        x=s*.553
        for u,kind in ((x,'pfd'),(s*.22,'eng' if s<0 else 'nav')):
            a.pad('alloy',(u,.821,-.727),(.334,.296,.028),.012)
            _display(o,a,kind,u,.827,-.688,.306,.230)
            for d in (-1,1):
                a.box('bay',(u+d*.078,.685,-.711),(.134,.008,.006))
        a.pad('shell',(s*.838,.862,-.823),(.144,.357,.177),.041)
        a.pin('bezel',s*.831,.952,-.741,.047,.022)
        _ring(a,'alloy',(s*.831,.952,-.721),.038,.031,.013,2)
        for i in range(-2,3):
            a.box('charcoal',(s*.831,.952+i*.011,-.716),(.052,.004,.009))
        _key(a,s*.828,.829,-.735,.058,.016)
    a.pad('bay',(0,.822,-.718),(.097,.302,.033),.009)
    _display(o,a,'standby',0,.921,-.682,.065,.065)
    a.box('ink',(-.016,.826,-.699),(.014,.061,.008))
    a.pad('ivory',(-.016,.813,-.689),(.013,.036,.022),.005)
    for j in range(2):
        _key(a,.018,.819+.031*j,-.701,.021,.022,'red' if j else 'grey')
    _knob(a,0,.769,-.701,.014)
    for s in (-1,1):
        _key(a,s*.019,.716,-.701,.026,.034,'cream')


def _airbus_panel(o,a,k):
    z=-.698
    a.pad('suede',(0,.824,-.825),(1.844,.333,.215),.035)
    a.pad('suede',(0,.694,-.816),(.61,.578,.205),.031)
    for y,kind in ((.861,'eng'),(.643,'nav')):
        _display(o,a,kind,0,y,z+.011,.18,.183)
    for s in (-1,1):
        for u,kind in ((.425,'nav'),(.654,'pfd')):
            x=s*u
            a.pad('alloy',(x,.853,z-.019),(.225,.238,.037),.012)
            _display(o,a,kind,x,.853,z+.024,.184,.184)
            a.pin('rubber',x+s*.098,.753,z+.022,.004,.003)
        # Folded tray, ambient vent and brightness block.
        x=s*.54
        a.pad('charcoal',(x,.694,z),(.41,.041,.073),.012)
        a.pad('suede',(x,.685,z+.043),(.329,.035,.042),.009)
        if s>0 and k in ('a319','a321'):
            # FO's table is extended in the easyJet and G-EUXG photographs.
            for d in (-1,1):
                a.box('chrome',(x+d*.131,.679,-.502),(.017,.015,.262))
            a.pad('bay',(x,.694,-.471),(.364,.024,.338),.026,1)
            a.pad('suede',(x,.707,-.475),(.342,.005,.311),.016,1)
            a.pad('alloy',(x,.685,-.296),(.111,.021,.024),.008)
            if k=='a319':
                a.box('ivory',(x-.037,.712,-.473),(.211,.004,.269))
                for j in range(12):
                    a.box('grey',(x-.054,.715,-.561+j*.015),(.143,.002,.003))
        else:
            a.pad('alloy',(x,.682,z+.065),(.109,.024,.023),.006)
        a.pad('bay',(s*.837,.857,z-.02),(.114,.172,.06),.011)
        for i in range(2):
            for j in range(2):
                _knob(a,s*(.812+.048*i),.821+.06*j,z+.01,.013,'bezel')
        _key(a,s*.808,.921,z+.01,.023,.016,'red')
        # Outboard speaker grille and map light, under the shield.
        a.pad('suede',(s*.924,.745,-.649),(.099,.168,.229),.027,0)
        a.pin('charcoal',s*.921,.74,-.54,.044,.012)
        for j in range(-3,4):
            a.box('bay',(s*.921,.74+j*.009,-.526),(.071-.005*abs(j),.004,.005))
        a.pad('cream',(s*.783,.976,-.653),(.069,.008,.033),.006,1)
        if k=='a320n':
            # Side EFB brackets seen on the LATAM ship. No tablet imagery.
            a.rod('alloy',(s*.965,.743,-.613),(s*.963,.893,-.479),.014)
            a.pad('bay',(s*.963,.93,-.445),(.042,.213,.18),.018,0)
            a.pad('ink',(s*.941,.93,-.445),(.007,.18,.159),.007,0)
            for v in (.85,1.01):
                a.pin('alloy',s*.943,v,-.504,.007,-s*.01,0)
        a.pad('alloy',(s*.207,.472,z-.011),(.162,.102,.019),.007)
        if k in ('a321','a319n','a321n','a321xlr'):
            # Paired datalink display units (an equipment fit).
            a.box('ink',(s*.207,.472,z),(.105,.083,.011))
            for i in (-1,1):
                for j in range(5):
                    _key(a,s*.207+.067*i,.44+.016*j,z,.017,.013)
            a.box('fog',(s*.207,.456,z+.006),(.102,.002,.002))
    if k in _ROUND:
        for y in (.857,.937):
            _dial(a,-.252,y,z-.017,.034)
        _dial(a,-.164,.829,z-.017,.044,True)
        _key(a,-.251,.768,z-.015,.03,.039,'grey')
    else:
        _display(o,a,'standby',-.168,.846,z+.01,.071,.075)
        _knob(a,-.128,.807,z+.008,.007)
        for j in range(2):
            _key(a,-.261,.755+.048*j,z-.015,.031,.034)
    if k not in _NEO:
        _dial(a,-.169,.689,z-.017,.048)
    else:
        a.pad('alloy',(-.171,.684,z-.012),(.1,.094,.013),.008)
    # Gear status, autobrake, clock, static gear selector and brake pressures.
    a.pad('bay',(.184,.923,z-.016),(.147,.086,.021),.008)
    for j in range(3):
        x=.141+j*.042
        _key(a,x,.94,z-.005,.035,.028,'green')
        _key(a,x,.899,z-.005,.031,.029)
    a.pad('charcoal',(.17,.816,z-.01),(.098,.096,.024),.017)
    for j,t in enumerate(('0000','1249','0152')):
        _digits(a,.17,.788+j*.027,z+.003,t,.012)
    if k=='a318':
        a.pad('alloy',(.155,.671,z-.012),(.072,.145,.019),.008)
        a.box('ink',(.144,.671,z),(.014,.119,.009))
        a.rod('chrome',(.144,.652,z),(.144,.628,z+.054),.006)
        a.pin('rubber',.134,.628,z+.054,.02,.02,0)
    _dial(a,.245,.648,z-.017,.038)
    _key(a,.248,.827,z-.015,.036,.035,'grey')


def _instruments(o,k,fusion):
    a=Parts()
    if fusion:
        _fusion_panel(o,a)
    else:
        _airbus_panel(o,a,k)
    _glare(o,a,fusion)
    o.save(a,'Flight instruments')


def _lines(a,x,y,z,width,height,n):
    # Recessed static FMS pages on the sloping pedestal. The viewer maps
    # its interactive displays onto vertical +Z faces only.
    a.box('ink',(x,y,z),(width,height,.004))
    for i in range(n):
        t=y+(.43-i*.86/(n-1))*height
        for j in (-1,1):
            w=width*(.11+.04*((5*i+j)%6))
            a.box(('green','ivory','cyan')[i%3],(x+j*(width*.45-w*.5),t,z+.002),
                  (w,.002,.001))


def _keypad(a,x,y,z,cols,rows,dx,dy):
    for j in range(rows):
        for i in range(cols):
            u=x+(i-(cols-1)*.5)*dx
            v=y+(j-(rows-1)*.5)*dy
            _key(a,u,v,z,dx*.83,dy*.82,'ivory' if j<rows-1 else 'grey')


def _fusion_console(a):
    p=Parts()
    p.pad('edge',(0,0,-.015),(.365,.265,.031),.021)
    p.pad('bezel',(0,0,.002),(.328,.251,.018),.006)
    for s in (-1,1):
        _lines(p,s*.077,0,.012,.152,.230,14)
        p.box('suede',(s*.077,.084,.014),(.147,.002,.001))
    _place(a,p,.596,-.581,-.955)
    # Blended pedestal neck behind the fifth display
    a.loft('edge', [[(x,.449,-.722),(x,.678,-.722),(x,.664,-.68),
                     (x,.508,-.466),(x,.449,-.434)] for x in (-.17,.17)])
    p=Parts()
    p.pad('alloy',(0,0,0),(.472,.216,.033),.021)
    for s in (-1,1):
        x=s*.145
        p.pad('bay',(x,.019,.019),(.163,.14,.014),.011)
        p.box('ink',(x,.067,.027),(.116,.013,.005))
        p.box('cyan',(x,.067,.03),(.069,.002,.001))
        _keypad(p,x,.008,.026,11,6,.0134,.015)
        _knob(p,x-.07*s,.067,.026,.006)
    _place(a,p,.483,-.36,-1.345)
    for s in (-1,1):
        x=.156*s
        a.pad('bay',(x,.472,-.187),(.136,.029,.171),.019,1)
        a.pin('ink',x,.485,-.205,.041,.008,1)
        a.pin('grey',x,.493,-.205,.035,.004,1)
        for d in (-1,1):
            a.pad('charcoal',(x+d*.05,.489,-.204),(.016,.012,.069),.006,1)
        _profile(a,'bezel',x,-.143,[
            (.483,.073,.059,.022,0,0),(.519,.091,.065,.028,0,.013),
            (.536,.08,.053,.023,0,.017),(.542,.055,.035,.017,0,.016)])


def _airbus_console(o,a):
    p=Parts()
    p.pad('bay',(0,0,-.018),(.564,.327,.039),.019)
    for s in (-1,1):
        x=s*.187
        p.pad('alloy',(x,0,.003),(.18,.31,.012),.007)
        p.pad('bezel',(x,.086,.01),(.142,.113,.011),.006)
        _lines(p,x,.086,.016,.127,.102,10)
        for d in (-1,1):
            for i in range(6):
                _key(p,x+.08*d,.04+.017*i,.009,.014,.012)
        _keypad(p,x,.003,.009,6,2,.027,.017)
        _keypad(p,x+.032,-.079,.009,5,6,.019,.019)
        for i in range(3):
            for j in range(4):
                p.pin('charcoal',x-.076+.021*i,-.124+.023*j,.008,.008,.007)
    p.pad('suede',(0,.077,.004),(.183,.151,.012),.009)
    for x in (-.065,-.022,.022,.065):
        _knob(p,x,.126,.009,.011)
    _keypad(p,0,.059,.011,6,3,.027,.023)
    p.pad('alloy',(0,-.078,.002),(.18,.134,.011),.011)
    for i in range(3):
        _key(p,(i-1)*.052,-.044,.008,.043,.018,'grey')
    _place(a,p,.471,-.514,-1.378)
    for s in (-1,1):
        # Black trim wheels with white sectors flank the lever tracks.
        x=s*.088
        fixed=a
        if o.id!='a318':a=Parts()
        a.pin('alloy',x-.014,.447,-.167,.11,.028,0)
        _ring(a,'charcoal',(x,.447,-.167),.135,.105,.031,0)
        for i in range(8):
            t=tau*i/8
            a.loft('ivory',[[(x+d,.447+r*cos(b),-.167+r*sin(b))
                           for r,d in ((.133,-.011),(.136,-.011),(.136,.011),(.133,.011))]
                          for b in np.linspace(t-.106,t+.106,7)])
        if a is not fixed:
            o.joint(a, 'Port trim wheel' if s<0 else 'Starboard trim wheel','trim',(x,.447,-.167),(1,0,0),-2.6)
            a=fixed
        _ring(a,'green',(x-s*.018,.447,-.167),.117,.112,.002,0)
        for t in np.linspace(-.87,.87,17):
            a.rod('ivory',(x+s*.018,.447+.113*cos(t),-.167+.113*sin(t)),
                  (x+s*.018,.447+.123*cos(t),-.167+.123*sin(t)),.0014,5)


def _power(o,a,fusion):
    # The slotted quadrant is split into three rails. The full moving
    # stem goes down into the gap, including during reverse rotation.
    y=.486 if fusion else .488
    z=-.183 if fusion else -.167
    g=Parts()
    for x,w in ((-.051,.022),(0,.026),(.051,.022)):
        a.loft('alloy' if not fusion else 'suede',
               [[(u,.448,z-.131),(u,.448,z+.132)]+[
                   (u, y+.015+(.019 if fusion else .051)*cos(t),z+.132*sin(t))
                   for t in np.linspace(pi/2,-pi/2,19)]
                for u in (x-w*.5,x+w*.5)])
    for s in (-1,1):
        x=s*.0265
        a.box('ink',(x,.46,z),(.029,.006,.253))
        for i in range(-4,5):
            t=i*.267
            h=y+.015+(.019 if fusion else .051)*cos(t)
            a.box('ivory' if i else 'amber',(s*.051,h,z+.132*sin(t)),(.014,.002,.004))
        g.pin('rubber',x-.011,y,z,.017,.022,0)
        g.pad('alloy' if fusion else 'charcoal',(x,y+.078,z),
              (.018,.158,.042),.008,0)
        g.pad('bezel',(x,y+.098,z+.02),(.018,.068,.015),.006)
        if fusion:
            g.pad('bone',(x,y+.167,z),(.051,.048,.087),.017,0,.008)
            g.box('grey',(x,y+.173,z+.043),(.031,.004,.003))
            g.pad('charcoal',(x,y+.147,z-.032),(.031,.019,.049),.006)
        else:
            g.pin('bezel',x-.025,y+.16,z,.023,.05,0)
            g.pin('red',x+s*.024,y+.16,z,.011,s*.006,0)
            g.pad('charcoal',(x,y+.128,z+.029),(.036,.021,.051),.007,0)
            g.box('alloy',(x,y+.138,z+.041),(.029,.002,.022))
    o.joint(g,'Throttle','power',(0,y,z),(1,0,0),-.615)
    # Detented levers aft of the two engine master switches.
    for s in (-1,1):
        x=s*(.061 if fusion else .102)
        z=.105
        a.box('ink',(x,.461,z+.017),(.029,.006,.178))
        for d in (-1,1):
            a.box('suede',(x+d*.025,.47,z+.015),(.022,.031,.18))
        for i in range(5):
            a.box('ivory',(x+s*.025,.486,z-.043+i*.029),(.016,.002,.004))
        g=Parts()
        g.pin('bezel',x-.01,.483,z,.013,.02,0)
        g.pin('chrome',x,.483,z,.008,.097,1)
        g.pad('bone' if fusion else 'bezel',(x,.581,z),
              (.06,.032,.042) if s>0 else (.028,.036,.048),.011,0)
        if s>0:
            g.pad('alloy',(x,.56,z),(.043,.009,.024),.004)
        o.joint(g,'Flap' if s>0 else 'Brake','flaps' if s>0 else 'spoilers',
                (x,.483,z),(1,0,0),.65)


def _pedestal(o,k,fusion):
    a=Parts()
    width=.48 if fusion else .569
    if fusion or k=='a318':
        a.pad('edge' if fusion else 'suede',(0,.227,-.127),(width,.454,1.14),.062,1)
        a.pad('bay',(0,.45,-.122),(width-.014,.016,1.114),.044,1)
    else:
        # Full-depth wheel wells. Keep a solid base under both wheels.
        a.pad('suede',(0,.147,-.127),(width,.294,1.14),.054,1)
        for x,w,z,h in [(0,width,-.522,.35),(0,width,.217,.452),
                        (0,.138,-.175,.344),(-.196,.177,-.175,.344),(.196,.177,-.175,.344)]:
            a.pad('suede',(x,.372,z),(w,.157,h),.008,1)
            a.pad('bay',(x,.454,z),(w-.002,.008,h-.001),.005,1)
    if fusion:
        _fusion_console(a)
    else:
        _airbus_console(o,a)
    _power(o,a,fusion)
    p=Parts()
    for s in (-1,1):
        # Engine master switches
        x=.037*s
        p.pin('charcoal',x,.005,0,.016,.013)
        p.pin('chrome',x,.005,.012,.007,.035)
        p.pad('alloy',(x,.005,.043),(.026,.027,.019),.007)
        p.box('ivory',(x,.005,.053),(.014,.003,.003))
        x=s*(.169 if fusion else .194)
        if k in ('a321n','a321xlr'):
            # Later digital radio/audio fit with three radio rows, side
            # select keys and a numeric pad, unlike the paired amber windows.
            p.pad('suede',(x,.232,.002),(.164,.181,.011),.008)
            p.pad('bezel',(x,.266,.009),(.127,.079,.009),.006)
            _lines(p,x,.266,.014,.117,.069,3)
            for d in (-1,1):
                for j in range(3):
                    _key(p,x+d*.071,.243+.023*j,.008,.011,.014)
            _keypad(p,x+.041,.19,.008,3,4,.018,.017)
            _knob(p,x-.057,.192,.008,.012,'bezel')
            _keypad(p,x-.015,.192,.008,2,3,.017,.018)
        elif not fusion:
            p.pad('suede',(x,.232,.002),(.164,.181,.011),.008)
            for d in (-1,1):
                p.box('ink',(x+d*.04,.293,.009),(.068,.029,.006))
                _digits(p,x+d*.04,.293,.012,'12150' if d>0 else '12800',.012)
            _keypad(p,x-.024,.23,.008,4,3,.025,.021)
            _knob(p,x+.052,.231,.008,.016)
            for j in range(6):
                _knob(p,x-.065+.026*j,.17,.007,.008,'bezel')
        v=.006 if fusion else .075
        p.pad('alloy',(x,v,.002),(.128 if fusion else .164,.123,.011),.007)
        for i in range(2):
            for j in range(5):
                _knob(p,x+(j-2)*.022,v-.04+i*.039,.008,.008,'bezel')
        for j in range(5):
            _key(p,x+(j-2)*.022,v+.041,.008,.018,.014,'grey')
        p.pad('suede',(x,-.222,.001),(.129,.235,.013),.011)
        _keypad(p,x,-.191,.008,5,3,.022,.021)
        for j in range(3):
            _knob(p,x-.041+j*.041,-.265,.007,.012,'grey')
    _knob(p,0,-.015,0,.012)
    p.pad('alloy',(0,-.284,0),(.185,.151,.011),.007)
    _keypad(p,-.04,-.284,.006,3,4,.023,.024)
    _knob(p,.053,-.269,.006,.024,'bezel')
    p.pad('grey',(.053,-.27,.038),(.069,.018,.02),.006)
    _place(a,p,.458,0,-pi/2)
    if fusion:
        for s in (-1,1):
            a.pad('charcoal',(s*.094,.478,.394),(.07,.062,.063),.021,1)
        a.pad('alloy',(0,.516,.394),(.234,.047,.055),.019,1)
        if k=='cs300':
            a.pad('shell',(0,.417,.433),(.31,.137,.105),.03,1)
            a.line('rubber',.006,*[(.118+.01*cos(v),.477+.009*sin(v),.404+.0015*v)
                                   for v in np.linspace(0,9*pi,59)])
    elif k=='a320n':
        # Spring clip and a plain flight strip on the aft shelf.
        a.box('ivory',(.179,.47,.381),(.136,.005,.115))
        a.box('chrome',(.179,.477,.333),(.061,.009,.016))
        for j in range(4):
            a.box('grey',(.169,.474,.361+.014*j),(.094,.002,.003))
    o.save(a,'Pedestal')


def _rocker(o,p,s,x,z,h):
    # A pair of cheeks support the axle across a slot. These two enlarged
    # switches belong to the exhibit, not to the aircraft's electrical logic.
    for d in (-1,1):
        p.pad('bezel',(x+d*.022,z,.026),(.009,.046,.041),.004,0)
    g=Parts()
    y=h-.035
    g.pin('alloy',x-.017,y,z,.007,.034,0)
    g.pin('chrome',x,y,z,.006,-.031,1)
    g.pad('red' if s<0 else 'lamp',(x,y-.04,z),(.033,.028,.029),.007,0)
    o.joint(g,'Display power' if s<0 else 'Cabin light','display' if s<0 else 'light',
            (x,y,z),(1,0,0),-.55)


def _overhead(o,fusion):
    a,p=Parts(),Parts()
    width=.617 if fusion else .724
    h=1.693 if fusion else 1.71
    a.pad('edge' if fusion else 'charcoal',(0,(h+1.86)/2,-.107),
          (width+.061,1.86-h,1.195),.081,1,.02)
    for s in (-1,1):
        x=s*(width*.5+.052)
        if fusion:
            a.line('alloy',.017,(x-s*.039,1.775,.16),(x,1.713,.143),
                   (x,1.713,.387),(x-s*.04,1.772,.402))
        else:
            a.pad('charcoal',(s*.551,1.814,-.276),(.285,.077,.562),.029,1)
            a.pin('grey',s*.55,1.78,-.196,.053,-.016,1)
            a.pin('cream',s*.55,1.765,-.196,.041,-.006,1)
        a.line('rubber',.011,(0,1.694,-.77),(s*.6,1.693,-.696),
               (s*.826,1.669,-.437),(s*1.048,1.672,.353))
    if fusion:
        # Outer annunciator banks and chunky guarded centre selectors.
        for row in range(6):
            z=-.526+row*.162
            for s in (-1,1):
                x=s*.143
                p.pad('alloy',(x,z,0),(.28,.157,.018),.01)
                for j in range(5):
                    u=s*(.031+.055*j)
                    _key(p,u,z+.048,.009,.035,.028,
                         'red' if row==5 and j==1 else 'fog')
                    if row==2 and j==2:
                        _rocker(o,p,s,u,z-.021,h)
                    elif j==4 or row==5:
                        _key(p,u,z-.027,.009,.034,.038,'amber' if j==4 and row==3 else 'grey')
                    else:
                        _knob(p,u,z-.025,.008,.013)
                        p.pad('grey',(u,z-.025,.033),(.009,.037,.023),.004)
                    p.box('ivory',(u,z+.016,.01),(.026,.002,.002))
        for i in range(15):
            x=(i-7)*.034
            p.pin('bezel',x,-.625,0,.012,.011)
            p.pin('chrome',x,-.625,.01,.005,.021)
    else:
        # Split out the two narrow overhead strips. Engine/APU fire guards
        # are aft, the light switches are at the forward edge.
        for s in (-1,1):
            for row in range(5):
                z=-.492+.188*row
                x=.273*s
                p.pad('suede',(x,z,0),(.144,.182,.017),.007)
                for i in range(3):
                    for j in range(3):
                        u=x+.041*(i-1)
                        v=z+.048*(j-1)
                        if i==1 and j==1 and row%2:
                            _knob(p,u,v,.008,.013)
                        else:
                            _key(p,u,v,.008,.03,.028,'green' if j==0 and not i else 'grey')
        for row in range(7):
            z=-.539+.135*row
            p.pad('suede',(0,z,0),(.392,.131,.017),.009)
            for i in range(9):
                x=(i-4)*.041
                if row==2 and i in (1,7):
                    _rocker(o,p,-1 if i==1 else 1,x,z,h)
                    continue
                if row==6 and i in (1,4,7):
                    p.pad('red',(x,z,.017),(.054,.061,.027),.007)
                    p.box('cream',(x,z,.031),(.029,.004,.002))
                elif row==0 or (row==1 and i%2==0):
                    p.pin('bezel',x,z,.008,.012,.007)
                    p.pin('chrome',x,z,.014,.005,.028)
                    p.pin('grey',x,z,.037,.007,.011)
                elif row==3 and i in (1,4,7):
                    _knob(p,x,z,.008,.015)
                elif row!=6:
                    for d in (-1,1):
                        _key(p,x,z+d*.026,.008,.026,.032,
                             'cyan' if d==1 and i in (0,8) else 'grey')
                p.box('ivory',(x,z+.052,.009),(.023,.003,.002))
        for x in (-.193,.193):
            p.box('fog',(x,-.14,.009),(.002,.834,.002))
    _place(a,p,h,0,pi/2)
    o.save(a,'Overhead')


def build(o,k):
    """Populate just the flight compartment of the combined interior."""
    if k not in (*_FUSION,'a318','a319',*_ROUND,*_NEO):
        raise KeyError(k)
    fusion=k in _FUSION
    _shell(o,fusion)
    _stations(o,fusion)
    _instruments(o,k,fusion)
    _pedestal(o,k,fusion)
    _overhead(o,fusion)
    o.view([0,1.337,.733],[0,.872,-.669],72)
    for s in (-1,1):
        x=s*(.545 if fusion else .571)
        o.view([x,1.235,.279],[x,.841,-.641],80)
    o.view([0,1.231,.546],[0,.486,-.13],65)
    o.view([0,1.039,.298],[0,1.709,-.146],79)
    if fusion:
        return dict(suite='Pro Line Fusion',deck='A220',stick=True,engines=2)
    return dict(suite='EFIS / ECAM',
                deck='A320neo' if k in _NEO else 'A320ceo',stick=True,engines=2)
