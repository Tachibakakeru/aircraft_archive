"""Sport and two-seat GA cutaways. Dimensions in metres, nose -Z.

See models/blender/ga-sport.md for equipment choices and interpretation.
Only fittings are shared across families. The control paths are defined in
the local frame of the station, including the aft command seat of the NG.
"""
from math import cos, sin, tau, pi, radians
import numpy as np
from executive_interiors import Parts, PALETTE, arc

X, Y, Z = (1,0,0), (0,1,0), (0,0,1)
SIDES = (-1, 1)
DARK, GRAPH, SATIN = 'spRubber', 'spGraphite', 'spSatin'
WHITE, BLACK, STEEL = 'spWhite', 'spInk', 'spMetal'
RED, BLUE, GOLD, BELT = 'spRed', 'spBlue', 'spGold', 'spWeb'
PALETTE.update(
    spRubber=(.019,.024,.031), spGraphite=(.057,.066,.084), spSatin=(.128,.151,.173),
    spWhite=(.852,.872,.879), spInk=(.005,.009,.013), spMetal=(.412,.467,.536),
    spRed=(.756,.027,.012), spBlue=(.021,.256,.652), spGold=(.979,.573,.034),
    spWeb=(.033,.042,.057), spWeave=(.115,.121,.127), spIvory=(.685,.656,.599),
    spOcean=(.024,.052,.132), spAzure=(.048,.11,.25), spDust=(.231,.272,.32),
    spCrimson=(.429,.026,.021), spBrick=(.241,.021,.017), spCord=(.752,.327,.223),
    spSignal=(.077,.748,.318), spSky=(.049,.373,.568), spOchre=(.328,.177,.076))


def sweep(a,m,path,r,flat=0):
    """Transport a tube cross section, or the width axis of a woven strap."""
    path=np.array(path,float)
    delta=np.diff(path,axis=0)
    delta/=np.linalg.norm(delta,axis=1)[:,None]
    rows=[]
    for i,p in enumerate(path):
        t=delta[max(0,i-1)]+delta[min(i,len(delta)-1)]
        t/=np.linalg.norm(t)
        if not i:
            u=np.eye(3)[np.argmin(abs(t))] if not flat else np.array(flat,float)
        u=u-t*(t@u)
        u/=np.linalg.norm(u)
        v=np.cross(t,u)
        if flat:
            w=np.linalg.norm(flat)/2
            rows.append([p+u*w*j+v*r*k for j,k in ((-1,-1),(1,-1),(1,1),(-1,1))])
        else:
            rows.append([p+r*(u*cos(j*tau/10)+v*sin(j*tau/10)) for j in range(10)])
    # The last ring may return behind the first one.
    vertices,faces=a.groups[m]
    off=len(vertices)
    n=len(rows[0])
    for i,row in enumerate(rows):
        end=len(vertices)
        vertices.extend(row)
        if i:
            for j in range(n):
                b,c=end+j,end+(j+1)%n
                faces.extend(((b-n,c-n,c),(b-n,c,b)))
    for j in range(1,n-1):
        faces.extend(((off,off+j+1,off+j),(end,end+j,end+j+1)))


def plate(a,m,x,y,z,w,h,d,r=.009):
    a.loft(m,[[(x+u,y+v,z+b) for u,v in arc(w,h,r,4)] for b in (-d/2,d/2)])


def rivets(a,x,y,z,w,h):
    for i in SIDES:
        for j in SIDES:
            a.pin(STEEL,x+w*i,y+j*h,z,.0021,.0017)


def screen(o,a,kind,x,y,z,w,h,keys=True):
    plate(a,DARK,x,y,z+.008,w+.038,h+.032,.017)
    plate(a,BLACK,x,y,z+.017,w+.005,h+.005,.005,.003)
    o.displays.append(dict(kind=kind,centre=[x,y,z+.020],w=w,h=h))
    for s in SIDES:
        xx=x+s*(w/2+.010)
        yy=y-h/2+.005
        a.pin(STEEL,xx,yy,z+.016,.007,.004)
        a.pin(BLACK,xx,yy,z+.020,.006,.012)
        if keys:
            for i in range(5):
                a.box(SATIN,(xx,yy+.019+i*(h-.034)/4,z+.018),(.009,.008,.004))
        a.pin(SATIN,xx,y+h/2+.009,z+.016,.002,.002)
    for i in range(5):
        a.box(GRAPH,(x+w*(i-2)*.17,y-h/2-.009,z+.018),(w*.115,.006,.005))


def dial(a,x,y,z,r,angle=.9,mode='scale'):
    for col,scale,d,h in [(DARK,1.13,0,.008),(STEEL,1.02,.008,.002),(BLACK,.965,.010,.003)]:
        a.rod(col,(x,y,z+d),(x,y,z+d+h),r*scale,32)
    if mode=='vent':
        a.pin(GRAPH,x,y,z+.013,r*.8,.005)
        a.box(BLACK,(x,y,z+.019),(1.39*r,r*.29,.003))
        return
    if mode=='horizon':
        for s,col in zip(SIDES,('spOchre','spSky')):
            a.loft(col,[[(x+r*.82*cos(t),y+s*r*.82*sin(t),z+d)
                         for t in np.linspace(0,pi,17)] for d in (.013,.014)])
        a.box(WHITE,(x,y,z+.015),(r*1.68,.002,.001))
        for s in SIDES:
            for j in (1,2,3):
                a.box(WHITE,(x,y+s*r*j*.17,z+.015),(r*(.51 if j==2 else .28),.0012,.001))
            a.box(GOLD,(x+s*.39*r,y,z+.016),(r*.54,.003,.002))
        return
    for i,t in enumerate(np.linspace(-2.42,2.42,25 if r>.028 else 13)):
        col=RED if i>=22 else ('spSignal' if mode=='engine' and 9<=i<=19 else WHITE)
        a.rod(col,(x+r*.9*sin(t),y+r*.9*cos(t),z+.014),
              (x+r*(.68 if i%3==0 else .79)*sin(t),y+r*(.68 if i%3==0 else .79)*cos(t),z+.014),.00085,5)
    a.rod(WHITE,(x,y,z+.016),(x+r*.74*sin(angle),y+r*.74*cos(angle),z+.016),.00125,6)
    a.pin(STEEL,x,y,z+.015,r*.12,.003)
    a.box(SATIN,(x,y-r*.41,z+.014),(.55*r,.095*r,.0015))
    if r>.03:
        for n in range(-2,3):
            t=n*.93
            u,v=x+.54*r*sin(t),y+.54*r*cos(t)
            a.box(WHITE,(u,v,z+.014),(r*.062,r*.081,.0009))


def radio(a,x,y,z,w=.146,h=.035):
    plate(a,DARK,x,y,z+.006,w,h,.015,.004)
    a.box(BLACK,(x,y,z+.014),(w*.66,h*.72,.003))
    for s in SIDES:
        a.pin(SATIN,x+s*w*.414,y,z+.013,.008,.007)
        a.pin(BLACK,x+s*w*.414,y,z+.019,.005,.008)
        for j in range(5):
            a.box(('spSky',WHITE)[s>0],(x+s*w*(.056+j*.054),y+.002,z+.016),
                  (w*.031,h*(.25 if j!=3 else .08),.001))


def switches(o,a,x,y,z,n,step=.024,toggles=(),rocker=False):
    for i in range(n):
        xx=x+i*step
        b=Parts() if i<len(toggles) else a
        if rocker:
            plate(a,BLACK,xx,y,z+.003,.020,.033,.007,.003)
            plate(b,GRAPH,xx,y,z+.016,.016,.026,.008,.002)
            b.box('spSignal' if i<len(toggles) else STEEL,(xx,y+.007,z+.020),(.010,.003,.002))
        else:
            a.pin(STEEL,xx,y,z,.006,.005)
            a.pin(DARK,xx,y,z+.005,.0045,.002)
            b.rod(STEEL,(xx,y,z+.009),(xx,y+.006,z+.021),.0019,8)
            b.rod(WHITE,(xx,y+.006,z+.021),(xx,y+.008,z+.025),.0026,8)
        a.box(WHITE,(xx,y+(.021 if rocker else .012),z+.001),(.011,.0015,.0014))
        if b is not a:
            ch=toggles[i]
            o.joint(b,'Panel '+ch,ch,(xx,y,z+(.016 if rocker else .009)),X,
                    radians(19 if rocker else 53))


def panel(a,z,columns,col=GRAPH,lip=DARK):
    """Laterally loft the eyebrow, knee arches and radio well as one fascia."""
    rows=[]
    path=[]
    for x,b,t in columns:
        rows.append([(x,b,z-.125),(x,b,z-.008),(x,b+.008,z),(x,t-.008,z),
                     (x,t,z-.009),(x,t-.007,z-.125)])
        path.append((x,t,z+.005))
    a.loft(col,rows)
    sweep(a,lip,path,.013)
    sweep(a,lip,[(x,y-.013,z-.112) for x,y,z in path],.009)
    for s in SIDES:
        a.line(lip,.009,(s*.072,.04,z-.07),(s*.072,.413,z-.087))


def lever(o,name,ch,base,length,rest,travel,colour,width=.041,rad=.014,stem=STEEL):
    x,y,z=base
    b=Parts()
    u,v=cos(radians(rest)),sin(radians(rest))
    b.rod(stem,base,(x,y+length*u,z+length*v),.008,10)
    b.pin(GRAPH,x-.011,y,z,.016,.022,0)
    b.pin(colour,x-width/2,y+length*u,z+length*v,rad,width,0)
    b.pin(STEEL,x-width*.12,y+length*u,z+length*v,rad*1.03,width*.24,0)
    for s in SIDES:
        b.pin(SATIN,x+s*width*.5-.001,y+length*u,z+length*v,rad*.62,.002,0)
        b.pin(STEEL,x+s*.011-.001,y,z,.008,.002,0)
    if ch in ('flaps','spoilers'):
        # Thumb latch at the end of the handgrip.
        b.rod(stem,(x,y+u*(length-.058),z+v*(length-.058)),
              (x,y+u*(length-.014),z+v*(length-.014)),.013,12)
        b.rod(STEEL,(x,y+u*(length+rad*.86),z+v*(length+rad*.86)),
              (x,y+u*(length+rad+.01),z+v*(length+rad+.01)),.007,10)
    o.joint(b,name,ch,base,X,radians(travel))


def controls(o,k,tag,x,z,foot,spacing,h,roll,pitch):
    """Paired rudders, individual brake tops and the entire articulated stick."""
    ng=k=='extrang'
    pip=k in ('velise','explorer')
    icon=k=='icona5'
    cub=k in ('xcub','carboncub')
    y=.145 if pip else .068
    a=Parts()
    for s in SIDES:
        px=x+s*spacing
        b=Parts()
        py=.047 if not icon else .062
        top=.154 if pip else (.184 if cub else .162)
        a.box(DARK,(px,.012,foot+.045),(.097,.017,.204))
        for j in SIDES:
            a.box(STEEL if pip else SATIN,(px+j*.046,.026,foot+.045),(.006,.012,.217))
        b.pin(SATIN,px-.042,py,foot,.011,.084,0)
        for sign in SIDES:
            a.box(GRAPH,(px+sign*.046,py*.5,foot),(.006,py,.036))
            a.pin(STEEL,px+sign*.048-.003,py,foot,.009,.006,0)
        for i in range(5):
            a.box(GRAPH,(px,.021,foot+.052+i*.019),(.073,.003,.006))
        if not pip:
            for j in SIDES:
                b.rod(STEEL,(px+j*.027,py,foot),(px+j*.037,top,foot-.031),.005)
        if pip:
            # The photographs of both SW variants show a metal bar extending
            # outboard from a single upright, below a short toe brake.
            stem=px-s*.031
            b.rod(STEEL,(stem,py,foot),(stem,top,foot-.022),.009)
            b.rod(SATIN,(stem+s*.016,py,foot),(stem,top-.021,foot-.022),.003)
            b.pin(STEEL,min(stem,stem+s*.094),top,foot-.022,.008,.094,0)
            b.pin(GRAPH,stem-.012,top,foot-.022,.012,.024,0)
            b.line(STEEL,.005,(stem,top,foot-.022),(stem+s*.014,top+.037,foot-.036))
            b.box(STEEL,(stem+s*.025,top+.038,foot-.036),(.05,.006,.03))
        elif ng:
            b.pin(STEEL,px-.047,top,foot-.031,.008,.094,0)
            b.pin(DARK,px-.029,top,foot-.031,.009,.058,0)
            b.line(STEEL,.004,(px,top,foot-.031),(px,top+.039,foot-.048))
            b.box(SATIN,(px,top+.041,foot-.048),(.048,.007,.026))
        elif icon:
            # A5: cut-through upper frame and a separate ribbed lower bar.
            for v in (top-.027,top+.019):
                b.box(STEEL,(px,v,foot-.03),(.084,.007,.008))
            for d in SIDES:
                b.rod(STEEL,(px+d*.039,top-.027,foot-.03),
                      (px+d*.039,top+.019,foot-.03),.0035)
                b.rod(STEEL,(px+d*.015,top-.027,foot-.03),
                      (px+d*.032,top+.019,foot-.03),.004)
                b.rod(STEEL,(px+d*.015,top-.027,foot-.03),
                      (px+d*.003,top+.019,foot-.03),.004)
            plate(b,SATIN,px,top-.043,foot-.027,.086,.024,.011,.005)
            for j in range(10):
                b.box(STEEL,(px-.036+j*.008,top-.043,foot-.02),(.003,.016,.003))
        else:
            # Perforated brake plates. The webs and the ribs are solid while
            # the openings pass through to the backing bars.
            for d in SIDES:
                b.box(SATIN,(px+d*.033,top-.028,foot-.027),(.012,.1,.009))
            b.box(SATIN,(px,top-.028,foot-.027),(.03,.1,.009))
            for j in range(5):
                v=top-.072+j*.022
                b.box(SATIN,(px,v,foot-.027),(.054,.012,.009))
                if j<4:
                    b.box(GRAPH,(px,v,foot-.021),(.069,.006,.004))
        if cub:
            # Same brake plate on both Cub studies. SS photographs show
            # the mounting row more clearly than the darker XCub footwell.
            for d in SIDES:
                b.pin(STEEL,px+d*.031,top+.013,foot-.024,.004,.006)
                b.rod(GRAPH,(px+d*.031,top-.073,foot-.034),
                       (px+d*.031,top+.012,foot-.034),.004)
        elif pip:
            for j in range(3):
                b.box(GRAPH,(stem+s*.025,top+.042,foot-.046+j*.01),(.042,.003,.003))
            b.pin(GRAPH,stem+s*.085,top,foot-.022,.009,.009,0)
        o.joint(b,tag+(' left pedal' if s<0 else ' right pedal'),'rudder',
                (px,py,foot),X,radians(-s*(16 if cub else 19)))
    a.pin(DARK,x,.008,z,.062,y-.015,1)
    a.pin(SATIN,x,y-.009,z,.052,.006,1)
    for t in np.arange(8)*tau/8:
        a.pin(STEEL,x+.044*cos(t),y-.003,z+.044*sin(t),.002,.0016,1)
    a.pin(BLACK,x,y-.004,z,.022,.006,1)
    b=Parts()
    pivot=(x,y+.008,z)
    lean={'extrang':.031,'icona5':.015,'xcub':.022,'carboncub':.003,'velise':.053,'explorer':.042}[k]
    col=RED if ng else (WHITE if icon else DARK)
    if ng or pip or icon:
        b.loft('spCrimson' if ng else DARK,[[(x+r*cos(t),y+d,z+r*sin(t)+lean*d/h)
                                              for t in np.arange(14)*tau/14]
                                             for r,d in ((.049,.017),(.045,.024),(.035,.031),
                                                         (.038,.039),(.025,.051),(.018,.068))])
    grip=z+lean
    sweep(b,STEEL if pip or k=='carboncub' else GRAPH,
          [pivot,(x,y+.097,z),(x,h-.177,grip),(x,h-.021,grip)],.011)
    profile=[(.014,-.134),(.024,-.128),(.017,-.112),(.015,-.078),(.019,-.046),
             (.026 if icon else .020,-.026),(.023,-.010),(.018,0)]
    if k=='carboncub':
        profile=[(.012,-.153),(.013,-.149),(.013,-.013),(.011,-.004),(.007,0)]
        col=STEEL
    elif pip:
        profile=[(.018,-.135),(.021,-.129),(.019,-.016),(.021,-.006),(.017,0)]
    b.loft(col,[[(x+r*cos(t),h+d,grip+r*sin(t)) for t in np.arange(14)*tau/14] for r,d in profile])
    if pip or k=='carboncub':
        # Single crown button. Velis has a foam sleeve, Explorer has collars,
        # and the bare SS tube ends in a much narrower rounded cap.
        if pip:
            b.pin(STEEL if k=='velise' else GRAPH,x,h,grip,.017,.003,1)
        if k=='explorer':
            for d in (-.122,-.026,-.013):
                b.pin(GRAPH,x,h+d,grip,.021,.004,1)
        b.pin(BLACK,x,h+.001 if pip else h-.001,grip,.005,.006,1)
    elif k=='xcub':
        # Recessed thumb switch on the flared upper face.
        plate(b,GRAPH,x,h-.018,grip+.014,.035,.047,.014)
        plate(b,BLACK,x,h-.02,grip+.022,.022,.033,.005)
        b.pin(RED,x,h-.012,grip+.024,.006,.006)
        b.pin(SATIN,x,h-.03,grip+.024,.007,.006)
        b.box(DARK,(x,h-.034,grip-.021),(.011,.027,.009))
    else:
        b.pin(STEEL if not icon else DARK,x,h,grip,.017,.004,1)
        b.pin(RED if not ng else BLACK,x+.005,h+.004,grip,.005,.006,1)
        b.box(SATIN,(x-.008,h+.005,grip),(.007,.006,.012))
        b.box(DARK,(x,h-.034,grip-.021),(.011,.027,.009))
    o.joint(b,tag+' stick','ailerons',pivot,Z,radians(-roll))
    o.rig[-1]['pitch']=radians(pitch)
    o.save(a,'Pedestal '+tag+' rails')


def seat(o,k,tag,x,z,w,y,h,rake):
    """Contoured seat, anchored webbing and latch. z is the cushion centre."""
    a=Parts()
    ng=k=='extrang'
    icon=k=='icona5'
    sling=k=='carboncub' and tag=='Rear'
    pip=k in ('velise','explorer')
    hide,centre={
        'xcub':(GRAPH,'spWeave'), 'carboncub':(DARK,'spWeave'),
        'extrang':('spCrimson',RED), 'icona5':('spIvory',SATIN),
        'velise':('spOcean','spAzure'), 'explorer':(DARK,'spCrimson')}[k]
    d=.361 if sling else (.38 if ng else .405)
    back=z+d*.45
    def at(u,t,depth=0):
        return (x+u,y+t*h,back+t*rake+depth)
    if sling:
        a.pin(GRAPH,-.309,y-.086,z-.182,.015,.618,0)
        a.pad(DARK,(x,y-.077,z),(w+.028,.025,d+.012),.015,1)
        for s in SIDES:
            xx=s*.144
            sweep(a,BELT,[(xx,.024,z-.131),(xx,y-.087,z-.209),(xx,y-.066,z-.185),
                          (xx,y-.062,z+.17)],.002,(.039,0,0))
            a.box(STEEL,(xx,.136,z-.18),(.046,.031,.012))
            # Double return and adjuster around the rear sling crossbar.
            a.rod(STEEL,(xx-.025,y-.086,z-.203),(xx+.025,y-.086,z-.203),.007)
            for r in SIDES:
                a.rod(STEEL,(xx+r*.021,.13,z-.185),(xx+r*.021,.13,z-.163),.004)
            for j in range(4):
                a.box(SATIN,(xx,y-.05,z-.108+j*.011),(.029,.002,.003))
    elif pip or icon:
        a.loft(WHITE if pip else GRAPH,[[(x+u,v+y*t,z+q) for u,q in arc(w*scale,d,.055)]
                                        for t,scale,v in [(0,.78,0),(.32,.92,0),(.73,1,0)]])
    else:
        for s in SIDES:
            xx=x+s*w*.325
            for j in SIDES:
                a.rod(STEEL if k=='carboncub' else GRAPH,(xx,.016,z+j*.171),
                      (xx,y-.056,z+j*.128),.014)
            a.box(GRAPH,(xx,.023,z),(.039,.027,d+.038))
        a.pad(DARK,(x,y-.079,z),(w,.032,d),.027,1)
    a.pad(hide,(x,y-.041,z),(w,.082,d),.049,1,.017)
    a.pad(centre,(x,y-.006,z-.017),(w*.683,.039,d-.055),.035,1,.011)
    profiles={
        'xcub':[(0,.86),(.23,.93),(.55,1),(.82,.94),(.95,.78),(1,.59)],
        'carboncub':[(0,.91),(.31,1),(.88,.97),(1,.85)] if not sling else [(0,1),(.41,.9),(.97,.89),(1,.87)],
        'extrang':[(0,.88),(.31,1),(.59,.96),(.76,.75),(.88,.54),(1,.45)],
        'icona5':[(0,.84),(.25,.96),(.55,1),(.74,.84),(.8,.56),(.95,.53),(1,.42)],
        'velise':[(0,.94),(.48,1),(.73,.989),(.951,.76),(1,.59)],
        'explorer':[(0,.88),(.28,.97),(.65,1),(.78,.91),(.97,.72),(1,.52)]}
    thick=.032 if sling else .090
    a.loft(hide,[[at(u,t,v) for u,v in arc(w*s,thick,.027)] for t,s in profiles[k]])
    if not sling:
        for s in SIDES:
            a.loft(hide,[[at(u+s*w*c,t,v-.049) for u,v in arc(w*.156*f,.09*f,.024)]
                         for t,c,f in [(0,.405,.52),(.17,.419,1),(.49,.399,.95),(.72,.35,.41)]])
            a.pad(hide,(x+s*w*.41,y-.003,z),(.072,.074,d*.93),.035,1,.017)
    cap=.686 if pip or icon else .861
    off=-thick/2-.003
    a.loft(centre,[[at(u,t,off+v) for u,v in arc(w*c,.031,.011)] for t,c in
                   [(.036,.61),(.226,.672),(.581,.614),(cap,.49)]])
    if pip:
        a.pad(centre,at(0,.842,-.054),(w*.639,.223,.043),.047,2,.013)
        a.pad(hide if k=='explorer' else 'spAzure',at(0,.842,-.097),(.164,.141,.069),.034,2,.014)
        a.line(DARK,.0025,at(0,.09,off-.016),at(0,.658,off-.016))
    elif icon:
        a.pad(GRAPH,at(0,.897,-.042),(w*.448,.161,.062),.036,2,.012)
        for t in (.22,.28,.34,.4,.46,.52):
            a.line(GRAPH,.0029,at(-.115,t,off-.016),at(.115,t,off-.016))
    elif ng:
        # Stitched lozenges clipped at the edges of the insert.
        for s in SIDES:
            for j in range(-3,9):
                t=max(.095,j*.093-.135)
                q=min(.76,j*.093+.135)
                if q>t+.02:
                    a.line('spCord',.0016,at(s*(t-j*.093)*.79,t,off-.016),
                           at(s*(q-j*.093)*.79,q,off-.016))
            for j in range(4):
                a.line('spCord',.0014,(x+s*(.031+j*.029),y+.015,z-.164),
                       (x+s*(.031+j*.029),y+.015,z+.105))
        a.pad('spCrimson',at(0,.927,-.052),(.163,.103,.041),.019)
    elif k=='xcub':
        a.pad(hide,at(0,.852,-.05),(.222,.113,.055),.031,2,.013)
        a.pad(centre,at(0,.873,-.08),(.121,.052,.009),.021)
        for s in SIDES:
            sweep(a,'spDust',[at(s*w*c,t,-.069) for t,c in
                              ((.047,.289),(.372,.333),(.648,.281),(.771,.244))],.0018)
    else:
        for j in range(-3,4):
            a.line(GRAPH,.003,at(j*.033,.098,off-.016),at(j*.033,.778,off-.016))
            a.line(GRAPH,.003,(x+j*.033,y+.014,z-.162),(x+j*.033,y+.014,z+.105))
    if k=='xcub':
        # Sculpted shoulder inlay, two outer seams and a split lower bolster.
        for s in SIDES:
            a.line(SATIN,.004,at(s*.168,.684,-.055),at(s*.14,.776,-.052),
                   at(s*.11,.878,-.062),at(s*.09,.93,-.05))
            a.pad('spWeave',at(s*.135,.77,-.059),(.044,.078,.024),.018)
            a.rod('spDust',(x+s*.121,y+.014,z-.169),(x+s*.121,y+.014,z+.11),.002)
    elif k=='velise':
        for s in SIDES:
            # The two narrow shoulder straps emerge together below the head pad.
            plate(a,DARK,*at(s*.051,.709,-.082),.068,.021,.011)
            for u in (-.027,.027):
                a.pin(STEEL,*at(s*.051+u,.709,-.094),.004,.008)
            a.line('spOcean',.003,at(s*.109,.059,-.064),at(s*.127,.199,-.066),
                   at(s*.114,.58,-.064),at(s*.089,.676,-.063))
            a.pad('spOcean',at(s*.096,.844,-.085),(.029,.128,.057),.014)
    elif k=='explorer':
        for s in SIDES:
            # The red insert is split into two lobes around a dark seat spine.
            sweep(a,GRAPH,[at(s*.146,.075,-.058),at(s*.154,.236,-.067),
                           at(s*.134,.57,-.062),at(s*.087,.69,-.052)],.004)
            a.line('spBrick',.003,(x+s*.13,y+.013,z-.158),
                   (x+s*.138,y+.013,z+.016),at(s*.128,.083,-.064))
            a.rod(SATIN,at(s*.107,.733,-.081),at(s*.086,.822,-.078),.009)
        a.rod(DARK,(x,y+.013,z-.179),(x,y+.013,z+.144),.008)
        a.rod(DARK,at(0,.04,-.064),at(0,.681,-.064),.008)
    elif ng:
        for s in SIDES:
            # Angled shoulder slots and a second row of stitching on each bolster.
            plate(a,DARK,*at(s*.075,.778,-.06),.069,.043,.015,.012)
            plate(a,BLACK,*at(s*.075,.778,-.071),.056,.018,.011,.006)
            for u in (.138,.145):
                a.line('spCord',.002,at(s*u,.051,-.079),at(s*(u+.017),.204,-.089),
                       at(s*u,.479,-.09),at(s*(u-.013),.662,-.077))
    elif icon:
        for s in SIDES:
            a.line(WHITE,.006,at(s*.171,.114,-.081),at(s*.18,.438,-.092),
                   at(s*.164,.621,-.076),at(s*.113,.767,-.05))
            a.pad(GRAPH,at(s*.111,.785,-.052),(.033,.069,.036),.014)
    # Independent lap halves. A5 has diagonal, inertia-reel belts.
    buckle=x+(-.148 if x>0 else .148) if icon else x
    latch=(buckle,y+.067,z+.039)
    for s in SIDES:
        edge=x+s*w*.415
        sweep(a,BELT,[(edge,y-.036,z+.087),(edge,y+.054,z+.062),latch],.0024,(0,0,.043))
        if icon and s*x<0:
            continue
        top=.72 if pip else (.78 if icon else 1)
        dx=s*(.048 if pip else (.156 if icon else .084))
        route=([at(dx,top,.011)] if pip or icon else
               [at(dx,.835,.066),at(dx,.986,.065),at(dx,1.024,.038),at(dx,1.025,-.041)])
        route.extend([at(dx,top-.034,off-.043),at(dx*.93,.56,off-.043),
                      ((x+dx+buckle)*.5,y+.245,z+.074),latch])
        sweep(a,BELT,route,.0026,(.042 if not ng else .053,0,0))
        a.box(STEEL,route[-3],(.051,.024,.011))
        a.box(DARK,(route[-3][0],route[-3][1],route[-3][2]-.006),(.038,.013,.004))
    if ng:
        for s in SIDES:
            sweep(a,DARK,[(x+s*.192,y+.025,z-.044),(x+s*.101,y+.051,z-.021),latch],.003,(0,0,.05))
        sweep(a,BELT,[(x,y-.051,z-.201),(x,y+.029,z-.19),latch],.002,(.047,0,0))
    # Piped cushion perimeter and end plates of the lap belt reels.
    perimeter=[(x+u,y-.011,z+q) for u,q in arc(w+.001,d+.001,.049,8)]
    sweep(a,'spDust' if not ng else 'spCord',perimeter+[perimeter[0]],.0019)
    for s in SIDES:
        a.pin(STEEL,x+s*w*.457-.007,y+.008,z+.077,.026,.014,0)
        a.pin(BLACK,x+s*w*.457-.01,y+.008,z+.077,.016,.02,0)
    a.pin(STEEL,buckle,y+.068,z+.011,.032,.028)
    a.pin(RED,buckle,y+.068,z+.004,.022,.01)
    a.box(WHITE,(buckle,y+.068,z+.003),(.022,.006,.002))
    o.save(a,'Cabin '+tag+' seat')


def tub(a,w,sill,sections,col):
    """Rounded chine and curved lower side shells. End lofts are separate
    from the floor so that a door opening has no hidden lining across it."""
    a.loft(DARK,[[(u,v-.017,z) for u,v in arc(2*r-.042,.038,.014)] for z,r in sections])
    for s in SIDES:
        rows=[]
        for z,r in sections:
            path=[(s*(r-.097+.097*sin(t)),.131*(1-cos(t)),z)
                  for t in np.linspace(0,pi/2,10)]
            if sill>.132:path.append((s*r,sill,z))
            rows.append(path+[(x-s*.02,y+.01,z) for x,y,z in path[::-1]])
        # Slightly curved skin, narrow strips have planar end caps.
        for i in range(len(rows[0])//2-1):
            a.loft(col,[[r[i],r[i+1],r[-i-2],r[-i-1]] for r in rows])
        sweep(a,GRAPH,[(s*r,sill,z) for z,r in sections],.012)
    for (z,r) in (sections[0],sections[-1]):
        plate(a,col,0,sill*.5,z,r*2-.024,sill,.023,.046)


def luggage(a,w,y,z,depth,tall,col):
    a.pad(GRAPH,(0,y-.018,z),(w*2,.037,depth),.033,1)
    for s in SIDES:
        a.box(SATIN,(s*(w-.027),y+.047,z),(.025,.091,depth-.022))
    plate(a,col,0,y+tall*.5,z+depth/2,2*w,tall,.029,.052)
    for j in range(-2,3):
        a.box(DARK,(j*w*.348,y+.004,z),(.018,.007,depth-.044))
    for s in SIDES:
        for t in SIDES:
            a.pin(STEEL,s*(w-.061),y+.004,z+t*depth*.344,.017,.005,1)
            a.pin(DARK,s*(w-.061),y+.009,z+t*depth*.344,.011,.004,1)
        a.rod(BELT,(s*w*.897,y+.01,z-depth*.45),(s*w*.897,y+tall*.54,z-depth*.42),.006)
        a.rod(GRAPH,(s*w*.897,y+tall*.54,z-depth*.42),(s*(w-.03),y+.069,z-depth*.4),.005)
    for j in range(7):
        x=-w*.9+j*w*.253
        a.line('spDust',.003,(x,y+.01,z-depth*.45),(x+.247*w,y+tall*.54,z-depth*.42))
        a.line(BELT,.003,(x+.247*w,y+.01,z-depth*.45),(x,y+tall*.54,z-depth*.42))
    a.rod(BELT,(-w*.92,y+tall*.54,z-depth*.42),(w*.92,y+tall*.54,z-depth*.42),.011)


def split_frame(a,m,x,z0,z1,y0,y1,r):
    for y in (y0,y1):
        a.rod(m,(x,y,z0),(x,y,z1),r)
    for z in (z0,z1):
        a.rod(m,(x,y0,z),(x,y1,z),r)


def cameras(o,views):
    labels=[]
    for text,eye,aim,fov in views:
        o.view(eye,aim,fov)
        labels.append(text.split('|'))
    return labels


def cub(o,ss):
    k='carboncub' if ss else 'xcub'
    w,h,station=(.369,1.231,.929) if ss else (.386,1.282,.985)
    end=station+.884
    z=-.565 if ss else -.609
    sill=.675 if ss else .706
    crown=h-.042
    a=Parts()
    col=GRAPH if ss else SATIN
    tub(a,w,.136,[(-.963,.266),(-.731,w-.035),(-.486,w),(.47,w),
                  (station+.331,w-.005),(end,w-.097)],col)
    plate(a,GRAPH,0,.402,-.948,.518,.811,.024,.067)
    for s in SIDES:
        x=s*w
        a.rod(DARK,(x,.13,-.51),(x,crown,-.51),.018)
        a.line(DARK,.016,(x,sill,-.516),(s*.257,.787,-.851),(s*.044,h-.036,-.464))
        a.rod(DARK,(x,crown,-.523),(x,crown,station+.208),.017)
        a.rod(GRAPH,(x,.145,.55),(x,crown,.55),.021)
        a.loft(col,[[(s*(r+b),y,zz) for y,b in ((.124,-.018),(.124,.005),(sill,.005),(sill,-.018))]
                    for zz,r in ((-.937,.266),(-.731,w-.035),(-.517,w))])
        if s<0:
            a.pad(GRAPH,(x+.012,(sill+.119)/2,.02),(.032,sill-.119,1.034),.019,0)
            a.rod(DARK,(x,sill,-.518),(x,sill,.535),.015)
        # Rear quarter-light and its aft diagonal are above the shelf.
        a.line(DARK,.015,(x,crown,station+.195),(s*(w-.063),sill,end-.025),(x,sill,.54))
        a.line(col,.014,(x,crown,.55),(x,sill,station+.215))
        a.line(DARK,.014,(x,.13,.55),(x,sill,station+.149))
        a.pad(col,(x,.409,.889),(.028,.548,.656),.026,0)
        if s<0:
            a.pad(col,(x,.412,(end+1.2)/2),(.026,.54,end-1.19),.037,0)
        glass=Parts()
        split_frame(glass,GRAPH if ss else DARK,x,-.473,.508,sill+.032,crown-.036,.011)
        glass.box(STEEL,(x-s*.011,sill+.039,.417),(.021,.044,.014))
        o.joint(glass,'Right window' if s>0 else 'Left window',
                'cabin_doors' if s>0 else 'service_door',(x,crown-.036,0),Z,s*radians(89))
        for zz in (-.3,.306):
            a.line(SATIN,.009,(x,crown,zz),(x,crown-.019,zz))
        a.line(DARK,.011,(x,crown,station+.18),(-x,crown+s*.015,.554))
    for zz in (-.505,.55,station+.187):
        a.rod(DARK,(-w,crown,zz),(w,crown,zz),.017)
    if not ss:
        for s in SIDES:
            a.pad(GRAPH,(s*(w-.062),h-.038,.31),(.105,.032,1.58),.02,1)
    a.pad(col,(0,h-.054,station+.22),(w*1.88,.044,.193 if ss else .236),.044,1)
    for s in SIDES:
        # Seams and anchor rail around the split sill and baggage hatch.
        a.rod(GRAPH,(s*w,.151,1.227),(s*w,sill,1.227),.014)
        a.line(DARK,.015,(s*w,.151,1.227),(s*w,.151,end),(s*w,sill,end),(s*w,sill,1.227))
        a.box(col,(s*(w-.026),.408,end),(.082,.516,.022))
        a.rod(GRAPH,(s*w,.137,1.28),(s*w,.137,end),.021)
        a.rod(GRAPH,(s*w,.685,1.28),(s*w,.685,end),.017)
        for i in range(6):a.pin(STEEL,s*w-.022,.242,.61+i*.095,.004,.042,0)
        a.rod(DARK,(s*.044,h-.036,-.464),(s*.106,crown,-.505),.015)
    o.save(a,'Cabin Cub truss')
    b=Parts()
    b.pad(GRAPH if ss else SATIN,(w,(sill+.143)/2,.017),(.032,sill-.173,.982),.036,0)
    split_frame(b,DARK,w-.018,-.464,.493,.179,sill-.037,.014)
    b.pin(STEEL,w-.049,sill-.092,-.287,.028,.033,0)
    b.line(BLACK,.012,(w-.052,sill-.092,-.287),(w-.052,sill-.078,-.178))
    if ss:b.rod(GRAPH,(w-.027,.19,-.42),(w-.027,sill-.043,.48),.012)
    else:b.pad(DARK,(w-.028,.336,.075),(.028,.229,.593),.044,0)
    o.joint(b,'Fold down entry','cabin_doors',(w+.012,.158,0),Z,radians(-117))
    b=Parts()
    b.pad(col,(w,.417,(end+1.226)/2),(.026,.455,end-1.306),.028,0)
    b.pin(STEEL,w-.025,.256,end-.121,.019,.02,0)
    o.joint(b,'Baggage flap','cargo_aft',(w,.659,end),Z,radians(91))
    seat(o,k,'Front',0,0,.426 if ss else .448,.296,.536 if ss else .588,.085)
    seat(o,k,'Rear',0,station,.462,.324,.532 if ss else .566,.076)
    a=Parts()
    luggage(a,w-.059,.267,station+.608,.513,.463 if ss else .53,col)
    if not ss:
        a.pad(DARK,(0,.701,.355),(.254,.185,.039),.021)
        screen(o,a,'nav',0,.701,.375,.196,.129)
        a.pin(GRAPH,0,.688,.273,.033,.071)
    o.save(a,'Cabin Cub shelf')
    controls(o,k,'Pilot',0,-.311,-.742,.139,.567 if ss else .586,13 if ss else 14,9)
    controls(o,k,'Tandem',0,station-.317,station-.791,.261 if ss else .272,.526 if ss else .549,12,8)
    a=Parts()
    if ss:
        panel(a,z,[(-.341,.612,.639),(-.313,.614,.702),(-.266,.617,.763),
              (-.199,.596,.817),(-.117,.544,.858),(-.06,.527,.868),(0,.527,.873),
              (.06,.527,.868),(.117,.544,.858),(.199,.596,.817),(.266,.617,.763),
              (.313,.614,.702),(.341,.612,.639)],SATIN)
        for x,y,r,angle in ((-.194,.681,.037,.44),(-.131,.738,.038,1.08),(.134,.748,.037,2),(.202,.686,.038,.37)):
            if x==-.194:
                a.rod(DARK,(x,y,z),(x,y,z+.013),.044,32)
                o.displays.append(dict(kind='dial',centre=[x,y,z+.014],w=.077,h=.077))
            else:dial(a,x,y,z,r,angle,'engine' if x>.19 else 'scale')
        plate(a,GRAPH,0,.677,z+.003,.176,.235,.009,.016)
        radio(a,0,.586,z+.008)
        a.pad(DARK,(0,.693,z+.015),(.123,.067,.022),.011)
        for s in SIDES:a.pin(STEEL,s*.041,.694,z+.024,.008,.022)
        # Mechanical fit with a central removable instrument bracket.
        for t in SIDES:
            a.box(STEEL,(t*.067,.694,z+.019),(.008,.061,.028))
            a.pin(GRAPH,t*.041,.694,z+.044,.013,.01)
            a.rod(STEEL,(t*.047,.687,z+.055),(t*.035,.701,z+.055),.0016)
            for i in range(2):
                a.pin(STEEL,t*(.131+i*.062),.621+i*.004,z,.009,.013)
        switches(o,a,-.096,.819,z,11,.0192,('display','light'))
        for s in SIDES:
            plate(a,BLACK,s*.243,.742,z+.003,.032,.018,.007,.004)
            a.box('spSignal',(s*.243,.742,z+.008),(.021,.007,.002))
    else:
        panel(a,z,[(-.356,.581,.655),(-.325,.612,.733),(-.258,.609,.809),
                   (-.168,.553,.863),(-.133,.499,.878),(0,.493,.903),
                   (.145,.498,.876),(.217,.579,.839),(.285,.609,.777),(.357,.592,.658)],SATIN)
        screen(o,a,'pfd',0,.704,z,.218,.15)
        screen(o,a,'standby',-.205,.666,z,.071,.06,False)
        plate(a,GRAPH,.208,.657,z+.003,.121,.101,.011)
        rivets(a,.208,.657,z+.009,.052,.041)
        for i in range(3):
            for j in range(2):
                u=.177+.031*i
                v=.638+.035*j
                a.pin(BLACK,u,v,z+.008,.011,.008)
                a.pin(SATIN,u,v,z+.016,.007,.011)
                a.box(WHITE,(u,v-.012,z+.011),(.016,.002,.002))
        for i in range(6):
            a.box(WHITE,(-.225+i*.024,.786,z+.002),(.015,.002,.003))
        radio(a,0,.55,z,.207,.054)
        switches(o,a,-.233,.748,z,4,.026,('display','light'),True)
        switches(o,a,.143,.747,z,5,.025,(),True)
        for s in SIDES:
            for j in range(3):a.pin(BLACK,s*(.267+j*.022),.642,z,.008,.014)
    for x,c in [(-.29,RED),(.286,BLACK)]:
        a.pin(STEEL,x,.671,z,.016,.019)
        a.pin(c,x,.671,z+.019,.014,.029)
    o.save(a,'Flight instruments Cub')
    a=Parts()
    for tag,zz in [('Pilot',-.23),('Instructor',station-.24)]:
        a.pad(DARK,(-w+.042,.545,zz),(.051,.129,.292 if ss else .339),.034,0)
        a.pin(STEEL,-w+.063,.556,zz,.028,.008,0)
        for t in SIDES:
            a.pin(STEEL,-w+.066,.526,zz+t*.112,.005,.004,0)
    # A soft map pocket with a mesh face below the forward quadrant.
    a.pad(BLACK,(-w+.037,.265,-.009),(.019,.214,.326),.019,0)
    for i in range(7):
        q=-.152+i*.039
        a.line(GRAPH,.003,(-w+.05,.175,q),(-w+.05,.353,q+.04))
        a.line(GRAPH,.003,(-w+.05,.175,q+.04),(-w+.05,.353,q))
    a.rod(SATIN,(-w+.051,.358,-.159),(-w+.051,.358,.141),.009)
    for tag,zz in [('Pilot',-.23),('Instructor',station-.24)]:
        for j in range(7):a.box(WHITE,(-w+.062,.61,zz+(j-3)*.024),(.01,.002,.004))
        lever(o,tag+' throttle','power',(-w+.084,.556,zz),.135 if ss else .151,
              30 if ss else 37,-65 if ss else -70,BLACK,.037,.022)
    if not ss:lever(o,'Prop governor','pitch',(-w+.136,.565,-.216),.123,-26,49,BLUE,.031)
    a.pin(DARK,-w+.026,.384,-.298,.065,.013,0)
    a.line(RED,.009,(-w+.041,.384,-.298),(-w+.041,.341,-.303))
    anchor=(-w+.097,crown-.077,.044 if ss else .026)
    a.box(SATIN,(-w+.052,anchor[1],anchor[2]),(.045,.094,.147))
    a.box(GRAPH,(-w+.054,anchor[1]+.046,anchor[2]),(.033,.064,.132))
    a.pin(DARK,-w+.069,anchor[1],anchor[2],.034,.015,0)
    lever(o,'Wing root handle','flaps',anchor,.299 if ss else .331,
          -102 if ss else -99,-58 if ss else -63,GRAPH,.041,.017,DARK)
    o.save(a,'Pedestal Cub side controls')
    labels=cameras(o,[
        ('前座駕駛|Front pilot|前席操縦席',(0,1.026,.09),(0,.698,z),69),
        ('前艙全景|Forward cockpit|前部全景',(.123,1.13,.267),(0,.488,-.328),78),
        ('標準圓表|Standard gauges|標準計器' if ss else '玻璃航電|Glass panel|グラスパネル',(0,.78,-.128),(0,.686,z),55),
        ('左壁油門|Side throttle|左側スロットル',(.082,.801,.036),(-w+.081,.603,-.231),57),
        ('翼根襟翼桿|Wing root flap handle|翼根フラップレバー',(.191,.927,.22),(-w+.09,h-.163,-.129),55),
        ('吊帶後座|Sling seat|吊り下げ後席' if ss else '後座皮椅|Rear leather seat|後席レザーシート',
         (.185,1.081,.404),(0,.536,station+.093),74),
        ('教學後席|Rear controls|後席操縦装置',(-.074,1.012,station+.091),(0,.557,.42),74),
        ('右側上下門|Split entry|上下分割扉',(-.203,.914,.044),(.368,.636,-.044),84),
        ('行李網與側門|Baggage net and hatch|荷物ネットと側扉',(-.146,1.062,station+.35),(.119,.457,end-.256),69),
        ('腳蹬與握把|Pedals and grip|ペダルとグリップ',(.146,.596,-.075),(0,.308,-.547),74)])
    return dict(suite='Standard VFR' if ss else 'G3X Touch / G5',deck='CC11-160 SS' if ss else 'CC19-180 XCub',
                engines=1,width=2*w,height=h,seats=2,labels=labels)


def pipistrel(o,ex):
    k='explorer' if ex else 'velise'
    w,h=(.568,1.247) if ex else (.559,1.214)
    z=-.606 if ex else -.624
    seat_x=.261
    rear=1.014 if ex else .557
    a=Parts()
    tub(a,w,.151,[(-1.03,.356),(-.875,.479),(-.591,w),(.315,w),(.5,w-.026),
                   (rear,w-(.124 if ex else .034))],WHITE)
    plate(a,WHITE,0,.396,-1.02,.673,.802,.016,.073)
    for s in SIDES:
        x=s*w
        a.loft(WHITE,[[(s*(r+b),y,q) for y,b in ((.13,-.024),(.13,.009),(.679,.009),(.679,-.024))]
                      for q,r in [(-1.018,.354),(-.876,.479),(-.59,w)]])
        a.line(WHITE,.024,(x,.129,-.591),(x,.708,-.591),(s*(w-.048),h-.043,-.356))
        a.line(DARK,.013,(x,.707,-.599),(s*.391,.751,-.92),
               (s*(w-.059),h-.039,-.361))
        a.line(WHITE,.026,(x,.15,.377),(x,.671,.377),(s*(w-.04),h-.04,.377))
        a.rod(DARK,(s*(w-.04),h-.04,-.365),(s*(w-.04),h-.04,.395),.021)
        b=Parts()
        top=h-.082
        sill=.465 if ex else .439
        # Gull-wing frame follows the sloping windscreen post.
        def pos(t,y):
            f=max(0,(y-.685)/(top-.685))
            return (s*(w-.041*f+.009*sin(pi*f)),y,(-.541+.221*f)*(1-t)+.331*t)
        b.loft(GRAPH if ex else 'spOcean',[[ (xx+s*offset,y,zz) for y,offset in
                ((.19,-.016),(.19,.009),(sill,.009),(sill,-.016))
                for xx,_,zz in [pos(t,y)]] for t in (0,1)])
        for t in (0,1):
            sweep(b,WHITE,[pos(t,y) for y in (.198,.51,.687,.837,1.,top)],.019)
        for y in (.201,sill,top):b.rod(WHITE,pos(0,y),pos(1,y),.018)
        b.rod(DARK,(x-s*.017,sill+.016,-.522),(x-s*.017,sill+.016,.31),.009)
        b.pin(STEEL,x-.039,sill-.068,-.164,.028,.076,0)
        b.rod(RED,(x-s*.043,sill-.068,-.164),(x-s*.043,sill-.047,-.037),.013)
        b.rod(GRAPH,(x-s*.032,sill-.062,.108),(x-s*.032,sill-.062,.246),.016)
        o.joint(b,('Port' if s<0 else 'Starboard')+' gullwing','cabin_doors',
                (s*(w-.029),top,0),Z,s*radians(78 if ex else 75))
    for zz in (-.356,.374):
        sweep(a,WHITE,[(u*(w-.036),h-.044*u*u,zz) for u in np.linspace(-1,1,18)],.027)
    a.pad(GRAPH,(0,h-.019,.264),(w*1.85,.047,.25),.047,1)
    a.box(DARK,(0,h-.025,-.036),(.122,.044,.517))
    if ex:
        plate(a,WHITE,0,.912,.48,1.021,.508,.061,.082)
        a.pad(WHITE,(.501,.485,.706),(.037,.669,.604),.04,0)
        for y in (.197,.777):a.box(WHITE,(-.497,y,.718),(.054,.101,.608))
        for zz in (.456,.961):a.box(WHITE,(-.496,.47,zz),(.054,.59,.083))
        hatch=Parts()
        hatch.pad(WHITE,(-.501,.484,.709),(.026,.449,.411),.042,0)
        hatch.pin(STEEL,-.524,.475,.854,.019,.046,0)
        o.joint(hatch,'Port baggage hatch','cargo_aft',(-.513,.494,.506),Y,-1.28)
        luggage(a,.458,.234,.741,.519,.517,SATIN)
        lever(o,'Ceiling airbrakes','spoilers',(0,h-.09,.13),.258,-100,-54,BLUE,.086,.017,DARK)
        a.box(GRAPH,(0,h-.054,.13),(.092,.029,.086))
    else:
        plate(a,WHITE,0,.642,.472,1.056,1.124,.076,.114)
        for s in SIDES:
            a.box(WHITE,(s*.518,.501,.444),(.051,.707,.115))
        plate(a,SATIN,0,.922,.423,.122,.164,.017,.024)
        rivets(a,0,.922,.432,.043,.061)
    for s in SIDES:
        a.pin(BLACK,.036*s,.795,.424,.011,.019)
        a.line(GRAPH,.011,(s*.12,1.133,.401),(0,1.089,.295))
    o.save(a,'Cabin Explorer bay' if ex else 'Cabin Velis bulkhead')
    for s,tag in zip(SIDES,('Left','Right')):
        seat(o,k,tag,seat_x*s,.026,.427 if ex else .414,.218 if ex else .205,.773 if ex else .756,.141)
        controls(o,k,tag,s*seat_x,-.339 if ex else -.329,-.803 if ex else -.793,.097,
                 .537 if ex else .518,16 if ex else 14,12 if ex else 11)
    a=Parts()
    if ex:
        panel(a,z,[(-.516,.459,.735),(-.463,.472,.764),(-.337,.479,.813),(-.203,.468,.884),
                   (-.127,.432,.914),(-.061,.383,.926),(0,.379,.93),(.061,.383,.926),
                   (.127,.432,.914),(.203,.468,.884),(.337,.479,.813),(.463,.472,.764),(.516,.459,.735)])
        for s in SIDES:
            screen(o,a,'pfd' if s<0 else 'nav',s*.224,.607,z,.133,.197)
            dial(a,s*.052,.817,z,.039,.63 if s<0 else 1.91)
            for j in range(2):
                plate(a,SATIN,.377*s,.549+j*.102,z+.007,.059,.068,.015)
                if s>0:a.pin(DARK,.377,.549+j*.102,z+.014,.014,.033)
                else:
                    for t in range(4):a.box(WHITE,(-.377,.532+j*.102+t*.008,z+.015),(.036,.002,.002))
        for i in range(4):radio(a,0,.52+i*.058,z,.193,.049)
        switches(o,a,-.054,.462,z,5,.027,('display','light'),True)
        for d in SIDES:
            for i in range(3):
                u=d*.318
                a.pin(STEEL,u,.543+i*.058,z,.009,.012)
                a.pin(DARK,u,.543+i*.058,z+.012,.007,.014)
                a.box(WHITE,(u,.546+i*.058,z+.027),(.002,.007,.002))
        a.pin(STEEL,-.143,.423,z,.021,.011)
        a.pin(GOLD,-.143,.423,z,.013,.049)
        a.pin(GOLD,-.176,.423,z+.053,.011,.066,0)
    else:
        panel(a,z,[(-.509,.487,.687),(-.411,.481,.712),(-.341,.472,.747),(-.236,.462,.808),
                   (-.144,.448,.849),(-.057,.395,.866),(0,.384,.869),(.057,.395,.866),
                   (.144,.448,.849),(.236,.462,.808),(.341,.472,.747),(.411,.481,.712),(.509,.487,.687)],'spWeave')
        for i in range(3):
            for j in range(2):
                xx=-.264+i*.103
                yy=.558+j*.095
                dial(a,xx,yy,z,.041 if j else .029,.41*i-.92,
                     'horizon' if (i,j) in ((1,1),(0,0)) else 'scale')
                rivets(a,xx,yy,z,.037 if j else .029,.037 if j else .029)
        screen(o,a,'nav',.111,.718,z,.147,.092,False)
        screen(o,a,'electric',.111,.579,z,.138,.104,False)
        for s in SIDES:
            radio(a,s*.045,.47,z,.082,.037)
            a.pin(BLACK,s*.303,.746,z,.014,.021)
        for j in range(4):
            a.box(WHITE,(-.354,.501+j*.021,z+.002),(.054,.004,.003))
        # EPSI below the navigation unit, with a separate lower button row.
        plate(a,DARK,.11,.51,z+.008,.164,.021,.013)
        for i in range(6):
            u=.047+.025*i
            a.pin(SATIN,u,.51,z+.014,.008,.006)
            a.box(WHITE,(u,.51,z+.021),(.007,.0015,.002))
        for d in SIDES:
            plate(a,GRAPH,d*.384,.633,z+.007,.054,.074,.012)
            for j in range(5):
                a.box('spDust',(d*.384,.613+.01*j,z+.014),(.035,.003,.004))
        switches(o,a,.287,.627,z,2,.027,('display','light'),True)
    o.save(a,'Avionics dual portrait' if ex else 'Flight instruments electric')
    a=Parts()
    a.pad(GRAPH,(0,.262,z-.023),(.149,.372,.048),.021)
    switches(o,a,-.048,.341,z+.002,2 if ex else 4,.032)
    for j in range(5):
        count=(5 if ex else 3)
        for n in range(count):
            xx=(n-(count-1)/2)*(.027 if ex else .034)
            yy=.282-j*.034
            a.pin(STEEL,xx,yy,z,.010,.005)
            a.pin(DARK,xx,yy,z+.005,.008,.009)
            a.box(WHITE,(xx,yy-.012,z+.002),(.013,.002,.001))
            a.box(SATIN,(xx,yy,z+.015),(.003,.005,.001))
    if ex:
        for i in range(3):a.pin((GOLD,RED,RED)[i],-.048+i*.026,.378,z,.005,.008)
        a.pin(STEEL,.037,.336,z,.02,.006)
        a.pin(BLACK,.037,.336,z+.006,.014,.008)
        a.line(STEEL,.006,(.037,.336,z+.014),(.057,.322,z+.023))
    else:
        for i in SIDES:
            a.pin(SATIN,i*.036,.383,z,.011,.005)
            a.pin(DARK,i*.036,.383,z+.005,.008,.008)
    for xx in (-.063,.063):
        for yy in (.137,.376):a.pin(STEEL,xx,yy,z+.001,.0025,.002)

    a.pad(WHITE,(0,.103,-.111),(.154,.212,.871),.047,1,.013)
    a.pad(DARK,(0,.206,-.298),(.126,.019,.291 if ex else .206),.017,1)
    for s in SIDES:
        for j in range(7):
            a.box(STEEL,(s*.054,.216,-.37+.022*j),(.012,.002,.004))
        for j in SIDES:a.pin(STEEL,s*.048,.215,-.298+j*.088,.003,.003,1)
    a.box(DARK,(0,.24,-.298),(.017,.056,.049))
    if ex:
        lever(o,'Rotax throttle','power',(-.032,.263,-.294),.142,53,-94,BLACK,.046,.018)
        lever(o,'Propeller speed','pitch',(.032,.263,-.294),.134,-48,81,BLUE,.041,.015)
        a.pin(SATIN,-.01,.263,-.294,.046,.02,0)
        a.line(STEEL,.006,(-.049,.221,-.409),(-.049,.343,-.452))
        a.pin(WHITE,-.065,.343,-.452,.01,.032,0)
        a.pin(BLACK,0,.21,-.109,.041,.011,1)
        a.pin(RED,0,.22,-.109,.022,.021,1)
    else:
        a.pad(BLACK,(0,.238,-.297),(.043,.076,.105),.018)
        lever(o,'Electric power','power',(0,.302,-.297),.114,45,-90,BLACK,.084,.021)
    a.box(DARK,(0,.212,-.025),(.095,.009,.061))
    for j in range(7):
        a.box('spSignal' if j==3 else SATIN,(-.03+j*.01,.22,-.021),(.006,.005,.008))
    a.pad(GRAPH,(0,.282,.167),(.047,.139,.182),.023,1)
    lever(o,'Flaperon latch','flaps',(0,.381,.211 if ex else .193),.185 if ex else .174,
          -66 if ex else -86,21 if ex else 38,GRAPH,.061,.017,DARK)
    o.save(a,'Pedestal Rotax' if ex else 'Pedestal power unit')
    views=[
        ('左座駕駛|Left pilot|左操縦席',(-.264,.992,.116),(-.087,.595,z),72),
        ('並排雙座全景|Side by side cockpit|並列複座全景',(0,1.056,.262),(0,.461,-.39),84),
        ('雙直式螢幕|Portrait flight displays|縦型二画面' if ex else '電力與圓表|Electrical and flight instruments|電力と飛行計器',
         (-.011,.716,-.012),(0,.643,z),57),
        ('油門與槳距|Throttle and propeller|スロットルとプロペラ' if ex else '電動功率桿|Power lever|出力レバー',
         (.191,.617,-.047),(0,.29,-.296),63),
        ('左座腳蹬|Left seat pedals|左席のペダル',(-.195,.346,-.437),(-.246,.158,-.777),62),
        ('紅黑雙座|Red and black seats|赤と黒のシート' if ex else '藍色雙座|Blue seats|青いシート',
         (.026,.81,-.503),(0,.559,.213),76),
        ('肩帶與頭靠|Harness and head pad|肩ベルトとヘッドレスト',(-.044,.863,-.084),(.251,.724,.26),62),
        ('鷗翼門與門閂|Gullwing and latch|ガルウィングドアとラッチ',(-.277,.897,.042),(.546,.609,-.079),72),
        ('座間襟副翼桿|Flaperon handle|座席間のフラッペロンレバー',(.018,.762,-.179),(0,.385,.142),56)]
    if ex:
        views.extend([('頂部減速板桿|Overhead airbrake lever|天井のエアブレーキ',(.297,.851,.028),(0,1.141,.031),70),
                      ('行李艙與左門|Luggage and port hatch|荷室と左扉',(.028,.581,.375),(-.295,.395,.78),81)])
    else:
        views.append(('座後隔板|Rear bulkhead|後部隔壁',(0,1.024,-.179),(0,.883,.423),49))
    return dict(suite='Garmin G3X Touch' if ex else 'EPSI / analogue',deck='Virus SW 121A' if ex else 'Virus SW 128',
                width=2*w,height=h,engines=1,seats=2,labels=cameras(o,views))


def extra(o):
    w,h=.399,1.157
    rear=1.145
    z=.528
    sill=.729
    a=Parts()
    sections=[(-.985,.264),(-.844,.307),(-.577,.357),(-.257,.377),(.031,.382),
              (.515,w),(.969,w),(1.268,.382),(1.53,.342),(1.702,.28)]
    tub(a,w,sill,sections,GRAPH)
    for s in SIDES:
        sweep(a,'spCrimson',[(s*(r-.021),sill,q) for q,r in sections],.011)
        for zz in (.05,rear):
            a.pad(DARK,(s*.346,.376,zz-.176),(.035,.323,.482),.061,0)
            for j in range(3):
                a.box(SATIN,(s*.326,.301+j*.027,zz-.124),(.004,.009,.176))
            a.rod(STEEL,(s*.327,.435,zz-.179),(s*.327,.435,zz+.012),.009)
        a.rod(GRAPH,(s*.282,.171,1.424),(s*.131,.888,1.549),.035)
    plate(a,DARK,0,.518,1.588,.569,.891,.044,.129)
    a.pad('spCrimson',(0,.903,1.545),(.307,.195,.067),.056)
    a.pad(GRAPH,(0,.188,1.516),(.524,.05,.291),.061,1)
    o.save(a,'Cabin NG monocoque')
    # Bubble with an unobstructed crown. Only the perimeter, latches,
    # front windscreen bow and aft hoop have opaque geometry.
    b=Parts()
    for s in SIDES:
        sweep(b,DARK,[(s*(r-.005),sill+.043,q) for q,r in sections[2:-1]],.021)
        for q in (-.257,.963):
            b.rod(STEEL,(s*.363,.786,q),(s*.363,.786,q+.117),.013)
            if s<0:b.line(RED,.009,(-.362,.788,q),(-.307,.819,q+.041))
    for zz,span,rise,slope in ((-.577,.352,.286,.244),(1.53,.337,.374,-.108)):
        sweep(b,GRAPH,[(span*cos(t),sill+.043+rise*sin(t),zz+slope*sin(t))
                       for t in np.linspace(0,pi,25)],.019)
    o.joint(b,'Right hinge bubble','cabin_doors',(w,sill+.044,.51),Z,-radians(81))
    seat(o,'extrang','Forward',0,0,.406,.172,.613,.157)
    seat(o,'extrang','Command',0,rear,.452,.194,.672,.183)
    controls(o,'extrang','Student',0,-.314,-.751,.131,.474,18,12)
    controls(o,'extrang','Command',0,.841,.319,.204,.511,17,12)
    a=Parts()
    panel(a,z,[(-.335,.519,.585),(-.301,.524,.666),(-.245,.521,.731),
               (-.186,.489,.776),(-.098,.472,.794),(0,.465,.801),
               (.098,.472,.794),(.186,.489,.776),(.245,.521,.731),(.301,.524,.666),(.335,.519,.585)],GRAPH)
    screen(o,a,'pfd',0,.656,z,.216,.148)
    for s in SIDES:
        dial(a,.184*s,.621,z,.042,1.55 if s>0 else -.38)
        dial(a,.266*s,.589,z,.024,mode='vent')
        a.rod(GRAPH,(s*.284,.521,.419),(s*.317,.686,.387),.019)
        for i in range(3):a.pin(RED if not i else SATIN,.164*s,.551+.011*i,z,.004,.006)
    dial(a,.169,.722,z,.024,1.2)
    radio(a,0,.536,z,.19,.036)
    a.pad(RED,(0,.804,z-.009),(.304,.039,.047),.018)
    for i in range(7):
        a.box('spCord',((i-3)*.041,.804,z+.014),(.002,.029,.002))
    # Separately supported G5 panel ahead of the front occupant.
    panel(a,-.587,[(-.294,.547,.587),(-.22,.552,.661),(-.121,.491,.702),
                   (0,.476,.722),(.121,.491,.702),(.22,.552,.661),(.294,.547,.587)])
    screen(o,a,'standby',0,.607,-.587,.083,.069,False)
    for s in SIDES:
        dial(a,s*.186,.61,-.587,.022,mode='vent')
    for s in SIDES:
        rivets(a,s*.184,.621,z+.008,.041,.041)
        for j in range(3):
            a.box(WHITE,(s*.186,.523+.009*j,z+.002),(.032,.002,.003))
        for zz,xx,yy in ((z,.266,.589),(-.587,.186,.61)):
            a.pin(STEEL,s*xx,yy,zz+.018,.007,.008)
            a.box(GRAPH,(s*xx,yy,zz+.027),(.026,.004,.004))
    o.save(a,'Flight instruments NG tandem')
    a=Parts()
    plate(a,GRAPH,0,.327,z-.018,.224,.315,.046,.032)
    switches(o,a,-.085,.432,z+.006,8,.024,('display','light'))
    for i in range(2):
        radio(a,0,.313+i*.058,z+.006,.173,.043)
    for s in SIDES:
        a.pin(STEEL,s*.046,.242,z,.017,.033)
        a.pin(BLACK,s*.046,.242,z+.033,.013,.012)
    for q,name in ((-.181,'Forward'),(.958,'Command')):
        a.pad(DARK,(-.348,.477,q),(.052,.133,.322),.019,0)
        lever(o,name+' power','power',(-.298,.477,q),.132 if q<0 else .148,42,-83,
              WHITE,.049,.019,'spCrimson')
    a.pin(STEEL,-.32,.542,.691,.012,.031)
    a.pin(RED,-.32,.542,.722,.018,.032)
    b=Parts()
    b.pin(STEEL,-.32,.609,.696,.008,.047)
    b.pin(BLUE,-.32,.609,.741,.018,.032)
    o.joint(b,'NG propeller','pitch',(-.32,.609,.696),Z,0,(0,0,.043))
    a.pad(GRAPH,(-.333,.564,.648),(.071,.181,.089),.027)
    o.save(a,'Pedestal NG Trig')
    labels=cameras(o,[
        ('後座主駕駛|Rear pilot|後席操縦席',(0,.941,1.231),(0,.574,.509),70),
        ('串列座艙全景|Tandem overview|タンデム全景',(.179,1.115,1.318),(0,.418,.405),84),
        ('後座 G3X|Rear G3X|後席 G3X',(0,.681,.936),(0,.626,.528),54),
        ('左壁動力控制|Power controls|左側エンジン操作部',(.079,.743,1.214),(-.301,.535,.897),54),
        ('後座腳蹬與電台|Rear pedals and radios|後席ペダルと無線機',(-.09,.556,1.132),(0,.262,.442),57),
        ('前座菱格椅|Quilted front seat|前席のキルト仕上げ',(.165,.928,-.471),(0,.414,.133),72),
        ('前座 G5|Forward G5|前席 G5',(.043,.843,.116),(0,.541,-.58),59),
        ('主駕駛束帶|Pilot restraint|操縦席のハーネス',(-.143,.873,.622),(0,.461,1.227),73),
        ('右掀座艙罩|Side opening bubble|右開きキャノピー',(-.618,1.366,1.997),(0,.692,.393),68),
        ('前座操縱桿|Forward stick|前席操縦桿',(.162,.577,.088),(0,.302,-.318),68)])
    return dict(suite='G3X Touch / G5 / Trig',deck='EXTRA NG',engines=1,width=2*w,height=h,seats=2,labels=labels)


def amphibian(o):
    w,h=.611,1.211
    sill=.656
    a=Parts()
    sections=[(-1.097,.347),(-.915,.453),(-.688,.531),(-.483,.591),(-.171,w),
              (.147,w),(.409,.564),(.634,.45),(.829,.31)]
    tub(a,w,sill,sections,'spIvory')
    for s in SIDES:
        sweep(a,WHITE,[(s*r,sill-.014,z) for z,r in sections],.019)
        sweep(a,GRAPH,[(s*(r-.023),.513,z) for z,r in sections[2:8]],.019)
        a.pad(SATIN,(s*.561,.367,-.084),(.053,.104,.535),.045,0,.015)
        a.pad(GRAPH,(s*.541,.407,-.081),(.062,.034,.456),.016,0,.01)
        a.pad(DARK,(s*.552,.214,-.093),(.036,.132,.359),.039,0)
        a.rod(STEEL,(s*.522,.271,-.253),(s*.522,.271,.064),.008)
    # Fixed rear arch, IPS handle and the open shelf beneath it.
    sweep(a,'spIvory',[(.551*cos(t),sill+.511*sin(t),.483-.04*sin(t))
                        for t in np.linspace(0,pi,31)],.057)
    a.pad(GRAPH,(0,1.117,.429),(.244,.089,.149),.04,1)
    a.pin(RED,0,1.039,.36,.012,.069,1)
    a.pin(RED,-.062,1.04,.36,.015,.124,0)
    luggage(a,.395,.514,.625,.373,.391,GRAPH)
    plate(a,'spIvory',0,.857,.718,.739,.301,.046,.136)
    o.save(a,'Cabin A5 hull and shelf')
    b=Parts()
    for s in SIDES:
        sweep(b,WHITE,[(s*r,sill+.047,z) for z,r in sections[1:6]]+
              [(s*.549,sill+.047,.354)],.018)
        sweep(b,'spIvory',[(s*(.575-.126*t*t),sill+.046+.369*t,
                             -.512+.401*t-.045*t*t) for t in np.linspace(0,1,13)],.025)
        sweep(b,DARK,[(s*(.447+.007*sin(pi*t)),1.073-.061*t*t,
                         -.158+.461*t) for t in np.linspace(0,1,14)],.016)
        b.line(STEEL,.012,(s*.593,.714,.046),(s*.569,.743,.067),(s*.568,.744,.187))
        b.pin(RED,s*.574-.009,.735,.194,.021,.018,0)
    for zz,span,rise,slope in ((-.915,.453,.025,-.068),(.354,.547,.48,-.074)):
        sweep(b,WHITE,[(span*cos(t),sill+.047+rise*sin(t),zz+slope*sin(t))
                       for t in np.linspace(0,pi,25)],.019)
    sweep(b,'spIvory',[(.449*t,1.192-.122*t*t,-.173+.017*t*t)
                         for t in np.linspace(-1,1,23)],.019)
    o.joint(b,'Forward tilting canopy','canopy',(0,.694,-.951),X,-radians(51))
    for s,name in zip(SIDES,('Port','Starboard')):
        seat(o,'icona5',name,.282*s,.022,.449,.241,.691,.124)
        controls(o,'icona5',name,.282*s,-.314,-.774,.092,.498,15,11)
    a=Parts()
    z=-.609
    panel(a,z,[(-.534,.459,.61),(-.483,.409,.687),(-.401,.409,.724),(-.334,.414,.796),
               (-.261,.445,.791),(-.191,.431,.77),(-.139,.412,.715),(0,.388,.738),
               (.132,.414,.711),(.204,.467,.699),(.386,.474,.683),(.479,.497,.67),(.532,.536,.611)],DARK)
    # Paired figure-eight bezels, raised AoA and a low symmetrical engine strip.
    for yy,rr,dx in [(.649,.065,.094),(.515,.049,.106)]:
        for s in SIDES:
            xx=(-.291 if yy<.6 else -.279)+dx*s
            a.rod(GRAPH,(xx,yy,z),(xx,yy,z+.027),rr+.009,32)
            a.rod(STEEL,(xx,yy,z+.027),(xx,yy,z+.03),rr+.003,32)
            a.rod(DARK,(xx,yy,z+.03),(xx,yy,z+.032),rr+.001,32)
            if yy<.6 and s>0:
                o.displays.append(dict(kind='dial',centre=[xx,yy,z+.033],w=.094,h=.094))
            else:dial(a,xx,yy,z+.032,rr*.823,.98*s,'engine' if yy<.6 else 'scale')
    for i in range(3):dial(a,-.327+i*.036,.517,z+.024,.014,.72-i*.38,'engine')
    plate(a,SATIN,-.279,.643,z+.019,.068,.071,.039,.026)
    for s in SIDES:
        a.line(RED,.002,(-.279,.651,z+.041),(-.279+.021*s,.634,z+.041))
    # Segmented angle of attack scale and the warning strip below it.
    dial(a,-.279,.747,z+.022,.037,.471)
    for j in range(13):
        t=.31+j*.184
        a.rod(('spSignal',GOLD,RED)[j//5],
              (-.279+.031*sin(t),.747-.031*cos(t),z+.038),
              (-.279+.025*sin(t),.747-.025*cos(t),z+.038),.0019,6)
    plate(a,BLACK,-.279,.584,z+.023,.134,.018,.008,.005)
    for j in range(6):a.box(SATIN,(-.329+j*.02,.584,z+.028),(.014,.005,.002))
    for s in SIDES:dial(a,s*.482,.612,z+.006,.029,mode='vent')
    screen(o,a,'nav',.027,.646,z+.023,.19,.139)
    plate(a,GRAPH,.027,.641,z+.006,.239,.189,.037)
    a.pad(SATIN,(.313,.582,z+.004),(.276,.141,.023),.031)
    a.pad(GRAPH,(.313,.582,z+.018),(.246,.116,.016),.025)
    a.box(STEEL,(.31,.623,z+.029),(.073,.008,.006))
    for j in range(4):a.pin(STEEL,-.436+j*.041,.43,z,.012,.023)
    # Two continuous chrome brows around the upper and lower dial pods.
    for side in SIDES:
        for u,v,r in ((-.279+side*.094,.649,.071),(-.291+side*.106,.515,.054)):
            sweep(a,STEEL,[(u+side*r*cos(t),v+r*sin(t),z+.033)
                  for t in np.linspace(-1.42,1.97,22)],.0028)
        a.pin(STEEL,side*.482,.612,z+.026,.011,.006)
        a.box(BLACK,(side*.482,.612,z+.033),(.034,.004,.004))
    for j in range(3):
        a.pin(STEEL,-.327+.036*j,.517,z+.043,.003,.004)
    o.save(a,'Flight instruments A5 pods')
    a=Parts()
    z=-.552
    a.loft('spIvory',[[ (u,y,v+z-.062) for u,v in arc(wd,.124,.022)] for y,wd in
                       ((.154,.151),(.314,.172),(.425,.202),(.515,.222),(.547,.218))])
    plate(a,DARK,0,.483,z+.005,.213,.065,.013)
    switches(o,a,-.078,.48,z+.013,7,.026,('display','light'),True)
    for xx,col,name,ch,ang in ((-.057,STEEL,'Gear selector','gear',-49),
                               (.061,WHITE,'Flap selector','flaps',45)):
        yy=.401
        plate(a,BLACK,xx,yy,z+.005,.046,.068,.012)
        b=Parts()
        b.rod(STEEL,(xx,yy,z+.016),(xx,yy,z+.051),.005)
        if ch=='gear':
            b.pin(col,xx-.008,yy,z+.049,.017,.016,0)
            b.pin(BLACK,xx-.01,yy,z+.049,.009,.02,0)
        else:
            b.pad(col,(xx,yy,z+.047),(.057,.016,.033),.006,1)
        o.joint(b,name,ch,(xx,yy,z+.016),X,radians(ang))
    for i in range(5):
        a.box('spSignal' if i==2 else STEEL,(0,.373+i*.014,z+.002),(.019,.005,.006))
    for i in range(4):
        xx=(i-1.5)*.039
        a.pad(DARK,(xx,.323,z+.013),(.028,.043,.028),.011)
        a.box('spSky' if i==3 else SATIN,(xx,.336,z+.028),(.011,.004,.002))
    for xx in (-.052,0,.052):
        a.pin(DARK,xx,.254,z,.016,.024)
        a.box(WHITE,(xx,.258,z+.025),(.003,.011,.002))
    a.pad('spIvory',(0,.107,-.116),(.203,.221,.851),.052,1,.023)
    a.pad(DARK,(0,.219,-.226),(.172,.033,.314),.027,1)
    a.box(SATIN,(0,.237,-.226),(.028,.006,.243))
    a.pin(BLACK,-.034,.247,-.214,.03,.019,0)
    a.pin(BLACK,.015,.247,-.214,.03,.019,0)
    lever(o,'Central throttle','power',(0,.267,-.214),.118,42,-83,DARK,.118,.027,GRAPH)
    for s in SIDES:
        for j in range(7):a.box(WHITE,(s*.044,.237,-.328+j*.035),(.015,.003,.003))
    a.pad(GRAPH,(0,.23,.107),(.177,.086,.26),.036,1,.016)
    o.save(a,'Pedestal amphibian console')
    labels=cameras(o,[
        ('左座飛行員|Left seat pilot|左席パイロット',(-.282,.958,.112),(-.123,.553,-.548),68),
        ('雙座與低儀表台|Low dash panorama|低い計器盤の全景',(0,1.069,.23),(0,.467,-.389),82),
        ('迎角與飛行儀表|AoA and instruments|迎角と飛行計器',(-.247,.721,-.209),(-.264,.606,-.581),56),
        ('起落架與襟翼|Gear and flaps|脚とフラップ',(.064,.581,-.189),(0,.405,-.532),55),
        ('中央油門|Centre throttle|中央スロットル',(-.223,.612,.025),(0,.292,-.216),55),
        ('雙座與三點式安全帶|Three-point belts|両席の三点式ベルト',(.029,.832,-.459),(0,.566,.208),77),
        ('副駕駛側收納|Right seat stowage|右席の収納',(-.086,.855,.067),(.423,.489,-.367),68),
        ('椅背後置物區|Aft baggage shelf|座席後方の荷物棚',(.024,.909,.087),(0,.652,.655),61),
        ('頂部降落傘握把|Overhead IPS handle|天井の IPS ハンドル',(.225,.818,-.18),(0,1.077,.367),51),
        ('前掀座艙罩|Forward canopy|前開きキャノピー',(-.949,1.38,.919),(0,.538,-.27),65)])
    return dict(suite='A5 / Garmin G3X Touch',deck='ICON A5',width=2*w,height=h,
                seats=2,engines=1,labels=labels)


def build(o,k):
    if k in ('xcub','carboncub'):
        return cub(o,k=='carboncub')
    if k=='extrang':
        return extra(o)
    if k=='icona5':
        return amphibian(o)
    if k in ('velise','explorer'):
        return pipistrel(o,k=='explorer')
    raise KeyError(k)
