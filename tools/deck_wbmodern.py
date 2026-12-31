"""Widebody flight decks. Metres, +X right, +Y up, -Z forward.
Photographic stations and common equipment are described in deck-wbmodern.md.
"""
from math import cos, sin, tau
from typing import NamedTuple

from executive_interiors import Parts, arc


class Station(NamedTuple):
    sill: tuple
    crown: tuple
    seat: float
    half: float       # pedestal half-width
    trim: str
    panel: str
    roof: float


XWB = Station(((0,1.14,-1.48),(.992,1.077,-1.04),(1.278,.956,-.01),(1.357,1.006,.833)),
              ((0,1.72,-.97),(.866,1.661,-.659),(1.162,1.666,.09),(1.235,1.65,.821)),
              .601,.302,'ash','alloy',1.924)
SUPER = Station(((0,1.165,-1.59),(1.016,1.083,-1.17),(1.417,1.004,-.107),(1.483,1.02,.97)),
                ((0,1.799,-1.11),(.939,1.758,-.739),(1.277,1.737,.004),(1.341,1.7,.934)),
                .655,.347,'bay','fog',1.987)
DREAM = Station(((0,1.167,-1.447),(.898,1.042,-1.047),(1.279,.919,.726)),
                ((0,1.702,-1.016),(.696,1.691,-.723),(1.128,1.609,.679)),
                .556,.255,'suede','charcoal',1.89)
TYPES = {'a359':('A350-900',XWB),'a35k':('A350-1000',XWB),'a380':('A380-800',SUPER),
         'b788':('787-8',DREAM),'b789':('787-9',DREAM),'b78x':('787-10',DREAM)}
SIDES = (-1,1)


def shell(o,d):
    a=Parts()
    back=1.795
    w=d.sill[-1][0]
    liner='shell' if d is DREAM else 'fog'
    for s in SIDES:
        points=[[(s*x,y,z) for x,y,z in rim] for rim in (d.sill,d.crown)]
        low,high=points
        for i,(p,q) in enumerate(zip(low,high)):
            if i or s>0:
                r=(.048 if d is DREAM else .06) if i==0 else (.079 if i==1 else .047)
                a.rod('rubber',p,q,r,16)
                a.rod(d.trim,(p[0]-.017*s*(i>0),p[1],p[2]+.023),
                      (q[0]-.017*s*(i>0),q[1],q[2]+.023),r,16)
            if not i:
                continue
            # Extruded reveals along both rails, including diagonal front panes.
            dx,dz=p[0]-low[i-1][0],p[2]-low[i-1][2]
            t=.048*s/(dx*dx+dz*dz)**.5
            for edge,end in ((low,-.024),(high,d.roof)):
                a.loft(d.trim if edge is low else liner,[
                    [(x+dz*t,y,z-dx*t),(x-dz*t,y,z+dx*t),
                     (x-dz*t,end,z+dx*t),(x+dz*t,end,z-dx*t)]
                    for x,y,z in edge[i-1:i+1]])
            # Radius the corners in the pane's own (sill-to-crown) coordinates.
            rim=[]
            for u,v in arc(1,1,.158 if d is XWB else .106,5):
                rim.append(tuple(sum((.5+v*sign)*((.5-u)*edge[i-1][j]+(.5+u)*edge[i][j])
                                     for sign,edge in zip(SIDES,points)) for j in range(3)))
            a.line('rubber',.027,*rim,rim[0])
        for edge,y,mat in ((low,-.029,'charcoal'),(high,d.roof-.032,liner)):
            a.loft(mat,[[(0,y,z),(x+s*.04,y,z),(x+s*.04,y+.03,z),(0,y+.03,z)]
                        for x,_,z in edge+[(edge[-1][0],0,back)]])
        a.loft(liner,[[(x-s*.022,y,z),(x+s*.045,y,z),(x+s*.045,y,b),(x-s*.022,y,b)]
                       for x,y,z,b in [(low[-1][0],0,low[-1][2],back),(*low[-1],back),
                                       (*high[-1],back),(high[-1][0],d.roof,high[-1][2],back)]])
        # Nose wiper arm, rail and sidewall document trough.
        a.line('bezel',.012,(s*.747,1.058,-1.086),(s*.714,1.146,-1.085),
               (s*.459,1.177,-1.199),(s*.128,1.208,-1.344))
        a.pad(d.trim,(s*(w-.11),.57,.922),(.211,.45,.563),.066,1)
        a.pad('ink',(s*(w-.11),.796,.92),(.117,.008,.437),.036,1)
        if d is DREAM:
            a.pad('shell',(s*.693,1.778,.128),(.619,.246,1.408),.113,0)
            # Dual HUD projector/combiner supports. Leave clear glass open.
            x=s*d.seat
            a.pad('bay',(x,1.649,-.51),(.3,.096,.314),.043,1)
            a.pin('bezel',x,1.61,-.53,.069,-.021,1)
            for h in SIDES:
                a.line('charcoal',.009,(x+h*.067,1.605,-.574),
                       (x+h*.128,1.504,-.595),(x+h*.145,1.461,-.595),
                       (x+h*.14,1.394,-.595))
            a.line('chrome',.002,(x-.14,1.394,-.595),(x-.116,1.32,-.595),
                   (x,1.31,-.595),(x+.116,1.32,-.595),(x+.14,1.394,-.595))
        else:
            a.line('alloy',.014,(s*abs(low[2][0]),1.006,0),(s*(abs(low[2][0])-.066),1.04,.034),
                   (s*(abs(low[2][0])-.056),1.04,.184),(s*abs(low[2][0]),.983,.214))
            a.pad('ash',(s*.667,d.roof-.184,-.267),(.434,.105,.85),.05,0)
            a.pin('lamp',s*.669,d.roof-.228,-.185,.057,-.014,1)
            a.line('bezel',.017,*[(x-s*.017,y-.006,z+.018) for x,y,z in high])
    a.pad(liner,(0,.95,back),(2*w,1.99,.072),.15)
    a.pad(d.trim,(0,.915,back-.04),(.813,1.826,.054),.061)
    a.pad('bay',(0,.9,back-.071),(.726,1.778,.025),.054)
    a.pin('chrome',.293,.94,back-.08,.032,-.043)
    a.pin('alloy',.3,.94,back-.122,.015,-.157,0)
    o.save(a,'Flight deck shell')


def chair(o,a,x,d):
    s=1 if x>0 else -1
    boeing=d is DREAM
    cloth='shell' if boeing else 'alloy' if d is SUPER else 'ash'
    y=.467 if boeing else .49
    for h in SIDES:
        a.box('alloy',(x+h*.158,.016,.58),(.043,.031,1.098))
        a.box('bezel',(x+h*.158,.039,.57),(.023,.016,1.054))
    a.pad('bay',(x,y/2,.422),(.398,y-.076,.443),.076,1)
    a.pad('rubber',(x,y-.068,.37),(.48,.104,.489),.047,1)
    a.pad(cloth,(x,y,.351),(.475,.116,.488),.054,1,.025)
    # Taper at shoulders, with a separate lumbar roll and hard rear shell.
    for mat,z,t in ((d.trim,.641,.098),(cloth,.553,.111)):
        a.loft(mat,[[(x+u,b,z+v+r) for u,v in arc(w,t,.043,4)]
                    for b,w,r in ((y,.427,0),(.706,.49,.011),(1.04,.459,.092),
                                  (1.174,.405,.128),(1.221,.31,.143))])
    a.pad(cloth,(x,.649,.507),(.374,.193,.086),.073,2,.025)
    for h in SIDES:
        a.pad(cloth,(x+h*.205,y+.049,.366),(.079,.096,.436),.033,1)
        a.pin('bezel',x+h*.225,.64,.624,.05,h*.044,0)
        a.rod('alloy',(x+h*.249,.644,.616),(x+h*.249,.756,.482),.026)
        a.pad(d.trim,(x+h*.249,.761,.385),(.073,.069,.346),.033,1)
        a.pad(cloth,(x+h*.249,.798,.39),(.076,.026,.337),.033,1)
        a.line('bay',.015,(x+h*.156,y+.065,.488),(x+h*.066,y+.069,.415))
        a.box('chrome',(x+h*.071,y+.076,.414),(.045,.021,.043))
        if boeing:
            a.line('alloy',.021,(x+h*.206,1.036,.751),(x+h*.175,1.293,.785),
                   (x+h*.125,1.331,.775))
        else:
            a.pin('grey',x+h*.265,.64,.624,.032,h*.011,0)
            a.pin('bezel',x+h*.083,1.173,.744,.013,.115,1)
    if boeing:
        a.pad('alloy',(x,.899,.773),(.416,.464,.098),.066)
        a.pad('charcoal',(x,1.319,.735),(.313,.149,.156),.046)
    else:
        a.pad(cloth,(x,1.316,.734),(.351,.174,.211),.056,0,.02)
        a.pad('charcoal',(x,.914,.8),(.33,.421,.072),.071)
        a.line('bay',.021,(x+s*.196,.63,.491),(x+s*.128,1.156,.597),
               (x+s*.112,1.23,.719))
    # Inclined kick panel closes the footwell behind the brake faces.
    a.loft('bay',[[(x+u,y,z) for y,z in ((.003,-.914),(.003,-.791),
                        (.476,-.764),(.678,-.714),(.678,-.914))]
                  for u in (-.242,.242)])
    for h in SIDES:
        u=x+h*.118
        a.box('rubber',(u,.015,-.591),(.198,.031,.467))
        for side in SIDES:
            a.box('alloy',(u+side*.097,.034,-.591),(.009,.008,.464))
        fixed=a
        if o.id in ('a380','a35k'):a=Parts()
        a.rod('alloy',(u,.061 if a is not fixed else .029,-.741),(u,.214,-.649),.026)
        a.loft('alloy',[[(u+dx,b,z+v) for dx,v in arc(.157,.043,.013,3)]
                        for b,z in ((.09,-.562),(.191,-.618),(.326,-.683))])
        if boeing:
            for j in range(3):
                for i in SIDES:
                    a.pad('bezel',(u+i*.034,.16+.058*j,-.568-.029*j),(.053,.041,.018),.011)
        for i in range(4 if boeing else 10):
            a.box('grey',(u,.103+i*.018,-.542-i*.009),(.137,.007,.009))
        if a is not fixed:
            if d is XWB:
                a.box('bezel',(u,.336,-.685),(.146,.041,.04))
                for u0 in (-.042,0,.042):
                    a.box('alloy',(u+u0,.335,-.662),(.008,.029,.007))
                a.pin('alloy',u-.076,.091,-.538,.011,.152,0)
                a.pin('rubber',u-.061,.091,-.538,.012,.122,0)
            o.pedal(a,x,h,(u,.061,-.741),.143)
            a=fixed


def stick(o,a,s,d):
    x=s*(1.077 if d is SUPER else 1.014)
    z=-.133
    a.pad(d.trim,(x+s*.08,.321,-.032),(.368,.64,.982),.048,1)
    a.pad('bay',(x,.646,z),(.191,.018,.205),.044,1)
    # Nested gaiter lips and a central recess around the moving stem.
    for n in range(4):
        size=.169-n*.016
        a.pad('rubber',(x,.657+n*.012,z),(size,.012,size),.028,1)
    for h in SIDES:
        a.pad('bezel',(x+h*.049,.704,z),(.016,.016,.074),.007,1)
    b=Parts()
    b.loft('charcoal',[[(x+u-s*dx,y,z+v+dz) for u,v in arc(w,l,.02,4)]
            for y,w,l,dx,dz in ((.711,.027,.034,0,0),(.722,.039,.047,0,0),
                                 (.749,.053,.059,.002,.003),(.796,.04,.051,.006,-.007),
                                 (.851,.066,.082,.015,-.015),(.873,.062,.068,.02,-.009),
                                 (.886,.044,.053,.021,-.005))])
    b.pad('bezel',(x-s*.017,.855,z+.021),(.065,.048,.022),.017)
    b.pin('red',x-s*.032,.859,z+.031,.011,.006)
    b.pin('grey',x-s*.006,.865,z+.031,.007,.009)
    b.pad('rubber',(x-s*.014,.828,z-.052),(.032,.043,.021),.008)
    o.joint(b,'Captain stick' if s<0 else 'First officer stick','ailerons',
            (x,.701,z),(0,0,1),-.314)
    o.rig[-1]['pitch']=.245
    a.pin('charcoal',x,.635,-.377,.059,.026,1)
    grip=Parts()
    grip.line('bezel',.019,(x,.644,-.377),(x,.711,-.377),(x-s*.064,.724,-.359),
           (x-s*.097,.751,-.338))
    o.joint(grip,('Captain tiller' if s<0 else 'First officer tiller'),'steer',(x,.655,-.377),(0,1,0),1.17)
    a.pad('bezel',(x+s*.092,.64,.233),(.126,.012,.272),.032,1)
    a.pin('rubber',x-s*.074,.631,.24,.039,.124,1)


def wheel(o,a,s,d,k):
    x=s*d.seat
    y,z=.726,-.226
    a.pin('rubber',x,0,-.313,.109,.053,1)
    a.pin('charcoal',x,.051,-.313,.077,.096,1)
    a.rod('charcoal',(x,.121,-.313),(x,y-.066,-.434),.048)
    # Bearing with through-hole, coaxial sliding shaft.
    for i in range(24):
        a.loft('bay',[[(x+r*cos(t),y+r*sin(t),q) for r,q in
                        ((.028,-.509),(.061,-.509),(.061,-.355),(.028,-.355))]
                      for t in (tau*i/24,tau*(i+1)/24)])
    b=Parts()
    b.pin('alloy',x,y,-.478,.021,.238)
    b.pin('bezel',x,y,z-.061,.055,.092)
    b.pad('rubber',(x,y+.002,z+.035),(.091,.156,.058),.042)
    b.pad('charcoal',(x,y+.001,z+.067),(.078,.142,.009),.034)
    for h in SIDES:
        # Broad U-shaped lower rim turns up to two tapered stalks.
        b.loft('bezel',[[(x+h*(u-r*sin(t)*cos(v)),y+dy+r*cos(t)*cos(v),
                          z+dz+1.31*r*sin(v)) for v in (i*tau/14 for i in range(14))]
                 for u,dy,dz,r,t in ((.018,-.05,.016,.025,0),(.113,-.049,.013,.017,.06),
                       (.149,-.04,.012,.017,.48),(.166,-.018,.009,.018,1.21),
                       (.171,.015,.007,.017,1.56),(.168,.065,-.007,.019,1.6),
                       (.156,.106,-.021,.024,1.76),(.153,.119,-.022,.022,1.8))])
        u=x+h*.155
        b.pin('charcoal',u,y+.106,z-.017,.025,.032)
        b.pin('alloy',u,y+.106,z+.015,.019,.004)
        if h==s:
            for n in SIDES:
                b.box('rubber',(u+n*.008,y+.106,z+.024),(.012,.024,.012))
            b.pin('red',u-h*.022,y+.079,z-.009,.008,-h*.012,0)
        else:
            b.pin('bezel',u,y+.106,z+.018,.013,.006)
    o.joint(b,'Captain wheel' if s<0 else 'First officer wheel','ailerons',
            (x,y,z),(0,0,1),-1.16,(0,0,.046))
    # Sill-mounted tiller, panel-mounted EFB or window tablet.
    a.pad('alloy',(s*1.027,.306,-.09),(.316,.61,1.024),.054,1)
    a.pin('bay',s*.991,.608,-.206,.098,.019,1)
    grip=Parts()
    grip.line('rubber',.019,(s*.991,.623,-.206),(s*.927,.681,-.229),
           (s*.991,.703,-.286),(s*1.049,.681,-.229),(s*.991,.623,-.206))
    o.joint(grip,('Captain tiller' if s<0 else 'First officer tiller'),'steer',(s*.991,.625,-.206),(0,1,0),1.26)
    a.pin('ink',s*1.016,.61,.086,.055,.006,1)
    if k=='b78x':
        a.line('bezel',.016,(s*1.104,.643,-.447),(s*1.073,.87,-.424),
               (s*.985,.919,-.449))
        a.pad('charcoal',(s*.973,.913,-.429),(.252,.189,.027),.017)
        screen(o,a,'touch',s*.973,.913,-.399,.216,.149)
    else:
        a.pad('suede',(s*.945,.705,-.55),(.235,.319,.229),.044)
        screen(o,a,'touch',s*.945,.72,-.409,.151,.219)
        for j in range(7):
            a.box('grey',(s*(.882+j*.021),.589,-.428),(.014,.008,.009))
    a.pad('charcoal',(s*.977,.629,.269),(.115,.029,.173),.019,1)
    for i in SIDES:
        a.pad('red' if i<0 else 'alloy',(s*.977,.655,.269+i*.041),(.074,.027,.051),.008,1)


def screen(o,a,kind,x,y,z,w,h):
    if isinstance(kind,tuple):
        # Two software windows inside a single physical frame. Register
        # their individual textures without installing two inner bezels.
        a.pad('bezel',(x,y,z-.014),(w+.025,h+.025,.026),.012)
        a.box('ink',(x,y,z),(w,h,.002))
        for sign,page in zip(SIDES,kind):
            o.display(Parts(),page,x+sign*w/4,y,z,w/2-.002,h)
    else:
        o.display(a,kind,x,y,z,w,h)
    for u in SIDES:
        for v in SIDES:
            a.pin('alloy',x+u*(w/2+.007),y+v*(h/2+.007),z-.002,.002,.002)


def knob(a,x,y,z,r=.013):
    a.pin('bezel',x,y,z,r+.004,.006)
    a.pin('grey',x,y,z+.005,r,.021)
    a.pin('alloy',x,y,z+.025,r*.78,.003)
    a.box('ivory',(x,y+r*.49,z+.029),(.003,r,.002))


def dial(a,x,y,z,r):
    a.pin('bezel',x,y,z,r+.004,.006)
    a.pin('ink',x,y,z+.005,r,.003)
    for i in range(24):
        t=i*tau/24
        a.rod('ivory',(x+r*.93*cos(t),y+r*.93*sin(t),z+.009),
              (x+r*(.72 if i%3==0 else .83)*cos(t),y+r*(.72 if i%3==0 else .83)*sin(t),z+.009),.001)
    a.line('ivory',.0016,(x-r*.47,y+r*.25,z+.01),(x,y,z+.01),(x+r*.32,y+r*.61,z+.01))
    a.pin('amber',x,y,z+.009,.003,.004)


def glare(o,a,d):
    z=-.642 if d is SUPER else -.581
    w=.876 if d is DREAM else 1.007
    cap=.528 if d is DREAM else .467
    for s in SIDES:
        a.loft('bay' if d!=DREAM else 'charcoal',[
            [(x*s,h,b) for h,b in ((1.001,-.839),(1.014,z-.008),(h1,z-.008),(h1,-.839))]
            for x,h1 in ((0,1.139),(cap,1.139),(cap+.069,1.084),(w,1.065))])
        a.pad(d.panel,(s*.321,1.065,z),(.23,.107,.025),.013)
        for j in range(5):
            x=s*(.238+.038*j)
            for h in (1.077,1.103):
                a.box('bezel',(x,h,z+.016),(.034,.021,.008))
                a.box('green' if j%3==1 and h>1.1 else 'grey',(x,h,z+.021),(.017,.004,.002))
        for j in range(3):
            knob(a,s*(.253+.07*j),1.037,z+.012,.015 if j else .011)
        x=s*(cap+.076)
        a.box('red',(x,1.041,z-.004),(.043,.029,.016))
        a.box('amber',(x,1.021,z-.003),(.043,.01,.016))
        knob(a,s*(w-.091),1.038,z-.01)
        for j in range(3):
            a.box('bezel',(s*(w-.167-.034*j),1.035,z-.006),(.027,.032,.012))
    a.pad(d.panel,(0,1.065,z),(.404,.108,.024),.013)
    screen(o,a,'mcp',0,1.091,z+.038,.365,.024)
    for i in range(4):
        x=(i-1.5)*.092
        knob(a,x,1.037,z+.011,.016)
        for h in SIDES:
            a.box('bezel',(x+h*.033,1.043,z+.017),(.018,.031,.014))
            a.box('ivory',(x+h*.033,1.045,z+.025),(.01,.003,.002))
    if d is DREAM:
        a.pad('bezel',(0,1.171,-.684),(.375,.077,.19),.023)
        for j in range(9):
            a.box('alloy',((j-4)*.037,1.171,-.584),(.029,.032,.023))


def instruments(o,d):
    a=Parts()
    z=-.742 if d is SUPER else -.701
    w=.839 if d is DREAM else 1.007
    a.pad(d.panel,(0,.841,z-.116),(2*w,.371,.173),.045)
    glare(o,a,d)
    for s in SIDES:
        # Glareshield end panel, lateral air outlet and recess grille.
        u=s*(w+.041)
        a.pad(d.trim,(u,.835,z-.087),(.139,.379,.207),.035)
        a.pin('bezel',u,.932,z+.013,.045,.013)
        a.pin('alloy',u,.932,z+.025,.031,.011)
        a.pin('ink',u,.932,z+.035,.022,.003)
        for j in range(10):
            a.box('bay',(u,.724+j*.012,z+.018),(.073,.006,.006))
        if d is XWB:
            # OIS, split PFD/ND, then a split central ECAM.
            screen(o,a,'touch',s*.776,.847,z,.318,.211)
            pages=('pfd','nav') if s<0 else ('nav','pfd')
            screen(o,a,pages,s*.429,.847,z,.318,.211)
            for h in (-1,1):
                knob(a,s*.973,.836+h*.051,z-.03,.011)
            a.pad('bay',(s*.213,.849,z-.019),(.071,.246,.022),.007)
            knob(a,s*.211,.933,z-.009,.014)
            if s<0:
                knob(a,-.211,.858,z-.009,.012)
                knob(a,-.211,.762,z-.009,.014)
        elif d is SUPER:
            screen(o,a,'pfd',s*.599,.846,z,.187,.25)
            screen(o,a,'nav',s*.38,.846,z,.187,.25)
            screen(o,a,'touch',s*.877,.806,z+.058,.193,.25)
            a.pad('ash',(s*.88,.819,z-.012),(.252,.346,.082),.032)
            dial(a,s*.732,.794,z-.031,.026)
            for j in range(2):
                knob(a,s*.732,.881+.052*j,z-.031)
            if s<0:
                screen(o,a,'standby',-.177,.915,z,.077,.077)
                dial(a,-.177,.81,z-.029,.039)
                for j in range(3):
                    knob(a,-.24,.76+.07*j,z-.031)
            else:
                dial(a,.225,.927,z-.031,.034)
                # Gear indication is driven by the slaved selector.
        else:
            screen(o,a,'pfd',s*.579,.842,z,.312,.229)
            screen(o,a,('nav','eng') if s<0 else ('touch','nav'),s*.231,.842,z,.312,.229)
            knob(a,s*.78,.795,z-.03)
            knob(a,s*.78,.858,z-.03,.018)
            a.pin('bezel',s*.781,.937,z-.035,.028,.012)
            if s<0:
                screen(o,a,'standby',0,.919,z,.073,.065)
                knob(a,0,.743,z-.031)
        if d is not DREAM:
            a.pad('bezel',(s*d.seat,.672,z+.008),(.439,.048,.091),.013)
            a.pad('alloy',(s*d.seat,.671,z+.064),(.279,.036,.032),.011)
            for j in range(14):
                a.box('grey',(s*d.seat+(j-6.5)*.025,.685,z+.056),(.017,.003,.006))
        # Footwell adjustment spindle.
        a.box(d.trim,(s*d.seat,.6,z-.086),(.136,.127,.186))
        a.pin('bezel',s*d.seat,.598,z,.037,.031)
        a.rod('alloy',(s*d.seat,.598,z+.031),(s*d.seat+.041,.572,z+.049),.009)
    if d is not DREAM:
        screen(o,a,'eng',0,.846,z,.186 if d is SUPER else .318,.25 if d is SUPER else .211)
    if o.id in ('a35k','a380'):
        o.save(a,'Flight instruments')
        return
    x=0 if d is DREAM else .153 if d is SUPER else .214
    a.pad('ink',(x,.814,z-.026),(.028,.093,.011),.009)
    a.line('chrome',.008,(x,.852,z-.027),(x,.802,z+.02),(x,.79,z+.041))
    a.pin('bezel',x-.014,.79,z+.041,.023,.028,0)
    o.save(a,'Flight instruments')


def keypad(a,x,y,z,cols,rows,pitch=.018):
    for j in range(rows):
        for i in range(cols):
            u=x+(i-(cols-1)/2)*pitch
            v=z+(j-(rows-1)/2)*.021
            if i<3 and j>=rows-3:
                a.pin('bezel',u,y,v,.007,.008,1)
            else:
                a.box('charcoal',(u,y+.004,v),(pitch*.83,.008,.017))
            a.box('cream',(u,y+.009,v),(.005 if j%3 else .008,.002,.003))


def radio(a,x,y,z,width):
    a.pad('alloy',(x,y,z),(width,.014,.18),.011,1)
    a.box('ink',(x,y+.009,z-.042),(width-.021,.006,.072))
    for j in range(4):
        for h in SIDES:
            a.box('cyan' if j==0 else 'ivory',(x+width*h*.227,y+.013,z-.067+.016*j),
                  (width*(.227+.031*j),.002,.003))
    keypad(a,x,y+.008,z+.041,6,3,width/7)
    for j in range(5):
        u=x+width*(j-2)*.178
        a.pin('charcoal',u,y,z+.124,.012,.009,1)
        a.pin('grey',u,y+.008,z+.124,.008,.019,1)
        a.box('ivory',(u,y+.028,z+.12),(.003,.002,.008))


def quadrant(o,a,d,y):
    boeing=d is DREAM
    count=4 if d is SUPER else 2
    z=-.102 if boeing else -.157
    step=.044 if count==4 else .061
    r=.147 if boeing else .126
    a.pad('bay',(0,y+.016,z),(step*count+.021,.033,.268),.016,1)
    for i in range(count+1):
        x=(i-count/2)*step
        a.pad('alloy',(x,y+.042,z),(.009,.029,.244),.012,0)
    b=Parts()
    for i in range(count):
        x=(i-(count-1)/2)*step
        a.box('ink',(x,y+.034,z),(.027,.003,.224))
        # Four separately formed Airbus grips or two lobed ivory Boeing
        # handles. Place the main pivot inside the ribs; reverse handles
        # and the switch paddles are added separately by thrust_wide.
        b.pad('charcoal',(x,y+.102,z+.026),(step*.65,.12,.061),.019,0)
        b.rod('bezel',(x,y+.106,z+.036),(x,y+r+.037,z+.056),step*.288)
        mat='ivory' if boeing else 'bezel'
        b.loft(mat,[[(x+step*u,y+r+.033+q*cos(t*tau/16),z+.052+q*sin(t*tau/16))
                     for t in range(16)] for u,q in ((-.484,.026),(-.37,.026),(-.19,.022),
                                                      (.19,.022),(.37,.026),(.484,.026))])
        if i in (0,count-1):
            sign=1 if i else -1
            b.pin('bezel' if boeing else 'red',x+sign*step*.482,y+r+.033,z+.052,.009,.006*sign,0)
        # Fuel cutoffs / master switches aft of the throttle tracks.
        a.pad('rubber',(x,y+.011,z+.176),(.036,.022,.049),.006,1)
        a.pin('chrome',x,y+.019,z+.176,.006,.024,1)
        a.box('charcoal',(x,y+.047,z+.176),(.029,.017,.016))
    o.joint(b,'Throttle','power',(0,y+.046,z),(1,0,0),-.756)
    for s in SIDES:
        x=s*(.114 if boeing else .196 if d is SUPER else .159)
        v=z+.024 if boeing else .265
        top=y+.011
        a.pad(d.panel,(x,y+.004,v),(.084,.014,.224),.015,1)
        a.box('ink',(x,top+.001,v),(.018,.002,.204))
        for j in range(7 if s>0 else 4):
            a.box('ivory',(x+s*.024,top+.002,v-.082+j*(.027 if s>0 else .055)),(.017,.002,.003))
        g=Parts()
        g.rod('chrome' if boeing else 'bezel',(x,top+.009,v-.017),(x,top+.121,v-.055),.008)
        if s>0:
            g.pad('ivory' if boeing else 'charcoal',(x,top+.124,v-.055),(.055,.023,.057),.008,0)
            for j in range(4):
                g.box('alloy',(x,top+.136,v-.072+j*.011),(.044,.003,.003))
        else:
            g.pad('ivory' if boeing else 'rubber',(x,top+.126,v-.055),(.049,.044,.024),.009)
        o.joint(g,'Flap' if s>0 else 'Brake','flaps' if s>0 else 'spoilers',
                (x,top+.031,v-.024),(1,0,0),.794)


def pedestal(o,d):
    a=Parts()
    w=d.half
    y=.439 if d is SUPER else .452 if d is XWB else .418
    z=-.606 if d is SUPER else -.578
    a.pad(d.trim,(0,y/2,.018),(w*2,y,1.568),.051,1)
    a.pad('suede',(0,y+.061,z-.109),(w*2,.348,.162),.019)
    # Shallow apron below the lower display, vertical for executiveScreen.
    a.loft('alloy',[[(u,y+h,v) for v,h in ((z-.064,-.01),(-.411,-.01),
                         (-.411,.004),(z,.011),(z-.064,.011))]
                    for u in (-w+.013,w-.013)])
    if d is SUPER:
        for i,kind in enumerate(('keys','sys','keys')):
            screen(o,a,kind,(i-1)*.216,.543,z,.183,.212)
    else:
        screen(o,a,('keys','keys'),0,.562,z,.317,.179 if d is XWB else .193)
    for s in SIDES:
        a.box('rubber',(s*(w-.009),y,.108),(.018,.019,1.299))
        if d is DREAM:
            x=s*.211
            a.pad('alloy',(x,.543,-.572),(.074,.228,.077),.009)
            for j in range(9):
                for i in range(3):
                    u=x+.019*(i-1)
                    a.box('bezel',(u,.633-.022*j,-.528),(.016,.018,.013))
                    a.box('ivory',(u,.633-.022*j,-.52),(.005,.003,.003))
            a.pad('alloy',(x,y+.009,-.257),(.071,.022,.453),.012,1)
            a.box('ink',(x,y+.021,-.327),(.061,.005,.104))
            a.pad('charcoal',(x,y+.034,-.21),(.079,.066,.101),.026,1)
            radio(a,s*.164,y,.292,.157)
            a.pin('charcoal',s*.041,y,.195,.011,.078,1)
            a.pad('bezel',(s*.041,y+.083,.195),(.026,.019,.053),.008,1)
        else:
            x=s*(.228 if d is SUPER else .198)
            if d is XWB:
                screen(o,a,'standby',s*.235,.593,z,.065,.064)
                knob(a,s*.235,.503,z-.031,.019)
            a.pad('alloy',(x,y+.008,-.254),(.205,.019,.419),.014,1)
            keypad(a,x,y+.018,-.339,10,7)
            a.pin('bezel',x,y+.017,-.215,.037,.009,1)
            a.pin('grey',x,y+.025,-.215,.024,.007,1)
            a.pad(d.trim,(x,y+.052,-.129),(.139,.084,.102),.038,1,.015)
            a.pin('rubber',x-s*.067,y+.06,-.127,.014,-s*.006,0)
            radio(a,x,y,.046,.163)
        for i in range(6):
            u=s*(.051+i*.034)
            a.pin('bezel',u,y,.585,.013,.013,1)
            a.pin('grey',u,y+.011,.585,.009,.021,1)
            a.box('cream',(u,y+.031,.588),(.003,.003,.009))
    if d is DREAM:
        radio(a,0,y,.372,.143)
        for i in range(2):
            a.pad('red',(-.143+i*.026,y+.024,.095),(.019,.044,.053),.005,1)
        a.pin('rubber',-.134,y,.689,.016,.064,1)
        a.pin('rubber',.134,y,.689,.016,.064,1)
        a.pin('charcoal',-.134,y+.063,.689,.022,.268,0)
    else:
        keypad(a,0,y,.154,9,4,.022)
        for h in SIDES:
            a.pin('grey',h*.064,y,.285,.017,.026,1)
        a.box('bezel',(-.171,y+.011,.464),(.085,.022,.094))
        for h in SIDES:
            a.box('amber',(-.171+h*.034,y+.023,.464),(.009,.004,.086))
        a.pin('rubber',.101,y,.45,.022,.063,1)
        a.pin('charcoal',.058,y+.063,.45,.013,.086,0)
        if d is XWB:
            radio(a,0,y,.682,.151)
    quadrant(o,a,d,y)
    o.save(a,'Pedestal')


def overhead(o,d):
    a=Parts()
    y=d.roof-.218
    w=.326 if d is DREAM else .407 if d is SUPER else .366
    a.pad(d.trim,(0,y+.11,-.035),(w*2+.034,.219,1.384),.052,1)
    # Unequal-width columns. The Airbus fire guards include a central APU.
    cols=(.34,.32,.34) if d is DREAM else (.21,.58,.21)
    left=-w
    for col,fraction in enumerate(cols):
        width=2*w*fraction
        n=int(width/.048)
        rows=6 if d is SUPER else 5
        for j in range(rows):
            z=-.501+(j+.5)*1.073/rows
            a.pad(d.panel,(left+width/2,y-.009,z),(width-.006,.019,1.073/rows-.005),.009,1)
            for i in range(n):
                x=left+width*(i+.5)/n
                for h in SIDES:
                    q=z+h*.042
                    a.box('ivory',(x,y-.019,q+.027),(.029,.002,.003))
                    if d is DREAM and j==2 and i==1 or j==1 and i==0 and h>0:
                        a.pin('rubber',x,y-.018,q,.016,-.009,1)
                        a.pin('grey',x,y-.026,q,.013,-.019,1)
                        a.box('charcoal',(x,y-.046,q),(.009,.009,.036))
                    elif j==0 and h<0 or d is DREAM and j==3:
                        a.pin('bezel',x,y-.017,q,.012,-.009,1)
                        a.pin('chrome',x,y-.026,q,.005,-.027,1)
                    elif col==1 and j==rows-1 and h>0 and d!=DREAM:
                        flags=(0,2,4,6,8) if d is SUPER else (1,4,7)
                        if i in flags:
                            a.pad('red',(x,y-.038,q),(.069,.041,.062),.009,1)
                            a.box('ivory',(x,y-.059,q),(.039,.002,.005))
                    else:
                        a.box('bezel',(x,y-.025,q),(.036,.012,.037))
                        a.box('alloy',(x,y-.033,q),(.029,.007,.026))
                        a.box('cyan' if j==1 and h<0 else 'cream',(x,y-.037,q+.006),(.017,.002,.004))
                        if j%2:
                            a.box('grey',(x,y-.019,z),(.002,.002,.056))
        left+=width
    for s in SIDES:
        x=s*.147
        z=-.606
        a.pad('charcoal',(x,y-.013,z),(.096,.026,.105),.013,1)
        for h in SIDES:
            a.box('alloy',(x+h*.026,y-.038,z),(.009,.029,.057))
            a.pin('grey',s*(.24+h*.027),y,z,.017,-.037,1)
        b=Parts()
        b.pin('chrome',x-.019,y-.045,z,.008,.038,0)
        b.pin('alloy',x,y-.045,z,.007,-.037,1)
        b.pad('red' if s<0 else 'lamp',(x,y-.087,z),(.037,.03,.027),.009,0)
        o.joint(b,'Display power' if s<0 else 'Cabin light','display' if s<0 else 'light',
                (x,y-.045,z),(1,0,0),-.619)
    o.save(a,'Overhead')


def workstation(o,d,k):
    """Flight bags, seat fittings and optics at the outside stations."""
    a=Parts()
    for s in SIDES:
        x=d.seat*s
        if d is DREAM:
            # Two bearing blocks over the open combiner. N787BA has
            # prominent overhead side vents. The -9 close-up shows the
            # dark central grip and the frame around the projector lens.
            for h in SIDES:
                u=x+h*.089
                a.pad('bezel',(u,1.602,-.564),(.058,.049,.078),.013,0)
                a.pin('grey',u,1.593,-.567,.016,h*.036,0)
                a.pin('alloy',u+h*.036,1.593,-.567,.008,h*.003,0)
            a.pin('ink',x,1.587,-.53,.046,.007,1)
            a.pin('bay',x,1.584,-.53,.028,.005,1)
            if k=='b788':
                a.pad('shell',(.973*s,1.731,.015),(.165,.181,.427),.062,0)
                a.pin('alloy',.924*s,1.734,.116,.056,-s*.036,0)
                for j in range(-4,5):
                    a.box('rubber',(.888*s,1.734+j*.009,.116),(.006,.005,.084-.002*j*j))
                a.pin('alloy',.922*s,1.731,-.065,.047,-s*.033,0)
                a.pin('bezel',.889*s,1.731,-.065,.036,-s*.008,0)
                a.pin('grey',.881*s,1.731,-.065,.024,-s*.009,0)
            if k=='b789':
                a.rod('charcoal',(x-.106,1.324,-.596),(x+.106,1.324,-.596),.004,8)
                a.pad('grey',(x,1.321,-.596),(.052,.018,.014),.006)
                for n in (-1,1):
                    a.box('bezel',(x+n*.096,1.597,-.425),(.049,.017,.026))
                    a.box('ivory',(x+n*.096,1.587,-.425),(.019,.004,.008))
            if k=='b78x':
                # Articulated tablet arm, window cable and the raised
                # seam with latch on the upper seat-back compartment.
                a.pin('charcoal',s*1.073,.865,-.424,.03,-s*.037,0)
                a.pin('alloy',s*1.036,.865,-.424,.012,-s*.012,0)
                a.line('ink',.004,(s*1.089,.919,-.441),(s*1.126,.909,-.437),
                       (s*1.143,.744,-.384),(s*1.126,.615,-.354))
                a.pad('ash',(x,.982,.825),(.385,.281,.032),.043)
                a.box('bezel',(x,1.004,.842),(.331,.004,.004))
                a.pad('charcoal',(x,1.008,.845),(.083,.023,.012),.008)
                a.pin('chrome',x,1.006,.85,.008,.006)
        else:
            # Recessed window-side storage with the two edge rails and
            # outboard sidestick elbow-rest adjuster.
            u=s*((1.077 if d is SUPER else 1.014)+.092)
            a.box('ink',(u,.65,.235),(.099,.01,.251))
            for h in SIDES:
                a.pad('grey',(u+h*.057,.653,.234),(.012,.022,.258),.005,1)
                a.box(d.trim,(u,.654,.234+h*.12),(.109,.017,.013))
            a.pin('bezel',x+s*.273,.64,.624,.038,s*.016,0)
            a.pin('alloy',x+s*.289,.64,.624,.015,s*.009,0)
            for n in range(10):
                t=n*tau/10
                a.pin('rubber',x+s*.288,.64+.028*cos(t),.624+.028*sin(t),.005,s*.006,0)
            if d is XWB:
                # F-WWYB shows the perforated demisting run along the sill.
                for i in range(18):
                    t=.135+.038*i
                    a.box('charcoal',(s*(1.24+t*.094),.982+t*.057,t),(.029,.01,.014))
                for j in (-1,1):
                    if o.id=='a35k':continue
                    a.box('bezel',(x+j*.117,.347,-.685),(.146,.041,.04))
                    for u0 in (-.042,0,.042):
                        a.box('alloy',(x+j*.117+u0,.345,-.662),(.008,.029,.007))
            else:
                # A380: light-coloured drawer handles below the PFD and a
                # hinged cover over the outboard control-bank opening.
                a.pad('charcoal',(s*.58,.641,-.675),(.362,.052,.154),.019,1)
                a.pad('fog',(s*.58,.646,-.587),(.251,.036,.044),.016,1)
                a.box('bay',(s*.58,.642,-.562),(.131,.015,.008))
                a.pad('ash',(u,.663,.272),(.098,.015,.122),.007,1)
                a.pin('chrome',u-.056,.668,.211,.006,.112,0)
    o.save(a,'Flight station accessories')
    if d is DREAM and k!='b78x':
        o.detail=('抬頭顯示器支架','HUD combiner mounts','HUD取付部',
                  [-.346,1.337,.079],[-.55,1.465,-.555],57)
    elif k=='a35k':
        o.detail=('腳蹬與滑軌','Pedals and foot guides','ペダルとガイド',
                  [.541,.385,.047],[.602,.216,-.608],58)
    else:
        o.detail=('左座窗側設備','Captain side station','機長席の窓側機器',
                  [-.503,1.109,.313],[-1.012,.837,-.178],66)


def build(o,k):
    name,d=TYPES[k]
    shell(o,d)
    a=Parts()
    for s in SIDES:
        chair(o,a,s*d.seat,d)
        if d is DREAM:
            wheel(o,a,s,d,k)
        else:
            stick(o,a,s,d)
    o.save(a,'Crew stations')
    instruments(o,d)
    pedestal(o,d)
    overhead(o,d)
    workstation(o,d,k)
    o.view([0,1.379,.802],[0,.883,-.671],73)
    for s in SIDES:
        x=s*d.seat
        o.view([x,1.273,.312],[x,.865,-.682],79)
    o.view([0,1.27,.557],[0,.48,-.126],68)
    o.view([0,1.055,.268],[0,d.roof-.224,-.132],82)
    return dict(suite='EFIS / EICAS' if d is DREAM else 'EFIS / ECAM',
                deck=name,stick=d is not DREAM,engines=4 if d is SUPER else 2)
