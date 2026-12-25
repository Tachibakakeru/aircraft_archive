"""Twin AI-14RF nacelles for the three-bladed series An-14A.
The installation, 9-cylinder layout and propeller disc are modelled separately.
Service panels slide clear to show the engine. This is an exploded view.
"""
from an14_frame import *
E='engine'
EY,EZ=2.592,2.842
PROP=1.793
def center(j,s):return P(s,j*EY,EZ)
def radial(a):return Y*cos(a)+Z*sin(a)
def round_part(name,j,profile,col,k=None,n=64):
    strip(name,[[center(j,s)+radial(a)*r for a in span(0,tau,n)[:-1]]
          for s,r in profile],col,E,k,True,profile[0]!=profile[-1])
def bolt(name,p,v,r,h,col,k=None,n=16):
    boss(name,p,v,r,h,col,k,E,n)

def engine(j,t):
    round_part('Firewall',j,[(2.657,.05),(2.661,.536),(2.69,.538),(2.689,.033)],'metal')
    start=len(d.OBJECTS)
    round_part('Crankcase',j,[(1.877,.064),(1.96,.086),(2.004,.119),(2.072,.146),
        (2.096,.165),(2.136,.173),(2.244,.163),(2.336,.21),(2.437,.187),(2.543,.136),(2.62,.148)],'marine')
    for s,r in [(1.98,.103),(2.12,.18),(2.224,.179),(2.343,.219)]:
        bolt('Gear flange',center(j,s),X,r,.016,'metal',n=36)
    round_part('Collector',j,[(2.521+.037*cos(a),.36+.037*sin(a)) for a in span(0,tau,14)],'exhaust')
    for i in range(9):
        a=pi/2+i*tau/9
        u,w=radial(a),radial(a+pi/2)
        def loc(r,s=2.311,f=0):return center(j,s)+u*r+w*f
        bolt('Cylinder',loc(.286),u,.082,.218,'graphite',n=22)
        bolt('Head',loc(.426),u,.097,.113,'metal',n=24)
        for b in span(.204,.461,14):
            bolt('Fin',loc(b),u,.089+.02*clamp((b-.289)/.069),.005,'steel',n=22)
        for l in [-1,1]:
            pad('Valve cover',loc(.476,2.295,l*.059),X,w,u,.067,.034,.024,'marine',E)
            p=loc(.163,2.133,l*.033)
            q=loc(.461,2.196,l*.068)
            for lo,hi,r,col in [(0,.12,.014,'metal'),(.12,.914,.008,'chrome'),(.914,1,.013,'steel')]:
                pin('Pushrod',p.lerp(q,lo),p.lerp(q,hi),r,col,part=E)
            bolt('Flange bolt',loc(.138,2.056,l*.016),X,.008,.013,'chrome',n=6)
        rail('Spark lead',[loc(.09,1.985),loc(.24,2.114),loc(.353,2.168),loc(.404,2.19)],.005,'seal',E)
        bolt('Plug',loc(.408,2.2),X,.011,.039,'ivory')
        rail('Exhaust stack',[loc(.402,2.382),loc(.447,2.446),loc(.439,2.493),loc(.366,2.532)],.026,'exhaust',E)
        rail('Intake',[loc(.401,2.382,.076),loc(.395,2.452,.081),loc(.363,2.536,.081),loc(.139,2.578)],.021,'marine',E)
    for ob in d.OBJECTS[start:]:ob.name='Powerplant '+ob.name
    # Exhaust routed outboard underneath the removable section.
    q=[center(j,s)+Y*j*y-Z*z for s,y,z in
       [(2.702,.224,.239),(2.736,.341,.291),(2.781,.462,.383),(2.898,.504,.423),(3.058,.517,.438)]]
    rail('Tailpipe',q,.051,'exhaust',E)
    bolt('Tailpipe bore',q[-1]-.004*X,X,.045,.011,'dark')
def cowling(j,t):
    round_part('Rolled intake',j,[(2.137,.567),(2.059,.56),(2.016,.543),(1.994,.511),
        (1.984,.478),(1.99,.449),(2.017,.434),(2.069,.429),(2.092,.43),
        (2.092,.442),(2.045,.445),(2.024,.464),(2.029,.514),(2.057,.54),
        (2.137,.554),(2.137,.567)],'ivory')
    # Removable shells are not backed by a second solid nacelle.
    for h,name in SIDES:
        key='access_'+t+name
        slide(key,'engine_access',E,tuple(h*.564*Y))
        for a,b,col,owner in [(-90,-56,'lower',None),(-55.4,-1.44,'lower',key),(-1.44,1.44,'lacquer',key),
                (1.44,54,'ivory',key),(54.6,90,'ivory',None)]:
            def row(phi):
                v=radial(rad(phi) if h>0 else pi-rad(phi))
                return [center(j,s)+v*r for s,r in [(2.143,.569),(2.393,.573),(2.63,.566),
                        (2.63,.551),(2.393,.558),(2.143,.554)]]
            strip('Access' if owner else 'Fixed cowling',[row(p) for p in span(a,b,int((b-a)*.51)+3)],col,E,owner,True,True)
        for s in [2.168,2.584]:
            for a in [-51,-22,13,49]:
                v=radial(rad(a) if h>0 else pi-rad(a))
                bolt('Fastener',center(j,s)+v*.571,v,.009,.006,'steel',key,n=10)
    # Aft fairing flattens into the high wing at the rear spar, ahead of flaps.
    table=[(2.636,.564,.565,2.842),(2.803,.555,.557,2.852),(3.021,.522,.517,2.885),
        (3.339,.437,.42,2.946),(3.884,.246,.212,3.028),(4.172,.131,.117,3.033),(4.37,.041,.039,3.018)]
    for lo,hi,col in [(0,pi,'ivory'),(pi,tau,'lower')]:
        def row(s):
            w,h,z=c.profile(table,s)
            return [P(s,EY*j+w*cos(a),z+h*sin(a)) for a in span(lo,hi,42)]
        strip('Nacelle fillet',[row(s) for s in span(2.636,4.37,42)],col,E)
    pad('Scoop',P(2.481,EY*j,3.438),X,Y,Z,.417,.118,.071,'ivory',E)
    pad('Scoop inlet',P(2.063,EY*j,3.446),Y,Z,X,.089,.03,.012,'ink',E)
    oval('Oil cooler',P(2.982,EY*j,2.386),(.395,.166,.17),'lower',E)
    bolt('Oil outlet',P(3.281,EY*j,2.363),X,.119,.116,'graphite',n=32)
    for t0 in span(-.104,.104,10):
        h=math.sqrt(.119**2-t0*t0)
        pin('Cooler grille',P(3.342,EY*j+t0,2.364-h),P(3.342,EY*j+t0,2.364+h),.004,'steel',part=E)
def propeller(j,t):
    p=center(j,PROP)
    key='av14_'+t
    spin(key,p,X,-720,E)
    round_part('Hub body',j,[(1.658,.054),(1.698,.092),(1.752,.108),(1.868,.104),(1.876,.072)],'metal',key)
    round_part('Red spinner',j,[(1.536,.009),(1.54,.031),(1.552,.058),(1.58,.086),
        (1.613,.102),(1.669,.111),(1.687,.111)],'lacquer',key)
    bolt('Spinner rim',center(j,1.693),X,.111,.012,'chrome',key,32)
    for i in range(3):
        u=radial(pi*.5+j*.097+i*tau/3)
        w=u.cross(X)
        k='pitch_'+t+str(i)
        joint(k,p,u,rad(-67),'pitch',E,parent=key)
        for r,w0,h,col in [(.109,.053,.075,'steel'),(.146,.062,.019,'alloy'),(.161,.053,.018,'metal')]:
            bolt('Blade root',p+u*r,u,w0,h,col,key,24)
        bolt('Pitch cuff',p+u*.191,u,.045,.038,'alloy',k,24)
        table=[(.205,.038,.032,43),(.306,.055,.026,39),(.536,.078,.021,31),
            (.78,.086,.014,22),(1.047,.081,.011,16),(1.309,.071,.009,13),
            (1.402,.064,.007,11),(1.44,.048,.006,10),(1.45,.029,.005,10)]
        def form(r):
            width,h,a=c.profile(table,r)
            a=rad(a)
            v=w*cos(a)+X*sin(a)
            n=X*cos(a)-w*sin(a)
            return [p+u*r+v*width*cos(t)+n*h*(1-.2*cos(t))*sin(t) for t in span(0,tau,28)[:-1]]
        for lo,hi,col in [(.205,1.347,'prop'),(1.347,1.45,'ambertip')]:
            strip('AV14 blade',[form(r) for r in span(lo,hi,33 if lo<1 else 13)],col,E,k,True,True)
        rail('Erosion strip',[form(r)[0] for r in span(.357,1.346,27)],.0024,'lower',E,k)

def install():
    for j,t in SIDES:
        engine(j,t)
        cowling(j,t)
        propeller(j,t)
