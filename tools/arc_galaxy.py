"""C-5 flight decks and selected load stations. See arc-galaxy.md for eras."""
from math import sin, cos, pi, tau
from executive_interiors import Parts, PALETTE, arc

PALETTE.update(gxBlue=(.085,.164,.26), gxDeck=(.052,.094,.159),
               gxSky=(.21,.36,.447), gxSeat=(.04,.082,.162),
               gxPanel=(.087,.102,.112), gxDark=(.02,.023,.025),
               gxGrey=(.163,.208,.212), gxTape=(.059,.287,.196),
               gxCork=(.385,.275,.18), gxKhaki=(.48,.422,.319),
               gxIns=(.336,.39,.37), gxNet=(.295,.205,.094),
               gxWarn=(.96,.588,.038), gxMoss=(.097,.135,.092))

X, Y, Z = (1,0,0), (0,1,0), (0,0,1)
SIDES=(-1,1)
AMP=('c5c','c5m')


def place(a,x=0,y=0,z=0,turn=0,tilt=0):
    """Rigid station frame. Positive quarter turn faces right when seated."""
    u,v=cos(turn),sin(turn)
    b,c=cos(tilt),sin(tilt)
    for points,_ in a.groups.values():
        points[:]=[(x+u*i-v*(b*k+c*j), y+b*j-c*k, z+v*i+u*(b*k+c*j))
                   for i,j,k in points]
    return a


def row(o,a,name,n,pitch):
    start=len(o.meshes)
    o.save(a,'Cabin '+name)
    for m in o.meshes[start:]:
        m['repeatZ']=[round(i*pitch,5) for i in range(n)]


def path(a,m,r,*pts):
    for p,q in zip(pts,pts[1:]):
        a.rod(m,p,q,r,8)


def rim(a,m,x,y,z,r,t,plane=2,n=20):
    # Sweep a circular tube without end caps.
    ring=[]
    for i in range(n+1):
        s,c=sin(tau*i/n),cos(tau*i/n)
        ring.append([(x+c*(r+h),y+s*(r+h),z+d) if plane==2 else
                     (x+c*(r+h),y+d,z+s*(r+h)) for h,d in
                     [(t*cos(j*tau/6),t*sin(j*tau/6)) for j in range(6)]])
    # Circumferential tangent is orthogonal to the first cross-section.
    for i in range(0,n,n//4):
        a.loft(m,ring[i:i+n//4+1],False)


def strap(a,m,width,*pts):
    a.loft(m,[[(x+i*width*.5,y+j*.002,z-j*.002)
               for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for x,y,z in pts])


def deck_shell(o,k):
    a=Parts()
    liner={'c5a':'gxSky','c5b':'gxBlue','c5c':'gxGrey','c5m':'gxPanel'}[k]
    a.box('gxDeck',(0,-.035,.61),(3.22,.07,3.98))
    a.box('gxIns',(0,1.03,2.57),(3.18,2.06,.07))
    a.pad('dark',(0,1,2.506),(.85,1.99,.056),.11)
    a.pad('gxGrey',(0,.996,2.465),(.761,1.93,.045),.085)
    a.box('alloy',(-.26,.91,2.42),(.158,.043,.044))
    # Wrap a raked crown over the windshield header and the side liners.
    def crown(t):
        return 1.55*sin(t),1.68+.461*cos(t)
    roof=[]
    for i in range(29):
        x,y=crown((i-14)*pi/28)
        roof.append([(x,y+d,z) for d,z in ((0,-.72),(.06,-.72),(.06,2.55),(0,2.55))])
    a.loft('alloy',roof)
    a.loft('alloy',[[(x,y,z) for y,z in ((1.779,-.77),(1.779,-.693),(2.153-.188*x*x,-.693),(2.153-.188*x*x,-.77))]
                    for x in [j*.144 for j in range(-9,10)]])
    a.box('gxPanel',(0,1.816,-.727),(2.43,.19,.136))
    a.box('dark',(0,1.92,-.652),(2.15,.184,.14))
    a.box(liner,(0,.57,-1.327),(2.51,1.14,.075))
    a.box('gxDark',(0,1.116,-1.107),(2.58,.054,.47))
    for d in SIDES:
        # Two primary posts bracket a narrow, open centre pane.
        for x,u in ((.219,.178),(1.265,1.16)):
            p=(d*x,1.13,-1.293)
            q=(d*u,1.763,-.721)
            a.rod('gxPanel',p,q,.056,10)
            path(a,'rubber',.012,(p[0]+.041*d,p[1],p[2]+.019),
                 (q[0]+.041*d,q[1],q[2]+.019))
            for j in range(8):
                h=.065+.122*j
                a.pin('alloy',d*(x+(u-x)*h),1.115+.633*h,-1.241+.572*h,.005,.017)
        a.box(liner,(d*1.547,.528,.964),(.092,1.056,3.18))
        a.box('gxGrey',(d*1.55,1.368,1.64),(.105,.66,1.808))
        # The forward quarterlights return from the front to the side sill.
        a.loft(liner,[[(d*(x+e),v,z) for e,v in ((-.045,0),(.054,0),(.054,y),(-.045,y))]
                      for x,y,z in ((1.248,1.145,-1.312),(1.549,1.05,-.617))])
        for z,b in ((-.628,-.316),(.271,.312),(.754,.753)):
            a.rod('gxPanel',(d*1.529,1.031,z),(d*1.513,1.695,b),.041)
        path(a,'dark',.052,(d*1.25,1.116,-1.293),(d*1.526,1.043,-.624),(d*1.53,1.043,.77))
        path(a,'gxPanel',.091,(d*1.14,1.788,-.737),(d*1.497,1.721,-.357),(d*1.52,1.707,2.53))
        a.box('gxPanel',(d*1.387,.385,.042),(.26,.77,1.47))
        a.pad('dark',(d*1.385,.788,.02),(.245,.04,1.34),.04,1)
        # Rail and sliding reading lamp underneath each side window.
        a.rod('chrome',(d*1.474,1,-.479),(d*1.474,1,.471),.011)
        a.rod('alloy',(d*1.484,1,-.459),(d*1.39,.942,-.407),.03)
        a.rod('cream',(d*1.391,.943,-.408),(d*1.38,.935,-.402),.026)
        for j in range(5):
            a.box('rubber',(d*1.379,.814,.07+j*.072),(.194,.012,.059))
            for i in range(3):
                a.pin('alloy',d*1.38+(i-1)*.06,.819,.07+j*.072,.014,.021,1)
        a.box('dark',(d*.78,.009,-.693),(.615,.018,.959))
        a.box('alloy',(d*.78,.02,-.862),(.576,.009,.48))
        # Clipboards, stowed or carrying a folded chart.
        a.box('gxPanel',(d*1.205,.889,-.854),(.106,.25,.092))
        a.pad('gxPanel',(d*1.285,.894,-.796),(.217,.318,.032),.021)
        if k=='c5b' or (k=='c5a' and d==1):
            a.box('ivory',(d*1.285,.894,-.776),(.192,.264,.01))
            for j in range(9):
                a.box('fog',(d*1.284,.99-j*.023,-.77),(.148 if j%3 else .096,.004,.003))
            a.box('alloy',(d*1.285,1.021,-.758),(.078,.035,.014))
        else:
            for j in range(2):
                dial(a,d*1.274,.842+.115*j,-.774,.043,j+.3)
        a.pad('gxDark',(d*.889,1.69,-.641),(.637,.117,.031),.028)
        for x in (.675,1.1):
            a.pin('chrome',d*x,1.748,-.657,.013,.053)
    # Port tiller, three spokes, hand knob and index.
    grip=Parts()
    rim(grip,'rubber',-1.367,.906,-.382,.125,.013,1)
    a.pin('gxDark',-1.367,.809,-.382,.041,.112,1)
    for i in range(3):
        t=tau*i/3+.53
        grip.rod('dark',(-1.367,.908,-.382),(-1.367+.123*cos(t),.906,-.382+.123*sin(t)),.011)
    grip.pin('alloy',-1.292,.908,-.48,.021,.035,1)
    o.joint(grip,'Captain tiller','steer',(-1.367,.906,-.382),(0,1,0),1.21)
    a.pad('gxPanel',(-1.147,.559,1.635),(.7,1.1,1.68),.049)
    a.box('gxDark',(-1.123,1.13,1.615),(.732,.046,1.713))
    for j in range(4):
        a.pad('gxGrey',(-.777,.613,1.03+.386*j),(.065,.824,.326),.025,0)
        a.box('chrome',(-.736,.874,1.03+.386*j),(.04,.03,.174))
    for j in range(3):
        a.pad('cream',(-.83,1.918,.867+.621*j),(.158,.025,.441),.03,1)
    # Angled side communications faces, map pockets and quick-release clips.
    for d in SIDES:
        a.pad('gxPanel',(d*1.382,.564,.059),(.271,.371,.54),.064,0)
        a.pad('gxGrey',(d*1.223,.577,.132),(.052,.251,.405),.027,0)
        a.box('rubber',(d*1.196,.693,.132),(.023,.035,.391))
        a.box('grey',(d*1.193,.713,.132),(.013,.047,.277))
        for j in range(7):
            a.box('gxGrey',(d*1.232,.529,-.584+.031*j),(.076,.178,.015))
        a.box('gxPanel',(d*.776,.622,-.94),(.396,.063,.128))
        for i in range(3):
            a.pin('alloy',d*(.697+.063*i),.627,-.881,.021,.026)
            a.pin('rubber',d*(.697+.063*i),.627,-.856,.014,.017)
        if k in AMP:
            for j in range(4):
                a.box('gxDark',(d*1.393,.817,.416+.048*j),(.163,.017,.044))
                for i in range(3):
                    a.box('gxGrey',(d*1.393+(i-1)*.049,.837,.416+.048*j),(.031,.029,.029))
        elif d==1:
            a.pad('gxPanel',(1.365,.88,-.381),(.219,.152,.227),.024,0)
            a.pad('bezel',(1.243,.88,-.381),(.049,.138,.191),.022,0)
            a.pad('ink',(1.213,.88,-.381),(.018,.114,.151),.019,0)
    if k=='c5a':
        a.pad('gxPanel',(1.298,.981,-.373),(.102,.062,.232),.013,0)
        for j in range(4):
            a.pin('alloy',1.232,.981,-.456+j*.052,.013,.016,0)
        u=Parts()
        u.pin('gxDark',1.195,.981,-.3,.019,.033,0)
        u.box('ivory',(1.194,.99,-.3),(.005,.016,.004))
        o.joint(u,'Auxiliary CRT gain','station',(1.213,.981,-.3),X,2.04)
    o.save(a,'Flight instruments windscreen and consoles')


def dial(a,x,y,z,r,t,kind=None,o=None):
    a.pin('gxDark',x,y,z,r,.014)
    a.pin('alloy',x,y,z+.013,r*.927,.005)
    a.pin('bezel',x,y,z+.017,r*.86,.005)
    if kind:
        o.displays.append(dict(kind=kind,centre=[x,y,z+.023],w=1.69*r,h=1.69*r))
        return
    for i in range(9):
        b=(i-4)*.588
        a.box('grey',(x+r*.71*sin(b),y+r*.71*cos(b),z+.0225),(.003,.0035,.0014))
    a.rod('ivory',(x,y,z+.024),(x+r*.64*sin(t),y+r*.64*cos(t),z+.024),.00165,6)
    a.pin('alloy',x,y,z+.022,.004,.004)


def keys(a,x,y,z,n,m,dx=.023,dy=.026):
    for i in range(n):
        for j in range(m):
            a.box('gxGrey' if j else 'alloy',(x+dx*(i-(n-1)*.5),y-j*dy,z),
                  (dx*.76,dy*.64,.008))


def knobs(a,x,y,z,n,dx=.04):
    for i in range(n):
        u=x+i*dx
        a.pin('alloy',u,y,z,.011,.009)
        a.pin('rubber',u,y,z+.008,.008,.012)
        a.box('ivory',(u,y+.003,z+.021),(.002,.008,.002))


def tapes(a,x,y,z,n,gap,h):
    for i in range(n):
        u=x+gap*(i-(n-1)/2)
        a.box('bezel',(u,y,z),(gap*.935,h,.014))
        a.box('gxPanel',(u,y,z+.008),(gap*.58,h*.92,.004))
        for j in range(12):
            a.box('grey',(u+gap*.18,y+(j-5.5)*h*.073,z+.011),
                  (gap*(.31 if j%3==0 else .167),.0017,.002))
        a.box('red',(u,y+h*.28,z+.012),(gap*.81,.006,.002))


def classics(o,k,a):
    blue=k=='c5b'
    for d in SIDES:
        x=.773*d
        a.pad('gxPanel' if not blue else 'dark',(x,.898,-.888),(.193,.355,.039),.018)
        for side in SIDES:
            u=x+.149*side
            tapes(a,u,.925,-.87,2,.043,.181)
            for i in (-1,1):
                a.box('orange',(u+.022*i,.924+i*.012,-.855),(.027,.004,.004))
            knobs(a,u-.02,.789,-.884,2)
            a.box('dark',(u,1.056,-.88),(.091,.049,.024))
            keys(a,u,1.067,-.862,3,2,.021,.02)
        for j,kind in enumerate(('hsi','attitude')):
            dial(a,x,.807+.165*j,-.863,.079,0,kind,o)
            knobs(a,x-.073,.738+.165*j,-.868,2,.146)
        dial(a,d*1.036,1.008,-.888,.051,.78)
        dial(a,d*1.038,.88,-.888,.054,1.37)
        keys(a,d*1.041,.778,-.872,4,2)
    # Hooded CRT to port of the vertical engine tape instruments.
    a.pad('rubber',(-.393,.86,-.88),(.244,.226,.052),.022)
    a.pad('gxDark',(-.393,.85,-.846),(.205,.156,.036),.024)
    a.pad('ink',(-.393,.85,-.825),(.178,.134,.011),.013)
    knobs(a,-.482,.95,-.85,5,.044)
    a.box('gxPanel',(-.393,1.046,-.882),(.245,.104,.039))
    knobs(a,-.489,1.04,-.859,5,.048)
    for j in range(3):
        dial(a,-.128+.111*j,1.046,-.889,.049,j-1.6)
    keys(a,-.041,.978,-.874,4,2,.058,.019)
    marks=Parts()
    for i,(x,n) in enumerate(((-.206,2),(-.074,4),(.032,4),(.14,1))):
        gap=(.043,.024,.024,.052)[i]
        tapes(a,x,.837,-.869,n,gap,.199)
        for j in range(n):
            u=x+gap*(j-(n-1)*.5)
            a.box('gxTape',(u-.17*gap,.828,-.856),(.006,.139,.002))
            marks.box(('orange','cream','ivory','amber')[i],(u,.775+(i%2)*.014,-.85),(gap*.74,.007,.005))
    o.joint(marks,'Engine tape bugs','power',(0,.817,-.85),X,0,(0,.1,0))
    for j in range(2):
        dial(a,.353,.863+.119*j,-.888,.055,.618-j*2.19)
    a.box('gxPanel',(.244,.824,-.88),(.127,.192,.024))
    knobs(a,.206,.896,-.867,3)
    keys(a,.245,.842,-.861,4,3)
    # Legend fields and a surround above each flight indicator.
    for d in SIDES:
        x=.773*d
        a.box('gxDark',(x,1.071,-.86),(.128,.034,.018))
        for j in (-1,0,1):
            a.box('gxGrey',(x+.037*j,1.07,-.847),(.03,.018,.009))
        for i in range(3):
            a.box('grey',(x+d*.225,.736+.013*i,-.891),(.053,.004,.009))
        for j in (-1,1):
            a.pin('alloy',x+j*.091,1.055,-.865,.005,.006)
    if blue:
        a.box('gxDark',(.469,.775,-.881),(.169,.08,.032))
        keys(a,.469,.789,-.86,6,2)
        a.box('ink',(-.041,.706,-.862),(.482,.036,.034))
        keys(a,-.041,.706,-.841,13,1,.034)
    else:
        a.box('rubber',(.469,.777,-.88),(.155,.069,.028))
        knobs(a,.421,.781,-.864,3,.048)
        for j in range(14):
            a.box('gxDark',(-.439+.068*j,.686,-.867),(.061,.057,.046))
            for i in range(3):
                a.box('gxPanel',(-.439+.068*j,.669+i*.017,-.842),(.056,.006,.008))


def glass(o,k,a):
    for x,kind in zip((-.89,-.664,-.161,.065,.664,.89),('nav','pfd','nav','eng','pfd','nav')):
        a.pad('gxPanel',(x,.903,-.881),(.219,.312,.042),.011)
        o.display(a,kind,x,.912,-.831,.165,.22)
        keys(a,x,1.045,-.849,7,1,.024,.016)
        keys(a,x,.781,-.849,6,1,.023,.018)
        knobs(a,x-.085,.776,-.856,2,.17)
    for j in range(3):
        dial(a,-.344,.793+j*.112,-.89,.046,j-1.02)
    for x in (-.475,1.076,-1.076):
        a.box('dark',(x,.919,-.876),(.092,.28,.046))
        keys(a,x,1.028,-.847,3,4)
        knobs(a,x-.02,.895,-.85,2)
        dial(a,x,.824,-.847,.035,.38)
    dial(a,.264,1.01,-.878,.067,0,'attitude',o)
    dial(a,.338,.866,-.876,.069,.13)
    dial(a,.373,1.012,-.878,.038,1.56)
    keys(a,.228,.896,-.869,3,5)
    keys(a,.49,.793,-.872,5,2)
    if k=='c5m':
        for x in (-.89,-.664,-.161,.065,.664,.89):
            for i in SIDES:
                keys(a,x+i*.099,.981,-.845,1,5,.014,.036)
        a.box('gxDark',(.363,.753,-.88),(.142,.046,.024))
        knobs(a,.318,.753,-.864,3,.045)
    else:
        # Retain the separate dark lower switch strip and paired red guards.
        for i in range(8):
            a.box('rubber',(-.46+i*.12,.701,-.875),(.11,.045,.033))
            keys(a,-.46+i*.12,.701,-.851,3,1,.031)
        for x in (.325,.37):
            a.box('red',(x,.752,-.865),(.031,.037,.049))


def panel(o,k):
    a=Parts()
    color={'c5a':'gxGrey','c5b':'gxBlue','c5c':'gxPanel','c5m':'rubber'}[k]
    a.pad(color,(0,.888,-.998),(2.336,.484,.207),.089,lip=.01)
    a.box(color,(0,.351,-1.084),(1.012,.667,.307))
    a.pad('rubber',(0,1.141,-1.012),(2.441,.062,.496),.095,1)
    a.pad('gxDark',(0,1.166,-.808),(1.268,.156,.182),.036)
    if k in AMP:
        glass(o,k,a)
    else:
        classics(o,k,a)
    # Small wheel grip on gear selector with three lamps.
    a.box('bezel',(.479,.923,-.88),(.059,.136,.036))
    for i in range(3):
        a.pin('gxTape',.479+.035*(i-1),1.039+.026*(i%2),-.893,.011,.019)
    u=Parts()
    u.rod('chrome',(.479,.922,-.85),(.479,.869,-.79),.009)
    u.pin('rubber',.462,.869,-.79,.025,.034,0)
    u.pin('ivory',.458,.869,-.79,.018,.042,0)
    o.joint(u,'Gear wheel selector','gear',(.479,.922,-.85),X,-1.37)
    for d in SIDES:
        x=d*.456
        a.box('gxPanel',(x,1.169,-.707),(.304,.124,.028))
        knobs(a,x-.119,1.146,-.692,6,.047)
        if k in AMP:
            a.box('ink',(x,1.201,-.691),(.254,.03,.012))
            for i in range(11):
                a.box('green',(x-.109+.021*i,1.202,-.683),(.013,.006,.002))
        else:
            knobs(a,x-.104,1.198,-.691,5,.052)
    a.box('gxWarn',(0,1.165,-.703),(.578,.104,.03))
    for i in range(15):
        x=-.284+.038*i
        path(a,'gxDark',.01,(x,1.112,-.685),(x+.046,1.218,-.685))
    for i in range(4):
        x=(i-1.5)*.131
        a.pad('red',(x,1.162,-.659),(.056,.108,.056),.024)
        a.box('ivory',(x,1.153,-.629),(.018,.057,.006))
        a.pin('chrome',x-.022,1.104,-.651,.01,.044,0)
    a.box('dark',(0,1.277,-.871),(.166,.081,.089))
    dial(a,0,1.28,-.826,.033,1.07)
    o.save(a,'Flight instruments AMP' if k in AMP else 'Flight instruments TF39')


def controls(o,k):
    a=Parts()
    for d,side in zip(SIDES,('Port','Starboard')):
        x=.778*d
        z=-.437
        for j in range(6):
            a.pin('rubber',x,.019+.029*j,z,.158-.015*j,.035,1)
            a.pin('gxDark',x,.045+.029*j,z,.162-.015*j,.011,1)
        a.pad('gxDark',(x,.464,z),(.105,.532,.108),.022)
        a.box('alloy',(x,.678,z+.056),(.068,.101,.005))
        a.box('gxDark',(x,.679,z+.06),(.057,.093,.006))
        a.pin('alloy',x,.481,z+.05,.018,.011)
        a.pin('bezel',x,.481,z+.06,.013,.003)
        a.pin('gxDark',x,.783,z-.052,.083,.111)
        a.pin('alloy',x,.794,z+.05,.036,.054)
        # Wheel rotates at the hub. The small elevator travel tilts about X.
        u=Parts()
        u.pin('rubber',x,.794,z+.114,.079,.084)
        u.pin('alloy' if k in AMP else 'gxDark',x,.794,z+.197,.066,.006)
        if k in AMP:
            u.box('ivory',(x,.792,z+.204),(.085,.038,.005))
            for j in range(3):
                u.box('gxPanel',(x,.803-.011*j,z+.207),(.056 if j==0 else .072,.005,.002))
        else:
            u.box('gxPanel',(x,.796,z+.205),(.046,.066,.011))
            u.pin('alloy',x,.765,z+.208,.008,.006)
        for h in SIDES:
            # Continuous horns lofted through the bend with flattened grips.
            rings=[]
            for dx,dy,r,w,t in ((0,-.047,.022,.026,0),(.134,-.046,.022,.025,0),
                                (.174,-.039,.021,.024,.38),(.199,-.019,.022,.024,1.01),
                                (.205,.016,.019,.023,1.55),(.202,.088,.022,.026,1.68),
                                (.195,.122,.026,.026,1.74),(.192,.137,.017,.017,1.78)):
                rings.append([(x+h*(dx-p*sin(t)),.794+dy+p*cos(t),z+.15+q)
                              for p,q in arc(2*r,2*w,r*.82,3)])
            u.loft('gxDark',rings)
            u.pin('red',x+.196*h,.909,z+.17,.011,.013)
            if k=='c5a':
                u.box('rubber',(x+h*.192,.932,z+.149),(.045,.068,.044))
                for i in SIDES:
                    u.box('gxPanel',(x+h*.192+i*.011,.951,z+.171),(.018,.031,.016))
                u.pin('amber',x+h*.192,.927,z+.172,.009,.005)
                u.box('grey',(x,.838,z+.205),(.044,.005,.013))
            else:
                u.box('gxGrey',(x+h*.182,.916,z+.138),(.036,.028,.046))
                u.box('ivory',(x+h*.182,.934,z+.138),(.029,.009,.031))
        o.joint(u,side+' spectacle wheel','ailerons',(x,.794,z+.148),Z,-.911)
        o.rig[-1]['pitch']=.175
        for h in SIDES:
            px=x+h*.126
            u=Parts()
            for j in SIDES:
                path(u,'gxGrey',.016,(px+.061*j,.09,-.973),(px+.061*j,.192,-.873),
                     (px+.061*j,.233,-.858))
            u.pin('chrome',px-.087,.093,-.977,.023,.174,0)
            u.pad('rubber',(px,.248,-.821),(.192,.151,.048),.023)
            u.pin('dark',px-.1,.18,-.815,.02,.2,0)
            # Broad cast toe pads with an inset and antiskid ribs.
            for j in range(7):
                u.box('gxPanel',(px,.197+.017*j,-.795),(.165,.007,.006))
            if k=='c5a':
                u.box('rubber',(px,.261,-.791),(.066,.086,.005))
                for s in SIDES:
                    path(u,'gxGrey',.004,(px+s*.024,.234,-.787),(px,.28,-.787))
            else:
                for j in SIDES:
                    u.pin('alloy',px+j*.068,.3,-.791,.005,.004)
            a.box('gxGrey',(px,.044,-1.026),(.221,.031,.141))
            o.joint(u,side+(' left shoe' if h<0 else ' right shoe'),'rudder',
                    (px,.093,-.977),X,-.244*h)
    o.save(a,'Pedestal column boots and heel rails')


def pedestal(o,k):
    a=Parts()
    body='gxPanel' if k in AMP else 'gxBlue'
    a.box(body,(0,.136,-.073),(.926,.264,1.714))
    for x,w,z,t in ((0,.926,.243,1.082),(-.334,.258,-.614,.632),(.149,.628,-.614,.632)):
        a.box(body,(x,.324,z),(w,.131,t))
        a.box('gxDark',(x,.391,z),(w,.047,t))
    # Two four-lever sets. Section the drum between slots; no solid block
    # below the lever sweeps. Split reverse flags are part of the grips.
    cy,cz=.482,-.549
    for side,d in zip(('Captain','First officer'),SIDES):
        u=Parts()
        for j in range(4):
            x=d*(.228+.046*j)
            path(u,'alloy' if k=='c5a' else 'dark',.01,(x,cy+.012,cz+.004),
                 (x,cy+.188,cz+.076),(x,cy+.253,cz+.093))
            if k=='c5a':
                u.pin('gxDark' if j==3 else 'ivory',x-.021,cy+.254,cz+.094,.026,.042,0)
                if j==3:
                    u.pin('chrome',x+d*.019-.004,cy+.254,cz+.094,.025,.008,0)
            else:
                u.pin('gxGrey',x-.021,cy+.254,cz+.094,.026,.042,0)
            u.pin('gxDark',x-.022,cy+.254,cz+.094,.022,.004,0)
            if k in AMP:
                path(u,'dark',.006,(x,cy+.216,cz+.078),(x,cy+.244,cz+.028))
                u.pin('alloy',x-.019,cy+.244,cz+.027,.012,.038,0)
            else:
                u.box('alloy',(x,cy+.217,cz+.086),(.024,.019,.027))
            # Inboard collars and wear strips on the four adjacent grips.
            u.pin('gxDark',x+.015,cy+.254,cz+.094,.0265,.003,0)
            u.pin('alloy',x-.0225,cy+.254,cz+.094,.008,.002,0)
            for step in (-1,0,1):
                u.rod('gxDark' if k!='c5a' or j!=3 else 'gxGrey',
                      (x-.013,cy+.28-.0015*abs(step),cz+.094+step*.009),
                      (x+.013,cy+.28-.0015*abs(step),cz+.094+step*.009),.0014,6)
            u.pin('gxDark',x-.01,cy,cz,.026,.02,0)
        o.joint(u,side+' throttle bank','power',(0,cy,cz),X,-.771)
        for j in range(5):
            x=d*(.205+.046*j)
            a.pin('rubber',x-.01,cy,cz,.158,.02,0)
        a.pin('gxDark',d*.424-.02,cy,cz,.167,.04,0)
        for j in range(11):
            b=(j-3)*.161
            a.box('grey',(d*.425,cy+.17*cos(b),cz+.17*sin(b)),(.022 if j%3==0 else .013,.004,.004))
        a.rod('alloy',(d*.446,.494,-.591),(d*.452,.742,-.673),.008)
        a.pad('chrome',(d*.452,.748,-.673),(.049,.05,.048),.023,lip=.018)
    a.box('rubber',(-.033,.505,-.518),(.242,.182,.387))
    a.box('rubber',(.136,.449,-.518),(.094,.072,.387))
    a.pin('gxDark',-.158,cy,cz,.166,.342,0)
    a.box('gxPanel',(0,.633,-.593),(.297,.042,.142))
    knobs(a,-.091,.583,-.321,4,.039)
    dial(a,-.03,.471,-.319,.043,1.55)
    for j in range(5):
        a.pin('alloy',-.11+.054*j,.651,-.595,.011,.023,1)
    # Inboard white flap grip and a slim trim wheel on the port arc.
    a.pin('gxGrey',.116,cy,cz,.179,.049,0)
    for j in range(5):
        b=.65+.213*j
        a.box('ivory',(.15,cy+.181*cos(b),cz+.181*sin(b)),(.015,.005,.006))
    u=Parts()
    u.rod('alloy',(.129,.648,-.462),(.129,.712,-.422),.011)
    u.pad('ivory',(.129,.719,-.409),(.084,.037,.067),.012,1)
    o.joint(u,'White wing flap grip','flaps',(0,cy,cz),X,.521)
    u=Parts()
    u.pin('dark',-.186,cy,cz,.182,.019,0)
    for i in range(16):
        t=i*tau/16
        u.pin('ivory' if i==0 else 'gxGrey',-.185,cy+.183*cos(t),cz+.183*sin(t),.006,.017,0)
    o.joint(u,'Pitch trim rim','trim',(0,cy,cz),X,.64)
    for d in SIDES:
        x=.31*d
        a.pad('rubber',(x,.428,-.077),(.253,.041,.436),.018,1)
        a.pad('gxPanel',(x,.45,-.163),(.21,.018,.196),.016,1)
        a.box('ink',(x,.461,-.166),(.163,.005,.139))
        for h in SIDES:
            for j in range(5):
                a.box('alloy',(x+.093*h,.463,-.223+j*.027),(.014,.012,.013))
        for j in range(6):
            for i in range(9):
                a.box('gxPanel' if i<7 else 'alloy',(x+(i-4)*.023,.456,-.03+j*.026),
                      (.018,.019,.019))
        a.rod('alloy',(d*.452,.437,-.248),(d*.452,.437,.135),.009)
        if k in AMP:
            a.pad('dark',(x,.444,.306),(.196,.062,.257),.028,1)
            a.pad('rubber',(x,.49,.324),(.078,.087,.153),.034,1,.021)
            a.pin('gxDark',x,.466,.235,.03,.032,1)
            for i in SIDES:
                a.box('alloy',(x+i*.076,.486,.316),(.02,.028,.068))
        else:
            for j in range(3):
                a.box('gxPanel',(x,.421,.218+j*.089),(.226,.015,.083))
                for i in range(4):
                    a.pin('rubber',x+(i-1.5)*.051,.427,.217+.089*j,.016,.032,1)
    for j in range(7):
        z=-.221+j*.114
        a.box('gxPanel',(0,.424,z),(.319,.019,.106))
        for i in range(6):
            x=(i-2.5)*.052
            a.pin('rubber',x,.433,z-.013,.012,.016,1)
            a.box('grey',(x,.436,z+.021),(.023,.006,.005))
            if i<3:
                a.pin('red' if i==0 and j in (0,2) else 'alloy',x,.447,z-.013,.006,.021,1)
    for j in range(2):
        a.box('gxDark',(0,.42,.58+j*.103),(.879,.021,.099))
        for i in range(17):
            a.pin('alloy' if i%4 else 'gxGrey',.049*(i-8),.428,.58+j*.103,.012,.023,1)
    path(a,'chrome',.014,(-.426,.412,.503),(-.426,.56,.503),(-.388,.601,.503),
         (.388,.601,.503),(.426,.56,.503),(.426,.412,.503))
    if k=='c5b':
        a.box('ivory',(.237,.481,.482),(.303,.021,.386))
        for i in range(12):
            a.box('fog',(.23,.493,.37+i*.023),(.227,.002,.004))
    if k=='c5m':
        a.box('grey',(.093,.455,.578),(.201,.059,.144))
        a.box('ivory',(.093,.486,.595),(.144,.006,.097))
        a.box('gxDark',(.093,.494,.578),(.163,.017,.024))
    o.save(a,'Pedestal dual quadrants and control heads')


def overhead(o,k):
    a=Parts()
    a.pad('gxPanel',(0,1.905,-.031),(1.051,.179,1.204),.051,1)
    for j in range(5):
        for h in range(4):
            x=(h-1.5)*.247
            z=-.5+j*.231
            a.box('gxDark',(x,1.809,z),(.24,.026,.218))
            for i in range(4):
                u=x+(i-1.5)*.052
                a.box('alloy',(u,1.793,z+.031),(.032,.005,.006))
                a.box('amber' if (j==1 and h in (1,2)) else 'gxGrey',
                      (u,1.79,z-.069),(.031,.013,.023))
                if j==0 and h in (0,3):
                    continue
                if j==2 and h==1:
                    a.box('red',(u,1.77,z),(.027,.056,.043))
                elif j%2==0 and i in (1,3):
                    a.pin('gxGrey',u,1.766,z,.018,.031,1)
                    a.box('grey',(u,1.764,z),(.003,.005,.025))
                else:
                    a.pin('alloy',u,1.782,z,.011,.014,1)
                    path(a,'chrome',.006,(u,1.784,z),(u,1.751,z+.012))
                a.box('grey',(u,1.792,z+.075),(.022,.009,.011))
    for d,ch in zip(SIDES,('display','light')):
        for j in SIDES:
            a.box('gxPanel',(.371*d+.072*j,1.779,-.5),(.011,.038,.071))
        x=d*.371
        u=Parts()
        u.rod('alloy',(x,1.781,-.5),(x,1.726,-.528),.008)
        u.pin('ivory' if d<0 else 'amber',x-.022,1.728,-.528,.011,.044,0)
        o.joint(u,'Bus '+ch,ch,(x,1.781,-.5),X,-.931)
    o.save(a,'Avionics overhead switch fields')


def crew(o,k):
    for n,x in enumerate((-.778,.778,.354)):
        a=Parts()
        fleece=k in ('c5a','c5b')
        fabric='suede' if fleece else 'gxSeat'
        belts='gxMoss' if k=='c5m' else 'fog'
        for d in SIDES:
            a.box('alloy',(d*.18,.021,.051),(.048,.042,.894))
            a.box('rubber',(d*.18,.043,.051),(.012,.006,.88))
            a.pad('gxPanel',(d*.18,.087,.03),(.082,.076,.394),.019,0)
            path(a,'alloy',.023,(d*.18,.095,-.117),(d*.18,.35,.138))
            path(a,'alloy',.023,(d*.18,.095,.138),(d*.18,.35,-.117))
            a.pin('rubber',d*.18-.045,.219,0,.044,.09,0)
            a.pin('gxGrey',d*.18-.051,.219,0,.021,.102,0)
            a.box('gxGrey',(d*.251,.521,.16),(.032,.262,.069))
            a.pad('gxSeat',(d*.272,.67,-.019),(.098,.09,.431),.038,0,.019)
            a.pad(fabric,(d*.272,.705,-.019),(.097,.056,.427),.028,1,.016)
            a.pin('alloy',d*.272-.054,.645,.146,.028,.108,0)
        a.pad('dark',(0,.36,0),(.517,.096,.516),.051,1)
        a.pad(fabric,(0,.446,.002),(.509,.138,.501),.059,1,.035)
        a.pad('gxPanel',(0,.807,.258),(.529,.859,.09),.065)
        a.pad(fabric,(0,.828,.192),(.5,.686,.125),.058,2,.031)
        for d in SIDES:
            a.pad('gxSeat',(d*.204,.843,.123),(.09,.602,.109),.041,2,.023)
            strap(a,belts,.047,(d*.135,1.209,.254),(d*.122,1.167,.092),
                  (d*.096,.924,.11),(d*.114,.545,.068),(d*.048,.534,-.121))
            strap(a,belts,.062,(d*.248,.453,.046),(d*.186,.532,-.041),(d*.047,.543,-.124))
        a.pad('alloy',(0,.544,-.121),(.083,.03,.081),.011,1)
        a.box('rubber',(0,.564,-.122),(.053,.01,.051))
        a.pad('gxSeat',(0,1.268,.202),(.371,.21,.161),.064,2,.041)
        if k=='c5m':
            a.pad('gxKhaki',(0,1.27,.117),(.27,.157,.053),.039,2,.018)
        if n==2:
            place(a,x,0,1.447,pi/2)
        else:
            place(a,x,0,.209)
        o.save(a,'Station '+str(n+1)+' crew seat')


def engineer(o,k):
    # Local Z into the cabin. The right-hand systems station faces starboard.
    def mount(a,name,h=0,f=0,tilt=0):
        o.save(place(a,1.361-f,h,1.568,pi/2,tilt),'Avionics FE '+name)
    a=Parts()
    a.box('gxGrey',(0,.689,-.072),(1.615,1.363,.132))
    a.box('gxDark',(0,1.055,.008),(1.57,.6,.036))
    a.box('gxPanel',(.078,1.175,.029),(1.052,.344,.018))
    a.pad('ivory' if k=='c5b' else 'gxCork',(0,.759,.192),(1.642,.049,.51),.037,1)
    for d in SIDES:
        a.box('gxGrey',(d*.752,.41,.136),(.103,.74,.289))
        for j in range(4):
            a.box('rubber',(d*.754,.495+j*.051,.289),(.069,.022,.017))
    if k in AMP:
        a.pad('dark',(-.604,1.139,.051),(.249,.332,.043),.023)
        a.box('ink',(-.604,1.148,.076),(.169,.238,.012))
        for j in range(4):
            x=-.604+.042*(-1 if j%2==0 else 1)
            y=1.207-.069*(j//2)
            rim(a,'gxTape',x,y,.084,.027,.0029,n=12)
            path(a,'ivory',.0018,(x,y,.085),(x+.012,y+.014,.085))
        for j in range(4):
            a.box('brass',(-.604,1.105-.018*j,.084),(.129-.016*(j%2),.004,.002))
        keys(a,-.604,1.003,.078,7,1)
        knobs(a,-.698,.935,.037,4,.064)
    else:
        for j in range(2):
            for i in range(3+j):
                dial(a,-.603+(i-1-j*.5)*.081,1.283-j*.085,.029,.039,(i-1)*.57+.41*j)
        for i in range(3):
            tapes(a,-.712+i*.108,1.044,.042,2,.043,.18)
        for i in range(3):
            dial(a,-.7+i*.097,.884,.032,.043,-1+i)
    # Branching cyan schematic with protected valves and individual meters.
    for i in range(4):
        x=(i-1.5)*.22+.05
        a.box('hull',(x,1.238,.044),(.005,.149,.006))
        a.box('hull',(x,1.296,.044),(.161,.005,.006))
        dial(a,x,1.231,.047,.045,.14+i*.326)
        for d in SIDES:
            u=x+.081*d
            a.box('gxSky',(u,1.196,.044),(.005,.2,.006))
            for j in range(3):
                a.pin('alloy',u,1.294-j*.083,.045,.013,.016)
                path(a,'chrome',.005,(u,1.294-j*.083,.061),(u,1.276-j*.083,.089))
        dial(a,x,1.063,.049,.039,.78-i*.414)
        a.box('hull',(x,1.144,.044),(.223,.005,.006))
        knobs(a,x-.059,1.17,.044,3,.059)
    for i in range(2):
        a.box('gxWarn',(-.417+i*.934,1.083,.06),(.044,.094,.026))
        a.box('red',(-.417+i*.934,1.083,.082),(.026,.088,.041))
    for i in range(3):
        a.box('gxPanel',(-.312+.152*i,.896,.044),(.146,.181,.027))
        a.pin('rubber',-.312+i*.152,.95,.06,.029,.023)
        knobs(a,-.36+.152*i,.869,.059,3,.047)
        keys(a,-.313+.152*i,.816,.06,4,1)
    for j in range(4):
        a.box('gxMoss',(.677,1.305-j*.063,.041),(.17,.055,.018))
        knobs(a,.617,1.303-j*.063,.051,4)
    a.box('dark',(.687,.93,.108),(.169,.287,.211))
    for i in range(4):
        x=.626+i*.041
        a.box('gxDark',(x,.92,.221),(.037,.239,.075))
        a.box('grey',(x,.952,.26),(.018,.129,.004))
        a.pin('alloy',x,.848,.26,.008,.005)
    # Binder shelf and laced accessory leads.
    if k=='c5a':
        for j in range(4):
            a.box(('red','blue','gxMoss','dark')[j],(-.514,.797+.019*j,.274),(.323,.018,.226))
            a.box('ivory',(-.513,.8+.019*j,.389),(.291,.008,.005))
    if k=='c5c':
        a.pad('gxSky',(-.359,.816,.281),(.334,.049,.216),.023,1)
        a.box('grey',(-.354,.844,.273),(.292,.018,.201))
        a.box('alloy',(-.354,.857,.18),(.178,.014,.024))
    for j in range(3):
        path(a,'rubber',.009,(-.767+j*.023,.854,.11),(-.771+j*.023,.921,.206),
             (-.805+j*.023,.944,.211),(-.838+j*.023,.951,.178),(-.838+j*.023,1.034,.045))
    mount(a,'engine and electrical')
    a=Parts()
    a.pad('gxPanel',(0,.268,0),(1.624,.565,.089),.044)
    for j in range(3):
        for i in range(6):
            x=(i-2.5)*.255
            y=j*.176+.086
            a.box('gxDark',(x,y,.049),(.248,.171,.021))
            if (i+j)%3==0:
                dial(a,x-.052,y,.061,.056,(i-1.62)*.76)
                dial(a,x+.062,y,.061,.048,(j-1)*.89)
            elif i in (0,3):
                for h in range(4):
                    a.box('red' if i==3 else 'gxGrey',(x+(h-1.5)*.05,y,.082),(.032,.082,.048))
                keys(a,x,y+.063,.065,5,1,.037)
            else:
                a.box('cream',(x,y+.024,.062),(.219,.005,.004))
                for h in range(3):
                    u=x+(h-1)*.081
                    a.box('grey',(u,y,.062),(.005,.095,.004))
                    a.box('gxTape',(u,y+.05,.066),(.047,.023,.011))
                    a.pin('dark',u,y-.021,.064,.021,.029)
                    path(a,'grey',.006,(u,y-.021,.091),(u,y-.04,.11))
    # Outboard breaker strip and guarded APU switches.
    for j in range(6):
        a.box('gxGrey',(.749,.06+j*.083,.092),(.073,.072,.043))
        for i in range(2):
            a.pin('rubber',.731+.038*i,.063+j*.083,.113,.011,.019)
    a.box('gxWarn',(-.639,.03,.078),(.206,.039,.044))
    for i in range(2):
        a.box('red',(-.693+.114*i,.034,.105),(.029,.059,.048))
    mount(a,'inclined systems',1.359,.016,.615)
    breaker_station(o,k)
    a=Parts()
    if k=='c5b':
        a.box('gxGrey',(0,.128,0),(.626,.315,.12))
        a.pad('bezel',(-.136,.135,.076),(.288,.275,.055),.032)
        a.pad('ink',(-.136,.138,.104),(.243,.222,.019),.039)
        keys(a,.17,.157,.065,8,7,.028,.025)
        a.box('gxPanel',(.159,.231,.068),(.234,.043,.02))
        place(a,x=.238,y=.821,z=.207,tilt=-.375)
        # Headset laid over a bound manual on the left-hand shelf.
        a.pad('gxCork',(-.483,.808,.271),(.282,.05,.239),.014,1)
        a.box('ivory',(-.48,.835,.27),(.26,.011,.224))
        for h in SIDES:
            x=-.49+h*.084
            a.pin('rubber',x-.029,.898,.277,.061,.058,0)
            a.pin('gxIns',x-.037,.898,.277,.05,.074,0)
            a.pin('dark',x-.042,.898,.277,.018,.084,0)
        path(a,'rubber',.011,*[(-.49+.111*cos(j*pi/16),.903+.143*sin(j*pi/16),.277) for j in range(17)])
        path(a,'rubber',.006,(-.367,.899,.277),(-.324,.844,.319),(-.319,.803,.423),(-.321,.689,.468))
        mount(a,'CRT data terminal and headset')
        b=Parts()
        for j in range(5):
            b.box('alloy',(.031,.226-j*.03,.075),(.042,.011,.04))
        b.pin('gxPanel',.031,.073,.06,.022,.033)
        place(b,x=.238)
        mount(b,'terminal louvers',.821,.207,-.375)
        u=Parts()
        u.pin('rubber',.031,.073,.098,.021,.029)
        u.box('chrome',(.031,.084,.128),(.004,.016,.004))
        place(u,1.154,.821,1.806,pi/2,-.375)
        o.joint(u,'Engineer terminal gain','station',
                (1.154+.073*sin(.375),.821+.073*cos(.375),1.837),
                (-cos(.375),sin(.375),0),-2.18)
    elif k=='c5m':
        a.pad('rubber',(.256,.8,.289),(.465,.044,.315),.023,1)
        for i in range(6):
            for j in range(13):
                a.box('gxPanel',(.092+j*.026,.827,.195+i*.028),(.021,.014,.021))
        a.box('alloy',(.249,.826,.402),(.381,.012,.062))
        path(a,'rubber',.009,(.045,.817,.302),(-.027,.795,.192),(.018,.834,.075))
        # Align both hinge barrels to the rotation axis. The underside of
        # the folded lid clears the top row of keys by two millimetres.
        for x in (.079,.43):
            a.box('gxGrey',(x,.8305,.148),(.067,.021,.021))
        mount(a,'portable computer')
        a=Parts()
        a.pad('gxDark',(.255,.158,0),(.459,.282,.032),.016)
        a.box('dark',(.255,.16,.015),(.417,.237,.008))
        a.box('alloy',(.255,.032,.017),(.101,.011,.004))
        for x in (.079,.43):
            a.pin('gxGrey',x-.034,0,0,.013,.068,0)
        place(a,1.213,.855,1.568,pi/2,pi/2)
        o.joint(a,'Portable computer lid','station',(1.213,.855,1.568),Z,-1.64)
    elif k=='c5a':
        a.pad('gxGrey',(.259,.045,0),(.598,.381,.071),.021)
        a.box('ink',(.259,.048,.042),(.505,.294,.024))
        a.pin('gxTape',.259,.117,.056,.041,.006)
        path(a,'green',.003,(.231,.111,.064),(.242,.111,.064),(.242,.132,.064),
             (.267,.132,.064),(.267,.111,.064),(.285,.111,.064))
        for i in range(3):
            x=.085+.176*i
            a.pad('rubber',(x,-.082,.081),(.175,.102,.051),.011)
            a.box('ivory',(x,-.082,.11),(.149,.08,.012))
            for j in range(3):
                a.box('alloy',(x,-.062-.019*j,.118),(.099,.003,.003))
        mount(a,'three legends and status board',.922,.278,-.611)
    else:
        a.box('gxGrey',(.271,.006,0),(.521,.276,.04))
        a.box('ivory',(.266,.014,.027),(.446,.214,.027))
        a.box('alloy',(.268,-.111,.058),(.478,.024,.074))
        for i in range(9):
            a.box('fog',(.266,.089-i*.019,.043),(.373,.003,.004))
        for i in range(3):
            a.box('gxDark',(.099+i*.159,.114,.048),(.047,.045,.022))
        mount(a,'forms rack',.914,.244,-.669)


def boarding(o,k):
    # Isolated forward lower deck cutaway, bottom-hinged port entry.
    a=Parts()
    a.box('gxIns',(0,-.047,21),(5.79,.094,4))
    for z in (19.66,22.34):
        a.box('gxIns',(-2.945,1.133,z),(.105,2.266,1.32))
        for i in range(4):
            a.box('gxGrey',(-2.881,1.152,z-.55+.339*i),(.033,2.254,.044))
    a.box('gxIns',(-2.945,2.521,21),(.105,.62,4))
    a.box('alloy',(-2.945,.014,21),(.105,.028,1.36))
    for d in SIDES:
        a.box('gxDark',(-2.875,1.166,21+.699*d),(.048,2.135,.055))
        path(a,'gxWarn',.023,(-2.854,.594,21+d*.79),(-2.738,.594,21+d*.79),
             (-2.738,1.648,21+d*.79),(-2.854,1.648,21+d*.79))
        for j in range(11):
            a.box('gxWarn',(-2.85,.19+.189*j,21+.699*d),(.006,.069,.056))
    a.box('alloy',(-2.873,2.221,21),(.08,.075,1.416))
    a.pad('cream',(-2.805,2.316,21),(.104,.133,.498),.035,0)
    for i in range(7):
        a.box('gxGrey',(-2.403+i*.383,.004,21),(.039,.008,4))
    for i in range(14):
        a.box('rubber',(-2.212,.005,19.19+.28*i),(.283,.009,.069))
    a.rod('alloy',(-2.827,2.544,19.03),(-2.827,2.544,22.98),.058)
    for x in (-1.91,-1.43):
        a.box('gxGrey',(x,1.081,19.104),(.051,2.175,.054))
        a.rod('alloy',(x,2.168,19.104),(x,2.803,19.636),.029)
    for i in range(8):
        a.pin('dark',-1.94,.151+i*.268,19.104,.027,.54,0)
    # Loading station selector, distinct from the cabin latching handle.
    a.pad('dark',(-2.782,1.337,22.307),(.213,.73,.746),.043,0)
    a.box('gxGrey',(-2.664,1.332,22.307),(.036,.662,.689))
    for j in range(3):
        a.pin(('red','gxWarn','green')[j],-2.648,1.551,22.12+j*.18,.045,.032,0)
    for j in range(4):
        a.box('gxDark',(-2.641,1.164+.063*j,22.125),(.026,.049,.204))
        for h in range(4):
            a.pin('chrome',-2.633,1.164+.063*j,22.052+.047*h,.008,.027,0)
    a.pin('gxDark',-2.646,1.242,22.443,.125,.019,0)
    a.pin('grey',-2.628,1.242,22.443,.102,.012,0)
    o.save(place(a,y=-10),'Cabin forward access station')
    u=Parts()
    u.pin('gxDark',-2.609,1.242,22.443,.058,.057,0)
    u.box('ivory',(-2.541,1.267,22.443),(.041,.143,.031))
    o.joint(place(u,y=-10),'Loadmaster selector','load_panel',(-2.61,-8.758,22.443),X,-pi/2)
    u=Parts()
    u.pad('alloy',(-2.918,1.149,21),(.088,2.001,1.286),.067,0)
    u.pad('gxGrey',(-2.862,1.155,21),(.052,1.873,1.194),.052,0)
    for d in SIDES:
        u.box('chrome',(-2.788,1.128,21+d*.469),(.137,1.791,.048))
        for i in range(7):
            u.pin('dark',-2.724,.315+i*.271,21+d*.469,.015,.017,0)
    for i in range(7):
        y=.315+i*.271
        u.pad('alloy',(-2.756,y,21),(.196,.041,.904),.018,1)
        u.box('gxDark',(-2.749,y+.022,21),(.158,.01,.847))
        u.box('gxWarn',(-2.651,y,21),(.019,.036,.893))
    u.box('red',(-2.803,1.848,21.552),(.092,.258,.044))
    u.pin('alloy',-2.761,1.816,21.552,.036,.03,0)
    o.joint(place(u,y=-10),'Boarding steps','crew_door',(-2.912,-9.855,21),Z,1.815)


def build(o,k):
    labels=[]
    def view(p,q,f,zh,en,ja):
        o.view(p,q,f)
        labels.append([zh,en,ja])
    deck_shell(o,k)
    panel(o,k)
    controls(o,k)
    pedestal(o,k)
    overhead(o,k)
    crew(o,k)
    engineer(o,k)
    boarding(o,k)
    view((-.778,1.359,.16),(-.555,.967,-.872),68,'左座視線','Aircraft commander','機長席')
    view((0,1.432,.935),(0,1.003,-.604),70,'雙人駕駛艙','Flight deck panorama','操縦室全景')
    view((-.015,1.017,-.096),(.003,.917,-.878),52,'中央儀表與起落架','Center panel and gear','中央計器と脚レバー')
    view((.031,1.287,.36),(0,.57,-.198),59,'兩組四連油門','Paired throttle quadrants','左右の四連スロットル')
    view((.126,1.486,1.571),(1.27,1.228,1.562),64,'飛航工程師席','Flight engineer station','航空機関士席')
    exhibit(o,k,view)
    view((-1.037,-8.465,20.803),(-2.839,-8.911,21.32),69,'左前登機梯門','Port boarding stairs','左前方の乗降扉')
    view((-1.915,-8.497,22.112),(-2.716,-8.667,22.296),57,'裝載操作箱','Loading station','搭載操作盤')
    view((.073,.862,.258),(0,1.844,-.093),65,'頂板電源與照明','Overhead electrical controls','天井電源・照明')
    view((.816,1.188,-.014),(.79,.905,-.871),49,'右座飛行儀表','Copilot flight instruments','副操縦士の計器')
    view((-.78,.485,-.565),(-.771,.263,-.811),54,'方向舵踏板','Rudder pedal details','方向舵ペダル')
    view((.018,1.669,-.519),(-.107,.769,.376),79,'前座與肩帶','Crew seats and harnesses','前席とハーネス')
    view((.492,1.315,1.14),(1.243,1.033,1.709),63,'工程師工作檯','Engineer work surface','機関士の作業卓')
    view((-1.008,1.246,.146),(-1.339,.818,-.335),55,'左舷轉向手輪','Port steering tiller','左側の操向輪')
    view((-.45,1.069,.026),(-.83,.796,-.366),54,'駕駛盤握把','Control wheel grips','操縦輪グリップ')
    if k=='c5a':
        view((.888,1.254,-.136),(1.263,.916,-.384),46,'右側輔助映像管','Starboard auxiliary CRT','右側補助ブラウン管')
    elif k=='c5b':
        view((.474,1.31,1.921),(1.055,1.021,1.849),48,'工程師資料終端','Engineer data terminal','航空機関士の端末')
    elif k=='c5c':
        view((.028,2.399,17.53),(0,2.339,21.772),76,'航太型後貨門','SCM rear cargo doors','宇宙貨物型の後部扉')
    else:
        view((.405,1.395,2.128),(1.037,.966,1.807),48,'可攜式電腦','Engineer laptop','機関士のノートパソコン')
    view((.695,1.46,1.574),(.937,1.203,2.391),75,'工程師側架','Engineer rack','機関士席のラック')
    suite={'c5a':'TF39 · analog tapes','c5b':'TF39 · analog / CRT',
           'c5c':'AMP · TF39','c5m':'AMP / RERP · F138'}[k]
    # These items are mechanical, independent of flight display power.
    station={'c5a':['映像管旋鈕','CRT knob','CRTつまみ'],
             'c5b':['終端旋鈕','Terminal knob','端末つまみ'],
             'c5m':['開合筆電','Move laptop lid','PC開閉']}.get(k)
    return dict(suite=suite,station=station,deck='C-5'+k[-1].upper(),engines=4,
                width=3.81 if k=='c5b' else 5.79,
                height=2.14 if k=='c5b' else (5.12 if k=='c5c' else 3.96),
                seats=27 if k=='c5b' else 3,labels=labels)


def troops(o,view):
    a=Parts()
    a.box('gxDeck',(0,-.041,8.3),(3.81,.082,6.4))
    for z in (5.1,11.50):
        a.pad('gxIns',(0,1.01,z),(3.85,2.25,.083),.39)
        a.pad('alloy',(0,1,z),(.962,2.011,.12),.198)
        a.pad('gxIns',(0,1,z),(.885,1.919,.153),.176)
        a.box('gxWarn',(0,1.456,z),(.198,.157,.159))
        for x in (-.329,.329):
            a.box('gxGrey',(x,.882,z),(.09,.051,.228))
    roof=[]
    for i in range(23):
        t=(i-11)*.102
        x,y=1.941*sin(t),1.272+.868*cos(t)
        roof.append([(x,y+d,z) for z,d in ((5.13,0),(5.13,.056),(11.47,.056),(11.47,0))])
    a.loft('grey',roof)
    for d in SIDES:
        for x in (.316,1.337):
            a.box('alloy',(d*x,.008,8.3),(.043,.016,6.24))
        a.box('hull',(d*1.862,.426,8.3),(.106,.852,6.29))
        a.box('hull',(d*1.862,1.532,8.3),(.106,.413,6.29))
        a.box('gxGrey',(d*1.832,.744,8.3),(.169,.066,6.29))
    a.pad('alloy',(0,2.117,8.3),(.541,.067,6.271),.061,1)
    for d in SIDES:
        for n in range(7):
            u=5.54+n*.898
            a.box('gxGrey',(d*.174,2.082,u),(.063,.009,.286))
            for j in range(5):
                a.box('gxDark',(d*.174,2.076,u+.043*(j-2)),(.053,.004,.012))
    o.save(a,'Cabin upper troop section')
    a=Parts()
    a.pad('lamp',(0,2.072,5.897),(.229,.035,.255),.072,1)
    for d in SIDES:
        a.pad('gxKhaki',(d*1.472,1.732,5.9),(.729,.45,1.597),.091,2,.018)
        a.pad('shell',(d*1.105,1.733,5.9),(.054,.365,1.568),.038,0)
        a.box('alloy',(d*1.066,1.663,5.9),(.032,.049,.107))
        a.box('gxGrey',(d*1.42,1.511,5.9),(.554,.044,1.589))
        for j in SIDES:
            a.box('hull',(d*1.862,1.09,5.9+j*.488),(.106,.483,.624))
            a.box('gxGrey',(d*1.796,1.115,5.9+j*.689),(.087,.732,.061))
        # Each port is a through opening with a rolled rectangular reveal.
        ring=[]
        for z,y in arc(.36,.483,.141):
            ring.append([(d*x,1.09+y*f,5.9+z*f) for x,f in
                         ((1.92,1.12),(1.92,.84),(1.761,.84),(1.761,1.12))])
        ring.append(ring[0])
        for j in range(0,20,5):
            a.loft('alloy',ring[j:j+6],False)
        for j in (-.52,0,.52):
            a.pin('dark',d*1.241,1.484,5.9+j,.039,.026,1)
            a.pin('ivory',d*1.241,1.48,5.9+j,.029,.012,1)
    row(o,a,'portholes and overhead lockers',4,1.6)
    a=Parts()
    for d in SIDES:
        a.box('gxGrey',(d*1.028,.35,6.853),(1.442,.061,.143))
        for x in (.413,1.357):
            path(a,'alloy',.031,(d*x,.026,6.623),(d*x,.347,6.853),(d*x,.026,7.092))
            a.box('dark',(d*x,.03,6.855),(.072,.052,.505))
        for i in range(4):
            x=d*(.297+i*.473)
            a.box('alloy',(x,.539,6.656),(.042,.34,.079))
            a.pad('gxGrey',(x,.679,6.836),(.062,.06,.476),.023,0)
        for i in range(3):
            x=d*(.535+i*.473)
            a.pad('gxBlue',(x,.436,6.863),(.433,.136,.478),.045,1,.023)
            # Rounded crown of the blue fabric, rear-facing (+Z) seat.
            a.loft('gxSeat',[[(x+dx,y,z+dz) for dx,dz in arc(w,t,.051,4)]
                for y,z,w,t in ((.391,6.656,.397,.107),(.688,6.613,.434,.129),
                                (1.047,6.578,.425,.147),(1.148,6.57,.383,.139),
                                (1.212,6.566,.299,.124),(1.245,6.565,.183,.098),
                                (1.258,6.565,.074,.063))])
            a.pad('gxSky',(x,.915,6.495),(.411,.246,.035),.022)
            a.pad('alloy',(x,1.047,6.471),(.092,.04,.027),.016)
            a.box('grey',(x,1.037,6.452),(.017,.048,.027))
            a.pad('gxWarn',(x,.686,6.527),(.322,.191,.075),.039)
            a.box('ivory',(x,.732,6.48),(.202,.053,.024))
            a.pad('gxSeat',(x,.601,6.498),(.367,.169,.083),.028)
            for h in SIDES:
                strap(a,'gxGrey',.041,(x+h*.181,.485,6.756),
                      (x+h*.14,.52,6.792),(x+h*.03,.517,6.95))
            a.box('alloy',(x,.526,6.95),(.071,.018,.056))
    row(o,a,'aft facing triples',4,.94)
    view((0,1.41,5.49),(0,.996,8.7),67,'上層載員艙','Upper troop compartment','上階兵員室')
    view((.114,1.264,11.183),(.415,.842,9.366),62,'後向三連座','Rearward facing triples','後ろ向き三人掛け')
    view((-.076,1.074,5.771),(-.873,.861,6.553),44,'餐桌與救生衣袋','Trays and life vests','テーブルと救命胴衣')
    view((-.049,1.392,7.126),(1.623,1.185,7.509),62,'舷窗與置物櫃','Ports and stowage bins','側窓と手荷物棚')


def freight(o,k):
    # Ten structural bays in a separate cutaway. Dimensions are clear widths.
    museum=k=='c5a'
    scm=k=='c5c'
    a=Parts()
    mid,end=(13.32,21.64) if scm else (11.4,17.8)
    length=end-5
    a.box('gxKhaki' if museum else 'alloy',(0,-.059,mid),(5.79,.118,length))
    if k=='c5m':
        a.pad('gxIns',(0,1.99,5.029),(5.8,3.99,.081),.945)
        for j in range(13):
            a.box('gxGrey',((j-6)*.381,1.867,5.106),(.059,3.617,.097))
        for j in range(5):
            a.box('grey',(0,.434+j*.728,5.133),(4.797,.059,.101))
    for d in SIDES:
        for x in (.304,1.116,1.875,2.44):
            a.pad('grey',(d*x,.009,mid),(.081,.018,length),.007,2,.002)
            a.box('gxGrey',(d*x,.021,mid),(.045,.009,length))
        a.box('gxGrey',(d*2.782,.16,mid),(.246,.323,length))
        a.rod('gxWarn' if museum else 'chrome',(d*2.633,.329,5.),(d*2.633,.329,end),.034)
        for y in (1.984,2.096):
            a.rod('gxKhaki' if museum else 'gxGrey',(d*2.772,y,5.),(d*2.772,y,end),.046)
        if museum:
            a.rod('gxGrey',(d*.982,3.756,5.),(d*.982,3.756,17.8),.153,16)
            a.rod('dark',(d*1.218,3.832,5.),(d*1.218,3.832,17.8),.059)
        # Track clips with two flush sockets. Keep clear of the open ramp.
        for i in range(1, int(length/.64)):
            u=5+i*.64
            for edge in (-1,1):
                a.box('alloy',(d*2.442,.026,u+.044*edge),(.074,.009,.017))
            a.pin('gxDark',d*2.442,.025,u,.021,.004,1)
            a.pin('alloy',d*2.442-.015,.032,u,.005,.03,0)
            if scm:
                a.box('gxWarn',(d*2.603,.002,u),(.043,.004,.306))
    o.save(a,'Cabin main load rails')
    a=Parts()
    for h in range(3):
        z=5.0533+.10667*h
        for d in SIDES:
            for x,w in ((.143,.22),(.71,.625),(1.495,.563),(2.162,.395)):
                if scm:
                    for i in range(4):
                        a.box('gxDark',(d*(x+w*(i-1.5)/4),.004,z),(w*.184,.008,.076))
                else:
                    a.box('gxDark',(d*x,.004,z),(w,.008,.031))
    for d in SIDES:
        for x in (.304,1.116,1.875,2.44):
            for j in range(2):
                if museum:
                    a.box('dark',(d*x,.025,5.08+.16*j),(.031,.008,.087))
                else:
                    a.pin('chrome',d*x-.031,.032,5.08+.16*j,.022,.062,0)
        for x in (.709,2.156):
            a.pin('gxPanel',x*d,.005,5.16,.055,.009,1)
            rim(a,'alloy',x*d,.018,5.16,.034,.006,1,12)
    row(o,a,'tie downs and rollers',52 if scm else 40,.32)
    a=Parts()
    color='gxKhaki' if museum else 'gxIns'
    for d in SIDES:
        a.box('gxIns',(d*2.961,1.069,5.64),(.124,2.14,1.279))
        a.pad('gxGrey',(d*2.877,1.133,5.116),(.079,2.054,.136),.052,0)
        a.box('gxGrey',(d*2.841,.969,5.684),(.137,.774,.296))
        a.box('dark',(d*2.752,1.193,5.684),(.044,.234,.241))
        for j in range(3):
            a.pin('brass',d*2.722-.051,1.193,5.611+.073*j,.019,.102,0)
        for j in range(7):
            a.box('alloy',(d*2.762,.71+j*.042,5.684),(.064,.019,.23))
        path(a,'rubber',.016,(d*2.803,1.34,5.672),(d*2.812,1.522,5.672),
             (d*2.844,1.654,5.488),(d*2.844,2.014,5.488))
        shoulder=[]
        for j in range(14):
            t=pi*j/26
            rx=2.895 if scm else 1.297
            ry=2.98 if scm else 1.82
            x=2.895-rx*(1-cos(t))
            y=2.14+ry*sin(t)
            shoulder.append([(d*(x+r*cos(t)),y+r*sin(t),5.64+z)
                             for r,z in ((0,-.639),(.095,-.639),(.095,.639),(0,.639))])
        a.loft(color,shoulder)
        for i in range(13):
            path(a,'gxGrey',.031,*[(p[0][0],p[0][1],5.11) for p in shoulder[i:i+2]])
        j=4 if scm else 6
        x,y,_=shoulder[j][0]
        path(a,'alloy',.042,(x,y,5.),(x,y,6.28))
        # Rectangular lamp packs canted with the liner.
        j=2 if scm else 4
        lx,ly,_=shoulder[j][0]
        t=j*pi/26
        for m,r,w,b in (('gxGrey',.048,.274,.334),('cream',.09,.207,.284)):
            a.loft(m,[[(lx+d*(dy*sin(t)-r*cos(t)),ly-dy*cos(t)-r*sin(t),5.713+dz)
                       for dy,dz in ((-w,-b),(w,-b),(w,b),(-w,b))] for r in (r,r+.046)])
        if scm:
            for j in (6,7,8,9):
                lx,ly,_=shoulder[j][0]
                a.rod('gxPanel',(lx,ly,5.01),(lx,ly,6.269),.023)
        elif museum:
            a.pin('alloy',d*.982,3.756,5.44,.162,.049)
    if not scm:
        a.box(color,(0,4.014,5.64),(3.204,.109,1.28))
        a.box('gxGrey',(0,3.921,5.104),(3.256,.077,.081))
        for d in SIDES:
            a.box('alloy',(d*.589,3.929,5.65),(.083,.067,1.274))
    else:
        for j in range(5):
            a.box('brass',(0,5.011,5.123+.252*j),(1.226,.081,.043))
    row(o,a,'SCM crown' if scm else 'lined structural bays',13 if scm else 10,1.28)


def museum(o,view):
    a=Parts()
    a.pad('gxIns',(0,1.99,17.846),(5.806,3.997,.086),.895)
    a.pad('gxGrey',(0,1.863,17.716),(5.242,3.724,.17),.401)
    a.pad('gxDark',(0,1.858,17.606),(4.76,3.417,.095),.317)
    for j in range(23):
        a.box('alloy',((j-11)*.202,1.883,17.512),(.044,3.323,.112))
    for j in range(5):
        a.box('grey',(0,.315+j*.762,17.492),(4.7,.064,.095))
    for j in range(4):
        a.box('dark',(0,.207+j*.049,16.269+j*.367),(4.762,.057,.378))
    for z in (9.071,13.02):
        a.rod('dark',(1.975,1.594,z),(1.975,2.371,z),.031)
        for r in (.146,.222,.289):
            rim(a,'alloy',1.975,2.37,z,r,.007)
        a.pin('gxPanel',1.975,2.37,z-.046,.065,.09)
        for i in range(5):
            t=tau*i/5
            path(a,'gxGrey',.034,(1.975,2.37,z),(1.975+.221*sin(t),2.37+.221*cos(t),z))
    o.save(a,'Cabin aft grille and circulation fans')
    a=Parts()
    a.box('gxBlue',(2.017,.908,8.074),(1.104,1.813,1.294))
    a.box('gxIns',(2.019,.909,7.413),(.949,1.661,.04))
    a.box('grey',(1.451,.932,8.075),(.043,1.611,1.15))
    a.box('gxDeck',(1.414,1.179,8.075),(.043,.826,1.015))
    for j in range(6):
        a.box('hull',(1.418,.643-.055*j,7.994),(.026,.019,.866-.05*(j%3)))
    row(o,a,'museum display cases',6,1.303)
    a=Parts()
    a.box('gxTape',(2.019,1.276,7.381),(.627,.432,.027))
    # A miniature original section model instead of reproducing exhibit graphics.
    for j in range(6):
        path(a,'ivory',.008,(1.807+j*.071,1.164,7.357),(1.807+j*.071,1.329,7.357),
             (1.876+j*.071,1.383,7.357))
    a.box('dark',(2.002,.442,6.773),(.049,.791,.051))
    a.box('gxDark',(2.002,.062,6.773),(.449,.072,.419))
    a.pad('alloy',(2.002,.828,6.773),(.721,.057,.439),.056,1)
    a.box('shell',(2.002,.863,6.773),(.531,.018,.31))
    o.save(a,'Cabin interpretive stand')
    view((.455,1.625,5.579),(-.09,1.476,12.12),63,'博物館貨艙','Museum cargo bay','博物館の貨物室')
    view((-1.492,1.347,9.53),(2.21,1.146,10.871),57,'側牆展櫃','Exhibition cases','展示ケース')
    view((.572,.723,8.466),(-1.977,.162,10.251),48,'繫留環與地板','Tie-down rings and floor','固縛環と床面')
    view((-.383,1.886,13.536),(.0,1.831,17.61),52,'後端格柵','Aft closure grid','後部の格子')


def exhibit(o,k,view):
    if k=='c5b':
        troops(o,view)
    else:
        freight(o,k)
        {'c5a':museum,'c5c':space,'c5m':pallets}[k](o,view)


def space(o,view):
    petals(o)
    # STTARS-inspired exhibit; leave the tow units outside this section.
    a=Parts()
    def cover(w,h,z):
        return [(-w,.92,z),(w,.92,z)]+[(w*cos(i*pi/22),2.172+(h-2.172)*sin(i*pi/22),z)
                                       for i in range(23)]
    a.loft('ivory',[cover(w,h,z) for w,h,z in ((1.964,4.731,8.232),(2.01,4.825,8.294),
                       (2.033,4.853,8.39),(2.033,4.853,16.705),(2.01,4.825,16.804),
                       (1.964,4.731,16.866))])
    a.box('alloy',(0,.299,12.549),(4.244,.41,8.967))
    a.box('grey',(0,.686,12.549),(4.102,.412,8.85))
    a.box('hull',(0,.929,12.549),(4.242,.139,8.978))
    for d in SIDES:
        a.box('gxGrey',(d*1.778,.102,12.549),(.183,.093,8.955))
        a.box('alloy',(d*2.112,.246,12.549),(.109,.094,8.966))
        a.box('grey',(d*2.047,1.058,12.549),(.072,.07,8.807))
        for x in (1.39,1.914):
            a.rod('grey',(d*x,.481,7.986),(d*x,3.158,7.986),.038)
        path(a,'alloy',.036,(d*1.39,3.158,7.986),(d*1.914,3.158,7.986),
             (d*1.47,3.921,7.986),(d*.752,4.601,7.986),(0,4.792,7.986))
        path(a,'alloy',.057,(0,.871,8.101),(d*1.411,2.331,8.101),
             (d*.724,4.522,8.101))
        for i in range(9):
            a.rod('grey',(d*1.39,.53+.302*i,7.986),(d*1.912,.53+.302*i,7.986),.024)
        a.pad('gxGrey',(d*.741,1.582,7.977),(.684,.814,.309),.038)
        a.pad('ivory',(d*.741,1.582,7.808),(.598,.737,.058),.026)
        a.box('alloy',(d*.524,1.532,7.758),(.043,.157,.053))
        for i in range(8):
            a.box('gxGrey',(d*.749,1.68+.026*i,7.77),(.384,.009,.018))
        path(a,'grey',.058,(d*1.394,.71,7.99),(d*1.394,.329,7.434),(d*.52,.329,7.304))
        a.pin('rubber',d*.348,.314,7.938,.163,.193)
        a.pin('chrome',d*.348,.314,7.922,.114,.042)
        path(a,'gxDark',.017,(d*.789,1.185,7.891),(d*.843,.875,7.808),
             (d*1.18,.673,7.892),(d*1.281,.796,8.071))
    a.box('gxGrey',(0,.339,7.287),(1.205,.129,.123))
    rim(a,'alloy',0,.339,7.111,.123,.03,1)
    a.pad('grey',(0,2.258,8.213),(1.673,1.241,.094),.117)
    a.pad('ivory',(0,2.258,8.151),(1.54,1.137,.066),.109)
    for d in SIDES:
        a.box('alloy',(.636*d,2.296,8.098),(.046,.212,.054))
    o.save(a,'Cabin transport canister and tow frame')
    a=Parts()
    for d in SIDES:
        a.box('grey',(d*2.046,.726,8.258),(.141,.534,.098))
        path(a,'alloy',.021,(d*2.137,.883,8.258),(d*2.137,1.171,8.258),
             (d*2.075,1.234,8.258),(d*2.029,1.234,8.258))
        a.pin('gxGrey',d*2.127-.047,.711,8.258,.037,.094,0)
        a.box('gxWarn',(d*2.171,.266,8.258),(.018,.078,.17))
    row(o,a,'canister clamps',16,.569)
    view((-.071,2.147,5.367),(0,2.44,8.956),80,'加高航太貨艙','Space Cargo Modified hold','宇宙貨物用の拡張区画')
    view((-2.481,1.291,8.503),(-2.066,.864,9.24),62,'運輸箱側邊固定架','Container clamps','輸送容器の固定部')
    view((.43,4.277,6.138),(-.072,4.177,9.442),63,'拆除載員艙後的拱頂','Enlarged upper contour','兵員室撤去後の天井')
    view((1.776,1.253,6.096),(.194,.775,7.965),57,'牽引架與接口','Tow frame and fittings','牽引フレーム')


def pallets(o,view):
    # 88 x 108 inch 463L footprints. Boxes and criss-cross webbings share
    # a rail, but leave the rear handling zone and central passage clear.
    a=Parts()
    for d in SIDES:
        x=d*1.282
        a.pad('alloy',(x,.114,7.514),(2.235,.112,2.743),.046,1)
        a.box('gxMoss',(x,.179,7.514),(2.126,.039,2.638))
        for i in range(3):
            for j in range(4):
                u=x+(i-1)*.694
                z=7.514+(j-1.5)*.647
                for r in range(3 if d==1 else 4):
                    y=.463+r*.536
                    a.box('gxKhaki' if (j+i+r)%3 else 'gxCork',(u,y,z),(.688,.529,.642))
                    a.box('gxNet',(u,y,z),(.089,.534,.647))
                    for h in SIDES:
                        if i==1+h:
                            a.box('ivory',(u+h*.346,y+.071,z),(.01,.126,.182))
                        if (j,h) in ((0,-1),(3,1)):
                            a.box('ivory',(u+.162,y+.046,z+h*.323),(.14,.129,.008))
        height=1.806 if d>0 else 2.342
        for i in range(5):
            z=6.321+.607*i
            a.box('orange' if i in (1,3) else 'olive',(x,height+.022,z),(2.111,.021,.059))
            for h in SIDES:
                u=x+h*1.058
                a.box('orange' if i in (1,3) else 'olive',(u,(height+.141)/2,z),(.024,height-.106,.061))
                a.box('alloy',(u+.021*h,.434,z),(.033,.166,.086))
                a.box('gxDark',(u+.044*h,.459,z),(.019,.084,.043))
                a.pin('chrome',u-.031,.159,z,.034,.063,0)
                if i<4:
                    for j in range(3):
                        y=.2+(height-.2)*j/3
                        for sign in SIDES:
                            path(a,'gxMoss',.012,(u+.018*h,y,z+(.607 if sign>0 else 0)),
                                 (u+.018*h,y+(height-.2)/3,z+(.607 if sign<0 else 0)))
        for i in range(5):
            u=x+(i-2)*.494
            a.box('gxMoss',(u,height+.041,7.514),(.041,.017,2.659))
            for h in SIDES:
                z=7.514+h*1.321
                a.box('gxMoss',(u,(height+.141)/2,z),(.042,height-.067,.017))
                a.box('alloy',(u,.227,z+.019*h),(.066,.103,.038))
                if i<4:
                    for j in range(3):
                        y=.2+(height-.2)*j/3
                        for sign in SIDES:
                            path(a,'olive',.012,(u+(.494 if sign>0 else 0),y,z+.019*h),
                                 (u+(.494 if sign<0 else 0),y+(height-.2)/3,z+.019*h))
    row(o,a,'463L medical loads',2,3.033)
    a=Parts()
    for d in SIDES:
        a.box('gxGrey',(d*2.128,.289,15.768),(1.164,.316,3.978))
        for j in range(15):
            a.box('alloy',(d*(1.583+.078*j),.468,15.768),(.034,.05,3.906))
        for j in range(32):
            a.box('alloy',(d*2.128,.469,13.839+.123*j),(1.159,.057,.03))
        for z in (14.184,15.551,17.146):
            x=d*2.444
            rim(a,'gxDark',x,1.211,z,.423,.036)
            a.pin('alloy',x,1.211,z-.071,.083,.143)
            for i in range(4):
                t=tau*i/4+.371
                path(a,'gxPanel',.018,(x,1.211,z),(x+.421*cos(t),1.211+.421*sin(t),z))
            path(a,'dark',.043,(x,.477,z),(x,1.211,z))
            a.box('red',(d*1.531,.316,z),(.043,.14,.481))
    for j in range(3):
        x=(-.538,.486,.41)[j]
        z=(14.769,15.075,15.11)[j]
        y=.318 if j<2 else .851
        w=1.084 if j<2 else .824
        a.pad('rubber',(x,y,z),(w,.513,.828),.057,1)
        a.pad('gxPanel',(x,y+.158,z),(w+.014,.073,.848),.066,1)
        for d in SIDES:
            u=x+d*w*.344
            a.box('alloy',(u,y+.118,z+.431),(.059,.139,.025))
            a.box('dark',(u,y+.138,z+.449),(.043,.069,.019))
            a.box('gxDark',(u,y-.031,z),(.074,.468,.841))
        path(a,'alloy',.014,(x-.116,y,z+.414),(x-.116,y,z+.474),
             (x+.116,y,z+.474),(x+.116,y,z+.414))
    o.save(a,'Cabin aft walkways and cases')
    view((-.234,1.896,16.532),(0,1.387,11.429),60,'兩列繫網貨盤','Twin pallet lanes','二列の貨物パレット')
    view((-.243,2.916,13.744),(-.359,1.656,9.32),60,'貨網與束帶','Nets and tension straps','貨物網とベルト')
    view((.357,1.581,12.572),(1.741,.881,15.38),67,'艙尾走道與器材箱','Aft walks and cases','後部の通路と機材箱')
    view((1.172,.782,13.343),(.915,.147,11.884),49,'滾輪軌道與貨盤底座','Roller track and pallet base','ローラーとパレット底部')


def breaker_station(o,k):
    """Return wall of the engineer's console; pack the outboard end inboard."""
    a=Parts()
    a.pad('gxGrey',(0,1.089,0),(.855,1.482,.107),.063)
    if k=='c5a':
        for i in range(3):
            x=(i-1)*.237
            a.box('gxPanel',(x,1.392,.068),(.228,.789,.027))
            for j in range(8):
                y=1.708-j*.087
                c='red' if i==0 else ('gxSky','gxKhaki','gxMoss','brass')[(j+i)%4]
                a.box(c,(x,y,.083),(.202,.08,.015))
                for h in range(5):
                    a.pin('rubber',x+.038*(h-2),y,.091,.011,.032)
                a.box('grey',(x,y+.026,.094),(.114,.006,.004))
        a.box('gxMoss',(0,.672,.068),(.806,.507,.071))
        for i in range(11):
            x=(i-5)*.067
            a.box('gxDeck',(x,.682,.119),(.061,.408,.074))
            a.box('ivory',(x,.734,.158),(.041,.192,.005))
            a.box('red',(x,.612,.158),(.042,.034,.005))
            a.pin('gxDark',x,.551,.158,.012,.005)
    elif k=='c5m':
        for i in range(4):
            x=.293-i*.193
            a.box('gxDark',(x,.889,.066),(.178,.837,.027))
            for j in range(2):
                for d in SIDES:
                    u=x+.042*d
                    y=.69+.401*j
                    a.pad('gxPanel',(u,y,.118),(.072,.353,.097),.013)
                    a.box('ivory',(u,y,.169),(.041,.219,.004))
                    a.pin('rubber',u,y+.138,.17,.016,.009)
                a.box('alloy',(x,y-.182,.094),(.186,.018,.173))
        for i in range(3):
            x=(i-1)*.246
            for j in range(4):
                a.box('gxDeck' if i else 'red',(x,1.41+j*.089,.071),(.23,.079,.041))
                knobs(a,x-.083,1.41+j*.089,.093,5,.042)
    else:
        for i in range(3):
            a.pad('dark',(0,1.621-i*.193,.066),(.733,.179,.036),.021)
            for j in range(2):
                knobs(a,-.314,1.578+j*.071-i*.193,.084,14,.048)
        for i in range(3):
            a.pad('gxPanel',(0,.998-i*.213,.103),(.715,.192,.112),.019)
            a.box('alloy',(0,.998-i*.213,.172),(.235,.021,.061))
        if k=='c5c':
            a.box('gxGrey',(0,1.347,.124),(.551,.794,.061))
            a.box('ivory',(0,1.347,.164),(.491,.712,.023))
            for i in range(12):
                a.box('alloy',(0,1.637-i*.048,.178),(.387,.004,.005))
            a.box('gxPanel',(0,1.674,.183),(.149,.061,.039))
    o.save(place(a,.921,0,2.474,pi),'Avionics FE return rack')


def petals(o):
    """SCM cutaway through the fanned-out rear shell, at the end of the bay."""
    frame=Parts()
    for d in SIDES:
        frame.box('gxPanel',(d*2.843,1.074,21.587),(.246,2.148,.11))
        lip=[]
        for j in range(18):
            t=j*pi/34
            lip.append([(d*(2.956-r)*cos(t),2.14+(3.043-r)*sin(t),z)
                        for r,z in ((0,21.53),(.261,21.53),(.261,21.642),(0,21.642))])
        frame.loft('gxPanel',lip)
    frame.box('gxGrey',(0,.073,21.589),(5.589,.146,.106))
    o.save(frame,'Cabin SCM aft pressure frame')
    for d,side in zip(SIDES,('port','starboard')):
        a=Parts()
        # One moving leaf per side. Keep the centre joint and overhead opening
        # clear. Shorten the conical tails to show the extended upper contour.
        def section(z,scale):
            return [(d*x*scale,5.047-(5.047-y)*scale,z)
                    for x,y in ((.024,.084),(2.853,.084),(2.853,2.071),
                                (2.726,2.944),(2.309,3.863),(1.673,4.544),
                                (.888,4.919),(.024,5.047))]
        a.loft('gxIns',[section(21.833,1),section(21.957,.996),section(23.795,.727)])
        a.loft('gxGrey',[section(21.782,.974),section(21.849,.974)])
        for i in range(8):
            x=(i*.341+.078)*d
            height=4.77-.018*i**2-.0019*i**3
            a.box('alloy',(x,.228+height/2,21.739),(.071,height,.096))
            for j in range(3):
                a.box('gxPanel',(x,.483+j*1.164,21.693),(.091,.122,.037))
        for j,w in enumerate((2.61,2.61,2.61,2.61,2.47,2.16,1.67)):
            a.box('gxPanel',(d*(.078+w/2),.351+j*.667,21.713),(w,.055,.068))
        for j in range(5):
            a.box('gxWarn',(.079*d,.558+j*.912,21.675),(.066,.247,.022))
        a.box('grey',(d*1.456,1.326,21.68),(1.296,.804,.064))
        for i in range(5):
            a.box('gxGrey',(d*1.456,.997+i*.166,21.665),(1.036,.034,.028))
        o.joint(a,'SCM '+side+' petal','loading',(d*3.17,5.126,21.837),Z,d*1.65806)
