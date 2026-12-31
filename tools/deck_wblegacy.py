"""767, DC-10 and MD-11 flight decks. Metres, +X right, +Y up, -Z forward.
Reference photos and modelling boundaries in models/blender/deck-wblegacy.md.
"""
from math import sin, cos, pi, tau
import numpy as np
from executive_interiors import Parts, PALETTE, arc
from deck_boeing import tilt, ring, key, rotary, dial, screen, gear

PALETTE.update(wbcoffee=(.148,.091,.061), wbclay=(.316,.209,.144),
               wbtrim=(.604,.522,.427), wbblue=(.125,.164,.219),
               wbslate=(.192,.224,.259), wbpile=(.664,.659,.617))
SIDES = (-1, 1)
DECKS = {
    'b762': ('767-200', 'EFIS / EICAS'),
    'b763': ('767-300', 'EFIS / EICAS'),
    'b764': ('767-400ER', 'LCD / EICAS'),
    'dc1010': ('DC-10-10', 'CF6-6D · ADI / HSI · Flight Engineer'),
    'dc1040': ('DC-10-40', 'JT9D-20 · ADI / HSI · Flight Engineer'),
    'dc10': ('DC-10-30', 'ADI / HSI · Flight Engineer'),
    'md11': ('MD-11', 'Electronic Instrument System'),
}


def chair(a, x, boeing, dc, cap):
    # Floor tracks, height jack, bolstered pan and exposed shoulder harness.
    for s in SIDES:
        u = x+s*.146
        a.pad('alloy', (u,.021,.497), (.045,.043,.946), .01, 1)
        a.box('rubber', (u,.05,.387), (.072,.03,.425))
        for j in range(6):
            a.pin('ink', u,.04,.653+.05*j,.006,.005,1)
    a.pad(cap,(x,.101,.365),(.389,.089,.408),.034,1)
    a.pin('alloy',x,.14,.389,.112,.191,1)
    a.pad('rubber',(x,.311,.36),(.473,.081,.51),.049,1)
    a.pad('wbpile',(x,.394,.35),(.452,.128,.505),.06,1,.028)
    profile = [(.38,.56,.382),(.533,.587,.474),(.72,.634,.45),
               (.975,.693,.452),(1.082,.716,.39)]
    if not boeing:
        profile = [(.386,.56,.423),(.63,.602,.469),(.891,.66,.46),(1.061,.681,.432)]
    for mat,d,shift,trim in ((cap,.131,0,0),('wbpile',.088,-.069,.038)):
        a.loft(mat,[[(x+u,y,z+v+shift) for u,v in arc(w-trim,d,.041)]
                    for y,z,w in profile])
    for s in SIDES:
        u=x+s*.124
        a.line('charcoal',.015,(u,.896,.742),(u,1.091,.739),(u,1.096,.589),
               (u,.976,.552),(u+s*.066,.515,.44))
        a.pad('alloy',(u+s*.066,.515,.435),(.043,.064,.023),.006)
        u=x+.246*s
        a.pin('alloy',x+s*.187,.607,.551,.041,s*.075,0)
        a.pad(cap,(u,.653,.4),(.067,.092,.346),.024,1)
        a.pad('rubber' if boeing else 'suede',(u,.7,.4),(.068,.03,.347),.014,1)
    a.pad(cap,(x,.768,.753),(.415,.565,.056),.04)
    a.box('alloy',(x,1.087,.77),(.072,.255,.036))
    a.pad('rubber' if boeing else 'suede',(x,1.192,.698),
          (.363 if boeing else .303,.16,.182),.071,0,.03)
    if dc:
        a.pad('alloy',(x,1.191,.788),(.266,.132,.029),.023)
        a.line('rubber',.011,(x-.082,1.192,.792),(x-.082,1.192,.829),
               (x+.082,1.192,.829),(x+.082,1.192,.792))


def shell(o, boeing, dc, c, cap):
    a=Parts()
    lining='wbtrim' if boeing else 'fog'
    # Each windscreen has its own rake and sill height. The middle pane
    # extends aft to the sliding-window post, not a rectangular wall cutout.
    if boeing:
        sill=[(0,1.169,-1.49),(1.047,1.094,-.969),(1.323,.963,-.058),(1.395,1.027,.726)]
        top=[(0,1.731,-1.018),(.918,1.7,-.636),(1.153,1.624,.062),(1.211,1.554,.741)]
    else:
        sill=[(0,1.184,-1.46),(1.123,1.122,-.931),(1.398,.992,.012),(1.464,1.088,.704)]
        top=[(0,1.691,-1.087),(.997,1.715,-.697),(1.262,1.626,.178),(1.288,1.561,.734)]
    for s in SIDES:
        low=[np.array((s*x,y,z)) for x,y,z in sill]
        high=[np.array((s*x,y,z)) for x,y,z in top]
        for i,(p,q) in enumerate(zip(low,high)):
            if i or s>0:
                r=(.043,.063,.039,.057)[i]
                a.rod('rubber',p,q,r,14)
                a.rod(lining,p+(-s*.017 if i else 0,0,.022),q+(-s*.017 if i else 0,0,.022),r,14)
            if i==3:
                break
            for u,v in ((p,low[i+1]),(q,high[i+1])):
                a.rod('charcoal',u,v,.034,14)
                a.rod(lining,u+(-s*.014,0,.019),v+(-s*.014,0,.019),.028,14)
            a.loft(cap if not i else lining,
                   [[(x,y,z),(x,0,z),(x+s*.03,0,z-.032),(x+s*.03,y,z-.032)]
                    for x,y,z in low[i:i+2]])
            a.loft(lining,[[(x,y,z),(x,2.16,z),(x+s*.03,2.16,z-.032),(x+s*.03,y,z-.032)]
                           for x,y,z in high[i:i+2]])
        for rim,h,mat in ((low,0,'charcoal'),(high,2.12,lining)):
            x,_,z=rim[-1]
            points=[(u,t) for u,_,t in rim]+[(x,1.82),(0,1.82)]
            for v,w in zip(points,points[1:]):
                a.loft(mat,[[(0,y,.2),(v[0],y,v[1]),(w[0],y,w[1])] for y in (h,h-.04)])
        x,y,z=low[-1]
        u,v,t=high[-1]
        # Inclined return behind the last side post. Split at both sill
        # and crown to keep every strip planar across the width of the cabin.
        aft=1.82
        a.loft(lining,[[(u0,y0,v0),(u0,y0,aft),
                          (u0+s*.04,y0,aft),(u0+s*.04,y0,v0)]
                         for u0,y0,v0 in ((x,0,z),(x,y,z),(u,v,t),(u,2.13,t))])
        a.loft(lining,[[(x-s*width*(1-cos(b)),y+(2.104-y)*sin(b),z)
                        for b in np.linspace(0,pi/2,11)]+[(x,2.104,z)]
                       for (x,y,z),width in zip(
                           [high[1],.65*high[1]+.35*high[2],*high[2:],(u,v,1.82)],
                           (.012,.305,.355,.355,.355))])
        p=high[1]
        a.line('charcoal',.013,p,p+(-s*.091,-.088,.035),p+(-s*.24,-.074,-.028),
               p+(-s*.243,.003,-.084))
        a.rod('rubber',low[0]+(s*.065,.012,0),low[1]+(-s*.194,.046,-.1),.009)
        a.rod('charcoal',low[1]+(-s*.346,.072,-.174),low[1]+(-s*.043,.068,-.023),.013)
        # Side consoles, recessed oxygen masks, interphone, pilot steering wheel.
        x=s*(1.14 if boeing else 1.194)
        a.pad(lining,(x,.26,.159),(.334,.519,1.084),.04,1)
        a.pad(cap,(x,.527,.159),(.323,.027,1.075),.018,1)
        a.pad('charcoal',(x,.547,-.188),(.168,.02,.194),.02,1)
        a.line('red',.012,(x-.05,.55,-.19),(x-.05,.593,-.19),
               (x+.05,.593,-.19),(x+.05,.55,-.19))
        a.pad('bezel',(x,.55,.284),(.132,.026,.321),.023,1)
        a.pad('rubber',(x,.59,.284),(.04,.035,.263),.016,1)
        for h in SIDES:
            a.pin('rubber',x,.56,.284+.105*h,.04,.043,1)
        if boeing or s<0:
            hub=(x-s*.108,.772,-.173)
            a.rod('charcoal',(x+s*.085,.772,-.173),hub,.038)
            grip=Parts()
            grip.line('rubber',.016,hub,*[(hub[0],hub[1]+.107*sin(t),hub[2]+.104*cos(t))
                                        for t in np.linspace(-1.18,1.18,20)],hub)
            o.joint(grip,('Captain tiller' if s<0 else 'First officer tiller'),'steer',hub,(-s,0,0),1.25)
        chair(a,s*c,boeing,dc,cap)
    a.pad(lining,(0,1.05,1.822),(2.92,2.154,.08),.125)
    a.pad(cap,(0,.959,1.756),(.716,1.922,.061),.041)
    a.pad(lining,(0,.95,1.72),(.65,1.853,.024),.025)
    a.pad('alloy',(.203,1.01,1.691),(.149,.028,.045),.012)
    if boeing:
        a.pad(lining,(0,1.551,-1.089),(.172,.128,.161),.02)
        dial(a,0,1.548,-1.01,.052,1.25)
    o.save(a,'Flight shell')


def wheel(o,a,x,boeing,dc,cap):
    y,z=(.727,-.221) if boeing else (.754,-.233)
    if o.id in ('b762','b763'):
        y=.701
    a.pin('rubber',x,0,-.309,.098,.083,1)
    for i in range(4):
        a.pin(cap,x,.079+.019*i,-.309,.089-.007*i,.016,1)
    a.rod(cap,(x,.111,-.309),(x,y-.049,-.401),.048)
    ring(a,'charcoal',x,y,-.479,.064,.029,.141)
    ring(a,'alloy',x,y,-.354,.047,.028,.021)
    b=Parts()
    b.pin('alloy',x,y,-.47,.023,.25)
    b.pin('rubber',x,y,z-.043,.058,.087)
    if dc:
        b.pin('brass',x,y,z+.042,.053,.008)
        b.pin('bezel',x,y,z+.049,.048,.014)
        b.pin('chrome',x,y,z+.062,.007,.005)
    else:
        b.pad('rubber',(x,y,z+.026),(.119,.129,.046),.024)
        b.pad('charcoal',(x,y-.006,z+.054),(.093,.206,.018),.012)
        b.pad('alloy',(x,y+.086,z+.069),(.082,.023,.015),.006)
        if o.id in ('b762','md11') or x<0:
            b.box('ivory',(x,y-.016,z+.064),(.089,.176,.004))
            for j in range(15):
                b.box('alloy',(x-.006,y+.057-.01*j,z+.067),
                      (.045 if j%4==0 else .066,.002,.0014))
    # A squared U on the 767. Douglas wheels sweep down from the hub,
    # curve up into the grips, then return inwards.
    path=([(.015,-.05),(.107,-.055),(.15,-.052),(.168,-.036),(.174,-.009),
           (.173,.055),(.157,.116)] if boeing else
          [(.009,-.021),(.022,-.085),(.058,-.108),(.104,-.11),(.143,-.096),
           (.169,-.064),(.178,-.017),(.171,.036),(.148,.081),(.124,.102)])
    for s in SIDES:
        rows=[]
        for i,(u,v) in enumerate(path):
            dx,dy=np.subtract(path[min(len(path)-1,i+1)],path[max(i-1,0)])
            r=(.023 if i>=len(path)-2 else .018)
            h=r/np.hypot(dx,dy)
            rows.append([(x+s*(u-dy*h*cos(t)),y+v+dx*h*cos(t),z-.21*v+1.24*r*sin(t))
                         for t in np.arange(16)*tau/16])
        # On the Douglas grip the last point doubles back past the hub.
        # The sweep direction is the first tangent, not the end-to-end chord.
        faces=b.groups['rubber'][1]
        first=len(faces)
        b.loft('rubber',rows)
        if np.dot(np.subtract(path[1],path[0]),np.subtract(path[-1],path[0]))<0:
            faces[first:]=[(i,k,j) for i,j,k in faces[first:]]
        u=x+s*path[-1][0]
        b.pad('bezel',(u,y+v,z-.018),(.053,.056,.057),.016)
        if x*s>0:
            b.pin('red' if boeing else 'amber',u,y+v-.028,z+.001,.009,-s*.032,0)
            for n in SIDES:
                key(b,u+n*.011,y+v,z+.011,.018,'grey')
        else:
            b.pin('alloy',u,y+v,z+.009,.015,.005)
        if getattr(o,'derivative','')=='b763bcf':continue
        u=x+s*.107
        fixed=a
        if boeing:a=Parts()
        a.rod('alloy',(u,.048 if boeing else .013,-.706),(u,.19,-.594),.027)
        a.pin('bezel',u-.068,.192,-.593,.021,.136,0)
        a.loft('rubber',[[(u+dx,h,d+dv) for dx,dv in arc(w,.038,.008)]
                         for h,d,w in ((.096,-.531,.102),(.193,-.574,.12),
                                       (.288,-.623,.121 if boeing else .143))])
        for j in range(7):
            a.box('alloy',(u,.123+.023*j,-.524-.011*j),(.104,.008,.012))
        if boeing:
            o.pedal(a,x,s,(u,.048,-.706),.189)
            a=fixed
    o.joint(b,'Captain wheel' if x<0 else 'First officer wheel','ailerons',
            (x,y,z),(0,0,1),-1.15 if boeing else -1.24,(0,0,.047))


def quadrant(o,a,boeing,dc,panel,cap):
    y,z=.442,-.135
    motors=(-.039,.039) if boeing else (-.064,0,.064)
    out=.126 if boeing else .179
    slots=(-out,*motors,out)
    a.pin('chrome',-.219,y,z,.006,.438,0)
    for lo,hi in zip((-.217,*[u+.014 for u in slots]),(*[u-.014 for u in slots],.217)):
        a.loft(panel,[[(x,.359,z-.213),(x,.359,z+.213)]+
                      [(x,y+.103*cos(t),z+.213*sin(t)) for t in np.linspace(1.55,-1.55,27)]
                      for x in (lo,hi)])
    b=Parts()
    for n,x in enumerate(motors):
        ring(b,'alloy',x-.009,y,z,.024,.008,.018,0)
        if boeing:
            b.loft('alloy',[[(x+u,y+h,z+d+v) for u,v in arc(.018,t,.004,3)]
                            for h,d,t in ((.016,.002,.03),(.105,.029,.046),(.201,.052,.041))])
            b.pin('bone',x-.037,y+.2,z+.052,.029,.074,0)
            b.pin('charcoal',x+np.sign(x)*.035,y+.2,z+.052,.022,np.sign(x)*.012,0)
        else:
            b.rod('charcoal',(x,y+.015,z+.002),(x,y+.208,z+.027),.01)
            b.loft('rubber' if dc else 'bone',
                   [[(x+u,y+.202+r*cos(t),z+.028+r*sin(t)) for t in np.arange(20)*tau/20]
                    for u,r in ((-.031,.024),(-.023,.029),(0,.023),(.023,.029),(.031,.024))])
            b.pin('chrome',x-.032,y+.202,z+.028,.012,.064,0)
        # Start/fuel controls below the thrust grips.
        if dc:
            a.pad('red',(x,.431,.096),(.034,.062,.047),.009)
        else:
            a.pin('rubber',x,.43,.074,.018,.03)
            a.pin('chrome',x,.43,.102,.008,.023)
            a.pin('bezel',x,.43,.123,.014,.018)
            if not boeing:
                a.pin('red',x,.479,.056,.011,.025)
    o.joint(b,'Throttle','power',(0,y,z),(1,0,0),-.699)
    for s in SIDES:
        x=s*out
        for t in np.linspace(-.91,.92,6 if s>0 else 5):
            a.box('ivory',(x+s*.025,y+.103*cos(t),z+.213*sin(t)),(.016,.004,.005))
        b=Parts()
        ring(b,'alloy',x-.009,y,z,.023,.008,.018,0)
        b.rod('chrome',(x,y+.014,z-.006),(x,y+.191,z-.082),.008)
        if s<0 and boeing:
            b.rod('bone',(x,y+.166,z-.071),(x,y+.241,z-.105),.014)
        else:
            b.pad('bone' if s>0 else 'charcoal',(x,y+.198,z-.085),
                  (.059,.033,.038) if s>0 else (.069,.023,.053),.01)
        o.joint(b,'Flap' if s>0 else 'Speed brake','flaps' if s>0 else 'spoilers',
                (x,y,z),(1,0,0),.92 if s>0 else .79)
        a.pad(panel,(s*.254,.414,z),(.072,.118,.422),.012,1)
        if boeing:
            for j in range(3):
                a.pin('bone',s*.254,.469,-.285+.072*j,.016,.031,1)
            a.box('ink',(s*.254,.474,-.035),(.042,.008,.121))
            for j in range(7):
                a.box('green',(s*.254,.479,-.081+.014*j),(.016,.002,.003))
        else:
            a.pin('rubber',s*.241,.445,z,.11,s*.024,0)
            for t in np.linspace(-1.18,1.18,12):
                a.box('alloy',(s*.253,.445+.11*cos(t),z+.11*sin(t)),(.02,.003,.004))


def pedestal(o,boeing,dc,c,panel,cap):
    a=Parts()
    a.pad(cap,(0,.184,.048),(.583,.368,1.553),.05,1)
    if o.id=='b764':
        # The lower DU extends below the two CDU keypads. Leave a well
        # between the console cheeks so its lower bezel remains exposed.
        a.pad(panel,(0,.203,-.556),(.583,.398,.412),.036,1)
        for s in SIDES:
            a.pad(panel,(s*.204,.439,-.556),(.173,.082,.412),.018,1)
    else:
        a.pad(panel,(0,.242,-.556),(.583,.476,.412),.036,1)
    for s in SIDES:
        wheel(o,a,s*c,boeing,dc,cap)
    quadrant(o,a,boeing,dc,panel,cap)
    # Forward radio boxes on DC-10, two FMC heads on 767 and MD-11.
    if dc:
        for s in SIDES:
            x=s*.195
            a.pad('charcoal',(x,.498,-.536),(.174,.04,.315),.014,1)
            for j in range(4):
                for h in SIDES:
                    a.pin('grey',x+h*.051,.515,-.63+.067*j,.013,.03,1)
                a.box('ink',(x,.52,-.63+.067*j),(.054,.012,.027))
        a.pad('alloy',(0,.488,-.532),(.193,.021,.304),.01,1)
        a.pad('chrome',(0,.503,-.643),(.103,.013,.034),.006,1)
    else:
        for s in SIDES:
            x=s*.201
            a.pad(cap,(x,.557,-.642),(.17,.179,.167),.013)
            screen(o,a,'keys',x,.581,-.535,.102,.086)
            for h in SIDES:
                for j in range(6):
                    key(a,x+h*.072,.616-.014*j,-.559,.011)
            b=Parts()
            b.pad(panel,(x,0,-.021),(.17,.195,.042),.013)
            for j in range(8):
                for i in range(8):
                    u,v=x+(i-3.5)*.019,.081-.023*j
                    if i<3 and j>=4:
                        b.pin('rubber',u,v,0,.007,.011)
                    else:
                        key(b,u,v,0,.016)
            tilt(b,-1.106,.485,-.462)
            o.save(b,'CDU keyboard '+('L' if s<0 else 'R'))
        a.pad(panel,(0,.532,-.635),(.228,.24,.182),.014)
        if o.id=='b764':
            screen(o,a,'eng',0,.532,-.52,.195,.191)
        elif boeing:
            a.pad('ink',(0,.521,-.541),(.173,.115,.015),.01)
            for j in range(4):
                rotary(a,.042*(j-1.5),.612,-.543,.01,'bone')
        else:
            for s in SIDES:
                dial(a,s*.055,.587,-.543,.047,1.54,s>0)
            a.pad('ivory',(0,.502,-.474),(.21,.012,.176),.006,1)
    # Aft avionics rack, audio switches and third CDU where fitted.
    a.pad(panel,(0,.421,.484),(.582,.124,.681),.025,1)
    for i in (-1,0,1):
        x=i*.187
        for j in range(6):
            z=.215+j*.105
            if i==0 and j in (1,2,3) and o.id in ('b764','md11'):
                if j==1:
                    a.pad(cap,(0,.493,z+.105),(.179,.021,.311),.01,1)
                    a.box('ink',(0,.505,z+.014),(.123,.006,.107))
                    for n in range(6):
                        a.box('green',(-.01,.509,z-.026+.015*n),(.073,.002,.004))
                    for n in range(8):
                        for h in range(8):
                            a.box('rubber',((h-3.5)*.019,.51,z+.091+.021*n),(.016,.012,.017))
                continue
            a.pad(cap,(x,.49,z),(.18,.017,.101),.009,1)
            if j==2 or (not boeing and j==0):
                for h in range(7):
                    u=x+(h-3)*.022
                    a.box('rubber',(u,.507,z-.025),(.016,.018,.024))
                    a.pin('grey',u,.497,z+.014,.007,.025,1)
            else:
                for s in SIDES:
                    u=x+s*.044
                    a.box('ink',(u,.501,z-.021),(.066,.006,.026))
                    for n in range(5):
                        a.box('amber' if boeing else 'ivory',(u+.011*(n-2),.505,z-.021),(.006,.002,.012))
                    a.pin('alloy',u,.497,z+.023,.016,.014,1)
                    a.pin('bone',u,.508,z+.023,.013,.022,1)
    o.save(a,'Pedestal')


def gauge(a,x,y,z,r,angle,compass=False,needle=None):
    """Recessed round instrument with sector ticks, pointer and counterweight."""
    a.rod('rubber',(x,y,z-.004),(x,y,z+.008),r,28)
    a.rod('ink',(x,y,z+.007),(x,y,z+.011),r*.916,28)
    for n in range(30):
        t=n*tau/30
        q=.649 if n%5==0 else .79
        a.loft('amber' if n in (4,5) and not compass else 'ivory',
               [[(x+r*(u*cos(t)-v*sin(t)),y+r*(u*sin(t)+v*cos(t)),z+h)
                 for u,v in ((q,-.019),(.881,-.019),(.881,.019),(q,.019))]
                for h in (.01,.012)])
    if compass:
        for t,m in ((angle,'ivory'),(angle+1.85,'amber')):
            a.rod(m,(x-.64*r*cos(t),y-.64*r*sin(t),z+.014),
                  (x+.65*r*cos(t),y+.65*r*sin(t),z+.014),.0016,6)
        a.box('lamp',(x,y,z+.016),(.013,.054,.002))
        a.box('lamp',(x,y,z+.016),(.047,.006,.002))
    else:
        a.box('alloy',(x,y-r*.37,z+.012),(.61*r,.15*r,.002))
        (needle if needle is not None else a).loft('lamp',[[(x+r*(u*cos(angle)-v*sin(angle)),y+r*(u*sin(angle)+v*cos(angle)),z+h)
                         for u,v in ((-.18,-.062),(.82,0),(-.18,.062))] for h in ((.018,.020) if needle is not None else (.013,.015))])
        a.pin('grey',x,y,z+.012,r*.113,.005)


def classics(o,a,z):
    for s in SIDES:
        x=s*.599
        for y,kind in ((.917,'pfd'),(.733,'nav')):
            a.pad('rubber',(x,y,z+.012),(.185,.181,.046),.021)
            screen(o,a,kind,x,y,z+.055,.15,.143)
        # Both panels have speed left of the ADI and altitude to the right.
        for dx,y,r,t in ((-.174,.908,.061,2.61),(-.174,.776,.057,1.62),
                         (.173,.916,.058,.78),(.173,.788,.052,2.3),(.173,.687,.04,.2)):
            gauge(a,x+dx,y,z,r,t,y==.776)
        a.box('bezel',(x+.104,.907,z+.006),(.019,.079,.013))
        for n in range(7):
            a.box('cyan',(x+.104,.879+.009*n,z+.014),(.012,.004,.002))
        for j in range(5):
            key(a,s*.872,.681+.048*j,z,.031)
        rotary(a,x-.17,.67,z,.014,'bone')
    for y in (.918,.731):
        a.pad('rubber',(0,y,z+.011),(.205,.183,.048),.022)
        screen(o,a,'eng',0,y,z+.056,.166,.149)
    for j in range(3):
        dial(a,-.303,.945-.119*j,z,.055,1.23+j,j==0)
    for i in range(3):
        for j in range(7):
            key(a,-.217+i*.036,.744+j*.035,z,.031,'charcoal','alloy')
    for j in range(3):
        for i in range(4):
            key(a,.128+i*.029,.898+j*.032,z,.026)
    gauge(a,.17,.821,z,.041,2.55)
    rotary(a,.166,.728,z,.014,'bone')
    # The 767 gear lever is fitted as an animated part.
    for j in range(9):
        a.box('alloy',(.338,.704+.032*j,z+.009),(.035,.014,.02))


def large_displays(o,a,z,boeing):
    if boeing:
        for s in SIDES:
            for x,kind in ((.596,'pfd'),(.352,'nav')):
                a.pad('wbcoffee',(s*x,.857,z+.009),(.241,.257,.028),.014)
                screen(o,a,kind,s*x,.857,z+.044,.205,.215)
                rotary(a,s*x,.677,z,.015,'bone')
            gauge(a,s*.804,.893,z,.059,2.16)
            for n in range(3):
                key(a,s*.806,.695+n*.049,z,.034)
        screen(o,a,'eng',0,.857,z+.032,.205,.215)
        for j in range(3):
            dial(a,-.174,.961-j*.104,z,.047,.78+j,j==0)
        gear(a,.173,.849,z)
        rotary(a,.173,.707,z,.012,'bone')
    else:
        # Six DUs across, engine and system pages separated by gear handle.
        for s in SIDES:
            for x,kind in ((.715,'pfd'),(.462,'nav'),(.209,'eng')):
                a.pad('ash',(s*x,.85,z+.005),(.25,.27,.031),.008)
                screen(o,a,kind,s*x,.85,z+.039,.215,.218)
                for dx in (-.105,.105):
                    a.pin('alloy',s*x+dx,.726,z+.019,.003,.004)
            a.pad('wbslate',(s*.474,.662,z+.007),(.737,.091,.022),.012)
            for j in range(3):
                key(a,s*.89,.754+.067*j,z,.04)
        if o.id!='b764':gear(a,0,.85,z)
        for s in SIDES:
            key(a,.049*s,.9,z,.026)


def dc_legend(a,x,y,z,legend,step=.0022):
    """Raised lettering below the needles, also used on the FE switch cards."""
    strokes = {
        'E': ('111','100','111','100','111'), 'P': ('111','101','111','100','100'),
        'R': ('111','101','111','110','101'), 'N': ('1001','1101','1111','1011','1001'),
        '1': ('010','110','010','010','111'), '2': ('110','001','010','100','111'),
        '3': ('110','001','010','001','110'), 'G': ('111','100','101','101','111'),
        'T': ('111','010','010','010','010'), 'F': ('111','100','111','100','100'),
        'A': ('010','101','111','101','101'), 'C': ('111','100','100','100','111'),
        'U': ('101','101','101','101','111'), 'L': ('100','100','100','100','111'),
        'Y': ('101','101','010','010','010'), 'H': ('101','101','111','101','101'),
        'D': ('110','101','101','101','110'), 'S': ('111','100','111','001','111'),
        'O': ('111','101','101','101','111'), 'I': ('111','010','010','010','111')
    }
    origin = x-step*(sum(len(strokes[c][0])+1 for c in legend)-2)*.5
    for c in legend:
        for row,bits in enumerate(strokes[c]):
            for col,v in enumerate(bits):
                if v=='1':
                    a.box('ivory',(origin+col*step,y+(2-row)*step,z),(step*.98,step*.98,.001))
        origin+=step*(len(strokes[c][0])+1)


def dc_panel(o,a,z):
    # 3 x 4 engine gauges, separate standby column and flap/gear cluster.
    for j in range(4):
        for i in (-1,0,1):
            # Independent spindle for each gauge. These are illustrative
            # deflections, not calibrated engine or fuel-flow readings.
            x,y=i*.081,.943-.081*j
            needle=Parts()
            pw=o.id=='dc1040'
            gauge(a,x,y,z,.038,3.68-.12*j,needle=needle)
            if o.id in ('dc1010','dc1040'):
                # A separate rotating pointer above each calibrated arc.
                # Pressure-ratio references on PW, fan-speed bugs on GE.
                dc_legend(a,x,y+.013,z+.0127,('EPR' if pw else 'N1','EGT','N2','FF')[j])
                if not j:
                    for u in range(3 if pw else 1):
                        t=(.83-.23*u if pw else .485)
                        a.pin('amber',x+.034*cos(t),y+.034*sin(t),z+.012,.0029,.003)
                    a.pad('bezel',(x,y+.051,z+.005),(.066,.019,.012),.004)
                    dc_legend(a,x,y+.051,z+.012,'E'+str(i+2),.0024)
                # Different reference arcs for the pressure ratio and fan rpm
                # instruments. Keep all paint behind the live needle plane.
                t0=((.39 if pw else .71),.57,.66,.32)[j]
                for t,col in [(t0+.04,'red'),(t0+.17,'amber')]:
                    a.loft(col,[[(x+r*cos(u),y+r*sin(u),z+h)
                        for u,r in ((t,.034),(t+.105,.034),(t+.105,.037),(t,.037))]
                        for h in (.012,.013)])
                for sign in SIDES:
                    a.pin('alloy',x+sign*.033,y-.033,z+.004,.0027,.003)
            o.joint(needle,f'Engine {i+2} needle {j+1}','power',
                    (x,y,z+.019),(0,0,1),(-4.12,-3.77,-3.46,-4.17)[j])
    for j in range(3):
        dial(a,-.226,.936-.117*j,z,.052,2.52-j*.5,j==0)
    for j in range(5):
        key(a,-.154,.728+.053*j,z,.032)
        key(a,.16,.744+.048*j,z,.03)
    if o.id=='dc1040':
        # Knurled red handle and center-leg annunciator. Don't bury a second
        # black roller inside the handle or run the spindle into a lamp.
        a.pad('bezel',(.261,.83,z),(.039,.151,.012),.016)
        a.rod('alloy',(.261,.802,z),(.261,.786,z+.058),.008)
        a.pin('red',.231,.786,z+.059,.016,.06,0)
        for dx in (-.02,0,.02):
            a.pin('red',.258+dx,.786,z+.059,.018,.006,0)
        for dx,dy in ((0,.973),(-.017,.947),(.017,.947),(0,.921)):
            key(a,.261+dx,dy,z,.021,'rubber','green')
    else:
        gear(a,.261,.841,z)
    if o.id in ('dc1010','dc1040'):
        a.pad('bezel',(.261,.692,z+.006),(.114,.063,.014),.007)
        for j in range(2 if o.id=='dc1010' else 3):
            u=.228+j*(.066 if o.id=='dc1010' else .033)
            a.pin('alloy',u,.699,z+.013,.011,.009)
            a.pin('charcoal',u,.699,z+.022,.007,.005)
        dc_legend(a,.261,.674,z+.014,'GEAR',.0017)
        for s in SIDES:
            for j in range(4):
                a.pin('chrome',s*.128,.695+.081*j,z,.003,.004)
    gauge(a,.174,.675,z,.039,1.76)
    for s in SIDES:
        x=s*.637
        # Live attitude area seated behind a physical circular aperture.
        screen(o,a,'pfd',x,.916,z+.025,.129,.129)
        ring(a,'rubber',x,.916,z+.028,.092,.061,.005)
        ring(a,'alloy',x,.916,z+.031,.067,.061,.005)
        for i in range(11):
            t=(i-5)*pi/15
            a.pin('ivory',x+.073*sin(t),.916+.073*cos(t),z+.032,.002,.003)
        gauge(a,x,.742,z,.079,1.04,True)
        for dx,y,r,t in ((-.151,.918,.055,2.52),(.184,.918,.054,1.21),
                         (-.151,.776,.055,2.71),(.184,.776,.053,2.04)):
            gauge(a,x+dx,y,z,r,t,y<.8 and dx<0)
        a.box('rubber',(x+.114,.914,z+.008),(.031,.102,.018))
        for j in range(8):
            a.box('amber',(x+.114,.88+j*.009,z+.018),(.013,.004,.003))
        for j in range(4):
            key(a,x+.04*(j-1.5),1.019,z,.027,'charcoal','amber')
        gauge(a,s*.354,.894,z,.047,2.15)
        # Outer annunciator blocks, instrument flags and recessed dividers.
        a.pad('ash',(s*.948,.816,z+.005),(.112,.252,.014),.011)
        for j in range(3):
            for i in SIDES:
                key(a,s*.948+i*.024,.845+.035*j,z+.013,.032,'bezel',
                    'amber' if j==0 and i<0 else 'grey')
        rotary(a,s*.948,.761,z+.013,.017)
        for u in (-.15,.184):
            a.box('bezel',(x+u,.682,z+.006),(.094,.038,.014))
            for i in range(4):
                a.box('ivory',(x+u+.018*(i-1.5),.684,z+.014),(.009,.007,.002))
        for u in (.415,.883):
            a.box('ash',(s*u,.814,z+.003),(.005,.336,.008))
            for h in (.658,.841,.971):
                a.pin('chrome',s*u,h,z+.006,.004,.004)
        for j in range(3):
            rotary(a,s*.35,.695+j*.05,z,.011)


def instruments(o,boeing,dc,panel,cap):
    a=Parts()
    z=-.724
    w=1.014 if boeing else 1.075
    a.pad(panel,(0,.824,z-.097),(2*w,.456,.194),.048)
    a.pad(cap,(0,1.039,-.96),(1.656,.097,.45),.035,1)
    a.pad('charcoal',(0,1.126,-.814),(1.23,.105,.512),.034,1)
    for s in SIDES:
        a.loft('charcoal',[[(s*x,y+.046,-.576),(s*x,y+.041,-.856),
                             (s*x,y-.032,-.856),(s*x,y-.031,-.576)]
                            for x,y in ((.473,1.121),(.635,1.105),(w-.146,1.073),(w,1.02))])
        for n in range(2 if boeing else 5):
            key(a,s*(.684+n*.042),1.091-.005*n,-.571,.03,
                'red' if n==1 else 'amber' if n==0 else 'rubber')
        a.pad(cap,(s*.601,.594,z-.025),(.61,.039,.1),.011)
        for j in range(5):
            a.pin('alloy',s*(.42+.092*j),.594,z+.024,.008,.012)
    if dc:
        dc_panel(o,a,z)
    elif o.id in ('b762','b763'):
        classics(o,a,z)
    else:
        large_displays(o,a,z,boeing)
    # Distinct AFDS / flight guidance units in the brow.
    o.save(a,'Flight instruments')
    a=Parts()
    half=.343 if boeing else .324 if dc else .256
    a.pad(panel,(0,1.107,-.553),(2*half,.119,.081),.013)
    for j in range(13):
        x=(j-6)*half/6.7
        if j in ((1,4,8,10) if boeing else (0,3,9,12)):
            rotary(a,x,1.078,-.513,.014,'bone')
        else:
            key(a,x,1.078,-.512,.027,'bezel','green' if j==5 else 'ivory')
    for s in SIDES:
        x=s*(half+.109)
        a.pad(panel,(x,1.106,-.556),(.209,.112,.077),.011)
        if boeing and o.id!='b764' or dc:
            for n in SIDES:
                a.box('ink',(x+n*.048,1.131,-.514),(.072,.024,.008))
                rotary(a,x+n*.056,1.081,-.518,.016,'bone')
            key(a,x,1.081,-.518,.026)
        else:
            for j in range(2):
                rotary(a,x+s*.066,1.084+.047*j,-.518,.013,'grey')
            for j in range(3):
                for n in range(4):
                    key(a,x+s*(n*.031-.078),1.073+.032*j,-.517,.025)
    if o.id in ('dc1010','dc1040'):
        # Recessed function legends and separate side selector modules.
        # The simulator MCP texture remains clear of the selector guards.
        for s in SIDES:
            x=s*(half+.109)
            for u in (-1,1):
                dc_legend(a,x+u*.048,1.131,-.509,'HDG' if u<0 else 'CRS',.00255)
                for t in range(7):
                    r=.42*(t-3)
                    a.pin('ivory',x+u*.056+.024*sin(r),1.081+.024*cos(r),-.517,.0012,.003)
            for i in range(4):
                a.pin('chrome',x+(-.091 if i%2 else .091),1.106+(.043 if i<2 else -.043),-.518,.003,.004)
        for i in (-1,0,1):
            x=i*.188
            a.pad('bezel',(x,1.105,-.51),(.132,.014,.009),.003)
            dc_legend(a,x,1.105,-.505,('IAS','HDG','ALT')[i+1],.0023)
    tilt(a,0,.024,-.022)
    screen(o,a,'mcp',0,1.157,-.509,2*half-.033,.028)
    o.save(a,'Flight guidance')


def engineer(o):
    """Starboard, aft of the right-hand seat, facing the system panels."""
    a=Parts()
    a.pad('ash',(0,.04,-.05),(.938,1.185,.095),.023)
    for col in range(3):
        x=.304*(col-1)
        a.pad('wbslate' if o.id=='dc1040' else 'wbblue',(x,0,0),(.298,.992,.018),.012)
        for u in SIDES:
            for j in range(6):
                a.pin('alloy',x+u*.138,.464-.182*j,.008,.004,.005)
        for j in range(3):
            for i in range(10):
                a.pin('rubber',x+.028*(i-4.5),.527+.04*j,-.003,.009,.019)
    # Electrical flow diagram and switching lines.
    for x in (-.401,-.305,-.209):
        a.box('bone',(x,-.086,.011),(.003,.677,.002))
        for y in (.336,.125,-.112,-.343):
            gauge(a,x,y,.012,.038,2.3+y+x)
            key(a,x,y-.064,.012,.033)
        for y in (.218,.018,-.217,-.451):
            rotary(a,x,y,.011,.012,'bone')
    for y in (.175,-.058,-.291):
        a.box('bone',(-.305,y,.011),(.193,.003,.002))
    for x in (-.095,0,.095):
        a.box('bone',(x,0,.011),(.003,.72,.002))
        for j in range(3):
            gauge(a,x,.406-.114*j,.011,.037,1.68+x+j*.5)
            key(a,x,.349-.114*j,.011,.028)
        for j in range(3):
            rotary(a,x,.061-.103*j,.011,.014,'bone')
        for y in (-.236,-.344):
            gauge(a,x,y,.011,.034,.28+x-y)
        rotary(a,x,-.441,.011,.015,'bone')
    # Reserve the aft margin of the hydraulic bank for the handset.
    # Leave the older Series 30 unchanged.
    compact = o.id in ('dc1010','dc1040')
    for j in range(5):
        for i in range(3):
            x = .205+.074*i if compact else .215+.087*i
            gauge(a,x,.013-.091*j,.011,.035 if compact else .04,.75+.51*j+.05*i)
    a.box('rubber',(.305,.298,.013),(.249,.232,.012))
    for j in range(5):
        for i in range(5):
            key(a,.212+.046*i,.211+.043*j,.021,.034,'charcoal',
                'amber' if j==0 and i==2 else 'alloy')
    for i in range(4):
        rotary(a,.195+i*.073,.115,.012,.012,'bone')
        rotary(a,.195+i*.073,-.448,.012,.012,'bone')
    if o.id in ('dc1010','dc1040'):
        # Service annunciators, annunciator test buttons, engineer's
        # reference cards, and a separately dressed fuel selector bank.
        pw=o.id=='dc1040'
        for col in (-1,0,1):
            x=.304*col
            a.pad('wbslate',(x,.487,.016),(.239,.041,.012),.005)
            for j in range(6 if pw else 4):
                u=x+(j-(2.5 if pw else 1.5))*(.036 if pw else .055)
                a.box('bezel',(u,.487,.026),(.031 if pw else .044,.028,.016))
                a.box('amber' if j==col+2 else 'fog',(u,.487,.035),(.022,.008,.003))
        for u in (-.444,-.16,.15,.447):
            for j in range(3):
                a.pin('alloy',u,-.372+j*.034,.009,.008,.014)
        # Recessed switch guards, section legends and three-bus selector
        # panel. No extra lamp / needle geometry in front of existing dials.
        for x,title,y in [(-.304,'AC',.422),(0,'FUEL',-.091),(.304,'HYD',.068)]:
            a.pad('charcoal',(x,y,.016),(.132,.025,.011),.005)
            dc_legend(a,x,y,.022,title,.0033)
        for j in range(3):
            u=-.401+.096*j
            a.pad('bezel',(u,.249,.016),(.067,.019,.011),.004)
            dc_legend(a,u,.249,.022,'GEN'+str(j+1),.0025)
        for x in (-.152,.152):
            a.box('alloy',(x,0,.012),(.004,.973,.006))
        for j in range(3):
            x=.215+.087*j
            a.pad('wbslate',(x,.157,.019),(.082,.027,.012),.003)
            dc_legend(a,x,.157,.026,'ENG'+str(j+1),.0023)
            if pw:
                for h in (-1,1):
                    a.rod('alloy',(x+h*.038,.19,.023),(x+h*.038,.416,.023),.003)
            else:
                for h in range(3):
                    a.box('wbtrim',(x,.438+h*.006,.014),(.055,.002,.003))
    for v,_ in a.groups.values():
        v[:]=[(1.224-z,1.134+y,1.282+x) for x,y,z in v]
    a.pad('wbblue',(1.181,.288,1.286),(.268,.576,.926),.033,1)
    a.pad('ash',(1.122,.59,1.284),(.366,.046,.931),.018,1)
    a.pad('charcoal',(1.083,.617,1.263),(.249,.018,.451),.012,1)
    a.pad('ivory',(1.085,.629,1.268),(.197,.007,.327),.006,1)
    a.pin('alloy',.585,0,1.304,.168,.07,1)
    a.pin('charcoal',.585,.068,1.304,.074,.318,1)
    a.pad('wbblue',(.585,.386,1.304),(.482,.092,.478),.039,1)
    a.pad('wbpile',(.585,.457,1.304),(.461,.103,.452),.048,1)
    a.pad('ash',(.324,.767,1.304),(.117,.757,.463),.054,0)
    a.pad('wbpile',(.389,.772,1.304),(.083,.704,.433),.041,0)
    for s in SIDES:
        a.pad('suede',(.563,.705,1.304+s*.236),(.397,.069,.071),.023,1)
    if o.id in ('dc1010','dc1040'):
        # Leave clearance for the earpieces and the coil ahead of the aft liner.
        a.pad('bezel',(1.185,1.059,1.733),(.077,.24,.053),.018)
        for dy in (-.091,.091):
            a.pad('rubber',(1.139,1.059+dy,1.733),(.068,.063,.073),.023)
        # Continuous helical cross sections keep the cord connected even
        # at shallow angles to the engineer's work surface.
        turns=12
        coil=[]
        for j in range(12*turns+1):
            t=j*tau/12
            coil.append([(1.091+.023*cos(pi*j/(turns*12))**2+(.014+.004*cos(u))*cos(t),.944-.309*j/(turns*12)+.004*sin(u),
                          1.733+(.014+.004*cos(u))*sin(t)) for u in (n*tau/8 for n in range(8))])
        a.loft('rubber',coil)
        a.line('rubber',.004,(1.128,.635,1.733),(1.136,.629,1.716),(1.154,.62,1.688))
        for j in range(3):
            a.pad('bone',(1.072,.618+.006*j,1.608),(.167,.006,.144),.003)
        for j in range(5):
            a.box('wbslate',(1.071,.634,1.563+.019*j),(.129,.002,.002))
        a.rod('amber',(.996,.639,1.111),(.996,.639,1.218),.004)
        # A hanging handset needs a cradle, a cable strain relief and a
        # continuous lead. Let the backboard carry the load.
        a.pad('wbslate',(1.204,1.048,1.739),(.068,.323,.04),.018)
        for h in (.98,1.144):
            a.pad('alloy',(1.156,h,1.731),(.061,.022,.041),.008)
        a.pin('charcoal',1.128,.937,1.733,.009,.032,1)
        a.pin('rubber',1.154,.609,1.688,.011,.017,1)
    o.save(a,'Flight engineer')


def overhead(o,boeing,dc,panel,cap):
    a=Parts()
    angle=1.348 if boeing else 1.301 if dc else 1.382
    oy,oz=1.874,-.052
    if boeing:
        banks=('kskssk','ksgtks','sskktt','tssgks','kksssk')
        width=1.016
    elif dc:
        banks=('sktks','sgggs','ksssk','ksgsk')
        width=.909
    else:
        banks=('skkkks','tttttt','kttttk','skttks','sskkss')
        width=.982
    a.pad('charcoal',(0,.026,-.061),(width,1.176,.099),.041)
    a.loft(cap,[[(x,-.534,-.044),(x,.607,-.044),(x,.594,-.197),(x,-.566,-.456)]
                for x in (-width*.47,width*.47)])
    dy=.74/len(banks)
    dx=(width-.032)/len(banks[0])
    for i,row in enumerate(banks):
        y=-.376+(i+.5)*dy
        for j,mode in enumerate(row):
            x=dx*(j-(len(row)-1)/2)
            a.pad(panel,(x,y,-.005),(dx-.005,dy-.005,.018),.008)
            for s in SIDES:
                a.pin('alloy',x+s*(dx*.5-.012),y+dy*.5-.014,.003,.004,.005)
            if mode=='g':
                gauge(a,x,y+.013,.005,.046,.4+j)
                for s in SIDES:
                    key(a,x+.038*s,y-.054,.005,.021)
                continue
            for n in (-1,0,1):
                u=x+n*.042
                key(a,u,y+.035,.005,.031,'rubber','amber' if i==2 and n==1 else 'grey')
                if mode=='s':
                    a.pin('charcoal',u,y-.022,.004,.012,.012)
                    a.rod('chrome',(u,y-.022,.011),(u,y-.032,.04),.004)
                    a.pin('bone',u,y-.032,.034,.007,.016)
                elif mode=='k':
                    rotary(a,u,y-.023,.004,.011,'bone')
                else:
                    key(a,u,y-.018,.005,.034,'bezel','green' if i==1 else 'alloy')
                    a.box('ivory',(u,y+.008,.005),(.003,.022,.002))
    a.pad(panel,(0,-.457,-.004),(width-.04,.152,.024),.01)
    for s in SIDES:
        for j in range(6 if boeing else 5):
            u=s*(.026+.045*j)
            a.pin('chrome',u,-.451,.007,.006,.034)
            a.pad('bone',(u,-.451,.044),(.022,.028,.017),.005)
            a.box('ivory',(u,-.492,.009),(.023,.003,.002))
        x=s*(.372 if boeing else .325)
        y=-.452
        a.pad('charcoal',(x,y,.012),(.098,.107,.015),.009)
        for n in SIDES:
            a.pad('alloy',(x+n*.036,y,.032),(.009,.045,.034),.004)
        a.pin('chrome',x-.037,y,.041,.004,.074,0)
        b=Parts()
        ring(b,'rubber',x-.027,y,.041,.011,.0055,.054,0)
        b.pad('red' if s<0 else 'lamp',(x,y,.06),(.052,.05,.022),.006)
        b.box('ivory' if s<0 else 'rubber',(x,y-.008,.072),(.028,.004,.002))
        tilt(b,angle,oy,oz)
        pv=(x,oy+cos(angle)*y-sin(angle)*.041,oz+sin(angle)*y+cos(angle)*.041)
        o.joint(b,'Display power' if s<0 else 'Cabin light','display' if s<0 else 'light',
                pv,(1,0,0),-.52)
        x=s*width*.26
        a.pad(cap,(x,.485,-.004),(width*.456,.229,.022),.013)
        for j in range(4):
            for i in range(13):
                u=x+.029*(i-6)
                a.pin('rubber',u,.399+.052*j,.005,.01,.018)
                a.box('grey',(u,.418+.052*j,.009),(.019,.005,.002))
    tilt(a,angle,oy,oz)
    o.save(a,'Overhead')


def cockpit_trim(o,k,c,cap):
    a=Parts()
    is_767=k.startswith('b')
    for s in SIDES:
        x=s*c
        # Harness tongues and fabric belt guides at the upper shoulder.
        for d in SIDES:
            u=x+d*.124
            a.pad('rubber',(u,1.013,.555),(.059,.049,.017),.009)
            a.box('chrome',(u,1.012,.544),(.042,.017,.007))
            a.box('charcoal',(u,1.012,.539),(.032,.009,.005))
            a.rod('wbslate',(x+d*.05,.469,.309),(x+d*.186,.51,.44),.013,8)
        a.pad('alloy',(x,.467,.302),(.093,.027,.063),.012,1)
        a.box('rubber',(x,.482,.302),(.056,.007,.026))
        u=s*(1.14 if is_767 else 1.194)
        # Coiled interphone lead in the side console.
        coil=[(u-s*.077+.012*cos(t),.568+.012*sin(t),.16+.0026*t)
              for t in np.linspace(0,16*pi,65)]
        a.line('rubber',.003,(u,.587,.177),*coil,(u-.051*s,.557,.298))
        if k!='b763':
            a.box('bezel',(u,.545,.562),(.186,.008,.159))
            for i in SIDES:
                a.pin('alloy',u+i*.053,.548,.566,.021,.013,1)
                a.pin('ink',u+i*.053,.561,.566,.012,.003,1)
        if is_767:
            # Rails, entry handgrips and the stop at the foot of the slider.
            a.line('alloy',.011,(s*1.265,.979,-.088),(s*1.285,.989,.057),
                   (s*1.34,1.038,.692))
            a.line(cap,.015,(s*1.258,.987,-.02),(s*1.212,1.057,-.012),
                   (s*1.226,1.077,.147),(s*1.298,1.005,.177))
            a.pin('rubber',s*1.286,1.033,.182,.021,-s*.036,0)
            if k=='b764':
                # Continental: the circuit-breaker banks continue aft of
                # the main overhead on curved strips across the roof.
                a.pad('wbclay',(s*.392,2.052,.712),(.747,.099,.401),.041,1)
                for n in range(4):
                    z=.573+.091*n
                    a.pad('wbcoffee',(s*.392,1.998,z),(.727,.063,.084),.018,1)
                    for j in range(15):
                        v=s*(.065+j*.046)
                        a.pin('charcoal',v,1.968,z,.012,-.022,1)
                        a.box('ivory',(v,1.944,z),(.008,.004,.008))
                a.pad('wbtrim',(x,.827,.784),(.356,.381,.036),.022)
                a.pad('wbcoffee',(x,.864,.803),(.263,.143,.018),.019)
                a.box('ivory',(x,.875,.814),(.201,.051,.009))
            elif k=='b763':
                # Shallow lined tray behind the interphone.
                a.pad('wbtrim',(u,.564,.561),(.212,.061,.201),.025,1)
                a.pin('wbcoffee',u,.592,.567,.068,.009,1)
                ring(a,'chrome',u,.6,.567,.069,.059,.005,1)
                # Vents above the operable window in the Aeroméxico view.
                a.pad('wbtrim',(s*.844,1.944,.285),(.167,.081,.427),.032,1)
                for j in range(10):
                    a.box('wbcoffee',(s*.844,1.903,.166+.013*j),(.128,.005,.007))
            else:
                # Headrest lines, sheepskin apron and padded outboard arm.
                a.pad('wbpile',(x,.438,.252),(.429,.054,.304),.051,1,.02)
                a.pad('rubber',(x+.246*s,.715,.38),(.077,.032,.24),.024,1)
                a.pad('wbtrim',(x,.771,.789),(.349,.464,.028),.031)
                a.pad('charcoal',(x,.704,.81),(.31,.202,.036),.018)
                a.box('wbcoffee',(x,.798,.831),(.314,.019,.021))
        else:
            # Douglas posts carry a light-coloured grab handle and foot.
            a.pad('fog',(s*1.247,1.644,.195),(.117,.092,.119),.033)
            a.line('fog',.015,(s*1.226,1.613,.198),(s*1.133,1.604,.212),
                   (s*1.102,1.452,.184),(s*1.239,1.405,.139))
            if k=='dc1010':
                # N450AX seat backs, retaining strap and stowage pouch.
                a.pad('wbslate',(x,.861,.795),(.412,.487,.058),.048)
                a.pad('ash',(x,1.173,.803),(.071,.268,.032),.014)
                a.pad('charcoal',(x,.747,.852),(.275,.197,.079),.028)
                a.line('rubber',.008,(x-.122,.831,.887),(x,.804,.896),(x+.122,.831,.887))
                for h in SIDES:a.pin('chrome',x+.159*h,1.033,.821,.009,.007)
            elif k.startswith('dc10'):
                # The visible steel rear plate on the Finnair headrest.
                for h in SIDES:
                    a.pin('chrome',x+.104*h,1.191,.8,.007,.009)
                a.pad('wbblue',(x,.817,.783),(.302,.31,.028),.018)
                a.line('alloy',.009,(x-.119,.904,.796),(x-.119,.904,.825),
                       (x+.119,.904,.825),(x+.119,.904,.796))
            else:
                a.pad('wbslate',(x,.829,.789),(.334,.332,.031),.026)
                a.pad('ivory',(x,.942,.809),(.214,.056,.013),.008)
                for j in range(6):
                    a.box('rubber',(x,.731+j*.021,.812),(.211,.006,.013))
    if k.startswith('dc10'):
        # Clamp the engineer's pad and add the pencil guard at its edge.
        a.box('chrome',(1.161,.638,1.268),(.025,.012,.135))
        a.pin('rubber',1.16,.642,1.268,.011,.008,1)
        a.rod('alloy',(.971,.621,1.068),(.971,.621,1.477),.008)
        for j in range(7):
            a.box('wbslate',(1.123-j*.017,.634,1.223),(.002,.002,.174))
    o.save(a,'Flight station fittings')
    if k=='b764':
        o.detail=('後頂板斷路器','Aft circuit breakers','後部ブレーカー',
                  [.034,1.297,.079],[.038,1.997,.761],71)
    elif k.startswith('dc10'):
        o.detail=('工程師工作檯','Engineer work surface','機関士作業台',
                  [.598,1.114,1.198],[1.123,.662,1.303],69)
    else:
        o.detail=('機長側台與通話器','Side console and interphone','側面卓とインターホン',
                  [-.698,1.012,-.073],[-1.141,.59,.235],68)


def build(o,k):
    deck,suite=DECKS[k]
    boeing,dc=k.startswith('b'),k.startswith('dc10')
    panel,cap=('wbclay','wbcoffee') if boeing else ('wbblue' if dc else 'wbslate','ash')
    if k=='dc1040':panel='wbslate'
    c=.599 if boeing else .637 if dc else .662
    shell(o,boeing,dc,c,cap)
    cockpit_trim(o,k,c,cap)
    instruments(o,boeing,dc,panel,cap)
    pedestal(o,boeing,dc,c,panel,cap)
    overhead(o,boeing,dc,panel,cap)
    if dc:
        engineer(o)
    # Clear the inboard horns when looking down at the lower EFIS units.
    eye=1.389 if k in ('b762','b763') else 1.319
    o.view([0,eye,.885],[0,.894,-.588],76)
    for s in SIDES:
        o.view([s*c,1.272,.353],[s*c*.844,.866,-.669],72)
    o.view([0,1.315,.563],[0,.492,-.076],68)
    o.view([0,.987,.234],[0,1.819,-.142],78)
    return dict(suite=suite,deck=deck,stick=False,engines=2 if boeing else 3)
