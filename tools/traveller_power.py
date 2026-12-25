"""MT-Propeller installations for the two piston P2012 configurations.
Location of the access hinges, mounts and pipework reconstructed for display.
"""
from traveller_frame import *
import traveller_frame as g
E='engine'
def center(j,s):return P(s,j*EY,EZ)
def radial(a):return Y*cos(a)+Z*sin(a)
def turned(name,j,profile,col,k=None):
    strip(name,[[center(j,s)+radial(a)*r for a in span(0,tau,68)[:-1]]
          for s,r in profile],col,E,k,True,True)
def bolt(name,p,v,r,h,col,k=None,n=16):
    boss(name,p,v,r,h,col,k,E,n)
def propeller(j,t):
    p=center(j,PROP)
    key='mt_'+t
    spin(key,p,X,675 if g.STOL else 801,E)
    nose=.369 if g.STOL else .382
    tip=1.13 if g.STOL else .975
    count=3 if g.STOL else 4
    hue='pearl' if g.STOL else 'ocean'
    turned('Spinner',j,[(PROP-nose+q*(nose+.084),.177*math.sin(q**.87*1.58)+.002)
        for q in span(0,1,38)],hue,key)
    bolt('Backplate',center(j,PROP+.089),X,.181,.011,'metal',key,49)
    for i in range(14):
        u=radial(tau*(i+.25)/14)
        bolt('Spinner stud',p-.076*X+u*.178,u,.005,.005,'dural',key,8)
    for i in range(count):
        u=radial((pi*.5 if g.STOL else pi*.25)+i*tau/count)
        w=X.cross(u)
        k='pitch_'+t+str(i)
        joint(k,p,u,rad(69),'pitch',E,parent=key)
        bolt('Pitch socket',p+u*.178,u,.049,.024,'metal',key,28)
        bolt('Pitch cuff',p+u*.203,u,.041,.024,'prop',k,28)
        table=[(.212,.041,.029,40,0),(.32,.064,.017,32,.004),(.45,.079,.014,27,.003),
               (.61,.085,.012,20,.001),(.782,.078,.011,15,0),(.891,.063,.009,12.4,-.003),
               (.969,.038,.005,11.2,-.013),(.99,.022,.004,10,-.014),(1,.003,.002,10,-.016)]
        def at(f,a,e=0):
            width,h,b,sweep=c.profile(table,f)
            v=w*cos(rad(b))+X*sin(rad(b))
            n=X*cos(rad(b))-w*sin(rad(b))
            return p+u*(.211+(f-.212)/.788*(tip-.211))+v*(width*cos(a)+sweep)+n*((h*(1-.36*cos(a))+e)*sin(a))
        for a,b,col in [(.212,.928,'prop'),(.928,.959,'ash'),(.959,1,'prop' if g.STOL else 'ice')]:
            strip('MT blade',[[at(f,x) for x in span(0,tau,32)[:-1]] for f in span(a,b,36 if a<.5 else 13)],col,E,k,True,True)
        rail('Erosion strip',[at(f,0) for f in span(.274,.966,38)],.0021,'dural',E,k)
        for q in [-1,1]:
            points=[at(f,q*rad(a),.003) for f,a in [(.293,71),(.293,109),(.336,90)]]
            mesh('MT emblem',points,[(0,1,2)],'italia',E,k)
            rail('Emblem edge',points+[points[0]],.0018,'pearl',E,k)
def engine(j,t):
    first=len(d.OBJECTS)
    def core(u):return center(j,PROP+u)-Z*(.097 if g.STOL else .047)
    turned('Drive',j,[(PROP+.16,.078),(PROP+.19,.093),(PROP+.223,.111)],'metal')
    if g.STOL:
        bolt('Reduction gear',center(j,PROP+.245),X,.139,.153,'dural',n=40)
        bolt('Reduction flange',center(j,PROP+.278),X,.147,.019,'metal',n=48)
    pad('Crankcase',core(.629),X,Y,Z,.369,.119,.139,'metal',E)
    bolt('Sump',core(.642)-Z*.102,X,.141,.596,'ash',n=36)
    for l in (-1,1):
        for i in range(3):
            s=.446+.191*i+l*.021
            p=core(s)
            bolt('Cylinder',p+Y*.211*l,Y,.085,.206,'graphite',n=29)
            for u in span(.136,.308,12):
                bolt('Cooling fin',p+Y*u*l,Y,.091,.006,'metal' if g.STOL else 'dural',n=24)
            pad('Rocker housing',p+Y*.319*l,X,Y,Z,.081,.026,.068,'dural' if g.STOL else 'teal',E)
            for a in [-1,1]:
                for r in [-1,1]:
                    bolt('Rocker bolt',p+Y*.347*l+a*.056*X+Z*.05*r,Y,.007,.012,'metal',n=6)
                pin('Pushrod',p+X*.036*a+Z*.129+Y*.085*l,p+X*.047*a+Z*.078+Y*.315*l,.009,'chrome',part=E)
            rail('Ignition lead',[p+Y*y*l+Z*z for y,z in [(.095,.169),(.196,.163),(.313,.117),(.332,.053)]],.006,'prop',E)
            rail('Exhaust header',[p+Y*y*l+Z*z for y,z in [(.289,-.049),(.283,-.144),(.243,-.187)]],.024,'bronze',E)
        bolt('Exhaust manifold',core(.667)+Y*.243*l-Z*.186,X,.032,.607,'bronze')
        bolt('Turbocharger',core(.923)+Y*.209*l-Z*.133,Y,.089,.126,'metal',n=30)
        bolt('Compressor',core(.923)+Y*.284*l-Z*.133,Y,.071,.045,'dural',n=28)
        pin('Engine mount',core(1.056)+l*.233*Y+Z*.146,core(.898)+l*.096*Y-Z*.158,.017,'steel',part=E)
        bolt('Accessory',core(.967)+Y*l*.177+Z*.071,X,.061,.168,'ash',n=23)
        bolt('Inlet duct',core(.619)+Y*.107*l+Z*.148,X,.04,.666,'metal')
    for ob in d.OBJECTS[first:]:ob.name='Powerplant '+ob.name
def install():
    global EY,EZ,PROP
    EY,EZ,PROP=(2.233,2.352,3.211) if g.STOL else (2.256,2.143,3.336)
    for j,t in SIDES:
        engine(j,t)
        cowling(j,t)
        propeller(j,t)

def cowling(j,t):
    stol=g.STOL
    primary='pearl' if stol else 'ocean'
    table=[(.143,.327,.302,-.044),(.208,.398,.352,-.052),(.336,.443,.386,-.058),
        (.613,.471,.402,-.059),(.954,.477,.408,-.049),(1.132,.471,.392,-.005),
        (1.582,.449,.339,.028 if stol else .104),(2.173,.411,.267,.041 if stol else .157),
        (2.664,.378,.182,.045 if stol else .203),(3.139,.318,.091,.038 if stol else .203),
        (3.258,.246,.064,.039 if stol else .204),(3.318,.082,.028,.041 if stol else .213)]
    def pt(r,a,e=0):
        w,h,dz=c.profile(table,r)
        return P(PROP+r,j*EY+(w+e)*signed(cos(rad(a)),.824),EZ+dz+(h+e)*signed(sin(rad(a)),.858))
    def shell(a,b,lo,hi,col,k=None):
        def row(x):
            return [pt(s,x,r) for r in (0,-.008) for s in span(a,b,33)[::1 if not r else -1]]
        strip('Access' if k else 'Nacelle',[row(x) for x in span(lo,hi,int((hi-lo)*.38)+3)],col,E,k,True,True)
    aft=.988 if stol else .909
    for a,b in [(.143,.299),(aft,3.318)]:
        shell(a,b,0,180,primary)
        shell(a,b,180,360,'pearl' if a>.6 else primary)
    shell(.299,aft,65,115,primary)
    shell(.299,aft,237,303,primary)
    for l in [-1,1]:
        flip=lambda a:a if l==1 else 180-a
        k='access_'+('out_' if j==l else 'in_')+t
        p=center(j,PROP+.31)+Y*l*.224+Z*.323
        u=Vector((1,0,-.066)).normalized()
        joint(k,p,u,rad(l*83),'engine_access',E)
        shell(.306,aft-.008,*sorted((flip(-55.4),flip(63.4))),primary,k)
        for s in (.382,.591,aft-.083):
            for a in (52,13,-21,-47):
                bolt('Lock',pt(s,flip(a)),radial(rad(flip(a))),.007,.011,'dural',k,10)
            pivot=p+u*(.31-s)
            bolt('Cowl pivot',pivot,u,.012,.073,'metal',k)
            pin('Cowl lug',pivot,pt(s,flip(58)),.009,'metal',k,E)
            pin('Cowl bracket',pivot+X*.028,pt(s-.028,flip(77)),.008,'dural',part=E)
        # Each half of the nose bowl surrounds a recessed cooling mouth.
        def hole(angle,x,f):
            a=rad(angle)
            return P(PROP+x,j*EY+l*(.264+f*.086*signed(cos(a),.691)),
                    EZ+(.009 if stol else .029)+.092*f*signed(sin(a),.75)*(1-.237*cos(a)))
        def surround(f):
            row=[]
            for a in span(-180,180,84)[:-1]:
                b=abs(a)
                if b<121:m=pt(.143,flip(.7438*a))
                else:
                    z=pt(.143,flip(90 if a>=0 else -90))
                    m=z.lerp(center(j,PROP+.143),(b-121)/59)
                row.append(m.lerp(hole(a,.134,1.125),f)+X*.009*sin(f*pi))
            return row
        strip('Cooling cheek',[surround(f) for f in span(0,1,8)],primary,E,None,True)
        def rim(x,f):return [hole(a,x,f) for a in span(-180,180,84)[:-1]]
        strip('Inlet lip',[rim(x,f) for x,f in [(.134,1.125),(.126,1.066),(.124,1.02),(.126,.999),(.142,.981)]],primary,E,None,True)
        strip('Inlet throat',[rim(.142,.981),rim(.249,.854),rim(.25,.001)],'prop',E,None,True)
        for n in range(10):
            a=hole(0,.213,0)+l*Y*(n-4.5)*.013
            pin('Cooler vane',a-Z*.044,a+Z*.044,.003,'metal',part=E,n=6)
        def swipe(u,v,mat,a,b,offset,key):
            strip('Engine stripe',[[pt(s,flip(mix(u(s),v(s),w)),offset) for w in span(0,1,6)]
                for s in span(a,b,27)],mat,E,key)
        if stol:
            for sign in [1,-1]:
                swipe(lambda s:sign*(15+17*(s-.436)),lambda s:sign*(15+39*(s-.436)),'claret',.436,aft-.008,.004,k)
            swipe(lambda s:19*(s-.643)**.58,lambda s:-24*(s-.643)**.58,'champagne',.643,aft-.008,.006,k)
        else:
            swipe(lambda s:-22+10*(s-.573),lambda s:-22-46*(s-.573),'pearl',.573,aft-.008,.005,k)
            if j==l:
                stencil('TRAVELLER',lambda a,b:pt(.648+l*(a-.5)*.457,flip(b*10+1),.008),'pearl',E,k)
    turned('Collar',j,[(PROP+.101,.168),(PROP+.155,.189)],primary)
    if not stol:
        def scoop(s,f):
            return [P(PROP+s,j*EY+.168*f*signed(cos(a),.416),EZ-.321+.073*f*signed(sin(a),.415)) for a in span(0,tau,47)[:-1]]
        strip('Chin intake',[scoop(x,f) for x,f in [(.241,1.293),(.137,1.157),(.116,1.029),(.116,.967),(.128,.939)]],primary,E,None,True)
        strip('Chin duct',[scoop(.128,.939),scoop(.139,.892),scoop(.139,.001)],'prop',E,None,True)
        for i in range(10):
            off=(i-4.5)*.011
            p=center(j,PROP+.135)+Z*(off-.321)
            pin('Radiator',p-Y*.126,p+Y*.126,.0027,'steel',part=E,n=9)
    else:
        for n in range(9):
            rail('Louvre',[pt(.714+.039*n,a,.005) for a in span(77,101,12)],.004,'metal',E)
    sign=1 if stol else -1
    def stack(s,h,a,r=.046):
        return [center(j,PROP+s)+Y*r*sin(x)+Z*sign*(h+r*cos(x)*sin(a))+X*r*cos(x)*cos(a) for x in span(0,tau,34)[:-1]]
    dims=[(1.139,.318 if stol else .381,0),(1.15,.429 if stol else .491,.341),(1.191,.477 if stol else .54,.968),(1.243,.494 if stol else .551,1.456),(1.353,.502 if stol else .563,1.512)]
    strip('Exhaust stack',[stack(*v) for v in dims]+[stack(*v,.041) for v in dims[-1:-4:-1]],'metal',E,None,True)
    strip('Soot',[stack(*v,.041) for v in dims[1:3]],'prop',E,None,True,True)
