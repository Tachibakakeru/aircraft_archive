"""Hardware for the classic fleet. Coordinates in metres, local X forward."""
from airframe_parts import *
import math
import build_e195e2_blender as jets

def cabin_pane(station,side,angle,hw,hh,corner=.39,offset=.010):
    """Project the seal and the glazing separately onto the loft, even aft of the taper."""
    if 'ink' not in d.M:d.M['ink']=c.material('Window gasket',(.084,.108,.125),.10)
    def project(s,z,depth):
        h=c.profile(jets.HULL,s)[2]
        return jets.shell(s,angle+math.degrees(math.asin(z/h)),side,depth)
    pane('Passenger window',project,[(station-hw,-hh),(station+hw,-hh),
        (station+hw,hh),(station-hw,hh)],'fuselage',radius=corner,off=offset)

def wheel(name,centre,key,r,w):
    x,y,z=centre
    def ring(label,profile,mat):
        strip(label,[[Vector((x+r*m*cos(t),y+w*a,z+r*m*sin(t)))
              for t in span(0,tau,56)[:-1]] for a,m in profile],mat,'gear',key,True)
    profile=[(-.45,.45),(-.495,.66),(-.46,.84),(-.37,.959),(-.31,.99)]
    for u in (-.239,-.08,.08,.239):profile.extend([(u-.021,1),(u-.014,.977),(u+.014,.977),(u+.021,1)])
    ring(name+' tyre',profile+[(.31,.99),(.37,.959),(.46,.84),(.495,.66),(.45,.45)],'rubber')
    ring('Wheel rim',[(-.484,.25),(-.484,.48),(.484,.48),(.484,.25),(-.484,.25)],'steel')
    sign=1 if y>d.RIG[key]['pivot'][1] else -1
    rod('Wheel bearing',(x,y+sign*.438*w,z),(x,y+sign*.499*w,z),.26*r,'control','gear',key,24)
    for i in range(10):
        a=tau*i/10
        p=Vector((x+.367*r*cos(a),y+sign*.484*w,z+.367*r*sin(a)))
        rod('Vent',p,p+Vector((0,sign*.004,0)),r*.054,'dark','gear',key,9)

def set_pivot(key,delta):
    rig=d.RIG[key]
    pivot=rig['object']
    pivot.location+=Vector(delta)
    rig['pivot']=tuple(pivot.location)
    bpy.context.view_layer.update()
    for ob in pivot.children:ob.matrix_parent_inverse=pivot.matrix_world.inverted()

def hardware(nose=True, trailing=None, steering_links=False):
    for key in d.RIG:
        if nose and key.startswith('nose_door'):
            set_pivot(key,(0,0,-.046 if 'leg' in key else -.156 if '_fwd' not in key else -.116))
        if key.startswith('well_arc'):
            # Short virtual hinge path under the fixed shoulder.
            ng='nose_door_L' in d.RIG
            set_pivot(key,(.042,0,-.034 if ng else -.40))
            d.RIG[key].update(travel=(1.36,0,-.10) if ng else (1.54,0,-.44),angle=.52)
            if not ng:
                # Relieve the leading corner against the E-Jet wing-root jamb.
                for ob in d.RIG[key]['object'].children:
                    for v in ob.data.vertices:
                        if v.co.x>jets.X(jets.MAIN[0]+.114):
                            v.co.x=jets.X(jets.MAIN[0]+.114)+.35*(v.co.x-jets.X(jets.MAIN[0]+.114))
        if nose and key.startswith('nose_door_fwd'):
            d.RIG[key]['travel']=(0,0,-.04)
        if key.startswith('main_door_leg') and 'well_arc_L' in d.RIG:
            set_pivot(key,(0,0,-.046))

    # Keep the radius of the links within the tyre shoulders.
    for key,r in list(d.RIG.items()):
        if not key.startswith('gear_') or key=='gear_center':continue
        tag=key[5:]
        axle=d.RIG.get('bogie_'+tag) or d.RIG.get('wheel_'+tag)
        if not axle:continue
        a,b=Vector(r['pivot']),Vector(axle['pivot'])
        if trailing and tag in ('L','R'):
            # Split trailing-link axle sits well aft of the shock absorber.
            b+=Vector(trailing)
        h=(a-b).length
        u=Vector((min(.165,h*.072),0,0))
        for t in (.32,.4,.49,.56):
            rod('Oleo collar',a.lerp(b,t),a.lerp(b,t+.017),u.x*1.35,'steel','gear',key,20)
        if steering_links and tag=='nose':
            # The upper oleo ends at 1.72 m. Keep both scissor clevises
            # on the turning lower sleeve, aft of the fixed lamp bridge.
            for t in (.711,.867):
                rod('Steering clevis',a.lerp(b,t),a.lerp(b,t+.018),.126,'steel','gear','steer_nose',20)
                rod('Torque link',a.lerp(b,t+.009)-u*.58,a.lerp(b,.793)-u*1.49,.024,'control','gear','steer_nose')
            for side in (-1,1):
                tube('Steering hose',[a.lerp(b,t)+Vector((-.081,side*y,0)) for t,y in
                     ((.32,.121),(.453,.169),(.551,.119))],.009,'dark','gear',key)
            continue
        bend=a.lerp(b,.665)+u*1.86
        for end in (.56,.78):rod('Torque link',a.lerp(b,end),bend,.203*u.x,'control','gear',key)
        for side in [-1,1]:
            tube('Brake line',[a.lerp(b,t)+Vector((u.x*dx,side*u.x*(.2 if 'bogie_'+tag not in d.RIG else .66),0)) for t,dx in
                 ((.22,.9),(.46,1.33),(.6,1.26),(.69,1.38),(.83,.63))],u.x*.063,'dark','gear',key)
        if tag=='nose':
            mid=a.lerp(b,.49)
            rod('Taxi light',mid+u,mid+u*1.5,.62*u.x,'dark','gear',key)
            rod('Taxi lens',mid+u*1.5,mid+u*1.56,.52*u.x,'white','gear',key)
        if 'bogie_'+tag in d.RIG:
            key='bogie_'+tag
            for side in (-1,1):
                end=Vector(d.RIG['wheel_'+tag+'_front']['pivot'])
                v=Vector((0,side*u.x*1.29,.015))
                rod('Brake reaction link',end+v,b*2-end+v,.19*u.x,'steel','gear',key)
                tube('Brake hose',[end+v,end+v+u*.1+Vector((0,0,.16)),b+v+Vector((0,0,.1)),b*2-end+v],.014,'dark','gear',key)

def plumbing(pos,length,radial):
    x,y,z=pos
    for i,(u,r) in enumerate([(.51,1.15),(.88,1.149),(1.24,1.143),(1.54,1.135)]):
        d.revolve('Fan case strap',pos,[(u*length,radial*(r-.018)),(u*length,radial*(r+.012)),
            ((u+.028)*length,radial*(r+.012)),((u+.028)*length,radial*(r-.018))],'steel','engine',sides=48)
    for sign in (-1,1):
        def at(u,a,r=1.179):
            return Vector((x-u*length,y+sign*radial*r*sin(a),z+radial*r*cos(a)))
        for j,a in enumerate([1.18,1.27,1.69,2.12,2.19]):
            tube('Accessory line',[at(.48,a),at(.83,a),at(1.03,a+.13),at(1.48,a+.13)],radial*.012,'control' if j%2 else 'steel','engine')
        for a in (1.54,1.93):
            rod('Oil filter',at(.69,a,1.163),at(1.025,a,1.163),.066*radial,'dark','engine',None,18)
            rod('Oil filter cap',at(1.025,a,1.163),at(1.059,a,1.163),.065*radial,'steel','engine',None,18)

def interior(key,s,w,z,h,side,cargo=False,inward=False,stairs=False):
    # Match the inner liner fitted by opening_door. Only the aperture and
    # its immediately visible galley/hold are modelled, not an entire cabin.
    def line(name,u,v,r,mat,k=None):
        rod(name,Vector((jets.X(u[0]),u[1]*side,u[2])),Vector((jets.X(v[0]),v[1]*side,v[2])),r,mat,'fuselage',k)
    def skin(t,b):
        radius,c0,height=c.profile(jets.HULL,t)
        return radius*math.sqrt(max(.001,1-((b-c0)/height)**2))
    mid=s+w/2
    # The jamb follows the cross section from the lip back to the liner.
    for t in (s,s+w):
        strip('Entry reveal '+key,[[Vector((jets.X(t),side*y,b)) for y in (.324,skin(t,b)-.021)]
              for b in span(z,z+h,19)],'trim','fuselage')
    for b in (z,z+h):
        strip('Entry deck '+key,[[Vector((jets.X(t),side*y,b)) for y in (.324,skin(t,b)-.021)]
              for t in span(s,s+w,10)],'dark' if cargo else 'trim','fuselage')
    if cargo:
        for t in span(s+.074,s+w-.074,max(4,int(w/.145))):
            line('Hold roller',(t,.334,z+.025),(t,skin(t,z+.025)-.115,z+.025),.021,'steel')
        for t in span(s+.08,s+w-.08,5):
            line('Cargo web',(t,.359,z+.06),(t,.359,z+h-.078),.013,'control')
        for a in (.17,.49,.8):
            line('Tie down',(s+.04,.38,z+h*a),(s+w-.04,.38,z+h*a),.011,'trim')
        return
    if not stairs:
        zp=z+h*.668
        y=skin(mid,zp)
        for radius,mat,delta in [(.102,'trim',.012),(.082,'glass',.019)]:
            vs=[]
            for a in span(0,tau,32)[:-1]:
                u=mid+radius*cos(a);b=zp+1.36*radius*sin(a)
                vs.append((jets.X(u),side*(skin(u,b)+delta),b))
            mesh('Door observation port',vs,[tuple(range(32))],mat,'fuselage',key)
        line('Interior release',(mid-.13,y-.06,zp),(mid+.13,y-.06,zp),.014,'control',key)
    for t in (s+.07,s+w-.07):
        line('Grip',(t,.51,z+.43),(t,.51,z+h-.31),.019,'steel')
        for b in (z+.43,z+h-.31):line('Grip post',(t,.33,b),(t,.51,b),.014,'steel')
    for b in (.17,.36,.56,.76):
        line('Galley pull',(s+.15,.358,z+h*b),(s+w-.15,.358,z+h*b),.018,'steel')
    line('Threshold',(s+.04,.56,z+.018),(s+w-.04,.56,z+.018),.017,'control')
    line('Entry light',(s+.08,.49,z+h-.057),(s+w-.08,.49,z+h-.057),.038,'white')

def door(hull,*args,**kwargs):
    jets.opening_door(hull,*args,**kwargs)
    interior(*args,**kwargs)

def label():
    for ob in d.OBJECTS:ob['modelLabel']=True

def plug(key,a,w,z,h):
    for ob in d.OBJECTS:
        if ob.get('joint')==key:
            ob['slide']=(0,-.21,0)
            ob['slideEnd']=.19
        elif ob.name.startswith(('Tie down','Cargo web','Inner liner '+key,'Hold roller','Entry reveal '+key,'Entry deck '+key)):
            if ob.data.vertices[0].co.x>jets.X(a-.1):continue
            for v in ob.data.vertices:
                if v.co.y<.63:v.co.y-=.82
                if ob.name.startswith(('Hold roller','Entry deck')) and v.co.z<z+.1:v.co.z-=.052
    set_pivot(key,(0,-.226,-.084))
    d.RIG[key].update(angle=rad(-78),motion=[(0,0),(.19,0),(1,1)])
