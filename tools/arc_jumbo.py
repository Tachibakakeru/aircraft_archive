"""747 Classic. Selected period fits, not airline-specific reconstructions.
Deck modules in metres, X starboard, Y up, Z aft. See arc-classic.md.
"""
from arc_classic import (Parts, BOTH, X, Z, sin, cos, pi, np, trim, strip, transfer,
    live, stem, instrument, rotary, row, plate, flag, engine_index, arc,
    FITS, structure, flight_instruments, quadrant, overhead, flight_crew, views,
    port, door, repeat, carry_on)

# Short upper decks: 1970s lounge or forward pairs. -300: longer aisle, mid exit.
# Count is the visible main deck section only.
FITS74 = {
    'b741':('747-100','acFlax','acFlame',7,3,1.5748,'lounge'),
    'b742':('747-200B','acLake','acDuck',8,10,1.5748,'first'),
    'b743':('747-300','acBurgundy','acViolet',9,20,.9652,'extended'),
    'b74s':('747SP','acSlate','acNavy',6,10,.9652,'short')
}

def autopilot(a,s,d,k):
    # Mode windows are miniature inlaid segments. No digital retrofit on
    # the early -100. The readouts are fixed legends, not target selectors.
    trim(a,s.plate,(d*.546,1.125,-.552),(.528,.093,.048),.012)
    for i,digits in enumerate(('250','090','120' if k=='b741' else '150')):
        u=d*(.354+.143*i)
        trim(a,'acBlack',(u,1.14,-.524),(.084,.031,.009),.004)
        for j,num in enumerate(digits):
            for ix in ((0,1,2,4,5,6),(2,5),(0,2,3,4,6),(0,2,3,5,6),(1,2,3,5),
                       (0,1,3,5,6),(0,1,3,4,5,6),(0,2,5),tuple(range(7)),(0,1,2,3,5,6))[int(num)]:
                dx,dy=((0,1),(-1,.5),(1,.5),(0,0),(-1,-.5),(1,-.5),(0,-1))[ix]
                a.box('acMilk' if k in ('b741','b742') else 'acGlow',
                      (u+.018*(j-1)+.005*dx,1.14+.009*dy,-.519),(.0016 if dx else .009,.008 if dx else .0016,.0015))
        rotary(a,u,1.103,-.527,.015,i*1.4)
        for j in BOTH:
            a.box('acCream',(u+.029*j,1.102,-.526),(.012,.002,.002))
    row(a,d*.753,1.121,-.527,2,.038)
    # Master caution on the outboard brow, chart ledge and mic clip.
    x=d*.928
    trim(a,s.plate,(x,1.109,-.554),(.187,.075,.05),.012)
    flag(a,x-d*.036,1.108,-.529,'acAmber',.052,.032)
    flag(a,x+d*.036,1.108,-.529,'acBurgundy',.052,.032)
    trim(a,'acPlate',(d*1.133,.805,.434),(.17,.025,.156),.017,1)
    trim(a,'acCoal',(d*1.148,.843,.45),(.057,.063,.119),.023,1)
    for j in range(5):
        a.box('acSteel',(d*1.148,.875,.432+j*.012),(.039,.003,.004))
    a.line('acBlack',.004,*[(d*(1.112+.009*cos(t)),.826+.009*sin(t),.386-.0014*t)
                                for t in np.linspace(0,20*pi,104)])
    a.rod('acBlack',(d*1.112,.826,.298),(d*1.111,.797,.297),.004)


def inertial_unit(a,d,k):
    # Paired navigation control heads on the stand just forward of the
    # throttle pedestal. The keyboard must stay clear of the gear handle.
    x=d*.179
    trim(a,'acCoal',(x,.531,-.575),(.245,.128,.147),.015)
    plate(a,x,.531,-.497,.231,.119,'acPlate')
    for i in BOTH:
        u=x+.038*i
        trim(a,'acBlack',(u,.567,-.495),(.069,.021,.007),.002)
        for j in range(5):
            a.box('acMilk' if k=='b741' else 'acAmber',(u+(j-2)*.011,.567,-.49),(.0065,.011,.001))
    rotary(a,x-.079,.525,-.496,.016,-.6)
    rotary(a,x+.083,.519,-.496,.013,1.94)
    for j in range(3):
        for i in range(5):
            u=x+(i-2)*.021
            v=.54-.021*j
            a.box('acPearl' if i<3 else 'acLake',(u,v,-.49),(.018,.017,.014))
            a.box('acCoal' if i<3 else 'acMilk',(u,v,-.482),(.006,.005,.002))


def jumbo_overhead(a,k,w):
    # Pilot and first officer lighting banks, four engine columns, and
    # a separate aft bank. Keep the two live toggle pivots at the front.
    early=k=='b741'
    for side in BOTH:
        x=side*.309
        for j in range(4):
            y=-.457+j*.273
            plate(a,x,y,.018,.151,.265,'acPlate')
            if not j:
                instrument(a,x,y+.033,.018,.047,2.371, ticks=12)
                row(a,x,y-.061,.019,3,.038,'knob')
            else:
                row(a,x,y+.084,.02,3,.043,'acCream' if early else 'acAmber')
                row(a,x,y+.021,.019,3,.043,'toggle')
                row(a,x,y-.051,.019,2,.063,'knob')
    for i in range(4):
        x=(i-1.5)*.113
        plate(a,x,-.242,.019,.106,.686,'acCoal')
        for j in range(4):
            y=-.509+.154*j
            flag(a,x,y,.022,'acBurgundy' if j==0 else 'acAmber',.065,.022)
            if j in (0,3):
                rotary(a,x,y+.059,.021,.023,j+.69*i)
            else:
                row(a,x,y+.058,.021,2,.043)
                row(a,x,y+.1,.021,2,.043,'acGreen')
    plate(a,0,.321,.019,.449,.417,'acPlate')
    for j in range(4):
        row(a,0,.164+j*.095,.021,7,.055,('knob','acAmber','toggle','breaker')[j])
    for side in BOTH:
        x=.194*side
        plate(a,x,.667,.019,.377,.221,'acPearl')
        for j in range(4):
            row(a,x,.6+.044*j,.02,9,.037,'breaker')
    for x in (-.354,.354):
        a.rod('acAlum',(x,.819,.013),(x,.819,.051),.009)
        a.rod('acAlum',(x,.819,.051),(x,.721,.051),.009)


def engineer_panel(f,g,k):
    # Local engineer coordinates. Dedicated four-engine fuel schematic,
    # tank dials, selector guards and separate twin pressure instruments.
    for j in range(4):
        x=(j-1.5)*.246-.176
        f.box('acMilk',(x,.659,.045),(.004,.068,.002))
        f.box('acMilk',(x,.637,.046),(.244,.004,.002))
        stem(f,'acCoal',x,.638,.047,.018,.008)
        f.box('acAmber',(x,.638,.056),(.005,.026,.002))
        for u in BOTH:
            f.box('acFlax',(x+u*.057,.848,.031),(.004,.059,.002))
            f.box('acGreen',(x+u*.057,.951,.044),(.012,.005,.004))
        for i in range(3):
            flag(g,x+(i-1)*.056,1.379,.024,'acGreen' if i==1 else 'acAmber',.034,.014)
    plate(f,-.175,.508,.021,.964,.121,'acPlate')
    for i in range(5):
        x=(i-2)*.185-.18
        instrument(f,x,.505,.021,.042,1.432+.245*i,ticks=10)
        for d in BOTH:
            rotary(f,x+d*.063,.507,.021,.011)
    # Different equipment samples, not an assertion about all aircraft of type.
    if k=='b74s':
        for j in BOTH:
            instrument(f,.476+j*.086,.513,.022,.051,1.38)
    elif k=='b743':
        plate(f,.483,.516,.021,.307,.121,'acCoal')
        row(f,.483,.544,.023,5,.051,'acAmber')
        row(f,.483,.484,.023,5,.051)
    else:
        row(f,.49,.523,.019,4,.074,'knob' if k=='b742' else 'toggle')


def main_panel(o,s,a):
    """Classic pilot panels and JT9D engine stacks. Early drums vs vertical tapes."""
    plate(a,0,.851,-.632,.752,.459,s.plate)
    for d in BOTH:
        x=d*s.shell[1]
        plate(a,d*.727,.814,-.632,.684,.485,s.plate)
        live(o,a,'attitude',x,.947,.068,square=True)
        live(o,a,'hsi',x,.775,.071)
        for j,(u,y,r) in enumerate([(-.152,.951,.054),(-.146,.791,.046),
                (.163,.955,.056),(.162,.795,.049),(.293,.952,.04),(.292,.807,.043)]):
            instrument(a,x+d*u,y,-.632,r,1.615+.431*j,ticks=14)
        row(a,x,.637,-.631,6,.049,'knob')
        row(a,d*.943,.684,-.631,4,.037,'acAmber')
        autopilot(a,s,d,o.id)
        inertial_unit(a,d,o.id)
    trim(a,'acCoal',(0,1.131,-.55),(.54,.097,.063),.017)
    for j in range(4):
        x=(j-1.5)*.094-.038
        flag(a,(j-1.5)*.12,1.132,-.517,'acBurgundy',.096,.048)
        live(o,a,'engine'+str(j+1),x,1.004,.035)
        engine_index(a,x,1.063,-.632,j+1)
        if o.id=='b741':
            for line in range(4):
                instrument(a,x,.918-line*.082,-.632,.034,1.22+.357*line)
        else:
            for r in range(2):
                y=.874-r*.157
                trim(a,'bezel',(x,y,-.621),(.084,.15,.021),.008)
                for d in BOTH:
                    u=x+d*.017
                    a.box('acBlack',(u,y,-.609),(.026,.134,.004))
                    for t in range(11):
                        a.box('acPearl',(u+.006,y-.059+.0118*t,-.606),(.01 if t%2 else .017,.0017,.001))
                    a.box('acSignal',(u,y+.053,-.605),(.023,.003,.002))
                    a.box('acMilk',(u-.007,y-.013+.01*d,-.605),(.009,.086+.02*d,.002))
            flag(a,x,.61,-.63,'acAmber' if o.id=='b74s' else 'acGreen',.064,.022)
    live(o,a,'standby',-.298,.96,.047,square=True)
    instrument(a,-.298,.819,-.632,.045,.901)
    row(a,-.298,.702,-.632,3,.038,'knob')
    for y in (.748,.855):
        instrument(a,.193,y,-.632,.041,1.62)
    for i in range(2):
        flag(a,.233+i*.069,.679,-.633,'acGreen',.048,.022)
    if o.id=='b743':
        for d in BOTH:row(a,.934*d,1.157,-.541,3,.041,'acGreen')
    if o.id=='b74s':
        # Long-range fit: two time reference dials and map clips.
        for d in BOTH:
            instrument(a,d*1.009,.778,-.632,.033,1.937,ticks=12)
            trim(a,'acSteel',(d*.931,1.163,-.654),(.189,.013,.036),.004)
            for j in BOTH:
                a.box('acCoal',(d*.931+.073*j,1.172,-.663),(.022,.008,.032))
    return .308,.895


def stair(o,s,straight):
    a=Parts()
    if straight:
        for i in range(15):
            z=4.31+.218*i
            y=2.66*(i+1)/15
            a.box('acPlate',(0,y-.074,z-.093),(.972,.151,.022))
            trim(a,s.seat,(0,y-.02,z),(.992,.038,.224),.013,1)
            a.box('acAlum',(0,y,z-.103),(.974,.007,.015))
            for d in BOTH:
                if not i%2:
                    a.rod('acNut',(d*.502,y-.015,z),(d*.502,y+.809,z),.019)
        for d in BOTH:
            for y in (-.126,.402,.81):
                a.rod('acWalnut',(d*.502,.177+y,4.31),(d*.502,2.66+y,7.362),.029)
    else:
        a.pin('acWalnut',0,.002,5.56,.082,3.427,1)
        for i in range(15):
            y=2.66*(i+1)/15
            h=pi/15
            t=(i-7)*h
            def p(r,v,u=0):return (r*cos(t+u),y+v,5.56+r*sin(t+u))
            # Sector treads with a rounded outer stringer, brass nosings.
            run=Parts()
            for j in range(4):
                r=.199+.22*j
                trim(run,s.seat,(r,-.024,0),(.225,.046,2*r*sin(h*.498)),.009,1)
            transfer(a,run,lambda x,y,z:(x*cos(t)-z*sin(t),y+(i+1)*2.66/15,5.56+x*sin(t)+z*cos(t)))
            a.rod('acOchre',p(.082,0,-h/2),p(.965,0,-h/2),.012)
            a.rod('acAlum',p(.965,-.039),p(.965,.857),.015)
            for r,v in [(.965,.854),(.965,.414),(.955,-.064)]:
                a.line('acWalnut',.027,*[p(r,v+u/h*2.66/15,u)for u in np.linspace(-h/2,h/2,5)])
    o.save(a,'Cabin stairs '+s.deck)


def passenger_seat(a,k,x,upper):
    # Period samples only. Seat blocks are instanced by row. Keep the aft
    # side of each backrest clear of the tray's hinge at z=.337.
    shell,cloth,edging,top,taper,pleats,deep={
        'b741':('acNut','acOchre','acCream',1.071,.89,5,.211),
        'b742':('acLake','acDuck','acMist',1.093,.827,3,.216),
        'b743':('acBurgundy','acViolet','acSeam',1.136,.927,2,.212),
        'b74s':('acSlate','acMarine','acIce',1.109,.786,4,.218)
    }[k]
    first=upper and k=='b742'
    if upper:
        shell,cloth,edging={
            'b742':('acWalnut','acLake','acDuck'),
            'b743':('acViolet','acBurgundy','acFlax'),
            'b74s':('acNavy','acSlate','acIce')}[k]
        top+=.093 if first else .043
    w=.446 if upper else .411
    depth=.5 if first else .459
    slope=.153 if first else .092
    def back(y):return deep+.026+slope*(y-1.024)
    a.pad(shell,(x,.406,0),(w,.13,depth),.055,1,.022)
    a.pad(cloth,(x,.461,-.023),(w*.938,.049,depth*.821),.031,1,.013)
    section=[]
    for h,width,t in [(.389,.918,.091),(.463,.978,.107),(.626,1,.117),
                      (.81,.984,.126),(top-.11,.962,.119),(top-.04,taper+.044,.109),
                      (top-.014,taper,.095),(top,taper-.077,.055)]:
        section.append([(x+u,h,back(h)+v) for u,v in arc(w*width,t,.044,4)])
    a.loft(shell,section)
    # Sloping lumbar bolster, with individual piping and shoulder panels.
    cushion=[]
    for h,u,t in [(.49,.762,.024),(.531,.831,.058),(.624,.875,.083),
                  (.714,.853,.065),(top-.195,.854,.061),(top-.128,.766,.019)]:
        cushion.append([(x+p,h,back(h)-.067+v) for p,v in arc(w*u,t,.029,4)])
    a.loft(cloth,cushion)
    for i in range(pleats):
        u=x+(i-(pleats-1)/2)*w*.658/pleats
        a.line(edging,.0025,(u,.539,back(.539)-.098),(u,.624,back(.624)-.11),
               (u,.714,back(.714)-.101),(u,top-.204,back(top-.204)-.099))
    a.pad(cloth,(x,top-.107,back(top)-.086),(w*taper,.187,.117),.055,2,.024)
    # Split headrest wings on the wider seats, era-specific cloth covers.
    if upper or k=='b743':
        for d in BOTH:
            trim(a,edging,(x+d*w*(taper*.5-.055),top-.111,back(top)-.139),
                 (.05,.16,.076 if upper else .046),.021,0)
    cov=w*(.588 if k in ('b741','b74s') else .516)
    a.pad('acMilk',(x,top-.062,back(top)-.146),(cov,.131,.011),.023)
    a.rod(edging,(x-cov*.47,top-.109,back(top)-.153),(x+cov*.47,top-.109,back(top)-.153),.0022,6)
    # Recessed literature pocket and a card just below the stowed table.
    z=back(.577)+.07
    trim(a,shell,(x,.585,z),(.283,.145,.03),.017)
    a.box('acMilk',(x-.027,.652,z+.005),(.184,.052,.008))
    a.box(edging,(x-.027,.669,z+.01),(.179,.011,.003))
    a.box('acStrap',(x,.646,z+.016),(.282,.014,.004))
    for d in BOTH:
        u=x+d*.164
        a.box('acStrap',(x+d*.085,.49,-.013),(.149,.009,.042))
        a.rod('acStrap',(u,.484,-.015),(x+d*.181,.479,.132),.009,6)
    trim(a,'acAlum',(x,.5,-.013),(.059,.014,.054),.004,1)
    a.box('acCoal',(x-.015,.508,-.013),(.012,.003,.04))


def service_unit(a,x,z,side,accent):
    trim(a,'acSteel',(x,1.613,z),(.474,.021,.224),.034,1)
    for j in range(3):
        u=x+.148*(j-1)
        a.pin('acPlate',u,1.585,z-.046,.039,.018,1)
        a.pin('lamp',u,1.582,z-.046,.027,.006,1)
        a.pin('acCoal',u,1.593,z+.057,.028,.01,1)
        a.pin('acPearl',u,1.584,z+.057,.019,.011,1)
        a.pin('acCoal',u,1.583,z+.057,.009,.002,1)
        a.box(accent,(u+.047,1.599,z+.054),(.02,.008,.023))
    trim(a,'acIvory',(x,1.616,z-.248),(.468,.013,.192),.027,1)
    a.box('acFlax',(x-side*.185,1.609,z-.248),(.018,.004,.087))


def seats(o,s,rows):
    a=Parts()
    for centre,n in [(-2.231,3),(0,4),(2.231,3)]:
        for sign in BOTH:
            x=centre+sign*n*.143
            a.line('acSteel',.027,(x,.01,-.113),(x,.312,.117),(x,.312,-.148),(x,.01,.159))
            a.box('acAlum',(x,.041,0),(.062,.037,.417))
        for z in (-.114,.095):
            a.rod('acSteel',(centre-n*.229,.33,z),(centre+n*.229,.33,z),.022)
        for j in range(n+1):
            x=centre+(j-n/2)*.473
            a.rod('acAlum',(x,.33,.119),(x,.625,.056),.016)
            trim(a,'acWalnut',(x,.631,-.026),(.046,.044,.387),.018,0)
        for j in range(n):
            x=centre+(j-(n-1)*.5)*.473
            passenger_seat(a,o.id,x,False)
            for d in BOTH:
                a.rod('acSteel',(x+d*.156,.514,.249),(x+d*.156,.709,.331),.008)
            trim(a,'acSteel',(x,.987,.316),(.061,.022,.036))
            if centre>0 and j==0:
                tray=Parts()
                trim(tray,'acIvory',(x,.847,.337),(.371,.241,.017),.024)
                trim(tray,'acPearl',(x,.845,.325),(.34,.21,.007),.017)
                plate=Parts()
                transfer(plate,tray,lambda x,y,z:(x,y,z+rows[0]))
                o.joint(plate,'Cabin table '+s.deck,'tray',(x,.724,rows[0]+.337),X,pi*.5)
                repeat(o,tray,'Cabin stowed trays',rows[1:])
            else:
                trim(a,'acPearl',(x,.847,.337),(.365,.243,.019),.017)
    repeat(o,a,'Cabin economy '+s.deck,rows)

def lower(o,s,straight,accent,count):
    fwd=4.361
    entry=7.79 if straight else 7.02
    stations=[entry+.675+i*.8636 for i in range(count)]
    end=fwd+s.windows*s.pane[0]
    a=Parts()
    door(o,'b707',s,a,fwd)
    a.box('acPearl',(0,1.154,fwd-1.461),(6.1,2.31,.049))
    a.box('acCoal',(0,-.025,(end+2.9)*.5),(6.04,.05,end-2.9))
    a.pad('acCream',(0,1.157,end+.051),(6.06,2.327,.1),.184)
    a.box('acIvory',(0,2.305,(end+entry)*.5),(5.99,.055,end-entry))
    for side in BOTH:
        lip=.534 if straight else .985
        rise=4.204 if straight else 4.559
        a.box('acPearl',(side*(3+lip)/2,2.305,(fwd+entry)*.5),(3-lip,.055,entry-fwd))
        a.box('acIvory',(side*lip,2.438,(rise+entry)/2),(.027,.37,entry-rise))
        a.box('lamp',(side*(lip+.054),2.271,(fwd+entry)*.5),(.042,.023,entry-fwd))
        if side>0:
            a.box('acIvory',(0,2.436,rise),(2*lip,.371,.048))
            a.box('acIvory',(0,2.436,entry),(2*lip,.371,.048))
            if rise>fwd:a.box('acPearl',(0,2.305,(rise+fwd)*.5),(2*lip,.055,rise-fwd))
        # Close both shoulders above the cylindrical sidewall at the entrance.
        a.box('acIvory',(side*2.437,2.041,fwd+.016),(1.151,.51,.043))
        a.box(accent,(side*1.23,.001,(end+entry)*.5),(.024,.002,end-entry))
        trim(a,accent,(side*1.23,1.036,end-.029),(.951,2.066,.054),.031)
        trim(a,'acMilk',(side*1.23,2.141,end-.024),(.371,.139,.043),.012)
        for j in range(19):
            x=side*1.23+(j-9)*.05
            a.rod('acSlate',(x,.024,end-.064),(x,2.016,end-.064),.025)
        for i in range(s.windows):port(a,s,side,fwd+(i+.5)*s.pane[0])
        for pts in [[(2.55+.45*sin(t),.873*(1-cos(t)))for t in np.linspace(0,pi/2,18)],
                    [(1.603+1.397*cos(t),1.476+.799*sin(t))for t in np.linspace(0,pi/2,23)]]:
            strip(a,'acIvory',[(side*x,y,fwd)for x,y in pts],[(side*x,y,end)for x,y in pts],(-side,0,0))
        for y,c in [(.819,accent),(.786,'acAlum'),(1.51,s.seat)]:
            a.box(c,(side*2.991,y,(fwd+end)*.5),(.024,.022,end-fwd))
        for x in (.981,1.832):
            a.box('lamp',(side*x,2.161,(entry+end)*.5),(.067,.023,end-entry))
        for i,z in enumerate(stations):
            x=side*2.213
            trim(a,'acPearl',(x,1.667,z),(.611,.098,.851),.04,0)
            trim(a,'acPearl',(x,2.119,z),(.577,.059,.851),.021,0)
            a.box('acFelt',(x+side*.277,1.863,z),(.035,.34,.84))
            for d in BOTH:a.box('acFlax',(x,1.88,z+d*.419),(.586,.363,.019))
            lid=Parts() if side>0 and i==1 else a
            trim(lid,'acIvory',(side*1.873,1.88,z),(.041,.325,.807),.032,0)
            trim(lid,'acSteel',(side*1.844,1.796,z),(.027,.042,.146),.008,0)
            if lid!=a:
                carry_on(a,x,1.72,z,'acNavy')
                o.joint(lid,'Cabin locker '+s.deck,'overhead_bin',(1.873,2.036,z),Z,-1.296)
            service_unit(a,x,z,side,accent)
            if straight or o.id=='b74s':
                trim(a,'acIvory',(side*.413,2.066,z),(.812,.381,.844),.085,2)
                a.box('acSteel',(side*.824,2.047,z),(.015,.022,.19))
    # Forward service island outside the circular stair envelope.
    for i in range(3):
        x=1.526+.416*i
        trim(a,'acSteel',(x,.52,3.415),(.41,1.043,.813),.034,1)
        trim(a,'acAlum',(x,.532,3.826),(.364,.951,.03),.028)
        for j in range(5):
            a.box('acCoal',(x,.181+.171*j,3.844),(.291,.018,.009))
    o.save(a,'Cabin main deck '+s.deck)
    seats(o,s,stations)
    return entry,end,stations

# Local upper-deck stations. On the SUD, place the visible main-deck
# cutaway and staircase under the aft landing. Preserve the flight deck datum.
AFT_STAIR=11.04


def upper_block(k,side,n):
    style=FITS74[k][-1]
    chair=Parts()
    delta=.531 if style=='first' else .512
    start=1.363 if style=='first' else 1.568
    for i in range(n):
        x=side*(start-delta*(i+.5))
        passenger_seat(chair,k,x,True)
        trim(chair,'acSteel',(x,.172,0),(.323,.331,.395),.03)
        if style=='first':
            trim(chair,'acNut',(x,.249,-.363),(.438,.162,.267),.045)
            for u in BOTH:
                chair.rod('acSteel',(x+u*.105,.233,-.117),(x+u*.105,.234,-.333),.014)
    for j in range(n+1):
        x=side*(start-delta*j)
        trim(chair,'acFlax' if style=='first' else 'acCoal',(x,.451,0),(.062,.402,.423),.027,0)
        trim(chair,'acWalnut' if style!='extended' else 'acFelt',(x,.673,0),(.063,.05,.429),.024,0)
        chair.box('acAlum',(x,.699,-.116),(.039,.003,.044))
    return chair


def lounge_settee(a,side,entry):
    trim(a,'acWalnut',(side*.993,.099,entry+2.146),(.69,.198,2.938),.038,1)
    for i in range(4):
        z=entry+1.058+i*.731
        trim(a,'acFlame',(side*.997,.35,z),(.779,.311,.728),.103,0)
        trim(a,'acNut',(side*1.311,.756,z),(.235,.721,.727),.091,0)
        trim(a,'acFlax',(side*1.221,.996,z),(.136,.27,.592),.042,0)
    for z in (entry+1.429,entry+2.876):
        a.pin('acSteel',side*.493,0,z,.049,.603,1)
        a.rod('acSteel',(side*.493,0,z),(side*.493,.018,z),.114,32)
        a.rod('acOchre',(side*.493,.601,z),(side*.493,.616,z),.239,48)
        a.rod('acWalnut',(side*.493,.616,z),(side*.493,.644,z),.238,48)


def upper_rows(o,s,style,entry,pitch):
    # Left / right by aircraft axes, looking FORWARD. The 38-inch rows
    # are 2+3, with a narrow aisle displaced towards the two-seat block.
    if style=='first':
        rows=[(-1,2,[entry+.84+i*pitch for i in (1,2,3)]),
              ( 1,2,[entry+.84+i*pitch for i in (0,1,2,3)])]
    elif style=='short':
        rows=[(-1,3,[entry+.833+i*pitch for i in range(1,6)]),
              ( 1,2,[entry+.833+i*pitch for i in range(6)])]
    else:
        forward=[3.89+i*pitch for i in range(5)]
        aft=[9.728+i*pitch for i in range(6)]
        rows=[(-1,2,forward+aft),(1,3,forward+aft[:-1])]
    total=0
    for side,n,stations in rows:
        chair=upper_block(o.id,side,n)
        c=Parts()
        transfer(c,chair,lambda x,y,z:(x,y+2.66,z))
        repeat(o,c,'Cabin upper '+('L' if side<0 else 'R')+str(n)+' abreast '+s.deck,stations)
        total+=n*len(stations)
    return total


def upper(o,s,style,windows,pitch,entry):
    w=1.71
    extended=style=='extended'
    shift=AFT_STAIR if extended else 0
    start=4.194+shift if extended else 4.543
    head=7.474+shift if extended else 6.544
    slot=.547 if extended else 1.006
    end=entry+shift+1.086 if extended else entry+(6.27 if style=='first' else 6.16)
    front=3.07
    a=Parts()
    a.box('acPlate',(0,1.01,3.047),(3.456,2.034,.064))
    trim(a,'acWalnut',(0,.903,3.097),(.766,1.802,.067),.046)
    trim(a,'acSteel',(-.255,.915,3.142),(.133,.027,.033))
    a.pad('acPearl',(0,.957,end+.05),(3.444,1.941,.092),.101)
    for p,q in [(front,start),(head,end)]:
        a.box('acNavy',(0,-.085,(p+q)/2),(3.42,.17,q-p))
    if extended:
        a.box('acAlum',(0,-.002,head+.009),(1.07,.006,.018))
    else:
        a.box('acNavy',(-slot/2,-.085,(5.56+head)/2),(slot,.17,head-5.56))
        a.box('acOchre',(-.008,-.002,6.091),(.016,.006,.892))
        a.rod('acNut',(-slot,.858,5.56),(0,.858,5.56),.029)
        a.rod('acSteel',(-slot,0,5.56),(-slot,.858,5.56),.023)
    # Per-side spans are split at the SUD mid-cabin exit. No hidden
    # window or seat behind the exit, no light leaks over the stairs.
    shelf={'first':1.409,'short':1.606,'extended':1.606,'lounge':1.447}[style]
    depth=1.708-shelf
    banks=[(3.319,8.153,10),(9.25,14.608,10)] if extended else [(entry,end,windows)]
    for side in BOTH:
        x=side*slot
        a.box('acNavy',(side*(w+slot)/2,-.085,(start+head)/2),(w-slot,.17,head-start))
        for u in (start+.049,head-.048):
            a.rod('acSteel',(x,0,u),(x,.872,u),.02)
        a.rod('acNut',(x,.878,start),(x,.878,head-.014),.031)
        sill=[(1.618+.092*sin(t),.799*(1-cos(t))) for t in np.linspace(0,pi/2,15)]
        vault=[(.634+1.076*cos(t),1.367+.519*sin(t)) for t in np.linspace(0,pi/2,25)]
        strip(a,'acIvory',[(side*x,y,front) for x,y in vault],[(side*x,y,end) for x,y in vault],(-side,0,0))
        cursor=front
        for lo,hi,n in banks:
            a.box('acPearl',(side*w,.684,(cursor+lo)/2),(.041,1.369,lo-cursor))
            pane=s._replace(width=3.42,pane=((hi-lo)/n,.252,.33,.086,1.066))
            for i in range(n):
                z=lo+(i+.5)*(hi-lo)/n
                port(a,pane,side,z)
                trim(a,'acNut' if style=='lounge' else 'acFelt',(side*(shelf+depth*.5),.604,z),(depth-.022,.026,(hi-lo)/n-.033),.02,1)
            strip(a,'acIvory',[(side*x,y,lo) for x,y in sill],[(side*x,y,hi) for x,y in sill],(-side,0,0))
            trim(a,'acFlax',(side*(shelf+depth*.5),.299,(lo+hi)/2),(depth,.59,hi-lo),min(.052,depth*.34),2)
            cursor=hi
            if style!='lounge':
                # Angled overhead doors and upward lighting, per the SUD photo.
                count=max(1,round((hi-lo)/pitch))
                for i in range(count):
                    dz=(hi-lo)/count
                    z=lo+(i+.5)*dz
                    section=[(1.483,1.449),(1.254,1.434),(1.157,1.475),(1.092,1.565),
                             (.978,1.784),(1.225,1.787),(1.491,1.64)]
                    a.loft('acPearl',[[(side*u,v,z+t*(dz-.018)/2) for u,v in section] for t in BOTH])
                    trim(a,'acSteel',(side*1.057,1.64,z),(.025,.034,.135),.01,0)
        if end>cursor:
            a.box('acPearl',(side*w,.684,(cursor+end)/2),(.041,1.369,end-cursor))
        if extended:
            # Fixed liner on the inside. The exterior door remains operable.
            z=8.7015
            trim(a,'acSteel',(side*1.615,.796,z),(.16,1.586,.905),.087,0)
            trim(a,'acPearl',(side*1.524,.788,z),(.062,1.539,.842),.074,0)
            trim(a,'acCoal',(side*1.488,1.144,z),(.031,.301,.235),.09,0)
            trim(a,'acIce',(side*1.469,1.144,z),(.016,.264,.201),.078,0)
            trim(a,'acIvory',(side*1.415,.352,z),(.184,.646,.714),.056,0)
            a.rod('acSignal',(side*1.437,.838,z-.14),(side*1.437,.869,z+.106),.02)
            a.pin('acSteel',side*1.494,.838,z-.14,.048,-side*.068,0)
            trim(a,'acSignal',(side*1.397,1.538,z),(.037,.084,.246),.015,0)
        for z in np.linspace(3.32,end-.23,windows+5):
            strip(a,'acPearl',[(side*(x-.005),y-.005,z) for x,y in vault],
                  [(side*(x-.005),y-.005,z+.013) for x,y in vault],(-side,0,0))
        if not extended:
            a.box('lamp',(side*.611,1.873,(end+front)/2),(.047,.012,end-front))
    a.box('acMilk',(0,1.898,(end+front)/2),(1.28,.024,end-front))
    if extended:
        for z in np.arange(front+.41,end-.21,.59):
            for side in BOTH:
                trim(a,'lamp',(side*.457,1.867,z),(.243,.028,.514),.022,1)
    total=8
    if style=='lounge':
        for side in BOTH:
            lounge_settee(a,side,entry)
        trim(a,'acWalnut',(0,.493,end-.496),(2.546,.985,.705),.1,1)
        trim(a,'acCream',(0,1.021,end-.496),(2.633,.071,.798),.082,1)
        for i in range(5):
            a.pin('acMilk',-.839+.12*i,1.061,end-.358,.036,.091,1)
        for side in BOTH:
            # Ribbed rounded settee ends and the bar's brass foot rail.
            for z in (entry+.647,entry+3.661):
                trim(a,'acNut',(side*.967,.477,z),(.722,.407,.094),.045,2)
                trim(a,'acCream',(side*.987,.679,z),(.704,.055,.107),.023,2)
            a.rod('acOchre',(0,.179,end-.959),(side*1.119,.179,end-.959),.019)
            for x in (.144,1.1):
                a.rod('acOchre',(side*x,.179,end-.959),(side*x,.179,end-.807),.018)
            for j in range(11):
                trim(a,'acNut',(side*(.066+.107*j),.574,end-.857),(.085,.668,.024),.011)
        for h in (1.183,1.493):
            trim(a,'acWalnut',(0,h,end-.123),(1.542,.038,.234),.017,1)
            for j in range(7):
                x=(j-3)*.173
                a.pin('acGreen' if j%2 else 'acOchre',x,h+.02,end-.114,.037,.151,1)
                a.pin('acNut',x,h+.17,end-.114,.017,.067,1)
    else:
        total=upper_rows(o,s,style,entry,pitch)
        # Aft service wall, in front of the unmodelled galley. Retain the
        # aisle and a continuous route around the SUD stair landing.
        centre=-.257 if extended else .257 if style=='short' else 0
        trim(a,'acWalnut' if style=='first' else 'acFelt',(centre,.859,end-.032),(.715,1.715,.051),.024)
        for j in range(23):
            x=centre+(j-11)*.029
            a.rod(s.seat,(x,.027,end-.054),(x,1.657,end-.054),.015,8)
        for side in BOTH:
            x=side*1.023
            trim(a,'acSteel',(x,.804,end-.028),(.646,1.49,.057),.028)
            for j in range(4):
                y=.248+.365*j
                trim(a,'acPearl',(x,y,end-.074),(.603,.341,.044),.02)
                a.box('acCoal',(x,y+.094,end-.101),(.201,.048,.012))
                a.box('acSteel',(x,y+.103,end-.108),(.172,.024,.007))
        if style=='short':
            # Seat-side literature rack next to the offset forward pair.
            trim(a,'acPlate',(-1.257,.504,entry+.361),(.489,1.003,.482),.052,1)
            for j in range(3):
                trim(a,'acFelt',(-1.257,.264+j*.292,entry+.612),(.431,.258,.026),.012)
        if style=='first':
            trim(a,'acNut',(-1.124,.417,entry+.659),(.496,.833,.963),.039,1)
            trim(a,'acCream',(-1.124,.856,entry+.659),(.526,.046,.996),.021,1)
            for j in range(2):
                trim(a,'acWalnut',(-.866,.287+j*.35,entry+.659),(.028,.336,.855),.012,0)
    b=Parts()
    transfer(b,a,lambda x,y,z:(x,y+2.66,z))
    o.save(b,'Cabin upper '+s.deck)
    return total


def build_jumbo(o,k):
    name,col,accent,n,windows,pitch,style=FITS74[k]
    straight=style=='extended'
    s=FITS['b707']._replace(deck=name,suite='747 Classic / JT9D',seat=col,
        shell=(1.337,.604,1.977,0,.794,-.098,.314,2.443),
        plate='acSteel' if k in ('b741','b74s') else 'acPlate',
        width=6.,height=2.304,windows=n+10,pane=(.56,.261,.365,.111,1.1575))
    for fn in (structure,flight_instruments,quadrant,overhead,flight_crew):fn(o,'b707',s)
    first_mesh,first_joint=len(o.meshes),len(o.rig)
    entry,end,rows=lower(o,s,straight,accent,n)
    stair(o,s,straight)
    if straight:
        for mesh in o.meshes[first_mesh:]:
            mesh['qo'][2]+=AFT_STAIR
        for rig in o.rig[first_joint:]:
            x,y,z=rig['pv']
            rig['pv']=(x,y,z+AFT_STAIR)
    above=upper(o,s,style,windows,pitch,entry)
    labels=views(o,'b707',s,entry,end,rows)
    def camera(i,title,eye,target,angle):
        if i==len(labels):
            o.view(eye,target,angle)
            labels.append(title.split('|'))
        else:
            o.views[i]=dict(eye=eye,target=target,fov=angle)
            labels[i]=title.split('|')
    camera(5,'主艙雙走道|Main deck|メインデッキ',(-1.243,1.51,entry-.176),(-.883,.973,rows[3]),76)
    camera(6,'走道前望|Forward aisle|通路前方',(1.229,1.507,end-.252),(1.127,1.12,entry),73)
    camera(7,'座椅餐桌|Seat tray|座席テーブル',(1.557,1.179,rows[1]-.064),(1.758,.802,rows[0]+.33),67)
    camera(8,'窗邊座位|Window seats|窓側席',(1.206,1.34,rows[3]-.372),(2.562,.91,rows[3]+.126),71)
    camera(9,'入口|Entry|乗降口',(-.816,1.327,3.879),(-2.915,1.056,3.614),67)
    camera(10,'行李櫃|Locker|手荷物棚',(1.093,1.26,rows[1]-.526),(1.964,1.851,rows[1]),71)
    camera(13,'飛航工程師席|Engineer’s station|航空機関士席',(.161,1.709,1.396),(1.039,1.057,1.39),82)
    camera(15,'直梯|Straight stairs|直線階段' if straight else '螺旋梯|Spiral stairs|らせん階段',
           (-1.16,1.421,3.38),(.054,1.789,5.578),89)
    camera(16,'上層交誼廳|Upper lounge|上階ラウンジ' if style=='lounge' else '上層客艙|Upper cabin|上階客室',
           (0,4.124,entry+.131),(.079,3.487,entry+2.954),87)
    camera(17,'上層前望|Upper aisle|上階前方',(.081,4.084,entry+4.145),(-.064,3.537,entry),84)
    if straight:
        for i in (*range(5,11),15):
            for key in ('eye','target'):
                x,y,z=o.views[i][key]
                o.views[i][key]=(x,y,z+AFT_STAIR)
        camera(16,'上層商務艙|Upper business|上階ビジネス',(-.243,4.126,3.279),(-.207,3.669,7.783),84)
        camera(17,'上層前望|Upper aisle|上階前方',(-.263,4.09,14.95),(-.224,3.769,10.005),82)
        camera(18,'上層出口|Upper deck exit|上階非常口',(-.588,3.924,8.536),(1.518,3.53,8.7),67)
    elif k=='b74s':
        camera(16,'上層商務艙|Upper business|上階ビジネス',(.239,4.072,entry+.093),(.266,3.687,entry+3.09),84)
        camera(17,'上層前望|Upper aisle|上階前方',(.268,4.051,13.043),(.232,3.58,9.412),84)
    return dict(suite=s.suite,deck=s.deck,engines=4,width=s.width,height=s.height,seats=n*10+above+3,
                labels=labels,study=['三人制駕駛艙 · 雙層客艙分段示例','Three crew · Representative deck sections','3人乗務・上下階の一部を展示'])
