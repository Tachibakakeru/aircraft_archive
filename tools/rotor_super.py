"""Five twin-engine helicopter interiors. See models/blender/rotor-super.md.
Metres, starboard +X, up +Y, forward -Z. Station B is the cabin threshold.
"""
from math import pi, cos, sin, tau
from typing import NamedTuple
import numpy as np
from executive_interiors import Parts, PALETTE, arc


PALETTE.update(
    superGraphite=(.045,.057,.069), superCoaming=(.023,.027,.036),
    superPanel=(.105,.132,.151), superLight=(.72,.77,.78),
    superBlue=(.051,.115,.207), superOcean=(.023,.087,.133),
    superAir=(.55,.68,.73), superDove=(.67,.668,.626),
    superWhite=(.895,.86,.797), superFoam=(.34,.39,.46),
    superPearl=(.802,.793,.743), superBraid=(.065,.071,.085),
    superFelt=(.172,.204,.245), superSling=(.09,.17,.235),
    superQuilt=(.224,.278,.289), superSignal=(.97,.275,.045),
    superMarigold=(.97,.626,.067), superMedic=(.81,.084,.03),
    superMetal=(.33,.376,.404), superPlum=(.16,.082,.065),
    superMap=(.033,.19,.223), superGlow=(.136,.833,.595),
    superSky=(.154,.62,.86), superStrap=(.408,.472,.538),
    superIce=(.32,.427,.535), superDenim=(.055,.087,.143))

B = .80
SIDES = (-1,1)
BLACK, GREY, DEEP = 'superCoaming','superPanel','superGraphite'
AL, WEB, LIGHT = 'superMetal','superBraid','superLight'
GOLD, RED, GREEN = 'superMarigold','superMedic','superGlow'


class Station(NamedTuple):
    deck: str
    suite: str
    width: float
    height: float
    length: float
    roof: float
    pilot: float
    half: float
    trim: str
    fabric: str
    # Half-width lost from the widest point, bottom to crown
    hull: tuple
    # Lower and upper rail coordinates, centre line to the rear of crew doors
    sill: tuple
    lintel: tuple


TYPES = {
    'h160': Station('H160-B · ACH160','Helionix',1.83,1.45,2.44,1.55,.451,.91,
        'superPearl','superFelt',(.09,.015,0,.019,.076,.198),
        ((0,.745,-1.404),(.473,.68,-1.287),(.807,.503,-.832),(.905,.495,-.377),(.91,.554,B)),
        ((0,1.54,-.637),(.413,1.529,-.539),(.694,1.444,-.317),(.77,1.402,-.097),(.817,1.38,B))),
    'h175': Station('H175 · Offshore','Helionix + mission display',2.13,1.40,4.10,1.603,.504,1.018,
        'superLight','superBlue',(.091,.026,0,.012,.051,.167),
        ((0,.776,-1.498),(.523,.72,-1.401),(.864,.629,-1.012),(1.01,.557,-.417),(1.018,.568,B)),
        ((0,1.599,-.802),(.466,1.582,-.747),(.811,1.535,-.495),(.89,1.451,-.201),(.928,1.438,B))),
    'h215': Station('H215 · AS332 L1e','Glass cockpit · FLI',1.80,1.47,5.15,1.614,.459,.905,
        'superQuilt','superSling',(.04,0,.014,.046,.122,.31),
        ((0,.676,-1.422),(.209,.676,-1.422),(.781,.659,-1.045),(.9,.553,-.523),(.905,.588,B)),
        ((0,1.551,-1.012),(.393,1.551,-1.012),(.765,1.522,-.731),(.813,1.461,-.331),(.819,1.437,B))),
    'h225': Station('H225 · EC225 LP','AHCAS · SAR',1.80,1.45,5.69,1.633,.466,.92,
        'superIce','superDenim',(.055,.005,0,.052,.142,.30),
        ((0,.699,-1.535),(.212,.699,-1.535),(.787,.639,-1.11),(.913,.582,-.548),(.92,.605,B)),
        ((0,1.582,-1.064),(.4,1.582,-1.064),(.757,1.55,-.765),(.821,1.492,-.372),(.822,1.45,B))),
    's92': Station('S-92A+ · Offshore','Collins · five MFD',2.0,1.83,5.96,1.767,.525,1.023,
        'superDove','superDenim',(.043,.012,0,.005,.04,.178),
        ((0,.771,-1.589),(.64,.728,-1.357),(.916,.568,-.966),(1.017,.586,-.385),(1.023,.605,B)),
        ((0,1.692,-1.23),(.61,1.647,-1.071),(.812,1.555,-.692),(.94,1.544,-.224),(.947,1.577,B)))
}


def soft(a, mat, p, size, r=.018, axis=2):
    """Rolled upholstery with an economical 12-point cross section."""
    i,j=(axis+1)%3,(axis+2)%3
    w,h,d=size[i],size[j],size[axis]
    b=min(.35*d,.45*r,.16*w,.16*h)
    rows=[]
    for t,e in ((-d/2,b),(-d/2+b,0),(d/2-b,0),(d/2,b)):
        row=[]
        for u,v in arc(w-2*e,h-2*e,r-e,3):
            q=list(p)
            q[i]+=u
            q[j]+=v
            q[axis]+=t
            row.append(q)
        rows.append(row)
    a.loft(mat,rows)


def belt(a, mat, pts, width=.045, axis=0):
    rows=[]
    wide=np.eye(3)[axis]
    for j,p in enumerate(pts):
        line=np.subtract(pts[min(len(pts)-1,j+1)],pts[max(0,j-1)])
        normal=np.cross(line,wide)
        normal*=.0025/max(1e-8,np.linalg.norm(normal))
        rows.append([p+wide*u*width+normal*v for u,v in ((-.5,-1),(.5,-1),(.5,1),(-.5,1))])
    a.loft(mat,rows)


def skin(a,mat,points,delta):
    a.loft(mat,[points,np.array(points)+delta])


def rim(a,m,p,r,y=1):
    x,t,z=p
    a.pin(m,x,t,z,r,.009*y,1)
    a.pin(BLACK,x,t+.009*y,z,.78*r,.005*y,1)



# Stroke placards are geometry. Avoid both texture atlases and external fonts.
_STROKES={
    'A':'6028 35','B':'602546 35','C':'2068','D':'601586','E':'2068 34',
    'F':'206 34','G':'206854','H':'06 28 35','I':'02 17 68',
    'J':'02863','K':'06 2348','L':'068','M':'60428','N':'6082',
    'O':'02860','P':'60253','R':'60253 48','S':'203586','T':'02 17',
    'U':'0682','V':'072','W':'06482','X':'08 26','Y':'042 47',
    '1':'317 68','2':'025368','3':'0286 45','4':'035 28',
    '5':'203586','6':'206853','7':'026','8':'02860 35','9':'53028',
    '0':'02860','-':'35'
}


def legend(a,mat,text,origin,right,up,h=.012):
    # Closed rectangular strokes, legible obliquely from the pilot stations.
    dx,dy=np.array(right)*h*.351,np.array(up)*h*.5
    n=np.cross(right,up)*.00062
    for i,ch in enumerate(text):
        x=origin+dx*(i-(len(text)-1)*.5)*2.94
        for part in _STROKES.get(ch,'').split():
            pts=[x+(int(v)%3-1)*dx+(1-int(v)//3)*dy for v in part]
            for p,q in zip(pts,pts[1:]):
                side=np.cross(q-p,n)
                side*=h*.073/np.linalg.norm(side)
                skin(a,mat,[p+side,q+side,q-side,p-side],n)


def fixtures(o,s,k):
    a=Parts()
    # Tied to the local instrument and window rails, separate from the controls.
    for d in SIDES:
        lower,upper=[np.array(v)*[d,1,1] for v in (s.sill[2],s.lintel[2])]
        if k in ('h215','h225'):
            lower,upper=[np.array(v)*[d,1,1] for v in (s.sill[1],s.lintel[1])]
        p=lower*.231+upper*.769
        q=lower*.513+upper*.487
        a.line(DEEP,.013,p,p+[-.044*d,0,.077],q+[-.044*d,0,.077],q)
        for u in (p,q):
            a.rod(AL,u,u+[-.047*d,0,.071],.019)
        # Side visor hinges and stops.
        top=np.array(s.lintel[1])*[d,1,1]
        t=top*.48+np.array(s.lintel[0])*.52
        a.rod(AL,t,top,.012)
        a.rod(BLACK,t+[0,-.015,.014],top+[0,-.015,.014],.019)
        for w in (.14,.72):
            u=t*(1-w)+top*w
            a.rod(AL,u+[0,.006,0],u+[0,-.035,.019],.014)
        if k=='s92':
            # Roof-mounted audio leads and headset cups behind the crew seats.
            x=.751*d
            cord=[(x+.014*cos(t),s.roof-.062-t*.0062,.601+.014*sin(t))
                  for t in np.linspace(0,tau*12,121)]
            a.line(BLACK,.004,(x,s.roof,.601),*cord,(x,1.151,.617))
            a.line(DEEP,.014,(x,1.09,.506),(x,1.243,.543),(x,1.263,.659),(x,1.093,.703))
            for j in SIDES:
                a.pin(BLACK,x,1.096,.604+j*.082,.058,.056*j)
                a.pin('superQuilt',x,1.096,.604+j*.138,.048,.018*j)
        if k in ('h215','h225'):
            # Guarded rescue handles at the top of each crew door.
            x=d*.822
            a.rod(GOLD,(x,1.419,.148),(x,1.419,.431),.015)
            for j in range(5):
                a.rod(BLACK,(x,1.419,.165+.056*j),(x,1.419,.185+.056*j),.016)
    # S-92 central standby compass, as mounted between parked windscreen wipers.
    if k=='s92':
        soft(a,DEEP,(0,1.324,-1.318),(.117,.12,.121),.023)
        gauge(a,0,1.324,-1.256,.046)
        a.rod(DEEP,(0,1.204,-1.432),(0,1.314,-1.352),.038)
    if k in ('h160','h175'):
        a.box(BLACK,(0,1.242,-.948 if k=='h160' else -1.069),(.072,.073,.069))
        a.pin(AL,0,1.244,-.92 if k=='h160' else -1.042,.019,.021)
        a.pin(BLACK,0,1.244,-.901 if k=='h160' else -1.023,.012,.003)
    # Pedestal data block and indexed wheel, behind the crew control banks.
    w=s.pilot-.355
    y={'h160':.45,'h175':.463,'h215':.445,'h225':.454,'s92':.421}[k]
    soft(a,DEEP,(0,y+.004,.181),(w*1.86,.009,.037),.005,1)
    legend(a,LIGHT,{'s92':'S-92A'}.get(k,k.upper()),np.array([0,y+.01,.181]),[1,0,0],[0,0,-1],.021)
    for d in SIDES:
        a.pin(AL,d*(w*.9-.011),y+.01,.18,.004,.004,1)
    o.save(a,'Crew fittings')


def shell(o,s,k):
    a=Parts()
    puma=k in ('h215','h225')
    ocean=k=='s92'
    # Real apertures between the cowl, the chin glazing and the top longerons.
    # Stations on the same curved pane have no vertical post.
    pillars={'h160':(0,2,4),'h175':(0,2,3,4),'h215':(1,2,3,4),
             'h225':(1,2,3,4),'s92':(0,1,2,4)}[k]
    for side in SIDES:
        low,high=[np.array(rail)*[side,1,1] for rail in (s.sill,s.lintel)]
        for i,(p,q) in enumerate(zip(low,high)):
            if i in pillars and (i or side==1):
                r=.042 if i in (2,4) else .029
                arcpts=[(1-t)*p+t*q+[side*.026*sin(t*pi) if i else 0,0,
                        -.074*sin(t*pi) if not (puma or ocean or i==4) else 0]
                        for t in np.linspace(0,1,8)]
                a.line(BLACK,r+.006,*arcpts)
                a.line(GREY if i<3 else s.trim,r,*(np.array(arcpts)+[-side*.013 if i else 0,0,.016]))
                for t in (.14,.86):
                    u=(1-t)*p+t*q
                    a.pin(AL,*u,.011,.046)
            if i==4:
                break
            for rail,mat in ((low,DEEP),(high,GREY)):
                a.rod(mat,rail[i],rail[i+1],.038,12)
                a.rod(BLACK,rail[i]+[0,-.021,.024],rail[i+1]+[0,-.021,.024],.012)
            # Faceted floor and raised canopy with a lip above each pane.
            for rail,level,depth,mat in ((low,0,-.038,DEEP),(high,s.roof,.038,s.trim)):
                pts=[(0,level,.13)]+[(x,level,z) for x,_,z in rail[i:i+2]]
                skin(a,mat,pts,[0,depth,0])
            skin(a,s.trim,[q,high[i+1],(high[i+1][0],s.roof+.025,high[i+1][2]),
                           (q[0],s.roof+.025,q[2])],[.021*side,0,-.021])
            foot=.143 if i<2 and (puma or ocean) else 0
            sill=[(x,foot,z) for x,_,z in low[i:i+2]]
            if foot and (i or ocean):
                for j,v in enumerate(sill):
                    a.rod(GREY,v,low[i+j],.027)
                skin(a,DEEP,sill+[(x,0,z) for x,_,z in reversed(sill)],[side*.02,0,-.023])
                a.rod(GREY,*sill,.024)
            else:
                skin(a,DEEP if i<3 else GREY,sill+[low[i+1],p],[side*.024,0,-.022])
        for rail,level,thick,mat in ((low,0,-.038,DEEP),(high,s.roof,.038,s.trim)):
            skin(a,mat,[(0,level,.13),(rail[-1,0],level,B),(0,level,B)],[0,thick,0])
        # Emergency pull, elbow rest, locking quadrant and map pouch.
        x=side*(s.half-.018)
        a.line(AL,.013,(x,.54,-.061),(x-side*.051,.535,-.037),(x-side*.047,.54,.226),(x,.54,.252))
        a.rod(BLACK,(x-side*.05,.54,.008),(x-side*.05,.54,.188),.021)
        soft(a,DEEP,(x,.34,.226),(.053,.241,.361),.02,0)
        a.box('ivory',(x-side*.017,.467,.269),(.022,.064,.218))
        a.pin(GOLD,x,.465,.587,.041,-side*.041,0)
        a.rod(RED,(x-side*.046,.469,.588),(x-side*.046,.504,.464),.014)
        # Wipers: curved parked blades over the lower edge of the windscreen.
        e=1 if puma else 0
        p,q=low[e:e+2]
        for offset in (0,.019):
            a.rod(BLACK,p+[side*.06,.016+offset,0],p*.34+q*.66+[0,.123+offset,-.017],.009)
        a.rod(DEEP,p*.79+q*.21+[0,.143,0],p*.066+q*.934+[0,.115,0],.012)
        if puma:
            a.line(BLACK,.008,(0,.715,-1.45),(0,1.556,-1.035))
            a.rod(AL,low[1]+[0,.079,.023],low[1]*.67+high[1]*.33+[0,0,.024],.012)
        # Transition in section to the cabin; retain a central sight line.
        x0=.29 if k in ('h160','h175') else .245
        w=max(s.width/2,s.half)
        skin(a,s.trim,[(side*x0,.003,B),(side*w,.003,B),(side*(w+.01),1.12,B),
                       (side*(w-.09),max(s.roof,s.height),B),(side*x0,max(s.roof,s.height),B)],(0,0,.038))
        a.box(s.trim,(0,(s.roof+s.height)/2,B),(.63,abs(s.roof-s.height)+.103,.065))
        a.rod(GREY,(side*x0,0,B),(side*x0,min(s.height,s.roof),B),.027)
    o.save(a,'Crew glazing')


def gauge(a,x,y,z,r):
    a.pin(AL,x,y,z,r,.009)
    a.pin(BLACK,x,y,z+.009,r*.88,.006)
    for i in range(13):
        t=pi*(1.2-i*.118)
        a.rod(GOLD if i>10 else LIGHT,(x+.69*r*cos(t),y+.69*r*sin(t),z+.016),
              (x+.82*r*cos(t),y+.82*r*sin(t),z+.016),.00115,5)
    t=1.22+x*3
    a.rod('ivory',(x,y,z+.017),(x+r*.66*cos(t),y+r*.66*sin(t),z+.017),.0018,6)
    a.pin(AL,x,y,z+.017,.003,.003)


def screen(o,a,kind,x,y,z,w,h,keys=True):
    soft(a,DEEP,(x,y,z-.022),(w+.058,h+.057,.034),.013)
    o.display(a,kind,x,y,z,w,h)
    if not keys:
        return
    for side in SIDES:
        for i in range(6):
            u=x+side*(w/2+.018)
            v=y+(i-2.5)*h*.166
            a.box(BLACK,(u,v,z),(.014,.018,.009))
            a.box(LIGHT,(u,v,z+.005),(.007,.0015,.002))
            u=x+(i-2.5)*w*.161
            v=y+side*(h/2+.018)
            a.box(BLACK,(u,v,z),(.017,.013,.01))
            a.box(AL,(u,v,z+.006),(.01,.002,.001))
        a.pin(GREY,x+side*(w/2+.013),y-h/2-.017,z,.011,.012)
        a.pin(BLACK,x+side*(w/2+.013),y-h/2-.017,z+.012,.008,.009)


def instruments(o,s,k):
    a=Parts()
    # Per-station cowl profiles, display decks and centre bays from photographs.
    if k=='h160':
        contour=[(0,1.014),(.34,1.012),(.413,.998),(.576,.988),(.604,.967)]
        pods=[(.221,.814,.151,.20),(.446,.814,.151,.20)]
        extras=[('standby',.226,.583,.076,.077)]
        y0=.665
        soft(a,GREY,(0,.802,-.55),(.149,.251,.017))
        soft(a,AL,(0,.798,-.536),(.101,.212,.02))
        a.box('superAir',(0,.752,-.524),(.089,.109,.006))
        soft(a,GREY,(0,.582,-.578),(.89,.147,.077))
        # The lower control shelf is a separate plate, with a short red
        # toggle on the left and a striped selector below the lamp bank.
        soft(a,DEEP,(-.077,.582,-.541),(.465,.131,.012),.008)
        for i in range(3):
            for j in range(2):
                a.box((GREEN,GOLD,BLACK)[(i+j)%3],(.003+i*.025,.627-j*.012,-.533),
                      (.017,.006,.005))
        for sign in SIDES:
            for d in SIDES:
                a.pin(AL,sign*.418,.58+d*.057,-.541,.005,.007)
                a.pin(LIGHT,sign*.063,.802+d*.095,-.542,.004,.005)
            a.pin(DEEP,sign*.386,.58,-.538,.057,.023)
            a.pin(AL,sign*.386,.58,-.514,.042,.006)
            a.pin(BLACK,sign*.386,.58,-.508,.036,.005)
            a.pin(GREY,sign*.386,.58,-.503,.023,.011)
            a.pin(DEEP,sign*.386,.58,-.492,.015,.002)
        a.pin(AL,-.269,.612,-.536,.017,.015)
        a.rod(RED,(-.269,.612,-.522),(-.269,.629,-.502),.009)
        a.box(BLACK,(-.269,.556,-.525),(.041,.034,.02))
        a.box(GREEN,(-.269,.559,-.513),(.025,.01,.005))
        a.pin(BLACK,-.039,.56,-.536,.022,.03)
        for i in range(-1,2):
            a.rod(GOLD,(-.05+.009*i,.569+.006*i,-.505),(-.03+.009*i,.551+.006*i,-.505),.002)
        bank=(-.211,-.146,-.087,.026,.108)
    elif k=='h175':
        contour=[(0,1.099),(.184,1.095),(.269,1.053),(.561,.99),(.658,.972),(.68,.923)]
        pods=[(.29,.814,.157,.205),(.521,.814,.157,.205)]
        extras=[('eng',-.036,.821,.212,.164),('standby',.146,.898,.057,.055)]
        y0=.636
        for sign in SIDES:
            a.pin(BLACK,sign*.155,1.01,-.561,.034,.035)
            a.pin(AL,sign*.155,1.01,-.526,.025,.007)
            a.pin(DEEP,sign*.155,1.01,-.519,.022,.009)
            for j in range(-1,2):
                a.box(GREY,(sign*.155,1.01+j*.009,-.509),(.034,.003,.004))
            for j in SIDES:
                a.pin(AL,sign*.071,1.022+.01*j,-.533,.003,.006)
        a.box(DEEP,(0,1.022,-.545),(.162,.036,.029))
        # Recess at the side of the central display holds a silver latch.
        soft(a,BLACK,(-.177,.838,-.535),(.036,.145,.036),.008)
        a.pin(GREY,-.177,.825,-.519,.013,.014)
        a.rod(LIGHT,(-.177,.825,-.505),(-.142,.84,-.497),.005)
        bank=tuple(.045*i for i in range(-4,5))
    elif k=='h215':
        contour=[(0,1.089),(.382,1.065),(.624,1.022),(.689,.975),(.712,.897)]
        pods=[(.251,.799,.198,.163),(.519,.799,.196,.166)]
        extras=[('nav',0,.861,.143,.111),('eng',0,.673,.142,.098),
                ('standby',.158,.602,.056,.053)]
        y0=.55
        # Quick reference card clipped alongside the right backup screen.
        a.box(LIGHT,(.271,.598,-.551),(.062,.082,.014))
        a.box(AL,(.271,.64,-.54),(.032,.013,.014))
        for j in range(7):
            a.box(GREY,(.27,.626-.009*j,-.543),(.044-.005*(j%3),.003,.002))
        for side in SIDES:
            a.box(DEEP,(side*.48,.967,-.548),(.113,.039,.022))
            for j in range(4):
                a.box(LIGHT,(side*.48+(j-1.5)*.021,.967,-.536),(.016,.004,.003))
        for u in range(-3,4):
            for v in range(4):
                a.box(BLACK,(u*.024,.963+v*.019,-.539),(.021,.016,.028))
                a.box(RED if v==2 and not u else GREY,(u*.024,.963+v*.019,-.524),(.017,.012,.003))
        bank=(-.577,-.523,-.464,-.398,.405,.464,.522,.577)
    elif k=='h225':
        contour=[(0,1.116),(.381,1.091),(.623,1.053),(.703,1.013),(.729,.874)]
        pods=[(.157,.801,.239,.198),(.472,.801,.241,.199)]
        extras=[('eng',-.136,.598,.081,.053),('standby',.137,.599,.065,.061)]
        y0=.514
        soft(a,DEEP,(0,1.003,-.551),(.277,.089,.035))
        a.box(RED,(.195,.982,-.538),(.085,.022,.022))
        # Two rows of guarded selectors between the small lower displays.
        a.box(BLACK,(0,.589,-.544),(.114,.093,.029))
        for side in SIDES:
            a.line(AL,.004,(side*.047,.553,-.531),(side*.047,.553,-.507),
                   (side*.047,.627,-.507),(side*.047,.627,-.531))
            for j in range(3):
                x=(j-1)*.029
                a.pin(GREY,x,.59+.018*side,-.531,.011,.014)
                a.rod(AL,(x,.59+.018*side,-.518),(x,.584+.018*side,-.502),.004)
            for i in range(4):
                a.pin(AL,side*(.064+i*.126),1.065-i*.009,-.558,.004,.008)
        bank=(-.588,-.53,-.47,-.404,-.347,.347,.407,.465,.526,.583)
    else:
        contour=[(0,1.184),(.196,1.168),(.467,1.066),(.681,1.049),(.749,1.013),(.759,.94)]
        pods=[(.276,.839,.204,.246),(.553,.839,.204,.246)]
        extras=[('nav',0,.839,.205,.246),('keys',-.193,.575,.168,.108),
                ('keys',.193,.575,.168,.108)]
        y0=.662
        soft(a,DEEP,(0,.56,-.584),(.681,.216,.071))
        for j in (-1,0,1):
            a.box(RED,(j*.057,1.127,-.534),(.047,.032,.027))
            a.box(BLACK,(j*.057,1.127,-.519),(.038,.021,.006))
        # Three standby instruments sit beneath the warning lights. The
        # right-hand one has a two-colour horizon and pitch reference.
        for side in SIDES:
            gauge(a,.071*side-.071,1.043,-.557,.035)
            a.pin(BLACK,.247*side,1.043,-.561,.032,.028)
            a.pin(GREY,.247*side,1.043,-.533,.019,.006)
        u=.142
        a.pin(AL,u,1.043,-.557,.035,.012)
        a.pin(BLACK,u,1.043,-.545,.031,.008)
        for side,col in ((-1,'superPlum'),(1,'superSky')):
            skin(a,col,[(u+.026*cos(t),1.043+side*.026*sin(t),-.537)
                        for t in np.linspace(0,pi,12)],(0,0,.003))
            a.box(LIGHT,(u+side*.013,1.043,-.532),(.019,.003,.002))
        a.pin(GOLD,u,1.043,-.533,.003,.004)
        gauge(a,0,.582,-.542,.042)
        bank=()
    # Swept glare shield with eyebrow rolled over the panel face.
    path=[(-u,y) for u,y in contour[:0:-1]]+contour
    a.loft(GREY,[[(x,t,z) for t,z in [(y0,-.848),(y0,-.557),(y-.014,-.557),(y-.014,-.848)]]
                 for x,y in path])
    a.loft(BLACK,[[(x,y+dy,z) for dy,z in ((-.03,-.932),(-.032,-.479),(-.022,-.463),
                  (.003,-.462),(.014,-.471),(.012,-.932))] for x,y in path])
    a.box(DEEP,(0,.277,-.968),(.375,.557,.442))
    a.box(DEEP,(0,(y0+.42)/2,-.713),(.398,y0-.417,.321))
    for sign in SIDES:
        for i,(u,y,w,h) in enumerate(pods):
            kind='pfd' if i else 'eng' if k=='s92' or (k=='h160' and sign<0) else 'nav'
            screen(o,a,kind,u*sign,y,-.512,w,h)
        if k in ('h215','h225'):
            for u in (.289,.366):
                gauge(a,u*sign,.985 if k=='h215' else 1.009,-.557,.031)
        for j in range(6):
            a.pin(AL,sign*(.08+j*.095),contour[0][1]-.027-j*.009,-.478,.003,.016)
    for kind,x,y,w,h in extras:
        screen(o,a,kind,x,y,-.505,w,h,False)
    for i,x in enumerate(bank):
        y=(.564 if i==3 else .583) if k=='h160' else {'h175':.666,'h215':.605,'h225':.586}[k]
        z=-.533
        a.box(DEEP,(x,y,z-.014),(.047,.069,.039))
        if i%3==0:
            a.box(BLACK,(x,y,z+.011),(.031,.039,.016))
            a.box(GREEN if i else RED,(x,y+.011,z+.02),(.022,.007,.003))
        else:
            a.pin(BLACK,x,y,z,.018,.028)
            a.pin(AL,x,y,z+.028,.014,.009)
            a.box(LIGHT,(x,y+.007,z+.038),(.003,.009,.002))
    o.save(a,'Flight instruments')


def switch(a,x,y,z,d,mode=0):
    """Guarded toggle, fluted selector or backlit push tile on a horizontal panel."""
    if mode==0:
        a.box(BLACK,(x,y+.006*d,z),(.027,.012,.031))
        a.box(GREY,(x,y+.013*d,z),(.024,.006,.028))
        a.box(LIGHT,(x,y+.017*d,z+.006),(.015,.002,.003))
    elif mode==1:
        a.pin(AL,x,y,z,.011,.004*d,1)
        a.rod('chrome',(x,y,z),(x,y+.023*d,z+.009),.0038,7)
        a.rod(BLACK,(x,y+.016*d,z+.006),(x,y+.029*d,z+.012),.0053,7)
    elif mode==2:
        a.pin(BLACK,x,y,z,.014,.019*d,1)
        a.pin(AL,x,y+.019*d,z,.011,.009*d,1)
        a.box('ivory',(x,y+.028*d,z-.005),(.003,.002,.009))
    else:
        a.box(DEEP,(x,y+.006*d,z),(.031,.013,.044))
        a.box(RED,(x,y+.015*d,z),(.024,.019,.035))
        a.box('ivory',(x,y+.026*d,z),(.016,.002,.004))
        for u in SIDES:
            a.box(AL,(x+.016*u,y+.016*d,z),(.003,.034,.037))


def keypad(a,x,y,z,w,n=5):
    soft(a,DEEP,(x,y+.006,z),(w,.015,.212),.009,1)
    a.box(BLACK,(x,y+.015,z-.053),(w-.028,.006,.085))
    for i in range(4):
        a.box(GREEN if i%2 else 'superSky',(x-w*.12,y+.019,z-.081+.019*i),
              (.057+i*.009,.002,.003))
        a.box(LIGHT,(x+w*.28,y+.019,z-.081+.019*i),(.026,.002,.004))
    for i in range(7):
        for j in range(n):
            u=x+(i-3)*w*.128
            t=z+.006+j*.021
            a.box(GREY if j else AL,(u,y+.019,t),(w*.109,.011,.018))
            a.box(LIGHT,(u,y+.025,t),(.006,.002,.003))


def pedestal(o,s,k):
    a=Parts()
    # Narrow waist beside the captain's collective. The top surface widens
    # forward of the control sweep, and the equipment is arranged by type.
    w,y,cols={'h160':(.191,.45,4),'h175':(.243,.463,6),'h215':(.196,.445,5),
              'h225':(.207,.454,5),'s92':(.25,.421,6)}[k]
    left=-(s.pilot-.339)
    right=-left
    a.loft(DEEP,[[(x,h,z) for x,h in ((-u,0),(u,0),(u,y),(-u,y))]
                 for z,u in ((-.72,w),(-.266,w),(-.2,right),(.465,right))])
    for sign in SIDES:
        a.rod(AL,(sign*(w-.008),y,-.606),(sign*(w-.008),y,-.273),.007)
        a.rod(GREY,(sign*(right-.005),y,-.199),(sign*(right-.005),y,.451),.007)
    if k in ('h175','s92'):
        for sign in SIDES:
            x=sign*(w-.103)
            keypad(a,x,y,-.382,.174,5 if k=='h175' else 4)
            for i in range(3):
                switch(a,x+(i-1)*.055,y,-.537,1,1+i%2)
        if k=='h175':
            for i in range(4):
                switch(a,0,y,-.465+i*.053,1,3 if i<2 else 2)
            soft(a,WEB,(0,y+.041,.078),(.133,.069,.155),.047,1)
            for side in SIDES:
                a.pin(AL,.094*side,y,.054,.028,.014,1)
        else:
            for sign in SIDES:
                a.box(BLACK,(.082*sign,y+.012,.095),(.132,.022,.114))
                for j in range(3):
                    for i in range(4):
                        a.box(GREEN if j==2 else AL,(.082*sign+(i-1.5)*.026,y+.026,.061+.032*j),
                              (.019,.007,.014))
    elif k=='h160':
        keypad(a,-.078,y,-.409,.161)
        for i in range(4):
            for j in range(3):
                switch(a,.037+.051*j,y,-.478+.054*i,1,(i+j)%3)
        soft(a,AL,(0,y+.012,.084),(.19,.022,.161),.02,1)
        for sign in SIDES:
            rim(a,BLACK,(sign*.046,y+.024,.089),.039)
            a.pin(GREY,sign*.046,y+.037,.089,.025,.021,1)
    else:
        keypad(a,-.053 if k=='h215' else .01,y,-.39,.159)
        for sign in SIDES:
            for j in range(4):
                switch(a,sign*(w-.034),y,-.476+.051*j,1,2 if j in (0,3) else 1)
        for i in range(3 if k=='h215' else 2):
            u=.057+i*.035 if k=='h215' else -.128+i*.039
            a.box(BLACK,(u,y+.01,-.394),(.03,.019,.156))
            for j in range(6):
                a.box(GREEN if j<4 else GOLD,(u,y+.02,-.45+.023*j),(.014,.002,.01))
        for i in range(4):
            for j in range(3):
                switch(a,(i-1.5)*.051,y,.039+j*.048,1,(i+j)%3)
    for row,z in enumerate((-.156,-.093,-.032,.234,.291,.348,.405)):
        a.box(GREY,(0,y+.002,z),(right*2-.025,.005,.053))
        for i in range(cols):
            x=(i-(cols-1)*.5)*(2*right-.06)/cols
            switch(a,x,y+.005,z,1,(row+i//3)%3)
            a.box(GREEN if i==2 else LIGHT,(x,y+.006,z-.021),(.016,.002,.003))
    o.save(a,'Pedestal')


def overhead(o,s,k):
    a=Parts()
    w,n,t={'h160':(.244,4,-.353),'h175':(.297,6,-.442),'h215':(.205,7,-.497),
           'h225':(.241,8,-.536),'s92':(.32,9,-.588)}[k]
    h=s.roof-.077
    soft(a,s.trim,(0,h+.041,.01),(w*2+.067,.09,1.256),.064,1)
    for sign in SIDES:
        x0=sign*(w/2+.006)
        soft(a,DEEP,(x0,h,t+.069*n),(w-.008,.021,.138*n+.011),.018,1)
        for row in range(n):
            z=t+.071+row*.138
            a.box(GREY,(x0,h-.014,z),(w-.021,.012,.128))
            words=(('PWR','ENG 1','GEN 1','FUEL','HYD','NAV','CABIN','ICE','AUX'),
                   ('LIGHT','ENG 2','GEN 2','FIRE','ROTOR','COM','PITOT','HEAT','TEST'))
            legend(a,LIGHT,words[sign>0][row],np.array([x0,h-.022,z-.054]),[1,0,0],[0,0,1],.011)
            for j in SIDES:
                a.box(AL,(x0+j*w*.294,h-.021,z-.054),(w*.216,.002,.003))
            count=5 if w>.26 else 4
            for i in range(count):
                x=x0+(i-(count-1)/2)*(w-.053)/count
                switch(a,x,h-.02,z-.023,-1,3 if row==1 and i<2 else (row+i//2)%3)
                if row!=0 or i>0:
                    switch(a,x,h-.02,z+.027,-1,(row//2+1)%3)
                a.box(GREEN if i==1 and row%2 else LIGHT,(x,h-.021,z+.051),(.013,.003,.004))
        # Two working rockers mounted below the first bank, on each side
        # of the centre seam, with clearance from the engraved face.
        x=x0-(count-1)*.5*(w-.053)/count
        z=t+.098
        a.box(BLACK,(x,h-.024,z),(.036,.009,.042))
        b=Parts()
        b.box(AL,(x,h-.046,z),(.03,.014,.036))
        b.box(GOLD if sign==1 else GREEN,(x,h-.054,z+.009),(.02,.003,.006))
        o.joint(b,'Dome light' if sign>0 else 'Avionics bus','light' if sign>0 else 'display',
                [x,h-.046,z],[1,0,0],.414)
        for j in range(2):
            x=sign*(w+.108+.163*j)
            rim(a,GREY,(x,s.roof,.441),.061,-1)
            a.pin('lamp' if not j else AL,x,s.roof-.014,.441,.032,-.011,1)
        if k in ('h215','h225','s92'):
            # Overhead power levers and brake handle below the primary banks.
            x=sign*(w-.058)
            a.line(AL,.011,(x,h,-.555),(x,h-.166,-.62),(x,h-.167,-.707))
            a.rod(RED if k!='s92' else GOLD,(x-.04,h-.168,-.71),(x+.04,h-.168,-.71),.022)
            a.box(GOLD,(x,h-.14,-.612),(.023,.042,.021))
        else:
            a.line(BLACK,.008,(sign*.039,h,.369),(sign*.039,h-.092,.337),
                   (sign*.039,h-.092,.196))
            a.rod(GOLD,(sign*.039,h-.09,.238),(sign*.039,h-.09,.189),.012)
    o.save(a,'Overhead electrical and engines')


def harness(a,x,z,sign,width,y0,y1,color):
    for d in SIDES:
        pts=[(x+d*width*.27,y1,z-sign*.02),(x+d*width*.27,y1-.027,z-sign*.069),
             (x+d*width*.19,(y0+y1)*.5,z-sign*.146),(x+d*.021,y0,z-sign*.191)]
        belt(a,color,pts,.039)
        belt(a,color,[(x+d*width*.42,.432,z-sign*.19),
                      (x+d*width*.29,.478,z-sign*.226),pts[-1]],.042,2)
        soft(a,AL,pts[2],(.051,.039,.015),.006)
    a.pin(BLACK,x,y0,z-sign*.19,.038,-sign*.023)
    a.pin(AL,x,y0,z-sign*.213,.025,-sign*.009)
    a.box(LIGHT,(x,y0,z-sign*.224),(.032,.007,.003))


def pilot_seat(o,s,k,x,tag):
    a=Parts()
    cap=s.fabric
    for d in SIDES:
        u=x+d*.125
        soft(a,AL,(u,.017,.334),(.036,.031,.636),.007,1)
        for i in range(7):
            a.pin(DEEP,u,.031,.059+i*.085,.006,.004,1)
        a.box(BLACK,(u,.061,.336),(.059,.052,.395))
        a.line(AL,.024,(u,.078,.189),(u,.221,.433),(u,.349,.209))
        a.line(GREY,.022,(u,.075,.423),(u,.209,.196),(u,.337,.452))
        a.pin(AL,u,.219,.304,.031,d*.054,0)
    soft(a,DEEP,(x,.331,.286),(.408,.076,.454),.04,1)
    soft(a,cap,(x,.41,.287),(.397,.108,.449),.054,1)
    soft(a,'superFoam',(x,.46,.279),(.316,.028,.376),.041,1)
    for d in SIDES:
        a.pin(AL,x+.185*d,.368,.44,.051,.026*d,0)
        a.pin(BLACK,x+.208*d,.368,.44,.039,.011*d,0)
        a.line(AL,.009,(x+.19*d,.352,.382),(x+.207*d,.268,.297),(x+.207*d,.268,.231))
        a.rod(GOLD,(x+.208*d,.268,.253),(x+.208*d,.268,.206),.014)
        a.pin(AL,x+d*.147,.685,.515,.036,.063*d,0)
        soft(a,DEEP,(x+d*.191,.703,.396),(.057,.053,.282),.024,1)
    profile=[(.362,.47,.343),(.593,.506,.411),(.859,.552,.407),(1.014,.579,.333)]
    for mat,t,shift in ((GREY,.105,.04),(cap,.101,-.032)):
        a.loft(mat,[[(x+u,y,z+shift+v) for u,v in arc(w,t,.046,4)] for y,z,w in profile])
    if k in ('h160','h175'):
        a.line(AL,.024,(x-.139,1,.597),(x-.115,1.185,.626),(x+.115,1.185,.626),(x+.139,1,.597))
        soft(a,cap,(x,1.144,.591),(.292,.169,.115),.057)
    else:
        for d in SIDES:
            a.pin(AL,x+.09*d,.961,.602,.011,.184,1)
        soft(a,BLACK,(x,1.124,.609),(.311,.19,.119),.065)
        soft(a,cap,(x,1.144,.548),(.291,.142,.052),.048)
    harness(a,x,.522,1,.394,.521,1.032,WEB if k!='h175' else 'superStrap')
    # Stitched rear pocket, folded chart or H160 first-aid pack.
    soft(a,DEEP,(x,.725,.657),(.331,.341,.054),.024)
    if k=='h160' and x>0:
        soft(a,BLACK,(x,.726,.699),(.25,.265,.068),.033)
        a.box(GREEN,(x,.743,.736),(.125,.125,.008))
        for u,v in ((.034,.087),(.087,.034)):
            a.box('ivory',(x,.743,.742),(u,v,.004))
    else:
        a.box('ivory',(x,.818,.69),(.251,.172,.008))
        for i in range(3):
            a.box('superIce',(x,.84+i*.017,.697),(.186,.006,.002))
        soft(a,cap,(x,.695,.704),(.305,.23,.028),.023)
        a.box(WEB,(x,.8,.72),(.301,.016,.004))
    o.save(a,'Cabin pilot seat '+tag)


def collective(o,c,tag,k):
    """Build in lever coordinates. The original pivot and throw stay fixed."""
    d=Parts()
    d.pin(AL,-.034,0.,0.,.041,.068,0)
    for side in SIDES:
        d.pin(DEEP,side*.034,0.,0.,.026,side*.006,0)
        d.pin(AL,side*.04,0.,0.,.011,side*.004,0)

    def mould(mat,sections):
        # Distance from hinge, rise above shaft, width, depth, corner radius.
        d.loft(mat,[[(x,y+dy,-station) for x,dy in arc(w,h,r,5)]
                    for station,y,w,h,r in sections])

    def hat(x,z,y):
        d.pin(AL,x,y,z,.014,.003,1)
        d.pin(BLACK,x,y+.003,z,.012,.008,1)
        d.pin(GREY,x,y+.011,z,.009,.003,1)
        for w,l in ((.014,.003),(.003,.014)):
            d.box(AL,(x,y+.015,z),(w,.002,l))

    def rocker(x,z,y):
        soft(d,BLACK,(x,y+.003,z),(.018,.007,.027),.003,1)
        soft(d,GREY,(x,y+.009,z),(.014,.008,.022),.003,1)
        for offset in (-.006,0,.006):
            d.box(AL,(x,y+.013,z+offset),(.012,.0015,.0018))

    def trigger(station):
        d.pin(AL,-.014,-.019,-station,.008,.028,0)
        d.line(BLACK,.007,(0,-.021,-station),(0,-.039,-station+.016),
               (0,-.036,-station+.067),(0,-.023,-station+.073))
        soft(d,DEEP,(0,-.038,-station+.041),(.022,.011,.047),.005,1)

    if k=='s92':
        # Box-section shank and square transition beneath the round grip.
        mould(GREY,[(.005,0,.047,.054,.006),(.189,0,.044,.046,.005),
                    (.244,0,.053,.055,.005),(.327,0,.053,.055,.005)])
        d.box(DEEP,(0,.026,-.281),(.048,.006,.077))
        d.pin(AL,0,.029,-.284,.006,.003,1)
        d.pin(AL,0,0,-.325,.031,-.006)
        d.pin(BLACK,0,0,-.33,.022,-.069)
        mould(BLACK,[(.388,0,.045,.044,.022),(.405,0,.052,.051,.025),
                     (.478,.005,.049,.047,.022),(.515,.012,.056,.06,.025)])
        trigger(.487)
        soft(d,DEEP,(0,.014,-.545),(.083,.064,.098),.014,1)
        soft(d,BLACK,(0,.047,-.545),(.078,.006,.09),.01,1)
        hat(.015,-.528,.05)
        rocker(-.019,-.528,.05)
        rocker(.015,-.568,.05)
        d.pin(AL,-.018,.05,-.567,.011,.004,1)
        d.pin(GREY,-.018,.054,-.567,.007,.009,1)
    elif k in ('h215','h225'):
        # Super Puma family reference: curved neck, switch block at heel,
        # broad shoulder with paired roller switches and lateral control.
        d.pin(GREY,0,0,0,.02,-.37)
        d.pin(AL,0,0,-.343,.024,-.012)
        mould(BLACK,[(.355,0,.046,.05,.016),(.396,0,.045,.049,.019),
                     (.445,.004,.042,.044,.018),(.485,.015,.044,.045,.018),
                     (.514,.03,.055,.053,.019),(.533,.04,.059,.056,.018)])
        soft(d,DEEP,(.022,.011,-.386),(.039,.048,.052),.008)
        for z in (-.373,-.397):
            d.pin(AL,.04,.014,z,.006,.007,0)
        trigger(.464)
        mould(DEEP,[(.499,.035,.065,.046,.011),(.522,.04,.097,.065,.012),
                    (.563,.04,.097,.065,.013),(.593,.036,.079,.052,.009)])
        for z in (-.529,-.557):
            d.pin(BLACK,-.029,.073,z,.01,.025,0)
            for i in range(4):
                d.pin(AL,-.027+i*.006,.073,z,.0105,.0015,0)
        hat(.017,-.542,.072)
        soft(d,GREY,(-.012,.07,-.58),(.044,.019,.022),.005)
        d.pin(BLACK,-.013,.079,-.58,.008,.005,1)
        d.pin(AL,.019,.025,-.52,.011,.029,0)
        d.pin(RED,.044,.025,-.52,.009,.005,0)
    else:
        # Helionix: common friction trigger and transition sleeve. The
        # individual button groupings below illustrate documented functions.
        d.pin(GREY,0,0,0,.021,-.348)
        d.pin(DEEP,0,0,-.318,.025,-.042)
        d.pin(AL,0,0,-.353,.026,-.006)
        trigger(.484)
        if k=='h160':
            mould(BLACK,[(.355,0,.052,.048,.021),(.381,0,.047,.044,.021),
                         (.424,0,.043,.043,.02),(.477,.006,.053,.051,.024),
                         (.51,.009,.064,.054,.021)])
            mould(DEEP,[(.484,.011,.056,.044,.015),(.51,.015,.089,.066,.018),
                        (.554,.015,.094,.066,.019),(.588,.009,.072,.054,.016)])
            hat(.017,-.521,.048)
            rocker(-.017,-.52,.048)
            rocker(.017,-.553,.048)
            d.pin(AL,-.016,.048,-.553,.011,.004,1)
            d.pin(RED,-.016,.052,-.553,.008,.007,1)
            d.pin(GREY,-.043,.019,-.545,.01,-.007,0)
        else:
            mould(BLACK,[(.352,0,.05,.048,.022),(.388,0,.047,.046,.022),
                         (.467,0,.046,.045,.022),(.499,.004,.055,.052,.019)])
            soft(d,DEEP,(0,.008,-.54),(.088,.061,.111),.021,1)
            soft(d,GREY,(0,.039,-.548),(.076,.009,.081),.012,1)
            hat(.015,-.531,.043)
            rocker(-.017,-.531,.043)
            for j in SIDES:
                d.pin(BLACK,j*.016,.043,-.568,.011,.005,1)
                d.pin(AL,j*.016,.048,-.568,.008,.006,1)
            d.pin(RED,.039,.012,-.525,.009,.008,0)

    pivot=[c,.365,.422]
    tilt=np.arctan2(.097,.369)
    rotation=np.array([[1,0,0],[0,cos(tilt),-sin(tilt)],[0,sin(tilt),cos(tilt)]])
    for vertices,_ in d.groups.values():
        vertices[:]=(np.asarray(vertices)@rotation.T+pivot).tolist()
    o.joint(d,'Collective '+tag,'collective',pivot,[1,0,0],.341)


def controls(o,s,k):
    a=Parts()
    for side,tag in ((-1,'L'),(1,'R')):
        x=side*s.pilot
        pilot_seat(o,s,k,x,tag)
        # Raised elastomer gaiter; the separate gimbal pivots above its crown.
        z=-.278 if k in ('h215','h225') else -.254
        a.loft(BLACK,[[(x+r*cos(t),y,z+r*sin(t)) for t in np.arange(16)*tau/16]
                      for y,r in ((0,.091),(.03,.09),(.05,.061),(.063,.078),(.083,.053),
                                  (.093,.063),(.114,.037))])
        d=Parts()
        d.pin(AL,x,.119,z,.032,.038,1)
        bend={'h160':.052,'h175':.069,'h215':.085,'h225':.094,'s92':.04}[k]
        reach=.088 if k in ('h215','h225') else .034
        u=x+reach
        h=.704 if k!='s92' else .759
        v=z+bend
        d.line(DEEP,.021,(x,.142,z),(x,.353,z-.025),(x,.488,z),
               (u,h-.152,v),(u,h-.13,v+.006))
        d.rod(BLACK,(u,h-.155,v),(u,h-.042,v+.031),.029,12)
        for j in range(5):
            d.pin(GREY,u,h-.144+j*.017,v+j*.004,.03,.004,1)
        soft(d,BLACK,(u,h-.01,v+.032),(.106,.09,.083),.031)
        d.rod(RED,(u-.026,h-.053,v),(u-.026,h-.093,v-.012),.011)
        for i,(dx,dy,col) in enumerate(((-.026,.017,RED),(.007,.019,GREY),
                                     (-.016,-.014,GOLD),(.024,-.011,AL))):
            d.pin(col,u+dx,h+dy,v+.072,.013 if i==1 else .009,.011)
        d.box(AL,(u+.007,h+.019,v+.085),(.023,.005,.005))
        o.joint(d,'Cyclic '+tag,'ailerons',[x,.134,z],[0,0,1],-.112)
        o.rig[-1]['pitch']=.107
        c=x-.273
        a.box(DEEP,(c,.157,.423),(.093,.313,.154))
        collective(o,c,tag,k)
        for j,name in ((-1,'port'),(1,'starboard')):
            u=x+.117*j
            a.box(AL,(u,.017,-.713),(.164,.034,.377))
            a.box(BLACK,(u,.037,-.713),(.123,.006,.295))
            d=Parts()
            d.rod(AL,(u,.055,-.8),(u,.193,-.736),.019)
            d.pin(GREY,u-.084,.183,-.739,.022,.168,0)
            soft(d,AL,(u,.225,-.71),(.13,.153,.028),.018)
            for i in range(5):
                d.box(BLACK,(u,.176+i*.025,-.693),(.113,.011,.008))
            o.joint(d,'Pedal '+tag+' '+name,'yaw',[u,.186,-.733],[1,0,0],.071*j,[0,0,-.061*j])
    o.save(a,'Control mounts')


def half_width(s,y):
    return s.width/2-float(np.interp(y/s.height,[0,.24,.5,.78,.918,1],s.hull))


def gasket(a,mat,outer,inner,side):
    # Explicit quad winding. The reveals are open through to the apron.
    v,f=a.groups[mat]
    at=len(v)
    n=len(outer)
    v.extend(outer)
    v.extend(inner)
    for i in range(n):
        p,q=at+i,at+(i+1)%n
        if side<0:
            p,q=q,p
        f.extend(((p,q,q+n),(p,q+n,p+n)))


def window(a,s,side,start,end,shape,door=False):
    """Skin from bay boundary to rolled bezel and hollow gasket.
    Moving door has its own planar outer track clear of the curved fixed sill.
    """
    w,h,r,centre=shape
    middle=(start+end)/2
    edge=s.width/2+.089
    base,top=(.025,s.height-.058) if door else (0,s.height)
    def band(width,height,radius,y0,dx):
        points=list(arc(width,height,radius,7))
        rim=[]
        for i,(u,v) in enumerate(points):
            uu,vv=points[(i+1)%len(points)]
            for t in np.arange(11)/11 if i%14==13 else (0,):
                y=y0+v+(vv-v)*t
                z=middle+u+(uu-u)*t
                x=edge if door else half_width(s,y)
                rim.append((side*(x+dx),y,z))
        return rim
    def perimeter(offset):
        return band(end-start,top-base,0,(base+top)/2,offset)
    prev=perimeter(0)
    # A continuous rubber return keeps the H175 corner in one quantized mesh.
    return_mat=BLACK if s.deck.startswith('H175') else DEEP
    for mat,delta,x in ((s.trim,.035,0),('superPearl' if s.deck.startswith('H160') else AL,.027,-.009),
                        (s.trim,.009,.006),(BLACK,0,.016),(return_mat,0,.034),
                        (AL,.012,.04),(GREY,.042,.04)):
        loop=band(w+2*delta,h+2*delta,r+delta,centre,x)
        gasket(a,mat,prev,loop,side)
        prev=loop
    gasket(a,AL,prev,perimeter(.04),side)
    gasket(a,DEEP,perimeter(.04),perimeter(0),side)
    # Pull tab at the upper forward corner and a small luminous exit plate.
    y=centre+h/2+.047
    x=side*((edge if door else half_width(s,y))-.009)
    a.box('ivory',(x,y,middle),(.018,.037,.117))
    legend(a,RED,'EXIT',np.array([x-side*.012,y,middle]),[0,0,side],[0,1,0],.019)
    a.box(RED,(side*((edge if door else half_width(s,centre))-.01),centre-.073,
               middle-w/2-.022),(.016,.083,.017))


def wall_web(a,s,side,z0,z1,y0,y1,mat):
    ys=sorted({y0,y1,*[s.height*f for f in (.24,.50,.78,.918) if y0<s.height*f<y1]})
    a.loft(mat,[[(side*(half_width(s,y)+t),y,z) for t,z in
                 ((0,z0),(0,z1),(.043,z1),(.043,z0))] for y in ys])


def slide(o,a,s,side,start,end,shape,panes):
    d=Parts()
    w,h=s.width/2,s.height
    # Interior face of the movable leaf remains outboard of the fixed wall
    # including the latch and the retaining rollers, throughout the stroke.
    span=(end-start+.04)/panes
    for n in range(panes):
        z=start-.02+n*span
        window(d,s,side,z,z+span,shape,True)
    for z in (start,end):
        # The jamb spans from the curved lining all the way to the flat rail.
        a.loft(AL,[[(side*x,y,z+dz) for x,dz in
                    ((half_width(s,y)-.002,-.025),(w+.054,-.025),
                     (w+.054,.025),(half_width(s,y)-.002,.025))]
                   for y in np.linspace(0,h,24)])
        d.box(DEEP,(side*(w+.075),h/2,z),(.031,h-.12,.025))
        for y in (.076,h-.114):
            d.pin(AL,side*(w+.093),y,z,.028,-side*.032,0)
            d.pin(BLACK,side*(w+.078),y,z,.033,-side*.011,0)
    for y0,y1 in ((0,.052),(h-.094,h)):
        a.loft(s.trim,[[(side*x,y,z) for x,z in
                    ((half_width(s,y),start),(w+.054,start),(w+.054,end),(half_width(s,y),end))]
                   for y in np.linspace(y0,y1,6)])
    stroke=min(end-start-.045,B+s.length-end-.06)
    for y in (.015,h-.039):
        a.box(AL,(side*(w+.088),y,(end+start+stroke)/2),(.055,.013,end-start+stroke+.12))
    z=start+.143
    x=side*(w+.087)
    soft(d,GREY,(x,.41,z),(.018,.169,.19),.031,0)
    d.pin(GOLD,x,.417,z,.042,-side*.019,0)
    d.rod(RED,(x-.011*side,.417,z),(x-.011*side,.422,z+.141),.014)
    d.line(AL,.011,(x,.283,z+.057),(x-.014*side,.275,z+.057),
           (x-.014*side,.275,z+.349),(x,.283,z+.349))
    o.joint(d,'Cabin slider '+('RH' if side>0 else 'LH'),'cabin_doors',
            [x,h/2,(start+end)/2],[0,1,0],0,[0,0,stroke])


def liner(o,s,k):
    a=Parts()
    end=B+s.length
    h=s.height
    # Station list: fixed window, moving leaf (one or two lights), solid web.
    # H160 and S-92 have a forward boarding aperture. Super Pumas have a
    # mid-cabin double-light door. S-92 has only a starboard entrance here.
    glazing={
        'h160':[(.133,0), (1.30,1,(.996,.699,.096,.921)),(2.41,0,(.785,.617,.137,.926))],
        'h175':[(1.093,0,(.716,.665,.121,.894)),(2.62,2,(.594,.618,.107,.876)),
                 (3.63,0,(.614,.69,.162,.866))],
        'h215':[(1.481,0,(.351,.623,.137,.918)),(1.91,0),(3.21,2,(.376,.575,.126,.927)),
                 (4.278,0,(.337,.582,.114,.889)),(5.15,0,(.317,.559,.133,.886))],
        'h225':[(1.21,0,(.387,.617,.151,.897)),(1.98,0,(.363,.611,.133,.902)),
                 (3.28,2,(.393,.595,.147,.922)),(4.23,0,(.375,.617,.16,.883)),
                 (5.09,0,(.325,.536,.14,.874))],
        's92':[(.061,0),(1.011,1,(.485,.501,.094,1.122))]+
              [(1.011+.778*i,0,(.469,.507,.117,1.135)) for i in range(1,7)]
    }[k]
    for side in SIDES:
        z=B
        for position,n,*pane in glazing+[(s.length,0)]:
            stop=B+position
            if stop-z<.001:
                continue
            if not pane:
                wall_web(a,s,side,z,stop,0,h,s.trim)
            elif n and (side==1 or k!='s92'):
                slide(o,a,s,side,z,stop,pane[0],n)
            else:
                window(a,s,side,z,stop,pane[0])
                if k in ('h215','h225'):
                    for y in np.arange(.16,.59,.091):
                        u=side*(half_width(s,y)-.004)
                        a.rod('superStrap',(u,y,z+.042),(u,y,stop-.042),.004)
                if k=='s92':
                    soft(a,'superPearl',(side*.99,.461,(stop+z)/2),(.04,.753,stop-z-.041),.052,0)
            if position<s.length-.04:
                wall_web(a,s,side,stop-.019,stop+.019,0,h,AL)
                rail=[(side*(half_width(s,y)-.008),y,stop) for y in np.linspace(0,h,14)]
                a.line(s.trim,.022,*rail)
            z=stop
    # Sectional roof and floor follow the sidewall spread at their endpoints.
    a.box('superFelt' if k!='h160' else 'superDove',(0,-.027,B+s.length/2),
          (2*half_width(s,0)+.08,.054,s.length))
    a.box(s.trim,(0,h+.023,B+s.length/2),(2*half_width(s,h)+.075,.046,s.length))
    if k not in ('h215','h225','s92'):
        # The waisted section needs horizontal strips across the aft bulkhead.
        a.loft(s.trim,[[(d*half_width(s,y),y,z) for d,z in
                        ((-1,end),(1,end),(1,end+.04),(-1,end+.04))]
                       for y in np.linspace(0,h,21)])
    if k!='h160':
        rails={'h175':(.227,.643,.847),'h215':(.149,.557,.715),
               'h225':(.11,.482,.687),'s92':(.173,.48,.78)}[k]
        for sign in SIDES:
            for x in rails:
                a.box(AL,(sign*x,.004,B+s.length/2),(.037,.008,s.length))
                a.box(BLACK,(sign*x,.009,B+s.length/2),(.013,.003,s.length))
                for z in np.arange(B+.066,end,.147):
                    a.box('chrome',(sign*x,.011,z),(.02,.003,.024))
    o.save(a,'Cabin frames and floor')


def crown(o,s,k):
    a=Parts()
    h=s.height
    z=B+s.length/2
    if k=='h160':
        for sign in SIDES:
            for x,w,trim in ((.105,.206,'superFoam'),(.343,.25,'superWhite'),
                             (.55,.132,'superDove'),(.658,.031,'lamp')):
                soft(a,trim,(x*sign,h-.018,z),(w,.045,s.length-.04),.018,1)
            for r in (.42,1.973):
                soft(a,AL,(sign*.356,h-.045,B+r),(.281,.024,.085),.018,1)
                for i in range(3):
                    x=sign*(.27+i*.084)
                    rim(a,DEEP,(x,h-.054,B+r),.03,-1)
                    a.pin('lamp' if i==0 else AL,x,h-.067,B+r,.017,-.006,1)
    elif k in ('h215','h225'):
        # Exposed frames, twin wiring trunks, lamp cages and quilted blankets.
        for j in range(8):
            zz=B+(j+.5)*s.length/8
            soft(a,s.trim,(0,h-.008,zz),(.862,.026,s.length/8-.026),.059,1)
            for i in range(-4,5):
                a.box(GREY,(i*.095,h-.023,zz),(.004,.003,s.length/8-.061))
            if j%2==0:
                soft(a,GREY,(0,h-.038,zz),(.263,.034,.147),.026,1)
                soft(a,'lamp',(0,h-.067,zz),(.191,.03,.097),.016,1)
                for i in range(-2,3):
                    a.line(AL,.004,(i*.039,h-.04,zz-.062),(i*.039,h-.091,zz-.05),
                           (i*.039,h-.091,zz+.05),(i*.039,h-.04,zz+.062))
            else:
                a.box(AL,(0,h-.031,zz),(.688,.023,.044))
                for sign in SIDES:
                    a.line(BLACK,.012,(sign*.237,h-.027,zz),(sign*.237,h-.107,zz),
                           (sign*.387,h-.107,zz),(sign*.387,h-.027,zz))
        for sign in SIDES:
            for j in range(3):
                x=sign*(.441+.046*j)
                a.rod(GREY if j!=1 else WEB,(x,h-.045,B),(x,h-.045,B+s.length),.022)
            for zz in np.arange(B+.26,B+s.length,.467):
                a.box(AL,(sign*.487,h-.046,zz),(.152,.061,.019))
    else:
        n=4 if k=='h175' else 7
        for sign in SIDES:
            x=sign*(.611 if k=='h175' else .681)
            soft(a,'superPearl',(x,h-.048,z),(.233,.109,s.length),.045,2)
            a.box('lamp',(x*.76,h-.013,z),(.04,.031,s.length-.072))
            for i in range(n):
                t=B+(i+.5)*s.length/n
                soft(a,AL,(x,h-.105,t),(.151,.02,.274),.032,1)
                for j in SIDES:
                    rim(a,GREY,(x,h-.116,t+.064*j),.043,-1)
                    a.pin('lamp' if j>0 else AL,x,h-.129,t+.064*j,.024,-.012,1)
                soft(a,'superLight' if k=='h175' else 'superPearl',
                     (sign*.214,h-.014,t),(.418,.037,s.length/n-.028),.026,1)
        if k=='h175':
            a.box('superStrap',(0,h-.031,z),(.202,.036,s.length))
            for zz in np.arange(B+.4,B+s.length,.88):
                for sign in SIDES:
                    rim(a,AL,(sign*.049,h-.051,zz),.036,-1)
        else:
            for i in range(n):
                x=0
                t=B+(i+.5)*s.length/n
                soft(a,AL,(x,h-.039,t),(.195,.025,.227),.024,1)
                for j in range(-4,5):
                    a.box(GREY,(x,h-.054,t+j*.02),(.134,.006,.008))
    o.save(a,'Cabin ceiling')


def lounge(o,s,view):
    # ACH160-style face-to-face pairs, split saddle cabinets, navy carpet inlays.
    a=Parts()
    for j in range(-6,7):
        pts=[]
        for t in np.linspace(0,s.length,48):
            v=j*.123+.052*sin(t*3.66+j*.39)+.027*cos(t*7.97-j*.4)
            pts.append((v,.003,B+t))
        belt(a,'superOcean',pts,.011+.004*(j%3))
    for sign in SIDES:
        # Side ledge folds into the fixed part aft of the door track.
        x=sign*.784
        soft(a,'superPearl',(x,.245,B+1.613),(.14,.474,.612),.034,0)
        soft(a,'superWhite',(x-sign*.071,.247,B+1.607),(.018,.394,.544),.024,0)
        soft(a,AL,(x,.487,B+1.617),(.144,.021,.589),.017,1)
        a.box(BLACK,(x-sign*.085,.395,B+1.576),(.011,.03,.158))
        rim(a,AL,(x,.497,B+1.817),.048)
    for sign,base in ((-1,B+.174),(1,B+s.length-.168)):
        z=base-.219*sign
        soft(a,AL,(0,.337,z),(.189,.524,.53),.069,0)
        soft(a,'superOcean',(0,.341,z-.008*sign),(.17,.525,.543),.071,0)
        soft(a,'superPearl',(0,.344,z-.017*sign),(.045,.529,.55),.075,0)
        # Polished waterfall trim continues over the curved end of each console.
        for d in SIDES:
            a.line(AL,.006,*[(d*.03,.539+.069*sin(t),z-sign*(.227+.068*cos(t)))
                             for t in np.linspace(0,pi/2,7)],(d*.03,.61,z+.061*sign))
        for j in range(3):
            a.box(AL,(0,.482-.056*j,z-.296*sign),(.052,.048,.011))
            a.box(DEEP,(0,.482-.056*j,z-.303*sign),(.035,.026,.005))
            a.box(LIGHT,(0,.481-.056*j,z-.306*sign),(.018,.004,.003))
        for side in SIDES:
            a.box(BLACK,(side*.05,.607,z-.131*sign),(.058,.01,.111))
            a.box('superMap',(side*.05,.613,z-.132*sign),(.048,.004,.096))
            for j in range(3):
                a.box(LIGHT,(side*.05,.616,z+sign*(-.159+j*.017)),(.031,.002,.003))
            x=.418*side
            soft(a,GREY,(x,.117,z),(.441,.219,.449),.046,1)
            soft(a,'superPearl',(x,.25,z),(.562,.112,.581),.052,1)
            soft(a,'superWhite',(x,.357,z),(.462,.153,.498),.063,1)
            soft(a,'superPearl',(x,.421,z),(.382,.039,.386),.037,1)
            for d in SIDES:
                u=x+.263*d
                soft(a,'superPearl',(u,.442,z),(.09,.415,.557),.084,0)
                soft(a,'superWhite',(u,.642,z),(.092,.061,.463),.029,1)
            a.loft('superPearl',[[(x+u,y,base+sign*off+v) for u,v in arc(w,.156,.062)]
                   for w,y,off in ((.51,.365,-.093),(.55,.685,-.05),(.484,.975,.014),
                                   (.451,1.069,.026),(.399,1.096,.031))])
            soft(a,'superWhite',(x,.731,base-.121*sign),(.378,.571,.1),.065)
            soft(a,'superPearl',(x,.744,base-.169*sign),(.324,.47,.018),.051)
            for d in SIDES:
                a.pin(AL,x+.101*d,1.078,base,.011,.095,1)
                a.line('superDove',.003,(x+d*.11,.512,base-.179*sign),
                       (x+d*.131,.748,base-.179*sign),(x+d*.128,.967,base-.179*sign))
                # Chrome rectangular armrest switches, with recessed ends.
                u=x+.263*d
                soft(a,AL,(u,.544,z-.283*sign),(.044,.107,.014),.012)
                a.box(GREY,(u,.544,z-.291*sign),(.025,.075,.006))
                a.box(LIGHT,(u,.554,z-.296*sign),(.019,.029,.007))
            soft(a,'superWhite',(x,1.197,base),(.365,.188,.172),.068)
            belt(a,WEB,[(x+v,.45+.044*abs(v),z+.05*sign) for v in (-.225,-.137,0,.137,.225)],.041,2)
            soft(a,AL,(x,.466,z+.049*sign),(.084,.029,.056),.021,1)
            a.box(BLACK,(x,.482,z+.051*sign),(.044,.004,.022))
    o.save(a,'Cabin ACH club and dividers')
    view([0,1.079,B+.575],[0,.728,B+2.213],78,'對坐包廂','Club lounge','対面シート')
    view([.019,1.071,B+1.958],[0,.79,B+.222],80,'前排與駕駛艙','Forward pair','前列と操縦室')
    view([-.507,1.069,B+1.211],[.88,.761,B+.934],79,'全景滑門','Panoramic slider','パノラマドア')
    view([-.52,1.115,B+1.384],[.015,.477,B+2.03],72,'座間櫃與地毯','Centre cabinet','センターキャビネット')
    view([.281,.812,B+1.356],[.009,.518,B+1.826],57,'扶手與控制面板','Armrest controls','肘掛けと操作パネル')
    return 6


def offshore(o,s,view):
    a=Parts()
    # Two bays of facing seats. Across the middle the seatbacks meet in
    # pairs. Positive sign looks toward the flight deck.
    for i,(position,sign) in enumerate(((.141,-1),(1.848,1),(2.266,-1),(3.938,1))):
        for j in range(4):
            x=(j-1.5)*.467+(.042 if sign>0 else -.042)
            p=B+position
            z=p-.209*sign
            for d in SIDES:
                u=x+d*.141
                a.box(AL,(u,.039,z),(.052,.06,.443))
                a.line(DEEP,.026,(u,.058,z-.133*sign),(u,.34,z-.071*sign),(u,.064,z+.175*sign))
                a.pin('chrome',u,.248,z-.091*sign,.027,d*.03,0)
            soft(a,GREY,(x,.317,z),(.415,.067,.438),.037,1)
            soft(a,'superBlue',(x,.389,z),(.438,.107,.432),.056,1)
            # Removable survival vest below the energy absorbing pan.
            soft(a,'superSignal',(x,.241,z),(.232,.106,.287),.031)
            for d in SIDES:
                a.box(WEB,(x+d*.065,.236,z),(.029,.12,.29))
            a.loft('superBlue',[[(x+u,y,p+sign*t+v) for u,v in arc(w,.119,.037,4)]
                     for y,t,w in ((.34,-.064,.38),(.598,-.038,.418),(.883,.006,.433),(1.041,.017,.349))])
            soft(a,'superOcean',(x,.706,p-.091*sign),(.298,.437,.068),.053)
            soft(a,'superIce',(x,.956,p-.068*sign),(.31,.049,.04),.012)
            # Open trapezoid head restraint with a real central opening.
            loop=[(x+d*dx,y,p+sign*t) for d,dx,y,t in
                  ((-1,.144,1.006,.013),(-1,.091,1.201,.035),(-1,.077,1.216,.036),
                   (1,.077,1.216,.036),(1,.091,1.201,.035),(1,.144,1.006,.013))]
            a.line('superStrap',.031,*loop)
            # Two sockets anchor the trapezoid, with separate belt rollers
            # projecting through the top of the dark offshore seat back.
            for side in SIDES:
                u=x+.139*side
                a.pin(GREY,u,.986,p+.018*sign,.036,.054,1)
                a.pin(AL,u,1.008,p+.018*sign,.038,.013,1)
                a.box(BLACK,(x+.109*side,.966,p-.079*sign),(.075,.043,.029))
                a.pin(LIGHT,x+.109*side-.032,.953,p-.097*sign,.009,.064,0)
            harness(a,x,p-.023*sign,sign,.407,.547,.955,'superAir')
            soft(a,'superDenim',(x,.655,p+.079*sign),(.312,.223,.046),.019)
            a.box(AL,(x,.749,p+.105*sign),(.267,.016,.004))
            a.box(GOLD,(x,.835,p+.069*sign),(.094,.024,.011))
    for d in SIDES:
        soft(a,'superStrap',(d*.551,.477,B+s.length-.044),(.568,.834,.092),.048)
        a.box(AL,(d*.551,.683,B+s.length-.096),(.197,.022,.029))
    o.save(a,'Cabin offshore staggered seats')
    view([0,1.138,B+.566],[0,.766,B+1.842],84,'前艙四人排','Forward offshore bay','前方の客席')
    view([0,1.127,B+3.44],[0,.771,B+2.262],83,'後艙反向席','Aft facing seats','後ろ向きの座席')
    view([-.62,1.097,B+1.073],[1,.782,B+1.65],79,'海上運輸滑門','Offshore boarding','洋上輸送用ドア')
    view([.286,1.126,B+2.915],[-.461,.728,B+3.861],73,'頭枕與四點式安全帶','Harness and headrest','ヘッドレストとハーネス')
    view([.409,1.117,.116],[.001,.863,-.523],61,'中央螢幕與通風口','Centre display and vents','中央画面と吹出口')
    return 18


def case(a,x,y,z,w,h,l,mat):
    soft(a,mat,(x,y,z),(w,h,l),.036,1)
    soft(a,WEB,(x,y+h*.27,z),(w+.007,.031,l+.007),.021,1)
    for d in SIDES:
        u=x+w*d*.311
        a.box(AL,(u,y+h*.23,z-l*.5),(.054,.074,.018))
        a.box(BLACK,(u,y+h*.25,z-l*.5-.01),(.024,.031,.009))
        a.box(WEB,(u,y+h*.5,z),(.026,.017,l-.046))
    a.line(BLACK,.013,(x-.083,y+h/2,z),(x-.083,y+h/2+.04,z),
           (x+.083,y+h/2+.04,z),(x+.083,y+h/2,z))


def tail_hold(o,s,k):
    # Super Puma rear upsweep begins after the modelled flat cabin floor.
    a=Parts()
    end=B+s.length
    last=end+(1.66 if k=='h215' else 1.95)
    for side in SIDES:
        for d in np.linspace(0,1,16)[:-1]:
            strip=[]
            for t in (d,d+1/15):
                y=t*s.height
                u=half_width(s,y)
                strip.append([(u*side,y,end),((u+.028)*side,y,end),
                              (side*(u*.61+.028),.592+t*.731,last),(u*.61*side,.592+t*.731,last)])
            a.loft(s.trim,strip)
        a.line(GREY,.028,(side*.68,.151,end+.19),(side*.484,.706,last-.011))
    for y0,y1,mat in ((0,.592,AL),(s.height,1.323,s.trim)):
        skin(a,mat,[(-.87,y0,end),(.87,y0,end),(.535,y1,last),(-.535,y1,last)],(0,-.027,0))
    a.box(DEEP,(0,.957,last),(1.14,.798,.051))
    for i in range(5):
        y=.172+.218*i
        a.rod(WEB,(-.729,y,end+.13),(.729,y,end+.13),.013)
    for j in range(-3,4):
        a.rod(WEB,(.214*j,.078,end+.126),(.176*j,1.327,end+.126),.014)
    for d in SIDES:
        case(a,.301*d,.449,end+.552,.499,.339,.458,'superSignal' if d>0 else GREY)
    o.save(a,'Cabin tail locker and net')


def utility(o,s,view):
    a=Parts()
    # Detachable centreline bench sections. Individual canvas pans are slung
    # between the centre hinge tube and the outside longitudinal support.
    for start,count in ((.401,3),(2.09,4)):
        z0=B+start
        z1=z0+count*.478
        for d in SIDES:
            a.rod(AL,(.036*d,.916,z0),(.036*d,.916,z1),.024)
            a.rod(GREY,(.036*d,.352,z0),(.036*d,.352,z1),.026)
            a.rod(AL,(.44*d,.394,z0),(.44*d,.394,z1),.021)
            # Outer canvas wraps and clamp pairs at the end of each removable rail.
            for t in (z0,z1):
                a.pin(BLACK,.44*d,.394,t-.026,.027,.052)
                a.pin(AL,.44*d,.394,t-.029,.017,.058)
                a.line(AL,.012,(.439*d,.397,t),(.29*d,.536,t),(.043*d,.543,t))
        for i in range(count+1):
            z=z0+i*.478
            a.rod(AL,(0,.342,z),(0,.899,z),.019)
            for d in SIDES:
                if i%2==0 or i==count:
                    a.line(AL,.019,(.25*d,.022,z),(.039*d,.352,z),(.44*d,.399,z),(.25*d,.023,z))
                    a.box(GREY,(.25*d,.025,z),(.133,.038,.126))
                    a.pin(BLACK,d*.25,.044,z,.024,.012,1)
                a.pin(DEEP,.045*d,.349,z-.022,.03,.044)
                a.pin(AL,.045*d,.349,z-.023,.018,.047)
                if i==count:
                    continue
                t=z+.239
                for j in SIDES:
                    a.pin('superStrap',.44*d,.394,t+.139*j-.056,.029,.112)
                    a.box('superStrap',(.405*d,.415,t+.139*j),(.083,.011,.112))
                    a.pin(AL,.403*d,.42,t+.139*j,.009,.007,1)
                # Stitched, bowed fabric, with edge binding and top loops.
                for vertical in (True,False):
                    path=[]
                    for q in np.linspace(0,1,11):
                        x=d*(.065-.021*sin(pi*q)) if vertical else d*(.054+.389*q)
                        y=.367+.543*q if vertical else .379+.027*q-.049*sin(pi*q)
                        dx,dy=(.013,0) if vertical else (0,.014)
                        path.append([(x+u*dx,y+u*dy,t+v*.218) for u,v in
                                     ((0,-1),(1,-1),(1,1),(0,1))])
                    a.loft('superSling',path)
                    for j in (0,3):
                        a.line('superStrap',.006,*(row[j] for row in path))
                for j in SIDES:
                    v=t+j*.159
                    a.box(WEB,(d*.052,.896,v),(.054,.091,.05))
                    a.box(AL,(d*.079,.875,v),(.012,.032,.053))
                    belt(a,WEB,[(d*.091,.863,v),(d*.088,.625,t+j*.129),
                                (d*.157,.417,t+j*.085),(d*.264,.391,t+j*.015)],.034,2)
                soft(a,AL,(d*.264,.397,t),(.057,.028,.077),.009,1)
    # Floor sling inspection hatch and aft freight position.
    for d in SIDES:
        for z in np.arange(B+.273,B+s.length,.487):
            rim(a,AL,(d*.624,.011,z),.036)
            a.pin(GREY,d*.624,.026,z,.015,.004,1)
        for i in range(2):
            case(a,d*.346,.219+.386*i,B+4.567,.56,.352,.55,
                 'superSignal' if d>0 and not i else 'superQuilt')
        belt(a,GOLD,[(d*.734,.012,B+4.527),(d*.614,.805,B+4.527),(d*.097,.805,B+4.527),
                     (d*.04,.012,B+4.527)],.046,2)
        for side in SIDES:
            a.box(GREY,(d*.338,.829,B+4.527+side*.028),(.132,.05,.012))
        a.pin(AL,d*.362,.841,B+4.486,.022,.082)
        a.line(AL,.009,(d*.36,.84,B+4.496),(d*.247,.886,B+4.496),
               (d*.247,.886,B+4.558),(d*.36,.84,B+4.558))
    rim(a,AL,(0,.011,B+1.974),.094)
    a.pin('superMap',0,.025,B+1.974,.058,.01,1)
    o.save(a,'Cabin sling seats and freight')
    tail_hold(o,s,'h215')
    view([.327,1.214,B+.167],[.18,.657,B+3.204],78,'背靠背勤務座','Utility benches','背中合わせの座席')
    view([-.515,1.138,B+3.891],[-.281,.609,B+1.444],79,'帆布椅與繫帶','Sling seats','帆布シート')
    view([-.552,1.209,B+2.856],[.896,.88,B+2.526],81,'雙窗貨運滑門','Twin-light slider','二連窓のスライドドア')
    view([.23,1.113,B+3.632],[-.048,.454,B+4.731],75,'繫留貨箱與尾艙','Lashed freight','積荷と後部区画')
    view([.642,.855,B+1.951],[.29,.388,B+1.47],68,'帆布椅固定架','Removable seat frame','着脱式座席の支持部')
    return 16


def rescue_seat(a,x,z,sign,operator=False):
    for d in SIDES:
        u=x+d*.14
        a.box(AL,(u,.024,z),(.051,.043,.411))
        a.rod(DEEP,(u,.043,z+.143),(u,.327,z-.055),.036)
        a.rod(AL,(u,.038,z-.146),(u,.327,z+.11),.026)
        a.pin(AL,u,.277,z,.031,d*.045,0)
    soft(a,DEEP,(x,.339,z),(.427,.075,.452),.039,1)
    soft(a,'superDenim',(x,.414,z),(.425,.109,.434),.047,1)
    p=z+.178*sign
    a.loft('superDenim',[[(x+u,y,p+sign*t+v) for u,v in arc(w,.125,.05)]
              for y,t,w in ((.333,-.027,.415),(.752,.024,.43),(1.013,.051,.378),(1.146,.069,.269))])
    soft(a,'superSignal',(x,.892,p-.024*sign),(.327,.226,.052),.042)
    harness(a,x,p-.041*sign,sign,.415,.537,.973,'superStrap')
    if operator:
        for d in SIDES:
            a.pin(AL,x+d*.17,.636,p,.04,.056*d,0)
            soft(a,BLACK,(x+.214*d,.651,z),(.055,.061,.344),.019,1)


def sar(o,s,view):
    # Port operator station and stacked stretchers, starboard hoist opening.
    a=Parts()
    x=-.499
    z=B+.296
    soft(a,DEEP,(x,.68,z),(.59,1.323,.413),.058)
    soft(a,AL,(x,.897,z+.219),(.559,.419,.052),.036)
    soft(a,BLACK,(x,.901,z+.246),(.511,.36,.023),.021)
    a.box('superMap',(x,.911,z+.261),(.464,.302,.006))
    # Original schematic sensor screen with a targeting reticle and scales.
    for i in range(9):
        a.box('superSky',(x-.2+i*.052,.909,z+.265),(.002,.279,.002))
    for i in range(6):
        a.box('superSky',(x,.787+i*.048,z+.265),(.459,.002,.002))
    for sign in SIDES:
        a.box(GREEN,(x+.061*sign,.915,z+.268),(.084,.005,.002))
        a.box(GREEN,(x,.915+.061*sign,z+.268),(.005,.084,.002))
        for j in range(4):
            a.box(GOLD,(x+.192*sign,.783+j*.014,z+.268),(.049,.006,.003))
    for t in np.linspace(0,tau,29)[:-1]:
        a.rod('ivory',(x+.089*cos(t),.915+.089*sin(t),z+.268),
              (x+.089*cos(t+tau/28),.915+.089*sin(t+tau/28),z+.268),.002,5)
    for i in range(9):
        a.pin(AL,x-.217+.054*i,.715,z+.268,.015,.015)
        a.box(GREEN if i==3 else LIGHT,(x-.217+.054*i,.743,z+.269),(.02,.006,.003))
    soft(a,GREY,(x,.598,z+.34),(.604,.079,.369),.027,1)
    keypad(a,x-.094,.639,z+.346,.211)
    a.pin(BLACK,x+.17,.639,z+.321,.047,.038,1)
    a.rod(BLACK,(x+.17,.669,z+.321),(x+.17,.778,z+.353),.018)
    a.pin(RED,x+.17,.776,z+.352,.014,.017,1)
    for j in range(7):
        a.box(GREY,(x,.128+j*.058,z+.217),(.471,.043,.031))
        a.box(BLACK,(x,.132+j*.058,z+.236),(.367,.012,.011))
    rescue_seat(a,-.426,B+1.334,1,True)
    for u in (.205,.646):
        rescue_seat(a,u,B+.435,-1)
        rescue_seat(a,u,B+1.599,1)
    for u in (-.48,.04,.561):
        rescue_seat(a,u,B+5.08,1)
    o.save(a,'Cabin SAR sensor station and crew')
    a=Parts()
    # Stretcher poles, quick release brackets, pads, pillow, tie-downs.
    for u in (-.735,-.167):
        for t in (2.216,3.824):
            a.pin(AL,u,.017,B+t,.054,.029,1)
            a.pin(GREY,u,.04,B+t,.026,1.192,1)
            for y in (.25,.635,1.021):
                a.pin(AL,u,y-.067,B+t,.039,.093,1)
                a.rod(GOLD,(u,y,B+t),(u+.059,y+.026,B+t),.012)
    for y in (.25,.635,1.021):
        t=B+3.015
        for u in (-.725,-.183):
            a.rod(AL,(u,y,t-1.087),(u,y,t+1.087),.021)
            for d in SIDES:
                a.rod(BLACK,(u,y,t+1.043*d),(u,y,t+.883*d),.026)
        soft(a,'superSignal',(-.453,y,t),(.56,.077,1.903),.083,1)
        soft(a,'superSignal',(-.453,y+.054,t),(.51,.068,1.826),.075,1)
        # Open rectangular grips, end plates and the fixed support shoes on
        # the three orange litter trays seen in the maker's SAR photograph.
        for d in SIDES:
            v=t+d*.97
            for side in SIDES:
                a.box('superMedic',(-.454+side*.135,y+.031,v),(.094,.145,.039))
                a.pin(AL,-.454+side*.135,y+.037,v+d*.018,.021,d*.008)
                a.box('superMedic',(-.454,y+.031+side*.057,v),(.187,.031,.039))
            a.box(AL,(-.454,y-.063,v-d*.106),(.593,.024,.254))
            a.box('superPearl',(-.735,y-.014,t+d*.804),(.083,.183,.111))
            a.pin(GREY,-.738,y-.009,t+d*.855,.034,d*.021)
            a.pin(BLACK,-.738,y-.009,t+d*.874,.018,d*.012)
            a.line(AL,.014,(-.735,y-.089,t+d*.804),(-.638,y-.071,v),(-.183,y-.071,v))
        soft(a,'ivory',(-.453,y+.128,t+.692),(.383,.107,.295),.072,1)
        for offset in (-.586,.006,.479):
            belt(a,WEB,[(u,y+dy,t+offset) for u,dy in
                         ((-.745,0),(-.699,.092),(-.44,.113),(-.212,.099),(-.163,0))],.055,2)
            a.box(AL,(-.397,y+.116,t+offset),(.074,.014,.061))
    # Hoist operator pendant, coiled cable, stretcher lane with anti-slip edge.
    z=B+3.409
    for j in range(11):
        a.rod(GOLD,(.145,.017,B+2.067+j*.108),(.273,.017,B+2.113+j*.108),.009)
    for d in SIDES:
        u=.52+d*.086
        a.pin(AL,u,.016,z+.33,.071,.051,1)
        a.pin(RED,u,.053,z+.33,.065,.507,1)
        a.pin(AL,u,.554,z+.33,.039,.062,1)
        a.rod(GOLD,(u-.052,.62,z+.33),(u+.052,.62,z+.33),.011)
        a.pin(WEB,u,.261,z+.33,.067,.045,1)
    case(a,.49,.248,z+.899,.538,.417,.437,'superMedic')
    for w,h in ((.051,.154),(.154,.051)):
        a.box('ivory',(.218,.206,z+.899),(.01,h,w))
    pts=[(.596+.021*cos(t),1.352-t*.0058,z+.021*sin(t)) for t in np.linspace(0,20*pi,101)]
    a.line(BLACK,.005,(.578,1.429,z),*pts,(.589,.897,z))
    soft(a,GOLD,(.586,.816,z),(.092,.194,.063),.02)
    for j in range(3):
        a.pin(RED if not j else BLACK,.586,.871-.05*j,z-.024,.017,-.019)
    o.save(a,'Cabin triple litter and winch pendant')
    tail_hold(o,s,'h225')
    view([.049,1.178,B+1.897],[.048,.694,B+4.265],85,'搜救艙','SAR cabin','捜索救難室')
    view([-.065,1.071,B+1.291],[-.504,.847,B+.539],74,'光電任務站','Sensor console','センサー操作卓')
    view([.679,1.119,B+3.138],[-.455,.646,B+2.968],89,'三層擔架','Stacked stretchers','三段担架')
    view([.013,1.067,B+2.485],[.717,.801,B+3.078],89,'吊掛口與手控器','Hoist door and pendant','ホイスト扉と操作器')
    view([-.16,.984,B+4.672],[-.461,.695,B+3.983],77,'擔架握把與支座','Litter grips and mounts','担架の取っ手と固定具')
    return 10


def ramp(o,s):
    a=Parts()
    end=B+s.length
    # Passenger version: aft baggage shelf, restraint grid and closed sloping ramp.
    for sign in SIDES:
        soft(a,'superFoam',(sign*.911,.814,end+.42),(.178,1.633,.893),.072)
        for y in (.293,1.045,1.463):
            a.line(AL,.026,(sign*.815,y,end),(sign*.815,y,end+.765))
        a.pin(AL,sign*.775,.029,end,.055,.178,1)
        for t in (end+.244,end+.654):
            a.rod(BLACK,(sign*.821,.345,t),(sign*.821,1.534,t),.037)
    a.box(AL,(0,.795,end+.362),(1.736,.065,.769))
    a.box(GREY,(0,-.019,end+.438),(1.921,.048,.915))
    a.box(s.trim,(0,1.779,end+.402),(1.94,.109,.887))
    skin(a,AL,[(-.973,.001,end+.89),(.973,.001,end+.89),(.928,1.774,end+.733),
               (-.928,1.774,end+.733)],(0,0,.06))
    for j in range(-4,5):
        a.rod(DEEP,(.181*j,.044,end+.855),(.181*j,1.731,end+.709),.026)
    for i in range(5):
        a.pin(AL,-.849+i*.371,.046,end,.038,.204,0)
        a.pin(BLACK,-.841+i*.371,.046,end,.041,.045,0)
    for j in range(2):
        for i in range(3):
            case(a,(i-1)*.508,.269+j*.825,end+.394,.46,.451,.524,
                 ('superOcean','superSignal','superStrap','superDenim')[(i+2*j)%4])
    for i in range(-4,5):
        u=.19*i
        a.box(WEB,(u,.849,end+.023),(.026,1.589,.013))
        for j in range(2):
            a.box(AL,(u,.436+j*.839,end+.014),(.047,.046,.016))
            a.pin(BLACK,u,.436+j*.839,end+.006,.013,-.007)
            a.box(WEB,(u,.402+j*.839,end+.001),(.018,.056,.006))
        # Individual anchors and return loops between net and ramp ceiling.
        a.line(WEB,.011,(u,1.613,end+.026),(u,1.67,end+.032),
               (u,1.701,end+.088),(u,1.622,end+.079),(u,1.58,end+.025))
        a.pin(AL,u-.032,1.692,end+.061,.018,.064,0)
        a.box(GREY,(u,1.73,end+.076),(.081,.066,.04))
    for i in range(8):
        a.box(WEB,(0,.089+i*.216,end+.021),(1.66,.03,.015))
    a.box(GREY,(0,1.696,end),(.64,.095,.085))
    a.box('lamp',(0,1.688,end-.049),(.419,.028,.017))
    o.save(a,'Cabin S92 rear ramp and baggage')


def transport(o,s,view):
    # Six rows of port pairs and starboard singles, plus the aft-facing
    # port-side station beside the boarding space (19 seats overall aft).
    a=Parts()
    for i in range(7):
        for j,x in enumerate((-.677,-.222,.689)):
            if not i and j:
                continue
            z=B+(.369 if not i else 1.452+(i-1)*.793)
            d=-1 if not i else 1
            p=z+d*.186
            for side in SIDES:
                u=x+side*.147
                a.box(AL,(u,.031,z),(.062,.054,.467))
                a.line(GREY,.03,(u,.061,z-.154),(u,.342,z+.038),(u,.062,z+.178))
                a.pin(BLACK,u,.224,z+.112,.033,.026*side,0)
                a.rod(AL,(u,.067,z-.109),(u,.314,z+.109),.016)
                a.pin(AL,x+.181*side,.569,p,.035,.041*side,0)
                soft(a,DEEP,(x+.208*side,.615,z),(.036,.058,.343),.016,1)
                soft(a,'superFoam',(x+.208*side,.641,z),(.039,.022,.332),.013,1)
            soft(a,DEEP,(x,.342,z),(.413,.071,.473),.041,1)
            soft(a,'superDenim',(x,.411,z),(.398,.115,.469),.048,1)
            soft(a,'superBlue',(x,.454,z-.028*d),(.336,.054,.351),.041,1)
            a.loft('superDenim',[[(x+u,y,p+off*d+v) for u,v in arc(w,t,.034,4)]
                       for y,w,t,off in ((.377,.391,.146,-.05),(.626,.394,.139,-.014),
                           (.925,.428,.135,.028),(1.078,.334,.132,.072),(1.219,.263,.131,.078))])
            soft(a,'superBlue',(x,.803,p-.063*d),(.314,.47,.074),.042)
            soft(a,'superDenim',(x,1.119,p-.013*d),(.311,.196,.104),.055)
            soft(a,AL,(x,1.043,p-.064*d),(.273,.046,.035),.016)
            harness(a,x,p-.013*d,d,.402,.538,1.035,'superStrap')
            # Aft inspection shell and yellow release tabs on the upper back.
            soft(a,GREY,(x,.803,p+.089*d),(.34,.463,.044),.037)
            soft(a,'superDenim',(x,.718,p+.119*d),(.313,.215,.037),.021)
            a.box(GOLD,(x,.948,p+.114*d),(.086,.024,.006))
            for side in SIDES:
                a.pin(AL,x+.131*side,.853,p+.112*d,.011,.006*d)
            soft(a,GOLD,(x,.268,z),(.221,.088,.216),.024)
            a.box(WEB,(x,.268,z),(.034,.092,.228))
    # Equipment rack opposite boarding space and unobstructed walkway.
    soft(a,AL,(.052,.318,B+.207),(.315,.629,.261),.032)
    for j in range(3):
        soft(a,GREY,(.052,.118+.201*j,B+.346),(.251,.171,.026),.014)
        a.box('chrome',(.052,.146+.201*j,B+.366),(.117,.017,.019))
    a.pin(RED,.315,.041,B+.175,.077,.448,1)
    a.pin(AL,.315,.485,B+.175,.031,.071,1)
    a.rod(BLACK,(.249,.567,B+.175),(.382,.567,B+.175),.014)
    a.line(WEB,.012,(.304,.545,B+.17),(.419,.501,B+.173),(.411,.234,B+.233))
    for d in SIDES:
        a.box(AL,(.242+.196*d,.01,B+3.312),(.019,.008,5.238))
        for j in range(12):
            a.box('lamp',(.242+.196*d,.015,B+.998+j*.392),(.014,.003,.075))
    o.save(a,'Cabin S92 offset aisle and transport seats')
    ramp(o,s)
    view([.201,1.478,B+.468],[.12,.822,B+3.351],78,'十九席運輸艙','Offshore transport','洋上輸送客室')
    view([.219,1.394,B+5.762],[.158,.863,B+1.569],78,'偏置走道','Offset aisle','偏心した通路')
    view([-.46,1.194,B+.929],[.929,.869,B+.491],79,'右舷登機口','Starboard entrance','右舷の乗降口')
    view([.209,1.435,B+5.156],[0,.775,B+6.119],79,'尾坡道與行李網','Rear ramp and cargo net','後部ランプと貨物ネット')
    view([.281,1.239,.195],[.002,1.049,-.538],46,'備用儀表與警示燈','Standby instruments','予備計器と警告灯')
    return 21

def build(o,k):
    s=TYPES[k]
    shell(o,s,k)
    instruments(o,s,k)
    pedestal(o,s,k)
    overhead(o,s,k)
    controls(o,s,k)
    fixtures(o,s,k)
    labels=[]
    def view(eye,target,fov,zh,en,ja):
        o.view(eye,target,fov)
        labels.append([zh,en,ja])
    c=s.pilot
    view([0,1.234,.736],[0,.779,-.506],82,'雙人駕駛艙','Flight deck','操縦室全景')
    view([c,1.16,.292],[c*.81,.872,-.699],72,'右座主駕駛','Pilot · right seat','右操縦席')
    view([-c,1.144,.269],[-c*.64,.793,-.548],73,'左座副駕駛','Copilot · left seat','左操縦席')
    view([.092,1.054,.358],[.045,.434,-.139],74,'操縱桿與中央台','Cyclic and pedestal','操縦桿と中央コンソール')
    view([0,.854,.371],[0,s.roof-.07,-.104],78,'頂板與電源','Overhead and power','天井パネルと電源')
    liner(o,s,k)
    crown(o,s,k)
    if k=='h160':
        seats=lounge(o,s,view)
    elif k=='h175':
        seats=offshore(o,s,view)
    elif k=='h215':
        seats=utility(o,s,view)
    elif k=='h225':
        seats=sar(o,s,view)
    else:
        seats=transport(o,s,view)
    return dict(suite=s.suite,deck=s.deck,engines=2,width=s.width,height=s.height,
                seats=seats,labels=labels)
