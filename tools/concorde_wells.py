"""Concorde bays. All dimensions in metres, relative to the midpoint.
The wheel doors are cut to the fairing; link angles approximate the stowage.
"""
from math import cos,sin,pi,radians
from mathutils import Vector,Matrix
from light_wells import recess

def build(c,white,grey,steel,rubber,black):
    mesh,rod=c.mesh,c.rod
    import bpy
    bpy.context.view_layer.update()
    x0,x1=-7.82,-4.718
    n0,n1=11.522,16.154
    for ob in list(c.OBJECTS):
        if ob.name.startswith('Ogival delta'):
            # Wheel crest rises past the lower skin at the root only.
            recess(ob,(x0,-1.633,2.),(x1,1.633,4.386))
            # Roll the upper skin into the fuselage fillet above the tyre crest.
            for v in ob.data.vertices:
                x,y,z=v.co
                if z>4.38 and abs(y)<1.83 and x0-.65<x<x1+.65:
                    w=min(1,(x-x0+.65)/.65,(x1+.65-x)/.65,(1.83-abs(y))/.414)
                    v.co.z+=max(0,4.656-z)*w
            ob.data.update()
        if ob.name.startswith('Fuselage pressure'):
            recess(ob,(x0,-1.397,2.),(x1,1.397,4.648))
            recess(ob,(n0,-.541,2.),(n1,.541,4.22))
    def strip(name,rows,mat=grey,hinge=None,smooth=True):
        n=len(rows[0])
        faces=[(j+i*n,j+1+i*n,j+1+i*n+n,j+i*n+n) for i in range(len(rows)-1) for j in range(n-1)]
        return mesh(name,[p for row in rows for p in row],faces,mat,'gear',hinge,smooth)
    def door(name,side,a,b,profile,angle):
        y,z=profile[0]
        cycle=name.startswith(('main_inner','nose_front'))
        pivot=Vector((a,side*y,z))
        axis=Vector((1,0,0))
        ang=side*radians(angle)
        rot=Matrix.Rotation(ang,3,axis)
        c.joint(name,pivot,axis,ang if cycle else -ang,'gear','gear')
        c.RIG[name]['motion']=([(0,0),(.19,1),(.872,1),(1,0)] if cycle else [(0,0),(.872,0),(1,1)])
        if cycle: rot=Matrix.Identity(3)
        def point(x,v,h):return pivot+rot@(Vector((x,side*v,h))-pivot)
        strip(name,[[point(x,v,h) for v,h in profile] for x in (a+.006,b-.006)],white,name)
        for x in (a+.109,b-.109):
            for (v,h),(u,k) in zip(profile,profile[1:]):
                rod('Door stiffener',point(x,v,h+.013),point(x,u,k+.013),.011,steel,'gear',name,10)
    def fair(y):
        return 3.096+.021*(y-2.29)**2 if y>=2.29 else 3.045+.051*(y/2.29)**2
    def arch(y):return 4.619-.397*max(0,min(1,(y-1.108)/.604))**2
    for s in (-1,1):
        ys=[4.069*i/40 for i in range(41)]
        strip('Wheel well roof',[[(x,s*y,arch(y)) for y in ys] for x in (x0,x1)],black)
        for x,sign in [(x0,-1),(x1,1)]:
            strip('Wheel well end',[[(x,s*y,z) for z in (fair(y),arch(y))] for y in ys])
            strip('Root fillet',[[(x+sign*.738*(1-cos(t)),s*y,fair(y)+(4.384-fair(y))*sin(t))
                for y in ys] for t in (i*pi/36 for i in range(19))],white)
        strip('Outer cheek',[[(x,s*y,z) for y,z in [(4.069,fair(4.069)),(4.083,3.194),(4.091,3.366),(4.083,4.36)]] for x in (x0,x1)],white)
        for x in (x0,x1):
            strip('Cheek return',[[(x+t*.738*(1 if x==x1 else -1),s*4.069,z)
                  for z in (fair(4.069)+(4.384-fair(4.069))*(1-(1-t)**2)**.5,4.389)] for t in [i/20 for i in range(21)]],white)
        for i in range(8):
            u=.015+i*.484
            rod('Wheel well former',(x0,s*u,arch(u)-.024),(x1,s*u,arch(u)-.024),.025,steel,'gear')
        for y in (1.741,1.854,1.935):
            rod('Hydraulic return',(x0,y*s,4.121),(x1,y*s,4.121),.025,steel,'gear')
        door('main_inner_door_'+str(s),s,x0,x1,[(v,fair(v)) for v in [.009+i*.2348 for i in range(13)]],-87.)
        door('main_outer_door_'+str(s),s,x0,x1,[(v,fair(v)) for v in [4.064-i*.122 for i in range(11)]],92.)
        def bottom(y):return 5.4-1.66*(1-(y/1.435)**2)**.5
        strip('Nose bay wall',[[(x,s*.541,z) for z in (bottom(.541),4.872)] for x in (n0,n1)])
        for z in (4.13,4.20,4.292):
            rod('System pipe',(n0,s*.511,z),(n1,s*.511,z),.016,steel,'gear')
        door('nose_front_door_'+str(s),s,12.45,n1,[(v,bottom(v)) for v in [.536-.053*i for i in range(11)]],105.)
        door('nose_door_'+str(s),s,n0,12.45,[(v,bottom(v)) for v in [.536-.053*i for i in range(11)]],105.)
    for x in (n0,n1):
        strip('Nose bay bulkhead',[[(x,y,z) for z in (bottom(y),4.872)] for y in [-.541+i*.0541 for i in range(21)]])
    strip('Nose bay roof',[[(x,y,4.872) for y in (-.541,.541)] for x in (n0,n1)],black)

def tyre(c,name,x,y,r,w,hinge,rubber,steel):
    # A single continuous lathed tyre, matching the wheel rig splitter.
    profile=[(-.50,.44),(-.50,.62),(-.475,.81),(-.415,.93),(-.346,.986)]
    for u in (-.237,-.079,.079,.237):
        profile.extend([(u-.024,1.),(u-.015,.968),(u+.015,.968),(u+.024,1.)])
    profile+=[(.346,.986),(.415,.93),(.475,.81),(.50,.62),(.50,.44)]
    for label,shape,mat in [(' tyre',profile,rubber),(' hub',[(-.511,.01),(-.509,.223),(-.422,.295),(-.486,.459),(.486,.459),(.422,.295),(.509,.223),(.511,.01)],steel)]:
        n=48
        pts=[(x+m*r*cos(i*2*pi/n),y+w*v,r+m*r*sin(i*2*pi/n)) for v,m in shape for i in range(n)]
        faces=[(a*n+i,a*n+(i+1)%n,(a+1)*n+(i+1)%n,(a+1)*n+i) for a in range(len(shape)-1) for i in range(n)]
        c.mesh(name+label,pts,faces,mat,'gear',hinge,True)
    # Outboard wheel face: relieved rim, central cover, recessed vent ring
    # and fasteners. Keep each ring centred on the axle for wheel_rig().
    side=1 if (y if name=="Nose" else y-c.RIG[hinge]["pivot"][1])>0 else -1
    def circle(label,mat,dr,diameter,depth,thick,count,n):
        vertices,faces=[],[]
        for i in range(count):
            a=i*2*pi/count
            v=len(vertices)
            for dz,scale in ((0,1),(thick*.83,1),(thick,.86)):
                for k in range(n):
                    b=2*pi*k/n
                    vertices.append((x+r*(dr*cos(a)+diameter*scale*cos(b)),
                                     y+side*w*(depth+dz),r+r*(dr*sin(a)+diameter*scale*sin(b))))
            for j in (v,v+n):
                for k in range(n):
                    u=j+(k+1)%n
                    faces.append((j+k,u,u+n,j+k+n))
            faces.append(tuple(range(v+2*n,v+3*n)))
        c.mesh(name+' hub '+label,vertices,faces,mat,'gear',hinge)
    circle('vents',c.dark,.334,.065,.414,.071,10,12)
    circle('rim nuts',c.gray,.209,.023,.494,.027,10,6)
    circle('cap',c.gray,0,.142,.509,.039,1,28)
    circle('cap boss',steel,0,.088,.544,.023,1,24)
