"""Physical fittings for the continuous light cabins. See review-light.md.

Dimensions in metres, looking ahead along -Z. Use the parent's kits so that
all the small fittings of a given material share one draw call per assembly.
"""
from math import sin, cos, pi, tau
from executive_interiors import arc, Parts

SIDES=(-1,1)
PISTON=('sky','skylane','station')


def web(a,mat,path,width,lap=False,thickness=.004):
    """Flat webbing with mitred bends, with its width along X."""
    rows=[]
    for x,y,z in path:
        rows.append([(x+u*width*.5,y+v*thickness*.5 if lap else y,
                      z if lap else z+v*thickness*.5)
                     for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))])
    a.loft(mat,rows)


def taper(a,mat,x,y,z,w,h,wt,depth,corner=.012):
    # Taper chords of an upright control hub, looking forward.
    a.loft(mat,[[(x+u,y+dy,z+v) for u,v in arc(width,depth,corner,3)]
                for dy,width in ((-h/2,w),(-h*.36,w),(h*.32,wt),(h/2,wt*.9))])


PEDAL_DECKS={
    'c182','c182t','c206','c208','c208b','bonanza','baron',
    'kingair260','kingair360','kingair360er',
    'archerlx','archerdx','pilot100i','seminole','m350','m500','m700',
    'sr20','sr22','sr22t','da42','da50','da62',
    'tbm910','tbm960','kodiak100','kodiak900','pc12pro',
}


def footwell(o,a,side):
    """Keep the floor pads and adjustment rail still during rudder travel."""
    fixed=a
    moving=o.id in PEDAL_DECKS
    d=o.s.deck
    piper=d in ('pa28','pa44')
    diamond=d=='diamond'
    beech=d in ('king','beech')
    base=side*o.crew
    a.pad('rubber',(base,.004,-.342),(.314,.008,.325),.027,1)
    for i in range(5):
        a.box('charcoal',(base,.009,-.301+i*.022),(.253,.004,.005))
    span=.079 if piper else .087 if diamond else .082
    z=-.466 if diamond else -.449
    if o.id in ('da50','da62'):
        # Move tread aft of the bulkhead at -.530 even at full deflection.
        z=-.431
        a.box('ink',(base,.013,-.392),(.078,.01,.259))
        a.pin('alloy',base,.072,-.521,.026,.216)
        a.pin('bezel',base,.072,-.362,.032,.072)
        a.pin('zinc',base-.144,.071,-.506,.017,.288,0)
        a.pin('alloy',base-.102,.113,-.518,.011,.204,0)
    for lr in SIDES:
        x=base+lr*span
        fixed.box('zinc',(x,.019,z+.078),(.099,.013,.083))
        a=Parts() if moving else fixed
        for u in SIDES:
            a.rod('charcoal',(x+.038*u,.023,z-.041),(x+.048*u,.181,z),.011)
        a.pin('alloy',x-.059,.097,z-.008,.011,.118,0)
        if piper:
            # Open, arched PA-28/44 toe pad and lower black heel bar.
            for u in SIDES:
                a.line('alloy',.013,(x+.05*u,.139,z),(x+.036*u,.199,z),(x+.014*u,.225,z))
            a.pin('alloy',x-.057,.138,z,.011,.114,0)
            a.pad('alloy',(x,.224,z),(.05,.022,.034),.009)
            a.pin('rubber',x-.053,.075,z+.015,.017,.106,0)
        elif o.id in ('da50','da62'):
            # Upper brake pad and lower transverse tread seen on both types.
            a.pad('charcoal',(x,.226,z-.02),(.103,.04,.054),.009)
            a.pad('rubber',(x,.174,z),(.143,.059,.029),.007)
            a.rod('red' if o.id=='da50' else 'zinc',(x-lr*.039,.074,z+.008),
                  (x-lr*.026,.21,z-.023),.01)
            a.pin('grey',x-.059,.154,z+.017,.008,.118,0)
            a.box('grey',(x,.188,z+.015),(.119,.003,.002))
        elif diamond:
            a.pad('charcoal',(x,.206,z),(.145,.056,.036),.01)
            a.pin('rubber',x-.055,.072,z+.024,.018,.11,0)
            a.rod('zinc',(x,.073,z+.02),(x,.188,z),.014)
            for j in range(3):
                a.box('rubber',(x,.194+j*.012,z+.019),(.128,.005,.003))
        elif d=='cirrus':
            for j in range(3):
                a.pad('alloy',(x,.1+j*.048,z),(.138,.029,.029),.008)
                for t in SIDES:a.box('ink',(x+t*.035,.1+j*.048,z+.015),(.044,.009,.002))
            a.pin('alloy',x-.062,.062,z+.012,.016,.124,0)
        elif o.id=='bonanza':
            # Broad ribbed brake shoe with a rolled lower edge on E-4099.
            a.pad('rubber',(x,.169,z),(.132,.116,.034),.012)
            for i in range(10):
                a.box('charcoal',(x+(i-4.5)*.012,.173,z+.018),(.006,.099,.004))
            a.pin('bezel',x-.066,.114,z+.014,.012,.132,0)
            a.pin('alloy',x-.016,.036,z+.009,.013,.032,0)
        elif beech or d in ('malibu','pilatus','tbm'):
            mat='alloy' if beech else 'grey'
            a.pad(mat,(x,.205,z),(.131,.058,.039),.012)
            for j in range(6):a.box('charcoal',(x+(j-2.5)*.019,.206,z+.021),(.012,.037,.006))
            a.pin('rubber',x-.056,.104,z,.019,.112,0)
            if d=='king':
                a.pin('chrome',x-.047,.146,z,.008,.094,0)
        else:
            # Rectangular ribbed tread and metal grid visible on the T182.
            a.pad('rubber',(x,.151,z),(.131,.162,.031),.012)
            for j in range(6):a.box('charcoal',(x,.09+j*.025,z+.017),(.124,.006,.006))
            for j in (-1,0,1):a.box('charcoal',(x+j*.037,.15,z+.017),(.006,.144,.006))
            a.pin('bezel',x-.068,.071,z+.013,.014,.136,0)
        if moving:
            o.pedal(a,side,lr,(x,.023,z-.041),.155)


def wheel(o,b,pv,r):
    """Individual wheel silhouettes and control heads in the moving kit."""
    x,y,z=pv
    k,d=o.id,o.s.deck
    b.pin('zinc',x,y,-.406,.014,.184)
    if d=='pilatus':
        # Inverted grips hang from the top spar on the PRIME flight deck.
        taper(b,'bone',x,y,z,.057,.137,.089,.072)
        b.pad('alloy',(x,y+.01,z+.036),(.035,.076,.007),.006)
        for u in SIDES:
            b.line('bone',.021,(x,y+.047,z),(x+u*r*.59,y+.079,z),(x+u*r*.78,y+.074,z))
            gx=x+u*r
            b.line('rubber',.026,(x+u*r*.76,y+.075,z),(gx,y+.05,z),(gx,y-.042,z+.025))
            b.pad('bezel',(gx,y+.067,z+.012),(.065,.051,.066),.021)
            b.pin('amber',gx-u*.014,y+.049,z+.045,.008,.005)
            b.pin('charcoal',gx,y+.087,z+.011,.011,.013,1)
        return
    if d in PISTON or d=='van':
        profile=((.15,-.042),(.92,-.039),(1,-.03),(.794,.07))
        height=.113
        face='alloy' if d=='skylane' else 'grey'
    elif d in ('pa28','pa44','malibu'):
        profile=((.21,-.027),(.636,-.046),(.887,-.048),(.985,-.033),(.971,.019),(.845,.087))
        height=.129
        face='ash' if d=='pa28' else 'charcoal'
    elif d=='beech':
        profile=((.28,-.039),(.862,-.041),(1,-.028),(.831,.094))
        height=.117
        face='ivory'
    elif d=='king':
        profile=((.26,-.023),(.761,-.055),(.938,-.046),(1,-.008),(.786,.084))
        height=.107
        face='bezel'
    elif d=='tbm':
        profile=((.24,-.019),(.638,-.057),(.908,-.052),(.97,-.02),(.923,.071))
        height=.111
        face='ink'
    else:
        profile=((.3,-.039),(.836,-.042),(.949,-.024),(.87,.082))
        height=.113
        face='grey'
    mat='bone' if d=='beech' else 'bezel'
    bottom=min(u[1] for u in profile)
    hub=.107 if d in ('beech','kodiak','kodiak9','king') else .077
    cy=y+bottom+height*.46
    taper(b,mat,x,cy,z,hub,height,hub*.602,.064)
    taper(b,face,x,cy,z+.033,hub*.842,height*.847,hub*.493,.008,.003)
    if d=='king':
        b.pin('chrome',x,cy,z+.037,.028,.003)
        b.pin('ink',x,cy,z+.04,.026,.004)
        b.box('red',(x,cy,z+.045),(.033,.003,.002))
    if k=='bonanza':
        b.pad('charcoal',(x,cy,z+.04),(.064,.078,.009),.016)
        b.pin('chrome',x,cy+.014,z+.045,.012,.003)
    elif k=='baron' and x<0:
        # Recessed pilot timer on the TH-2331 wheel.
        b.pad('grey',(x,cy,z+.039),(.062,.079,.009),.008)
        b.box('ink',(x,cy+.004,z+.045),(.046,.017,.004))
        b.box('ash',(x,cy+.004,z+.048),(.039,.013,.002))
        for j in (-1,0,1):b.pin('bone',x+.014*j,cy-.016,z+.044,.004,.006)
    elif d in ('pa28','pa44','malibu','beech'):
        b.pin('chrome',x,cy-.013,z+.037,.017,.003)
        b.pin('bezel',x,cy-.013,z+.04,.014,.002)
    if d in ('kodiak','kodiak9'):
        for i in range(3):b.box('alloy',(x,cy+.013-i*.009,z+.039),(.028+i*.009,.003,.004))
    for u in SIDES:
        pts=[(x+u*s*r,y+v,z) for s,v in profile]
        b.line(mat,.016,*pts)
        gx,gy,_=pts[-1]
        b.rod(mat if d=='beech' else 'rubber',pts[-2],pts[-1],.022)
        if d=='king':
            b.line('chrome',.004,*[(xx,yy-.006,z+.015) for xx,yy,_ in pts])
        b.pad(mat,(gx,gy,z),(.054,.04,.058),.015)
        if u<0 or d not in PISTON:
            b.pin('red' if u<0 else 'grey',gx+u*.011,gy,z+.029,.006,.004)
        if u<0:
            for j in (-1,1):
                b.box('charcoal',(gx+j*.006,gy+.022,z),(.009,.009,.029))
                b.box('fog',(gx+j*.006,gy+.027,z-.006),(.006,.0015,.005))
        if d in ('pa28','pa44','king','malibu'):
            b.pin('grey',gx-u*.009,gy+.016,z-.011,.008,.015,1)
        if k in ('baron','bonanza') and x<0 and u>0:
            b.pin('charcoal',gx,gy+.016,z,.009,.023,1)
            b.pin('grey',gx,gy-.009,z+.029,.014,.006)
            for j in (-1,0,1):
                b.box('bezel',(gx,gy-.009+j*.006,z+.036),(.017,.002,.002))


def vernier(b,x,y,symbol):
    c={'T':'bezel','P':'blue','R':'red'}[symbol]
    b.pin('alloy',x,y,-.361,.016,.013)
    b.pin(c,x,y,-.352,.02,.03)
    if symbol=='R':
        for j in range(8):
            b.pin(c,x+.019*cos(j*pi/4),y+.019*sin(j*pi/4),-.353,.004,.03)
    if symbol=='T':
        b.pin('chrome',x,y,-.337,.021,.004)
        b.pin('grey',x,y,-.321,.016,.005)
    else:
        b.pin('chrome',x,y,-.324,.011,.007)
        b.pin(c,x,y,-.317,.007,.004)


def grip(o,b,x,y,z,symbol,n):
    d=o.s.deck
    c={'T':'bezel','P':'blue','C':'red','R':'red'}[symbol]
    if symbol=='T' and o.id=='bonanza':
        b.pin('bezel',x-.030,y,z,.021,.066,0)
        b.pin('grey',x-.029,y,z,.022,.026,0)
        b.pin('charcoal',x-.002,y,z,.023,.004,0)
    elif symbol=='T' and o.id=='baron':
        # Black paired Beech handles, with a short return towards the crew.
        b.rod('alloy',(x,y-.034,z),(x,y,z+.024),.007)
        b.pad('bezel',(x,y,z+.014),(.022,.033,.068),.011,0)
        b.pin('charcoal',x-.01,y,z+.043,.018,.02,0)
    elif symbol=='T' and d in ('pa28','pa44','diamond','beech','king'):
        width=.021 if n>=4 else .042 if n==1 else .022
        radius=.021 if d in ('pa28','pa44') else .028 if d=='diamond' else .024
        b.pin(c,x-width/2,y,z,radius,width,0)
        if d=='diamond':
            b.pin('alloy',x-.004,y,z,radius+.001,.008,0)
        if d=='king':
            # Power handles sit on black triangular housings.
            b.loft('bezel',[[(x+u,y+v,z+t) for v,t in
                    ((-.014,-.017),(-.042,-.006),(-.042,.006),(-.014,.017))]
                    for u in (-.009,.009)])
            for j in (-1,1):
                b.pin('zinc',x-.0095,y-.031,z+j*.005,.002,.019,0)
    elif symbol=='T' and d in ('pilatus','tbm'):
        width=.078 if d=='pilatus' else .058
        b.pad(c,(x,y,z),(width,.048,.064),.019,0,.009)
        b.pad('grey',(x,y+.02,z),(width*.86,.017,.052),.008,1)
        if d=='pilatus':
            for u in SIDES:
                b.pad('alloy',(x+u*.033,y,z),(.007,.052,.066),.017,0)
        b.pad('alloy',(x,y-.027,z+.019),(width*.728,.012,.029),.005,1)
    elif symbol=='T' and d=='malibu' and o.s.power=='TC':
        b.rod(c,(x-.041,y,z),(x+.008,y,z),.023)
        b.pin('grey',x-.044,y,z,.012,.004,0)
    elif symbol=='T' and d=='cirrus':
        b.pad('bezel',(x-.014,y,z),(.051,.038,.079),.018,0,.012)
        b.pad('alloy',(x-.014,y+.02,z),(.041,.006,.054),.012,1)
        # The G7+ TO/GA switch is under the grip.
    elif symbol=='T' and d=='malibu':
        b.pin('bezel',x-.028,y,z,.023,.039,0)
        b.pin('chrome',x-.025,y,z,.024,.006,0)
    elif symbol=='T' and d=='van':
        b.pad('bezel',(x-.017,y,z),(.052,.042,.048),.016,1)
        b.pin('grey',x-.045,y,z,.011,.008,0)
        b.box('chrome',(x-.015,y+.021,z-.011),(.038,.003,.005))
    elif symbol=='T' and d in ('kodiak','kodiak9'):
        b.pin('charcoal',x-.048,y,z,.021,.056,0)
        b.pin('alloy',x+.006,y,z,.022,.003,0)
        for i in range(3):
            b.pin('bezel',x-.045+i*.016,y,z,.0216,.003,0)
    elif symbol=='P':
        b.pad(c,(x,y,z),(.022,.052,.036),.009,0)
        b.box('ivory',(x,y+.017,z+.019),(.014,.004,.002))
    else:
        b.pin(c,x-.01,y,z,.019,.02,0)
        for i in range(6):
            b.pin(c,x-.01,y+.018*sin(i*pi/3),z+.018*cos(i*pi/3),.004,.02,0)
        b.box('ivory',(x,y+.022,z),(.012,.002,.006))


def keys(a,x,y,z,cols,rows,step=.026,face=True):
    for i in range(cols):
        u=x+step*(i-(cols-1)/2)
        for j in range(rows):
            f=.017*(j-(rows-1)/2)
            if face:
                a.box('charcoal',(u,y+f,z),(step-.003,.015,.012))
                a.box('cream',(u,y+f,z+.006),(.008,.002,.001))
            else:
                a.box('grey',(u,y,z+f),(step-.003,.012,.015))
                a.box('cream',(u,y+.006,z+f),(.008,.001,.002))


def register(a,x,y,z,r):
    a.pin('chrome',x,y,z,r,.013)
    a.pin('bezel',x,y,z+.013,r*.85,.008)
    a.pin('grey',x,y,z+.021,r*.74,.008)
    a.pin('ink',x,y,z+.029,r*.51,.005)


def instrument_fit(o,a):
    k,d=o.id,o.s.deck
    w,c=o.w,o.cap
    W=w*.905
    if d in PISTON:
        # Recessed right panel, twin covers, lower push-pull row and pilot vents.
        x=(W+.234)*.5
        a.pad('charcoal',(x,c-.146,-.483),(W-.298,.077,.012),.009)
        for i in SIDES:
            for j in SIDES:a.pin('zinc',x+i*(W-.322)*.5,c-.146+j*.028,-.478,.003,.005)
            xx=i*(w-.052)
            register(a,xx,c-.028,-.392,.029)
            a.pad('charcoal',(xx,c-.029,-.421),(.076,.067,.062),.028)
            a.pad('bezel',(i*(w-.052),.32,-.328),(.024,.156,.061),.013,0)
            for j in range(2):
                a.pin('chrome',i*(w-.064),.364-j*.031,-.328,.011,-i*.006,0)
                a.pin('ink',i*(w-.07),.364-j*.031,-.328,.007,-i*.002,0)
        for j in range(6):
            a.box('fog',(-.392,c-.102-.009*j,-.486),(.044 if j%3 else .037,.003,.003))
        if k!='c172':
            a.pad('red',(.248,c-.069,-.478),(.024,.035,.024),.004)
            a.pad('cream',(.282,c-.069,-.478),(.025,.016,.024),.003)
    elif d=='van':
        for sign in SIDES:register(a,sign*(W-.105),c-.196,-.485,.042)
        for j in range(4):
            for i in range(5):
                x=-W+.102+i*.039
                a.pin('chrome',x,c-.073-.032*j,-.484,.009,.02)
                a.pin('charcoal',x,c-.073-.032*j,-.466,.007,.009)
        # Left electrical wall. Recessed breaker rows and two bus rails.
        x=-w+.079
        a.pad('charcoal',(x,.456,-.237),(.044,.443,.395),.023,0)
        for i in range(10):
            z=-.39+i*.033
            for j in range(5):
                a.pin('bezel',x+.02,.323+j*.062,z,.012,.021,0)
                a.pin('grey',x+.039,.323+j*.062,z,.008,.004,0)
        for i in range(5):a.box('alloy',(x+.024,.349+.062*i,-.241),(.004,.004,.326))
    elif d=='beech':
        for side in SIDES:
            register(a,side*(W-.049),c-.194,-.453,.029)
        a.pin('charcoal',0,c+.035,-.546,.042,.096)
        o.round_gauge(a,0,c+.037,.031)
        if k=='bonanza':
            # Lower auxiliary gauges and a low rectangular climate controller.
            for x in (-.044,.03):o.round_gauge(a,x,c-.283,.031)
            a.pad('charcoal',(0,.32,-.012),(.163,.087,.021),.016)
            for i in range(6):
                a.pin('alloy',-.059+i*.023,.325,.001,.009,.003)
                a.pin('ink',-.059+i*.023,.325,.004,.007,.002)
            for side in SIDES:
                a.pin('bezel',side*(w-.061),.18,-.257,.079,-side*.015,0)
                a.pin('grey',side*(w-.076),.18,-.257,.028,-side*.008,0)
        for i in range(2 if k=='baron' else 0):
            u=.018+(i-(o.s.engines-1)*.5)*.073
            a.pad('charcoal',(u,c-.302,-.476),(.068,.087,.025),.009)
            for j in SIDES:
                a.pin('alloy',u+j*.014,c-.302,-.462,.009,.019)
                a.pin('grey',u+j*.014,c-.302,-.443,.006,.006)
    elif d in ('pa28','pa44'):
        if k=='pilot100i':
            # Lower audio and autopilot stack below G5 and the slim navigator.
            keys(a,-.049,c-.266,-.451,4,2)
            for side in SIDES:
                a.pin('zinc',-.049+side*.062,c-.264,-.466,.011,.029)
            a.pad('charcoal',(.056,c-.151,-.48),(.034,.149,.017),.005)
        else:
            # G5 on the far left of the photographed trainer panel.
            right=.251
            if k=='archerdx':
                a.pad('charcoal',(right,c-.137,-.482),(.208,.109,.013),.009)
                a.box('cream',(right-.033,c-.118,-.474),(.068,.024,.004))
                for i in range(3):a.pin('grey',right+.035*i,c-.171,-.476,.009,.015)
            elif k=='seminole':
                for i in range(2):
                    keys(a,right+i*.06,c-.13,-.471,2,5,.023)
                    a.pin('alloy',right+i*.06,c-.207,-.48,.009,.022)
            else:
                a.pad('bay',(right,c-.161,-.479),(.19,.138,.014),.012)
                a.box('cream',(right,c-.139,-.469),(.109,.008,.003))
    elif d=='diamond':
        for side in SIDES:register(a,side*(W-.047),c-.193,-.455,.034)
        if k in ('da50','da62'):
            diamond_bus(o,a,W,c)
            return
        ix={'da40':-.209,'da42':-.196}[k]
        yy=c+.048 if k in ('da40','da42') else c-.308
        a.pad('red',(ix,yy,-.47),(.03,.047,.027),.006)
        a.pin('ink',ix,yy,-.455,.009,.011)
        for j in range(4):
            a.box('ivory',(ix-(j+1)*.019,yy,-.462),(.012,.029,.018))
        for j in range(o.s.engines):
            a.pin('alloy',-.224-j*.038,c-.308,-.478,.013,.023)
    elif d=='cirrus':
        # Satin return below the pair of touch controllers.
        for side in SIDES:
            register(a,side*.417,c-.155,-.48,.038)
            a.pad('charcoal',(side*.309,c-.27,-.475),(.297,.04,.024),.015)
        a.pad('alloy',(0,c-.318,-.482),(.326,.134,.026),.017)
        keys(a,0,c-.418,-.454,6,2)
        for u in SIDES:a.pin('grey',u*.099,c-.418,-.477,.016,.039)
    elif d=='king':
        # Fusion installation with a full-width annunciator strip.
        keys(a,0,c-.282,-.463,10,2,.025)
        for side in SIDES:
            a.pad('bezel',(side*.264,c-.289,-.48),(.16,.074,.019),.012)
            for j in range(4):
                u=side*(.208+.036*j)
                a.pin('chrome',u,c-.29,-.469,.009,.017)
                a.box('fog',(u,c-.309,-.461),(.023,.004,.004))
    elif d in ('kodiak','kodiak9'):
        a.pad('blue',(-.209,c-.382,-.469),(.214,.046,.013),.006)
        for j in range(6):
            a.pin('chrome',-.294+.034*j,c-.382,-.461,.011,.024)
        a.pad('bezel',(.202,c-.36,-.477),(.101,.075,.02),.009)
        a.pad('grey',(.202,c-.36,-.465),(.089,.062,.004),.003)
        if k=='kodiak900':
            for j in range(4):
                a.box('ivory',(-.192+.126*j,c-.045,-.436),(.069,.004,.007))
    elif d=='malibu':
        if k=='m700':
            for u in SIDES:a.pin('grey',u*.169,c-.258,-.474,.014,.043)
        else:
            keys(a,0,c-.048,-.432,8,1,.022)
        if k=='m350':
            for i in range(3):
                a.pin('grey',.107+i*.029,c-.372,-.48,.011,.026)
    elif d in ('tbm','pilatus'):
        if k=='tbm960':
            a.pad('charcoal',(0,c+.085,-.522),(.165,.089,.121),.041)
            a.pin('amber',0,c+.088,-.461,.027,.013)
            a.pin('red',0,c+.088,-.448,.019,.006)
        elif k=='tbm910':
            keys(a,0,c-.299,-.453,6,3)
        else:
            o.round_gauge(a,-.52,c-.161,.046)
            a.pad('alloy',(0,c+.003,-.484),(.707,.074,.048),.017)
            for sign in SIDES:keys(a,sign*.239,c+.007,-.453,5,2)
        for sign in SIDES:register(a,sign*(W-.04),c-.195,-.459,.026)


def bulkhead(o,a):
    s,w,h=o.s,o.w,o.h
    end=s.end
    if s.deck in ('sky','skylane'):
        sill=.66*h
        a.pad('shell',(0,sill/2,end),(2*w,sill,.059),.076)
        a.pad('charcoal',(0,sill,end-.023),(w*1.91,.051,.086),.023)
        for u in SIDES:
            a.loft('shell',[[(u*x,y,z) for x,y in
                             ((w,.69*h),(w-.098,.67*h),(w*.693,h-.036),(w,h))]
                             for z in (end-.043,end+.004)])
            a.rod('ash',(u*(w-.1),sill,end-.041),(u*w*.686,h-.047,end-.041),.028)
        a.pad('shell',(0,h-.021,end-.016),(w*1.51,.077,.061),.025)
    else:
        a.pad('shell',(0,h*.496,end),(2*w,h,.05),.204)
        if s.deck=='cirrus':
            # Recessed tail lining with a central head-pad fairing.
            a.pad('bone',(0,h*.49,end-.032),(1.82*w,.88*h,.042),.193)
            a.pad('ash',(0,h*.673,end-.062),(.368,.416,.071),.113)
        else:
            a.pad('ash',(0,h*.49,end-.032),(1.84*w,.89*h,.04),.181)
    a.pad('edge',(0,h*.28,end-.064),(1.54*w,.39*h,.03),.095)


def socket(a,x,y,z,side):
    a.pad('bezel',(x,y,z),(.014,.062,.117),.012,0)
    for i in SIDES:
        a.pin('alloy',x-side*.008,y,z+.031*i,.014,-side*.005,0)
        a.pin('ink',x-side*.013,y,z+.031*i,.009,-side*.003,0)


def cup(a,x,y,z,r=.042):
    # Deep rim and dark well, above the ledge surface.
    for rr,dy,l,mat in ((r,.0,.009,'alloy'),(r*.91,.009,.005,'chrome'),(r*.79,.014,.002,'ink')):
        a.pin(mat,x,y+dy,z,rr,l,1)


def reveal(o,a,u,z,bw,bh,r,y,index,base):
    d,k,w=o.s.deck,o.id,o.w
    x=u*(w-.052)
    if d in ('sky','skylane','station'):
        # Moulded door pull and cup pocket below the rear glazing.
        a.pad('charcoal',(x,base-.181,z),(.061,.207,bw*.745),.052,0)
        a.pad('ash',(x-u*.04,base-.143,z),(.048,.058,bw*.54),.021,0)
        if d!='sky':
            t=z-.192
            a.pin('bone',x-u*.02,base-.138,t,.052,.125,1)
            cup(a,x-u*.02,base-.013,t)
        else:
            a.line('bezel',.011,(x-u*.041,base-.163,z-.145),
                   (x-u*.05,base-.1,z-.105),(x-u*.042,base-.1,z+.083))
    elif d=='king':
        # Separate shadow ring and raised inner bead on the circular window.
        sections=[]
        for i in range(49):
            cs,sn=cos(tau*i/48),sin(tau*i/48)
            sections.append([(u*(w-dx),y+(bh/2+dr)*sn,z+(bw/2+dr)*cs)
                             for dx,dr in ((.018,0),(.034,.004),(.031,.015),(.016,.021))])
        # Quarter arcs give a nonzero projection on the first rim normal.
        for j in range(0,48,12):
            a.loft('ash',sections[j:j+13],False)
        a.rod('edge',(u*(w-.076),base-.092,z-.234),(u*(w-.076),base-.092,z+.234),.009)
    elif d in ('pa28','pa44','beech','cirrus','diamond'):
        # A ledge following the lower part of the window surround.
        a.pad('charcoal' if d in ('diamond','cirrus') else 'ash',
              (x,base-.118,z),(.059,.086,bw*.769),.041,0)
        if not index:socket(a,x-u*.038,base-.182,z-.113,u)
        if d=='diamond':
            a.rod('edge',(x-u*.031,base-.111,z-bw*.327),(x-u*.031,base-.111,z+bw*.327),.003)
    elif d in ('malibu','tbm','pilatus'):
        if k in ('m700','m500','tbm960','pc12pro'):
            # Pleated shade partly raised, clear of the central sight line.
            n=5 if k=='m700' else 2
            for j in range(n):
                a.box('bone',(x,y+bh*.5-.009*j,z),(.021,.007,bw*.864))
            a.pad('alloy',(x,y+bh*.5-n*.009,z),(.024,.012,bw*.879),.005,0)
            a.box('ash',(x-u*.013,y+bh*.5-n*.009,z),(.007,.016,.066))
    elif d in ('kodiak','kodiak9','van'):
        a.pad('ash',(x,base-.193,z),(.054,.287,bw*.888),.039,0)
        if d in ('kodiak','kodiak9'):
            socket(a,x-u*.034,base-.138,z-.122,u)
            if d=='kodiak9':
                a.pin('chrome',x-u*.031,base-.143,z+.003,.021,-u*.009,0)
                a.pin('bezel',x-u*.04,base-.143,z+.003,.014,-u*.003,0)
        if k=='c208b':socket(a,x-u*.034,base-.143,z+.047,u)


def roof_fit(o,a):
    k,d,h,w=o.id,o.s.deck,o.h,o.w
    if k=='sr22t':
        # Optional oxygen manifold in the ceiling, four distribution ports.
        a.pad('ash',(0,h-.033,.782),(.267,.036,.139),.056,1)
        a.pin('lamp',0,h-.052,.782,.038,-.006,1)
        for side in SIDES:
            for t in SIDES:
                x,z=side*.086,.782+t*.028
                a.pin('alloy',x,h-.052,z,.017,-.006,1)
                a.pin('charcoal',x,h-.058,z,.011,-.004,1)
    elif k=='c182t':
        a.pad('ash',(0,h-.039,-.017),(.312,.039,.237),.049,1)
        a.pin('bezel',0,h-.059,-.038,.041,-.008,1)
        a.pin('ink',0,h-.067,-.038,.035,-.004,1)
        a.rod('ivory',(0,h-.072,-.038),(.023,h-.072,-.052),.003)
        for side in SIDES:
            for x,y,z in ((side*.101,h-.059,-.025),(side*(w-.112),h-.096,1.114)):
                a.pin('alloy',x,y,z,.021,-.011,1)
                a.pin('bezel',x,y-.011,z,.012,-.003,1)
    elif d=='van':
        a.pad('charcoal',(0,h-.04,-.013),(.48,.036,.324),.043,1)
        for u in SIDES:
            x=u*.154
            a.pin('zinc',x,h-.06,.027,.067,-.004,1)
            a.pin('ink',x,h-.064,.027,.056,-.005,1)
            a.pad('bezel',(x,h-.077,.027),(.037,.026,.123),.012,1)
            a.box('ivory',(x,h-.091,.056),(.008,.002,.04))
        a.pin('chrome',0,h-.06,-.092,.034,-.018,1)
    elif d=='tbm':
        for sign in SIDES:
            x=sign*(w-.072)
            a.pad('charcoal',(x,.318,-.254),(.021,.331,.268),.029,0)
            for i in range(6):
                a.box('ash',(x-sign*.012,.213+.039*i,-.251),(.003,.004,.21))
            a.line('alloy',.019,(x,.561,-.275),(x-sign*.048,.604,-.185),
                   (x-sign*.048,.625,-.033),(x,.608,.031))
    elif d in ('kodiak','kodiak9','king'):
        for z,n in o.s.rows:
            for u in SIDES:
                x=u*w*.796
                a.pin('ash',x,h-.021,z,.053,-.021,1)
                a.pin('alloy',x,h-.042,z,.034,-.009,1)
                a.pin('bezel',x,h-.051,z,.026,-.004,1)
                if d!='king':a.pin('lamp',x,h-.046,z+.101,.019,-.008,1)


def trim_wheel(a,x,y,z,r):
    a.pin('rubber',x,y,z,r,.026,0)
    a.pin('zinc',x-.003,y,z,r*.63,.032,0)
    for i in range(16):
        t=tau*i/16
        a.pin('grey',x,y+r*sin(t),z+r*cos(t),.004,.026,0)


def console(o,a):
    k,d,c=o.id,o.s.deck,o.cap
    y=min(.417,c-.399)
    if d in PISTON:
        # Narrow vertical trim pedestal and a mechanical position index.
        top=c-.431
        a.pad('charcoal',(0,top*.5,-.441),(.163,top,.137),.019,2)
        trim_wheel(a,-.064,top-.097,-.373,.073)
        for j in range(9):
            a.box('ivory',(-.027,top-.041-j*.017,-.371),(.011 if j%2 else .017,.003,.003))
        a.pin('bezel',.032,top-.127,-.373,.028,.023)
        a.box('alloy',(.032,top-.147,-.347),(.013,.063,.009))
        if k=='c206':
            a.pad('charcoal',(0,.081,-.277),(.159,.112,.212),.023,1)
            a.pin('grey',0,.133,-.259,.052,.009,1)
            a.box('red',(0,.155,-.253),(.019,.024,.082))
        return
    if d=='king':
        # Separate keypad aft of the six power and propeller lanes.
        a.pad('bezel',(0,y+.024,.064),(.174,.048,.171),.019,1)
        keys(a,0,y+.051,.062,6,6,.024,False)
        trim_wheel(a,-.119,y-.004,-.185,.081)
        for j in range(5):
            a.box('ivory',(-.082,y+.015,-.253-.017*j),(.008,.002,.005))
    elif d in ('kodiak','kodiak9','van'):
        trim_wheel(a,-.088,y-.009,-.188,.064)
        if d=='van':trim_wheel(a,.067,y-.009,-.188,.064)
        a.pad('charcoal',(0,y*.5,-.012),(.179,y,.061),.022)
        a.pin('bezel',0,y-.104,.018,.039,.019)
        a.pin('red',0,y-.104,.036,.026,.019)
    elif d=='malibu':
        trim_wheel(a,-.079,y-.012,-.178,.063)
        if k=='m350':
            a.pin('grey',.054,y+.016,-.191,.014,.025,1)
        if k=='m700':
            a.box('alloy',(-.055,y+.014,-.276),(.007,.005,.122))
            keys(a,0,y+.016,-.135,4,2,.021,False)
    elif d=='diamond':
        a.pad('charcoal',(0,y*.49,.089),(.166,y*.98,.274),.021,1)
        if k in ('da50','da62'):
            trim_wheel(a,-.013,y-.011,-.088,.058)
            a.pad('ink',(0,y+.014,-.364),(.14,.015,.086),.009,1)
            if k=='da62':
                a.pin('alloy',0,y+.021,-.38,.022,.012,1)
                a.pin('grey',0,y+.033,-.38,.019,.013,1)
                for u in SIDES:
                    a.box('bezel',(u*.038,y+.023,-.357),(.009,.004,.052))
                    a.pin('zinc',u*.038-.014,y+.033,-.346,.009,.028,0)
            else:
                a.box('alloy',(.031,y+.023,-.365),(.024,.003,.066))
                a.box('ink',(.031,y+.025,-.365),(.013,.003,.058))
                a.pin('charcoal',-.05,y+.032,-.366,.011,.044,0)
        else:
            a.pin('chrome',-.039,y-.007,-.074,.034,.009,1)
            a.pin('ink',-.039,y+.002,-.074,.03,.009,1)
            a.pad('grey',(-.039,y+.014,-.074),(.013,.009,.047),.004,1)
        a.pad('rubber',(0,y,.161),(.145,.036,.128),.027,1)
        for i in range(o.s.engines):
            x=(i-(o.s.engines-1)*.5)*.056
            a.pad('bezel',(x,y,.041),(.042,.013,.073),.006,1)
            a.box('red',(x,y+.01,.041),(.019,.009,.033))
    elif d=='cirrus':
        a.pin('alloy',0,y+.011,-.098,.05,.006,1)
        a.pin('ink',0,y+.017,-.098,.044,.006,1)
        a.box('red',(0,y+.031,-.098),(.021,.015,.073))
        a.pad('charcoal',(0,y+.019,.111),(.171,.052,.218),.037,1)
        a.pad('suede',(0,y+.046,.111),(.139,.029,.193),.031,1)
    elif d in ('pa28','pa44'):
        a.pad('bezel',(0,.11,.294),(.074,.201,.161),.019)
        if k=='archerdx':
            a.pad('alloy',(0,y+.011,-.264),(.087,.006,.145),.011,1)
            a.box('ink',(0,y+.015,-.264),(.017,.003,.116))
        else:
            for u in SIDES:a.box('ivory',(u*.078,y+.011,-.266),(.004,.003,.171))
    elif d=='beech':
        for j in range(o.s.engines):
            a.pin('alloy',.019+j*.039,y+.012,-.106,.016,.011,1)
            a.pin('bezel',.019+j*.039,y+.023,-.106,.012,.016,1)
    elif d=='tbm':
        if k=='tbm910':
            # The condition leg connects to the power run of the h gate.
            a.box('ink',(.036,y+.013,-.211),(.015,.004,.14))
            a.box('ink',(.018,y+.013,-.198),(.036,.004,.013))
        else:
            keys(a,.051,y+.016,-.298,2,3,.023,False)
        a.pin('chrome',0,y*.532,.263,.076,.005)
        a.pin('bezel',0,y*.532,.268,.069,.012)
        a.line('grey',.012,(-.041,y*.532+.03,.287),(.041,y*.532-.03,.287))
    for i in range(7):
        for side in SIDES:
            x=(o.s.engines*len(o.s.power)*.012+.009)*side
            a.box('ivory',(x,y+.014,-.323+i*.019),(.006,.002,.004))


def upholstery(o,a,x,z,width,base,top,direction,crew):
    s,d,k=o.s,o.s.deck,o.id
    side=-1 if x<0 else 1
    back=z+.196*direction
    front=back-.092*direction
    y=(top+base)*.5
    height=top-base
    mat=s.trim
    if d=='diamond':
        # Integrated winged headrest and laterally stitched seat inserts.
        taper(a,mat,x,top+.026,back-.016*direction,width*.702,.173,width*.526,.153,.049)
        a.pad(mat,(x,top+.015,front),(.197,.117,.046),.042,2,.016)
        for i in range(6):
            yy=y+(i-2.5)*height*.105
            if k=='da40':
                a.pad(mat,(x,yy,front),(width*.554,height*.099,.024),.015,2,.009)
            else:
                a.rod('edge',(x-width*.247,yy,front),(x+width*.247,yy,front),.002)
        if k!='da40':
            for t in SIDES:
                a.line('edge',.002,(x+t*width*.31,base+.04,front),
                       (x+t*width*.359,y,front-direction*.026),(x+t*width*.283,top+.025,front))
                a.pad('suede',(x+t*width*.165,base+.002,z-.048*direction),
                      (width*.31,.009,.266),.021,1)
    elif k in ('archerdx','pilot100i','seminole'):
        # Low, one-piece trainer backs; no projecting head restraint.
        a.pad(mat,(x,top-.015,back),(width*.953,.144,.146),.063,2,.04)
        for q in SIDES:
            a.line('edge',.002,(x+q*width*.206,y-.123,front),
                   (x+q*width*.206,y+.037,front),(x+q*width*.152,y+.122,front))
    elif d=='cirrus' and not crew and x==0:
        a.pad(mat,(0,top-.017,back),(.239,.109,.131),.047,2,.026)
        a.pad('suede',(0,y,front),(.193,.332,.037),.041)
    elif d in ('sky','station','skylane','kodiak','kodiak9','beech','king') or k=='archerlx':
        for t in SIDES:
            a.pin('chrome',x+t*.059,top+.041,back,.009,.047,1)
        w=width*(.587 if d in PISTON else .68)
        a.pad(mat,(x,top+.111,back),(w,.105,.145),.047,2,.034)
        a.pad(mat,(x,top+.106,back-.066*direction),(w*.894,.091,.032),.037,2,.012)
        if d=='station':
            a.pad('suede',(x,top+.068,back),(w*.777,.024,.154),.011,2)
        if d=='king':
            for u in SIDES:
                a.pad(mat,(x+u*width*.297,y-.094,front),
                      (width*.176,.337,.079),.04,2,.031)
    elif k=='c208':
        a.pad(mat,(x,top,back),(width*.748,.095,.14),.043)
        a.pad('charcoal',(x,y-.017,back+.104),(width*.742,.195,.033),.019)
        a.box('red',(x,y+.043,back+.122),(width*.573,.034,.003))
        a.box('bone',(x,y-.046,back+.125),(width*.539,.04,.003))
    else:
        a.pad(mat,(x,top+.054,back-direction*.015),(width*.696,.157,.164),.055,2,.044)
        if d in ('malibu','tbm','pilatus'):
            a.pad(mat,(x,top+.052,front),(width*.633,.132,.043),.037,2,.016)
        if d=='cirrus':
            a.pad('suede',(x,y+.07,front),(width*.637,.274,.024),.054)
            a.pad(mat,(x,y-.063,front-direction*.012),(width*.582,.343,.029),.043)
            for i in range(3):a.box('edge',(x,y-.154+i*.068,front-direction*.027),(width*.541,.003,.002))
    # Woven shoulder strap, guide and sliding buckle. Where the upper
    # attachment is hidden, show the accessible part on the seat only.
    if not (crew and s.style in ('sport','bucket')):
        seam='ash' if d in ('kodiak','kodiak9') else 'charcoal'
        dx=width*side
        offset=.043 if d in ('king','cirrus','malibu','tbm','pilatus') else .031
        path=[(x+dx*.356,top+.043,back-.065*direction),
              (x+dx*.307,top-.021,front-.043*direction),
              (x+dx*.057,y,front-offset*direction),
              (x-dx*.207,base+.105,front-.039*direction),
              (x-dx*.272,base+.022,z+.06*direction)]
        web(a,seam,path,.038)
        a.pad('bezel',path[0],(.063,.031,.024),.01)
        a.box('chrome',(path[3][0],path[3][1],path[3][2]-.004*direction),(.059,.023,.012))
        a.box('rubber',(path[3][0],path[3][1],path[3][2]-.011*direction),(.034,.009,.003))
    if crew and d in PISTON and k!='c206':
        a.pad('suede',(x,y-.092,back+.108),(width*.76,.227,.045),.026)
        a.box('edge',(x,y+.021,back+.124),(width*.681,.011,.017))
        a.pad('cream',(x,y+.044,back+.107),(width*.568,.056,.012),.006)
    if d in ('sky','station','skylane','pa28','pa44','kodiak','kodiak9','van','beech'):
        for u in SIDES:
            a.rod('edge',(x+u*width*.209,base+.004,z-.165*direction),
                  (x+u*width*.209,base+.004,z+.089*direction),.002)
    if d in ('beech','van','kodiak','kodiak9') and not crew:
        a.pad('charcoal',(x,.134,z),(width*.739,.238,.332),.027,1)
        a.pad('edge',(x,.137,z-.169*direction),(width*.628,.126,.012),.017)


def extinguisher(a,x,y,z):
    a.pin('red',x,y,z,.043,.279)
    a.pin('cream',x,y,z+.063,.044,.126)
    for j in (0,.211):a.pin('charcoal',x,y,z+.024+j,.046,.019)
    a.pin('alloy',x,y,z-.033,.017,.033)
    a.box('bezel',(x,y+.013,z-.031),(.017,.016,.085))


def table(a,x,y,z,side,depth,span,fold=False):
    # Stationary deployed table, kept inside the facing seats' knee bay.
    a.pad('walnut',(x,y,z),(depth,.022,span),.034,1)
    a.pad('suede',(x,y+.012,z),(depth-.025,.005,span-.027),.026,1)
    a.line('alloy',.012,(x+side*depth*.455,y-.231,z),
           (x+side*depth*.346,y-.104,z),(x-side*.16*depth,y-.013,z))
    if fold:
        a.box('walnut',(x,y+.015,z),(.009,.002,span-.017))
        for t in SIDES:a.pin('alloy',x,y+.008,z+t*span*.426-.027,.006,.054)


def cabin_fit(o,a):
    s,d,k=o.s,o.s.deck,o.id
    w,h=o.w,o.h
    base=.301 if h<1.25 else .345
    if d in PISTON:
        for u in SIDES:
            x=u*(w-.074)
            a.pad('charcoal',(x,.476,.089),(.068,.056,.332),.026,0)
            a.pad('ash',(x-u*.017,.483,.061),(.042,.063,.189),.018,0)
            a.box('alloy',(x-u*.038,.49,.065),(.003,.015,.101))
        if k=='c206':
            for y in (.32,.618,.886):
                a.pin('chrome',w-.064,y,1.355,.014,-.014,0)
            a.pad('bezel',(w-.076,.548,1.351),(.029,.053,.178),.021,0)
            a.pin('alloy',w-.101,.545,1.311,.012,.106)
    elif d in ('pa28','pa44'):
        extinguisher(a,0,.057,.402)
        if k=='pilot100i':
            for sign in SIDES:
                a.rod('alloy',(sign*.231,.036,.63),(sign*.231,.036,1.164),.017)
                a.box('ink',(sign*.233,.045,.762),(.04,.024,.13))
        else:
            a.pad(s.trim,(0,.213,.94),(.797,.145,.441),.052,1,.018)
        for sign in SIDES:
            a.pad('ash',(sign*(w-.072),.443,.938),(.061,.066,.298),.017,0)
    elif d=='diamond':
        if k=='da42':extinguisher(a,-.246,.058,.536)
        if k in ('da50','da62'):
            a.pad('charcoal',(0,.129,1.146),(.934,.124,.183),.024)
            for q in (-.46,.124,.46):a.pin('alloy',q-.023,.236,1.171,.029,.046,0)
        if k=='da62':
            for sign in SIDES:
                a.pad('charcoal',(sign*(w-.085),.309,1.573),(.082,.296,.318),.035,0)
                a.pad('grey',(sign*(w-.131),.341,1.531),(.021,.037,.131),.014,0)
        if k=='da40':
            a.pad('suede',(0,.197,1.001),(.896,.233,.319),.048,1)
    elif d=='cirrus':
        # Rear 60/40 bench base, centre release, forward console connections.
        a.pad('bezel',(0,.191,.609),(.168,.202,.167),.039)
        for u in SIDES:
            a.pin('chrome',u*.041,.234,.691,.018,.008)
            a.pin('charcoal',u*.041,.234,.699,.012,.003)
            a.box('alloy',(u*.035,.177,.693),(.041,.017,.005))
            a.box('ink',(u*.035,.177,.696),(.026,.009,.003))
        a.pin('alloy',.135,.241,1.17,.023,.045,0)

    elif d=='beech':
        mid=(s.rows[0][0]+s.rows[1][0])*.5
        a.pad('ash',(-w+.073,.437,mid),(.092,.268,.573),.036,0)
        for u in SIDES:cup(a,-w+.082,.571,mid+u*.179)
        if k=='baron':
            a.box('cream',(-w+.122,.513,mid),(.003,.007,.441))
            a.pad('walnut',(-w+.078,.354,mid),(.088,.443,.437),.038,0)
            a.box('chrome',(-w+.124,.526,mid),(.011,.023,.11))
            table(a,-w+.305,.591,mid,-1,.376,.434,True)
            for side in SIDES:
                a.rod('walnut',(side*(w-.078),.717,.534),(side*(w-.078),.717,s.end-.105),.013)
            for j in range(3):
                a.box('charcoal',((j-1)*.288,.71,s.end-.151),(.039,.874,.017))
            for j in range(3):
                a.box('charcoal',(0,.531+.236*j,s.end-.15),(.808,.035,.015))
        else:
            a.pad('suede',(w-.083,.46,mid),(.083,.083,.517),.03,0)
    elif d in ('king','van','kodiak','kodiak9'):
        for u in SIDES:
            # Two recessed floor tracks down the central walkway.
            x=u*max(.052,w-.592)
            if k=='kingair260':x=u*.064
            a.box('alloy',(x,.004,s.end*.5+.2),(.018,.008,s.end-.631))
            a.box('bezel',(x,.009,s.end*.5+.2),(.008,.003,s.end-.631))
        if k=='c208b':
            mid=(s.rows[0][0]+s.rows[1][0])*.5
            table(a,w-.363,.661,mid,1,.517,.392)
            for sign in SIDES:
                u=sign*(w-.086)
                for i in range(6):
                    a.pin('suede',u-sign*.025*i,h*.5,4.69+.019*(i%2),.024,.92*h,1)
        elif k=='kingair260':
            # Full-height refreshment cabinet across from the single seat.
            a.pad('walnut',(-.403,.396,1.111),(.393,.784,.529),.052,1)
            for i in range(3):
                a.pad('walnut',(-.197,.178+.229*i,1.111),(.023,.211,.463),.023,0)
                a.pin('chrome',-.184,.238+.229*i,1.063,.009,.094)
            for t in SIDES:cup(a,-.343,.788,1.111+t*.105)
            table(a,w-.314,.669,2.675,1,.407,.416)
        elif k=='kingair360':
            table(a,-w+.302,.683,1.695,-1,.398,.428,True)
            table(a,w-.302,.683,3.925,1,.398,.428,True)
        elif k=='kingair360er':
            # Compact transport seats leave the side tracks and aisle clear.
            for u in SIDES:
                a.rod('zinc',(u*.596,.638,.519),(u*.596,.638,5.797),.011)
            a.box('charcoal',(0,.027,3.477),(.227,.049,.093))
            for i in range(9):a.box('amber',((i-4)*.023,.053,3.477),(.009,.003,.037))
        elif d in ('kodiak','kodiak9'):
            for z,n in s.rows:
                for u in SIDES:
                    # Cylindrical release button on the aisle seat hinge.
                    x=u*.113
                    a.pin('alloy',x,.324,z+.123,.028,-u*.018,0)
                    a.pin('charcoal',x-u*.018,.324,z+.123,.018,-u*.009,0)
            if k=='kodiak900':
                a.pad('charcoal',(0,.845,s.end-.07),(.679,.645,.041),.063)
                a.pin('grey',.191,.785,s.end-.102,.028,.016)
    elif d in ('malibu','tbm','pilatus'):
        z=(s.rows[0][0]+s.rows[1][0])*.5
        for side in SIDES:
            x=side*(w-.085)
            a.pad('walnut',(x,.57,z),(.088,.069,.674),.021,0)
            for t in SIDES:cup(a,x,.604,z+.269*t,.041)
        if k=='m500':
            # Joined lower cushion and central filler on the aft pair.
            a.pad(s.trim,(0,.229,2.164),(.97,.134,.437),.042,1)
            a.pad(s.trim,(0,.591,2.34),(.109,.559,.151),.028)
        elif k=='m700':
            for side in SIDES:
                a.pad('charcoal',(side*(w-.126),.486,z),(.039,.123,.436),.017,0)
                a.box('alloy',(side*(w-.147),.493,z),(.005,.009,.101))
        elif k=='m350':
            table(a,w-.268,.66,z,1,.33,.429,True)
            for u in SIDES:socket(a,u*(w-.114),.391,z,u)
        elif k=='pc12pro':
            table(a,w-.338,.667,z,1,.461,.488,True)
            for u in SIDES:
                a.pad('walnut',(u*(w-.072),.461,3.267),(.069,.171,.421),.024,0)
        elif k=='tbm910':
            a.pad('charcoal',(-w+.168,.548,z),(.214,.023,.166),.022,1)
            cup(a,-w+.207,.561,z)
        elif k=='tbm960':
            # Local passenger control display occupies the window pillar.
            xp=w-.047
            zp=.50+2*(s.end-.50)/s.windows
            a.pad('bezel',(xp,.889,zp),(.037,.112,.151),.013,0)
            a.box('ink',(xp-.021,.889,zp),(.006,.088,.126))
            for q in SIDES:
                a.pin('grey',xp-.025,.89,zp+q*.029,.021,-.002,0)
                a.pin('bezel',xp-.027,.89,zp+q*.029,.016,-.002,0)
                a.box('ivory',(xp-.031,.897,zp+q*.029),(.003,.011,.003))
            table(a,-w+.272,.67,z,-1,.32,.412,True)
            extinguisher(a,w-.12,.084,-.387)


def seat_views(o):
    s,h,w=o.s,o.eye,o.w
    z,number=s.rows[0]
    start=.486
    if number<0:start=z+.026
    if o.id=='kingair260':start=2.04
    aim=(1.08 if len(s.rows)==1 else min(start+1.51,s.end-.38))
    eye_x=0 if number<0 or o.id=='kingair260' else -.042
    o.view([eye_x,h+.003,start],[0,.607,aim],91 if len(s.rows)==1 else 84)
    # Look diagonally over the shoulder of the aft row, instead of placing
    # the camera behind a solid head restraint and losing the flight deck.
    if o.id=='da62':
        # Above the middle bench, between the two third-row head restraints.
        o.view([0,o.h-.076,s.rows[-1][0]+.054],[0,.94,-.42],79)
        return
    if number==3 or o.id=='pilot100i':
        eye_x=w*.409
    elif o.id=='kingair360er':
        eye_x=-.184
    else:eye_x=0
    end=s.rows[-1][0]+.054
    o.view([eye_x,h+.031,end],[0,.657,-.42],79)


def flap_gate(o,a,b):
    """Pedestal gates pivot about a transverse pin. Panel switches travel
    down an index plate or rotate. The normalized input is continuous."""
    d,k=o.s.deck,o.id
    if d in ('van','king','kodiak','kodiak9','pilatus','tbm'):
        top=min(.417,o.cap-.399)
        # Aft of the condition levers on the King Air, alongside the
        # power quadrant on the other turboprops.
        x,z,rise,width,travel={
            'van':(.109,-.248,.075,.046,.78),
            'king':(.064,-.144,.073,.034,.65),
            'kodiak':(.103,-.224,.056,.039,.83),
            'kodiak9':(.103,-.224,.056,.039,.83),
            'pilatus':(.049,-.269,.06,.039,.91),
            'tbm':(.091,-.205,.062,.041,.86)}[d]
        pv=(x,top+.026,z)
        a.pad('charcoal',(x,top-.017,z+.018),(.042,.066,.135),.008,1)
        a.box('ink',(x,top+.017,z+.018),(.014,.003,.097))
        b.rod('chrome',pv,(x,top+.026+rise,z-.014),.006)
        count=3 if d in ('king','tbm') else 4
        for i in range(count):
            a.box('ivory',(x+.014,top+.018,z-.016+i*.024),(.009,.003,.004))
        y=top+.026+rise
        if d=='king':
            b.pad('ivory',(x,y,z-.014),(width,.022,.051),.009,0)
            b.box('bezel',(x,y+.011,z-.014),(.021,.002,.004))
        elif d in ('kodiak','kodiak9'):
            b.pad('ivory',(x,y,z-.014),(width,.016,.042),.007,1)
            b.pad('bezel',(x,y+.009,z-.014),(.029,.005,.018),.004,1)
        elif d=='pilatus':
            # Black slider block on the long parallel slot, right of power.
            b.pad('charcoal',(x,y,z-.014),(width,.026,.036),.009,1)
            b.box('grey',(x,y+.014,z-.014),(.027,.002,.004))
            for i in range(6):a.box('grey',(x,top+.019,z+.019+i*.006),(.013,.002,.002))
        elif d=='van':
            b.pin('ivory',x-width*.5,y,z-.014,.016,width,0)
            b.pin('grey',x-.004,y,z-.014,.017,.008,0)
        else:
            b.loft('ivory',[[ (x+t*width,y+v,z-.014+u)
                       for u,v in ((-.021,0),(-.014,.011),(.022,.006),(.022,-.004),(-.014,-.009))]
                       for t in (-.5,.5)])
        o.joint(b,'Flap handle','flaps',pv,(1,0,0),travel)
        return
    x=.153
    y=o.cap-.312
    pv=(x,y,-.445)
    if d in PISTON:
        # Detent strip and projecting paddle on the lower switch panel.
        a.pad('ink',(x,y,-.472),(.051,.126,.027),.008)
        for j in range(4):a.box('ivory',(x-.016,y+.029-.024*j,-.457),(.013,.003,.003))
        a.box('blue',(x+.016,y+.019,-.457),(.008,.044,.003))
        b.pin('zinc',x,y+.032,-.453,.006,.042)
        b.pad('ivory',(x,y+.032,-.41),(.047,.015,.026),.006)
        o.joint(b,'Flap handle','flaps',pv,(1,0,0),0,[0,-.074,0])
        return
    if d=='diamond':
        # Three separate position lights to the left of the small selector.
        for j in range(3):
            a.pin('bezel',x-.031,y+.023-.023*j,-.485,.009,.017)
            a.pin('green' if j==0 else 'grey',x-.031,y+.023-.023*j,-.47,.006,.006)
        b.pin('chrome',*pv,.005,.028)
        b.pad('charcoal',(x,y,-.414),(.043,.019,.027),.008)
        b.box('cream',(x,y+.011,-.414),(.029,.003,.004))
    elif d=='beech':
        b.pin('alloy',*pv,.006,.039)
        b.pad('ivory',(x,y,-.405),(.051,.015,.025),.006)
    else:
        a.pad('bezel',(x,y,-.479),(.059,.114,.02),.008)
        for j in range(4):a.box('cream',(x+.019,y+.034-.022*j,-.468),(.013,.003,.004))
        b.pin('zinc',*pv,.006,.027)
        b.pad('ivory',(x,y,-.415),(.037,.021,.041),.009,0)
    o.joint(b,'Flap handle','flaps',pv,(1,0,0),.63)


def diamond_bus(o,a,W,c):
    """Lower switch rail from the DA50 RG / DA62 panel photographs.

    Both have a clear bay immediately below the standby. The engine
    switches go under the PFD, not next to the flap-selector lights.
    """
    twin=o.id=='da62'
    y=c-.314
    n=o.s.engines
    a.pad('charcoal',(-.26,y,-.479),(.449,.079,.018),.007)
    for i in range(n):
        x=-.341+.046*i if twin else -.321
        a.pin('chrome',x,y,-.469,.021,.008)
        a.pin('grey',x,y,-.461,.015,.005)
        a.pin('alloy',x,y,-.456,.012,.003)
        a.box('ivory',(x,y+.027,-.468),(.035,.003,.003))
        u=-.394+i*.133
        a.pin('zinc',u,y,-.471,.009,.017)
        a.rod('alloy',(u,y,-.454),(u,y+.013,-.447),.004)
    for i in range(4):
        x=-.205+i*.037
        a.pad('bezel',(x,y,-.467),(.032,.054,.012),.005)
        a.box('red' if i==1 else 'ivory',(x,y+.003,-.454),(.021,.038,.016))
    # Small wheel-shaped gear selector under the centre stack.
    a.pin('chrome',-.019,y,-.489,.007,.037)
    a.pin('grey',-.027,y,-.448,.019,.016,0)
    a.pad('red',(-W+.117,c-.127,-.474),(.024,.044,.023),.004)
    a.pin('bezel',-W+.117,c-.124,-.459,.006,.004)
    for i in range(4):
        a.box('fog',(-W+.116,c-.174-i*.013,-.486),(.049,.003,.004))
    if twin:
        # Longer breaker rail, plus a placard between flap and breaker bays.
        for i in range(12):
            x=.287+.021*i
            a.pin('bezel',x,y,-.489,.008,.017)
            a.pin('grey',x,y,-.472,.005,.005)
            a.box('ivory',(x,y+.013,-.483),(.011,.002,.002))
        for j in range(6):
            a.box('ash',(.224,y+.02-.008*j,-.485),(.071,.002,.003))
    else:
        a.pin('blue',.036,y,-.486,.013,.023)
        for i in range(2):
            a.pin('grey',.237+.036*i,y,-.488,.012,.023)
        for i in range(8):
            x=.338+.026*i
            a.pin('bezel',x,y,-.486,.009,.019)
            a.pin('grey',x,y,-.467,.006,.005)
    a.pad('red',(.265 if twin else .305,y,-.476),(.013,.038,.019),.004)
