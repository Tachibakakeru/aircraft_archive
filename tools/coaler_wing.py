"""Long-span Antonov An-72 production wing (metres, X forward, Y port).
See coaler_planform and models/blender/README.md for measured vs estimated
dimensions. All joints move rigid separate panels; no visibility swaps.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from airframe_parts import *
import coaler_planform as w
from coaler_gear import P,L,QA,SIDES,phase,sample
from build_an8 import ease,rail
from coaler_tail import flange
from transport_parts import linear_gear_motion

OUT=QA/'wing'
ROOT=1.526
BREAK=w.BLOWN_END
KINK=w.RIB20
TIP=15.669
D=.074
SWEEP=.170
STOPS=w.STOPS
LABELS={
    'flaps':('內外襟翼與前緣縫翼','Flaps and leading-edge slats','フラップと前縁スラット'),
    'spoilers':('四段擾流板','Four-panel spoilers','4 枚のスポイラー'),
    'ailerons':('分段副翼','Split ailerons','分割補助翼'),
    'ail_trim':('左副翼配平','Port aileron trim','左補助翼トリム')}
def axis(j,slope,drop):return Vector((-slope,j,-drop)).normalized()
def xyz(j,y,s,z):return P(s,j*y,z)
def blend(a,b,t):return a+(b-a)*t
def offset(y):return y-BREAK
def deflect(f,deg):return [(t,t1*deg) for t,t1 in f]
def sep(name,rows,mat='white',key=None,part='wing',close=True,ends=(True,True)):
    # Split cap normals so the long triangular fans never shade across
    # the entire foil, including when normals are rebuilt by Three.js.
    strip(name,rows,mat,part,key,close)
    for row,cap in zip((rows[0],rows[-1]),ends):
        if cap:mesh(name,row,[tuple(range(len(row)))],mat,part,key,False)
def point(j,y,s,h=0):
    return xyz(j,y,s,camber(y,s)+h)
def frac(y,s):return max(0,min(1,(s-w.leading(y))/w.chord(y)))
def camber(y,s):
    f=frac(y,s)
    return w.datum(y,s)+w.chord(y)*.064*f*(1-f)
def deep(y,s):
    return max(.003,d.naca(frac(y,s),w.thickness(y))*w.chord(y))
def skin(j,y,s,h=1,extra=0):
    return point(j,y,s,h*(deep(y,s)+extra))
def sa(y):return 12.226+.092*offset(y)
def sb(y):return 12.513+.080*offset(y)
def sc(y):return 13.060+.046*offset(y)
def az(y):return 3.678-.0797*offset(y)
def bz(y):return 3.657-.0779*offset(y)
def cz(y):return 3.607-.0735*offset(y)
def spoiler_start(y):return sa(y)-.591+.035*offset(y)
def slat_end(y):return w.leading(y)+.124*w.chord(y)
def ah(y):return 12.913+SWEEP*(y-KINK)
def ahz(y):return 3.243-.0843*(y-KINK)
def ar(y):return .086-.0067*(y-KINK)
def tabline(y):return w.trailing(y)-.124
def band(j,name,s,a,b,mat,top=True,key=None):
    side=1 if top else -1
    strip(name,[[skin(j,y,s(y)+x,side,.0022) for x in (-.004,.004)] for y in span(a,b,27)],mat,'wing',key)
def cove(fn,r):
    return [fn(-r*cos(u),r*sin(u)) for u in span(pi/2,-rad(53),22)]
def inner(j):
    # Rectangular centre panel under the nozzles. The trailing edge of
    # the fixed attachment is a recess for the entire blown flap nose.
    for a,b,limit in [(0,ROOT,True),(ROOT,w.RIB8,False),(w.RIB8,BREAK,False)]:
        def section(y):
            end=w.ROOT_TE if limit else 12.222
            seq=ease(w.leading(y),end,61)
            if limit:
                return [skin(j,y,s,1) for s in seq]+[skin(j,y,s,-1) for s in reversed(seq)]
            def outline(k):
                pts=[]
                for s in (seq[:-1] if k>0 else [x for x in seq if x<end-.134]):
                    raw=skin(j,y,s,k)
                    # Rising lower surface at the inner panel hinge, following
                    # the fixed cylinder centre rather than tapering into it.
                    pts.append(raw.lerp(xyz(j,y,s,3.712+k*.204),frac(y,s)**8/frac(y,end)**8))
                return pts
            return outline(1)+cove(lambda u,h:xyz(j,y,end+u,3.712+h),.204)+outline(-1)[::-1]
        sep('Centre wing',[section(y) for y in span(a,b,15)],ends=(a==ROOT,b in (ROOT,BREAK)))
    # Extended leading-edge beak and the recessed vent below it.
    for h in (-1,1):
        strip('Root extension',[[skin(j,y,w.ROOT_LE+x,h).lerp(
            xyz(j,y,w.ROOT_LE+x-.35,3.815+h*.003),math.exp(-x*5.7)*sin(pi*(y-.179)/1.651)**.52)
            for x in ease(0,.874,42)] for y in span(.18,1.829,32)],'white','wing')
    # Dorsal wing-root fairing around the top of the cargo cabin.
    def spine(y,s):
        roof=2.29+1.492*math.sqrt(max(0,1-(y/1.526)**2))
        v=[(7.4,3.76),(7.793,3.805),(8.832,4.062),(9.665,4.204),
           (10.485,4.224),(11.587,4.102),(12.713,3.932),(14.142,3.798),(14.625,3.758)]
        r=c.profile(v,s)[0]
        return xyz(j,y,s,roof+(r-3.782)*(1-(y/1.261)**2)**1.14-.004)
    strip('Wing fillet',[[spine(y,s) for y in span(0,1.258,19)] for s in ease(7.4,14.625,66)],'white','wing')

SLAT=((BREAK+.022,KINK-.025),(KINK+.021,12.752),(12.784,TIP-.035))
def fixed_outer(j):
    # Sections end at the front spoiler spar or the recessed hinge nose.
    # The area underneath a spoiler is built separately with actual wells.
    for a,b in ((BREAK,KINK),(KINK,TIP)):
        def profile(y):
            x=slat_end(y)+.012
            if a==BREAK:
                e=spoiler_start(y)-.009
                seq=ease(x,e,34)
                return [skin(j,y,s) for s in seq]+[skin(j,y,s,-1) for s in seq[::-1]]
            seq=ease(x,ah(y),39)
            def side(k):
                return [skin(j,y,s,k).lerp(xyz(j,y,s,ahz(y)+k*ar(y)),((s-x)/(ah(y)-x))**12) for s in seq[:-1]]
            return side(1)+flange(lambda x,h:xyz(j,y,ah(y)+x,ahz(y)+h),ar(y),SWEEP,1)+side(-1)[::-1]
        sep('Wing box',[profile(y) for y in span(a,b,48)],close=False)
        for top in (True,False):
            for f in (.266,.435):
                band(j,'Skin splice',lambda y:w.leading(y)+f*w.chord(y),a,b,'alloy',top)
        for y in span(a+.08,b-.074,6):
            for k in (1,-1):
                strip('Access joint',[[skin(j,y+q,s,k,.0024) for q in (-.0035,.0035)]
                    for s in span(slat_end(y)+.03,(spoiler_start(y)-.051 if a==BREAK else ah(y)-.124),19)],'alloy','wing')
    # Attach the rounded tip to the fixed forward spar rather than the aileron.
    for s in (13.012,13.533):
        rod('Tip stay',point(j,TIP-.038,s),point(j,TIP+.161,s),.014,'alloy','wingtip')
    def cap(y):
        f=(y-TIP-.018)/(w.HALF-TIP-.018)
        k=math.sqrt(max(.0005,1-f*f))
        a=w.leading(y)+.178*(1-k)
        b=w.trailing(y)-.238*(1-k)
        return [point(j,y,blend(a,b,.5-.5*cos(t)),k*(b-a)*d.naca(.5-.5*cos(t),.116)*(1 if t<pi else -1))
              for t in span(.002,tau-.002,68)]
    sep('Scarlet tip',[cap(y) for y in ease(TIP+.018,w.HALF,32)],'red',part='wingtip')
    for y in [15.768,15.886]:
        oval('Navigation lamp',point(j,y,w.leading(y)+(.045 if y<15.8 else .092)),(.052,.041,.029),
             ('red' if j>0 else 'green') if y<15.8 else 'lamp','wingtip')
    oval('Strobe',point(j,15.851,w.trailing(15.851)-.066),(.046,.053,.023),'lamp','wingtip')

def slats(j,t):
    slots=[]
    # Slats on the three sections deploy at progressively smaller angles.
    for i,(a,b) in enumerate(SLAT):
        k='slat_'+t+str(i+1)
        p=point(j,a,slat_end(a))
        axis=(point(j,b,slat_end(b))-p)*j
        joint(k,p,axis,rad(w.SLATS[i]),'flaps','wing',motion=[*phase(0,13),(1,1)])
        d.RIG[k]['travel']=(.157-.031*i,.009*j,-.046+.012*i)
        def nose(y):
            seq=ease(w.leading(y),slat_end(y),32)
            return [skin(j,y,x) for x in seq]+[skin(j,y,x,-1) for x in seq[::-1]]
        sep('Slat',[nose(y) for y in span(a,b,28)],'control',k)
        # Forward metal cuff rolls over the leading edge; inspection bands
        # and chordwise returns move with the slat, not the fixed spar.
        for side in (-1,1):
            band(j,'Deicer seam',lambda y:w.leading(y)+w.chord(y)*.08,a,b,'steel',side>0,k)
        for y in span(a+.354,b-.335,3 if i==0 else 2):
            x=slat_end(y)
            travel=.27-.038*i
            rod('Slat rail',point(j,y,x-.029),point(j,y,x+travel,-.013),.011,'chrome','wing',k,18)
            slots.append((y-.033,y+.036,travel+.046))
    def station(y,h=0,back=0):return point(j,y,slat_end(y)+.012+back,h)
    def spar(a,b):
        ys=span(a,b,max(2,round((b-a)*6)))
        if a<KINK<b:ys=sorted(ys+[KINK])
        strip('Slat spar',[[skin(j,y,slat_end(y)+.012,k) for k in (1,-1)] for y in ys],'dusk','wing')
    prev=BREAK
    for l,r,x in slots:
        spar(prev,l)
        prev=r
        lo,hi=-.063,.055
        for s,h in ((1,hi),(-1,lo)):
            strip('Slat port',[[station(y,h),skin(j,y,slat_end(y)+.012,s)] for y in (l,r)],'alloy','wing')
        row=[(l,lo),(l,hi),(r,hi),(r,lo)]
        strip('Slat socket',[[station(y,h,z) for y,h in row] for z in (0,x)],'graphite','wing',None,True)
        mesh('Guide end',[station(y,h,x) for y,h in row],[(0,1,2,3)],'steel','wing')
    spar(prev,TIP)

def ailerons(j,t):
    for i,(start,end) in enumerate(((KINK+.042,12.754),(12.78,TIP-.026))):
        key='aileron_'+t+str(i+1)
        def line(y,x=0,h=0):return xyz(j,y,ah(y)+x,ahz(y)+h)
        ax=axis(j,SWEEP,.0843)*j
        m=[(-1,-.712 if j>0 else -1),(0,0),(1,1 if j>0 else .712)]
        joint(key,line(start),ax,j*rad(24),'ailerons','wing',motion=m)
        trim=not i and j==1
        a,b=(10.24,11.798) if not i else (13.226,14.62)
        cut=trim or i
        def section(y,recess):
            r=ar(y)-.009
            aft=w.trailing(y)-ah(y)
            z=w.datum(y,w.trailing(y))-ahz(y)
            ck=lambda x,v:line(y,x,v)
            nose=flange(ck,r,SWEEP,-1)
            v=ck(aft-.124,z*.71)
            if recess:
                side=flange(lambda x,u:v+Vector((-x,0,u)),.019,.126,1)
            else:side=[v+Vector((0,0,.019)),ck(aft,z+.003),ck(aft,z-.003),v-Vector((0,0,.019))]
            return side+nose
        ranges=[(start,a,False),(a,b,True),(b,end,False)] if cut else [(start,end,False)]
        for l,r,slot in ranges:
            sep('Aileron',[section(y,slot) for y in span(l,r,12)],'white',key,ends=(not slot,not slot))
        for y in (start+.16,(start+end)*.5,end-.15):
            rod('Aileron bearing',line(y,-.127),line(y),.012,'steel','wing')
        if not cut:continue
        def pivot(y):return xyz(j,y,tabline(y),blend(ahz(y),w.datum(y,w.trailing(y)),.71))
        k='ail_trim_L' if trim else 'ail_servo_'+t
        joint(k,pivot(a),(pivot(b)-pivot(a))*j,rad(14) if trim else -j*rad(12),
             'ail_trim' if trim else 'ailerons','wing',key,motion=[(-1,-1),(0,0),(1,1)] if trim else m)
        def tab(y):
            q=xyz(j,y,w.trailing(y),w.datum(y,w.trailing(y)))
            return [q+Vector((0,0,.003)),q-Vector((0,0,.003))]+flange(
                 lambda x,h:pivot(y)+Vector((-x,0,h)),.013,.126,-1)
        sep('Roll tab',[tab(y) for y in span(a+.01,b-.01,14)],'control',k)
        for y in (a+.092,b-.09):
            q=pivot(y)
            rod('Tab spindle',q+Vector((.044,0,0)),q,.005,'steel','wing',key)


# Each pressure-blown flap follows the jet over two curved, nested joints.
# A separate outboard carriage carries a third element and opens two slots.
def blower(j,t):
    b1=12.222
    b2=12.891
    root='blown_'+t
    aft='bendlip_'+t
    def q(y,x,h):return xyz(j,y,x,h)
    joint(root,q(ROOT,b1,3.712),(0,1,0),-1,'flaps','wing',motion=w.table(w.CENTRE,0))
    joint(aft,q(ROOT,b2,3.672),(0,1,0),-1,'flaps','wing',root,motion=w.table(w.CENTRE,1,0))
    def primary(y):
        seq=ease(b1,b2,25)[1:-1]
        def line(sign):
            return [q(y,u,blend(3.712,3.672,r)+sign*(blend(.195,.113,r)+.012*sin(pi*r)))
                   for u in seq if sign>0 or u<b2-.081 for r in ((u-b1)/(b2-b1),)]
        return line(1)+cove(lambda u,h:q(y,b2+u,3.672+h),.113)+line(-1)[::-1]+flange(lambda u,h:q(y,b1+u,3.712+h),.195,0,-1)
    def secondary(y):
        def side(sign):
            return [q(y,blend(b2,w.ROOT_TE,f),blend(3.672,3.601,f)+sign*(.005+.099*(1-f**1.55)))
                 for f in span(0,1,20)[1:]]
        return side(1)+side(-1)[::-1]+flange(lambda u,h:q(y,b2+u,3.672+h),.104,0,-1)
    for name,fn,key,mat in (('Blown hinge',primary,root,'white'),('Jet flap',secondary,aft,'control')):
        sep(name,[fn(y) for y in span(ROOT+.012,BREAK-.017,24)],mat,key)
    for y in (1.659,2.685,3.968):
        for s,z,key,r in ((b1,3.712,None,.024),(b2,3.672,root,.015)):
            rod('Blown knuckle',q(y,s-.298,z),q(y,s,z),r,'steel','wing',key)
        # External reinforcement straps stop short of the other rotating face.
        for off in (-.038,.038):
            strip('Exhaust shield joint',[[q(y+off+dy,blend(b1,b2,f),blend(3.907,3.785,f)+.012*sin(pi*f)+.0025)
                   for dy in (-.004,.004)] for f in span(.019,.978,24)],'alloy','wing',root)
    for y in (1.62,4.142):
        # Small lateral end fence, carried on the second segment.
        pts=[(12.992,3.691),(13.167,3.70),(13.564,3.592),(13.501,3.502),(13.072,3.515)]
        sep('End fence',[[q(y+b,s,h) for s,h in pts] for b in (-.007,.007)],'alloy',aft)

FWD_TRAVEL=(.241,.028,-.092)
MID_TRAVEL=(.375,.033,-.146)
TAIL_TRAVEL=(.087,.005,-.038)
def shift(k,j,tr):
    x,y,h=tr
    d.RIG[k]['travel']=(-x,y*j,h)
def fthick(y):return max(.53,1-.085*offset(y))
def on(y,j,u,h):return xyz(j,y,u(y),h(y))
TRACKS=(BREAK+1.033,KINK-1.063)

def sleeve(name,p,q,r,part=None):
    axis=(q-p).normalized()
    u=axis.cross(Z).normalized()
    v=u.cross(axis)
    def rim(point,scale):
        return [point+r*scale*(u*cos(t)+v*sin(t)) for t in span(0,tau,16)[:-1]]
    strip(name,[rim(a,dia) for a,dia in ((p,1),(q,1),(q,.73),(p,.73),(p,1))],
          'steel','wing',part,True)

def fittings(j,t,first,main,aft):
    for y in TRACKS:
        # Both slotted leaves have their own traveller. The nose pin of
        # each panel is on the axis, so it follows the unrotated slider.
        head=on(y,j,sa,az)
        fore='vane_slide_'+t
        unit=Vector((-FWD_TRAVEL[0],j*FWD_TRAVEL[1],FWD_TRAVEL[2])).normalized()
        sleeve('Vane casing',head-.35*unit,head-.045*unit,.019)
        rod('Vane rail',head-.341*unit,head,.009,'chrome','wing',fore)
        pin=axis(j,.092,.0797)
        rod('Vane axle',head-pin*.026,head+pin*.026,.014,'steel','wing',fore)
        for z in (-1,1):
            v=head+pin*(z*.019)
            rod('Vane bracket',v,v+Vector((-.057,0,.109*fthick(y))),.006,'steel','wing',first)
        # Hangers on the centre element support the aft extensible track.
        # Keep both the bracket and rail clear of the central fairing.
        carriage='tail_slide_'+t
        v=on(y,j,sc,cz)
        q=v-Z*.263
        unit=Vector((-TAIL_TRAVEL[0],j*TAIL_TRAVEL[1],TAIL_TRAVEL[2])).normalized()
        sleeve('Tail guide',q-.242*unit,q-.037*unit,.0135,main)
        for f in (.205,.119):
            h=q-f*unit
            rod('Flap hanger',h+Z*.013,h+Z*(v.z-h.z),.0075,'alloy','wing',main)
        rod('Aft rail',q-.227*unit,q,.007,'chrome','wing',carriage)
        rod('Aft bearing',q,v,.006,'alloy','wing',carriage)
        ax=axis(j,.046,.0735)
        rod('Aft axle',v-ax*.022,v+ax*.022,.010,'steel','wing',carriage)
        for e in (-.016,.016):
            rod('Aft cleat',v+e*ax,v+e*ax+Vector((-.041,0,0)),.005,'steel','wing',aft)

def outer(j,t):
    a,b=BREAK+.038,KINK-.057
    first='vane_'+t
    main='fowler_'+t
    aft='flap_tip_'+t
    # Common translation is on an independent pivot. Keep the carriage
    # and guide shoes parallel to the rail as the main element rotates.
    cart='cart_'+t
    joint(cart,on(a,j,sb,bz),(0,1,0),0,'flaps','wing',
          motion=list(zip(STOPS,(0,.407,.725,.844,1))))
    shift(cart,j,MID_TRAVEL)
    slide('vane_slide_'+t,'flaps','wing',(-.241,.028*j,-.092),
          motion=[(x,r[0]/22) for x,r in zip(STOPS,w.OUTBOARD)])
    joint(first,on(a,j,sa,az),axis(j,.092,.0797)*j,-1,'flaps','wing','vane_slide_'+t,motion=w.table(w.OUTBOARD,0))
    joint(main,on(a,j,sb,bz),axis(j,.08,.0779)*j,-1,'flaps','wing',cart,motion=w.table(w.OUTBOARD,1))
    slide('tail_slide_'+t,'flaps','wing',(-.087,.005*j,-.038),main,
          motion=[(x,(r[2]-r[1])/20) for x,r in zip(STOPS,w.OUTBOARD)])
    joint(aft,on(a,j,sc,cz),axis(j,.046,.0735)*j,-1,'flaps','wing','tail_slide_'+t,motion=w.table(w.OUTBOARD,2,1))
    fittings(j,t,first,main,aft)
    def leaf(y,i):
        f=fthick(y)
        lo=(sa(y),sb(y),sc(y))[i]+(.019 if i==2 else .007)
        hi=(sb(y)+.026*f,sc(y)+.063*f,w.ROOT_TE)[i]
        h0=(az(y)+.107*f,bz(y)+.008*f,cz(y)+.004*f)[i]
        h1=(bz(y)+.155*f,cz(y)+.083*f,w.datum(y,hi))[i]
        r=(.061,.129,.061)[i]*f
        # Round the nose, then taper the two skins toward a thin edge.
        length=(.063,.139,.072)[i]*f
        def side(sign):
            return [xyz(j,y,blend(lo+length,hi,t),blend(h0,h1,t)+
                      (.026,.032,.013)[i]*f*sin(pi*t)+sign*blend(r,.004,t**1.46))
                    for t in ease(0,1,23)[1:]]
        return side(1)+side(-1)[::-1]+[xyz(j,y,lo+length*(1-cos(v)),h0+r*sin(v)) for v in span(-pi/2,pi/2,21)]
    for i,(name,key,mat) in enumerate([('Fore vane',first,'control'),('Main Fowler',main,'white'),('Trailing flap',aft,'control')]):
        sep(name,[leaf(y,i) for y in span(a,b,35)],mat,key)
    for y in (BREAK+.747,KINK-.856):
        truck(j,t,y,cart,main)

def truck(j,t,y,cart,main):
    # Sliding underwing runner with its own pivot at the carriage, so
    # neither the truck nor the cylinder goes through the aft fairing.
    x=sb(y)
    f=fthick(y)
    h=bz(y)-.174*f-.248
    def pt(u,v,r):return xyz(j,y+v,x+u,h+r)
    key='shoe_'+t+('1' if y<7 else '2')
    joint(key,pt(0,0,0),(0,1,0),-1,'flaps','wing',cart,motion=[(t,rad(a[1]+.63*(a[2]-a[1]))) for t,a in zip(STOPS,w.OUTBOARD)])
    def shell(name,profile,k):
        def row(u):
            width,height,rise=c.profile(profile,u)
            return [pt(u,width*cos(a),rise+height*sin(a)) for a in span(0,tau,32)[:-1]]
        sep(name,[row(u) for u in ease(profile[0][0],profile[-1][0],50)],'control',k,ends=(True,k!=None))
    shell('Track forebody',[(-1.178,.012,.016,.223),(-1.026,.088,.067,.165),
          (-.787,.126,.117,.123),(-.462,.137,.139,.114),(-.25,.135,.154,.049),
          (-.081,.124,.146,.004)],None)
    shell('Track afterbody',[(.087,.118,.085,-.045),(.207,.133,.14,-.038),(.485,.129,.14,-.063),
          (.82,.103,.116,-.088),(1.14,.06,.072,-.088),(1.373,.009,.016,-.056)],key)
    def run(d,v=0):return pt(d*MID_TRAVEL[0],v+d*MID_TRAVEL[1],d*MID_TRAVEL[2])
    for v in (-.034,.034):
        direction=(run(1)-run(0)).normalized()
        lateral=direction.cross(Vector((0,0,1))).normalized()
        upright=lateral.cross(direction)
        def rim(d,r):
            return [run(d,v)+(lateral*cos(q)+upright*sin(q))*r for q in span(0,tau,18)[:-1]]
        strip('Track sleeve',[rim(u,r) for u,r in ((-1.255,.023),(-.182,.023),(-.182,.015),(-1.255,.015))],
              'graphite','wing',None,True)
        rod('Carriage runner',run(-1.227,v),run(.016,v),.011,'chrome','wing',cart)
    # Recessed rim around the open rear mouth. The rails protrude out
    # of this opening, so no flat cap is allowed across it.
    strip('Track mouth',[[pt(u,r*.124*cos(a),.004+r*.146*sin(a))
        for a in span(0,tau,32)[:-1]] for u,r in ((-.081,1),(-.081,.903),(-.153,.9))],
        'alloy','wing',None,True)
    for v in (-.034,.034):
        # Bearing saddle sits against the lower part of each sleeve.
        for pos in (-.94,-.52):
            p=run(pos,v)
            rod('Rail support',p-Z*.022,p-Z*.116,.008,'alloy','wing')
    rod('Roller shaft',pt(0,-.102,0),pt(0,.102,0),.039,'steel','wing',cart)
    for v in (-.076,.076):
        rod('Roller cheek',pt(0,v,0),pt(.066,v,bz(y)-h),.014,'alloy','wing',cart)
    rod('Fairing lug',pt(.134,0,-.026),pt(0,0,0),.015,'steel','wing',key)

# Left/right outer spoilers double as airbrakes. The inboard pair stays
# stowed during the first part of the demonstration (outer panels to 30°).
Z=Vector((0,0,1))
def brakes(j,t):
    def start(y):return spoiler_start(y)
    def chord(y):return sa(y)-start(y)
    def at(y,f,h=0,side=1):
        return skin(j,y,start(y)+f*chord(y),side)+h*Z
    def well(y):
        fr=start(y)-.009
        rear=sa(y)-.019
        return [skin(j,y,s,-1) for s in span(fr,rear,20)]+[skin(j,y,s,-1)+Z*.035 for s in span(rear,fr,20)]
    sep('Spoiler well',[well(y) for y in span(BREAK,KINK,46)],'control')
    def spar(y,x):
        return [skin(j,y,x,-1)+Z*.033,skin(j,y,x,1)-Z*.068]
    # The guide runs through a real hole in the aft spar underneath the
    # rotating spoiler, clear of ribs and the neighbouring actuator.
    cuts=[BREAK]+[h for y in TRACKS for h in (y-.041,y+.041)]+[KINK]
    for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
        def section(y):
            p,q=spar(y,sa(y)-.027)
            o=on(y,j,sa,az)+Vector((.027,0,.01))
            return [p,o-.039*Z,o+.039*Z,q]
        for m,n in (((0,1),(2,3)) if i%2 else ((0,3),)):
            strip('Rear spar',[[section(y)[m],section(y)[n]] for y in span(a,b,9)],'graphite','wing')
    strip('Front spar',[spar(y,start(y)-.005) for y in span(BREAK,KINK,36)],'graphite','wing')
    bays=span(BREAK,KINK,4)
    for y in bays:
        strip('Well rib',[[at(y,u,.027,-1),at(y,u,-.072)] for u in span(0,.95,14)],'alloy','wing')
    for i,(y0,y1) in enumerate(zip(bays,bays[1:])):
        a,b=y0+.009,y1-.009
        k='brake_'+t+str(i+1)
        org=at(a,.036,-.017)
        ax=(at(b,.036,-.017)-org).normalized()*j
        def centre(y):return org+ax*((j*y-org.y)/ax.y)
        schedule=[(0,0),(.58,rad(30) if i>=2 else 0),(1,rad(45))]
        joint(k,org,ax,1,'spoilers','wing',motion=schedule)
        def panel(y):
            # Taper the trailing lip over the curved fore vane in the clean
            # position. Keep the cutout, well and upper cover as separate skins.
            u=1+.031/chord(y)
            return [at(y,f) for f in span(.004,u,20)]+[at(y,f,-.034+.027*f) for f in span(u,.004,20)]
        sep('Spoiler',[panel(y) for y in span(a,b,14)],'control',k)
        for y in (a+.127,b-.127):
            p=centre(y)
            rod('Spoiler hinge',p+Vector((.068,0,-.051)),p,.012,'steel','wing')
        for y in span(a+.153,b-.153,3):
            strip('Hat stiffener',[[at(y+u,f,-.032+.022*f+dz) for u,dz in
                ((-.021,0),(-.013,-.014),(.013,-.014),(.021,0))] for f in span(.14,.9,7)],'alloy','wing',k)
        y=(a+b)*.5
        eye=at(y,.505,-.064)
        base=at(y,.089,.063,-1)
        base+=ax*ax.dot(eye-base)
        rod('Lower mount',base,base-Z*.058,.017,'alloy','wing')
        for e in (-.021,.021):
            rod('Upper mount',eye+ax*e,eye+ax*e+Z*.046,.007,'alloy','wing',k)
        def end(f):
            return org+Matrix.Rotation(sample(schedule,f),3,ax)@(eye-org)
        jack(k,ax,base,end)

def jack(k,ax,base,end):
    # The two attachments lie on the same plane normal to the hinge.
    # Solve both ram extension and barrel angle; the piston slides inside
    # a bored sleeve (including at the two stops).
    tag=k[-2:]
    barrel,rodkey='cyl_'+tag,'piston_'+tag
    v=end(0)-base
    l=v.length
    unit=v.normalized()
    normal=ax.cross(unit).normalized()
    fx=sorted(set(span(0,1,40)+[.58]))
    path=[(f,end(f)-base) for f in fx]
    angles=[(f,math.atan2(normal.dot(r),unit.dot(r))) for f,r in path]
    lengths=[(f,r.length-l) for f,r in path]
    joint(barrel,base,ax,1,'spoilers','wing',motion=angles)
    joint(rodkey,base,ax,0,'spoilers','wing',barrel,motion=lengths)
    d.RIG[rodkey]['travel']=tuple(unit)
    size=.85*min(r.length for _,r in path)
    reach=max(r.length for _,r in path)-size+.025
    assert reach<min(r.length for _,r in path)-.026,(tag,size,reach,l)
    def ring(d,r):
        return [base+d*unit+r*(ax*cos(t)+normal*sin(t)) for t in span(0,tau,20)[:-1]]
    strip('Spoiler cylinder',[ring(u,r) for u,r in ((.012,.017),(.029,.021),(size-.022,.021),
        (size-.021,.024),(size,.024),(size,.013),(.015,.013))],'steel','wing',barrel,True)
    rod('Piston rod',end(0)-reach*unit,end(0),.009,'chrome','wing',rodkey,18)
    for key,p in ((barrel,base),(rodkey,end(0))):
        rod('Trunnion',p-.028*ax,p+.028*ax,.018,'steel','wing',key)

def geometry():
    for j,t in SIDES:
        inner(j)
        fixed_outer(j)
        slats(j,t)
        ailerons(j,t)
        blower(j,t)
        outer(j,t)
        brakes(j,t)

def timeline(ch):
    if ch in ('ailerons','ail_trim'):
        return [(0,0),(.78,1),(.9,1),(1.2,0),(1.54,-1),(1.69,-1),(2.24,0)]
    return [(0,0),(.82,1),(1.6,.61),(2.24,0)]
def bind(key,r):
    # Insert every crossing of a motion knot, preserving the exact f-curves
    # at reversal. In particular a servo tab is relative to its parent hinge.
    steps=r.get('motion',[(-1,-1),(0,0),(1,1)])
    path=timeline(r['channel'])
    seq=[]
    for (t,u),(s,v) in zip(path,path[1:]):
        seq.append((t,sample(steps,u)))
        seq+=sorted((t+(s-t)*(z-u)/(v-u),q) for z,q in steps if min(u,v)<z<max(u,v))
    seq.append((path[-1][0],sample(steps,path[-1][1])))
    obj=r['object']
    obj.animation_data_clear()
    c.keyframe_joint(r,seq)
    if 'travel' in r:
        for sec,m in seq:
            obj.location=Vector(r['pivot'])+Vector(r['travel'])*m
            obj.keyframe_insert('location',frame=1+60*sec)
    linear_gear_motion(obj)
def clip():
    for k,r in d.RIG.items():bind(k,r)
    return 136
def testbed():
    from build_an70 import configure
    from coaler_gear import X
    configure()
    d.X=X
    c.SCALE=12/L
    d.ROOT=OUT
    (OUT/'models/blender').mkdir(exist_ok=True,parents=True)
    geometry()
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    ctrls=[(k,tr(*v),-1 if k in ('ailerons','ail_trim') else 0)
          for k,v in LABELS.items() if any(r['channel']==k for r in d.RIG.values())]
    d.export_model('an72','an72','An-72 wing fixture',ctrls,
        dict(wing=P(11.3,7,3.62),wingtip=P(13.46,15.88,2.74)),clip)
if __name__=='__main__':testbed()
