"""Boeing 707. D6-58322, stations measured aft from the radome in metres."""
import sys
from pathlib import Path
from functools import partial
sys.path.insert(0,str(Path(__file__).resolve().parent))
from boeing_classic import DECK,cli,loading_door,hatch_ports,load_floor
from boeing_classic import wiper,wheel,detailing,cove,Barrel,paint,surround,wing_lines,cowl_marks,loading_bay
from classic_transport import *
from classic_fans import front

TYPES=dict(b701='120 / JT3C-6',b701b='120B / JT3D-1',b702='220 / JT4A-3',
           b703='320 / JT4A-11',b707='320B / JT3D-3B',b703c='320C / JT3D-7',b704='420 / Conway 508')
K=cli('b707',TYPES) if __name__=='__main__' else 'b707'
SHORT=K in ('b701','b701b','b702')
FAN=K in ('b701b','b707','b703c')
LATE=FAN and not SHORT
LOAD=K=='b703c'
S=-2.03 if SHORT else 0
D=-2.39 if SHORT else 0
L=46.61+D
TIP=19.94 if SHORT else 22.21 if LATE else 21.705
N=5.30
MID=23.28+S

def nose(dz=0):
    return [(x,r,z+dz,h) for x,r,z,h in [
        (0,.024,2.903,.033),(.094,.327,2.926,.231),(.445,.713,3.003,.462),
        (1.092,1.076,3.179,.732),(1.814,1.384,3.303,.961),(2.093,1.461,3.341,1.031),
        (2.843,1.648,3.524,1.483),(3.947,1.823,3.591,1.871),(5.936,1.88,3.619,1.992)]]
HULL=nose()+[(x+D,r,z,h) for x,r,z,h in [(30.442,1.88,3.619,1.992),(34.995,1.854,3.687,1.924),
       (37.122,1.751,3.796,1.816),(39.545,1.392,4.106,1.483),(42.261,.773,4.719,.866),
       (43.739,.318,5.151,.385),(44.35,.078,5.33,.095)]]

def cockpit(f,dz=0):
    # Both share the same glazing. Use station / angle on the actual nose
    # rather than the generic wide-body header extending under the brows.
    def angle(s,z):
        _,b,t=bd.ring(s)
        return math.acos((2*z-b-t)/(t-b))
    def surface(s,z,h):
        return bd.section(s,angle(s,z),f,h)
    def front(u,v,h):
        z=4.096+dz+.521*v
        end=2.164+.579*v
        t=angle(end,z)*u
        lo,hi=.92,end
        for _ in range(21):
            s=(lo+hi)/2
            if bd.section(s,t,f).z<z:lo=s
            else:hi=s
        return bd.section((lo+hi)/2,t,f,h)
    # Keep centre post, continuous weather seal and exposed metal surround.
    for suffix,mat,margin,h in [(' frame','trim',.012,.009),
                                (' seal','ink',.022,.016),('','glass',.042,.023)]:
        grid=[]
        for v in span(margin,1-margin,16):
            corner=max(0,.135-min(v,1-v))**2*1.7
            grid.extend(front(u,v,h) for u in span(margin+corner,1-margin-corner,24))
        mesh('Front windshield'+suffix,grid,grid_faces(17,25,False,False),mat,'windshield')
    def side(name,p,r=.095):
        # Smooth rows at constant height keep the pointed upper corners
        # of the two separate eyebrow lights clear of the side panes.
        for suffix,mat,margin,h in [(' frame','trim',0,.01),
                                   (' seal','ink',.018,.016),('','glass',.047,.023)]:
            grid=[]
            for v in span(margin,1-margin,20):
                pad=max(0,r-min(v,1-v))**2/(2*r)
                for u in span(margin+pad,1-margin-pad,24):
                    a,b=[(1-v)*p[i][0]+v*p[3-i][0] for i in (0,1)]
                    z,w=[(1-v)*p[i][1]+v*p[3-i][1] for i in (0,1)]
                    grid.append(surface(a+(b-a)*u,z+dz+(w-z)*u,h))
            mesh(name+suffix,grid,grid_faces(21,25,False,False),mat,'cockpit')
    side('Sliding side window',[(2.196,4.096),(3.042,3.99),(3.17,4.617),(2.775,4.617)])
    side('Aft quarter window',[(3.084,3.987),(3.737,4.082),(3.639,4.563),(3.21,4.614)])
    side('Eyebrow pane',[(2.754,4.698),(3.022,4.698),(3.037,4.892),(2.887,4.87)],.155)
    side('Eyebrow pane',[(3.07,4.698),(3.479,4.678),(3.257,4.891),(3.09,4.902)],.155)
    wiper(f)
    pitot(f,1.74,3.329+dz)

class Gear(QuadTruck):
    tie_offset=.23
    reach=.62
    tilt=9
    bar_scale=.951
    wheel=staticmethod(wheel)
    main_pair=(.376,.337)
    nose_pair=(.272,.268)
    nose_hinge=2.68
    split=.645
    partition=(.267,2.092,3.169)
    outer=4.042
    base=1.366
    slope=.267
    crown=3.003
    roof_h=3.54
kit=Gear()
NOSE=(2.329,5.97,.531)
MAIN=(MID-1.391,MID+1.391,kit.outer)

def leading(w,tag,edges):
    for n,(a,b,total) in enumerate(edges):
        ends=span(a,b,total)
        for i,(u,v) in enumerate(zip(ends,ends[1:])):
            k=f'krueger_{tag}_{n}_{i}'
            u+=.052
            v-=.052
            p,q=[w.point(y,.016,-1,-.044) for y in (u,v)]
            d.joint(k,p,q-p,rad(121),'slats','wing',
                probe=w.point((u+v)/2,.117,-1),want=d.DOWN)
            skin=[[w.point(y,t,-1,z) for z,s in [(-.029,1),(-.058,-1)] for t in span(.016,.129,14)[::s]]
                  for y in span(u,v,7)]
            strip('Krueger leaf',skin,'control','wing',k,True,True)

def rounded(w,f,start,end,sweep,frac):
    rows=[]
    for t in span(0,1,29):
        y=start+(end-start)*sin(t*pi/2)
        a=w.le(start)+sweep*t
        c=(w.te(start)-w.le(start))*(1-frac*t*t)
        rows.append([P(a+x*c,f*y,w.height(y)+m*max(.001,d.naca(x,.092)*c))
                for m in (1,-1) for x in span(0,1,23)[::m]])
    strip('Rolled wingtip',rows,'white','wingtip',None,True,True)
    oval('Wing light',rows[15 if end-start<.2 else 17][6],(.14,.047,.052),'red' if f>0 else 'green','wingtip')

class Wing:
    stroke=(-.602,0,-.063)
    def geometry(self):
        # The short wing was not a clipped Intercontinental. Its
        # inboard trailing edge is farther forward and lacks the aft kink.
        glove=.235 if K=='b701b' else 0
        def le(y):
            station=13.65+S+.803*y-glove*max(0,(7.12-y)/5.92)
            # Cut back the buried root inside the short centre section
            # for the forward hold's internal sliding-door track.
            return max(12.76,station) if SHORT else station
        te=lambda y:26.39+S+.068*y+.409*max(0,y-7.12)
        if SHORT:te=lambda y:25.53+S+.139*y+.325*max(0,y-7.12)
        h=lambda y:2.634+.115*y
        tc=lambda y:.134-.00211*y
        self.spans=[(3.112,5.353),(5.449,7.052),(7.189,9.32),(9.483,11.731),(11.817,14.294),(14.398,16.915)]
        flaps=[(2.552,7.061,.915,(5.347,)),(9.405,16.936,.805,(10.597,13.887,16.205))]
        tip=21.56 if LATE else TIP-.19
        if SHORT:
            self.spans=self.spans[:4]+[(11.81,13.557),(13.678,15.149)]
            flaps=[(2.552,7.061,.917,(5.347,)),(9.405,15.212,.805,(10.597,13.887))]
        return le,te,h,tc,2.552,7.12,tip,None,[],flaps,[(7.216,9.28),(15.334 if SHORT else 17.112,tip-.12)]
    def cut(self,ob):
        panels.open_wheel_bay(ob,*MAIN,kit.crown+.052)
        if ob.name.startswith(('Wing torsion','Root trailing')):
            panels.open_wheel_bay(ob,*MAIN[:2],1.867,kit.roof_h)
    def finish(self,w,f,tag):
        cove(w,self.geometry()[9],.036)
        wing_lines(w,18.91 if SHORT else 20.83,[4.9,7.13,9.95,12.3,15.05,17.53])
        if LOAD:
            leading(w,tag,[(2.855,8.582,3),(10.053,14.336,3),(15.911,21.404,4)])
        elif FAN:
            leading(w,tag,[(5.612,6.822,1) if SHORT else (7.281,8.582,1),(10.053,13.32 if SHORT else 14.336,3),
                           (14.94 if SHORT else 15.911,TIP-.815,4)])
        else:
            leading(w,tag,[(10.053,13.32 if SHORT else 14.336,2)])
        if LATE:rounded(w,f,21.56,TIP,.997,.512)
        else:rounded(w,f,TIP-.19,TIP,.207,.083)

def narrow_nozzle(loc,rev,shell,tag):
    # Suppressor flutes and reverser leaves, with no fan-duct sliding ring.
    conway=K=='b704'
    small=K=='b701'
    count=8 if small else 12
    radius=.407 if small else .476
    end=4.541 if small else 4.915
    rev('Jet barrel',[(1.452,.673 if small else .727),(2.512,.637 if small else .707),
        (3.517,radius+.142),(3.718,radius+.086),(3.719,radius-.05)],'white')
    rev('Turbine cone',[(3.571,radius-.05),(3.889,.221),(end-.071,.046)],'ink')
    def mixer(t,a):
        r=radius+.043-.087*t+t*t*(.071 if conway else .091)*cos(count*a)
        return loc(3.713+t*(end-3.713),r*sin(a),r*cos(a))
    strip('Fluted suppressor',[[mixer(t,a) for a in span(0,tau,count*12)[:-1]]
          for t in span(0,1,23)],'steel','engine',None,True)
    for sign in (-1,1):
        key='jet_deflector_'+tag+str(sign)
        mid=90*(1-sign)
        joint(key,loc(end+.12,0,.019*sign),(0,1,0),rad(-sign*56),'reverse','engine')
        shell('Ejector bucket',[(3.746,radius+.141),(4.034,radius+.137),
               (end-.041,radius+.103)],mid-87,mid+87,'trim',key)

def engine(f,side,i):
    tag=side+str(i)
    x,y,z=(16.906,9.54,1.82) if i==0 else (21.389,15.37,2.398)
    if SHORT:
        x,y,z=(15.424,8.52,1.736) if i==0 else (19.201,14.238,2.332)
    if FAN:
        loc,rev,shell=front(P(x,y*f,z),tag,38,.645,.716,.839,.826,1.438,'white',False)
    else:
        profile={'b701':(28,.484,.544,.681,.674),'b704':(35,.526,.614,.763,.726)}.get(K,(32,.523,.591,.742,.728))
        loc,rev,shell=front(P(x,y*f,z),tag,*profile,1.438,'white',False)
        narrow_nozzle(loc,rev,shell,tag)
    cowl_marks(loc,rev,.839 if FAN else profile[3],tag)
    if FAN:fan_duct(loc,rev,shell,tag)
    pylon(loc,f,i)

def fan_duct(loc,rev,shell,tag):
    rev('Fan duct',[(1.453,.753),(1.913,.689),(2.101,.661),(2.667,.619),(3.611,.588),
        (4.039,.554),(4.067,.484),(3.936,.437),(3.833,.124)],'trim')
    for x0 in span(1.469,1.862,8):
        rev('Fan cascade',[(x0,.748),(x0+.018,.762)],'steel')
    cowl=[(1.455,.822),(1.991,.794),(2.127,.765)]
    shell('Bypass crown',cowl,-16,16,'white')
    slide('sleeve_'+tag,'reverse','engine',(-.414,0,0))
    shell('Fan reverse ring',cowl,16.6,343.4,'white','sleeve_'+tag,n=76)
    rev('Gas generator',[(2.612,.644),(2.734,.647),(3.874,.599),(4.037,.555)],'steel')
    rev('Hot nozzle',[(3.988,.448),(4.742,.353),(4.759,.294),(4.519,.246),(4.458,.003)],'ink')
    for sign in (-1,1):
        k='clamshell_'+tag+str(sign)
        mid=90*(1-sign)
        joint(k,loc(4.983,0,.022*sign),(0,1,0),rad(-sign*57),'reverse','engine')
        shell('Core reverser',[(4.078,.554),(4.283,.533),(4.951,.444)],mid-86,mid+86,'trim',k)

def pylon(loc,f,i):
    foil('Pylon',[(loc(1.641,0,.557 if K=="b701" else .684),1.604),(loc(1.796,0,1.226),2.193),
                 (loc(3.34,0,1.726),3.41),(loc(4.761,0,2.115),2.698)],
        (-1,0,0),(0,1,0),'white','engine',tc=.121)
    if not (f==1 and i==1) and (not SHORT or i==0):
        d.revolve('Cabin air scoop',loc(.037,0,.887),[(.454,.009),(.204,.11),(0,.119),
            (.014,.143),(.613,.158),(1.572,.15),(2.453,.051)],'steel','engine')

def build():
    with setup(L,HULL,NOSE,MAIN,N,MID,6.73,.556,.374,2.391,kit.roof_h):
        barrel=Barrel()
        fairing([(u+S,r,z,h) for u,r,z,h in [(14.82 if SHORT else 13.942,1.06,2.7,.169),(16.745,1.923,2.616,.869),(21.336,2.421,2.596,1.253),
            (25.059,2.514,2.641,1.302),(26.241,2.315,2.621,.861),(27.458,1.361,2.639,.251)]])
        for f,tag in air.SIDES:
            # D6-58322 §2.7. RH galley doors are smaller and forward
            # of their LH counterparts at the aft station.
            x=5.03 if f>0 else 7.59
            rear=36.20 if LATE else 36.22
            y=(rear if f>0 else 34.92)+S
            width,height=(.86,1.829) if f>0 else (.61,1.22)
            sill=3.142 if f>0 else 3.252
            doors=[(name,s-width/2,s+width/2,sill,sill+height)
                   for name,s in [('forward',x),('aft',y)]]
            if LOAD and f>0:
                doors.append(('cargo_main',8.97,12.37,3.147,5.457))
                load_floor(8.84,12.48,3.13)
                loading_bay(8.97,12.37,3.13)
            if f<0:
                step=-2.54 if SHORT else 0
                doors+=[('cargo_fwd',10.16,11.38,1.764,3.034),
                        ('cargo_aft',28.23+step,29.45+step,1.772,3.016),
                        ('lower_hold',32.30+step,33.06+step,1.943,2.833)]
            pressure(f,tag,44.35+D,doors,[(*NOSE,3.818),(*MAIN[:2],0,kit.roof_h)],-49,
                     partial(loading_door,sliding=True),barrel)
            cockpit(f)
            paint(K,doors,f,tag,4.171,38.34+D)
            if LOAD and f>0:
                row(6.006,8.541,6,4.171,f)
                hatch_ports(8.97,12.37,4.171,6)
                row(12.718,18.044,11,4.171,f)
            else:
                if f<0:row(5.973,6.984,3,4.171,f)
                row(x+.918,18.034+S,(24 if f>0 else 19)-(4 if SHORT else 0),4.171,f,.131,.185)
            row(18.562+S,20.69+S,5,4.171,f,.131,.185)
            if LOAD:
                row(21.227,26.603,11,4.171,f)
                surround(27.14,3.159,.373,1.374,f)
                window(27.14,4.171,f)
                row(27.691,y-.906,15 if f>0 else 13,4.171,f)
            else:row(21.222+S,y-.906,27 if f>0 else 25,4.171,f,.131,.185)
            for s in (18.562+S,20.69+S):surround(s,3.36,.302,1.143,f)
            air.wing(f,tag,Wing())
            for i in range(2):engine(f,tag,i)
        gear(kit,.142)
        span_h=(6.605 if FAN else 5.99) if SHORT else 6.97
        tail((5.523,12.80,36.523+D,42.886+D,42.861+D,45.437+D),
            (37.716+D,42.773+D,44.006+D,L,span_h,.107,4.978,1.684))
        if not LOAD:
            low=1.63 if K=='b704' else 2.212
            foil('Ventral keel',[(P(36.418+D,0,low),1.185),(P(35.817+D,0,2.376),3.063),
                 (P(35.04+D,0,3.088),4.425)],(-1,0,0),(0,1,0),'white','vstab',tc=.039)
        foil('Dorsal fairing',[(P(33.877+D,0,5.561),5.491),(P(36.33+D,0,5.978),2.836),
            (P(37.836+D,0,6.894),1.998)],(-1,0,0),(0,1,0),'navy','vstab',tc=.056)
        rod('HF aerial',P(43.56+D,0,12.758),P(45.92+D,0,12.758),.034,'steel','vstab')
        detailing(kit,False)
        anchors=dict(windshield=P(2.2,.941,4.46),cockpit=P(3.43,1.39,4.151),fuselage=P(9.47,1.84,3.596),
            wing=P(24.47+S,11.884,4.363),wingtip=P(13.65+S+.803*TIP+.52,TIP-.09,2.634+.115*TIP),gear=P(MID,3.365,.556),
            engine=P(16.102,8.52,2.14) if SHORT else P(17.621,9.54,2.226),hstab=P(43.266+D,4.892,5.516),vstab=P(41.025+D,0,9.65))
    save(K,'Boeing 707-'+TYPES[K],anchors,4,6.467,.556,9,revision=3,
        extra=dict(DECK,slats=('克魯格襟翼','Krueger flaps','クルーガーフラップ')))
if __name__=='__main__':build()
