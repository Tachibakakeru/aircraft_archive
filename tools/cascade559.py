"""Reverser bays in fan coordinates. All inferred dimensions are illustrative.
Keep the model's nacelle station, pylon alignment and deployment timeline.
"""
from refine_reversers557 import X, vec, np, math, pi, rad, WHITE, STEEL, GREY, BLACK, SATIN, geometry
from cascade557 import linkage

SIDE=set('crj100 crj200 crj700 crj900 crj1000 cl650 c909 c909f cbj909'.split())
NG=set('b736 b737 b738 b739 b738bcf'.split())
MAX=set('b37m b38m b39m b3xm'.split())
JT=set('b741 b742 b743 b74s'.split())
TR=set('a345 a346 a359 a380 a35k'.split())
REG=SIDE|set('e170 e190 e195 e190f e175 e190e2 e195e2'.split())
TOP=set('cs100 cs300 acj220 ssj100'.split())
C5=set('c5a c5b c5c c5m'.split())
V=set('a319 a320 a321 a321p2f'.split())
def specs(k):
    # Blockers per sector, axial rows, ribs per half, deployment, grille tint
    if k in NG:return 5,7,24,61,[.32,.372,.418]
    if k in {'a319n','a320n','a321n','a321xlr'}:return 5,8,24,60,[.383,.42,.472]
    if k in MAX:return 5,8,24,62,[.35,.371,.402]
    if k in JT:return 6,6,18,58,[.412,.429,.45]
    if k in TR:return 6,9,30,64,[.34,.396,.461]
    if k in REG:return 5,6,20,59,[.37,.421,.455]
    if k in TOP:return 5,7,24,62,[.403,.447,.504]
    if k.startswith(('b78','b748')):return 6,9,28,63,[.344,.402,.451]
    if k.startswith('b77'):return 6,8,30,62,[.403,.451,.482]
    if k in V:return 5,7,20,60,[.39,.409,.436]
    if k=='c919':return 10,8,44,61,[.414,.452,.477]
    return 6,7,24,60,[.361,.399,.447]

def copy(e,items,dst):
    for x in items:
        e.serial+=1
        obj=dict(x,name='RV559 '+x['name'][:42]+' %04d'%e.serial)
        for key in ('slide','slideEnd','slideStart'):obj.pop(key,None)
        dst.append(obj)

def bay(e,s,o,d,R,D,banks,L=None,h=.80,gr=.84,ro=.90):
    """D is sleeve stroke. L may be shorter than D for a short-coupled linkage."""
    k=e.k
    H=e.fixed
    count,lines,ribs,deg,col=specs(k)
    parent=s['id']
    G=next(a['e'] for a in e.extra if a['id']==parent)
    theta=rad(deg)
    L=L or D
    # Rigid drag link. The actuated hinge translates the full stroke.
    unit=D/.4
    arm=.86*L
    drop=.85*L
    core=h*R-drop-.041*unit
    offset=.031*unit
    lead,table=linkage(arm/unit,.4,drop/unit,theta)
    lead*=unit
    Hx=d+.19*D
    for half,(a,b)in enumerate(banks):
        n=max(32,int((b-a)*21))
        def rim(title,ring,c=STEEL,steps=n):
            e.sector(H,title,o,[(d+u*D,r*R)for u,r in ring],c,a,b,steps,True)
        rim('Forward box',[(.0,gr-.012),(.053,gr-.012),(.053,ro),(.0,ro)],GREY)
        rim('Aft ring',[(.931,gr),(.985,gr),(.985,ro),(.931,ro)],SATIN)
        for i in range(lines):
            f=.054+.871*(i+.5)/lines
            u=.74/lines
            rim('Return vane',[(f+.46*u,gr),(f+.63*u,gr),(f+.23*u,gr*.53+ro*.47),
                (f-.48*u,ro),(f-.64*u,ro),(f+.075*u,gr*.53+ro*.47)],col)
        m=max(3,round(ribs*(b-a)/2.84))
        for i,v in enumerate(np.linspace(a+.01,b-.01,m+1)):
            w=.009 if i%4==0 else .004
            e.sector(H,'Cell web',o,[(d+.049*D,gr*R),(d+.936*D,gr*R),
                     (d+.936*D,(ro+.004)*R),(d+.049*D,(ro+.004)*R)],
                     SATIN if i%4==0 else GREY,v-w,v+w,2,True)
        for v in (a+.023,b-.023):
            p=o-X*d+vec(v)*(ro+.019)*R
            e.rod(H,'Track rail',p,p-X*.994*D,.009*R,SATIN,10)
        e.sector(G,'Sleeve leading seal',o,[(d+.01*D,(ro+.034)*R),(d+.065*D,(ro+.034)*R),
                 (d+.065*D,(ro+.048)*R),(d+.01*D,(ro+.048)*R)],BLACK,a,b,n,True)
        N=max(2,round(count*(b-a)/(5.76 if k=='c919' else 2.76)))
        w=(b-a)/N
        for i in range(N):
            t=a+w*(i+.5)
            U=vec(t)
            T=np.cross(X,U)
            p=o-X*Hx+U*h*R
            id='blocker_%s_%d_%02d'%(parent,half,i)
            F=e.joint(id,p,T,theta,travel=(-D/e.scale,0,0),linearTravel=True,motion=table)
            rows=[]
            for u in (0,.34,.70,1):
                angle=.5*w*(.961-(.485 if k in ("crj700","crj900","crj1000") else max(.39,.92*D/R) if k in C5 or e.old[0].get("travel") else .39)*u)
                rows.append([p-arm*u*X+vec(t+v)*(h*R+z)-h*R*U
                              for z,j in ((0,1),(-.012*unit,-1))
                              for v in np.linspace(-angle,angle,9)[::j]])
            e.skin(F,'Blocker door',rows,STEEL,True,False,True)
            e.rod(F,'Hinge pin',p-T*.087*R,p+T*.087*R,.008*R,SATIN,12)
            for j in (-1,1):
                foot=p+T*j*.070*R+X*.021*R
                e.rod(G,'Roller support',foot,foot+U*.022*R,.009*R,GREY,10)
                e.rod(G,'Carriage',foot+U*.022*R,foot+U*.022*R-X*.76*D,.006*R,SATIN,10)
            pt=p-arm*X-U*offset
            endpt=o-(Hx+arm-lead)*X+U*(core+.041*unit)
            length=np.linalg.norm(endpt-pt)
            e.rod(F,'Link clevis',pt+U*.026*unit,pt-U*.006*unit,.019*unit,GREY,12)
            e.rod(H,'Core lug',endpt-.044*unit*U,endpt+.006*unit*U,.023*unit,STEEL,12)
            tie=e.joint('link_'+id,pt,X,0,tether=[id,None,length/e.scale],fixedEnd=(endpt/e.scale).tolist())
            e.rod(tie,'Drag link',pt+X*.021*unit,pt+X*(length-.031*unit),.011*unit,SATIN,12)
    return core

def adapt(e):
    k=e.k
    H=e.fixed
    e.label('反推套筒與阻流門','Reverser sleeve and blockers','逆噴射スリーブ・ブロッカードア')
    if k in {'a342','a343','a320p2f'}:return pivot(e)
    if e.old[0].get('travel') or k in C5:return custom(e)
    e.cut(('Reverser cascade','Cascade vane','Core and exhaust L1' if k=='a380' else 'Core and exhaust','Core and exhaust R1'))
    for s in e.old:
        o=e.point(s)
        z=geometry([s['e'][0]])[0]*e.scale-o
        R=np.linalg.norm(z[:,1:],axis=1).max()
        d=-z[:,0].max()
        stroke=-e.setback(s)[0]
        D=stroke*(.90 if k in ('e190e2','e195e2') else 1.)
        G=e.joint(s['id'],o,X,0,travel=(-D/e.scale,0,0),linearTravel=True)
        a=.28
        banks=[(a,pi-.045),(pi+.045,2*pi-a)]
        if k=='c919':banks=[(a,2*pi-a)]
        if k in SIDE:
            v=pi*.5 if o[2]<0 else pi*1.5
            c=.23
            bands=[(.228,v-c),(v+c,2*pi-.228),(v-c+.003,v+c-.003)]
            banks=[(a,v-c-.024),(v+c+.024,2*pi-a)]
            for i,(x,y) in enumerate(bands):
                e.sector(G if i<2 else H,'Translating shell' if i<2 else 'Pylon bridge',
                  o,[(d+f*D,r*R)for f,r in ((0,1),(1.222,.975),(2.778,.842),(3.111,.764),(3.067,.744))],WHITE,x,y,round((y-x)*18))
        elif k in ('b779','e190e2','e195e2'):
            # Recess the shoulder under the inboard slat. Retain both end
            # rings; relieve the intermediate stations next to the pylon.
            spine=next(x for x in H if x['name']=='Reverser spine '+s['id'][-1])
            H.remove(spine)
            e.remove.append(spine['name'])
            for obj in s['e']+[spine]:
                v,f=geometry([obj])
                v=v*e.scale-o
                u=(-v[:,0]-d)/stroke
                t=np.abs(np.arctan2(v[:,2],v[:,1]))
                weight=np.clip((.76-t)/.38,0,1)
                weight=weight**2*(3-2*weight)
                v[:,1:]*=(1-weight*np.interp(u,[0,1.22,2.77,3.06],[0,.049,.034,0] if k=='b779' else [0,.075,.078,.022]))[:,None]
                e.mesh(H if obj is spine else G,'Reverser spine' if obj is spine else 'Translating sleeve',v+o,f,obj['c'][:3])
        else:copy(e,s['e'],G)
        core=bay(e,s,o,d,R,D,banks,gr=.84,ro=.879 if k in ('e190e2','e195e2') else .886 if k in NG else .91)
        D=stroke
        e.sector(H,'Core fairing',o,[(d-3.04*D,.80*R),(d-1.3*D,core+.065*R),
                (d-.17*D,core),(d+2.12*D,core),(d+2.89*D,min(core*.985,.6*R)),
                (d+(5.29 if k in MAX else 4.20)*D,.35*R),(d+(5.335 if k in MAX else 4.42)*D,.03*R)],GREY,n=72)


def custom(e):
    k=e.k
    H=e.fixed
    # Retain downstream nozzle contours. Cut back only the solid cylinder
    # underneath the translating cowls, to open the bypass path.
    e.cut(('Cascade','Reverse vanes','Stationary vanes','Cascade lamella'))
    heads=('Core nozzle','Mixed flow barrel','Compressor housing','Bypass duct',
           'Inner bypass','GEnx core','Bypass plenum','Free turbine','Fan barrel',
           'TF39 inner nozzle','Core exhaust','Fixed aft nacelle shell','Core cowl')
    if k=='dreamlifter':e.cut(('sleeve-','Fan exit'))
    if k in ('b733','b734','b735'):return classic(e)
    for s in e.old:
        o=e.point(s)
        z=geometry([s['e'][1 if k=='md90' else 0]])[0]*e.scale-o
        R=np.linalg.norm(z[:,1:],axis=1).max()
        d=-z[:,0].max()
        D=-e.setback(s)[0]
        if s['id']=='sleeve_C':
            tail(e,s)
            continue
        G=e.joint(s['id'],o,X,0,travel=(-D/e.scale,0,0),linearTravel=True)
        copy(e,s['e'],G)
        a=.34
        if k=='dreamlifter':a=.46
        banks=[(a,pi-.045),(pi+.045,2*pi-a)]
        if k=='md90':banks=[(-1.326,1.326),(pi-1.326,pi+1.326)]
        core=bay(e,s,o,d,R,D,banks,h=.812,gr=.852,ro=.899)
        # Retain the moving aft edge and its scallops. Preserve the old
        # temperature plug, exhaust flare and tailcone for each engine.
        for obj in list(H):
            name=obj['name']
            if not name.startswith(heads)and name.split('.')[0]!='Core':continue
            v,f=geometry([obj])
            v=v*e.scale-o
            if np.linalg.norm(v.mean(axis=0)[1:])>R:continue
            depth=(-v[:,0]-d)/D
            if max(depth)<-.2:continue
            r=np.linalg.norm(v[:,1:],axis=1)
            H.remove(obj)
            e.remove.append(name)
            if name.startswith(('Fan barrel','Fixed aft nacelle shell')):continue
            if name.startswith(('Bypass duct','Inner bypass','Mixed flow barrel','Bypass plenum')):
                # Open the first two stations of the mixed duct.
                keep=f[depth[f].min(axis=1)>1.35]
                if not len(keep):continue
                indices,inv=np.unique(keep,return_inverse=True)
                e.mesh(H,'Aft common duct',v[indices]+o,inv.reshape(-1,3),obj['c'][:3])
                continue
            # The old relieved core must pass below the blocker tips.
            if name.split('.')[0]=='Core' and max(depth)<.96:continue
            bound=core*.991+R*.35*np.maximum(depth-2.87,0)
            v[:,1:]*=np.minimum(bound/np.maximum(r,.000001),1)[:,None]
            e.mesh(H,'Turbine shell',v+o,f,obj['c'][:3])
        stop=1.89 if k in C5 or k=='dreamlifter' else 1.87
        e.sector(H,'Inner fairing',o,[(d-1.8*D,.68*R),(d-.14*D,core),(d+stop*D,core),
              (d+(stop+.28)*D,.973*core),(d+(stop+.57)*D,.65*core),(d+(stop+.65)*D,.025*R)],GREY,n=64)


def pivot(e):
    """CFM installations 5C and 5B. Pin through the two flanking beams."""
    small=e.k=='a320p2f'
    e.label('反推轉門','Pivoting reverser doors','ピボット式逆噴射ドア')
    H=e.fixed
    if small:e.cut(('Mixed flow barrel','Exhaust lining','Cascade','Reverser spine'))
    def hinges(G,key,o,p,U,T,R,width):
        for side in (1,-1):
            B=side*T
            q=p+B*.228*R
            e.rod(G,'Door cheek',p+B*.205*R+U*.124*R,q,.019*R,STEEL)
            e.rod(G,'Spindle',q,p+B*.261*R,.013*R,SATIN)
            bearing=p+B*.276*R
            e.rod(H,'Trunnion',p+B*.265*R,p+B*.287*R,.023*R,GREY)
            a=width+.081
            support=o+(p[0]-o[0])*X+.925*R*(math.cos(a)*U+math.sin(a)*B)
            elbow=bearing-U*.153*R+B*.19*R+X*.13*R
            e.rod(H,'Bearing web',bearing,elbow,.010*R,STEEL)
            for sign in (1,-1):
                e.rod(H,'Beam support',elbow,support+X*(.17+sign*.067)*R,.010*R,STEEL)
        # Actuator points are on the stationary front ring and moving door.
        pt=p+X*.326*R+U*.01*R
        base=o+X*((-1.715 if small else p[0]-o[0]+.786*R))+.805*R*U
        length=np.linalg.norm(base-pt)
        e.rod(H,'Anchor',base,base+.19*R*U,.019*R,STEEL)
        e.rod(G,'Cylinder clevis',pt,pt+.136*R*U,.022*R,GREY)
        J=e.joint('jack_'+key,pt,X,0,tether=[key,None,length/e.scale],fixedEnd=(base/e.scale).tolist())
        e.rod(J,'Hydraulic rod',pt+X*.016*R,pt+X*length*.64,.010*R,SATIN)
        e.rod(J,'Cylinder',pt+X*length*.58,pt+X*(length-.065*R),.018*R,GREY)
    for s in e.old:
        o=e.point(s)
        if not small:
            p=np.array(s['pv'])*e.scale
            T=np.array(s['ax']);U=np.cross(T,X)
            R=np.linalg.norm((geometry(s['e'])[0]*e.scale-o)[:,1:],axis=1).max()
            G=e.joint(s['id'],p,T,s['angle'])
            copy(e,s['e'],G)
            hinges(G,s['id'],o,p,U,T,R,.541)
            continue
        # A320P2F CFM56-5B, matched to the inlet of the conversion. Separate jets.
        e.sector(H,'Core nozzle',o,[(1.74,.43),(2.39,.50),(3.18,.438),(3.472,.35),(3.49,.209)],GREY)
        e.sector(H,'Hot plug',o,[(3.35,.228),(3.58,.181),(3.93,.01)],STEEL)
        e.sector(H,'Forward ring',o,[(1.687,1.067),(1.759,1.067),(1.759,.847)],WHITE)
        e.sector(H,'Aft trim',o,[(2.665,.989),(2.75,.97),(2.765,.922),(2.66,.925)],SATIN)
        profile=[(1.775,1.067),(1.97,1.058),(2.318,1.032),(2.61,.989)]
        for i,(lo,hi) in enumerate([(17,82),(96,172),(188,264),(278,343)]):
            key='pivot_'+s['id'][-1]+str(i)
            U=vec(rad((lo+hi)/2));T=np.cross(X,U)
            p=o-2.35*X+.875*U
            G=e.joint(key,p,T,rad(32))
            e.sector(G,'Pivot door',o,profile+[(x,r-.021)for x,r in reversed(profile)],WHITE,rad(lo+1.7),rad(hi-1.7),25,True)
            e.sector(G,'Kicker lip',o,[(1.797,1.046),(1.822,.992)],STEEL,rad(lo+2),rad(hi-2),24)
            hinges(G,key,o,p,U,T,1.067,rad((hi-lo)/2))
        for lo,hi in [(-16,16),(83,95),(173,187),(265,277)]:
            e.sector(H,'Reverser beam',o,profile+[(x,r-.027)for x,r in reversed(profile)],WHITE,rad(lo),rad(hi),10,True)


def classic(e):
    # Off-centre annulus inside the CFM56-3's flattened lower shell.
    e.cut(('CFM56 core','Fan barrel'))
    for s in e.old:
        o=e.point(s)
        d=.965
        D=-e.setback(s)[0]
        G=e.joint(s['id'],o,X,0,travel=(-D/e.scale,0,0),linearTravel=True)
        copy(e,s['e'],G)
        q=o+vec(0)*.116
        R=.982
        core=bay(e,s,q,d,R,D,[(.952,pi-.04),(pi+.04,2*pi-.952)],h=.798,gr=.837,ro=.88)
        e.sector(e.fixed,'Fan case',q,[(.175,.838),(.53,.89),(.95,.884)],GREY,n=72)
        rows=[]
        for u,r,bias in [(-.21,.625,0),(.02,core,.116),(.91,core,.116),(1.945,core,.116),
                  (2.31,.531,.052),(2.755,.636,0),(3.615,.55,0),(4.055,.48,0)]:
            rows.append([o-u*X+vec(t)*r+vec(0)*bias for t in np.arange(72)*pi/36])
        e.skin(e.fixed,'CFM56 turbine',rows[::-1],GREY,True)

def tail(e,s):
    # DC-10 & MD-11: fin-mounted engine centreline slopes down aft.
    # Reconstruct the sleeve's own annulus from both half-shells.
    H=e.fixed
    v=geometry(s['e'])[0]*e.scale
    lead=v[v[:,0]>v[:,0].max()-.001]
    speed=e.setback(s)
    D=np.linalg.norm(speed)
    forward=-speed/D
    U=np.array([-forward[1],forward[0],0])
    matrix=np.array([forward,U,[0.,0.,1.]]).T
    o=(lead.min(axis=0)+lead.max(axis=0))/2
    R=np.linalg.norm((lead-o)[:,1:],axis=1).max()
    G=e.joint(s['id'],o,X,0,travel=(speed/e.scale).tolist(),linearTravel=True)
    begin=len(e.extra)
    entry=e.serial
    e.cut(('Tail cascade',))
    # Preserve the fin duct and the downstream jetpipe, without an
    # unbroken casing behind the exposed cascade opening.
    case=next((x for x in H if x['name']=='Tail engine case'),None)
    if case:
        x,f=geometry([case])
        H.remove(case)
        e.remove.append(case['name'])
        z=(x*e.scale-o)@matrix
        mask=z[:,0]>D*.22
        keep=f[mask[f].all(axis=1)]
        ids,idx=np.unique(keep,return_inverse=True)
        e.mesh(H,'Tail forebody',x[ids]*e.scale,idx.reshape(-1,3),case['c'][:3])
        u=z[ids,0].min()
        e.sector(H,'Tail shoulder',o,[(-u-.015,.937*R),(-.043*D,.955*R),(-.015*D,.83*R)],WHITE)
        for center in [0,pi]:
            e.sector(H,'Tail rail',o,[(0,.995*R),(3.30*D,.995*R),(3.30*D,.945*R),(0,.95*R)],
               WHITE,center-.493,center+.493,18,True)
    core=bay(e,s,o,0,R,D,[(.562,pi-.562),(pi+.562,2*pi-.562)],h=.817,gr=.854,ro=.917)
    e.sector(H,'Tail hot section',o,[(-.42*D,.581*R),(.08*D,core),(2.18*D,core),(3.6*D,.51*R),
                       (5.22*D,.401*R),(5.36*D,.37*R),(4.82*D,.10*R)],GREY,n=72)
    end=(3.29 if case else 3.1)
    e.sector(H,'Tail nozzle',o,[(2.05*D,.777*R),(end*D,.842*R),(4.67*D,.787*R),
              (5.99*D,.584*R),(6.12*D,.546*R),(5.90*D,.519*R),(4.18*D,.564*R)],SATIN,n=76)
    def rotate(point):return o+matrix@(np.array(point)-o)
    def match(group):
        added=[]
        for x in group:
            if not x['name'].startswith('RV559 ')or int(x['name'].split()[-1])<=entry:continue
            v,f=geometry([x])
            new=(v*e.scale-o)@matrix.T+o
            added.append((x,new,f))
        for x,v,f in added:
            group.remove(x)
            e.mesh(group,x['name'].rsplit(' ',1)[0][6:],v,f,x['c'][:3])
    match(H)
    match(G)
    for j in e.extra[begin:]:
        for name in ['pv','fixedEnd']:
            if name in j:j[name]=(rotate(np.array(j[name])*e.scale)/e.scale).tolist()
        for name in ['ax','travel']:
            if name in j and not j.get('tether'):j[name]=(matrix@j[name]).tolist()
        match(j['e'])
    copy(e,s['e'],G)


def d18(e):
    # D-18T reference: fan stream only, 12 shutters. Preserve original
    # textured translating sleeves and the aircraft loading attitude.
    big=e.k=='an225'
    H=e.fixed
    e.label('反推套筒與阻流門','Reverser sleeve and blockers','逆噴射スリーブ・ブロッカードア')
    e.cut(('Cascade throat','Mixer liner') if not big else tuple(x['name'] for x in H if x['name'].endswith(('-Bypass-C','-Bypass-Liner'))))
    for j,s in enumerate(e.old):
        s.setdefault('start',0.)
        o=e.point(s)
        z=geometry([s['e'][0]])[0]*e.scale-o
        R=np.linalg.norm(z[:,1:],axis=1).max()
        d=-z[:,0].max()
        D=-e.setback(s)[0]
        h=.710 if big else .668
        p0=d+1.072*D
        arc=.368 if big else .291
        if big:
            for a in (arc,pi+.046):
                b=pi-.046 if a==arc else 2*pi-arc
                for line in range(8):
                    dx=d+(.084+line*.118)*D
                    e.sector(H,'Return vane',o,[(dx+.067*D,.807*R),(dx,.873*R),
                       (dx+.024*D,.873*R),(dx+.085*D,.807*R)],STEEL,a,b,24,True)
                for t in np.linspace(a,b,16):
                    e.sector(H,'Cell web',o,[(d+.04*D,.806*R),(d+.978*D,.806*R),
                        (d+.978*D,.882*R),(d+.04*D,.882*R)],SATIN,t-.008,t+.008,1,True)
        e.sector(H,'Cascade aft seat',o,[(d+.98*D,h*R+.038*R),(d+.97*D,.811*R),
                 (d+1.07*D,.817*R),(d+1.6*D,.784*R),(d+(3.22 if big else 2.76)*D,.746*R),
                 (d+1.69*D,h*R+.033*R)],GREY,n=56)
        for side in (-1,1):
            span=(pi-arc-.045)/6
            for i in range(6):
                t=side*(arc+(i+.5)*span)
                U=vec(t)
                T=np.cross(X,U)
                p=o-p0*X+h*R*U
                J=e.joint('blocker_d18_%d_%d_%d'%(j,side,i),p,T,rad(68))
                e.extra[-1]['start']=.05
                rows=[]
                length=.164 if big else .215
                for u in (0.,1.):
                    angle=span*.47*(1-.36*u)
                    rows.append([p-length*u*R*X+vec(t+v)*R*(h+b)-h*R*U
                            for b,q in ((0,1),(-.012,-1))
                            for v in np.linspace(-angle,angle,5)[::q]])
                e.skin(J,'Blocker door',rows,STEEL,True,False,True)
                e.rod(J,'Hinge pin',p-T*.094*R,p+T*.094*R,.009*R,SATIN,8)
                e.rod(H,'Hinge saddle',p+U*.017*R,p+U*.07*R,.014*R,STEEL,8)


def praetor(e):
    # Preserve the original PERT profile and travel. Each hinge pin ends
    # below the door hem. Connect it to the liner with a moving cheek.
    for s in e.old:
        p=np.array(s['pv'])*e.scale
        axis=np.array(s['ax'])
        G=e.joint(s['id'],p,axis,s['angle'])
        copy(e,s['e'],G)
        v=geometry([s['e'][1]])[0].reshape(22,23,3)*e.scale
        for j in (-1,1):
            Z=np.array([0.,0.,float(j)])
            edge=0 if np.dot(v[0,0]-p,Z)>0 else -1
            sign=1 if '_up_' in s['id'] else -1
            foot=v[18,edge].copy()
            foot[1]+=sign*.007
            foot[2]=p[2]+j*.354
            e.rod(G,'Hinge shoulder',p+.346*Z,p+.363*Z,.009,STEEL,22)
            e.rod(G,'Hinge end',p+.363*Z,p+.367*Z,.011,SATIN,18)
            e.rod(G,'Reinforced cheek',p+.356*Z,foot,.007,STEEL,12,.009)
        # Small transverse liner stiffeners, sampled on each airframe.
        for row in (6,13):
            a=v[row,2:-2].copy()
            inner=a.copy()
            inner[:,1]-=.008*sign
            e.skin(G,'Liner stiffener',[a+.009*X,inner+.006*X,inner-.006*X,a-.009*X],
                   SATIN,False,True)
