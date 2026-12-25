"""Model 408. PT6A-65SC, 4HFR34C779/110FDA-0. A00016WI pp. 2–3."""
from courier_frame import *
E='engine'
EY,EZ=3.088,2.91
PROP=3.908
def center(j,s):return P(s,j*EY,EZ)
def radial(a):return Y*cos(a)+Z*sin(a)
def turned(name,j,profile,col,k=None):
    strip(name,[[center(j,s)+radial(a)*r for a in span(0,tau,70)[:-1]]
          for s,r in profile],col,E,k,True,name!='Gear lip')
def bolt(name,p,v,r,h,col,k=None,n=16):
    boss(name,p,v,r,h,col,k,E,n)
def propeller(j,t):
    p=center(j,PROP)
    key='mc4_'+t
    spin(key,p,X,-761,E)
    turned('Spinner',j,[(3.435,.011),(3.468,.061),(3.536,.121),(3.664,.198),
         (3.771,.237),(3.911,.264),(4.004,.267),(4.057,.269)],'prop',key)
    bolt('Spinner backplate',center(j,4.062),X,.268,.009,'metal',key,54)
    for i in range(4):
        u=radial(pi*.25+j*.035+i*tau/4)
        w=u.cross(X)
        k='pitch_'+t+str(i)
        beta='beta_'+t+str(i)
        # A00016WI reverse -9, feather 88 degrees. Neutral +15 is illustrative.
        joint(beta,p,u,rad(24),'reverse',E,parent=key)
        joint(k,p,u,rad(-73),'pitch',E,parent=beta)
        bolt('Pitch socket',p+u*.269,u,.062,.039,'metal',key,26)
        bolt('Pitch cuff',p+u*.308,u,.049,.037,'dural',beta,28)
        table=[(.319,.05,.036,43,0),(.446,.071,.028,35.1,.004),(.621,.089,.019,24,.004),
               (.818,.096,.016,17.84,.003),(.947,.096,.013,15,.002),(1.148,.089,.012,12.6,-.004),
               (1.345,.079,.008,10.6,-.007),(1.377,.074,.006,10.4,-.011),
               (1.389,.058,.005,10.2,-.008),(1.397,.004,.003,10.1,0)]
        def section_at(r):
            width,h,a,sweep=c.profile(table,r)
            a=rad(a)
            v=w*cos(a)+X*sin(a)
            n=X*cos(a)-w*sin(a)
            return [p+u*r+v*(width*cos(x)+sweep)+n*h*(1-.36*cos(x))*sin(x) for x in span(0,tau,32)[:-1]]
        for a,b,col in [(.319,1.246,'prop'),(1.246,1.294,'pearl'),(1.294,1.349,'maple'),(1.349,1.397,'pearl')]:
            xs=span(a,b,41 if a<1 else 14)
            if a<1:xs=sorted(xs+[.947])
            strip('McCauley blade',[section_at(r) for r in xs],col,E,k,True,True)
        rail('Erosion strip',[section_at(r)[0] for r in span(.355,1.192,39)],.003,'dural',E,k)
def axis(j,s):return center(j,s)-Z*.061
def engine(j,t):
    core=lambda s:axis(j,s)-Z*.037
    first=len(d.OBJECTS)
    turned('Driveshaft',j,[(4.074,.096),(4.169,.109),(4.286,.153),(4.345,.166)],'metal')
    # Gearbox, paired exhaust ring, free turbine, reverse-flow gas generator,
    # intake screen and rear accessory mounts in that order.
    for a,r,b,w,col in [(4.263,.149,4.394,.196,'dural'),(4.394,.197,4.495,.222,'metal'),
            (4.495,.203,4.67,.237,'bronze'),(4.67,.231,4.773,.188,'graphite'),
            (4.773,.19,4.842,.234,'metal'),(4.842,.233,5.08,.228,'steel'),
            (5.08,.216,5.343,.167,'metal'),(5.343,.157,5.446,.182,'graphite'),
            (5.446,.15,5.592,.148,'metal')]:
        def ring(s,y):return [core(s)+y*radial(x) for x in span(0,tau,48)[:-1]]
        strip('Power section',[ring(a,r),ring(b,w)],col,E,None,True,True)
        bolt('Flange',core(a),X,r+.009,.012,'chrome',n=42)
    for l in (-1,1):
        for i in range(3):
            rail('Oil tube',[core(s)+l*y*Y+Z*(z+.039*i) for s,y,z in [
                (4.321,.177,-.044),(4.464,.248,-.092),(4.658,.272,-.111),
                (5.105,.255,-.119),(5.284,.229,-.05),(5.529,.171,-.02)]],.007,'bronze',E)
        for s in (5.202,5.436):
            pin('Engine support',core(s)+l*Y*.202-Z*.192,core(5.563)+l*.198*Y+Z*.141,.017,'dural',part=E)
        bolt('Accessory',core(5.467)+Y*l*.171+Z*.106,X,.067,.233,'teal',n=30)
    for i in range(16):
        v=radial(tau*i/16)
        for s in (4.494,4.847,5.073):
            bolt('Flange stud',core(s)+v*.21,X,.008,.029,'metal',n=6)
        rail('Injector',[core(s)+v*r for s,r in [(4.805,.215),(4.828,.252),(4.923,.263),
                (4.965,.253),(4.983,.221)]],.006,'bronze',E)
    for ob in d.OBJECTS[first:]:ob.name='Powerplant '+ob.name

def install():
    for j,t in SIDES:
        engine(j,t)
        cowling(j,t)
        propeller(j,t)


def cowling(j,t):
    # Tall scoop with separate oval duct, upper outboard and low inboard
    # stacks, broad aft shoulder merging into the high wing.
    table=[(4.081,.278,.405,2.773),(4.172,.323,.479,2.751),
        (4.411,.378,.542,2.75),(4.996,.405,.538,2.767),(5.373,.408,.537,2.797),
        (5.627,.405,.521,2.853),(5.895,.392,.495,2.91),(6.332,.367,.33,3.041),
        (6.632,.222,.142,3.125),(6.772,.039,.057,3.131)]
    def pt(s,a,e=0):
        w,h,z=c.profile(table,s)
        return P(s,j*EY+(w+e)*signed(cos(rad(a)),.853),z+(h+e)*signed(sin(rad(a)),.899))
    def shell(a,b,lo,hi,col,k=None):
        def row(x):
            return [pt(s,x,r) for r in (0,-.009) for s in span(a,b,22)[::1 if not r else -1]]
        strip('Access' if k else 'Nacelle', [row(x) for x in span(lo,hi,int((hi-lo)*.48)+2)],col,E,k,True,True)
    for a,b in [(4.081,4.89),(5.662,6.772)]:
        shell(a,b,13,167,'pearl')
        shell(a,b,167,373,'prop' if a>5 else 'pearl')
    shell(4.89,5.662,62,118,'pearl')
    shell(4.89,5.662,240,300,'prop')
    for l in [-1,1]:
        flip=lambda a: a if l==1 else 180-a
        k='access_'+('out_' if j==l else 'in_')+t
        p=P(4.901,j*EY+l*.26,3.286)
        u=(p-P(5.649,j*EY+l*.26,3.371)).normalized()
        joint(k,p,u,rad(l*79),'engine_access',E)
        for a,b,col in [(-58.5,13,'prop'),(13,60.5,'pearl')]:
            shell(4.899,5.653,*sorted((flip(a),flip(b))),col,k)
        for s in (4.986,5.307,5.574):
            for a in (53,21,-7,-26,-51):
                bolt('Lock',pt(s,flip(a)),radial(rad(flip(a))),.011,.012,'dural',k,10)
            pivot=p+u*(4.901-s)
            bolt('Cowl pivot',pivot,u,.014,.107,'metal',k)
            pin('Cowl lug',pivot,pt(s,flip(55)),.012,'metal',k,E)
            pin('Cowl bracket',pivot+X*.043,pt(s-.043,flip(75)),.009,'dural',part=E)
        out=j==l
        def edge(s,y,z,a,h,f=1):
            return [P(s+h*f*cos(x)*sin(a),j*EY+l*(y+.137*f*sin(x)),z+h*f*cos(x)*cos(a)) for x in span(0,tau,48)[:-1]]
        profile=([(4.445,.338,3.045,1.091,.134),(4.508,.414,3.224,.983,.126),
            (4.641,.474,3.391,.664,.12),(4.811,.513,3.447,.52,.119)] if out else
            [(4.467,.433,2.763,.4,.073),(4.531,.462,2.762,.1,.077),
            (4.682,.544,2.747,0,.078),(4.802,.573,2.736,0,.079)])
        a,b=profile[-2:]
        strip('Stack',[edge(*v) for v in profile]+[edge(*b,.916),edge(*a,.906)],'metal',E,None,True)
        strip('Exhaust bore',[edge(*a,.911),edge(*profile[-3],.782)],'ash',E,None,True,True)
    strip('Forward lip',[[pt(4.081,a).lerp(center(j,4.078)+.119*radial(rad(a)),f)
            for a in span(0,360,86)[:-1]] for f in [0,.124,1]],'pearl',E,None,True)
    def mouth(s,f):
        return [P(s,j*EY+.246*f*signed(cos(a),.716),2.493+.114*f*signed(sin(a),.771)) for a in span(0,tau,48)[:-1]]
    strip('Ram inlet',[mouth(x,f) for x,f in [(4.179,1.173),(4.066,1.081),(4.039,1.037),(4.042,.984),(4.069,.934)]],
        'chrome',E,None,True)
    strip('Intake throat',[mouth(4.069,.935),mouth(4.075,.43)],'prop',E,None,True,True)
    for q in range(-7,8):
        y=q*.028
        h=.088*math.sqrt(1-(y/.218)**2)
        a=P(4.068,j*EY+y,2.493)
        pin('Screen',a-Z*h,a+Z*h,.002,'ash',part=E)
