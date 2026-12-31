"""CF6-80E1 and Trent 7000 teaching sections for refine_reversers557.py."""
from refine_reversers557 import X, vec, np, math, pi, rad, WHITE, STEEL, GREY, BLACK, SATIN, geometry

def linkage(b,stroke,drop,theta):
    """Solve the drag-link circle against the translating blocker hinge.

    Positive depth runs aft. Keep the core end fixed and find the unique
    intersection on the inward-moving branch, including partial commands.
    """
    offset=.031
    dx = stroke-b*(1-math.cos(theta))-offset*math.sin(theta)
    dz = b*math.sin(theta)+offset*(math.cos(theta)-1)
    lead = (2*(drop-offset)*dz-dz**2-dx**2)/(2*dx)
    assert 0<lead<b
    table=[]
    for t in np.linspace(0,1,101):
        u=stroke*t-b+lead
        # (u+b*cos(q))^2 + (drop-b*sin(q))^2 = lead^2+drop^2
        c=(lead**2-b**2-u**2-2*drop*offset)/(2*math.hypot(b,offset)*math.hypot(u,drop))
        q=math.acos(max(-1,min(1,c)))-math.atan2(drop,u)-math.atan2(offset,b)
        table.append([float(t),round(float(q/theta),10)])
    assert abs(table[0][1])<1e-7 and abs(table[-1][1]-1)<1e-7
    assert np.diff(np.array(table)[:,1]).min()>0
    return lead,table

def ge_fan(e,side,o):
    # Separate CF6 fan rather than the donor Trent's 26 wide-chord blades.
    rotor=next(s for s in e.m['surfaces'] if s['id']=='fan_'+side)
    g=rotor['e']
    e.remove.append(g[0]['name'])
    del g[0]
    out=e.rotors[rotor['id']]=[]
    for i in range(34):
        t=i*math.tau/34
        rows=[]
        for a in np.linspace(0,1,12):
            radius=.328+.89*a
            twist=(.29-.21*a)
            row=[]
            for f in np.arange(16)*math.tau/16:
                p=math.cos(f)
                angle=t+.031*a+(.042+.029*a)*p
                x=.928-.155*a+twist*.5*p+.014*(1-p*p)+.010*math.sin(f)
                row.append(o-x*X+vec(angle)*radius)
            rows.append(row)
        e.skin(out,'CF6 airfoil',rows,STEEL,True,False,True)
        e.sector(out,'Midspan shroud',o,[(.839,.784),(.88,.785),(.88,.799),(.839,.797)],
                 GREY,t-.070,t+.111,6,True)
    g.extend(out)

def cascade(e):
    ge=e.k=='a333p2f'
    e.rotors={}
    e.discard=[s['id'] for s in e.rev]
    for s in e.rev:e.remove.extend(z['name'] for z in s['e'])
    e.m['surfaces']=[s for s in e.m['surfaces'] if s not in e.rev]
    e.rev=[]
    H=e.fixed
    if ge:
        e.cut(('Door rail','Reverse seal','Reverser internal duct','Common barrel',
               'Exhaust rim','Exhaust liner','Turbine cone'))
        e.m['meta']['source']='SKY ARCHIVE / A330-300P2F · GE CF6-80E1'
        next(c for c in e.m['controls'] if c['id']=='reverse')['label']=dict(
            zh='格柵式反推',en='Cascade reversers',ja='カスケード式逆噴射')
    else:
        e.cut(('Reverser cascade','Reverser spine','Core and exhaust'))
    for side,o in e.origin.items():
        if ge:ge_fan(e,side,o)
        # The outer barrel and plug are different lengths on the two installations.
        if ge:
            front=3.176
            skin=[(0,1.518),(.25,1.509),(.76,1.472),(1.14,1.415),
                  (1.48,1.328),(1.632,1.255),(1.648,1.232),(1.625,1.214)]
            stroke=.595
            core=.718
            arm=.51
            gr=1.387
            hot=[(1.21,1.14),(2.08,1.062),(2.71,.785),(2.99,core),
                 (4.38,core),(4.99,.688),(5.42,.621),(5.56,.561)]
            rim=[(5.56,.561),(5.94,.466),(6.01,.435),(6.01,.414),(5.57,.532)]
            e.sector(H,'CF6 exhaust plug',o,[(5.54,.372),(5.92,.299),(6.24,.231),
                                          (6.49,.121),(6.66,.017),(6.663,.003)],GREY)
        else:
            front=2.858
            skin=[(0,1.888),(.32,1.877),(.762,1.841),(1.32,1.733),
                  (1.692,1.617),(1.885,1.49),(1.941,1.442),(1.914,1.406)]
            stroke=.62415
            core=1.014
            arm=.536
            gr=1.716
            hot=[(.957,1.519),(1.462,1.415),(2.1,1.222),(2.65,core),(4.26,core),
                 (4.85,.894),(5.12,.81),(5.22,.781)]
            rim=[(5.22,.781),(5.479,.66),(5.617,.615),(5.612,.59),(5.32,.639)]
        e.sector(H,'Inner fixed fairing',o,hot,GREY)
        e.sector(H,'Hot stream nozzle',o,rim,STEEL)
        e.sector(H,'Core throat',o,[(rim[-1][0],rim[-1][1]),(rim[-1][0]-.015,.004)],BLACK)
        e.sector(H,'Core cuffs',o,[(hot[-1][0]-.1,hot[-1][1]+.028),
                                  (hot[-1][0]-.05,hot[-1][1]+.017)],SATIN)
        # Cylinder, pylon cover and lower longitudinal split. Two physically
        # separate C halves translate together on one user control per side.
        span=.205 if ge else .234
        bottom=.022
        outer=[(front+x,r)for x,r in skin]
        back=[(x,r-.022)for x,r in outer[-3::-1]]
        for a,b in ((-span+.007,span-.007),(pi-bottom+.004,pi+bottom-.004)):
            e.sector(H,'Fixed beam',o,outer+back,WHITE,a,b,14,True)
        shift=[-stroke/e.scale,0,0]
        G=e.joint('reverse_'+side,o,X,0,travel=shift)
        theta=rad(68 if ge else 64)
        hinge_x=front+.069
        hinge_r=core+arm*math.sin(theta)+.054
        drop=hinge_r-core-.021
        lead,table=linkage(arm,stroke,drop,theta)
        for sign in (-1,1):
            a,b=(span,pi-bottom) if sign==1 else (pi+bottom,math.tau-span)
            e.sector(G,'GE C-duct' if ge else 'Trent translating cowl',o,
                     outer+back+[ (outer[0][0],outer[0][1]) ],WHITE,a,b,66)
            e.sector(G,'Seal strip',o,[(front+.001,skin[0][1]+.002),
                       (front+.023,skin[0][1]+.002)],STEEL,a,b,68)
            e.sector(G,'Acoustic lip',o,[(front+.006,skin[0][1]-.027),
                     (front+.009,gr+.062),(front+.038,gr+.058),
                     (front+.065,gr+.061),(front+.11,skin[0][1]-.021)],GREY,a,b,64)
            e.sector(G,'Aft duct lining',o,[(front+.628,gr+.041),(front+.63,hinge_r+.066),(front+.64,hinge_r+.04),
                     (front+.84,hinge_r+.047),(outer[-2][0]-.18,skin[-1][1]-.05),
                     (outer[-1][0]-.014,skin[-1][1]-.009)],STEEL,a,b,64)
            for gap in (a+.014,b-.014):
                e.sector(H,'Track guide',o,[(front-.03,gr+.018),(front+stroke-.026,gr+.018),
                        (front+stroke-.026,gr+.042),(front-.03,gr+.042)],GREY,gap-.012,gap+.012,3,True)
            # Solid curved louvres and radial dividers, with open spaces.
            # The counts below describe the demo mesh. Trent 7000 internal
            # spacing has not been established from an OEM parts catalogue.
            for x in np.linspace(front+.034,front+stroke-.017,14 if ge else 16):
                e.sector(H,'Cascade vane',o,[(x,gr-.071),(x-.006,gr-.038),
                    (x-.023,gr+.008),(x-.016,gr+.008),(x+.004,gr-.036),(x+.009,gr-.071)],
                    SATIN,a,b,60,True)
            for t in np.linspace(a+.007,b-.007,25 if ge else 28):
                e.sector(H,'Cascade divider',o,[(front-.003,gr-.078),(front+stroke,gr-.078),
                        (front+stroke,gr+.012),(front-.003,gr+.012)],STEEL,t-.004,t+.004,2,True)
            e.sector(H,'Forward torque box',o,[(front-.022,hinge_r+.08),
                     (front-.013,gr+.017),(front-.054,skin[0][1]-.014)],GREY,a,b,60)
            # CF6-80E1 six blockers on each half. Trent count schematic.
            width=(b-a)/6
            for i in range(6):
                t=a+width*(i+.5)
                R=vec(t)
                T=np.cross(X,R)
                p=o-hinge_x*X+hinge_r*R
                name='blocker_'+side+str(i+(6 if sign<0 else 0))
                panel=e.joint(name,p,T,theta,travel=shift,linearTravel=True,motion=table)
                rows=[]
                for u in np.linspace(0,1,9):
                    ang=.5*width*(1-.04-.39*u)
                    rows.append([p-arm*u*X+vec(t+v)*(hinge_r+h)-hinge_r*R
                                 for h,j in ((0,1),(-.015,-1))
                                 for v in np.linspace(-ang,ang,13)[::j]])
                e.skin(panel,'Fan blocker',rows,STEEL,True,False,True)
                e.rod(panel,'Door shaft',p-T*.116,p+T*.116,.012,SATIN)
                for j in (-1,1):
                    base=p+j*T*.086+X*.027
                    e.rod(G,'Hinge saddle',base,base+.037*R,.013,GREY)
                    e.rod(G,'Blocker frame',base+.036*R,base+.036*R-X*.615,.011,STEEL,12)
                pt=p-arm*X-R*.031
                end=o-(hinge_x+arm-lead)*X+(core+.021)*R
                length=np.linalg.norm(end-pt)
                e.rod(panel,'Link clevis',pt+R*.024,pt-R*.005,.021,GREY)
                e.rod(H,'Inner pin',end-R*.021,end+R*.004,.021,STEEL)
                tie=e.joint('link_'+name,pt,X,0,tether=[name,None,length/e.scale],fixedEnd=(end/e.scale).tolist())
                e.rod(tie,'Drag link',pt+X*.024,pt+X*(length-.025),.013,SATIN,12)
