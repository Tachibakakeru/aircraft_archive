"""Counter-rotating AV-90 and SV-27, front and rear on separate shafts.

Blade profiles and twist are reconstructed from reference views. Rotation
speed is for legibility in the viewer. No texture or OEM CAD is required.
"""
from airframe_parts import *


def rotor(P,s,y,z,tag,aft=False,sv=False):
    # The aft row uses the opposite twist and pitch axis. On the SV-27
    # the rear row has fewer blades and more clearance between the cuffs.
    direction=-1 if aft else 1
    count=(6 if aft else 8) if sv else 4
    radius=2.25 if sv else 3.1
    size=.408 if sv else .481
    center=P(s,y,z)
    k='prop_'+tag+('b' if aft else 'a')
    spin(k,center,(direction,0,0),300 if sv else 240,'engine')
    shell=[(-.334,.954),(-.19,.99),(0,1),(.28,1),(.412,.997)] if aft else [
        (-1.057,.015),(-1.028,.239),(-.969,.473),(-.812,.718),(-.567,.857),
        (-.234,.961),(-.018,1),(.262,.994),(.497,.956)]
    # The two spinner shells meet at an axial bearing behind the front row.
    rings=[(u*(.768 if sv else 1),v*size) for u,v in shell]
    if aft:rings[0]=(-(.9 if sv else .908)+(.4 if sv else .519),rings[0][1])
    def sleeve(name,rings,mat):
        strip(name,[[P(s+u,y+r*cos(a),z+r*sin(a)) for a in span(0,tau,44)[:-1]]
              for u,r in rings],mat,'engine',k,True,True)
    sleeve('Spinner',rings,'control' if sv else 'alloy')
    if not aft:
        sleeve('Nose cap',[(u,r+.008) for u,r in rings[:4]],'chrome' if sv else 'steel')
    sleeve('Pitch labyrinth',[(rings[-1][0]-.033,size),(rings[-1][0]-.005,size)],'chrome')
    for n in range(count):
        theta=tau*n/count+pi/2+(pi/count if aft else 0)
        axis=Vector((0,cos(theta),sin(theta)))
        across=Vector((0,-sin(theta),cos(theta)))*direction
        leaf=k+'_'+str(n)
        bearing='beta_'+leaf if sv else leaf
        if sv:
            joint(bearing,center,axis,rad(40*direction),'reverse','engine',k)
        joint(leaf,center,axis,rad(-direction*(39 if sv else 44)),'pitch','engine',bearing if sv else k)
        rod('Cuff',center+axis*(size-.061),center+axis*(size+.096),
            .103 if sv else .128,'steel','engine',bearing,20)
        def profile(t):
            chord,twist,sweep=c.profile(
                 [(0,.151,54,0),(.091,.255,49,-.016),(.27,.328,40,-.015),(.55,.344,32,.012),
                  (.77,.314,26,.099),(.917,.231,22,.206),(.98,.156,20,.287),(1,.02,19,.315)] if sv else
                 [(0,.212,52,0),(.112,.307,43,-.024),(.314,.354,34,-.046),(.667,.311,24,-.059),
                  (.928,.213,18,-.051),(.989,.158,16,-.033),(1,.026,15,-.021)],t)
            ang=rad(twist)
            points=[]
            for u in span(0,tau,24)[:-1]:
                f=.5-.5*cos(u)
                h=d.naca(f,.167-.096*t)*(1 if u<pi else -1)
                dx=chord*((f-.5)*sin(ang)+h*cos(ang))
                v=chord*((f-.5)*cos(ang)-h*sin(ang))+sweep
                dist=size+.055+(radius-size-.055)*t
                points.append(center+axis*math.sqrt(dist*dist-v*v)+across*v+Vector((dx,0,0)))
            return points
        for u,v,mat in [(0,.924,'blue' if sv else 'blade'),(.924,1,'gold' if sv else 'steel')]:
            strip('Airfoil' if not u else 'Tip paint',[profile(t) for t in span(u,v,22 if not u else 9)],
                  mat,'engine',leaf,True,True)
