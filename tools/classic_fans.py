"""Classic underwing turbofans. Dimensions in metres relative to inlet lip.
Cowl openings, internal dress and actuation limits are illustrative.
"""
from airframe_parts import *

def front(center,tag,blade_count,radius,lip,outer,diam,depth,paint,mark=True,saddle=0,*,foil_width=None,shrouds=()):
    centre=Vector(center)
    def loc(x,y,z):return centre+Vector((-x,y,z))
    def rev(name,rows,mat,parent=None):
        d.revolve(name,centre,rows,mat,'engine',parent,sides=80)
    key='fan_'+tag
    spin(key,centre,(1,0,0),119,'engine')
    rev('Inlet brightwork',[(.224,radius+.041),(.084,radius+.055),(.031,radius+.083),
        (.004,lip-.034),(0,lip),(.012,lip+.033),(.062,lip+.066),(.155,lip+.096)],'steel')
    rev('Acoustic liner',[(.218,radius+.041),(.352,radius+.029),(.794,radius+.013),(.938,radius+.011)],'trim')
    rev('Fan backing',[(.9,.01),(.91,radius+.014)],'ink')
    rev('Intake barrel',[(.155,lip+.096),(.303,outer-.014),(.463,outer),(.48,outer-.004),(.48,radius+.023)],paint)
    rev('Core',[(.917,.007),(.948,radius*.97),(1.462,radius*.911),(depth+.26,radius*.774)],'ink')
    rev('Fan case',[(.491,radius+.032),(.772,radius+.046),(depth-.01,radius+.039)],'bay')
    for x in (.62,.751,depth-.107):
        rev('Case hoop',[(x-.012,radius+.043),(x,radius+.076),(x+.028,radius+.076),(x+.04,radius+.043)],'steel')
    for i in range(blade_count):
        def row(t):
            out=[]
            for a in span(0,tau,12)[:-1]:
                b=tau*i/blade_count+(.15-.069*t)*t+((.88-.22*t) if foil_width is None else foil_width-.066*t)*tau/blade_count*cos(a)
                r=radius*(.229+.77*t)
                x=.68-.137*t+.067*t*t+.112*cos(a)+.009*sin(a)
                out.append(loc(x,r*cos(b),r*sin(b)))
            return out
        strip('Fan blade',[row(t) for t in span(0,1,12)],'graphite','engine',key,True,True)
    for x in shrouds:
        rev('Blade damper',[(.588,radius*x),(.627,radius*x+.004),(.656,radius*x)],'steel',key)
    if blade_count==36:
        rev('Part span shroud',[(.596,radius*.681),(.667,radius*.681)],'steel',key)
    # Turn the painted spiral with the cone; radius follows its curved profile.
    def cone(r):return .24+.452*r**1.51
    rev('Spinner',[(cone(r),r*radius*.248) for r in span(.001,1,38)]+[(.886,radius*.245)],'ink',key)
    if mark:
        def spiral(t,w):
            angle=tau*1.45*t
            r=.033+t*.826+w
            return loc(cone(r)-.004,r*radius*.248*sin(angle),r*radius*.248*cos(angle))
        strip('Spinner spiral',[[spiral(t,w) for w in (-.032,.059)] for t in span(0,1,97)],'ice','engine',key)
    def shell(name,prof,lo,hi,mat,parent=None,n=30):
        def section(x,r):
            return [loc(x,(r-h)*sin(a),(r-h)*cos(a)) for h,angles in
                [(0,span(rad(lo),rad(hi),n)),(.022,span(rad(hi),rad(lo),n))] for a in angles]
        return strip(name,[section(x,r) for x,r in prof],mat,'engine',parent,True,True)
    profile=[(.488,outer),(.633,outer+.013),(depth*.7,diam+.009),(depth-.04,diam),(depth,diam-.002)]
    if saddle:shell('Lower saddle',profile,180-saddle,180+saddle,paint,n=18)
    shell('Cowl crown',profile,-15,15,paint,n=10)
    for f in (-1,1):
        k='fan_cowl_'+tag+str(f)
        joint(k,loc(.64,.272*f*outer,outer+.018),(1,0,0),rad(f*(32 if f*centre.y<0 else 49)),'fan_cowl','engine')
        shell('Fan cowl',profile,15.55*f,(179.69-saddle)*f,paint,k,n=42)
        for x in (.617,(depth+.48)/2,depth-.107):
            y,z=((diam+.016)*sin(rad(saddle+4)),-(diam+.016)*cos(rad(saddle+4))) if saddle else (.09,-diam-.007)
            rod('Cowl fastener',loc(x-.051,f*y,z),loc(x+.028,f*y,z),.013,'steel','engine',k)
        for j in range(3):
            s=.88+j*(depth-.986)/3
            tube('Bleed manifold',[loc(s+.059,(radius+.089)*f*sin(a),(radius+.089)*cos(a))
                 for a in span(.636,2.387,11)],.021,'steel','engine')
        rod('Oil line',loc(.598,f*(radius+.103),.064),loc(depth-.097,f*(radius+.103),-.062),.017,'gold','engine')
    return loc,rev,shell

def short_haul(center,tag,cfm,paint):
    # Separate-flow CFM56 with four pivoting doors or mixed-flow V2500
    # with a sliding sleeve. Keep the pylon sector fixed.
    count,r,lip,od,end,stop=(36,.8674,.974,1.116,1.10,1.574) if cfm else (22,.805,.92,1.052,1.067,1.676)
    loc,rev,shell=front(center,tag,count,r,lip,od,end,stop,paint)
    if cfm:
        rev('Core nozzle',[(1.581,.417),(1.91,.45),(2.39,.501),(3.18,.438),(3.472,.351),
             (3.487,.211),(3.402,.205)],'trim')
        rev('Hot plug',[(3.35,.228),(3.58,.181),(3.93,.042),(3.94,.003)],'graphite')
        rev('Bypass lining',[(1.53,.927),(1.678,.956),(1.745,.957)],'bay')
        rev('Forward ring',[(1.583,1.098),(1.744,1.087),(1.746,.936)],paint)
        rev('Aft ring',[(2.659,1.001),(2.755,.986),(2.767,.927),(2.661,.926)],'trim')
        prof=[(1.76,1.087),(1.97,1.071),(2.318,1.042),(2.61,1.002)]
        for i,(a,b) in enumerate([(17,82),(96,172),(188,264),(278,343)]):
            mid=rad((a+b)/2)
            normal=Vector((0,sin(mid),cos(mid)))
            k='bucket_'+tag+str(i)
            # Tangential hinge near the trailing edge. The forward lip
            # swings outward, the shorter aft portion enters the bypass.
            joint(k,loc(2.35,0,0)+.875*normal,(0,cos(mid),-sin(mid)),rad(32),'reverse','engine',
                  probe=loc(1.76,0,0)+normal,want=normal)
            shell('CFM pivot door',prof,a,b,paint,k,n=21)
            shell('Kicker lip',[(1.783,1.05),(1.818,.994)],a+1,b-1,'steel',k,n=18)
        for a,b in [(-16,16),(83,95),(173,187),(265,277)]:
            shell('Reverser beam',prof,a,b,paint,n=10)
    else:
        rev('Mixed flow barrel',[(1.682,1.012),(2.3,.968),(2.842,.905),(3.45,.802),(3.74,.708),
            (3.819,.657),(3.823,.615),(3.3,.577)],'trim')
        rev('Exhaust lining',[(3.805,.607),(3.29,.482),(3.284,.012)],'ink')
        rev('Cascade duct',[(1.688,1.019),(2.271,.984)],'bay')
        for x in span(1.71,2.126,11):
            rev('Cascade',[(x,.998),(x+.015,1.015)],'steel')
        sleeve=[(1.687,1.067),(1.988,1.056),(2.369,1.026),(2.791,.965),(3.11,.922)]
        shell('Reverser spine',sleeve,-16,16,paint,n=11)
        k='sleeve_'+tag
        slide(k,'reverse','engine',(-.395,0,0))
        shell('V2500 translating sleeve',sleeve,16.57,343.43,paint,k,n=72)
    foil('Pylon',[(loc(1.327,0,od-.179),1.061),(loc(1.526,0,od+.025),1.86),
                  (loc(1.847,0,1.438),2.117),(loc(2.53,0,1.63),2.512),(loc(3.217,0,1.906),2.569)],
         (-1,0,0),(0,1,0),'white','engine',tc=.179)
