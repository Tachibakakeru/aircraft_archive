"""Antonov regional jets and freighter. See models/blender/arc-jet.md."""
from math import sin, cos, pi
from executive_interiors import Parts, PALETTE, arc

PALETTE.update(uaSteel=(.133,.163,.244), uaNight=(.026,.048,.104),
               uaCarpet=(.033,.055,.08), uaPale=(.51,.63,.79), uaBlue=(.056,.105,.246),
               uaFlax=(.58,.58,.57), uaGold=(.96,.52,.024), uaAqua=(.033,.36,.31))

X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
SIDES=(-1,1)


def row(o,kit,name,offsets):
    start=len(o.meshes)
    o.save(kit,name)
    for m in o.meshes[start:]:
        m['repeatZ']=offsets


def porthole(a,mat,x,y,z,step,w,h,r):
    # Four strips from the rounded reveal to a rectangular wall section.
    # Match both sides of the reveal, including the depth of the wall.
    s=1 if x>0 else -1
    bezel=list(arc(w,h,r,7))
    outer=list(arc(step,h+.145,.001,7))
    for i in range(len(bezel)):
        j=(i+1)%len(bezel)
        a.loft(mat, [[(u,y+b,z+c) for c,b in [bezel[i],bezel[j],outer[j],outer[i]]]
                     for u in (x,x+.034*s)])
        a.rod('shell',(x,y+bezel[i][1],z+bezel[i][0]),(x,y+bezel[j][1],z+bezel[j][0]),.009,6)


def strip(a,mat,u0,u1,height,z0,z1,rise,thickness=.025):
    # Cambered lining, with a crown tangent at u0.
    arcpts=[(u0+(u1-u0)*sin(i*pi/24),height-rise*(1-cos(i*pi/24))) for i in range(13)]
    for (x,h),(xx,hh) in zip(arcpts,arcpts[1:]):
        a.loft(mat,[[(x,h,z),(xx,hh,z),(xx,hh+thickness,z),(x,h+thickness,z)] for z in (z0,z1)])


def seat(a,x,z,w,mat,side,head,club=False,loose=False):
    # Curved shell with a recessed central cover, separate restraint and tray.
    b=z+.188
    a.pad('uaSteel',(x,.27,z),(w*.73,.23,.36),.04,1)
    for d in SIDES:
        a.rod('alloy',(x+d*w*.317,.01,z+.10),(x+d*w*.317,.372,z-.04),.019)
        a.pad('fog',(x+d*w*.317,.018,z),(.032,.032,.42),.012)
    a.pad(side,(x,.422,z),(w,.115,.456),.055,1,.032)
    a.pad(mat,(x,.473,z-.02),(w*.71,.037,.395),.046,1,.014)
    a.loft(side,[[(x+i,y,u+j) for i,j in arc(w*t,d,r)] for y,u,t,d,r in
                 [(.4,b-.05,.87,.105,.03),(.49,b-.04,1,.105,.03),(.82,b+.02,1,.112,.03),
                  (1.05,b+.059,.98,.114,.043),(1.153,b+.077,.91,.1,.038),(1.17,b+.078,.79,.072,.032)]])
    for yy,u in ((.642,b-.085),(.914,b-.039)):
        a.pad(mat,(x,yy,u),(w*.664,.273,.095),.043,2,.025)
    a.pad(head,(x,1.121,b+.008),(w*.795,.186,.102),.042,2,.032)
    if not loose:
        a.pad('alloy',(x,.826,b+.092),(w*.799,.279,.024),.02)
        a.pad('shell',(x,.831,b+.106),(w*.72,.234,.013),.016)
        a.pad('ash',(x,.952,b+.122),(.062,.029,.017),.006)
    a.pad('uaSteel',(x,.563,b+.065),(w*.73,.146,.047),.024)
    for d in SIDES:
        a.pad('fog',(x+d*w*.482,.607,z-.017),(.037 if not club else .082,.091 if not club else .21,.411),.024,0)
        a.pad(side,(x+d*w*.482,.664 if not club else .721,z-.019),(.043 if not club else .079,.032,.406),.013,0)
        a.rod('uaCarpet',(x+d*.174,.494,z+.048),(x+d*.014,.501,z-.101),.012,6)
    a.box('chrome',(x,.51,z-.1),(.057,.019,.042))


def keys(a,starts,y,z,qty,pitch,up=False):
    for i in range(qty):
        x=starts+i*pitch
        mat=('uaFlax' if i%7==1 else 'bay') if not up else ('amber' if i%6==2 else 'bezel')
        a.box(mat,(x,y,z),(pitch*.8,.014,.018))
        a.box('alloy',(x,y+(-.008 if up else .008),z),(.006,.003,.003))


def jet_deck(o,k):
    transport=k=='an178'
    long=k=='an158'
    edge=1.16 if transport else 1.098
    seatline=.576 if transport else .55
    c=Parts()
    c.box('uaCarpet',(0,-.039,.283),(edge*2,.075,3.27))
    c.box('shell',(0,1.911,.403),(edge*2,.057,3.044))
    c.box('shell',(0,.95,1.89),(edge*2,1.9,.06))
    c.pad('uaSteel',(0,1,1.842),(.699,1.85,.039),.07)
    c.box('uaSteel',(0,.521,-1.303),(edge*2,1.042,.074))
    c.box('ivory',(0,1.795,-1.09),(edge*2,.215,.12))
    c.rod('fog',(0,1,-1.27),(0,1.74,-1.055),.034)
    for sign in SIDES:
        side=sign*edge
        c.box('silk',(side,.534,.289),(.032,1.068,3.24))
        c.box('silk',(side,1.48,1.095),(.035,.86,1.587))
        c.box('uaSteel',(side-sign*.032,1.059,-.346),(.11,.113,1.565))
        c.rod('silk',(side,1.04,-1.28),(side*.884,1.788,-1.06),.075)
        c.rod('silk',(side,1.04,.0),(side*.932,1.828,.06),.048)
        c.pad('ivory',(side,1.81,-.32),(.39,.19,1.602),.072)
        c.rod('silk',(sign*.732,1.035,-1.282),(sign*.802,1.779,-1.066),.041)
        c.pad('uaSteel',(side*.896,.496,-.16),(.242,.674,1.282),.045,1)
        c.pad('bay',(side*.89,.843,-.238),(.145,.024,.54),.024,1)
        for i in range(8):
            c.pin('bezel',side*.89,.858,-.455+.05*i,.014,.012,1)
        c.rod('ebony',(side*.914,1.54,.239),(side*.914,1.21,.232),.018)
        x=seatline*sign
        o.seat(c,x,.463,.452,1,'uaFlax' if transport else 'ash',True)
        for j in SIDES:
            c.rod('uaCarpet',(x+j*.17,1.09,.464),(x+j*.084,.517,.421),.022)
        if transport or long:
            c.pad('uaNight',(side*.763,.483,1.46),(.45,.11,.38),.035,1)
            c.pad('suede',(side*.763,.839,1.703),(.46,.63,.078),.041)
            c.rod('alloy',(side*.763,.004,1.46),(side*.763,.436,1.46),.04)
    o.save(c,'Antonov cockpit shells')
    a=Parts()
    a.pad('uaSteel' if transport or long else 'ash',(0,.705,-.93),(2.02,.573,.275),.096)
    a.pad('bay',(0,1.048,-.956),(2.074,.123,.499),.05,1,.015)
    a.pad('uaNight',(0,1.114,-.92),(2.047,.032,.497),.053,1)
    for n in range(19):
        x=(n-9)*.092
        a.box('bezel',(x,1.048,-.699),(.082,.079,.025))
        if n%3==2 or n==9:
            a.box('ink',(x,1.067,-.682),(.067,.021,.011))
            for j in range(5):
                a.box('green',(x-.024+j*.012,1.065,-.674),(.007,.009,.005))
        a.pin('edge',x,1.03,-.681,.019,.025)
        a.pin('ash',x,1.03,-.656,.017,.004)
    # Five portrait indicators and two narrow backup instrument columns.
    h,w=(.284,.201) if transport else (.279,.197)
    for i,x in enumerate([-.688,-.432,0,.432,.688]):
        o.display(a,('pfd','nav','eng','nav','pfd')[i],x,.804,-.761,w,h)
        for j in range(6):
            a.box('charcoal',(x-.085+j*.034,.628,-.765),(.025,.017,.013))
    for side in SIDES:
        for i in range(3):
            x=side*.236;y=.91-.111*i
            a.pin('bezel',x,y,-.789,.052,.028)
            if i==0:
                o.displays.append(dict(kind='hsi' if side>0 else 'attitude',centre=[x,y,-.759],w=.093,h=.093))
            else:
                a.pin('ink',x,y,-.761,.045,.004)
                a.rod('ivory',(x,y,-.754),(x+.02*side,y+.026,-.754),.002)
        for y in [.7,.81,.92]:
            a.pin('bezel',.887*side,y,-.79,.049,.028)
            for j in range(12):
                a.pin('fog',.887*side+.039*cos(pi*j/6),y+.039*sin(pi*j/6),-.762,.002,.003)
    # The lower mask conceals the wiring chase on both sides of the pedestal.
    for sign in SIDES:
        a.pad('bay',(sign*.622,.309,-.89),(.784,.518,.139),.041)
        a.pad('charcoal',(sign*.642,.235,-.81),(.495,.341,.029),.039)
        for j in range(6):
            a.box('uaSteel',(sign*.642,.306-.025*j,-.791),(.25,.009,.012))
    # The starboard maintenance annunciator strip is enlarged on the transport.
    if k=='an148':
        # The -100B panel places local switch banks outboard of the flight controls.
        for s in SIDES:
            for j in range(3):
                a.box('bezel',(s*.937,.61+j*.026,-.777),(.083,.018,.031))
                a.pin('amber',s*.906,.61+j*.026,-.759,.006,.007)
    for n in range(10 if transport else 7 if long else 6):
        a.box('green' if n%5 else 'amber',(.337+.052*n,.542,-.786),(.031,.014,.012))
    o.save(a,'Flight instruments KSEIS')

    pedestal=Parts()
    pedestal.pad('uaSteel',(0,.247,-.155),(.452,.485,1.196),.041,1)
    pedestal.pad('bay',(0,.503,-.116),(.434,.025,1.085),.022,1)
    for side in SIDES:
        x=side*.103
        pedestal.pad('ash',(x,.55,-.545),(.191,.089,.264),.015,1)
        pedestal.box('ink',(x,.6,-.592),(.138,.014,.123))
        for i in range(5):
            pedestal.box('green' if i%3==0 else 'cyan',(x-.012,.608,-.635+i*.022),(.095-(i%3)*.02,.004,.005))
        for i in range(3):
            keys(pedestal,x-.073,.599,-.507+.031*i,8,.021)
        for i in range(5):
            keys(pedestal,x-.073,.527,.127+i*.045,6,.029)
        for i in range(3):
            pedestal.pin('edge',side*(.06+.05*i),.514,.038,.017,.03,1)
        # Suspended yoke with separate column boot. Three fit options of the same wheel.
        depth=-.272 if transport else -.297
        cx=seatline*side
        span=.148 if transport else .136
        y=.757
        pedestal.rod('uaNight',(cx,.035,depth),(cx,.742,depth),.051)
        for i in range(24):
            sleeve=[(cx+r*cos(j*pi/12),y+r*sin(j*pi/12)) for r,j in
                    [(.035,i),(.056,i),(.056,i+1),(.035,i+1)]]
            pedestal.loft('uaSteel',[[(a,b,q) for a,b in sleeve] for q in (depth+.046,depth+.104)])
        yoke=Parts()
        z=depth+.183
        yoke.pin('charcoal',cx,y,depth+.102,.029,.072)
        yoke.pad('suede',(cx,y,z),(.142,.117,.053),.034)
        yoke.pad('uaSteel',(cx,y+.004,z+.029),(.1,.069,.009),.022)
        for sign in SIDES:
            a=cx+sign*span
            yoke.line('ebony',.02,(cx,y-.03,z),(a-sign*.032,y-.031,z),
                      (a,y+.003,z),(a-sign*.013,y+.092,z-.009))
            yoke.pad('bezel',(a-sign*.008,y+.089,z-.011),(.054,.066,.058),.019)
            yoke.pin('red' if sign==side else 'alloy',a-sign*.008,y+.091,z+.019,.01,.009)
        if long or transport:
            yoke.pad('fog',(cx,y+.01,z+.036),(.059,.028,.004),.004)
        o.joint(yoke,'Yoke '+str(side),'ailerons',(cx,y,z),Z,-.724 if not transport else -.703,[0,0,.043])
        for sign in SIDES:
            x=cx+sign*.113
            pedal=Parts()
            pedal.pad('dark',(x,.211,-.555),(.137,.159,.041),.024)
            pedal.pin('alloy',x-.075,.216,-.555,.024,.15,0)
            for i in range(5 if transport else 4):
                pedal.box('alloy',(x,.166+.023*i,-.532),(.119,.006,.007))
            o.joint(pedal,'Pedal '+str(side)+' '+str(sign),'rudder',(x,.211,-.555),X,.23*sign,[0,0,-.045*sign])
    for i,(x,ch,mat) in enumerate([(-.164,'spoilers','charcoal'),(0,'power','uaGold'),(.158,'flaps','edge')]):
        for u in ([x-.033,x+.033] if i==1 else [x]):
            pedestal.box('ink',(u,.526,-.201),(.028,.011,.302))
            for tick in range(7):
                pedestal.box('shell',(u+.019,.526,-.344+.046*tick),(.009,.006,.006))
        bar=Parts()
        tall=(.164 if long else .154) if i==1 else .105
        for u in ([-.033,.033] if i==1 else [x]):
            bar.rod('alloy',(u,.551,-.198),(u,.55+tall,-.198),.009)
            bar.pad(mat,(u,.55+tall,-.198),(.062,.069,.052),.016)
            bar.pin('bay',u,.55+tall,-.167,.007,.006)
            # Recess the button into a visible boss. On the old mesh the
            # circular button floated 5 mm aft of the handle.
            bar.pin('ebony',u,.55+tall,-.174,.012,.008)
            for side in SIDES:
                bar.pin('alloy',u+side*.0305,.55+tall,-.198,.009,side*.0011,0)
            if i==1 and transport:
                bar.pad('uaGold',(u,.578+tall,-.205),(.057,.027,.054),.012)
                bar.box('ebony',(u,.579+tall,-.175),(.029,.009,.003))
            if i==1 and long:
                bar.rod('alloy',(u,.61,-.209),(u,.672,-.255),.007)
                bar.pin('uaSteel',u-.022,.677,-.255,.012,.044,0)
        o.joint(bar,'Pedestal '+ch,ch,(x,.55,-.198),X,-.637 if i==1 else .553)
    if k=='an148':
        for x in (-.103,.103):
            pedestal.pad('ash',(x,.529,.383),(.18,.026,.082),.013,1)
            pedestal.box('ink',(x,.545,.383),(.165,.019,.056))
    if transport:
        for side in SIDES:
            pedestal.pad('uaSteel',(side*.176,.55,.355),(.063,.056,.094),.015)
            pedestal.pin('red',side*.176,.58,.355,.017,.013,1)
    o.save(pedestal,'Pedestal radio and guidance')
    overhead=Parts()
    overhead.pad('uaSteel',(0,1.827,-.431),(.967,.116,1.167),.078,1)
    for i in range(5):
        x=(i-2)*.179
        overhead.pad('bay',(x,1.76,-.457),(.168,.019,1.019),.009,1)
        for j in range(8):
            z=-.906+.114*j
            keys(overhead,x-.061,1.744,z,4,.039,True)
            if (i+j)%4==1:overhead.pin('edge',x,1.717,z+.046,.017,.031,1)
            else:overhead.box('fog',(x,1.745,z+.045),(.103,.007,.006))
    for j,ch in enumerate(['display','light','gear','loading' if transport else 'cabin_doors','trim']):
        x=(j-2)*.153
        overhead.pin('bezel',x,1.74,.089,.026,.032,1)
        lever=Parts()
        lever.rod('alloy',(x,1.73,.089),(x,1.685,.089),.007)
        lever.pad(('red','ivory','charcoal','amber','green')[j],(x,1.679,.089),(.034,.028,.033),.011)
        o.joint(lever,'Overhead '+ch,ch,(x,1.73,.089),X,.65)
    o.save(overhead,'Overhead distribution')
    for v in [((-seatline,1.211,.396),(-.346,.788,-.765),78),((.08,1.305,.619),(0,.771,-.823),79),
              ((seatline,1.217,.345),(.41,.781,-.68),67),((0,1.193,.23),(0,.514,-.244),57),
              ((.012,1.16,.309),(0,1.78,-.35),77)]:
        o.view(*v)


def passenger(o,l):
    shell=Parts()
    wall=1.532
    start=2.04
    count=10 if l else 9
    end=start+count*.764
    shell.box('uaNight',(0,-.062,(start+end)/2),(3.09,.12,end-start))
    shell.box('shell',(0,1.03,1.993),(3.1,2.12,.088))
    shell.pad('ash',(0,1.01,2.042),(.74,1.952,.05),.04)
    shell.pad('silk',(0,1.01,2.074),(.66,1.855,.023),.036)
    shell.pin('bezel',.22,.991,2.087,.036,.023)
    shell.box('shell',(0,1.01,end),(3.1,2.066,.04))
    for j in range(35):
        shell.rod('uaNight' if j%2 else 'uaBlue',(-.547+j*.032,.006,end-.043),(-.547+j*.032,1.94,end-.043),.024)
    for s in SIDES:
        x=wall*s
        for y,h in [(.397,.795),(1.716,.71)]:
            shell.box('silk',(x+.018*s,y,(start+end)/2),(.038,h,end-start))
        shell.box('uaSteel',(x-s*.041,.12,(start+end)/2),(.084,.24,end-start))
        strip(shell,'ivory',0,s*1.15,2.03,start,end,.238)
        shell.rod('lamp',(s*.485,1.991,start),(s*.485,1.991,end),.016)
        shell.rod('cream',(s*1.34,1.509,start),(s*1.34,1.509,end),.009)
    o.save(shell,'Cabin entrance and crown')
    unit=Parts()
    for s in SIDES:
        porthole(unit,'silk',wall*s,1.077,0,.764,.251,.423,.115)
        unit.pad('silk',(s*1.081,1.766,0),(.931,.435,.759),.139,2,.014)
        unit.pad('shell',(s*.65,1.753,0),(.092,.264,.752),.071,0,.014)
        unit.pad('fog',(s*.59,1.743,0),(.034,.05,.154),.022,0)
        unit.pad('bone',(s*1.05,1.53,0),(.243,.032,.58),.024,1)
        for i in range(3):
            unit.pin('lamp',s*1.106,1.506,(i-1)*.12,.023,.012,1)
            unit.pin('grey',s*.981,1.506,(i-1)*.12,.036,.012,1)
            unit.pin('ebony',s*.981,1.502,(i-1)*.12,.026,.005,1)
            unit.pin('shell',s*.981,1.499,(i-1)*.12,.021,.005,1)
            unit.pin('charcoal',s*.981,1.498,(i-1)*.12,.012,.002,1)
        unit.box('uaSteel',(s*.574,1.74,0),(.007,.018,.114))
    row(o,unit,'Cabin reveals and bins',[start+.382+j*.764 for j in range(count)])
    if l:
        club=Parts()
        for x in (-1.088,-.458,.458,1.088):seat(club,x,0,.591,'uaFlax','shell','bone',True)
        row(o,club,'Cabin club seats',[2.878,3.742,4.606])
    seats=Parts()
    for x in (-1.237,-.74,.214,.713,1.212):
        seat(seats,x,0,.476,'uaBlue' if l else 'uaPale','silk' if l else 'fog','uaBlue' if l else 'ivory')
    pitch=.7874 if l else .813
    rows=5 if l else 7
    first=5.672 if l else 2.782
    row(o,seats,'Cabin 2-3 economy',[first+i*pitch for i in range(1,rows)])
    firstrow=Parts()
    for x in (-1.237,-.74,.214,.713,1.212):
        seat(firstrow,x,first,.476,'uaBlue' if l else 'uaPale','silk' if l else 'fog',
             'uaBlue' if l else 'ivory',loose=x==.214)
    o.save(firstrow,'Cabin front economy')
    z=first+.362
    tray=Parts()
    tray.pad('edge',(.214,.827,z),(.364,.272,.022),.023)
    tray.pad('ivory',(.214,.827,z+.014),(.343,.249,.013),.021)
    tray.pin('shell',.322,.904,z+.022,.041,.004)
    o.joint(tray,'Cabin fold table','table',(.214,.689,z),X,pi/2)
    for v in [((-.25,1.318,first-.516),(-.25,1.1,end),69),((-.247,1.39,end-.462),(-.247,1.153,start),71),
              ((-.258,1.254,first+1.52),(.98,.901,first+2.463),63),
              ((.0 if l else -.25,1.283,2.251),(-1.044,.843,3.349),70),
              ((1.171,1.023,first+.729),(1.61,1.097,first+.621),61),
              ((-.174,1.088,first+.794),(.22,.783,first+.474),69)]:o.view(*v)
    return 2+(14 if l else 0)+rows*5

def cargo(o):
    # A clear central deck with floor locks. Repeated structure, no cargo copy
    # pasted into the cabin. A ramp control has its own moving lever on the wall.
    s=Parts()
    s.box('alloy',(0,-.076,8.034),(2.75,.144,12.024))
    s.box('fog',(0,1.366,2.013),(2.749,2.75,.054))
    s.pad('uaSteel',(0,1,2.044),(.786,1.992,.053),.063)
    s.pad('bay',(0,1.457,2.076),(.319,.328,.031),.049)
    s.pad('shell',(0,1.451,2.097),(.27,.28,.018),.042)
    s.box('alloy',(0,1.356,14.091),(2.76,2.755,.055))
    for side in SIDES:
        strip(s,'shell',0,side*1.374,2.75,2.04,14.04,.899)
        for dx in [.38,.865]:
            x=side*dx
            s.box('charcoal',(x,.009,8.04),(.135,.028,12))
            for sign in SIDES:
                s.box('uaGold',(x+.073*sign,.012,8.04),(.017,.026,12))
        s.box('uaSteel',(side*1.292,.166,8.04),(.186,.332,12))
        s.box('shell',(side*1.393,.621,8.04),(.046,1.246,12))
        s.box('shell',(side*1.393,1.81,8.04),(.046,.523,12))
        for i in range(6):
            x=side*(.626+i*.056)
            s.rod(('uaAqua','alloy','uaGold')[i%3],(x,2.413,2.05),(x,2.413,14.04),.014)
        s.box('dark',(side*.54,2.552,8.04),(.115,.149,12))
    for i in range(11):
        s.pad('grey',(0,.135+.225*i,14.038),(2.57,.076,.05),.021)
    o.save(s,'Cabin cargo forward pressure wall and ramp')
    b=Parts()
    for side in SIDES:
        porthole(b,'shell',1.37*side,1.394,0,1.5,.176,.188,.085)
        for i in range(8):
            for dx in (.38,.865):
                b.pin('chrome',side*dx-.048,.032,i*.18-.64,.015,.096,0)
                for stop in SIDES:
                    b.pin('dark',side*dx+stop*.048,.032,i*.18-.64,.014,stop*.006,0)
                    b.pin('alloy',side*dx+stop*.057,.024,i*.18-.616,.005,.003,1)
            b.box('dark',(side*1.188,.183,i*.18-.65),(.027,.131,.115))
        for i in range(3):
            b.box('alloy',(side*1.308,.794,-.644+.489*i),(.042,.811,.041))
        b.pad('lamp',(side*.222,2.684,.0),(.09,.028,.512),.027,1)
        b.rod('hull',(side*.583,2.551,0),(side*1.316,1.953,0),.035)
        b.rod('hull',(side*.182,2.703,0),(side*.593,2.551,0),.035)
        b.pad('grey',(side*1.226,.76,.28),(.114,.49,.61),.031,0)
        b.pad('olive',(side*1.156,.81,.28),(.097,.46,.551),.042,0)
        b.rod('uaNight',(side*1.086,.645,.24),(side*1.086,1.009,.24),.026)
    row(o,b,'Cabin hoist beams and rollers',[2.79+i*1.5 for i in range(8)])
    for index,z in enumerate((3.718,8.114)):
        bridge=Parts()
        bridge.box('uaGold',(0,2.315,z),(1.178,.107,.176))
        for s in SIDES:
            bridge.pin('charcoal',s*.537-.052,2.417,z,.055,.104,0)
        bridge.pin('uaSteel',-.142,2.228,z,.08,.284,0)
        o.joint(bridge,'Cabin bridge '+str(index),'crane',(0,2.315,z),Z,0,[0,0,3.314])
        cable=Parts()
        for x in (-.041,.041):
            cable.rod('ink',(x,2.141,z),(x,1.928,z),.006)
        o.joint(cable,'Cabin line '+str(index),'hoist',(0,2.141,z),Y,0)
        o.rig[-1].update(bridgeZ=3.314,payout=1.142/.213)
        hook=Parts()
        hook.pin('uaGold',0,1.866,z-.052,.059,.104)
        hook.line('dark',.012,*[(.047*cos(1.57+i*.32),1.775+.052*sin(1.57+i*.32),z)
                               for i in range(16)])
        o.joint(hook,'Cabin hook '+str(index),'hoist',(0,1.866,z),Y,0)
        o.rig[-1].update(bridgeZ=3.314,drop=1.142)
    c=Parts()
    c.pad('uaSteel',(1.272,1.437,12.242),(.133,.343,.426),.029,0)
    for j in range(4):c.pin('green',1.19,1.547,12.12+j*.079,.016,.025,0)
    o.save(c,'Cabin loading station')
    for j,ch in enumerate(['crane','hoist','load_panel']):
        z=12.121+j*.123
        a=Parts()
        a.pin('alloy',1.104,1.367,z,.014,.084,0)
        a.pin('amber' if j==0 else 'uaNight',1.073,1.367,z,.027,.037,0)
        o.joint(a,'Cabin '+ch,ch,(1.19,1.367,z),Z,.679)
    for v in [((.017,1.741,2.451),(0,.986,12.098),71),((.106,1.269,13.274),(0,1.32,2.72),69),
              ((-.21,.672,5.61),(.56,.011,6.984),57),((.08,1.364,11.715),(1.19,1.421,12.23),46),
              ((.957,1.236,2.347),(-.123,2.047,4.516),70),((-.623,1.602,10.461),(.196,.948,14.045),58)]:o.view(*v)


def build(o,k):
    jet_deck(o,k)
    freight=k=='an178'
    if freight:
        cargo(o)
        seats=4
    else:
        seats=passenger(o,k=='an158')
    common=[['機長席','Captain','機長席'],['五屏面板','Five displays','五面計器盤'],['右座','First officer','副操縦席'],
            ['中央台','Pedestal','中央台'],['頂板','Overhead','天井パネル']]
    aft=[['貨艙','Cargo bay','貨物室'],['望向前壁','Forward wall','前方隔壁'],['滾輪軌道','Roller tracks','ローラー'],
         ['裝卸控制','Load console','荷役操作盤'],['吊車與管線','Hoist and lines','ホイストと配管'],['尾門內側','Ramp interior','ランプ内側']] if freight else [
        ['經濟艙','Economy','普通席'],['走道向前','Forward aisle','通路前方'],['三人座','Three abreast','三人席'],
        ['商務艙','Business','ビジネス席'] if k=='an158' else ['雙人座','Seat pair','二人席'],
        ['舷窗','Window','窓際'],['餐桌','Meal tray','テーブル']]
    return dict(deck='Antonov '+k[2:],suite='AN-'+k[2:]+' · D-436',engines=2,width=2.746 if freight else 3.13,
                height=2.75 if freight else 2.0,seats=seats,labels=common+aft,**({} if freight else {'trayView':10}))
