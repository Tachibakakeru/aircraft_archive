"""An-22A and An-70 tail units, in metres from the nose.

See fleet44_references.json for the full operator drawing and photographed
variants. Chords, hinge lines, fillets and tip shapes are visual matches.
The two An-70 elevator limits are absolute; the aft hinge supplies the delta.
"""
from math import pi, sin, cos, radians as rad
from mathutils import Vector
from airframe_parts import d, span, joint, strip, oval


def tail_unit(aircraft):
    an70 = aircraft == 'an70'
    assert aircraft in ('an22', 'an70')
    length = 40.65 if an70 else 57.84
    def pos(s, y, z):
        return Vector((length*.5-s, y, z))

    def skin(name, foil, a, b, lo, hi, color, part, key=None, ends='--', n=10):
        # Section paths are independent at each hinge. An aft control has a
        # rounded leading edge that turns in the concave lip of the fixed skin.
        # A leading-edge device uses the same construction facing backwards.
        def loop(v):
            p, chord, thickness, up = foil(v)
            def pt(f, z):
                return p + Vector((-f*chord,0,0)) + z*up
            def radius(f):
                return max(.003, chord*d.naca(f,thickness))
            def cap(f, end, sign):
                r = radius(f)
                sense = 1 if end in ('s','S') else -1
                trim = .58 if end.isupper() else 0
                if trim:
                    r = (r+.009)/cos(trim)
                return [pt(f+sense*r*sin(t)/chord,sign*r*cos(t))
                        for t in span(trim,pi-trim,18)[1:-1]]
            def lip(f):
                return (radius(f)+.009)*sin(.58)/cos(.58)/chord
            a0=lo+(lip(lo) if ends[0].isupper() else 0)
            a1=hi-(lip(hi) if ends[1].isupper() else 0)
            fs=[a0+(a1-a0)*(.5-.5*cos(t)) for t in span(0,pi,23)]
            z=[radius(f) for f in fs]
            if ends[0].isupper():z[0]=radius(lo)+.009
            if ends[1].isupper():z[-1]=radius(hi)+.009
            row=[pt(f,h) for f,h in zip(fs,z)]
            if ends[1]!='-':row+=cap(hi,ends[1],1)
            row+=[pt(f,-h) for f,h in zip(fs[::-1],z[::-1])]
            if ends[0]!='-':row+=cap(lo,ends[0],-1)
            return row
        strip(name,[loop(u) for u in span(a,b,n)],color,part,key,True,True)

    def hinge(key, foil, a, b, f, deg, channel, parent=None, low=None):
        def pivot(v):
            p,c,_,_ = foil(v)
            return p - Vector((f*c,0,0))
        p = pivot(a)
        motion = [(-1,-low/deg),(0,0),(1,1)] if low else None
        yaw = channel=='rudder'
        probe = p + Vector((1 if channel=='slats' else -1,0,0))
        want = (0,-1,0) if yaw else (0,0,-1 if channel=='slats' else 1)
        joint(key,p,pivot(b)-p,rad(deg),channel,'vstab' if yaw else 'hstab',
              parent,probe=probe,want=want,motion=motion)

    for side,tag in [(1,'L'),(-1,'R')]:
        up=Vector((0,0,1))
        def horizontal(y):
            t=y/halfspan
            if an70:
                lead,te,h = 32.46+3.61*t,38.04+1.35*t,6.46+.51*t
            else:
                lead,te,h = 49.18+2.58*t,55.86-.49*t,7.73+.115*t
            # The last few cm wrap around a rounded end rib.
            if y>tip:
                q=(y-tip)/(halfspan-tip)
                cut=1-(max(.002,1-q*q))**.5
                lead,te=lead+cut*.39,te-cut*.19
            return pos(lead,side*y,h),te-lead,.118-.036*t,up
        halfspan,root,tip=(8.76,2.24,8.18) if an70 else (11.24,2.143,10.51)
        skin('Stabilizer centre',horizontal,1.39 if an70 else 0,root,0,1,'white','hstab')
        skin('Stabilizer cap',horizontal,tip,halfspan,0,1,'red','hstab',n=23)
        if an70:
            # Inboard and outboard panels share a straight hinge line.
            skin('Stabilizer spar',horizontal,root,tip,.178,.615,'white','hstab',ends='SR')
            hinge('tail_slat_'+tag,horizontal,root,tip,.178,19,'slats')
            skin('Tail slat',horizontal,root+.038,tip-.022,0,.178,'white','hstab',
                 'tail_slat_'+tag,'-s')
            for j,(lo,hi) in enumerate(((root+.048,5.10),(5.13,tip-.055))):
                key='elevator_'+tag+str(j)
                hinge(key,horizontal,lo,hi,.615,28,'elevators',low=20)
                hinge(key+'_aft',horizontal,lo,hi,.829,22,'elevators',key,low=20)
                skin('Forward elevator',horizontal,lo,hi,.615,.829,'white','hstab',key,'rR')
                skin('Aft elevator',horizontal,lo+.018,hi-.018,.829,1,'white','hstab',key+'_aft','r-')
        else:
            # Fixed tailplane carries through both fins. Provide a cutout
            # for each rudder above and below the stabilizer.
            skin('Twin fin saddle',horizontal,6.45,7.53,0,1,'white','hstab')
            for j,(lo,hi) in enumerate(((root,6.45),(7.53,tip))):
                key='elevator_'+tag+str(j)
                skin('Stabilizer spar',horizontal,lo,hi,0,.68,'white','hstab',ends='-R')
                hinge(key,horizontal,lo,hi,.68,24,'elevators')
                skin('Elevator',horizontal,lo+.033,hi-.033,.68,1,'white','hstab',key,'r-')

    normal=Vector((0,1,0))
    if an70:
        def fin(z):
            t=(z-6.77)/9.24
            edge=26.84+9.07*t - 3.2*(max(0,1-t/.243)**3)
            aft=39.13+1.126*t
            return pos(edge,0,z),aft-edge,.094-.015*t,normal
        skin('Blue dorsal fillet',fin,6.77,9.06,0,1,'blue','vstab',n=22)
        skin('Dorsal fin',fin,9.06,16.01,0,.665,'blue','vstab',ends='-R',n=22)
        oval('Fin tip fairing',pos(37.64,0,16.12),(2.99,.27,.28),'white','vstab')
        skin('Fin tip root',fin,16.01,16.137,0,1,'blue','vstab',n=4)
        for j,(lo,hi) in enumerate(((9.154,11.36),(11.402,13.716),(13.758,15.786))):
            key='rudder_C'+str(j)
            hinge(key,fin,lo,hi,.665,20,'rudder')
            hinge(key+'_aft',fin,lo,hi,.841,13,'rudder',key)
            skin('Forward rudder',fin,lo,hi,.665,.841,'blue','vstab',key,'rR')
            skin('Aft rudder',fin,lo+.018,hi-.018,.841,1,'blue','vstab',key+'_aft','r-')
        return pos(35.68,0,13.2),pos(36.41,4.6,6.73)

    for side,tag in [(1,'L'),(-1,'R')]:
        def twin(z):
            t=(z-3.678)/8.486
            lead=48.95+.706*t
            aft=54.045-.758*t
            return pos(lead,6.978*side,z),aft-lead,.094-.012*t,normal
        skin('Twin fin centre',twin,7.27,8.26,0,1,'white','vstab')
        for j,(lo,hi) in enumerate(((3.678,7.27),(8.26,12.164))):
            key='rudder_'+tag+str(j)
            skin('Twin fin',twin,lo,hi,0,.647,'white','vstab',ends='-R',n=18)
            hinge(key,twin,lo,hi,.647,24,'rudder')
            skin('Rudder',twin,lo+.055,hi-.055,.647,1,'white','vstab',key,'r-')
        # UR-09307 in service with Antonov Airlines. The flash follows
        # the outer face of each rudder and breaks at the hinge line.
        def painted(f,z,lift=.011):
            p,c,tc,_=twin(z)
            return p+Vector((-f*c,side*(max(.003,c*d.naca(f,tc))+lift),0))
        for low,high,parent in [(.15,.626,None),(.655,.991,key)]:
            for mat,top,h in [('navy',2.087,.963),('gold',.972,.647)]:
                strip('Tail flash',[[painted(f,8.347+(top-h*v)*((f-.15)/.85)**1.69)
                        for v in span(0,1,5)] for f in span(low,high,46)],mat,'vstab',parent)
        def roundel(u,v,h=.014):
            return painted(.365+u*.195*side,10.633+v*.816,h)
        for mat,r,h in [('navy',1,.014),('azure',.925,.02),('navy',.824,.025)]:
            strip('Tail medallion',[[roundel(s*cos(t),s*sin(t),h) for t in span(0,2*pi,51)[:-1]]
                  for s in span(.001,r,10)],mat,'vstab',None,True)
        for a,b in [((-.848,-.153),(.848,-.153)),((-.39,-.64),(0,.804)),((0,.804),(.39,-.64))]:
            strip('Tail monogram',[[roundel(a[0]+(b[0]-a[0])*t+u*(b[1]-a[1]),
                  a[1]+(b[1]-a[1])*t-u*(b[0]-a[0]),.033) for u in (-.039,.039)]
                  for t in span(0,1,16)],'white','vstab')
        # Full-length attachment rib tapering into a rounded fairing.
        # The former ellipsoids left daylight at both ends of the fin.
        for name,level,sgn,reach,depth,extra in [
                ('Lower tip',3.678,-1,.243,.286,.109),
                ('Endplate upper cap',12.164,1,.279,.376,.729)]:
            root,chord,_,_=twin(level)
            def cap_row(t):
                center=root+Vector((-chord*.5,0,sgn*depth*t))
                radii=max(.0001,1-((t-.27)/.73)**2)**.5
                return [center+Vector(((chord*.5+extra)*(1-.61*(1-radii))*cos(a),
                        reach*radii*sin(a),0)) for a in span(0,2*pi,68)[:-1]]
            strip(name,[cap_row(t) for t in [-.023,0,.08,.18,.27]+
                  [.27+.73*sin(t) for t in span(0,pi/2,14)[1:]]],
                  'white','vstab',None,True,True)
    return pos(50.83,6.978,10.88),pos(51.8,4.76,7.78)
