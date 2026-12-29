"""Four independent static exhibits. Metres, Y up, nose toward -Z.
Photo references and approximations in models/blender/wide-special.md.
"""
from math import sin, cos, pi
import numpy as np
from executive_interiors import Parts, arc


def tube(p,m,r,*points,sides=6):
    """Join short cable/rail segments with shared rings at their bends."""
    tangent=np.diff(points,axis=0)
    tangent=tangent/np.linalg.norm(tangent,axis=1)[:,None]
    rows=[]
    for j,point in enumerate(points):
        d=tangent[max(j-1,0)]+tangent[min(j,len(tangent)-1)]
        d/=np.linalg.norm(d)
        if not j:
            u=np.eye(3)[np.argmin(abs(d))]
        u=u-d*(d@u)
        u/=np.linalg.norm(u)
        v=np.cross(d,u)
        rows.append([point+r*(cos(a)*u+sin(a)*v) for a in np.arange(sides)*(2*pi/sides)])
    # Cable loops can end behind their own first tangent. The ring
    # frames already follow the local tangent at each plug.
    faces=p.groups[m][1]
    first=len(faces)
    p.loft(m,rows)
    if np.dot(tangent[0],np.subtract(points[-1],points[0]))<0:
        faces[first:]=[(i,k,j) for i,j,k in faces[first:]]


def enclosure(p, w, h, front, rear, floor, wall, stair=False, ports=False):
    # Solid, overlapping returns around the full perimeter, including end caps.
    z = (front+rear)/2
    length = rear-front+.08
    p.box(floor, (0,-.025,z), (2*w+.1,.05,length))
    p.box(wall, (0,h+.025,z), (2*w+.1,.05,length))
    for s in (-1,1):
        if ports:
            # The 777-9 liner itself spans the window belt.
            for lo,hi in ((-.02,.3),(1.55,h+.02)):
                p.box(wall,(s*(w+.02),(lo+hi)/2,z),(.04,hi-lo,length))
        else:
            p.box(wall, (s*(w+.02),h/2,z), (.04,h+.04,length))
        if stair and s == 1:
            continue
        p.box(wall, (0,h/2,z+s*(length/2-.02)), (2*w+.04,h+.04,.04))


def stairs(o):
    p = Parts()
    enclosure(p,.63,1.96,21,24.18,'charcoal','shell',stair=True)
    p.box('silk',(0,1.98,24.18),(1.28,.08,.09))
    p.box('charcoal',(0,-.024,25.95),(1.09,.05,3.56))
    p.box('shell',(0,2.12,27.7),(1.09,4.26,.08))
    for s in (-1,1):
        p.box('shell',(s*.556,.98,24.18),(.16,1.98,.06))
        p.box('shell',(s*.50,2.12,25.94),(.048,4.26,3.56))
    p.box('shell',(0,4.245,25.94),(1.08,.07,3.56))
    p.box('shell',(0,3.1,24.19),(1.05,2.25,.06))
    # Curved canopy and twin inset luminous channels above the descent.
    def roof(z):
        return 1.978+2.19*sin(min(1,(z-24.2)/2.91)*pi/2)
    for i in range(17):
        z = 24.2+i*.17
        for x,w,drop,m in [(0,1,.0,'silk'),(0,.42,.049,'bone'),
                           (-.244,.062,.022,'lamp'),(.244,.062,.022,'lamp')]:
            p.loft(m,[[(x+a*w/2,roof(t)-drop+b,t) for a,b in
                      ((-1,0),(1,0),(1,.06),(-1,.06))] for t in (z,z+.17)])
    for i in range(12):
        y,z=(i+1)*.181,24.25+.222*i
        p.box('bone',(0,y/2-.01,z+.111),(.977,y,.224))
        p.box('charcoal',(0,y,z+.112),(.89,.021,.221))
        p.box('chrome',(0,y+.004,z+.014),(.956,.021,.032))
        p.box('lamp',(0,y+.015,z+.018),(.935,.003,.007))
    p.box('charcoal',(0,1.091,27.29),(.97,2.182,.76))
    for s in (-1,1):
        x=s*.397
        tube(p,'chrome',.022,(x,.06,24.32),(x,.70,24.32),(x,.87,24.35),
               (x,1.02,24.44),(x,2.91,26.76),(x,2.95,26.89),
               (x,2.95,27.09),(x,2.91,27.14),(x,2.17,27.14),sides=12)
        for i in range(4):
            y,z=1.115+i*.56,24.56+i*.687
            tube(p,'chrome',.013,(x,y,z),(x,y-.064,z),(s*.48,y-.064,z))
            p.pin('alloy',s*.475-.008,y-.064,z,.037,.016,0)
        p.pad('bone',(s*.439,2.68,27.39),(.046,.99,.435),.038,0)
        p.box('alloy',(s*.412,3.05,27.43),(.01,.05,.14))
    # Overhead lavatory pictogram on the inclined liner.
    z=25.655
    p.pad('ash',(0,roof(z)-.084,z),(.31,.145,.035),.015)
    for x in (-.078,.078):
        p.pin('amber',x,roof(z)-.05,z+.018,.011,.006)
        p.box('amber',(x,roof(z)-.085,z+.021),(.031,.043,.006))
        for dx in (-.008,.008):
            p.box('amber',(x+dx,roof(z)-.12,z+.021),(.009,.03,.006))
    p.box('amber',(0,roof(z)-.08,z+.021),(.007,.095,.006))
    o.save(p,'Annex stair')
    p=Parts()
    for s in (-1,1):
        for i in range(2 if s==1 else 3):
            z=21.595+i*.87
            p.box('edge',(s*.614,.962,z),(.04,1.923,.773))
            p.pad('silk',(s*.585,.964,z),(.036,1.887,.744),.024,0)
            for y in (.21,1.01,1.77):
                p.pin('chrome',s*.565,y,z-.359,.009,.105,1)
            p.box('chrome',(s*.56,.091,z),(.016,.08,.723))
            p.pin('alloy',s*.552-.017,.947,z+.275,.053,.034,0)
            p.pin('chrome',s*.543-.014,.947,z+.275,.041,.028,0)
            p.box('chrome',(s*.529,.947,z+.25),(.019,.019,.118))
            p.box('alloy',(s*.561,1.398,z+.245),(.016,.043,.102))
            p.box('red' if i==1 else 'green',(s*.549,1.398,z+.245),(.009,.019,.075))
            p.box('bone',(s*.562,1.495,z+.184),(.013,.094,.222))
            p.line('red',.005,(s*.551,1.46,z+.152),(s*.551,1.53,z+.212))
            p.line('red',.005,(s*.551,1.46,z+.212),(s*.551,1.53,z+.152))
        for z in (21.154,22.894,23.86):
            p.pad('bone',(s*.536,.959,z),(.194,1.918,.109),.037,1)
            p.box('ash',(s*.434,.603,z),(.024,.818,.073))
            p.pin('charcoal',s*.407,.184,z,.019,.84,1)
            p.pad('lamp',(s*.42,1.466,z),(.06,.855,.09),.029,1)
            p.pin('red',s*.391-.007,1.092,z,.012,.014,0)
        p.box('edge',(s*.315,1.953,22.59),(.009,.02,3.18))
        for z in (21.5,22.74,23.66):
            p.pin('edge',s*.41,1.927,z,.048,.034,1)
            for j in range(-2,3):
                p.box('alloy',(s*.41+j*.014,1.925,z),(.006,.008,.05))
    for i in range(7):
        p.box('edge',(0,1.956,21.19+i*.448),(1.26,.01,.005))
    p.pad('bone',(0,.96,21.069),(.893,1.92,.15),.065,1)
    for i in range(31):
        p.box('shell',(0,.14+i*.034,21.147),(.715,.024,.011))
    p.box('chrome',(0,1.448,21.154),(.757,.514,.027))
    p.box('silk',(0,1.448,21.17),(.708,.473,.009))
    p.line('charcoal',.018,(-.355,.92,21.15),(-.305,.92,21.215),
           (.305,.92,21.215),(.355,.92,21.15))
    o.save(p,'Annex lobby')
    o.view((0,3.674,27.37),(0,1.78,25.01),76)
    o.view((0,1.44,23.78),(0,1.075,21.39),71)
    return [('下艙樓梯','Lower stairs','下階への階段'),('盥洗室前廳','Lavatory lobby','化粧室前')]


def lower_galley(o):
    p=Parts()
    classic=o.id in ('dc1010','dc1040')
    long_haul=o.id=='dc1040'
    enclosure(p,1.24,1.97,21,25.56,'edge','silk')
    # National Airlines photograph: twin narrow glazed doors and central control post.
    for s in (-1,1):
        x=s*.405
        p.box('alloy',(x,.951,21.045),(.65,1.902,.084))
        p.pad('shell',(x,.95,21.098),(.61,1.864,.04),.018)
        p.pad('alloy',(x,1.395,21.123),(.236,.811,.024),.027)
        p.pad('ink',(x,1.395,21.138),(.202,.771,.012),.016)
        p.box('bay',(x-.079,1.395,21.145),(.013,.728,.003))
        p.box('chrome',(x,1.861,21.121),(.234,.061,.012))
        p.line('dark',.005,(x-.022,1.851,21.131),(x,1.879,21.131),
               (x+.022,1.851,21.131))
        for u in (-.21,.21):
            p.pin('alloy',x+u,1.858,21.117,.012,.005)
        p.box('chrome',(x,.067,21.126),(.61,.088,.018))
        p.box('alloy',(x,.009,21.193),(.64,.018,.144))
        for d in (-1,1):
            p.box('chrome',(x+.137*d,.019,21.193),(.021,.005,.137))
        p.box('alloy',(s*.715,.008,23.36),(.031,.018,4.43))
    p.box('chrome',(0,.96,21.09),(.175,1.92,.116))
    for y in (1.26,1.58):
        p.box('alloy',(0,y,21.154),(.134,.262,.019))
        for j,m in enumerate(('red','green','lamp')):
            p.pin(m,0,y-.078+j*.078,21.164,.021,.016)
    for i in range(9):
        z=21.369+i*.479
        p.box('edge',(0,1.957,z),(1.477,.028,.149))
        p.box('lamp',(0,1.943,z),(1.31,.016,.103))
    for s in (-1,1):
        p.box('dark',(s*.989,.892,23.35),(.515,1.784,4.445))
        p.pad('shell',(s*.984,1.839,23.35),(.691,.26,4.445),.058,2)
        p.box('chrome',(s*.722,1.05,23.35),(.122,.029,4.445))
        for i in range(10):
            z=21.37+i*.44
            for y,h,m in ((.533,.984,'silk'),(1.379,.591,'alloy' if s<0 else 'silk')):
                if classic and y>1 and s>0 and 1<=i<5:
                    # Alternative service inserts in the same half-width galley bays.
                    p.pad('alloy',(.717,y,z),(.045,h,.425),.026,0)
                    if long_haul:
                        p.pad('dark',(.688,y,z),(.02,.52,.393),.026,0)
                        p.pad('ink',(.675,y-.018,z),(.009,.327,.284),.029,0)
                        for d in (-1,1):
                            p.pin('chrome',.632,y+.182,z+.136*d,.014,.05,0)
                        p.line('chrome',.015,(.634,y+.182,z-.136),(.634,y+.182,z+.136))
                        for j in range(6):
                            p.box('alloy',(.677,y-.226,z+(j-2.5)*.051),(.006,.023,.028))
                    else:
                        for j in range(4):
                            yc=y-.21+j*.14
                            p.pad('shell',(.686,yc,z),(.023,.133,.409),.013,0)
                            p.pad('dark',(.672,yc+.016,z),(.009,.059,.15),.018,0)
                            p.box('chrome',(.663,yc+.031,z),(.012,.016,.112))
                    continue
                p.box(m,(s*.72,y,z),(.044,h,.426))
                u=z+(-1)**i*.15
                v=y+(.316 if y<1 else 0)
                p.box('dark',(s*.692,v,u),(.021,.112,.052))
                p.box('chrome',(s*.675,v,u),(.021,.018,.043))
            if s<0:
                p.box('alloy',(-.633,1.84,z),(.018,.167,.398))
                for j in range(2):
                    u=z-.099+j*.198
                    p.pin('dark',-.633,1.84,u,.037,.04,0)
                    p.box('chrome',(-.59,1.85,u),(.018,.052,.012))
                    p.pin('amber',-.628,1.901,u,.01,.016,0)
            elif i%2:
                for j in range(5):
                    p.box('edge',(.637,1.842,z+j*.02),(.01,.056,.007))
    # Freestanding service trolley with a recessed worktop, castors and push bars.
    x,z=(.31,23.387) if long_haul else (.329,22.684)
    p.pad('alloy',(x,.511,z),(.334,.877,.784),.021,1)
    for s in (-1,1):
        p.box('shell',(x,.513,z+s*.394),(.302,.811,.022))
        p.box('dark',(x+.105,.649,z+s*.411),(.053,.067,.018))
        p.box('chrome',(x+.113,.649,z+s*.423),(.018,.053,.01))
        p.box('chrome',(x+s*.162,.968,z),(.017,.064,.776))
        p.line('chrome',.012,(x-.137,.933,z+s*.393),(x-.137,.977,z+s*.433),
               (x+.137,.977,z+s*.433),(x+.137,.933,z+s*.393))
        for d in (-1,1):
            if classic:
                p.box('alloy',(x+s*.118,.081,z+d*.312),(.068,.028,.105))
                for t in (-1,1):
                    p.box('chrome',(x+s*.118+t*.023,.059,z+d*.312),(.007,.043,.037))
            p.pin('rubber',x+s*.118-.019,.044,z+d*.312,.043,.038,0)
            p.pin('chrome',x+s*.118-.025,.044,z+d*.312,.017,.05,0)
    p.box('dark',(x,.954,z),(.294,.012,.716))
    o.save(p,'Annex lower galley')
    o.view((-.18,1.46,25.19),(.02,1.018,22.01),65)
    o.view((-.468,1.21,22.712),(.012,1.006,21.209),66)
    return [('下艙廚房','Lower galley','下層ギャレー'),('雙升降機','Twin lifts','昇降機２基')]


def tail_galley(o):
    p=Parts()
    enclosure(p,1.66,2.18,22.25,26.35,'suede','shell')
    # Looking aft: the open cubbies are on the viewer's left (+X).
    p.box('dark',(1.604,.51,24.24),(.1,1.02,2.84))
    p.box('dark',(0,.51,26.275),(3.315,1.02,.146))
    p.box('alloy',(1.252,1.029,24.24),(.814,.039,2.87))
    p.box('alloy',(-.4,1.029,25.945),(2.52,.039,.812))
    p.box('honey',(1.616,1.62,24.19),(.092,1.137,2.916))
    for j in range(3):
        y=1.071+j*.537
        p.box('camel',(1.271,y,24.183),(.706,.027,2.769))
        p.box('chrome',(.912,y,24.183),(.017,.024,2.769))
        for i in range(7):
            z=22.812+i*.458
            if j<2:
                p.loft('bone',[[(x,y+dy,u) for x,u in
                       ((left,z-.008),(1.58,z-.008),(1.58,z+.008),(left,z+.008))]
                       for dy,left in ((0,.902),(.269,.966),(.537,.902))])
                p.box('silk',(1.56,y+.342,z+.182),(.023,.064,.113))
                p.box('ebony',(1.546,y+.342,z+.182),(.006,.017,.078))
                p.box('alloy',(1.252,y+.072,z+.019),(.591,.047,.009))
            p.pin('chrome',.822,y-.052,z,.019,.068,0)
            p.box('red',(.825,y-.052,z+.072),(.019,.022,.142))
    # Cart fronts are rigid; a few are staged pulled out, as in PH-KCI.
    def cart(x,z,theta,yellow):
        c=Parts()
        c.pad('alloy',(0,.512,.315),(.343,.907,.649),.022,1)
        c.pad('amber' if yellow else 'blue',(0,.512,-.017),(.312,.875,.021),.016)
        c.box('chrome',(0,.929,-.031),(.189,.034,.012))
        c.box('dark',(0,.811,-.035),(.109,.038,.022))
        c.box('chrome',(0,.829,-.05),(.127,.013,.029))
        if yellow:
            c.pin('cream',0,.509,-.034,.04,.009)
            for y in (.198,.527,.861):
                c.box('chrome',(-.116,y,-.039),(.081,.047,.023))
        else:
            c.line('chrome',.011,(-.126,.692,-.02),(-.126,.692,-.068),
                   (.126,.692,-.068),(.126,.692,-.02))
        for s in (-1,1):
            for u in (.054,.564):
                c.pin('rubber',s*.121-.02,.035,u,.034,.04,0)
        for m,(v,f) in c.groups.items():
            vs,fs=p.groups[m]
            n=len(vs)
            vs.extend((x+a*cos(theta)+b*sin(theta),y,z-a*sin(theta)+b*cos(theta))
                      for a,y,b in v)
            fs.extend((a+n,b+n,d+n) for a,b,d in f)
    for i in range(6):
        z=23.046+i*.451
        cart(.543 if i in (1,4) else .899,z,pi/2,i%2==1)
    for i in range(6):
        x=-1.435+i*.414
        cart(x,25.048 if i==3 else 25.549,.12 if i==3 else 0,i==3)
        p.pin('chrome',x,1.01,25.491,.021,.066)
        p.box('red',(x+.076,1.01,25.493),(.151,.023,.026))
    p.box('alloy',(-.337,1.651,25.991),(2.62,1.109,.743))
    for i in range(4):
        x=-1.42+i*.412
        p.pad('silk',(x,1.349,25.584),(.398,.553,.084),.013)
        p.box('edge',(x,1.321,25.537),(.397,.007,.008))
        p.box('alloy',(x-.103,1.335,25.532),(.084,.059,.019))
        p.line('chrome',.008,(x-.06,1.557,25.531),(x-.06,1.43,25.531),
               (x+.06,1.43,25.531),(x+.06,1.557,25.531))
        p.box('red',(x-.11,1.628,25.53),(.081,.023,.024))
    for x in (-1.215,-.397):
        p.pad('chrome',(x,1.894,25.59),(.81,.501,.091),.033)
        p.pad('blue',(x,1.894,25.542),(.776,.467,.023),.023)
        for s in (-1,1):
            p.box('chrome',(x+s*.334,1.886,25.513),(.056,.06,.034))
    # Three brewers, separate baskets, valves, drip grate and cup cradles.
    p.box('chrome',(.532,1.984,25.59),(.722,.294,.072))
    for j in range(3):
        for i in range(9):
            p.pin('dark',.258+i*.069,1.914+j*.072,25.545,.011,.012)
    for j in range(3):
        x=.307+j*.225
        p.box('ebony',(x,1.604,25.604),(.208,.452,.049))
        p.box('chrome',(x,1.492,25.562),(.184,.216,.042))
        p.pin('chrome',x,1.651,25.486,.086,.138,1)
        p.pin('charcoal',x,1.63,25.486,.093,.025,1)
        p.line('dark',.014,(x,1.749,25.424),(x,1.749,25.274))
        p.pin('alloy',x,1.488,25.427,.033,.124)
        p.pin('dark',x,1.419,25.414,.019,.074,1)
        tube(p,'dark',.009,(x,1.49,25.429),(x,1.553,25.394),(x+.029,1.58,25.404))
        p.box('red',(x-.074,1.442,25.531),(.021,.035,.021))
        p.box('chrome',(x,1.37,25.449),(.224,.032,.365))
        for i in range(9):
            p.box('dark',(x-.08+i*.02,1.387,25.416),(.009,.005,.189))
    p.box('lamp',(.525,1.35,25.318),(.578,.011,.035))
    for x in (.407,.669):
        p.box('silk',(x,1.077,25.449),(.24,.049,.296))
        for s in (-1,1):
            p.box('silk',(x+s*.098,1.207,25.459),(.019,.233,.183))
    for j in range(4):
        for i in range(3):
            p.pin(('lamp','amber','red','alloy')[j],.048+i*.037,1.469+j*.071,
                  25.582,.014,.053)
    for x in (-1.24,-.422,.396,1.214):
        for z in (23.32,25.129):
            p.box('alloy',(x,2.158,z),(.164,.05,1.679))
            p.box('lamp',(x,2.126,z),(.119,.02,1.639))
    for i in range(11):
        p.pin('ash' if i%2 else 'blue',-1.578+i*.036,.034,22.728+.027*(i%2),.029,2.147,1)
    o.save(p,'Annex tail galley')
    o.view((-.994,1.474,22.825),(.397,1.213,25.162),61)
    o.view((-.18,1.539,24.473),(.433,1.58,25.34),55)
    return [('機尾廚房','Aft galley','後部ギャレー'),('咖啡站','Coffee station','コーヒー台')]


def test_lab(o):
    p=Parts()
    enclosure(p,2.91,2.64,21,26.86,'bay','shell',ports=True)
    # Independent liners with exposed foil, frames and overhead wire runs.
    for s in (-1,1):
        p.box('dark',(s*2.85,.151,23.93),(.145,.3,5.86))
        for i in range(3):
            p.line(('orange','charcoal','alloy')[i],.018,
                   (s*2.763,.1+i*.053,21.),(s*2.763,.1+i*.053,26.86))
        for i in range(9):
            z=21.33+i*.65
            # The exposed liner, fixing flange, seal and exterior return
            # form one hollow reveal. Only the outside of the frame is solid.
            def loop(x,w,h,r,y=1.084):
                return [(s*x,y+v,z+u) for u,v in arc(w,h,r,6)]
            last=loop(2.805,.65,1.25,.004,.925)
            for mat,ring in (('silk',loop(2.803,.409,.572,.161)),
                             ('chrome',loop(2.784,.38,.539,.154)),
                             ('alloy',loop(2.769,.318,.474,.143)),
                             ('ink',loop(2.787,.291,.448,.134)),
                             ('grey',loop(2.951,.285,.443,.13))):
                v,f=p.groups[mat]
                n,b=len(ring),len(v)
                v.extend(last+ring)
                for j in range(n):
                    u,w=b+j,b+(j+1)%n
                    for face in ((u,w,w+n),(u,w+n,u+n)):
                        f.append(face if s>0 else face[::-1])
                last=ring
            for j in range(3):
                y=1.55+.272*j
                x=2.89-.13*j-.034*j*j
                p.loft('grey' if j%2==0 else 'fog',
                       [[(s*(u+t),v,b) for u,v in
                         ((x,y),(x-.164-.068*j,y+.28),(2.99,y+.28),(2.99,y))]
                        for b,t in ((z-.323,0),(z,-.044),(z+.323,0))])
            p.line('chrome',.027,(s*2.774,1.531,z-.314),(s*2.583,1.99,z-.314),
                   (s*2.228,2.36,z-.314),(s*1.82,2.55,z-.314))
            for j in (-1,1):
                p.pin('chrome',s*2.752-.013,1.687,z+j*.189,.022,.029,0)
            p.box('bone',(s*2.027,2.366,z),(.694,.08,.645))
            p.box('lamp',(s*2.004,2.318,z),(.189,.021,.269))
            p.box('olive',(s*1.553,2.49,z),(.041,.259,.036))
        for j in range(6):
            x=1.412+.041*j
            p.line(('olive','dark','zinc')[j%3],.019,(s*x,2.47+.036*(j%2),21.),
                   (s*x,2.47+.036*(j%2),26.86))
        for x in (.97,1.849,2.429):
            p.box('chrome',(s*x,.008,23.93),(.042,.017,5.858))
        for i in range(6):
            z=21.49+i*.976
            p.box('silk',(s*.687,2.54,z),(1.37,.118,.969))
            p.box('cream',(s*.641,2.472,z),(.413,.023,.173))
    o.save(p,'Annex test liner')
    p=Parts()

    def console(x,z,single=False):
        p.box('alloy',(x,.043,z),(.632,.06,.846))
        for a in (-1,1):
            for b in (-1,1):
                p.box('chrome',(x+a*.281,.75,z+b*.338),(.036,1.436,.04))
                p.box('alloy',(x+a*.26,.75,z+b*.338),(.009,1.436,.023))
            p.box('chrome',(x+a*.281,1.45,z),(.038,.05,.709))
            p.line('alloy',.016,(x+a*.281,.098,z+.274),(x+a*.281,1.095,z-.326))
        for y in (.143,.501,.794,1.45):
            p.box('chrome',(x,y,z),(.571,.025,.694))
        # Rear patch panels, cable loops, connector shells and lacing comb.
        for j in range(3):
            y=.253+j*.318
            p.box('dark',(x,y,z-.142),(.511,.158,.374))
            p.box('alloy',(x,y,z-.339),(.501,.119,.023))
            if x>.4 and j==1:
                # Vented chassis with staggered data sockets in the outboard bay.
                for i in range(9):
                    p.box('ink',(x-.218+i*.019,y,z-.352),(.009,.084,.006))
                for i in range(4):
                    u=x-.008+i*.064
                    p.box('charcoal',(u,y,z-.36),(.054,.043,.029))
                    p.box('green',(u+.013,y+.036,z-.354),(.008,.007,.009))
                    tube(p,'blue',.009,(u,y,z-.367),(u,y-.04,z-.485),
                         (x+.199,y-.149,z-.438+i*.016),(x+.238,.103,z-.204+i*.017))
                continue
            for i in range(6):
                u=x-.193+.077*i
                p.pin('chrome',u,y,z-.386,.022,.042)
                p.pin('ink',u,y,z-.411,.014,.029)
                c=('orange','dark','blue','amber','dark','red')[(i+j)%6]
                end=x+(.232 if i>2 else -.232)
                sag=.103+.014*((j+2*i)%5)
                tube(p,c,.006,(u,y,z-.41),(u,y-.061,z-.457),
                     (u*.64+end*.36,y-sag,z-.45),(end,y-sag,z-.374),
                     (end,.097,z-.287+i*.012),sides=5)
        # Horizontal bottle, bands, reducer and flexible lead.
        p.pin('olive',x-.203,1.258,z-.137,.066,.362,0)
        p.box('alloy',(x,1.162,z-.258),(.542,.044,.041))
        p.box('alloy',(x,1.391,z-.348),(.53,.098,.019))
        for i in range(12):
            p.box('red',(x-.222+i*.04,1.391,z-.366),(.019,.038,.024))
        for dx in (-.157,.094):
            p.pin('zinc',x+dx,1.258,z-.137,.071,.027,0)
            p.box('orange',(x+dx,1.224,z-.217),(.037,.164,.052))
        p.pin('brass',x+.151,1.258,z-.137,.031,.071,0)
        p.line('dark',.009,(x+.213,1.258,z-.137),(x+.239,1.22,z-.126),
               (x+.246,1.035,z-.11),(x+.2,.902,z-.143))
        if single:
            p.pad('amber',(x,.616,z-.042),(.428,.191,.451),.029,1)
            p.box('charcoal',(x,.619,z+.187),(.162,.038,.017))
        p.box('alloy',(x,.794,z+.478),(.537,.027,.359))
        p.pad('bezel',(x,.817,z+.49),(.437,.022,.168),.01,1)
        for j in range(5):
            for i in range(13):
                w=.026 if j or i!=6 else .079
                if j==0 and i in (5,7):
                    continue
                p.box('ash',(x+(i-6)*.031,.834,z+.554-.029*j),(w,.012,.023))
        if x<0:
            # Analogue rack on the aisle: dials, rows of toggles and a switch matrix.
            p.box('bone',(x,1.126,z+.31),(.537,.592,.105))
            for dx in (-.128,.128):
                u=x+dx
                p.pin('charcoal',u,1.332,z+.361,.071,.019)
                p.pin('alloy',u,1.332,z+.376,.057,.008)
                for i in range(9):
                    a=i*pi/8
                    p.box('silk',(u+.047*cos(a),1.332+.047*sin(a),z+.386),(.006,.009,.005))
                p.line('orange',.004,(u,1.32,z+.39),(u+dx*.216,1.369,z+.39))
                p.box('dark',(u,1.216,z+.373),(.225,.045,.026))
                for i in range(7):
                    p.box('amber' if i==4 else 'grey',(u-.087+i*.029,1.216,z+.394),
                          (.019,.023,.02))
            for i in range(6):
                for j in range(3):
                    u,y=x-.218+i*.051,1.135-j*.068
                    p.pin('alloy',u,y,z+.36,.018,.019)
                    p.line('chrome',.006,(u,y,z+.376),(u,y+.023,z+.406))
            p.box('ash',(x+.165,1.015,z+.368),(.151,.269,.024))
            for i in range(3):
                for j in range(5):
                    p.box('red' if j==0 else 'silk',(x+.119+i*.046,.918+j*.046,z+.389),
                          (.032,.032,.026))
            return
        for j in range(1 if single else 2):
            y=1.243 if single else .987+j*.315
            p.pad('bezel',(x,y,z+.375),(.547,.309,.047),.011)
            p.box('bay',(x,y,z+.401),(.512,.27,.008))
            p.box('blue',(x,y+.12,z+.408),(.511,.018,.004))
            p.pin('green',x+.246,y-.143,z+.399,.004,.004)
            for i in range(6):
                p.box('ash',(x-.169+i*.07,y-.008,z+.406),(.002,.21,.002))
                p.box('ash',(x,y-.106+i*.042,z+.406),(.47,.002,.002))
            for i,c in enumerate(('cyan','amber','green')):
                tube(p,c,.0025,*[(x-.22+t*.022,y+.055*(1-i)+.019*sin(t*.76+i+x)
                       +.009*sin(t*2.1+i+j),z+.412) for t in range(21)],sides=4)

    def chair(x,z):
        for s in (-1,1):
            u=x+s*.193
            p.box('alloy',(u,.069,z),(.058,.089,.522))
            for d in (-1,1):
                p.line('chrome',.021,(u,.087,z+d*.21),(u,.396,z-d*.183))
            p.pin('dark',u-.033,.24,z,.036,.066,0)
            p.pad('alloy',(x+s*.254,.745,z+.139),(.046,.469,.127),.053,0)
            p.pad('suede',(x+s*.26,.716,z-.014),(.07,.079,.421),.032,0)
        p.pad('suede',(x,.443,z),(.47,.128,.482),.064,1,.027)
        p.pad('alloy',(x,.846,z+.208),(.49,.762,.113),.059)
        p.pad('suede',(x,.836,z+.151),(.462,.697,.138),.071,2,.033)
        p.pad('edge',(x,1.297,z+.168),(.46,.244,.217),.066,2,.037)
        for s in (-1,1):
            p.pad('suede',(x+s*.199,1.299,z+.081),(.092,.239,.189),.038,0,.019)
            p.box('red',(x+s*.148,.859,z+.272),(.027,.679,.013))
            p.box('red',(x+s*.148,1.19,z+.222),(.027,.011,.107))
            p.line('charcoal',.015,(x+s*.213,.5,z+.112),(x+s*.042,.519,z-.031))
        p.box('chrome',(x,.524,z-.036),(.092,.021,.052))
        p.pad('silk',(x,.762,z+.323),(.365,.359,.094),.035)
        p.box('red',(x,.732,z+.373),(.397,.034,.015))

    for x in (-.624,0,.624):
        console(x,23.66)
    for x in (-.624,.624):
        chair(x,24.786)
    console(2.126,23.393,True)
    chair(2.126,24.539)
    # Low service trunk across the rear of the centre island.
    for i,m in enumerate(('dark','orange','alloy')):
        tube(p,m,.014,(-.939,.044+i*.026,23.245),(.92,.044+i*.026,23.245),
             (1.015,.044+i*.026,23.31),(1.015,.044+i*.026,25.326))
    for x in (-.835,-.312,.312,.835):
        p.box('chrome',(x,.069,23.244),(.032,.126,.049))
    for x in (-1.951,1.54):
        for i in range(16):
            z=23.277+i*.116
            p.loft('amber' if i%2 else 'ink',
                   [[(x+u,y,z+u+v) for u,v in ((0,0),(.186,0),(.186,.116),(0,.116))]
                    for y in (.003,.017)])
    o.save(p,'Annex test racks')
    o.view((-1.649,1.751,25.463),(-.074,1.095,24.102),58)
    o.view((1.368,1.248,21.878),(.053,.766,23.188),61)
    return [('試飛工作站','Test stations','試験計測席'),('儀器機架','Equipment racks','計測ラック')]


def build(o,k):
    return {'a346':stairs,'dc1010':lower_galley,'dc1040':lower_galley,'dc10':lower_galley,'md11':tail_galley,'b779':test_lab}[k](o)
