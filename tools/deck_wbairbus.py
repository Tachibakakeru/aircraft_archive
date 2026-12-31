"""A330 and A340 flight decks. +Y up and -Z forward, in metres.

See models/blender/deck-wbairbus.md for individual reference ships.
Only small geometry primitives are shared with the single-aisle decks.
"""
from math import cos, sin, pi, tau, radians

import numpy as np

from executive_interiors import Parts, arc
from deck_airbus import (_place, _profile, _display, _lines, _digits, _key,
                         _keypad, _knob, _ring)


TYPES = {'a332': 'A330-200', 'a333': 'A330-300', 'a338': 'A330-800',
         'a339': 'A330-900', 'a343': 'A340-300', 'a346': 'A340-600'}
EARLY = ('a332', 'a343')
NEO = ('a338', 'a339')
SIDES = (-1, 1)


def _shell(o, k):
    a = Parts()
    # Six open lights. The side windows rise again aft of the slider.
    for s in SIDES:
        foot = [(0,1.17,-1.497),(.976*s,1.109,-1.071),
                (1.306*s,.982,-.046),(1.413*s,1.048,.907)]
        crown = [(0,1.752,-1.032),(.866*s,1.707,-.716),
                 (1.192*s,1.692,.034),(1.286*s,1.679,.872)]
        for i,(p,q) in enumerate(zip(foot,crown)):
            if i or s>0:
                r = (.042,.061,.038,.062)[i]
                a.rod('rubber',p,q,r,16)
                shift = (-s*.025 if i else 0,0,.031 if i<2 else .005)
                a.rod('alloy',np.add(p,shift),np.add(q,shift),r*.89,16)
            if not i:
                continue
            for edge in (foot,crown):
                a.rod('rubber',edge[i-1],edge[i],.032,14)
            # Offset the forward wall in Z so it also closes at the centre post.
            dx,dz = (0,-.051) if i==1 else (.053*s,0)
            a.loft('suede', [[(x+dx,0,z+dz),(x+dx,y,z+dz),(x,y,z),
                              (x-dx*.7,y-.089,z-dz*.7),(x,0,z)]
                             for x,y,z in foot[i-1:i+1]])
            a.loft('alloy', [[(x+dx,y,z+dz),(x+dx,1.983,z+dz),
                              (x-dx,1.983,z-dz),(x-dx, y+.041,z-dz),(x,y,z)]
                             for x,y,z in crown[i-1:i+1]])
        a.loft('charcoal',[[(0,-.038,z),(x,-.038,z),(x,0,z),(0,0,z)]
                           for x,_,z in foot[1:]+[(1.413*s,0,1.817)]])
        a.loft('shell',[[(0,1.937,z),(x,1.937,z),(x,1.986,z),(0,1.986,z)]
                        for x,_,z in crown[1:]+[(1.286*s,0,1.817)]])
        for row,y,dy,mat in ((foot,0,-.038,'charcoal'),(crown,1.937,.049,'shell')):
            a.loft(mat,[[(0,h,row[0][2]),(row[1][0],h,row[1][2]),(0,h,row[1][2])]
                        for h in (y,y+dy)])
        a.loft('alloy',[[(s*1.389,0,b),(s*1.463,0,b),(s*1.463,1.05,b),
                         (s*1.327,1.97,t),(s*1.249,1.97,t),(s*1.38,1.033,b)]
                        for b,t in ((.907,.872),(1.817,1.817))])
        # Wipers, sliding window rail, latch and stowage.
        a.line('charcoal',.011,(s*.916,1.08,-1.092),(s*.659,1.16,-1.219),
               (s*.401,1.189,-1.33))
        a.rod('rubber',(s*.121,1.218,-1.452),(s*.737,1.157,-1.184),.014)
        a.rod('chrome',(s*1.257,.986,-.04),(s*1.36,1.045,.88),.013)
        a.line('bay',.015,(s*1.263,.98,-.086),(s*1.215,1.041,-.071),
               (s*1.23,1.05,.092),(s*1.286,.986,.127))
        a.pad('bay',(s*1.236,.691,.784),(.251,.388,.5),.052,1)
        a.pad('ink',(s*1.236,.887,.784),(.192,.009,.44),.027,1)
        a.pad('charcoal',(s*.748,1.912,.053),(.314,.069,.678),.064,1)
        a.pad('cream',(s*.748,1.874,.053),(.263,.014,.591),.041,1)
        # Stowed visors, except the sunlit Entebbe example.
        if k=='a338':
            a.loft('honey',[[(x*s,y,z+d) for x,y,z in
                    ((.149,1.708,-.935),(.799,1.668,-.702),
                     (.765,1.545,-.704),(.166,1.55,-.918))] for d in (0,.009)])
            a.rod('bay',(s*.424,1.811,-.854),(s*.423,1.68,-.832),.011)
        else:
            a.pad('suede',(s*.626,1.781,-.596),(.454,.032,.19),.023,1)
            a.rod('bay',(s*.533,1.78,-.678),(s*.533,1.813,-.801),.012)
    a.pad('suede',(0,.956,1.821),(2.802,1.976,.082),.14)
    a.pad('charcoal',(0,.928,1.767),(.79,1.855,.05),.049)
    a.pad('alloy',(0,.927,1.736),(.737,1.817,.024),.043)
    a.pad('chrome',(.244,.95,1.701),(.159,.033,.061),.012)
    a.pad('bay',(0,.525,-.972),(1.906,1.054,.152),.061)
    if k=='a338':
        for s in SIDES:
            a.loft('honey',[[(x*s,y,z+d) for x,y,z in
                    ((.005,1.724,-.977),(.127,1.712,-.931),
                     (.124,1.548,-.944),(.005,1.553,-.988))] for d in (0,.009)])
        a.pad('bay',(0,1.714,-.967),(.08,.048,.045),.009)
    o.save(a,'Flight shell')


def _seat(o, a, x, s, k):
    # Rail carriage, head restraint, sprung backrest, lumbar roll and lap belt.
    cloth = 'suede' if k in EARLY else 'ash'
    for d in SIDES:
        a.pad('alloy',(x+d*.169,.019,.524),(.048,.039,1.223),.019,1)
        a.box('rubber',(x+d*.169,.04,.524),(.016,.004,1.167))
    a.pad('bay',(x,.193,.397),(.405,.317,.392),.048,1)
    a.pad('charcoal',(x,.371,.386),(.475,.106,.526),.044,1)
    a.pad(cloth,(x,.46,.362),(.484,.124,.528),.072,1,.027)
    if k in ('a333','a339','a343'):
        for j in range(-9,10):
            a.box('alloy',(x+j*.023,.522,.36),(.0015,.001,.456))
    _profile(a,'charcoal',x,.572,[(.408,.441,.142,.041,0,0),
             (.735,.487,.15,.061,0,.041),(1.1,.463,.15,.05,0,.116),
             (1.163,.355,.101,.041,0,.126)])
    _profile(a,cloth,x,.506,[(.484,.412,.093,.04,0,0),(.641,.443,.162,.07,0,.022),
             (.832,.446,.112,.043,0,.059),(1.122,.406,.133,.06,0,.121)])
    a.pad('bay',(x,.912,.757),(.344,.366,.069),.041)
    a.box('red',(x,1.028,.794),(.111,.034,.007))
    for d in SIDES:
        u = x+.249*d
        a.pin('alloy',x+.193*d,.659,.559,.052,.089*d,0)
        a.pad('charcoal',(u,.656,.365),(.057,.07,.432),.018,0)
        a.pad('suede',(u,.706,.353),(.078,.063,.461),.024,1,.012)
        a.rod('grey',(x+.178*d,.529,.484),(x+.043*d,.53,.298),.014)
        a.pin('alloy',x+d*.115,1.121,.681,.012,.113,1)
    a.pad('chrome',(x,.533,.302),(.084,.026,.066),.009,1)
    a.pad('fog' if k in ('a332','a333','a338') else cloth,
          (x,1.257,.687),(.445,.222,.184),.069,2,.032)
    # Pedal reach adjuster between two separate rudder/toe-brake hangers.
    a.pad('bay',(x,.309,-.709),(.119,.611,.329),.046)
    a.pad('alloy',(x,.31,-.539),(.116,.559,.05),.019)
    a.box('charcoal',(x,.293,-.511),(.014,.428,.009))
    a.pin('bezel',x,.484,-.52,.045,.031)
    a.pad('chrome',(x,.484,-.478),(.018,.074,.029),.009)
    for d in SIDES:
        u = x+d*.124
        a.pad('rubber',(u,.012,-.49),(.125,.023,.548),.019,1)
        fixed,a=a,Parts()
        a.line('alloy',.022,(u,.537,-.741),(u,.292,-.659),(u,.181,-.565))
        a.loft('charcoal',[[(v,h,z) for h,z in
                ((.092,-.571),(.292,-.638),(.303,-.59),(.103,-.524))]
                for v in (u-.057,u+.057)])
        for j in range(8):
            a.box('grey',(u,.117+j*.024,-.526-j*.008),(.095,.009,.014))
        a.pin('rubber',u-.059,.281,-.585,.013,.118,0)
        if k in ('a333','a339'):
            a.pin('alloy',u-.058,.299,-.611,.012,.116,0)
            a.pin('charcoal',u,.298,-.599,.009,.012)
        o.pedal(a,x,d,(u,.537,-.741),-.105)
        a=fixed
    a.pin('bay',x+s*.221,.367,.204,.042,s*.045,0)


def _stations(o, k):
    a = Parts()
    for s in SIDES:
        _seat(o,a,.639*s,s,k)
        x,z = s*1.035,-.121
        a.pad('suede',(1.116*s,.318,.048),(.366,.63,1.068),.064,1)
        a.pad('alloy',(1.111*s,.624,.041),(.347,.058,1.033),.046,1)
        a.pad('bay',(x,.658,z),(.186,.015,.195),.04,1)
        # Square accordion dust boot around the recessed universal joint.
        for j in range(4):
            w = .175-j*.017
            # A loop closes on its first ring, so loft cannot infer its
            # direction. XZ rings must face up for the ascending outer wall.
            a.loft('fog' if k in NEO else 'suede',
                   [[(x+u,.67+.012*j+dh,z+v) for u,v in arc(w-b,w-b,.027,4)][::-1]
                    for b,dh in ((.014,-.006),(0,0),(.014,.006),(.047,.006),
                                 (.047,-.006),(.014,-.006))],False)
        g = Parts()
        _profile(g,'charcoal',x,z,[(.676,.031,.033,.015,0,0),(.699,.055,.055,.026,0,0),
                 (.735,.043,.048,.02,0,0),(.759,.054,.067,.021,0,.004),
                 (.819,.048,.055,.022,-s*.01,-.008),(.857,.072,.086,.028,-s*.019,-.009),
                 (.878,.064,.062,.028,-s*.021,-.004),(.885,.037,.043,.016,-s*.023,0)])
        g.pad('bezel',(x-.021*s,.856,z+.03),(.059,.044,.016),.013)
        g.pin('red',x-.033*s,.858,z+.036,.01,.008)
        g.pin('grey',x-.009*s,.863,z+.036,.007,.007)
        g.pad('rubber',(x-.011*s,.822,z-.04),(.026,.039,.016),.007)
        o.joint(g,'Captain' if s<0 else 'First officer','ailerons',
                (x,.699,z),(0,0,1),-.301)
        o.rig[-1]['pitch'] = .254
        # Nosewheel tiller and recessed cup holder.
        a.pin('bay',x,.649,-.363,.065,.025,1)
        grip=Parts()
        grip.line('charcoal',.017,(x,.67,-.363),(x,.733,-.363),
               (x-.063*s,.766,-.333),(x-.062*s,.822,-.333))
        o.joint(grip,('Captain tiller' if s<0 else 'First officer tiller'),'steer',(x,.674,-.363),(0,1,0),1.23)
        a.pin('bezel',s*1.081,.651,.35,.073,.008,1)
        _ring(a,'chrome',(s*1.081,.66,.35),.068,.062,.006,1)
        if k=='a338' or (k=='a346' and s>0):
            a.line('bay',.014,(1.235*s,.975,-.16),(1.145*s,1.028,-.158),
                   (1.142*s,.945,-.276))
            a.pad('charcoal',(1.144*s,.931,-.276),(.036,.219,.289),.022,0)
            a.pad('ink',(1.124*s,.931,-.276),(.006,.192,.255),.012,0)
            for v in (-.379,-.166):
                a.pin('chrome',s*1.147,.932,v,.012,-s*.032,0)
    o.save(a,'Crew stations')


def _equipment(o,k):
    """Work lights, window hardware and the equipment seen on the reference ship."""
    a=Parts()
    for sign in SIDES:
        # Overhead reading-light body with tilting lens and concentric gimbal.
        x=sign*1.025
        a.pad('alloy',(x,1.867,.104),(.224,.161,.296),.052,0)
        a.pin('charcoal',x,1.791,.104,.072,-.016,1)
        _ring(a,'grey',(x,1.774,.104),.064,.046,.011,1)
        a.rod('bezel',(x,1.785,.104),(x-sign*.016,1.745,.076),.043,18)
        a.rod('cream',(x-sign*.016,1.745,.076),(x-sign*.018,1.74,.072),.031,18)
        # A top carriage rolls in the channel above the opening sash.
        a.rod('ash',(sign*1.159,1.703,.031),(sign*1.254,1.691,.811),.014)
        for t in (.093,.73):
            u=sign*(1.155+.122*t)
            a.pad('bay',(u,1.694,t),(.067,.055,.076),.015,0)
            a.pin('chrome',u,1.687,t,.013,-sign*.041,0)
        # Armrest adjustment wheel, indexing collar and belt tongue.
        c=sign*.639
        a.pin('charcoal',c+sign*.282,.659,.559,.041,sign*.016,0)
        a.pin('alloy',c+sign*.298,.659,.559,.021,sign*.008,0)
        for j in range(10):
            t=j*tau/10
            a.pin('grey',c+sign*.295,.659+.031*sin(t),.559+.031*cos(t),.004,sign*.005,0)
        a.box('rubber',(c,.547,.296),(.051,.004,.026))
        a.box('alloy',(c,.551,.299),(.035,.005,.016))
        if k=='a338' or (o.id=='a346' and sign>0):
            # Knuckle and clamping jaws of the window tablet cradle.
            a.pin('charcoal',1.166*sign,.981,-.178,.034,-sign*.04,0)
            a.pin('chrome',1.126*sign,.981,-.178,.015,-sign*.007,0)
            for h in (-1,1):
                a.pad('bay',(1.143*sign,.931+h*.108,-.27),(.058,.019,.101),.008)
                a.pad('rubber',(1.115*sign,.931+h*.099,-.27),(.012,.022,.094),.005)
        if k in ('a333','a339'):
            # Fork and stops around the pedal reach hand crank.
            a.pin('chrome',c,.515,-.468,.01,.033)
            a.pin('charcoal',c,.515,-.439,.014,.019)
            for i in range(8):
                a.box('ivory',(c+.026,.366+i*.011,-.511),(.016,.003,.004))
    if k=='a332':
        # EI-DAA, headsets hung from hooks above the side windows.
        for sign in SIDES:
            x=sign*1.124
            a.line('alloy',.009,(x,1.812,.272),(x,1.702,.267),(x-sign*.047,1.688,.267),
                   (x-sign*.063,1.709,.267))
            u=x-sign*.04
            band=[(u,1.593+.112*sin(t),.267+.099*cos(t)) for t in np.linspace(0,pi,19)]
            a.line('charcoal',.01,*band)
            for d in SIDES:
                v=.267+.09*d
                a.rod('alloy',(u,1.595,.267+.099*d),(u,1.539,v),.007)
                a.pad('charcoal',(u,1.527,v),(.075,.115,.041),.032)
                a.pad('rubber',(u,1.527,v-d*.026),(.068,.103,.023),.03)
            a.line('charcoal',.004,(u,1.49,.353),(1.154*sign,1.243,.482),
                   (1.248*sign,.965,.549),(1.211*sign,.88,.674))
    if k in ('a332','a343','a338'):
        x=-.603 if k=='a343' else .603
        a.box('fog',(x,.728,-.46),(.205,.002,.232))
        a.box('skytrim' if k=='a332' else 'bone',(x,.73,-.46),(.195,.002,.227))
        for j in range(8):
            a.box('grey',(x-.031,.732,-.54+.017*j),(.095 if j%3 else .123,.0015,.0025))
    o.save(a,'Flight desk and side equipment')


def _gauge(a,x,y,r,kind):
    z = -.695
    a.pad('alloy',(x,y,z-.014),(2.19*r,2.19*r,.03),.009)
    a.rod('charcoal',(x,y,z),(x,y,z+.01),r,32)
    _ring(a,'chrome',(x,y,z+.011),r,r*.925,.004,2)
    if kind=='att':
        for d,m in ((1,'blue'),(-1,'honey')):
            a.loft(m,[[(x+r*.86*cos(t),y+d*r*.86*sin(t),h)
                       for t in np.linspace(0,pi,21)] for h in (z+.01,z+.012)])
        for j in range(-2,3):
            a.box('ivory',(x,y+.18*r*j,z+.013),(r*(.45 if j else 1.64),.0015,.002))
        a.line('amber',.0019,(x-.018,y,z+.015),(x-.009,y,z+.015),
               (x,y-.006,z+.015),(x+.009,y,z+.015),(x+.018,y,z+.015))
        return
    for j in range(32):
        t = j*tau/32
        a.rod('ivory',(x+r*.884*cos(t),y+r*.884*sin(t),z+.011),
              (x+r*(.67 if j%4==0 else .795)*cos(t),
               y+r*(.67 if j%4==0 else .795)*sin(t),z+.011),.00095,5)
    if kind=='brake':
        for u,v,t in ((-.38,-.28,2.1),(.38,-.28,1.12),(0,.32,.37)):
            a.rod('cream',(x+r*u,y+r*v,z+.012),
                  (x+r*(u+.43*cos(t)),y+r*(v+.43*sin(t)),z+.012),.0016)
    else:
        for j,t in enumerate({'ias':(3.51,), 'alt':(1.65,.37), 'rmi':(2.24,.58)}[kind]):
            length = -.68 if kind=='rmi' else -.11
            a.rod('amber' if j else 'ivory',(x+length*r*cos(t),y+length*r*sin(t),z+.012),
                  (x+.78*r*cos(t),y+.78*r*sin(t),z+.012),.0016)
        a.pin('grey',x,y,z+.012,.004,.003)


def _shield(o,panel):
    # Broad flush FCU flanked by EFIS selectors and tapering annunciator bays.
    a = Parts()
    rise = .031
    for s in SIDES:
        row = [(0,1.177,-.528),(.445,1.167,-.528),(.773,1.13,-.558),
               (.961,1.105,-.604),(1.064,1.079,-.711)]
        a.loft('suede',[[(s*x,1.009,-.991),(s*x,1.009,z),
                         (s*x,y,z),(s*x,y,-.991)] for x,y,z in row])
        a.loft('charcoal',[[(s*x,y+dy,z+dz) for dy,dz in
                  ((-.021,-.313),(-.021,.003),(-.012,.017),(.005,.017),
                   (.013,.001),(.013,-.313))] for x,y,z in row])
        a.pad('alloy',(s*.321,1.084,-.522),(.232,.132,.021),.006)
        for j in range(5):
            _key(a,s*(.223+.035*j),1.13,-.51,.029,.018)
        a.box('ink',(s*.392,1.13,-.507),(.067,.024,.008))
        _digits(a,s*.392,1.13,-.502,'1013',.014)
        for x in (.247,.317,.395):
            _knob(a,s*x,1.082,-.512,.017)
            for j in (-1,1):
                _key(a,s*x+.014*j,1.04,-.512,.025,.017,'grey')
        for x,z in ((.489,-.531),(.572,-.539),(.739,-.555)):
            for j in (-1,1):
                _key(a,s*x,1.069+.021*j,z,.032,.029,
                     'red' if x==.572 and j>0 else 'grey')
        _knob(a,s*.532,1.069,-.535,.011,'charcoal')
        a.pad('cream',(s*.724,1.005,-.613),(.122,.012,.055),.005,1)
    a.pad('alloy',(0,1.088,-.522),(.403,.142,.021),.009)
    _display(o,panel,'mcp',0,1.133+rise,-.487,.349,.023)
    for x in (-.157,-.086,.074,.162):
        _knob(a,x,1.072,-.512,.019)
        a.box('ivory',(x,1.102,-.509),(.033,.002,.002))
    for i in SIDES:
        for j in SIDES:
            _key(a,i*.019,1.07+.019*j,-.511,.031,.029,'grey')
    _key(a,0,1.03,-.511,.056,.013)
    _place(panel,a,rise,0,0)
    panel.pad('charcoal',(0,1.016,-.836),(1.994,.067,.244),.018)


def _instruments(o,k,engines):
    a = Parts()
    a.pad('alloy',(0,.821,-.821),(2.022,.382,.214),.058)
    a.pad('alloy',(0,.708,-.807),(.625,.62,.193),.032)
    # The lower of two 'eng' panels is the system display in executive.js.
    for y in (.895,.668):
        _display(o,a,'eng',0,y,-.684,.19,.188)
    a.pad('suede',(0,.783,-.675),(.216,.009,.043),.004,1)
    for s in SIDES:
        for u,kind in ((.448,'nav'),(.686,'pfd')):
            x = s*u
            a.pad('suede',(x,.88,-.707),(.235,.246,.028),.014)
            if k in EARLY:
                a.pad('charcoal',(x,.88,-.692),(.227,.227,.027),.033)
                _display(o,a,kind,x,.88,-.659,.186,.184)
            else:
                _display(o,a,kind,x,.88,-.668,.201,.195)
                a.box('grey',(x,.758,-.678),(.198,.006,.021))
            a.pin('bezel',x+s*.105,.775,-.667,.004,.005)
        # Outboard speaker, air nozzle, brightness knobs, stowed sliding table.
        x = .892*s
        a.pin('suede',x,.85,-.72,.071,.018)
        for j in range(-6,7):
            a.box('bay',(x,.85+j*.009,-.701),(.117-.0019*j*j,.003,.004))
        a.pad('bay',(x,.957,-.713),(.117,.051,.026),.013)
        _key(a,x,.957,-.699,.043,.024,'grey')
        a.pad('suede',(s*1.011,.814,-.698),(.114,.365,.24),.041,0)
        for j in range(3):
            _knob(a,1.011*s,.84+.053*j,-.579,.015)
        a.pin('charcoal',1.011*s,.727,-.58,.046,.009)
        _ring(a,'alloy',(1.011*s,.727,-.57),.045,.035,.008,2)
        x = .603*s
        a.pad('charcoal',(x,.704,-.689),(.472,.077,.08),.013)
        a.pad('alloy',(x,.696,-.642),(.349,.046,.047),.009)
        a.pad('chrome',(x,.694,-.616),(.124,.022,.026),.008)
        # Different work-table and documentation fits on the sample ships.
        # Keep the common four-engine controls regardless of table position.
        if (o.id in ('a343','a345') and s<0) or (k in ('a332','a338') and s>0):
            a.pad('charcoal',(x,.702,-.476),(.397,.019,.362),.019,1)
            a.pad('alloy',(x,.719,-.48),(.308,.016,.319),.013,1)
            a.pad('chrome',(x,.73,-.603),(.119,.012,.029),.004,1)
        # Paired data link displays with vertical line-select keys.
        x = .212*s
        a.pad('suede',(x,.541,-.702),(.174,.092,.022),.008)
        if k in NEO:
            _lines(a,x,.541,-.688,.115,.073,5)
        else:
            a.box('ink',(x,.541,-.688),(.115,.073,.006))
        for d in SIDES:
            for i in range(5):
                _key(a,x+d*.073,.511+.015*i,-.692,.017,.012)
    if k in EARLY:
        _gauge(a,-.275,.955,.038,'ias')
        _gauge(a,-.275,.866,.038,'alt')
        _gauge(a,-.176,.922,.048,'att')
    else:
        _display(o,a,'standby',-.181,.92,-.676,.082,.081)
        _knob(a,-.136,.866,-.689,.007)
    if k not in NEO:
        _gauge(a,-.18,.798,.051,'rmi')
    for j in range(2):
        _key(a,-.271,.75+.041*j,-.706,.041,.033,'grey')
        _knob(a,-.272,.612+.065*j,-.709,.017)
    a.pad('charcoal',(-.18,.648,-.701),(.099,.118,.027),.019)
    for j,digits in enumerate(('0130','1248','0000')):
        _digits(a,-.18,.621+.028*j,-.686,digits,.013)
    # Four-engine aircraft also have a centre main gear indication.
    a.pad('suede',(.201,.929,-.701),(.158,.144,.024),.012)
    # Single nose, paired main and centre gear where installed.
    for dx,yy in [(0,.973)]+[(i,.934) for i in ((-1,0,1) if engines==4 else (-.5,.5))]:
        a.pad('ink',(.201+dx*.045,yy,-.689),(.036,.031,.008),.003)
    for j in range(3):
        _key(a,.155+.046*j,.888,-.689,.038,.024,'grey')
    _gauge(a,.251,.747,.041,'brake')
    _key(a,.251,.83,-.702,.045,.033)
    a.pad('charcoal',(.211,.633,-.697),(.164,.047,.029),.006)
    for j in range(9):
        x = .15+j*.014
        a.rod('amber',(x,.619,-.682),(x+.012,.647,-.682),.004,5)
    _shield(o,a)
    o.save(a,'Flight instruments')


def _mcdu(p,x,y):
    p.pad('alloy',(x,y,.003),(.176,.296,.013),.011)
    p.pad('charcoal',(x,y+.084,.012),(.132,.111,.008),.008)
    _lines(p,x,y+.084,.017,.117,.096,9)
    for s in SIDES:
        for j in range(6):
            _key(p,x+s*.077,y+.04+j*.017,.009,.014,.012)
    _keypad(p,x,y+.006,.01,6,2,.026,.017)
    _keypad(p,x+.031,y-.075,.01,5,6,.019,.019)
    for j in range(4):
        for i in range(3):
            p.pin('charcoal',x-.073+i*.02,y-.126+.023*j,.009,.008,.008)


def _quadrant(o,a,n):
    # The lever bodies run in separate slots between arched ribs. Four narrow
    # handles on the A340 in place of the two wider A330 grip halves.
    z,h = -.167,.51
    step = .044 if n==4 else .067
    g = Parts()
    for i in range(n+1):
        x = (i-n/2)*step
        a.loft('suede',[[(u,.479,z-.131),(u,.479,z+.131)]+
                         [(u,h+.053*cos(t),z+.131*sin(t))
                          for t in np.linspace(pi/2,-pi/2,19)]
                         for u in (x-.006,x+.006)])
    for i in range(n):
        x = (i-(n-1)*.5)*step
        w = step-.022
        a.box('ink',(x,.482,z),(step-.013,.004,.248))
        g.pin('rubber',x-w/2,h,z,.017,w,0)
        g.pad('charcoal',(x,h+.077,z),(w,.157,.047),.009,0)
        g.pin('bezel',x-step*.47,h+.169,z,.024,step*.94,0)
        # Finger moulding aft. Reverse handles and the detent index are
        # installed as separate moving assemblies in thrust_wide.
        g.pad('rubber',(x,h+.129,z+.029),(step*.81,.024,.046),.008,0)
        if n==4:
            _digits(g,x,h+.09,z+.024,str(i+1),.012)
        if i in (0,n-1):
            d = -1 if i==0 else 1
            g.pin('red',x+d*step*.46,h+.169,z,.011,d*.006,0)
        # Engine master with a pull-up cap and individual guard plates.
        u = x*1.16
        a.box('charcoal',(u,.488,.022),(.03,.014,.063))
        a.pin('chrome',u,.494,.021,.006,.037,1)
        a.pad('bezel',(u,.53,.021),(.033,.025,.032),.006)
        _digits(a,u,.53,.038,str(i+1),.012)
    # Rest pose is the aft end of the arc, not its vertical midpoint.
    for verts,_ in g.groups.values():
        verts[:]=[(x,h+(y-h)*cos(.42)-(v-z)*sin(.42),
                   z+(y-h)*sin(.42)+(v-z)*cos(.42)) for x,y,v in verts]
    o.joint(g,'Throttle','power',(0,h,z),(1,0,0),-radians(55))
    for s in SIDES:
        x = s*(.126 if n==4 else .104)
        fixed,a=a,Parts()
        a.pin('alloy',x-.013,.455,z,.117,.026,0)
        _ring(a,'bezel',(x,.455,z),.141,.111,.029,0)
        for j in range(8):
            t = j*pi/4
            a.loft('ivory',[[(x+d,.455+r*cos(b),z+r*sin(b)) for r,d in
                     ((.138,-.011),(.143,-.011),(.143,.011),(.138,.011))]
                     for b in np.linspace(t-.114,t+.114,7)])
        o.joint(a,'Port trim wheel' if s<0 else 'Starboard trim wheel','trim',(x,.455,z),(1,0,0),-2.64)
        a=fixed
        a.box('alloy',(s*.145,.508,.023),(.008,.056,.077))
        x = s*.164
        v = .142
        a.box('ink',(x,.484,v+.019),(.031,.007,.176))
        for d in SIDES:
            a.box('alloy',(x+.027*d,.493,v+.019),(.023,.025,.177))
        for j in range(5 if s>0 else 3):
            a.box('ivory',(x+.028*s,.508,v-.042+j*(.03 if s>0 else .06)),(.017,.004,.005))
        g = Parts()
        g.pin('bezel',x-.011,.509,v,.014,.022,0)
        g.pin('chrome',x,.509,v,.008,.099,1)
        if s>0:
            g.pad('bezel',(x,.61,v),(.066,.026,.045),.012,0)
            g.pad('charcoal',(x,.582,v),(.046,.011,.033),.005,0)
        else:
            _profile(g,'bezel',x,v,[(.576,.023,.025,.01,0,0),(.615,.039,.047,.015,0,0),
                                     (.624,.032,.041,.014,0,0)])
        o.joint(g,'Flap' if s>0 else 'Brake','flaps' if s>0 else 'spoilers',
                (x,.509,v),(1,0,0),.649)


def _pedestal(o,k,n):
    a,p = Parts(),Parts()
    # Keep two real 40 mm recesses clear down to the bottom of each disc.
    a.pad('suede',(0,.146,-.015),(.614,.292,1.329),.051,1)
    t=.126 if n==4 else .104
    for x,w,v,h in [(0,.614,-.504,.35),(0,.614,.322,.655),
                    (0,2*t-.04,-.167,.322)]+[(s*(.327+t)/2,.287-t,-.167,.322) for s in SIDES]:
        a.pad('suede',(x,.383,v),(w,.182,h),.006,1)
        a.pad('bay',(x,.474,v),(w-.002,.012,h-.001),.006,1)
    a.pad('alloy',(0,.49,.635),(.612,.04,.03),.011,0)
    # Raised front pair and central ECAM control panel.
    p.pad('bay',(0,0,-.034),(.6,.316,.07),.014)
    for s in SIDES:
        _mcdu(p,s*.207,0)
    p.pad('alloy',(0,.005,.003),(.224,.294,.012),.009)
    for j in range(4):
        _knob(p,(j-1.5)*.051,.103,.009,.015)
    _keypad(p,0,.016,.01,6,3,.032,.024)
    for j in range(3):
        _key(p,(j-1)*.047,-.053,.01,.038,.019)
    _place(a,p,.489,-.493,-1.502)
    _quadrant(o,a,n)
    p = Parts()
    for s in SIDES:
        x = s*(.224 if n==4 else .213)
        w = .139 if n==4 else .163
        p.pad('alloy',(x,.211,.003),(w,.224,.012),.009)
        for d in SIDES:
            p.box('ink',(x+d*w*.222,.292,.01),(w*.422,.031,.008))
            _digits(p,x+d*w*.222,.292,.015,'11870' if d>0 else '12150',.011)
        _keypad(p,x-.023,.224,.009,4,3,w*.159,.024)
        _knob(p,x+w*.311,.224,.009,.015)
        for j in range(5):
            _key(p,x+(j-2)*w*.17,.134,.01,.021,.022)
        p.pad('alloy',(x,.028,.003),(w,.131,.012),.007)
        for j in range(6):
            for r in range(2):
                _knob(p,x+(j-2.5)*w*.151,.003+.038*r,.009,.008,'bezel')
        p.pad('suede',(s*.251,-.151,.003),(.09,.204,.013),.006)
        _knob(p,s*.251,-.092,.01,.019)
        for j in range(3):
            _key(p,s*.251,-.164-.025*j,.011,.032,.018)
    p.pad('alloy',(0,-.162,.002),(.218,.154,.012),.008)
    _knob(p,0,-.144,.008,.021)
    _keypad(p,0,-.209,.009,4,1,.041,.022)
    _mcdu(p,0,-.407)
    for s in SIDES:
        x = s*.195
        p.pad('alloy',(x,-.435,.002),(.193,.338,.013),.009)
        if s<0:
            _knob(p,x,-.313,.009,.025,'bezel')
            p.pad('charcoal',(x,-.313,.044),(.086,.026,.022),.007)
            _keypad(p,x,-.4,.009,5,2,.031,.028)
            _knob(p,x,-.533,.009,.018)
            p.pad('red',(x-.052,-.534,.019),(.023,.056,.032),.005)
        elif k in NEO:
            p.pad('suede',(x,-.434,.011),(.129,.312,.011),.008)
            _knob(p,x+.065,-.431,.008,.012,'charcoal')
        else:
            _keypad(p,x,-.321,.009,6,3,.026,.024)
            for j in range(3):
                _knob(p,x+.053*(j-1),-.409,.009,.014)
            p.pad('suede',(x,-.516,.01),(.158,.11,.009),.006)
    _place(a,p,.48,0,-pi/2)
    if o.id=='a342':
        # Stowed paper checklist in a vertical aft pocket.
        a.pad('bay',(-.208,.365,.659),(.153,.15,.022),.007)
        a.pad('ivory',(-.208,.436,.654),(.136,.134,.006),.003)
        for j in range(5):
            a.box('ink',(-.208,.49-j*.008,.658),(.108,.002,.002))
    if k=='a332':
        # Rolled chart stowed against the rear lip in the EI-DAA reference.
        _ring(a,'shell',(.198,.531,.579),.036,.013,.157,0)
        a.box('ivory',(.198,.496,.519),(.157,.002,.12))
        a.box('alloy',(.198,.503,.615),(.187,.042,.009))
    o.save(a,'Pedestal')


def _overhead(o,n):
    a,p = Parts(),Parts()
    h = 1.736
    a.pad('bay',(0,1.842,-.124),(.805,.211,1.341),.066,1)
    for s in SIDES:
        a.pad('alloy',(s*.386,1.755,-.128),(.044,.084,1.302),.017,1)
        a.pad('bay',(s*.537,1.901,-.288),(.152,.096,.588),.039,1)
        a.pin('charcoal',s*.537,1.864,-.16,.056,-.036,1)
        a.pin('cream',s*.537,1.833,-.16,.037,-.014,1)
        for j in range(6):
            u,v = .291*s,-.557+.179*j
            p.pad('suede',(u,v,0),(.138,.174,.018),.007)
            for row in range(3):
                for col in range(3):
                    x,z = u+.04*(col-1),v+.05*(row-1)
                    if col==1 and row==1 and j in (0,2,4):
                        _knob(p,x,z,.009,.015)
                    elif j==5 and s<0 and row==2:
                        if col==1:
                            p.pad('red',(x,z,.02),(.057,.039,.028),.005)
                    else:
                        _key(p,x,z,.009,.029,.029,'grey')
        # Demonstration switches have bearings either side of the stem.
        x,z = .169*s,-.438
        for d in SIDES:
            p.pad('charcoal',(x+d*.024,z,.025),(.01,.057,.043),.004,0)
        g = Parts()
        g.pin('chrome',x-.018,h-.036,z,.007,.036,0)
        g.pin('chrome',x,h-.036,z,.006,-.034,1)
        g.pad('lamp' if s>0 else 'red',(x,h-.076,z),(.033,.024,.028),.006,0)
        o.joint(g,'Cabin light' if s>0 else 'Display power','light' if s>0 else 'display',
                (x,h-.036,z),(1,0,0),-.54)
    for j in range(7):
        z = -.598+.16*j
        p.pad('alloy',(0,z,0),(.426,.155,.018),.008)
        for s in SIDES:
            p.box('fog',(.207*s,z,.01),(.002,.142,.002))
        if j==6:
            for i in range(n):
                x = (i-(n-1)*.5)*(.097 if n==4 else .225)
                p.pad('charcoal',(x,z+.027,.011),(.083,.075,.015),.007)
                p.pad('red',(x,z+.027,.025),(.074,.065,.029),.008)
                p.box('cream',(x,z+.027,.04),(.034,.003,.002))
                for s in SIDES:
                    _key(p,x+.019*s,z-.04,.009,.03,.029,'grey')
            continue
        for i in range(-4,5):
            x = i*.042
            if j==1 and abs(i)==4:
                continue
            p.box('ivory',(x,z+.057,.01),(.024,.002,.002))
            if j==0 or (j==1 and i%2):
                p.pin('bezel',x,z,.009,.012,.008)
                p.pin('chrome',x,z,.015,.005,.031)
                p.pin('grey',x,z,.042,.008,.012)
            elif (j in (1,2) and i%3==0) or (j==3 and i==0):
                _knob(p,x,z,.009,.015)
                p.pad('grey',(x,z,.033),(.012,.041,.015),.004)
            else:
                for s in SIDES:
                    _key(p,x,z+.03*s,.009,.03,.033,
                         'green' if j==4 and s==1 and abs(i)==3 else 'grey')
                if not i%2:
                    p.box('ivory',(x,z,.011),(.002,.025,.002))
        if j in (3,4,5):
            # Bus lines and paired branches under the guarded engine banks.
            p.box('ivory',(0,z-.059,.011),(.347,.002,.002))
            for i in range(n):
                x = (i-(n-1)*.5)*(.084 if n==4 else .252)
                p.box('ivory',(x,z-.053,.011),(.002,.014,.002))
                p.box('ivory',(x,z,.011),(.002,.027,.002))
        if j==5:
            for i in range(n):
                x = (i-(n-1)*.5)*(.097 if n==4 else .225)
                p.line('ivory',.0014,(x,z+.068,.011),
                       (x,z+.08,.011),(x+.018,z+.08,.011),(x+.018,z+.104,.011))
    _place(a,p,h,0,pi/2)
    o.save(a,'Overhead')


def build(o,k):
    """Install the selected reference flight deck, without a cabin or exterior."""
    name = {'a342':'A340-200','a345':'A340-500'}.get(k, TYPES.get(k))
    k = {'a342':'a343','a345':'a346'}.get(k,k)
    n = 4 if k in ('a343','a346') else 2
    _shell(o,k)
    _stations(o,k)
    _equipment(o,k)
    _instruments(o,k,n)
    _pedestal(o,k,n)
    _overhead(o,n)
    o.view([0,1.365,.898],[0,.885,-.67],72)
    for s in SIDES:
        o.view([.639*s,1.264,.289],[.532*s,.857,-.64],76)
    o.view([0,1.288,.641],[0,.504,-.117],72)
    o.view([0,.956,.367],[0,1.733,-.068],81)
    if k=='a332':
        o.detail=('耳機與滑窗','Headset and sliding window','ヘッドセットと引き窓',
                  [-.54,1.275,-.212],[-1.114,1.436,.268],68)
    elif k in ('a333','a339'):
        o.detail=('踏板調整機構','Pedal reach adjustment','ペダル位置調整',
                  [-.542,.426,.03],[-.639,.273,-.603],58)
    else:
        side=1 if k in ('a338','a346') else -1
        o.detail=('側桿與窗側台','Sidestick and side console','サイドスティックと側面卓',
                  [.631*side,1.168,.287],[1.018*side,.846,-.158],64)
    return dict(suite='EFIS / ECAM',deck=name,stick=True,engines=n)
