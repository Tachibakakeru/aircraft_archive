"""Shared metric five-blade transport details and v2 demo sequencing."""
from airframe_parts import *

def braked_wheel(name,point,key,r,w,cap=.031):
    x,y,z=point
    rings=[(.414,-.456),(.603,-.51),(.783,-.491),(.933,-.404),(.984,-.314)]
    for t in (-.246,-.094,.094,.246):
        rings.extend([(.999,t-.022),(.977,t-.012),(.977,t+.012),(.999,t+.022)])
    rings+= [(1,0.31),(.948,.408),(.816,.492),(.645,.513),(.414,.46)]
    strip(name+' tyre',[[Vector((x+r*m*cos(t),y+w*dy,z+r*m*sin(t))) for t in span(0,tau,44)[:-1]]
          for m,dy in rings],'rubber','gear',key,True)
    rod(name+' hub',Vector((x,y-w*.518,z)),Vector((x,y+w*.518,z)),r*.457,'steel','gear',key,32)
    for sign in (-1,1):
        a=Vector((x,y+sign*w*.509,z))
        rod('Flange',a,a+Vector((0,sign*.012,0)),.474*r,'control','gear',key,36)

        for t in span(0,tau,10)[:-1]:
            p=a+Vector((r*.354*cos(t),sign*.013,r*.354*sin(t)))
            rod('Brake vent',p,p+Vector((0,.004*sign,0)),.056*r,'ink','gear',key,n=10)
        rod('Axle cap',a,a+Vector((0,sign*cap,0)),r*.194,'steel','gear',key,24)


def propeller(P,s,y,z,n,tag,sign,r,spinner):
    center=P(s,y,z)
    key='prop_'+tag
    spin(key,center,(sign,0,0),248,'engine')
    strip('Spinner',[[P(s-spinner*cos(a),y+r*.148*sin(a)*cos(t),z+r*.148*sin(a)*sin(t))
           for t in span(0,tau,40)[:-1]] for a in span(.018,pi/2,16)],'steel','engine',key,True,True)
    for i in range(n):
        theta=tau*i/n+pi*.5
        dy,dz=cos(theta),sin(theta)
        blade=key+'_'+str(i)
        axis=(0,dy,dz)
        parent='beta_'+blade
        joint(parent,center,axis,rad(-31*sign),'reverse','engine',key)
        rod('Pitch bearing',center+Vector(axis)*r*.122,center+Vector(axis)*r*.18,.035*r,'silver','engine',parent)
        joint(blade,center,axis,rad(46*sign),'pitch','engine',parent)
        def blade_section(t):
            sweep=.051*t**3
            width=(.036+.055*sin(t*pi))*(1-.56*t**4)
            beta=sign*rad(45-t*32)
            row=[]
            for q in span(0,tau,14)[:-1]:
                dx=width*(cos(q)*sin(beta)+.164*sin(q)*cos(beta))
                tang=width*(cos(q)*cos(beta)-.164*sin(q)*sin(beta))+sign*sweep
                row.append(P(s+r*dx,y+r*(dy*t-tang*dz),z+r*(dz*t+tang*dy)))
            return row
        for x,endp,mat in ((.112,.926,'smoke'),(.926,.949,'white'),(.949,.968,'ink'),(.968,1,'white')):
            strip('Twisted blade',[blade_section(t) for t in span(x,endp,13 if x<.5 else 3)],mat,'engine',blade,True,True)

def linear_gear_motion(obj):
    """Preserve the viewer's piecewise timing for parent and child hinges."""
    for layer in obj.animation_data.action.layers:
        for animation_strip in layer.strips:
            for bag in animation_strip.channelbags:
                for curve in bag.fcurves:
                    for k in curve.keyframe_points:
                        k.interpolation='LINEAR'
                    curve.update()


def animate(precise_slides=False):
    bpy.context.scene.render.fps=60
    for key,r in d.RIG.items():
        ch=r['channel']
        obj=r['object']
        obj.animation_data_clear()
        if 'rpm' in r:
            # Finish on an integer number of turns for doors within the swept disc.
            stop=r['parkTurns']*60/r['rpm'] if 'parkTurns' in r else 1.76
            track=[(0,0),(.36,.14),(1.82,1.6),(2.3,stop),(5,stop)]
        elif ch=='gear':
            steps=r['motion']
            track=steps+[(2.26-t,v) for t,v in reversed(steps)]
        elif ch=='steer':
            # Centre the fork throughout retraction and extension; demonstrate
            # steering on the ground only, after the 2.26 s downlock.
            track=[(0,0),(2.30,0),(2.63,.85),(3.04,-.85),(3.43,0),(5,0)]
        elif ch=='cargo_aft' and r.get('motion') and r['motion'][0][0]<0:
            # An-26: on the ground first lower the ramp, close it fully,
            # then run the separate forward slide and return to neutral.
            pos=[(t,v) for t,v in r['motion'] if t>=0]
            neg=[(-t,v) for t,v in reversed(r['motion']) if t<=0]
            track=[(0,0)]+[(2.45+.46*t,v) for t,v in pos]+[(3.45-.46*t,v) for t,v in reversed(pos)]
            track+=[(3.58+.64*t,v) for t,v in neg]+[(5-.64*t,v) for t,v in reversed(neg)]
        elif ch in ('cabin_doors','cargo_aft','cargo_fwd','cargo_mid','cargo_bulk','stairs','nose_hatch','engine_access','fan_cowl','crew_door','service_door','lower_hold','canopy'):
            steps=r.get('motion',[(0,0),(1,1)])
            track=[(0,0)]+[(3.24+.74*t,v) for t,v in steps]+[(5-.74*t,v) for t,v in reversed(steps)]
        elif ch=='reverse':
            track=[(0,0),(2.32,0),(2.69,1),(2.84,1),(3.19,0)]
        elif ch=='wheels':
            track=[(0,0),(.76,.68),(2.26,1)]
        else:
            track=[(0,0),(.82,1),(1.6,-1 if ch in ('ailerons','elevators','rudder','trim') else .61),(2.24,0)]
        # Asymmetric stops use the same per-side angular response as the viewer.
        if ch=='steer' and key.startswith('body_steer_'):
            # Steering dead band of the 747 body trucks, after downlock.
            track=[(0,0),(2.30,0),(2.41,0),(2.63,.79),(2.7667,0),(2.9033,0),(3.04,-.79),(3.30,0),(3.43,0),(5,0)]
        elif ch!='cargo_aft' and r.get('motion') and r['motion'][0][0] < 0:
            pos=[(t,x) for t,x in r['motion'] if t>=0]
            neg=[(-t,x) for t,x in reversed(r['motion']) if t<=0]
            track=[(.78*t,x) for t,x in pos]+[(1.2-.3*t,x) for t,x in reversed(pos)]
            track+=[(1.2+.34*t,x) for t,x in neg[1:]]+[(2.24-.55*t,x) for t,x in reversed(neg)]
        c.keyframe_joint(r,track)
        if 'travel' in r:
            for t,value in track:
                obj.location=Vector(r['pivot'])+Vector(r['travel'])*value
                # Gear and two-way cargo motions share fractional frames with
                # their parent hinges. Rounding a translating jack to the
                # next frame can collapse consecutive keys into one.
                precise=precise_slides or ch=='gear' or (ch=='cargo_aft' and r.get('motion') and r['motion'][0][0]<0)
                obj.keyframe_insert('location',frame=1+60*t if precise else round(1+60*t))
        # keyframe_insert may still create Bezier F-curves despite the
        # preference. Unequal key counts on a leg and its actuator then
        # desynchronise the stroke. Keep their shared motion table linear.
        if ch=='gear' or (ch=='cargo_aft' and r.get('motion') and r['motion'][0][0]<0):
            linear_gear_motion(obj)
    return 301
