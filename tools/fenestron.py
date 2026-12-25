"""Fenestron. Starboard rotor and separate stator.
The external section and blade clocking are supplied by the airframe.
"""
from airframe_parts import *
from h125_frame import F,Y,U,facing,pad

def fenestron(FAN,shape,coat,tip,blades,vanes,diameter=1.,cant=0):
    # Cant the duct, stator, output shaft and blade axes together.
    tilt=Matrix.Rotation(rad(cant),3,F)
    Y=tilt@Vector((0,1,0))
    U=tilt@Vector((0,0,1))
    SHAFT=FAN-.092*Y
    ribs=[]
    for a in span(0,360,104)[:-1]:
        v=F*cos(rad(a))+U*sin(rad(a))
        outer=c.profile(shape,a)[0]/diameter
        section=[(-.209,.585),(-.205,.556),(-.193,.535),(-.178,.521),(-.148,.511),
                (-.084,.507),(.005,.511),(.091,.523),(.166,.549),(.208,.571),
                (.213,.606),(.19,.644),(.145,.654+.17*(outer-.654)),
                (.092,.654+.692*(outer-.654)),(.032,.654+.968*(outer-.654)),
                (0,outer),(-.042,outer-.011),(-.119,.66+.475*(outer-.66)),(-.173,.661),
                (-.199,.629),(-.209,.585)]
        ribs.append([FAN+y*Y+diameter*r*v for y,r in section])
    strip('Fenestron shroud',[r[3:] for r in ribs+[ribs[0]]],coat,'vstab')
    strip('Intake rim',[row[:4] for row in ribs]+[ribs[0][:4]],'pewter','vstab')
    # The stator remains on the aircraft. The spinning disc is to starboard.
    rod('Stator cone',FAN+.052*Y,FAN+.173*Y,.161,'pewter','vstab',None,40)
    if cant:
        strip('Tail hub cover',[[FAN+(.159+.093*sin(t))*Y+.17*cos(t)*(F*cos(a)+U*sin(a))
              for a in span(0,tau,28)[:-1]] for t in span(-1.55,1.55,15)],coat,'vstab',closed=True,caps=True)
    else:oval('Tail hub cover',FAN+.159*Y,(.17,.093,.169),coat,'vstab')
    rod('Fenestron drive',FAN+Y*.064,SHAFT+Y*.022,.047,'steel','vstab')
    for i in range(vanes):
        q=tau*i/vanes
        v=F*cos(q)+U*sin(q)
        along=Y.cross(v)
        if i==0:
            pad('Drive fairing',FAN+.353*diameter*F+.104*Y,F,Y,U,.252*diameter,.08,.046,coat,'vstab')
            continue
        foil('Guide vane',[(FAN+v*s*diameter+along*e+.13*Y,ch) for s,e,ch in
            [(.151,.014,.087),(.314,.009,.092),(.561,-.038,.102)]],-Y,along,'silvergrey','vstab',tc=.14)
    spin('tailshaft',SHAFT,Y,-186,'vstab')
    rod('Tail spindle',SHAFT-Y*.036,SHAFT+Y*.033,.13,'steel','vstab','tailshaft',40)
    rod('Retainer',SHAFT-Y*.064,SHAFT-Y*.032,.057,'sole','vstab','tailshaft',32)
    for i,a in enumerate(blades):
        b=F*cos(rad(a))+U*sin(rad(a))
        cross=-Y.cross(b)
        key='tailshaft_'+str(i)
        p=SHAFT+b*.144
        rod('Pitch fork',SHAFT+b*.127,p+b*.005,.018,'pewter','vstab','tailshaft')
        rod('Tail pitch link',SHAFT+b*.061-Y*.054,p-cross*.018-Y*.015,.007,'steel','vstab','tailshaft')
        joint(key,p,b,rad(14),'yaw','vstab','tailshaft')
        rod('Tail root',p-b*.005,p+b*.028,.016,'steel','vstab',key)
        def section(t,f,up):
            # Keep 7 mm nominal radial clearance in this illustration.
            h=math.copysign(d.naca(f,.12),up)
            chord=facing(.043,.069,.305,.62,t)
            vec=(cross*(f-.25)+Y*h)*chord
            radius=t if diameter==1 else .334+(t-.334)*(diameter-.334)/.666
            return SHAFT+b*.5*radius+Matrix.Rotation(rad(20-11*t),3,b)@vec
        def row(t):return [section(t,.5-.5*cos(q),sin(q)) for q in span(0,tau,22)[:-1]]
        for a,z,k in [(.334,.918,'silver'),(.918,.965,'flame'),(.965,1,tip)]:
            strip('Fan blade '+str(i),[row(t) for t in span(a,z,3)],k,'vstab',key,True,True)
