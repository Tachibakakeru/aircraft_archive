"""Power controls for the 30 light interiors. See models/blender/thrust-light.md.

+Z is aft, +Y up. Angles and dimensions describe exhibition travel, not
operating limits. Select the coupled, A/T-equipped fit where documented.
"""
from math import cos, sin, tau
from executive_interiors import Parts
from thrust_geometry import add


# Lever sweep aft from flight idle, lift, gate radius and dead travel sector.
# The sector marks the ground-fine stop on King Airs, not a forward detent.
GROUND = {
    'van':     (.395, .008, .039, .20),
    'king':    (.435, .006, .043, .23),
    'kodiak':  (.410, .007, .040, .21),
    'kodiak9': (.410, .007, .040, .21),
    'malibu':  (.370, .008, .036, .17),
    'tbm':     (.375, .008, .041, .19),
    'pilatus': (.365, .007, .042, .18),
}


def ferrule(a,mat,p,axis,inner,outer,length):
    """Open bore for an actual sliding plunger or nested power shaft."""
    i,j=(axis+1)%3,(axis+2)%3
    rings=[]
    for t,r in ((0,outer),(length,outer),(length,inner),(0,inner)):
        row=[]
        for n in range(20):
            q=list(p)
            q[axis]+=t
            q[i]+=r*cos(n*tau/20)
            q[j]+=r*sin(n*tau/20)
            row.append(q)
        rings.append(row)
    a.loft(mat,rings+[rings[0]],False)


def button(m,body,where,axis=0,side=-1,parent='Throttle',cap='bezel',r=.009):
    # A raised thumb cap and a plunger that remains inside the hollow rim.
    def at(t):
        p=list(where)
        p[axis]+=t*side
        return p
    ferrule(body,'alloy',at(-.007 if side>0 else .005),axis,r*.76,r*1.25,.012)
    key=Parts()
    key.pin('charcoal',*at(-.001),r*.675,side*.011,axis)
    key.pin(cap,*at(.009),r,side*.005,axis)
    key.pin(cap,*at(.014),r*.82,side*.0015,axis)
    slide=[0,0,0]
    slide[axis]=-.0035*side
    add(m,key,'Flight director TO GA','toga',at(.005),slide=slide,parent=parent)


def verniers(m,y):
    """Cessna Nav III. GA is on the instrument panel, not the vernier."""
    x=-.029*(len(m['engineType'])-1)
    a=Parts()
    # Black pushbutton above and to the left of the throttle. The adjacent
    # red alternate-static pull must not be mistaken for this pushbutton.
    px=x-.034
    a.pin('bezel',px,y+.022,-.491,.014,.015)
    button(m,a,(px,y+.022,-.470),2,1,None,'charcoal',.009)
    a.pin('charcoal',px-.012,y+.053,-.491,.012,.011)
    a.pin('red',px-.012,y+.053,-.480,.009,.016)
    a.pin('fog',px-.012,y+.053,-.464,.004,.002)
    ferrule(a,'charcoal',(x,y,-.484),2,.009,.017,.025)
    for j in range(14):
        a.pin('grey',x+.017*cos(j*tau/14),y+.017*sin(j*tau/14),-.482,.002,.019)
    add(m,a,'Pedestal friction lock and GA socket')


def rail(a,x,y,z,beta,wide):
    """Pair of raised curved slot cheeks, with a stepped idle shoulder."""
    end,lift,r,mid=beta or (0,0,.031,0)
    # Slot follows the real shaft rotation, not the longitudinal travel of
    # the top of the knob. Leave a clear lane through the entire arc.
    a.box('ink',(x,y,z-.010),(.018,.003,.085 if beta else .063))
    def sector(mat,u,t0,t1,low,high,thickness):
        sections=[]
        count=max(1,round((t1-t0)*16))
        for n in range(count+1):
            t=t0+(t1-t0)*n/count
            sections.append([(u+dx,y+rad*cos(t),z+rad*sin(t))
                             for dx,rad in ((-thickness/2,low),(thickness/2,low),
                                            (thickness/2,high),(-thickness/2,high))])
        a.loft(mat,sections)
    for side in (-1,1):
        u=x+side*(.012 if wide else .0097)
        size=.006 if wide else .0036
        sector('charcoal',u,-1.03,end+.51,.003,r,size)
        sector('zinc',u,-1.01,end+.47,r,r+.001,size)
        for stop in (-.61,0,end) if beta else (-.61,0):
            sector('ivory',u,stop-.031,stop+.031,r+.001,r+.002,size)
        if beta:
            sector('alloy',u,.050,.134,r+.001,r+.005,size)
            sector('amber',u,mid,end-.055,r+.001,r+.002,size)
            if beta in (GROUND['king'],GROUND['malibu']):
                sector('alloy',u,mid-.03,mid+.03,r+.001,r+.005,size)
    for t in ((-.998,) if beta else (-.998,.39)):
        sector('bezel',x,t-.035,t+.035,r-.005,r+.001,.020)


def ground_link(m,throttle,xs,y,z,beta):
    """Use the power pivot for the entire aft stroke after idle release.

    On lift-over levers the sliding section at the stem shows the unlocking
    stroke. The two finger-catch designs instead have a separate moving bar.
    """
    angle,rise,r,_=beta
    m['thrust']['aft']=-angle/throttle['angle']
    if m['id'] in ('c208','c208b','tbm960'):
        return
    a=Parts()
    twin=len(xs)==2
    start=y+r+.006
    for x in xs:
        w=.019 if twin else .030
        ferrule(a,'charcoal',(x,start,z),1,.0075,.010,.008)
        ferrule(a,'zinc',(x,start+.008,z),1,.0075,.0105,.002)
        a.pad('bezel',(x,start+.005,z+.014),(w,.009,.012),.004,2)
        a.box('grey',(x,start+.005,z+.020),(w*.8,.002,.002))
    add(m,a,'Ground range lift','reverse',(xs[0],start,z),slide=[0,rise,0],
        parent=throttle['id'])


def reverse_catch(m,k,x,h,z):
    """The finger bar rises relative to the handle, independently of the PCL arc."""
    b=Parts()
    if k=='tbm960':
        ferrule(b,'zinc',(x,h-.054,z),1,.0074,.011,.010)
        b.pin('charcoal',x-.025,h-.049,z-.014,.0055,.050,0)
        b.pad('charcoal',(x,h-.049,z-.014),(.024,.009,.012),.004)
        slide=[0,.009,0]
    else:
        # Caravan: small lift catch underneath the overhanging black grip.
        b.pad('bezel',(x-.019,h-.045,z-.004),(.020,.011,.030),.005,0)
        b.pin('grey',x-.037,h-.045,z-.014,.005,.028,0)
        b.pin('chrome',x-.018,h-.049,z+.003,.004,.022,1)
        slide=[0,.005,0]
    add(m,b,'Reverse finger catch','reverse',(x,h-.045,z),slide=slide,parent='Throttle')


def grip_hardware(m,k,a,x,h,z):
    d=m['deck']
    if d=='cirrus':
        # G7+ PIM, AFCS: underside of handle (not the pre-G7 left end).
        button(m,a,(x-.025,h-.025,z+.031),1,-1,r=.0095)
    elif d=='king':
        # IS&S system: left is GA, right is AT disconnect, not another GA.
        button(m,a,(x-.0165,h,z),r=.009)
        a.pin('zinc',x+.034,h,z,.012,.004,0)
        a.pin('bezel',x+.038,h,z,.008,.005,0)
    elif d=='van':
        # Keep the plunger captive in a bored guide throughout its stroke.
        ferrule(a,'charcoal',(x-.018,h-.033,z+.003),1,.0048,.008,.014)
        button(m,a,(x-.051,h,z),r=.0085)
        reverse_catch(m,k,x,h,z)
    elif d=='tbm':
        if k=='tbm960':
            button(m,a,(x-.035,h,z+.015),r=.008)
            a.pin('alloy',x-.033,h,z-.012,.011,.006,0)
            a.pin('bezel',x-.038,h,z-.012,.008,.005,0)
            reverse_catch(m,k,x,h,z)
        else:
            button(m,a,(x-.035,h,z),r=.009)
    elif d=='pilatus':
        button(m,a,(x-.045,h,z+.005),r=.010)
    elif d=='malibu':
        button(m,a,(x-(.034 if k=='m350' else .050),h,z),cap='red',r=.0085)
    elif d=='beech':
        if k=='baron':
            button(m,a,(x-.017,h,z+.043),r=.008)
        else:
            button(m,a,(x-.036,h,z),r=.008)
    elif d=='diamond':
        reach=.021 if m['engines']==1 else .011
        button(m,a,(x-reach-.006,h,z),r=.009)
        if k=='da50':
            # Separate rear rudder-trim rocker, as described in FLYER.
            a.pad('charcoal',(x,h,z+.028),(.029,.018,.010),.004)
            for u in (-1,1):
                a.box('grey',(x+.007*u,h,z+.034),(.012,.013,.004))
                a.box('ivory',(x+.009*u,h,z+.0365),(.002,.007,.001))
    elif d in ('pa28','pa44'):
        reach=.021 if k=='archerdx' else .011
        button(m,a,(x-reach-.006,h,z),r=.008)
    elif d in ('kodiak','kodiak9'):
        button(m,a,(x-.054,h,z),r=.009)
    else:
        raise ValueError(k)


def fit(k,m):
    """Add only the fitted equipment, after Light.build(), in world metres."""
    d=m['deck']
    t=next(j for j in m['rig'] if j['channel']=='power')
    _,y,z=t['pv']
    piston_panel=d in ('sky','skylane','station')
    turboprop=d in GROUND and k!='m350'
    # Button mode assumes an armed autothrottle. No Airbus-style detents:
    # power/torque markings are reference values rather than physical locks.
    auto=d=='king' or k in ('pc12pro','tbm960')
    m['thrust']=dict(mode='button' if auto else 'ga',
                     gates=[[0,'IDLE'],[1,'MAX' if turboprop else 'FULL']],
                     reverse='beta' if turboprop else 'none')
    if piston_panel:
        m['views'][3]=dict(eye=[-.080,y+.129,-.137],target=[-.012,y+.008,-.432],fov=53)
        verniers(m,y)
        return
    # Left-oblique inspection angle exposes the thumb ends and underside.
    eye_rise=.148 if d=='cirrus' else .238
    if d in ('pilatus','van') or k=='tbm960':
        # Sight under the overhang even at the full aft stop.
        eye_rise=.132
    m['views'][3]=dict(eye=[-.136,y+eye_rise,.015],
                       target=[-.018,y+.081,-.232],fov=51)
    count=m['engines']*len(m['engineType'])
    x={'pilatus':-.041,'king':-.068}.get(d,-.012*(count-1))
    if k=='bonanza':
        x=-.047
    xs=[x+i*.024 for i in range(m['engines'])]
    beta=GROUND[d] if turboprop else None
    if turboprop:
        m['thrust']['seconds']=1.6
        ground_link(m,t,xs,y,z,beta)
    plate,head=Parts(),Parts()
    for xx in xs:
        rail(plate,xx,y,z,beta,len(xs)==1 and (count==1 or k=='bonanza'))
        head.pin('alloy',xx,y+.0118,z,.0065,.004,1)
    grip_hardware(m,k,head,x,y+.109,z)
    add(m,plate,'Pedestal power gate')
    # Keep trim and GA mounting hardware rigidly on the existing handle,
    # without a further powered pivot or another pick target.
    start=len(m['meshes'])
    add(m,head,'Throttle switch mount')
    for e in m['meshes'][start:]:
        e['joint']=t['id']
