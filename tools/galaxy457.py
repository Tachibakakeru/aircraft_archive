"""C-5 detail stations in metres. Positive Y port, Z up. See blender/README."""
import math
from collections import defaultdict
from mathutils import Vector
import build_dreamlifter_blender as d

def rod(name,a,b,r,mat='edge',h=None,part='fuselage',n=10):
    # One batch per fitting, finish and pivot. Avoid thousands of Blender
    # objects and WebGL draw calls for short sections of a single tube.
    vs,fs=rods[name,mat,part,h]
    k=len(vs)
    a,b=Vector(a),Vector(b)
    w=(b-a).normalized()
    u=w.orthogonal().normalized()*r
    v=w.cross(u)
    ring=[math.cos(t*math.tau/n)*u+math.sin(t*math.tau/n)*v for t in range(n)]
    vs.extend(p+x for p in (a,b) for x in ring)
    fs.extend(tuple(k+i for i in row) for row in d.grid_faces(2,n))

rods=defaultdict(lambda:([],[]))

def flush():
    for (name,mat,part,h),(vs,fs) in rods.items():
        d.mesh(name,vs,fs,mat,part,h,True)
    rods.clear()

def line(name,path,r,mat='edge',h=None,part='fuselage'):
    for a,b in zip(path,path[1:]):
        rod(name,a,b,r,mat,h,part)

def cargo(variant,skin):
    x=d.X
    high=variant=='c5c'
    for m,rgb in dict(sage=(.227,.293,.246),blanket=(.58,.59,.52),yellow=(.92,.55,.054),
                      tread=(.125,.146,.144),ceiling=(.665,.683,.642)).items():
        d.M[m]=d.c.material(m,rgb,.13)
    def strip(name,a,b,pts,mat,key=None):
        d.mesh(name,[(x(s),y,z) for s in (a,b) for y,z in pts],
               d.grid_faces(2,len(pts),False,False),mat,'fuselage',key,False)
    # The lower cargo bay is separate from the crew and troop decks.
    # On the space-cargo conversion the upper aft compartment is absent.
    for j in (-1,1):
        for a,b in [(12.06,14.36),(16.34,50.78)]:
            strip('Cargo liner',a,b,[(j*y,z) for y,z in
                  [(2.493,2.926),(2.638,3.73),(2.644,5.76),(2.79,6.22),(2.63,7.23)]],'sage')
        for a,b,top in [(12.06,20.93 if high else 50.78,7.46)]+([(20.93,50.78,7.94)] if high else []):
            strip('Ceiling return',a,b,[(j*2.63,7.23),(j*2.02,top),(0,top)],'blanket')
            for u in (.41,1.83):
                rod('Ceiling raceway',(x(a),j*u,top-.054),(x(b),j*u,top-.054),.048,'steel')
        for i in range(18):
            s=15+2*i
            z=7.94 if high and s>21 else 7.46
            rod('Cargo roof arch',(x(s),0,z-.095),(x(s),j*2.02,z-.095),.05,'sage')
            rod('Roof shoulder',(x(s),j*2.02,z-.095),(x(s),j*2.60,7.15),.055,'sage')
            rod('Lamp channel',(x(s+.15),j*1.54,z-.075),(x(s+1.59),j*1.54,z-.075),.09,'steel')
            rod('Cabin fluorescent',(x(s+.17),j*1.54,z-.138),(x(s+1.57),j*1.54,z-.138),.058,'lamp')
            if i==0:continue
            strip('Quilt bay',s+.058,s+1.729,[(j*2.64,4.15),(j*2.585,4.99),(j*2.635,5.819)],'blanket')
            for u in (0,.44,.88,1.32):
                rod('Floor restraint',(x(s+u),j*2.147,2.963),(x(s+u),j*2.283,2.963),.039,'tread')
                rod('Tie ring',(x(s+u),j*2.16,2.991),(x(s+u),j*2.26,2.991),.014,'edge')
            for h in (3.43,3.54,6.10):
                rod('Hold service line',(x(s),j*2.544,h),(x(s+1.99),j*2.544,h),.022,'dark')
            rod('Floor seam',(x(s),0,2.959),(x(s),j*2.42,2.959),.009,'steel')
        for u in (.46,1.42):
            strip('Non skid deck',11.9,50.78,[(j*(u-.235),2.957),(j*(u+.235),2.957)],'tread')
        # The rear troop deck has its own semicircular side lining and roof.
        # Leave it out on the SCM, including all troop windows.
        if not high:
            strip('Troop side lining',41.71,50.71,[(j*2.36,7.61),(j*2.18,8.48),
                   (j*1.67,9.12),(0,9.35)],'blanket')
            for row in range(10):
                st=42.19+row*.837
                for u in (.55,1.12,1.69):
                    y=j*u
                    d.extrude('Troop cushion',[(x(st+v),y+w,7.99) for v,w in
                        [(-.24,-.244),(.24,-.244),(.24,.244),(-.24,.244)]],(0,0,.119),'sage','fuselage')
                    d.extrude('Rear facing seat back',[(x(st+v),y+w,h) for v,h in
                        [(-.22,8),(-.30,8.70)] for w in ((-.24,.24) if h==8 else (.24,-.24))],
                        (.084,0,0),'sage','fuselage')
                    rod('Seat frame',(x(st),y,7.64),(x(st),y,7.94),.037,'steel')
        # Mount the visible stay to the airframe. Its cylinder used to float.
        rod('Lift jack clevis',(x(14.91),j*3.48,6.25),(x(14.91),j*4.012,6.25),.157,'steel')
        rod('Lift jack cap',(x(14.91),j*4.01,6.25),(x(14.91),j*4.22,6.25),.11,'edge')
        for s in (2.14,3.0,3.85,4.7,5.55,6.40,7.25,8.1,8.95,9.8,10.65):
            angle=math.asin(min(1,(8.25-s-.22)/4.25))
            def point(a):
                p=skin(s,a,-.113)
                p.y*=j
                return p
            line('Visor inside former',[point(-math.pi/2+(angle+math.pi/2)*k/20) for k in range(21)],.052,'sage','visor')
        # Stiffeners inside the clamshell doors follow their own left / right hinge.
        for st in (52.1,53.81,55.52,57.23,58.94,60.65,62.36,64.07,65.78):
            path=[]
            for i in range(13):
                sweep=(104 if high else 84)-(23 if st>=60 else 0)
                p=skin(st,math.radians(-82+sweep*i/12),-.125)
                p.y*=j
                path.append(p)
            line('Petal inside former',path,.061,'sage','aft_petal_'+('L' if j>0 else 'R'))
        for h,s,end,z in [('forward_ramp',11.53,10.82,7.12),('aft_ramp',50.969,57,4.37)]:
            a=Vector((x(s),0,2.9));b=Vector((x(end),0,z))
            up=Vector((-1 if h=='forward_ramp' else (z-2.9)/(end-s),0,.168 if h=='forward_ramp' else 1)).normalized()
            # Landing surface faces up once deployed. Keep markings inside the toe.
            for u,w,mat in [(2.08,.065,'yellow'),(1.17,.34,'tread'),(.335,.21,'tread')]:
                off=up*.058+Vector((0,u*j,0))
                v=Vector((0,w/2,0))
                start=a.lerp(b,.05)+off;stop=a.lerp(b,.95)+off
                d.mesh('Ramp anti slip strip',[start-v,start+v,stop+v,stop-v],[(0,1,2,3)],mat,'fuselage',h,False)

def brakes(tag,x,y,r,axle,sign):
    # Inboard face of a main wheel, walking with its axle. Keep the tyre grooves free.
    for i in range(3):
        a=y-sign*(.195+.012*i)
        rod('Rotor disc',(x,a,r),(x,a-.009*sign,r),.239-.007*i,
            'dark' if i%2==0 else 'steel',axle,'gear',28)
    for i in range(8):
        t=math.tau*i/8
        u,v=x+.113*math.cos(t),r+.113*math.sin(t)
        rod('Hub nut',(u,y+.193*sign,v),(u,y+.213*sign,v),.018,'edge',axle,'gear',6)

def accessories(x,y,z,tag,modern):
    for j in (-1,1):
        h='fan_cowl_'+tag+('_left' if j>0 else '_right')
        def point(u,t,r):
            return (x-u,y+j*r*math.cos(t),z+r*math.sin(t))
        for u in (1.08,1.78,2.07):
            line('Inner cowl stiffener',[point(u,-1.49+i*.118,1.435) for i in range(24)],.012,'edge',h,'engine')
        for u in (1.19,1.54,1.88):
            rod('Fan cowl latch',point(u,-1.547,1.485),point(u+.103,-1.547,1.485),.019,'dark',h,'engine')
        for t in ((.32,.39,.46) if modern else (.54,.61)):
            line('Bleed manifold',[point(u,t+dt,1.391) for u,dt in [(1.11,0),(1.37,0),(1.58,.135),(2.028,.135)]],
                 .019,'edge',None,'engine')
            for u in (1.19,1.81):
                a=t+(.135 if u>1.5 else 0)
                rod('Pipe coupling',point(u,a,1.391),point(u+.06,a,1.391),.031,'dark',None,'engine',14)
