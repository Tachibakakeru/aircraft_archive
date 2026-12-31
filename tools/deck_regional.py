"""Regional flight decks, X right, Y up, nose -Z. See deck-regional.md.

Stations and travels are for the standalone cutaway, in metres and radians.
No reference images or proprietary panel textures are embedded.
"""
from math import cos, sin, pi, tau
from typing import NamedTuple

from executive_interiors import Parts, arc


class Deck(NamedTuple):
    suite: str
    family: str
    half: float       # inner shell at the sill, aft of the pilots
    pilot: float
    crown: float
    post: float       # windscreen outboard corner
    rake: float
    aft: float        # end of side glazing
    panel: float      # half width of main panel
    finish: str
    roof: str
    seat: str


E1 = Deck('Primus Epic', 'E-Jet', 1.115, .576, 1.93, .889, .44, .50, .899, 'alloy', 'grey', 'fog')
E2 = E1._replace(suite='Primus Epic 2', family='E2')
CRJ = Deck('Pro Line 4', 'CRJ', 1.032, .534, 1.835, .766, .52, .40, .818, 'suede', 'bone', 'bone')
ARJ = Deck('Pro Line 21', 'ARJ21', 1.16, .60, 1.94, .85, .515, .63, .905, 'fog', 'sand', 'blue')
C919 = Deck('AVIAGE SYSTEMS', 'C919', 1.272, .626, 2.01, 1.00, .47, .68, 1.018, 'bay', 'bone', 'ash')
TYPES = dict(e170=E1, e175=E1, e190=E1, e195=E1, e190e2=E2, e195e2=E2,
             crj100=CRJ, crj200=CRJ, crj700=CRJ, crj900=CRJ, crj1000=CRJ, c909=ARJ, c919=C919)
SIDES = (-1, 1)


def _dial(a, x, y, z, r):
    a.pin('charcoal', x, y, z, r, .009)
    a.pin('ink', x, y, z+.008, r*.88, .004)
    for j in range(12):
        t = j*tau/12
        a.box('ivory', (x+.74*r*cos(t), y+.74*r*sin(t), z+.012), (.003,.003,.002))
    a.rod('lamp', (x-.15*r,y-.3*r,z+.013), (x+.26*r,y+.57*r,z+.013), .0016)


def _shell(o, d):
    a = Parts()
    h, w = d.crown, d.half
    a.box('charcoal', (0,-.025,.23), (2*w,.05,3.05))
    a.pad(d.roof, (0,.5*h,1.68), (2*w,h,.075), .19)
    a.pad('bay', (0,.49*h,1.628), (.68,.98*h,.046), .055)
    a.pad('suede', (0,.48*h,1.60), (.625,.943*h,.019), .041)
    a.pad('chrome', (.208,.892,1.57), (.13,.03,.05), .011)
    # The centre seam and posts lean aft into a crowned headliner. Each
    # window is an opening in the shell, with a deep reveal and weather seal.
    fore, head = -1.26, h-.217
    for s in SIDES:
        lower = [(0,1.107,fore), (d.post,1.106,-.961)]
        upper = [(0,head,fore+d.rake), (d.post-.091,head+.023,-.961+d.rake*.86)]
        if d is ARJ:
            lower.append((w-.049,1.03,-.033))
            upper.append((w-.141,head-.016,.21))
        lower.append((w,1.032,d.aft))
        upper.append((w-.107,head-.055,d.aft-(.40 if d is C919 else .043)))
        for j, ((x,y,z),(X,Y,Z)) in enumerate(zip(lower,upper)):
            if s < 0 and not j:
                continue
            width = .088 if not j else .109 if j==1 else .083
            a.loft(d.roof, [[(s*(u+du), v, t+dt) for du,dt in arc(width,.088,.020)]
                            for u,v,t in ((x,y-.032,z),(X,Y+.021,Z))])
            if j == 1:
                # Grab handle on the inside face of each quarter post.
                def post(f,r):
                    return (s*(x+f*(X-x)-r), y+f*(Y-y), z+f*(Z-z)+r)
                a.line('charcoal', .012, post(.29,.021), post(.33,.084),
                       post(.62,.084), post(.66,.021))
        for j in range(len(lower)-1):
            # Padded sill and coaming extend to the floor and ceiling.
            for points,limit,colour in [(lower,0,d.finish), (upper,h,d.roof)]:
                rows = []
                for x,y,z in points[j:j+2]:
                    dx,dz = (.005,-.056) if not j else (.058,0)
                    rows.append([(s*x,y,z),(s*(x+dx),y,z+dz),
                                 (s*(x+dx),limit,z+dz),(s*x,limit,z)])
                a.loft(colour, rows)
            p,q = lower[j:j+2]
            u,v = upper[j:j+2]
            # Rounded corners follow the sloping top and bottom edges.
            path = []
            for i,t in arc(1,1,.047,4):
                b,c = i+.5,t+.5
                xyz = [(1-c)*((1-b)*p[m]+b*q[m])+c*((1-b)*u[m]+b*v[m]) for m in range(3)]
                xyz[0] *= s
                path.append(xyz)
            for m,r in [(0,.03),(.015,.018)]:
                rim = [(x-s*m,y,z+m) for x,y,z in path]
                a.line('rubber' if not m else d.roof, r, *rim, rim[0])
        # Aft side lining follows the sloping trailing edge of the last pane.
        a.loft(d.roof, [[(s*x,y,z),(s*(x+.066),y,z),(s*(x+.066),y,1.68),(s*x,y,1.68)]
                         for x,y,z in [(w,0,d.aft),lower[-1],upper[-1],
                                       (w-.107,h,upper[-1][2])]])
        x = s*(w-.178)
        a.pad('suede',(s*(w-.073),1.092,1.063),(.155,.80,.52),.039,0)
        a.pad('bay', (x,1.092,1.063), (.12,.79,.506), .039,0)
        for row in range(8):
            for col in range(7):
                a.pin('charcoal', x-s*.059,.87+row*.066,.878+col*.062,.014,-s*.02,0)
        # Recessed vents and angled side ledge with document well.
        width = .298 if d is C919 else .206 if d is CRJ else .236
        u = s*(w-width/2-.015) if d is not C919 else s*1.03
        a.pad(d.finish,(u,.34,.053),(width,.68,1.38),.047,1)
        a.pad('charcoal',(u,.674,.053),(width,.032,1.39),.024,1)
        a.pad('bay',(u,.693,.417),(width-.018,.012,.332),.017,1)
        for j in range(10):
            a.box('alloy',(u,.70,.326+j*.019),(.168,.007,.007))
        a.pin('alloy',u,.689,.161,.057,.009,1)
        a.pin('ink',u,.698,.161,.048,.002,1)
        # Panel light controls and louvres in the forward sidewall.
        a.pad('suede',(u,.703,-.526),(.173,.032,.146),.016,1)
        for j in SIDES:
            a.pin('charcoal',u+j*.038,.718,-.489,.021,.026,1)
            a.pin('grey',u+j*.038,.743,-.489,.014,.006,1)
        for j in range(5):
            a.box('ink',(u,.719,-.577+j*.01),(.116,.004,.005))
        # Chart tray and fasteners on the raked lining below the side glass.
        # The rear of the tray projects from the wall as it sweeps outwards.
        # C919 side-stick travel occupies the forward section of the ledge.
        tray = .16 if d is C919 else -.20
        outer = w-.13 if d is ARJ else d.post+(w-d.post)*(tray+.961)/(d.aft+.961)
        for j in SIDES:
            t = tray+j*.211
            wall = d.post+(w-d.post)*(t+.961)/(d.aft+.961)
            if d is ARJ:
                wall = w-.049+(w-.049-d.post)*min(0,(t+.033)/.928)
            a.rod('alloy',(s*(wall+.02),.935,t),(s*(outer-.046),.935,t),.019)
        x = s*(outer-.052)
        a.pad('charcoal',(x,.931,tray),(.036,.137,.487),.025,0)
        a.pad(d.finish,(x-s*.021,.931,tray),(.016,.114,.458),.014,0)
        a.box('rubber',(x-s*.03,.961,tray),(.011,.023,.397))
        if d is ARJ:
            # Window ledge document holder and retention clips.
            a.pad('charcoal',(x-s*.053,1.029,tray),(.026,.176,.266),.017,0)
            for j in SIDES:
                for row in range(4):
                    a.pin('alloy',x-s*.065,.975+.036*row,tray+j*.116,.004,-s*.005,0)
                a.box('rubber',(x-s*.067,1.031+j*.073,tray),(.028,.014,.132))
        for j in range(5):
            a.pin('bezel',x-s*.029,.91,tray-.158+.079*j,.013,-s*.009,0)
        if d is C919:
            a.pin('rubber',u,.69,-.389,.05,.031,1)
            grip=Parts()
            grip.line('charcoal',.014,(u,.707,-.388),(u,.846,-.411),(u-s*.048,.865,-.421))
            o.joint(grip,('Captain tiller' if s<0 else 'First officer tiller'),'steer',(u,.72,-.389),(0,1,0),1.15)
        else:
            a.pad(d.finish,(u,.692,-.197),(width-.012,.014,.42),.021,1)
            for j in range(3):
                a.pin('bezel',u+(j-1)*.049,.697,-.048,.016,.023,1)
            if s<0:
                a.pin('bezel',u,.694,-.272,.062,.027,1)
                a.pin('alloy',u,.717,-.272,.023,.045,1)
                grip=Parts()
                grip.line('rubber',.014,(u,.751,-.272),(u-.077,.785,-.30),
                       (u,.798,-.354),(u+.077,.785,-.30),(u,.751,-.272))
                o.joint(grip,'Captain tiller','steer',(u,.762,-.272),(0,1,0),1.07)
            else:
                a.pad('bay',(u,.70,-.262),(.18,.011,.223),.017,1)
                a.box('chrome',(u,.712,-.182),(.074,.014,.018))
        if o.id=='e195e2':
            # Plain spring clip on the document rack, not an installed EFB.
            a.box('alloy',(x-s*.038,.995,tray),(.023,.033,.147))
            a.pin('charcoal',x-s*.05,.997,tray-.052,.012,.104)
        _seat(o,a,d,s,getattr(o,'derivative','')=='cbj909')
        if d in (E1,E2):
            p=(s*(d.post-.02),1.123,-.92)
            q=(s*(d.post-.092),1.437,-.69)
            a.line('charcoal',.014,p,(p[0]-s*.052,1.166,-.856),
                   (q[0]-s*.052,1.396,-.675),q)
            for px,py,pz in (p,q):
                a.pin('alloy',px,py,pz,.022,.033,2)
    if o.id=='e190':
        # Open combiner frame on the captain's side. No HUD projection.
        a.pad('bay',(-.574,1.738,-.546),(.258,.116,.194),.032,1)
        a.pin('alloy',-.662,1.674,-.507,.019,.177,0)
        for side in SIDES:
            u=-.574+.069*side
            a.rod('ash',(u,1.674,-.507),(u,1.515,-.427),.014)
        rim=[(-.574+dx,1.424+dy,-.414-.19*dy) for dx,dy in arc(.297,.185,.066,8)]
        a.line('grey',.006,*rim,rim[0])
    # Join the sloping front header to the roof without covering the panes.
    for s in SIDES:
        a.loft(d.roof, [[(s*x,y,z),(s*x,y+.05,z),(s*x,y+.05,1.70),(s*x,y,1.70)]
                        for x,y,z in [(0,h-.003,fore+d.rake), (d.post-.091,h-.027,-.961+d.rake*.86),
                                      (w-.106,h-.073,upper[-1][2])]])
        # Sliding sunshade tracks under the front header.
        for t in (.018,.039):
            a.rod('charcoal',(s*.095,head+.061+t,fore+d.rake+.091),
                  (s*(d.post-.14),head+.082+t,-.961+d.rake*.86+.062),.006)
        for u in (.14,.81):
            x=s*(d.post-.091)*u
            z=(fore+d.rake)*(1-u)+(-.961+d.rake*.86)*u
            a.box(d.roof,(x,head+.101,z+.045),(.02,.071,.111))
    a.pad('bay',(0,head-.068,fore+d.rake+.039),(.117,.142,.118),.021)
    _dial(a,0,head-.069,fore+d.rake+.097,.042)
    o.save(a,'Flight shell')


def _seat(o,a,d,s,mobile=False):
    x = d.pilot*s
    for b in SIDES:
        u=x+b*.146
        a.pad('alloy',(u,.017,.414),(.041,.034,1.04),.014,1)
        a.box('bezel',(u,.035,.414),(.016,.006,1.008))
    a.pad('bay',(x,.20,.34),(.352,.35,.365),.062,1)
    a.pad('charcoal',(x,.37,.322),(.446,.086,.483),.052,1,.015)
    a.pad(d.seat,(x,.451,.302),(.438,.108,.457),.066,1,.029)
    for b in SIDES:
        u=x+b*.145
        a.pad(d.seat,(u,.46,.136),(.143,.12,.197),.041,1,.022)
        a.pin('alloy',x+b*.107,.966,.618,.013,.218,1)
        a.rod('alloy',(x+b*.207,.5,.50),(x+b*.22,.655,.474),.021)
        a.pad('rubber',(x+b*.218,.675,.356),(.064,.06,.337),.024,1,.013)
        a.pad(d.seat,(x+b*.218,.705,.356),(.065,.032,.336),.026,1,.009)
    for mat,z,width,height,depth in [('bay',.607,.447,.687,.094),(d.seat,.55,.422,.635,.119)]:
        rows=[]
        for f,n in [(0,.77),(.048,.94),(.19,1),(.6,1),(.929,.91),(1,.67)]:
            rows.append([(x+u,.398+height*f,z+.085*(f-.5)+v)
                         for u,v in arc(width*n,depth,.036)])
        a.loft(mat,rows)
    a.pad(d.seat,(x,1.197,.614),(.318,.209,.143),.056,2,.028)
    # Separate woven restraints, tongue adjusters and a turn-release buckle.
    for b in SIDES:
        a.loft('rubber',[[(x+b*t+dx,y,z+dz) for dx,dz in
                          ((-.021,0),(.021,0),(.021,.006),(-.021,.006))]
                         for t,y,z in ((.09,1.055,.606),(.101,1.007,.509),
                                       (.138,.726,.469),(.163,.511,.418))])
        a.pad('alloy',(x+b*.147,.651,.449),(.052,.059,.014),.007)
        a.box('charcoal',(x+b*.147,.652,.441),(.039,.024,.005))
        a.loft('bay',[[(x+b*t+dx,.512+dy,z-b*.68*dx) for dx,dy in
                       ((-.018,0),(.018,0),(.018,.006),(-.018,.006))]
                      for t,z in ((.172,.414),(.103,.31),(.019,.282))])
    a.pin('alloy',x,.508,.28,.034,.014,1)
    a.pin('charcoal',x,.522,.28,.024,.012,1)
    a.box('grey',(x,.533,.28),(.053,.008,.019))
    if d is C919:
        a.pad('bone',(x,1.199,.575),(.324,.219,.105),.049,2,.022)
        a.pad('bone',(x,.881,.662),(.41,.377,.045),.052)
    if d is ARJ:
        for i in range(-9,10):
            a.box('grey',(x+i*.018,.506,.295),(.002,.002,.377))
    # Heel plate, individual suspended pedal arms, toe bars and anti-slip ribs.
    a.box('alloy',(x,.006,-.556),(.345,.012,.537))
    if mobile:return
    for b in SIDES:
        fixed=a
        if o.id in ('c909','crj100','crj200'):a=Parts()
        u=x+b*.09
        top=(u,.463,-.751) if a is not fixed else (u,.585,-.826)
        a.rod('alloy',top,(u,.121,-.623),.023)
        a.pad('alloy',(u,.183,-.612),(.123,.176,.035),.022)
        for j in range(5):
            a.box('rubber',(u,.13+.023*j,-.59),(.108,.012,.014))
        a.pin('chrome',u-.066,.254,-.588,.018,.132,0)
        for side in SIDES:
            a.pin('charcoal',u+.066*side,.254,-.588,.011,.006*side,0)
        if d is CRJ:
            a.box('grey',(u,.099,-.588),(.124,.026,.045))
        elif d in (E1,E2):
            for j in range(3):
                a.pin('ash',u+.031*(j-1),.106,-.596,.008,.007)
        else:
            a.pad('rubber',(u,.105,-.583),(.118,.033,.025),.009)

        if a is not fixed:
            o.pedal(a,x,b,top,-.148)
            a=fixed


def _knob(a,x,y,z,r=.015,mat='alloy'):
    a.pin('bezel',x,y,z,r+.004,.009)
    a.pin(mat,x,y,z+.008,r,.019)
    a.pin('grey',x,y,z+.027,.77*r,.004)
    a.box('ivory',(x,y+r*.45,z+.031),(.003,r,.002))
    for j in range(7):
        angle = (j-3)*.66
        a.box('ivory',(x+(r+.008)*sin(angle),y+(r+.008)*cos(angle),z+.001),
              (.002,.003,.003))


def _push(a,x,y,z,lens='ivory',w=.021):
    a.box('bezel',(x,y,z+.006),(w,.022,.014))
    a.box(lens,(x,y+.004,z+.013),(.64*w,.004,.002))


def _panel(o,d):
    a = Parts()
    w = d.panel
    # Main fascia and the deep, rounded outer wings of the glare shield.
    a.pad(d.finish,(0,.807,-.842),(w*2,.493,.298),.073)
    a.pad('charcoal',(0,1.078,-.838),(w*2+.055,.125,.512),.067,1,.016)
    a.loft('charcoal',[[(x,y,z) for x,z in [(-d.post,-.96),(0,-1.27),(d.post,-.96)]]
                       for y in (1.054,1.12)])
    a.pad(d.finish,(0,1.064,-.589),(w*2,.104,.045),.035)
    a.pad('rubber',(0,1.127,-.583),(w*2+.018,.034,.065),.015)
    for s in SIDES:
        a.loft(d.finish, [[(s*x,y+dy,z+dz) for dy,dz in arc(.116,.128,.022)]
                          for x,y,z in [(w-.293,1.065,-.635),(w-.177,1.06,-.609),
                                        (w,1.00,-.548)]])
        a.pad('bay',(s*(w-.079),.79,-.714),(.14,.304,.095),.031)
    # Two prows either side of a central instrument column on the E-Jets.
    # The CRJ centre pair is significantly higher than the pilot displays.
    airframe=getattr(o,'derivative',o.id)
    primus=airframe.startswith('erj')
    fokker=airframe in ('f70','f100')
    def screen(kind,x,y,b,h):
        o.display(a,kind,x,y,-.671,b,h)
    for s in SIDES:
        if d is E1:
            screen('pfd',s*.602,.837,.198,.248)
            screen('nav',s*.361,.837,.198,.248)
        elif d is E2:
            screen('pfd',s*.563,.837,.311,.246)
            screen('nav',s*.219,.837,.311,.246)
        elif primus:
            # Honeywell Primus 1000, paired pilot tubes and a single centre EICAS.
            screen('pfd',s*.589,.812,.159,.183)
            screen('nav',s*.387,.812,.159,.183)
            for i in range(5):
                _push(a,s*(.354+.043*i),.955,-.673,'grey',.031)
            _dial(a,s*.737,.882,-.668,.036)
        elif fokker:
            screen('pfd',s*.615,.854,.177,.179)
            screen('nav',s*.389,.854,.177,.179)
            for x in (.353,.426,.583,.654):
                _knob(a,s*x,.72,-.672,.014)
            _dial(a,s*.79,.847,-.669,.048)
        elif d is CRJ:
            screen('pfd',s*.569,.793,.127,.178)
            screen('nav',s*.392,.793,.127,.178)
            screen('eng' if s<0 else 'nav',s*.156,.883,.127,.178)
            a.pad('bay',(s*.386,.952,-.689),(.186,.064,.019),.009)
            for n in range(6):
                _push(a,s*.386+.028*(n-2.5),.952,-.68,'grey')
        elif d is ARJ:
            screen('pfd',s*.62,.841,.198,.248)
            screen('nav',s*.387,.841,.198,.248)
            _dial(a,s*.820,.901,-.668,.041)
        else:
            screen('pfd',s*.621,.852,.329,.209)
            screen('nav' if s<0 else 'eng',s*.253,.852,.329,.209)
            for j in range(4):
                _knob(a,s*.918,.75+j*.052,-.668,.011)
            for j in range(7):
                _push(a,s*(.34+j*.042),.663,-.693)
        if d is not C919:
            for i in range(3):
                _knob(a,s*(w-.066),.692+.063*i,-.668,.013)
            a.pad('charcoal',(s*d.pilot,.614,-.682),(.253,.028,.061),.009)
            for j in range(5):
                _push(a,s*(.286+.043*j),.635,-.694,'fog',.029)
    if primus:
        screen('eng',0,.808,.157,.181)
        for i in range(3):
            _dial(a,-.194,.926-i*.089,-.668,.039)
        a.pad('bezel',(.196,.887,-.676),(.126,.122,.022),.012)
        for j in range(4):
            for i in range(3):
                _push(a,.158+i*.038,.851+.024*j,-.661,'amber' if j==3 else 'grey',.027)
    elif fokker:
        # Two vertically stacked multifunction units and adjacent standby dials.
        screen('eng',0,.909,.174,.142)
        screen('sys',0,.725,.174,.142)
        for i in range(3):
            _dial(a,-.187,.918-i*.093,-.671,.039)
        for i in range(4):
            _push(a,.141+.031*i,.939,-.665,'grey',.022)
    elif d in (E1,ARJ):
        screen('eng',0,.842,.198,.25)
        p=.183 if d is E1 else .191
        screen('standby',-p,.931,.075,.077)
        _knob(a,-p,.827,-.694,.024,'grey')
        for s in SIDES:
            for j in SIDES:
                _push(a,s*p+j*.022,.738,-.693,'red' if s==j==1 else 'ivory',.031)
        if d is E1:
            _dial(a,p,.932,-.695,.046)
        if d is not ARJ:
            _gear(a,p,.824)
        elif getattr(o,'derivative','')=='cbj909':
            # Removable chart strips on the glareshield, as seen on B-3322.
            for sign in SIDES:
                x=sign*.589
                a.pad('bone',(x,1.066,-.542),(.102,.093,.003),.004)
                for j in range(9):
                    for col in SIDES:
                        a.box('grey',(x+col*.022,1.101-.009*j,-.5399),(.036,.002,.001))
                a.pad('alloy',(x,1.109,-.54),(.029,.009,.003),.003)
    elif d in (E2,C919):
        screen('standby',0,.935,.075,.075)
        _knob(a,-.026,.826,-.694,.011)
        _gear(a,.026,.802)
        for j in SIDES:
            _push(a,j*.023,.729,-.693)
    else:
        if o.id in ('crj100','crj200'):
            for i in range(3):
                _dial(a,0,.972-.078*i,-.669,.035)
        else:
            screen('standby',0,.886,.075,.074)
        if o.id not in ('crj100','crj200'):_gear(a,0,.713)
    # Flight guidance strip. The E-Jet mode selectors have no separate
    # large speed/altitude readouts. C919's digital windows sit above knobs.
    half = {E1:.387,E2:.387,CRJ:.293,ARJ:.416,C919:.445}[d]
    a.pad('bay',(0,1.069,-.551),(half*2,.102,.044),.014)
    if fokker:
        o.display(a,'mcp',0,1.1,-.524,.59,.024)
    if d is C919:
        o.display(a,'mcp',0,1.092,-.507,.648,.028)
    for j in range(-6,7):
        x = j*half/6.72
        y = 1.042 if d is C919 or fokker else 1.067
        if j in (-6,-4,-2,2,4,6) or j==0 and d is not CRJ:
            _knob(a,x,y,-.53,.013 if d is CRJ else .015,'charcoal')
        else:
            for n in SIDES:
                _push(a,x+n*.011,y-.006,-.529,'green' if j==1 else 'ivory',.018)
                if d is not C919:
                    _push(a,x+n*.011,y+.02,-.529,'fog',.018)
    for s in SIDES:
        for j in range(2 if d in (E1,E2) else 4):
            x=s*(half+.057+.044*j)
            a.pad('bezel',(x,1.067,-.559),(.037,.036,.022),.007)
            a.box(('red','amber','grey','ivory')[j],(x,1.069,-.547),(.025,.013,.004))
        if d in (E1,E2):
            for j in range(5):
                _knob(a,s*(w-.186+.039*j),1.063-.012*j,-.552+j*.014,.009,'chrome')
        else:
            for j in range(3):
                _push(a,s*(w-.153+.039*j),1.054-.013*j,-.54+j*.013,'fog')
    o.save(a,'Flight instruments')


def _gear(a,x,y):
    a.pad('bay',(x,y,-.685),(.046,.092,.024),.007)
    a.box('ink',(x,y,-.672),(.012,.064,.005))
    a.rod('alloy',(x,y,-.673),(x,y-.021,-.628),.006)
    a.pin('ivory',x-.013,y-.021,-.628,.014,.026,0)
    for j in (-1,0,1):
        a.box('green',(x+j*.013,y+.03,-.671),(.008,.006,.005))


def _column(o,a,d,s):
    # Open tubular bore for the moving spindle. Even fully pushed in, the
    # shaft remains inside the bore without reaching the column back wall.
    x = s*d.pilot
    emb = d in (E1,E2)
    y = .622 if emb else .691
    z = -.148
    variant=getattr(o,'derivative',o.id)
    cbj = variant=='cbj909'
    mat = 'fog' if emb or cbj else 'alloy' if d is CRJ else 'grey'
    a.pad('rubber',(x,.049,-.417),(.197,.098,.209),.044,1)
    a.loft(mat,[[(x+u,t,v+b) for u,v in arc(w,l,.024)]
                for t,b,w,l in [(.046,-.419,.135,.126),(.285,-.414,.104,.115),
                                (y-.059,-.405,.105,.104),(y,-.405,.121,.10)]])
    a.pin(mat,x,y,-.467,.061,.113)
    for r,R,z0,z1,m in [(.042,.042,-.36,-.246,'rubber'),(.042,.022,-.246,-.246,'alloy'),
                         (.022,.022,-.246,-.36,'ink')]:
        a.loft(m,[[(x+rr*cos(j*tau/24),y+rr*sin(j*tau/24),zz) for j in range(24)]
                  for rr,zz in ((r,z0),(R,z1))],False)
        if z1<z0:
            # A sleeve has an inward-facing bore.
            faces=a.groups[m][1]
            faces[-48:]=[(i,l,j) for i,j,l in faces[-48:]]
    b = Parts()
    b.pin('chrome',x,y,-.301,.018,.162)
    b.pin(mat,x,y,z-.028,.047,.058)
    for t in SIDES:
        def at(dx,dy,dz=0):
            return (x+t*dx,y+dy,z+dz)
        if emb:
            # Raised double arch with grips sweeping down from each elbow.
            b.loft(mat,[[(xx+u,yy,zz+v) for u,v in arc(width,.053,.015)]
                        for (xx,yy,zz),width in [(at(0,0),.068),(at(0,.08),.065),
                                                  (at(.033,.124),.053),(at(.081,.165),.042)]])
            b.rod(mat,at(.075,.155),at(.111,.127),.023)
            b.rod('suede',at(.094,.145),at(.182,.079,.016),.021,16)
            b.rod(mat,at(.171,.087,.014),at(.185,.076,.017),.027,16)
            hub = at(.081,.158,.001)
        else:
            # The CRJ has a flat U and checklist clip. ARJ21 curves around
            # a deeper rounded centre pad with the grip heads canted inboard.
            hub = at(.141,.106) if d is CRJ else at(.133,.119,.014)
            b.line('grey' if cbj else 'rubber',.017,at(0,-.017),at(.107,-.029),at(.142,-.012),
                   at(.149,.03),hub)
            b.rod('grey' if cbj else 'bezel',at(.148,.007),hub,.023,16)
            if d is ARJ:
                b.rod('alloy' if cbj else 'charcoal',at(.145,.059),hub,.027,16)
        b.pin(mat,*hub,.028,.025)
        b.pin('bezel',hub[0],hub[1],hub[2]+.024,.021,.006)
        b.pin('red' if t==s else 'alloy',hub[0],hub[1]-.006,hub[2]+.029,.008,.006)
        b.box('grey',(hub[0],hub[1]+.01,hub[2]+.033),(.021,.009,.009))
    if emb:
        b.pin('ivory',x,y,z+.029,.031,.005)
    elif cbj:
        b.pad('charcoal',(x,y-.025,z+.024),(.099,.121,.062),.016,2,.008)
        b.pin('rubber',x,y+.018,z+.057,.014,.006)
        b.pad('grey',(x,y+.017,z+.064),(.088,.011,.009),.004)
        for i in SIDES:
            b.pin('chrome',x+i*.032,y-.061,z+.055,.003,.002)
    elif variant.startswith('erj'):
        b.pad('charcoal',(x,y-.019,z+.02),(.112,.118,.045),.019)
        b.pin('grey',x,y+.023,z+.044,.017,.007)
        b.pad('alloy',(x,y+.021,z+.053),(.093,.011,.01),.004)
        for n in SIDES:
            b.pin('alloy',x+n*.043,y-.059,z+.043,.003,.004)
    elif d is CRJ:
        b.pad('bezel',(x,y,z+.022),(.108,.166,.048),.016)
        if variant in ('crj700','crj200') or (variant=='crj100' and s<0):
            b.box('ivory',(x,y+.003,z+.049),(.082,.107,.004))
            for n in range(8):
                b.box('grey',(x-.004,y+.042-.011*n,z+.052),(.059,.002,.002))
        b.box('alloy',(x,y+.063,z+.047),(.095,.012,.009))
        b.pin('amber',x+.039,y-.066,z+.045,.007,.005)
    else:
        b.pad('charcoal',(x,y+.009,z+.018),(.122,.115,.068),.043,2,.015)
        b.pad('alloy',(x,y+.008,z+.052),(.073,.026,.004),.008)
    # Removable quick reference cards. Fit-out varies, not a type difference.
    if s in {'erj135':(-1,), 'erj145':SIDES,'f100':SIDES,'c909f':(-1,)}.get(variant,()):
        u=z+(.047 if variant.startswith('erj') else .057)
        b.pad('ivory',(x,y-.019,u),(.083,.098,.005),.004)
        for i in range(7):
            b.box('grey',(x,y+.009-.011*i,u+.003),(.066,.002,.001))
        b.pad('alloy',(x,y+.025,u+.005),(.062,.009,.007),.003)
    o.joint(b,'Captain' if s<0 else 'First officer','ailerons',(x,y,z),(0,0,1),-.68,[0,0,.041])


def _sidestick(o,a,d,s):
    x,z = s*1.002,-.191
    for j in range(4):
        a.pad('rubber',(x,.695+j*.012,z),(.156-j*.021,.016,.193-j*.024),.023,1)
    # The folding gaiter surrounds a clear bore for combined pitch and roll.
    for side in SIDES:
        a.box('rubber',(x+side*.049,.748,z),(.011,.022,.114))
        a.box('rubber',(x,.748,z+side*.052),(.088,.022,.011))
    b = Parts()
    b.loft('bezel',[[(x+s*dx+u,y,z+dz+v) for u,v in arc(w,t,.019)]
                    for y,dx,dz,w,t in [(.749,0,0,.05,.05),(.781,0,.008,.05,.062),
                                         (.865,.017,-.012,.047,.057),(.91,.003,-.021,.076,.064),
                                         (.933,.001,-.015,.067,.05),(.941,0,-.012,.05,.04)]])
    b.pad('charcoal',(x,.91,z+.006),(.071,.052,.022),.014)
    b.pin('red',x-s*.015,.909,z+.016,.012,.008)
    b.pin('grey',x+s*.013,.918,z+.016,.009,.008)
    b.pin('rubber',x,.895,z-.043,.012,-.019)
    o.joint(b,'Captain' if s<0 else 'First officer','ailerons',(x,.749,z),(0,0,1),-.22)
    o.rig[-1]['pitch'] = .179


def _quadrant(o,a,d):
    # Separate tracks with aft idle stops, forward reverse paddles and two
    # side gates. Leave clearance at each shank even at maximum deflection.
    emb = d in (E1,E2)
    z,span = {E1:(-.081,.128), E2:(-.081,.128), CRJ:(-.128,.133),
              ARJ:(-.092,.156), C919:(-.161,.116)}[d]
    a.pad('bay',(0,.501,z-.033),(.178,.042,.227),.024,1)
    b = Parts()
    for s in SIDES:
        x = .035*s
        a.box('ink',(x,.522,z-.026),(.024,.003,.186))
        for side in SIDES:
            a.box('rubber',(x+side*.014,.529,z-.026),(.004,.015,.186))
        for j in range(8):
            a.box('ivory',(x+s*.021,.522,z+.04-.02*j),(.011,.003,.003))
        b.loft('alloy' if not emb else 'suede',
               [[(x+u,y,z+dz+v) for u,v in arc(.019,l,.006)]
                for y,dz,l in [(.531,0,.024),(.61,.005,.035),(.66,-.006,.052)]])
        if d is C919:
            b.pin('ivory',x-.032,.663,z-.002,.034,.064,0)
            b.pad('bezel',(x,.661,z+.016),(.062,.049,.063),.014,0)
        else:
            b.pad('ivory',(x,.664,z-.004),(.066,.058,.068),.019,0,.009)
        b.pin('charcoal',x+s*.029,.664,z,.011,s*.009,0)
        b.rod('grey',(x,.623,z-.008),(x,.645,z-.064),.009)
        b.pad('ivory' if d is CRJ else 'suede',(x,.647,z-.064),(.054,.019,.018),.007)
        # Offset flap rail on the E-Jet aft of the throttle track.
        x = span*s
        t = .148 if s==1 and emb else .203 if d is C919 else z-.013
        a.pad(d.finish,(x,.495,t+.026),(.074,.021,.202),.014,1)
        a.box('ink',(x,.506,t+.024),(.021,.003,.164))
        for side in SIDES:
            a.box('bezel',(x+side*.011,.514,t+.024),(.004,.022,.164))
        count = 7 if emb and s>0 else 5 if d is C919 else 6
        for j in range(count):
            u = t-.044+.139*j/(count-1)
            a.box('ivory',(x+s*.022,.506,u),(.015,.002,.004))
            a.box('rubber',(x-s*.018,.506,u),(.011,.002,.005))
        m = Parts()
        colour = 'ivory' if s>0 or emb or d is CRJ or getattr(o,'derivative','')=='cbj909' else 'charcoal'
        m.pad('ivory' if s<0 and emb else 'alloy',(x,.562,t),(.016,.091,.02),.004)
        m.pad(colour,(x,.613,t),(.051,.029,.042 if s>0 else .025),.009)
        if s>0:
            m.box('grey',(x,.626,t),(.043,.004,.005))
        o.joint(m,'Flap' if s>0 else 'Brake','flaps' if s>0 else 'spoilers',
                (x,.512,t),(1,0,0),.67)
    o.joint(b,'Throttle','power',(0,.528,z),(1,0,0),-.556)


def _keypad(a,x,z,cols,rows,w,l):
    a.pad('bay',(x,.49,z),(w,.016,l),.008,1)
    for i in range(cols):
        for j in range(rows):
            u=x+((i+.5)/cols-.5)*(w-.009)
            v=z+((j+.5)/rows-.5)*(l-.009)
            a.box('charcoal',(u,.502,v),(.73*w/cols,.011,.68*l/rows))
            a.box('ivory',(u,.508,v),(.006,.002,.003))


def _radio(a,x,z):
    a.pad('suede',(x,.494,z),(.186,.021,.131),.008,1)
    a.box('ink',(x,.505,z),(.105,.005,.111))
    for j in range(5):
        for s in SIDES:
            a.box('green' if j==0 else 'fog',(x+s*.025,.508,z-.041+j*.02),(.032,.002,.003))
            a.box('bezel',(x+s*.067,.509,z-.041+j*.02),(.016,.013,.013))


def _pedestal(o,d):
    a = Parts()
    w = {E1:.228,E2:.228,CRJ:.215,ARJ:.235,C919:.244}[d]
    a.pad(d.finish,(0,.239,.063),(2*w,.478,1.561),.045,1)
    a.pad('charcoal',(0,.478,.061),(2*w-.007,.014,1.542),.024,1)
    for s in SIDES:
        a.pad('alloy',(s*(w-.009),.487,.064),(.013,.021,1.47),.006,1)
        for j in range(15):
            a.pin('chrome',s*(w-.009),.497,-.621+.096*j,.003,.002,1)
    if d is C919:
        a.pad('bay',(0,.594,-.626),(.469,.256,.181),.033)
        o.display(a,'keys',0,.605,-.512,.329,.209)
        for s in SIDES:
            for j in range(7):
                _push(a,s*.202,.539+j*.025,-.535,'fog',.026)
            _keypad(a,s*.152,-.413,8,6,.124,.158)
            a.pad('bay',(s*.149,.498,.038),(.114,.026,.097),.018,1)
            a.pin('ink',s*.149,.509,.034,.036,.009,1)
            a.pin('alloy',s*.149,.518,.034,.022,.008,1)
            a.pin('bezel',s*.037,.484,.026,.027,.015,1)
            a.pin('alloy',s*.037,.498,.026,.023,.021,1)
        _keypad(a,0,.195,4,4,.119,.113)
    else:
        cx = .129 if d is not CRJ else .121
        a.pad(d.finish,(0,.541,-.608),(2*w-.012,.17,.198),.019)
        a.pad('bay',(0,.642,-.64),(.224,.036,.129),.012,1)
        for i in range(6):
            _push(a,(i-2.5)*.035,.641,-.576,'fog',.026)
        for s in SIDES:
            o.display(a,'keys',s*cx,.553,-.487,.115,.092)
            for b in SIDES:
                for j in range(5):
                    a.box('charcoal',(s*cx+b*.074,.519+j*.017,-.502),(.014,.009,.016))
            _keypad(a,s*cx,-.392,8,7,.163,.177)
        for j in range(3):
            _push(a,.039*(j-1),.594,-.51,'red',.03)
        for s in SIDES:
            _knob(a,s*.026,.539,-.51)
        if d in (E1,E2):
            for s in SIDES:
                a.pad('suede',(s*.153,.5,-.258),(.102,.031,.088),.021,1)
                a.pad('rubber',(s*.153,.529,-.266),(.095,.045,.065),.023,1,.011)
            _keypad(a,0,.115,6,4,.152,.116)
            a.pad('bezel',(-.167,.501,.139),(.077,.036,.163),.015,1)
            a.box('alloy',(-.167,.522,.141),(.015,.024,.083))
            a.pin('charcoal',-.167,.535,.085,.014,.107)
            for j in range(4):
                a.pin('amber',-.167,.535,.094+j*.025,.0143,.009)
            for s in SIDES:
                _keypad(a,s*.092,.332,6,3,.172,.112)
                if d is E2:
                    _keypad(a,s*.09,.49,5,3,.169,.111)
            if o.id=='e170':
                a.pad('suede',(0,.497,.586),(.379,.014,.273),.014,1)
                for b in SIDES:
                    for i in SIDES:
                        a.pin('alloy',b*.17,.504,.586+i*.109,.006,.005,1)
            elif d is E1:
                _radio(a,-.106,.489)
                _keypad(a,-.106,.635,8,6,.168,.145)
            elif o.id=='e190e2':
                a.box('ivory',(.103,.526,.654),(.155,.004,.214))
                for i in range(10):
                    a.box('ash',(.093,.529,.57+i*.017),(.11,.002,.003))
        elif getattr(o,'derivative','').startswith('erj'):
            for s in SIDES:
                x=s*.102
                _keypad(a,x,.117,5,3,.17,.079)
                _radio(a,x,.225)
                for j in range(3):
                    a.pin('bezel',x+.045*(j-1),.492,.055,.012,.017,1)
                    a.box('ivory',(x+.045*(j-1),.51,.05),(.003,.002,.007))
        elif d is CRJ:
            for s in SIDES:
                _radio(a,s*.109,.128)
                _keypad(a,s*.109,.239,6,2,.181,.078)
                a.pin('red',s*.073,.485,.015,.014,.018,1)
        elif d is ARJ and getattr(o,'derivative',o.id) in ('cbj909','c909','c909f'):
            # ARJ21 flight-deck reference B-3322 and B-605U. A centre T
            # handle sits between the two outboard pulls behind the gates.
            for n,x in enumerate((-.095,0,.095)):
                a.pad('bezel',(x,.493,.101),(.08,.014,.096),.007,1)
                a.box('ink',(x,.502,.101),(.029,.005,.082))
                a.pin('chrome',x,.502,.108,.008,.023,1)
                a.pad('red',(x,.536,.107),(.026,.024,.066),.005)
                a.box('ivory',(x,.5485,.123),(.012,.002,.003))
                if n==1:
                    a.box('ivory',(x,.5485,.112),(.003,.002,.019))
            for s in SIDES:
                x=.104*s
                a.pad('grey',(x,.493,.238),(.193,.016,.153),.009,1)
                if s<0:
                    a.pad('bezel',(x,.502,.235),(.116,.008,.119),.006,1)
                else:
                    # Keep a bare pad under the separately mounted RUD TRIM unit.
                    a.box('grey',(.09,.50135,.226),(.134,.0007,.116))
                for b in (SIDES if s<0 else (1,)):
                    a.pin('bezel',x+b*.077,.502,.188,.013,.011,1)
                    a.pin('grey',x+b*.077,.513,.188,.01,.009,1)
                    for j in range(4):
                        a.box('ink',(x+b*.077,.507,.225+j*.022),(.019,.011,.013))
                        if s<0:
                            a.box('green' if j==0 else 'fog',(x+b*.023,.507,.195+j*.024),(.035,.002,.004))
                a.pad('grey',(x,.494,.364),(.194,.019,.091),.006,1)
                for j in range(6):
                    for r in (0,1):
                        xx=x+(j-2.5)*.03
                        zz=.342+.042*r
                        a.pin('charcoal',xx,.504,zz,.011,.012,1)
                        a.pin('alloy',xx,.516,zz,.009,.007,1)
                        a.box('ivory',(xx,.524,zz-.005),(.002,.002,.006))
        else:
            for s in SIDES:
                _radio(a,s*.109,.224)
                _keypad(a,s*.109,.357,6,4,.18,.112)
                for j in (0,1):
                    a.pad('red',(s*(.078+.056*j),.508,.094),(.027,.049,.063),.007)
    # Aft radio/trim and lighting banks vary with the pedestal architecture.
    start = {E1:.763,E2:.609,CRJ:.337,ARJ:.477,C919:.36}[d]
    for j in range(round((.846-start)/.094)):
        z = start+.094*j
        a.pad(d.finish,(0,.492,z),(.391,.016,.089),.006,1)
        for n in range(9):
            x=(n-4)*.041
            if (n+j)%3:
                a.pin('bezel',x,.499,z,.013,.014,1)
                a.pin('grey',x,.512,z,.01,.012,1)
            else:
                a.box('charcoal',(x,.507,z),(.027,.016,.029))
                a.box('green' if n==3 else 'ivory',(x,.516,z-.006),(.013,.003,.004))
            a.box('ivory',(x,.5,z-.029),(.022,.002,.003))
    _quadrant(o,a,d)
    o.save(a,'Pedestal')
    a = Parts()
    for s in SIDES:
        if d is C919:
            _sidestick(o,a,d,s)
        else:
            _column(o,a,d,s)
    o.save(a,'Pilot stations')


def _overhead(o,d):
    a = Parts()
    y = d.crown-.165
    w,n,rows = {E1:(.375,5,5),E2:(.375,5,5),ARJ:(.419,6,6),
                CRJ:(.335,4,5),C919:(.425,6,6)}[d]
    edge = -.696
    depth = .173
    length = rows*depth
    mid = edge+length*.5
    a.pad('charcoal',(0,y+.09,mid),(2*w+.068,.197,length+.058),.048,1)
    if d is C919:
        a.pad('bay',(0,y+.05,edge+length+.082),(.906,.093,.126),.02,1)
        a.pad('lamp',(0,y,edge+length+.076),(.673,.013,.027),.009,1)
    for s in SIDES:
        x = s*(w+.162)
        a.pad(d.roof,(x,y+.114,mid),(.278,.16,length-.064),.046,1)
        if d is C919:
            a.pad('bay',(x,y+.031,mid),(.246,.032,length-.124),.031,1)
            a.pad('lamp',(x,y+.016,mid),(.031,.009,length-.211),.011,1)
        else:
            a.pin('suede',x,y+.035,-.398,.088,-.009,1)
            for j in range(-4,5):
                a.box('ink',(x+.016*j,y+.027,-.398),(.008,.004,.15-.006*j*j))
            a.pin('charcoal',x,y+.036,-.163,.047,-.028,1)
            a.pin('ivory',x,y+.009,-.163,.027,-.014,1)
        # Isolated pivot in a two-cheek bracket between the forward banks.
        x = s*.083
        z = edge+depth*1.5
        a.pad('rubber',(x,y-.026,z),(.119,.036,.114),.014,1)
        for b in SIDES:
            a.box('alloy',(x+b*.041,y-.053,z),(.013,.035,.038))
        arm = Parts()
        arm.pin('chrome',x-.032,y-.061,z,.008,.064,0)
        arm.pin('charcoal',x,y-.061,z,.012,-.036,1)
        arm.pad('red' if s<0 else 'lamp',(x,y-.102,z),(.059,.026,.042),.011)
        o.joint(arm,'Display power' if s<0 else 'Cabin light',
                'display' if s<0 else 'light',(x,y-.061,z),(1,0,0),-.59)
    step = 2*w/n
    for row in range(rows):
        z = edge+depth*(row+.5)
        for i in range(n):
            x = (i+.5-n/2)*step
            a.pad('bay' if d is C919 else 'suede',(x,y-.014,z),(step-.006,.016,depth-.006),.009,1)
            for b in SIDES:
                for j in SIDES:
                    a.pin('chrome',x+b*(step*.5-.011),y-.021,z+j*.073,.0026,-.003,1)
            if row==1 and abs(x)<.166:
                continue
            if d is ARJ and row==rows-1 and i in (2,3):
                # Aft breaker bank with a recessed blue centre indicator.
                if i==2:
                    a.pad('grey',(0,y-.029,z),(.227,.021,.134),.012,1)
                    a.pad('ink',(0,y-.041,z),(.199,.009,.107),.008,1)
                    a.box('blue',(0,y-.046,z),(.179,.004,.092))
                continue
            if row==rows-1 and i in (1,n-2) and d is not ARJ:
                a.pad('bezel',(x,y-.032,z),(.104,.028,.115),.009,1)
                a.pad('red',(x,y-.053,z),(.093,.027,.042),.01,1)
                continue
            if d is CRJ and i in (0,n-1) and row==0:
                a.pin('bezel',x,y-.02,z,.057,-.02,1)
                a.pin('bone',x,y-.038,z,.049,-.017,1)
                for j in range(6):
                    a.box('suede',(x,y-.056,z-.025+.01*j),(.071,.004,.003))
                continue
            if d is ARJ and row==4:
                for u in range(-2,3):
                    for v in range(-1,2):
                        a.pin('bezel',x+u*.023,y-.021,z+v*.039,.008,-.028,1)
                continue
            for b in SIDES:
                for j in SIDES:
                    u = x+b*.03
                    v = z+j*.036
                    a.box('ivory',(u,y-.022,v-.025),(.029,.002,.003))
                    if (row+i+b+2*j)%5==0:
                        a.pin('rubber',u,y-.021,v,.019,-.015,1)
                        a.pin('grey',u,y-.036,v,.015,-.014,1)
                        a.box('ivory',(u,y-.052,v),(.008,.01,.03))
                    elif i in (0,n-1) or (i+row+b)%3==0:
                        a.box('bezel',(u,y-.028,v),(.033,.016,.032))
                        a.box('green' if row==2 else 'fog',(u,y-.037,v-.006),(.019,.003,.006))
                    else:
                        a.pin('charcoal',u,y-.021,v,.012,-.01,1)
                        a.rod('chrome',(u,y-.031,v),(u,y-.052,v+j*.009),.005)
                        a.pin('ivory',u,y-.049,v+j*.009,.007,-.01,1)
    o.save(a,'Overhead')


def build(o,k):
    d = TYPES[k]
    _shell(o,d)
    _panel(o,d)
    _pedestal(o,d)
    _overhead(o,d)
    o.view([0,1.276,.646 if d is C919 else .553],[0,.895,-.636],81)
    for s in SIDES:
        o.view([s*d.pilot,1.249,.292],[s*d.pilot*(1.18 if d is C919 else .9),.822,-.684],82)
    o.view([0,1.272,.445],[0,.531,-.034],60)
    o.view([0,1.071,.278],[0,d.crown-.174,-.271],69)
    return dict(suite=d.suite,deck=d.family,stick=d is C919,engines=2)
