"""Build the original SKY ARCHIVE C-5M in metres. See models/blender/README.md."""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import airliner_detail as hardware
import galaxy457
import build_dreamlifter_blender as d
from export_blender_glb import export as export_glb

ID = sys.argv[-1] if sys.argv[-1] in ('c5a','c5b','c5c') else 'c5m'
SCM = ID == 'c5c'
CLASSIC = ID in ('c5a','c5b')
c = d.c
LENGTH, SPAN, HEIGHT = 75.3, 67.89, 19.84
DROP = 1.45
d.LENGTH = LENGTH
c.SCALE = 12 / LENGTH
X, rad, mesh, joint = d.X, d.rad, d.mesh, d.joint
UP, DOWN = d.UP, d.DOWN

# Station aft of nose, half breadth, bottom, crown. The tailplane overhangs the tailcone.
STATIONS = [(0,.04,5.22,5.30),(.5,.92,4.38,6.10),(1.6,1.83,3.55,6.78),
            (3.4,2.65,2.83,7.62),(5.5,3.12,2.38,8.60),(8.8,3.52,2.16,9.72),
            (13,3.61,2.1,10.03),(28,3.65,2.1,10.03),(46,3.65,2.10,9.95),
            (51,3.60,2.16,9.86),(56,3.40,2.80,9.73),(61,2.83,4.35,9.46),
            (65,1.90,5.75,9.05),(68.5,.86,6.87,8.38),(70.28,.045,7.55,7.67)]


def skin(s, a, offset=0):
    width, bottom, top = c.profile(STATIONS, s)
    def power(x):
        return math.copysign(abs(x)**.86, x)
    y=(width+offset)*power(math.cos(a))
    z=(bottom+top)/2+((top-bottom)/2+offset)*power(math.sin(a))
    # Lower lobe is relieved beside the wheel wells. Both ribs are inside
    # the side blisters, leaving the load floor continuous between them.
    if 27.5<s<43.5 and z<5:
        mix=min(1,(s-27.5)/2,(43.5-s)/2,(5-z)/.66)
        y=math.copysign(abs(y)-mix*max(0,abs(y)-2.657),y)
    if z<4.8:
        z-=max(0,min(1,(s-10.5)/2,(20-s)/2))*.616*max(0,1-(y/2.9)**4)
        y*=1+min(1,(4.8-z)*.65)*.174
        if 29<s<42 and z<4.55:y=math.copysign(min(abs(y),2.657),y)
    return Vector((X(s),y,z))


def shell(name, start, end, a0, a1, mat, part, hinge=None, rings=36, arcs=40):
    verts = []
    for j in range(rings+1):
        for i in range(arcs+1):
            a = rad(a0+(a1-a0)*i/arcs)
            s0 = start(a) if callable(start) else start
            s1 = end(a) if callable(end) else end
            verts.append(skin(s0+(s1-s0)*j/rings, a))
    faces=d.grid_faces(rings+1,arcs+1,False,False)
    return mesh(name, verts, faces,mat,part,hinge)


def cargo_floor(name, s0, s1, width, z0, z1, hinge=None):
    pts = [(X(s),y,z) for s,z,sign in [(s0,z0,-1),(s1,z1,-1),(s1,z1,1),(s0,z0,1)]
           for y in [sign*width]]
    d.extrude(name,pts,(0,0,.104),'deck','fuselage',hinge)
    for y in (-.78*width,-.31*width,.31*width,.78*width):
        c.rod(name+' roller track',(X(s0),y,z0+.113),(X(s1),y,z1+.113),.032,
              d.M['steel'],'fuselage',hinge,8)


def heritage_shell(name, start, end, lo, hi, joint=None, rings=32):
    # Split the skin at the actual paint boundary. No duplicated shell through
    # the door aperture. The sections on the visor and rear petals travel with them.
    cuts=[lo]+[a for a in (0,2,178,180) if lo<a<hi]+[hi]
    for a,b in zip(cuts,cuts[1:]):
        mid=(a+b)/2
        mat='porcelain' if 2<mid<178 else 'ink' if 0<mid<180 else 'skin'
        shell(name+' '+mat,start,end,a,b,mat,'fuselage',joint,rings,max(1,round((b-a)/3.75)))


def stencil(label,text,size,point,part,material):
    curve=bpy.data.curves.new(label,'FONT')
    curve.body=text
    curve.size=size
    curve.align_x='CENTER'
    ob=bpy.data.objects.new('Paint layout',curve)
    bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.update()
    layout=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    layout.calc_loop_triangles()
    mesh(label,[point(v.co.x,v.co.y) for v in layout.vertices],
         [tuple(t.vertices) for t in layout.loop_triangles],material,part,smooth=False)
    bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.meshes.remove(layout)
    bpy.data.curves.remove(curve)


def airlift_details(fin):
    early=ID=='c5a'
    # Both examples have the T-tail leading-edge fairing. Keep it below
    # the moving stabilizer and clear of the upper rudder.
    c.loft('Fin head fairing',[(X(s),r,z,r*.83) for s,z,r in
           [(58.50,18.58,.025),(59.27,18.56,.26),(60.61,18.54,.37),(62.12,18.53,.19)]],
           d.M['porcelain' if early else 'skin'],'vstab',sides=24)
    for side in (-1,1):
        def mark(x,y,offset=.034):
            z=13.62+y
            f=(60.72+x*side-fin.le(z))/(fin.te(z)-fin.le(z))
            return fin.point(z,f,side,side*offset)
        def band(name,lo,hi,x0,x1,mat,lift):
            pts=[mark(x,y,lift) for y in (lo,hi) for x in [x0+(x1-x0)*j/16 for j in range(17)]]
            mesh(name,pts,d.grid_faces(2,17,False,False),mat,'vstab')
        if early:
            band('MAC tail band',-.15,.59,-2.86,2.86,'ink',.025)
            stencil('MAC command','MAC',.74,lambda x,y:mark(x,y-.055,.052),'vstab','porcelain')
        else:
            band('Travis band',-.09,.55,-2.90,2.90,'insignia',.026)
            stencil('Travis base','TRAVIS',.57,lambda x,y:mark(x,y+.025,.055),'vstab','porcelain')
            stencil('AMC command','AMC',.58,lambda x,y:mark(x,y+.82),'vstab','ink')
        stencil('Serial number','90014' if early else '60024',.65,lambda x,y:mark(x,y-.86),'vstab','ink')
        def title(x,y):
            s=16.0+x*side
            _,b,t=c.profile(STATIONS,s)
            z=(5.25 if early else 6.75)+y
            p=skin(s,math.asin(math.copysign(abs((2*z-t-b)/(t-b))**(1/.86),z-(b+t)/2)),.032)
            p.y*=side
            return p
        stencil('USAF titles','U.S. AIR FORCE',.69,title,'fuselage','ink')
        # Small rescue panel visible on the museum example below the cheatline.
        if early:
            pts=[title(side*x,y) for x,y in [(-6.9,.12),(-6.73,.35),(-6.12,.35),(-6.12,-.09),(-6.73,-.09)]]
            mesh('Rescue marker',pts,[tuple(range(5))],'rescue','fuselage')
        # Paired troop compartment windows just aft of the wing.
        for s in (44.8,45.4):
            for r,mat,lift in ((.23,'edge',.035),(.168,'glass',.053)):
                rim=[]
                for j in range(24):
                    a=math.tau*j/24
                    p=skin(s+r*math.cos(a),rad(33)+.31*r*math.sin(a),lift)
                    rim.append((p.x,p.y*side,p.z))
                mesh('Troop port '+mat,rim,[tuple(range(24))],mat,'fuselage')
    # Observed dorsal blade on 86-0024. Do not infer a type-wide fit.
    if not early:
        z=skin(44.1,math.pi/2).z
        verts=[(X(44.1+x),sign*.036,z+dz) for sign in (-1,1)
               for x,dz in [(0,-.06),(.08,.34),(.23,.34),(.37,-.06)]]
        mesh('Dorsal aerial',verts,d.grid_faces(2,4),'edge','fuselage',smooth=False)


def fuselage():
    # The visor joint follows a slanted seam under the fixed flight deck.
    def seam(a):
        return 8.25-4.25*math.sin(a)
    # Virtual centre approximates the guided rise of the visor over the fixed flight deck.
    joint('visor',(X(14.2),0,16.32),(0,1,0),rad(-43),'loading','fuselage',
          motion=[(0,0),(.08,0),(.62,1),(1,1)])
    shell('Radome',0,1.52,-90,270,'radome','fuselage','visor',12,64)
    if ID=='c5a':
        heritage_shell('Hinged nose visor',1.52,seam,-90,270,'visor',22)
    else:
        shell('Hinged nose visor',1.52,seam,-90,270,'skin','fuselage','visor',22,64)
    visor_guides()
    if ID=='c5a':
        heritage_shell('Forward fuselage',seam,12.65,0,360)
    else:
        shell('Forward fuselage',seam,12.65,0,360,'skin','fuselage',rings=32,arcs=96)
    if ID=='c5a':
        heritage_shell('Centre fuselage',17.65,51,0,360,rings=110)
    else:
        shell('Centre fuselage',17.65,51,0,360,'skin','fuselage',rings=110,arcs=96)
    bay_band('nose',12.65,17.65,skin,96,(66,69,72,75,78))
    # Space Cargo Modified: high split line instead of a troop compartment.
    split=28 if SCM else 8
    shell('Aft crown',51,70.28,split,180-split,'porcelain' if ID=='c5a' else 'skin','fuselage')
    for tag,side,a0,a1 in [('L',1,-90,split),('R',-1,180-split,270)]:
        p = skin(51,rad(a1 if side==1 else a0))
        q = skin(66,rad(a1 if side==1 else a0))
        h = 'aft_petal_'+tag
        joint(h,p,q-p,rad(95),'loading','fuselage',probe=skin(57,rad(-65 if side==1 else 245)),
              want=(0,side,0),motion=[(0,0),(.12,0),(.59,1),(1,1)])
        if ID=='c5a':
            heritage_shell('Aft clamshell '+tag,51.015,70.28,a0,a1,h,36)
        else:
            shell('Aft clamshell '+tag,51.015,70.28,a0,a1,'skin','fuselage',h)
    cargo_floor('Main cargo deck',11.69,50.83,2.49,2.9,2.9)
    for s in range(18,51,3):
        for side in (-1,1):
            c.rod('Hold frame',(X(s),side*2.80,2.91),(X(s),side*3.17,6.85),.055,
                  d.M['steel'],'fuselage',sides=8)
    # Restraint rails, roller drums, stanchions and sidewall quilt modules.
    for side in (-1,1):
        def line(label,a,b,r,mat='steel'):
            def at(pt):
                s,y,z=pt
                return X(s),side*y,z
            c.rod(label,at(a),at(b),r,d.M[mat],'fuselage',sides=12)
        for z in (3.12,4.02,5.94,7.19):
            line('Cargo side longeron',(14.5,2.60,z),(50.72,2.60,z),.048)
        for i in range(35):
            s=15+i
            for y in (.772,1.942):
                line('Transfer roller',(s,y-.123,3.02),(s,y+.123,3.02),.061,'edge')
                line('Roller bearing',(s,y-.145,3.02),(s,y+.145,3.02),.031,'dark')
            line('Pallet stop',(s,2.33,2.95),(s+.32,2.33,2.95),.058,'edge')
            if i%2==0:
                line('Liner rib',(s,2.60,3.12),(s,2.60,7.16),.044)
                line('Sill warning stripe',(s,2.45,2.959),(s+.86,2.45,2.959),.026,'edge')
                line('Hold light',(s,2.55,7.13),(s+1.04,2.55,7.13),.066,'lamp')
                if SCM and s>=22:
                    line('High bay rib',(s,2.6,7.15),(s,1.78,9.16),.055)
                elif not SCM or s<20:
                    line('Deck bracket',(s,2.6,7.15),(s,2.0,7.57),.06)
    cargo_floor('Upper deck floor',8.1,21 if SCM else 50.8,2.12,7.60,7.60)
    for h,s,end,top,angle in [('forward_ramp',11.53,10.82,7.12,99.57),('aft_ramp',50.969,57,4.37,-23.59)]:
        joint(h,(X(s),0,2.9),(0,1,0),rad(angle),'loading','fuselage',
              motion=[(0,0),(.60,0),(1,1)])
        cargo_floor(h,s,end,2.216,2.90,top,h)
    pivot=Vector((X(57),0,4.37))
    tip=pivot+Matrix.Rotation(rad(63),3,'Y')@Vector((-2,0,.49))
    joint('aft_pressure_door',pivot,(0,1,0),rad(-63),'loading','fuselage','aft_ramp',
          motion=[(0,0),(.74,0),(1,1)])
    cargo_floor('Pressure door ramp extension',57.061,LENGTH/2-tip.x,2.19,pivot.z+.118,tip.z,'aft_pressure_door')
    galaxy457.cargo(ID,skin)
    # Individual flush panes fan out from the centre-post onto the flight deck sides.
    for side in (-1,1):
        for i,(a,b) in enumerate([(65,89),(45,64),(30,44),(22,29)]):
            verts=[]
            for j in range(6):
                for k in range(6):
                    f=k/5
                    theta=a+(b-a)*f
                    station=5.05+3.35*(1-math.sin(rad(theta)))+1.45*(1-math.sin(rad(theta)))**2
                    s=station+(1.10+.36*math.cos(rad(theta)))*j/5
                    p=skin(s,rad(theta),.040)
                    verts.append((p.x,side*p.y,p.z))
            mesh('Cockpit pane '+str(i),verts,d.grid_faces(6,6,False,False),'glass','windshield')
            for row in (verts[:6],verts[-6:],verts[::6],verts[5::6]):
                galaxy457.line('Windshield gasket',row,.021,'dark',part='windshield')
            if i==0:
                glass=[Vector(verts[n])+Vector((.012,side*.019,.047)) for n in (4,9,14,19,24)]
                galaxy457.line('Wiper blade',glass,.026,'dark',part='windshield')
                galaxy457.rod('Wiper arm',verts[1],glass[2],.021,'steel',part='windshield')
        # Outline the hinged visor along its actual model seam.
        last=None
        for deg in range(-90,91,4):
            a=rad(deg)
            p=skin(seam(a),a,.01)
            p.y*=side
            if last is not None:
                c.rod('Visor seal',last,p,.024,d.M['radome'],'fuselage','visor',6)
            last=p
        for s in (12,14.1) if SCM or CLASSIC else (12,14.1,42,44.2,46.4,48.6,50.8):
            verts=[skin(s+ds,rad(a),.018) for ds,a in [(-.18,34),(.18,34),(.18,39),(-.18,39)]]
            mesh('Upper deck port',[(p.x,p.y*side,p.z) for p in verts],[(0,1,2,3)],'glass','cockpit')


def visor_guides():
    # Telescoping side stays keep a visible connection throughout the guided lift.
    r=d.RIG['visor']
    pv=Vector(r['pivot'])
    for side in (-1,1):
        pin=skin(6.59,rad(14),.085)
        pin.y=4.012*side
        c.rod('Visor pin',(pin.x,side*3.015,pin.z),pin,.087,d.M['edge'],'fuselage','visor')
        base=Vector((X(14.91),side*4.012,6.25))
        direction=(pin-base).normalized()
        neutral=math.atan2(direction.z,direction.x)
        for inner in (False,True):
            name=f'visor_guide_{side}_'+('piston' if inner else 'barrel')
            samples=[]
            for i in range(21):
                t=i/20
                v=min(1,max(0,(t-.08)/(.62-.08)))
                angle=r['angle']*v
                at=pv+Matrix.Rotation(angle,3,'Y')@(pin-pv)
                delta=at-base
                correction=neutral-math.atan2(delta.z,delta.x)
                samples.append((t,correction-angle if inner else correction))
            total=samples[-1][1]
            joint(name,pin if inner else base,(0,1,0),total,'loading','fuselage',
                  parent='visor' if inner else None,motion=[(t,v/total) for t,v in samples])
            a,b=(pin-8.233*direction,pin) if inner else (base,base+7.63*direction)
            c.rod(name,a,b,.085 if inner else .14,d.M['steel' if inner else 'dark'],'fuselage',name)


def markings(side):
    # Wrap lettering from Blender's built-in font onto both sides of the airframe.
    font=bpy.data.curves.new('Fuselage stencil','FONT')
    font.body='U.S. AIR FORCE'
    font.size=.51
    font.align_x='CENTER'
    ob=bpy.data.objects.new('Stencil layout',font)
    bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.update()
    layout=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    verts=[]
    for v in layout.vertices:
        station=15.35+v.co.x*side
        _,bottom,top=c.profile(STATIONS,station)
        level=(6.94+v.co.y-(top+bottom)/2)/((top-bottom)/2)
        p=skin(station,math.asin(math.copysign(abs(level)**(1/.86),level)),.024)
        verts.append((p.x,p.y*side,p.z))
    layout.calc_loop_triangles()
    mesh('Low visibility USAF titles',verts,[tuple(t.vertices) for t in layout.loop_triangles],
         'dark','fuselage',smooth=False)
    bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.meshes.remove(layout)
    bpy.data.curves.remove(font)


def knuckle(w,name,f):
    # Round the leading nose about its local pivot. Recess the corners;
    # a square cut into a cambered profile would force them into the fixed spar.
    ob=d.BY_NAME[name]
    for v in ob.data.vertices:
        u=abs(v.co.dot(w.span_axis))
        a=w.point(u,f)
        dep=abs((v.co-a).dot(w.up))
        x=a.x-v.co.x
        if x<dep*.64+.016:
            v.co.x=a.x-dep*.64-.016
    ob.data.update()


def wing(side):
    tag='L' if side==1 else 'R'
    # Swept high wing, with anhedral towards the tip.
    w=d.Surface(lambda u:24.8+.574*u,lambda u:40.5+.23*u,
                lambda u:9.28-.066*u,lambda u:.128-.05*u/(SPAN/2),(0,1,0),UP,side)
    w.solid('Centre box '+tag,[0,3.73],0,1,'skin','wing')
    w.spoiler_box('Main box '+tag,[3.73,10,20,30,32.9],.131,.698,'skin',
                  [(4+i*3.6,7.5+i*3.6) for i in range(6)],.53,.69)
    tip=w.solid('Rounded tip '+tag,[32.9+.012,33.23,33.56,33.73,33.83,33.902,SPAN/2],0,1,'skin','wingtip',nf=24)
    for pt in tip.data.vertices:
        t=max(0,(abs(pt.co.y)-33.23)/(SPAN/2-33.23))
        amp=1-math.sqrt(max(0,1-.999*t*t))
        pt.co.x+=amp*(w.point(abs(pt.co.y),.45).x-pt.co.x)*.214
        pt.co.z+=amp*(w.height(abs(pt.co.y))-pt.co.z)*.865
    # Fixed leading-edge cuffs carry the two pylons. Leave clearance for the
    # swept slat hinge as well as the static width of each pylon.
    for centre in (10.35,20.95):
        w.solid('Pylon cuff '+tag,[centre-.64,centre+.64],0,.13,'skin','wing')
    for i,(u,v) in enumerate([(3.925,6.60),(6.63,9.64),(11.20,15.50),(15.53,20.24),
                              (21.80,25.45),(25.48,29.30),(29.33,32.88)]):
        h=f'slat_{tag}{i+1}'
        p,q=w.point(u,.13),w.point(v,.13)
        joint(h,p,q-p,rad(16),'slats','wing',probe=w.point(u,0),want=DOWN)
        ob=w.solid(h,[u,v],0,.13,'slat','wing',h)
        ob['slide']=(.40,0,-.16)
    for i,(u,v,channel) in enumerate([(3.91,9.94,'flaps'),(10.107,12.951,'ailerons'),
                                       (13.101,19.959,'flaps'),(20.097,25.761,'flaps'),
                                       (25.894,32.829,'ailerons')]):
        want=DOWN if channel=='flaps' or side==1 else UP
        w.hinged(f'{channel}_{tag}{i}',u,v,.70,rad(40 if channel=='flaps' else 21),
                 channel,'wing','control',want,(-.82,0,-.18) if channel=='flaps' else None)
        if channel=='ailerons':knuckle(w,f'{channel}_{tag}{i}',.70)
    for i,(u,v) in enumerate(w.spoiler_spans):
        w.spoiler(f'spoiler_{tag}{i}',u,v,.53,.69,48)
    for u,flap in [(6.3,0),(15,2),(21.8,3),(25.1,3)]:
        hinge=f'flaps_{tag}{flap}'
        chord=w.te(u)-w.le(u)
        split=w.point(u,.70,-1)-Vector((0,0,.31))
        nose=split+Vector((.18*chord,0,.12))
        fore=.18*chord
        d.revolve('Flap track fixed '+tag,nose,
                  [(0,.018),(.29*fore,.14),(.7*fore,.205),(fore-.08,.195)],
                  'skin','wing',sides=24,caps=True)
        # Identical rotation AND translation to its flap, with the tail skin
        # below the lower airfoil throughout the Fowler travel.
        tail=d.revolve('Flap track aft '+tag,split,
                       [(0,.19),(.11*chord,.21),(.28*chord,.13),(.37*chord,.018)],
                       'skin','wing',hinge,sides=24,caps=True)
        tail['slide']=d.BY_NAME[hinge]['slide'][:]
        attach=w.point(u,.76,-1)
        link=c.rod('Track carriage '+tag,attach,split-Vector((.06*chord,0,0)),.08,
                   d.M['steel'],'wing',hinge)
        link['slide']=tail['slide'][:]
        track_guide(tag,u,hinge,split)
    tail=d.Surface(lambda u:59.3+.65*u,lambda u:68.65+.497*u,
                   lambda u:19.44-.024*u,lambda u:.082,(0,1,0),UP,side)
    trim='stabilizer_trim_'+tag
    joint(trim,tail.point(0,.52),(0,1,0),rad(5),'trim','hstab')
    tail.solid('T-tail stabilizer '+tag,[0,6,13.38],0,.689,'skin','hstab',trim)
    for i,(u,v) in enumerate([(1.245,5.916),(6.084,13.38)]):
        tail.hinged(f'elevator_{tag}{i}',u,v,.69,rad(22),'elevators','hstab','control',UP,parent=trim)
        knuckle(tail,f'elevator_{tag}{i}',.69)


def track_guide(tag,u,hinge,split):
    """Guide exposed in the slot between the fixed nose and travelling housing."""
    rig=d.RIG[hinge]
    pivot=Vector(rig['pivot'])
    slide=Vector(d.BY_NAME[hinge]['slide'])
    mount=split+Vector((.52,0,.04))
    pickup=split-Vector((.36,0,0))
    directions=[]
    for i in range(21):
        t=i/20
        rot=Matrix.Rotation(t*rig['angle'],3,rig['axis'])
        directions.append(pivot+rot@(pickup-pivot+t*slide)-mount)
    neutral=directions[0].normalized()
    axis=neutral.cross(directions[-1]).normalized()
    turns=[math.atan2(axis.dot(neutral.cross(v)),neutral.dot(v)) for v in directions]
    name=f'track_guide_{tag}{u:g}'
    joint(name,mount,axis,turns[-1],'flaps','wing',
          motion=[(i/20,a/turns[-1]) for i,a in enumerate(turns)])
    reach=max(v.length for v in directions)+.04
    c.rod('Flap guide rail '+tag,mount,mount+neutral*reach,.063,d.M['steel'],'wing',name)


def fin():
    f=d.Surface(lambda z:53.3+.62*(z-8),lambda z:67.75+.12*(z-8),
                lambda z:0,lambda z:.075,(0,0,1),(0,1,0))
    f.solid('Swept vertical stabilizer',[8,10,15,19.84],0,.718,'porcelain' if ID=='c5a' else 'skin','vstab')
    if CLASSIC:
        airlift_details(f)
    for i,(lo,hi) in enumerate([(9.266,14.275),(14.344,18.632)]):
        f.hinged('rudder_'+str(i),lo,hi,.72,rad(24),'rudder','vstab','control',(0,1,0))
        knuckle(f,'rudder_'+str(i),.72)


def engine(side,u,tag):
    le=24.8+.574*u
    z=9.28-.066*u-2.43
    x,y=X(le-4.05),side*u
    ctr=(x,y,z)
    def ring(name,profile,mat,hinge=None):
        return d.revolve(name+' '+tag,ctr,profile,mat,'engine',hinge,sides=48)
    if ID!='c5m':
        # TF39: reduced-radius first rotor ahead of the full fan. The
        # annular guide vanes around the half-stage stay fixed.
        ring('TF39 inlet lip',[(.12,1.245),(0,1.277),(.03,1.409),(.24,1.455),(.993,1.474)],'skin')
        ring('TF39 duct',[(.12,1.245),(.48,1.23),(1.12,1.215)],'dark')
    else:
        ring('Rounded inlet',[(.02,1.22),(0,1.28),(.09,1.39),(.40,1.46),(.993,1.474)],'skin')
        ring('Inlet liner',[(.02,1.22),(.2,1.19),(.91,1.18)],'edge')
    d.fan_cowl(ctr,tag,'CF6-80C2' if ID=='c5m' else 'TF39-GE-1C')
    galaxy457.accessories(x,y,z,tag,ID=='c5m')
    hardware.plumbing((x-.66,y,z),.927,1.163)
    ring('Cascade vanes',[(2.16,1.37),(3.32,1.34)],'dark')
    for i in range(9):
        t=2.22+i*.11
        ring('Cascade ring',[(t,1.36),(t+.035,1.378)],'steel')
    h='reverser_'+tag
    joint(h,ctr,(1,0,0),0,'reverse','engine')
    if ID!='c5m':
        sleeve=ring('TF39 fan reverser',[(2.165,1.477),(2.78,1.427),(3.40,1.396),(3.53,1.312)],'skin',h)
        sleeve['slide']=(-.77,0,0)
        ring('TF39 inner nozzle',[(3.43,1.015),(4.42,.88),(5.37,.795),(5.4,.70)],'steel')
        ring('TF39 exhaust plug',[(4.9,.69),(5.7,.46),(6.23,.07)],'dark')
        ring('Fan backing',[(1.14,1.23),(1.17,.08)],'dark')
        ring('TF39 guide ring',[(.205,.749),(.201,.773),(.648,.79)],'edge')
        for i in range(36):
            a=math.tau*i/36
            c.rod('Fixed inlet vane',(x-.287,y+.77*math.cos(a),z+.77*math.sin(a)),
                  (x-.399,y+1.23*math.cos(a+.045),z+1.23*math.sin(a+.045)),.031,d.M['steel'],'engine',sides=5)
        h=c.rotor('TF39_fan_'+tag,ctr,37)
        ring('TF39 spinner',[(.57,.26),(.20,.209),(.105,.086),(.084,.018)],'edge',h)
        for label,offset,r,n in [('half stage',.39,.73,22),('full fan',.88,1.19,38)]:
            c.rotor_blades('TF39 '+label+' '+tag,ctr,
                [(offset,.194,-.046),(offset-.12,r,.03),(offset+.07,r,.131),(offset+.12,.195,.036)],
                n,.021,d.M['steel'],h)
    else:
        sleeve=ring('Translating reverser sleeve',[(2.165,1.477),(3.2,1.45),(4.45,1.24),(4.48,1.18)],'skin',h)
        sleeve['slide']=(-.93,0,0)
        ring('Core exhaust',[(3.5,.92),(4.8,.84),(5.6,.67),(5.65,.59)],'steel')
        ring('Tail cone',[(5.05,.60),(5.7,.52),(6.55,.055)],'dark')
        ring('Fan backing',[(.94,1.18),(.95,.23)],'dark')
        h=c.rotor('CF6_fan_'+tag,ctr,37)
        ring('Conical spinner',[(.92,.32),(.64,.27),(.43,.13),(.39,.018)],'edge',h)
        c.rotor_blades('CF6 swept fan blades '+tag,ctr,
                       [(.79,.29,-.10),(.63,1.15,.08),(.77,1.15,.18),(.91,.29,.06)],
                       38,.032,d.M['steel'],h)
    d.extrude('Streamlined pylon '+tag,[(x-dx,y,z+dz) for dx,dz in
              [(1.2,1.38),(3.6,2.41),(7.6,2.60),(7.1,1.88),(5.53,.85),(5.397,1.41),(4.78,1.50),(2.112,1.519),(1.959,1.38)]],
              (0,.43,0),'skin','engine')


def wheelset(tag, x, y, parent, nose):
    r=.63
    steer=parent
    if nose or tag.endswith('rear'):
        steer='steer_'+tag
        joint(steer,(x,y,r),(0,0,1),rad(42 if nose else -14),'steer','gear',parent)
    truck=steer
    if not nose:
        truck='turn_truck_'+tag
        joint(truck,(x,y,r),(0,0,1),rad(-90 if y>0 else 90),'gear','gear',steer,
              motion=[(0,0),(.10,0),(.40,1),(1,1)])
        c.rod(tag+' steering knuckle',(x,y,r),(x,y,r+.29),.19,d.M['steel'],'gear',steer)
    # The six-wheel truck has TWO axles; the aft axle carries two duals.
    axles = [(0,(-.796,-.388,.388,.796))] if nose else [
        (.81,(-.56,.56)),(-.81,(-.91,-.41,.41,.91))]
    for i,(dx,stations) in enumerate(axles):
        c.rod(tag+' axle',(x+dx,y+min(stations),r),(x+dx,y+max(stations),r),
              .135,d.M['steel'],'gear',truck)
        h=f'wheel_axle_{tag}{i}'
        joint(h,(x+dx,y,r),(0,1,0),math.tau,'wheels','gear',truck)
        for dy in stations:
            hardware.wheel(tag,(x+dx,y+dy,r),h,r,.308 if nose else .40)
            if not nose:
                galaxy457.brakes(tag,x+dx,y+dy,r,h,1 if dy>0 else -1)
            # Hub holes make rotation visible without tyre markings.
            for k in range(5):
                a=k*math.tau/5
                xx,zz=x+dx+.19*math.cos(a),r+.19*math.sin(a)
                c.rod('Hub recess',(xx,y+dy-(.151 if nose else .20),zz),(xx,y+dy+(.151 if nose else .20),zz),
                      .044,d.M['dark'],'gear',h,8)
    if not nose:
        c.rod('Truck beam '+tag,(x-.82,y,r),(x+.82,y,r),.17,d.M['steel'],'gear',truck)


def gear(s,y,tag,nose=False):
    x=X(s)
    h='retract_'+tag
    axis=(0,1,0) if nose else (1,0,0)
    ang=90 if nose else 0
    mount=2.20 if nose else 2.12
    joint(h,(x,y,mount),axis,rad(ang),'gear','gear',
          motion=[(0,0),(.39 if not nose else .18,0),(.84,1),(1,1)])
    if not nose:
        # The crosshead lifts the rotated truck into the sponson.
        d.RIG[h]['travel']=(0,0,2.98)
    if nose:
        # Keep each section of the kneeling leg below the floor during loading.
        c.rod('Nose fork',(x,y,.64),(x,y,1.179),.116,d.M['steel'],'gear',h,24)
        for i,(a,b,stroke) in enumerate([(1.14,1.677,.343),(1.626,2.219,.845)]):
            sleeve='kneeling_sleeve_'+str(i)
            joint(sleeve,(x,y,a),(1,0,0),0,'loading','gear',h)
            d.RIG[sleeve]['travel']=(0,0,-stroke)
            c.rod('Nose telescope',(x,y,a),(x,y,b),.144+i*.031,d.M['steel'],'gear',sleeve,28)
            for z in (a,):
                c.rod('Gland ring',(x,y,z),(x,y,z+.054),.154+i*.03,d.M['edge'],'gear',sleeve)
        for side in (-1,1):
            c.rod('Lower fork',(x,y+side*.07,1.14),(x,y+side*.12,.63),.049,d.M['edge'],'gear',h)
            c.rod('Nose light',(x+.228,side*.073,2.564),(x+.372,side*.073,2.564),
                  .056,d.M['lamp'],'fuselage')
            c.rod('Light mount',(x+.191,side*.073,2.563),(x+.296,side*.073,2.563),.06,d.M['steel'],'fuselage')
        wheelset(tag,x,y,h,True)
        c.rod('Nose trunnion sleeve',(x,y,2.19),(x,y,2.852),.20,d.M['dark'],'fuselage')
        return
    for z,r,t in [(1.056,.206,.11),(1.482,.186,.042),(1.694,.207,.108),(1.837,.188,.058)]:
        c.rod('Strut collar',(x,y,z),(x,y,z+t),r,d.M['edge'],'gear',h,24)
    for side in (-1,1):
        u=y+side*.121
        knee=(x+.344,u,1.411)
        for start in ((x+.08,u,1.247),(x+.09,u,1.73)):
            c.rod('Torque scissor',start,knee,.043,d.M['edge'],'gear',h)
        c.rod('Knee pin',(x+.344,u-.048,1.411),(x+.344,u+.048,1.411),.06,d.M['steel'],'gear',h)
        c.rod('Brake hose',(x-.124,u,1.247),(x-.163,u,1.826),.018,d.M['dark'],'gear',h)
    c.rod(tag+' oleo piston',(x,y,.68),(x,y,mount),.145,d.M['steel'],'gear',h)
    wheelset(tag,x,y,h,nose)
    # The outer cylinder moves with the airframe as the lower piston telescopes.
    c.rod(tag+' fixed trunnion sleeve',(x,y,4.97),(x,y,5.088),.216,d.M['dark'],'fuselage')
    if not nose:
        for offset in [-1.533,1.533]:
            c.rod('Crosshead lift rail',(x+offset,y,1.94),(x+offset,y,5.044),.082,d.M['steel'],'fuselage')
            c.rod('Crosshead beam',(x,y,2.025),(x+offset,y,2.025),.095,d.M['edge'],'gear',h)
            c.rod('Lift guide liner',(x+offset,y,1.912),(x+offset,y,2.113),.125,d.M['dark'],'gear',h)



def bay_band(tag,start,end,point,count,cuts):
    """Tile one section of skin in its closed pose. Four tiles become folding doors."""
    stations=[start+(end-start)*i/10 for i in range(11)]
    def patch(name,first,last,transform=None,hinge=None):
        indices=range(first,last+1)
        verts=[point(s,i*math.tau/count) for s in stations for i in indices]
        if transform:
            verts=[transform(p) for p in verts]
        return mesh(name,verts,d.grid_faces(len(stations),len(indices),False,False),
                    'control' if hinge else 'skin','fuselage',hinge)

    left,fold_l,centre,fold_r,right=cuts
    if tag=='nose' and ID=='c5a':
        heritage_shell('Bay surround nose',start,end,0,left*360/count,rings=10)
    else:
        patch('Bay surround '+tag,0,left)
    patch('Bay surround '+tag,right,count)
    mid=(start+end)/2
    timing=[(0,0),(.85,0),(1,1)]
    for outer,fold,inner in [(left,fold_l,centre),(right,fold_r,centre)]:
        edge=point(mid,math.tau*outer/count)
        crease=point(mid,math.tau*fold/count)
        side=1 if edge.y>crease.y else -1
        door=f'bay_door_{tag}_{outer}'
        open_angle=side*rad(147 if tag=='nose' else 82)
        fold_angle=-side*rad(173 if tag=="nose" else 153)
        outer_rot=Matrix.Rotation(open_angle,3,'X')
        fold_rot=Matrix.Rotation(fold_angle,3,'X')

        def opened(p):
            return edge+outer_rot@(p-edge)

        joint(door,edge,(1,0,0),-open_angle,'gear','fuselage',motion=timing)
        patch(door,min(outer,fold),max(outer,fold),opened,door)
        leaf='fold_'+door
        joint(leaf,opened(crease),(1,0,0),-fold_angle,'gear','fuselage',door,motion=timing)
        patch(leaf,min(fold,inner),max(fold,inner),
              lambda p: opened(crease+fold_rot@(p-crease)),leaf)


def sponson(side):
    rows=[(23,.04,3.55,.04),(25,.83,3.48,.64),(28,1.37,3.53,1.33),
          (30.2,1.91,3.57,1.68),(40.5,1.91,3.57,1.68),(44,1.34,3.64,1.2),
          (47.5,.74,3.89,.60),(50,.04,4.2,.04)]
    def point(s,a):
        r,z,h=c.profile(rows,s)
        return Vector((X(s),side*(4.23+r*math.cos(a)),z+h*math.sin(a)))
    count=80
    tag='L' if side==1 else 'R'
    bays=[(32.19,'front'),(38.08,'rear')]
    bounds=[23]
    for station,pos in bays:
        a,b=station-1.96,station+1.96
        bay_band(tag+pos,a,b,point,count,(47,54,60,66,73))
        bounds.extend((a,b))
    bounds.append(50)
    for start,end in zip(bounds[::2],bounds[1::2]):
        n=math.ceil((end-start)/.4)
        verts=[point(start+(end-start)*j/n,i*math.tau/count)
               for j in range(n+1) for i in range(count)]
        faces=d.grid_faces(n+1,count,caps=False)
        if start==23:
            faces.append(tuple(reversed(range(count))))
        if end==50:
            faces.append(tuple(range(n*count,(n+1)*count)))
        mesh('Main gear sponson '+tag,verts,faces,'skin','fuselage')


CONTROLS = [
    ('flaps',c.tr('後緣襟翼','Trailing-edge flaps','後縁フラップ'),0),
    ('slats',c.tr('前緣縫翼','Leading-edge slats','前縁スラット'),0),
    ('spoilers',c.tr('擾流板','Spoilers','スポイラー'),0),
    ('ailerons',c.tr('內、外側副翼','Inboard and outboard ailerons','内外エルロン'),-1),
    ('elevators',c.tr('升降舵','Elevators','エレベーター'),-1),
    ('trim',c.tr('水平安定面配平','Stabilizer pitch trim','水平安定板トリム'),-1),
    ('rudder',c.tr('分段方向舵','Split rudder','分割ラダー'),-1),
    ('gear',c.tr('起落架收放','Landing gear retraction','降着装置の格納'),0),
    ('steer',c.tr('地面轉向','Ground steering','地上操向'),-1),
    ('wheels',c.tr('機輪滾動','Wheel rotation','車輪の回転'),0),
    ('reverse',c.tr('反推套筒','Thrust reverser sleeves','逆推力スリーブ'),0),
    ('fan_cowl',c.tr('風扇整流罩','Fan cowl doors','ファンカウル'),0),
    ('loading',c.tr('跪姿裝卸、前後貨艙門與坡道','Kneeling, cargo doors and ramps','ニーリング・前後貨物扉・ランプ'),0)]


def demo_timeline():
    """Separate airborne and ground-loading phases in the reusable files."""
    scene=bpy.context.scene
    scene.frame_end=181
    scene.render.fps=30
    body=bpy.data.objects.new('Kneeling airframe',None)
    scene.collection.objects.link(body)
    for ob in list(d.OBJECTS)+[r['object'] for r in d.RIG.values() if r['part']!='gear']:
        if ob.parent is None and ob.get('partId')!='gear':
            ob.parent=body
    for frame,down in [(1,0),(91,0),(151,1),(181,0)]:
        body.location.z=-DROP*down
        body.keyframe_insert('location',frame=frame)
    for rig in d.RIG.values():
        ob=rig['object']
        ob.animation_data_clear()
        if 'rpm' in rig:
            # Continuous low-speed rotation for inspection in the exported clip.
            for frame in (1,81,181):
                ob.rotation_axis_angle=(math.tau*rig['rpm']/60*(min(frame,81)-1)/30,*rig['axis'])
                ob.keyframe_insert('rotation_axis_angle',frame=frame)
            continue
        a,b,end=(91,151,181) if rig['channel']=='loading' else (1,46,81)
        if rig['channel'] in ('fan_cowl','reverse','steer','wheels'):
            a,b,end=81,86,91
        for t,amount in rig.get('motion',[(0,0),(1,1)]):
            ob.rotation_axis_angle=(rig['angle']*amount,*rig['axis'])
            for f in (a+(b-a)*t,end-(end-b)*t):
                ob.keyframe_insert('rotation_axis_angle',frame=f)
                if 'travel' in rig:
                    ob.location=Vector(rig['pivot'])+Vector(rig['travel'])*amount
                    ob.keyframe_insert('location',frame=f)
    for ob in d.OBJECTS:
        if 'slide' not in ob:
            continue
        ob.animation_data_clear()
        a,b,end=(81,86,91) if d.RIG[ob['joint']]['channel']=='reverse' else (1,46,81)
        for frame,amount in [(a,0),(b,1),(end,0)]:
            ob.location=Vector(ob['slide'])*amount
            ob.keyframe_insert('location',frame=frame)
    from transport_parts import linear_gear_motion
    for ob in list(scene.objects):
        if ob.animation_data:linear_gear_motion(ob)
    scene.frame_set(1)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for key,color,metal in [('skin',(.29,.315,.34),.15),('control',(.255,.28,.30),.15),
                            ('radome',(.18,.205,.22),.10),('slat',(.34,.365,.38),.25),
                            ('deck',(.25,.27,.26),.25),('edge',(.47,.51,.53),.60),
                            ('steel',(.40,.44,.46),.70),('rubber',(.023,.027,.031),0),
                            ('glass',(.033,.091,.12),.35),('dark',(.05,.055,.06),.20)]:
        d.M[key]=c.material(key,color,metal)
    d.M['lamp']=c.material('Bay lighting',(.87,.87,.77),.12)
    d.M.update(blue=d.M['skin'],metal=d.M['edge'])
    if ID=='c5a':
        d.M['skin']=d.M['blue']=c.material('Light airlift grey',(.61,.655,.677),.1)
        d.M['radome']=c.material('Black nose',(.022,.029,.034),0)
    if CLASSIC:
        for key,color in dict(porcelain=(.92,.935,.95),ink=(.015,.022,.035),
                              insignia=(.043,.159,.34),rescue=(.91,.55,.04)).items():
            d.M[key]=c.material(key,color,.1)
        if ID=='c5a':
            d.M['control']=d.M['porcelain']
    fuselage()
    fin()
    gear(13.8,0,'nose',True)
    for side,tag in [(1,'L'),(-1,'R')]:
        if not CLASSIC:
            markings(side)
        wing(side)
        sponson(side)
        for u,number in [(10.35,'1'),(20.95,'2')]:
            engine(side,u,tag+number)
        for s,pos in [(32.19,'front'),(38.08,'rear')]:
            gear(s,4.23*side,tag+pos)
    galaxy457.flush()
    for ob in d.OBJECTS:ob['modelLabel']=True
    d.recalc_normals()
    anchors=dict(fuselage=(X(27),0,10),cockpit=(X(8),0,9.2),windshield=(X(6),1.2,8.5),
                 wing=(X(38),15,8.5),wingtip=(X(45),33.1,7.1),engine=(X(28),10.35,6.2),
                 hstab=(X(68),6.2,19.3),vstab=(X(64),0,16),gear=(X(32.19),4.23,.85))
    lo,hi=d.export_model(ID,ID,'SKY ARCHIVE / '+ID.upper()+' / '+{'c5a':'69-0014 / Dover','c5b':'86-0024 / Travis'}.get(ID,'USAF dimensional reference'),CONTROLS,anchors)
    assert abs(hi[0]-lo[0]-LENGTH)<.05 and abs(hi[1]-lo[1]-SPAN)<.02
    assert abs(hi[2]-HEIGHT)<.12 and abs(lo[2])<.01
    path=d.ROOT/f'models/{ID}.json'
    model=json.loads(path.read_text())
    model['meta'].update(wheelRadius=.63*c.SCALE,kneelDrop=DROP*c.SCALE)
    path.write_text(json.dumps(model,separators=(',',':')),encoding='utf8')
    demo_timeline()
    bpy.ops.wm.save_as_mainfile(filepath=str(d.ROOT/f'models/blender/{ID}.blend'),compress=True)
    export_glb()


if __name__=='__main__':
    build()
