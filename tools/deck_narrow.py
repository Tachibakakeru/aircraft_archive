"""Fittings specific to the short passenger sections of the 34 single aisles.

These are original sections in local metres. See review-narrow.md for the
individual cabin fits, photographic evidence and limits of the examples.
"""
from math import cos, sin, tau
from executive_interiors import Parts, arc

BOTH=(-1,1)


def curved_panel(a,front,back,z0,z1):
    # Sweep the rectangular thickness section along the arch. A fan from
    # one end of a concave profile otherwise cuts across the visible skin.
    a.loft('liner',[[(x,y,z0),(x,y,z1),(u,v,z1),(u,v,z0)]
                    for (x,y),(u,v) in zip(front,back)])


def strip(a,mat,outer,inner):
    # Both rings run CCW in the YZ plane. Preserve the normals on an
    # annulus and down its reveal, including the return into the sidewall.
    v,f=a.groups[mat]
    i=len(v)
    n=len(inner)
    v.extend(outer)
    v.extend(inner)
    for j in range(n):
        u=i+j
        t=i+(j+1)%n
        f.extend(((u,t,t+n),(u,t+n,u+n)))


def entry(o,a):
    w,z=o.w,o.front+.57
    typ=o.s.bin
    # Aisle crown stops short of the sidewall to meet the bins. Ahead of
    # the first bay it needs its own curved return over each monument.
    r=w-o.depth+.171
    rise=.048 if typ in ('ng','crj','classic','dash') else .091
    for d in BOTH:
        front=[(d*(r-.014+(w-r+.014)*i/12),
                o.h-rise+.005-(.069 if o.narrow else .144)*(i/12)**2)
               for i in range(13)]
        curved_panel(a,front,[(x,y+.036) for x,y in front],o.front-.002,o.start+.015)
        # Fluted edge of the first fascia, and a task light over the entry.
        a.pad('pearl',(d*(r+.138),o.h-rise-.029,z),(.196,.035,.537),.038,1)
        a.pad('cream',(d*(r+.138),o.h-rise-.046,z),(.134,.014,.448),.031,1)
        a.box('liner',(d*(r+w)*.5,o.h-rise-.051,o.start-.012),
              (w-r,.118,.026))
    if typ=='arno':
        # Forward baggage partition, not a passenger door. The usual ATR
        # boarding stairs are at the opposite end of the aircraft.
        x=-w+.26
        a.pad('pearl',(x,.879,z),(.473,1.741,1.029),.082,0)
        for side in BOTH:
            t=z+side*.24
            a.pad('ash',(x+.237,.872,t),(.015,1.62,.466),.034,0)
            a.pad('liner',(x+.249,.872,t),(.02,1.604,.452),.031,0)
            for y in (.456,1.368):
                a.pin('alloy',x+.26,y,t-side*.16,.038,.014,0)
                a.box('bay',(x+.278,y,t-side*.138),(.011,.015,.065))
        a.pad('bezel',(x+.264,1.16,z+.24),(.036,.217,.306),.021,0)
        a.box('ash',(x+.283,1.167,z+.24),(.006,.155,.265))
        for j in range(5):
            a.box('cream',(x+.288,1.21-j*.022,z+.24),(.005,.006,.21-.018*j))
        return

    # Outboard shell, lined surround and continuous inspection tunnel.
    # Different porthole profiles on airstairs, NG/MAX and the A320 family.
    steps=typ in ('crj','atmos','dash')
    boeing=typ in ('ng','sky','b75')
    x=-w+.151
    h,b=(.274,.191) if steps else (.175,.154) if boeing else (.213,.149)
    p=1.202 if boeing else 1.226
    def rim(u,y,l,d,r):
        return [(u,y+v,z+t) for v,t in arc(l,d,r,8)]
    def hole(u,extra):
        return rim(u,p,h+extra,b+extra,(b+extra)*(.483 if boeing else .417))
    # Backing wall terminates around the door. Its cutout is larger than
    # the complete window tunnel, including the outboard end.
    strip(a,'liner',rim(-w,1.093,.654,1.14,.003),hole(-w,.068))
    a.box('liner',(-w-.022,1.093,o.start-.02),(.044,.654,.04))
    edge=rim(x,.889,1.716,.806,.133)
    strip(a,'pearl',rim(-w-.003,.889,1.765,.848,.151),edge)
    lip=rim(x+.016,.889,1.674,.764,.131)
    strip(a,'edge',edge,lip)
    strip(a,'liner',lip,hole(x+.018,.081))
    strip(a,'pearl',hole(x+.018,.081),hole(x+.034,.024))
    strip(a,'bezel',hole(x+.034,.024),hole(x+.027,0))
    strip(a,'ash',hole(x+.027,0),hole(-w-.022,.026))
    y=.87 if steps else .916
    a.pin('ash',x+.016,y,z,.088,.019,0)
    a.pin('chrome',x+.035,y,z,.043,.028,0)
    a.pad('edge',(x+.079,y,z+.086),(.038,.053,.277),.024,0)
    a.box('red',(x+.101,y,z+.183),(.007,.02,.067))
    for j in range(7):
        t=.25+j*.318
        a.box('red' if j==6 else 'ash',(x+.026,y+.11*sin(t),z+.11*cos(t)),(.009,.009,.009))
    for sign in BOTH:
        zz=z+sign*.288
        a.line('chrome',.016,(x+.016,.965,zz),(x+.087,1.019,zz),
               (x+.087,1.369,zz),(x+.016,1.403,zz))
    if steps:
        # Inward face of the folded airstair and the two handrail sockets.
        a.pad('pearl',(x+.051,.383,z),(.066,.633,.704),.056,0)
        for s in BOTH:
            a.pin('ash',x+.084,.517,z+s*.279,.033,.017,0)
            a.pin('chrome',x+.101,.517,z+s*.279,.019,.015,0)
        a.box('alloy',(x+.088,.162,z),(.02,.059,.678))
    else:
        a.pad('bone',(x+.103,.313,z),(.186,.516,.681),.069,0,.022)
        a.pad('liner',(x+.164,.552,z),(.086,.089,.658),.039,0)
        a.box('ash',(x+.197,.319,z),(.008,.071,.205))
        a.box('red',(x+.202,.32,z),(.006,.024,.138))
        for s in BOTH:
            a.box('alloy',(x+.184,.567,z+s*.236),(.054,.012,.033))
    a.pad('pearl',(x+.031,1.518,z),(.036,.106,.265),.036,0)
    for j in range(3):
        a.pin('red' if j==1 else 'ash',x+.049,1.519,z+(j-1)*.069,.018,.006,0)


def service_strip(o,side,x,y):
    # Service modules follow rows, not luggage-bay partitions. The A220
    # and Sky bucket keep the complete strip outboard of its moving floor.
    a=Parts()
    count=int(o.s.layout[0 if side<0 else 1])
    thin=o.pivot
    modern=o.s.bin in ('cseries','space','sky','e2','atmos','comac')
    y-=.022
    a.box('pearl',(x,y-.003,0),(.091 if thin else .194,.009,.465))
    for i in range(count):
        t=(i-(count-1)*.5)*(.115 if thin else .089)
        u=x if thin else x+.041*side
        a.pin('ash',u,y-.006,t,.029,-.008,1)
        a.pin('edge',u,y-.014,t,.022,-.01,1)
        a.pin('charcoal',u,y-.024,t,.015,-.004,1)
        a.pin('ink',u,y-.028,t,.008,-.002,1)
        d=t+.053 if thin else t
        v=x if thin else x-.043*side
        a.pin('alloy',v,y-.007,d,.019,-.008,1)
        a.pin('cream' if modern else 'warm',v,y-.015,d,.014,-.004,1)
        a.box('ash',(v+.027*side,y-.011,d),(.014,.008,.023))
    a.box('bezel',(x,y-.009,-.185),(.066,.006,.052))
    for i in BOTH:
        a.box('amber' if i<0 else 'cream',(x+i*.014,y-.013,-.185),(.014,.004,.026))
    for i in range(5):
        a.box('suede',(x,y-.003,.266+i*.009),(.061,.007,.003))
    o.repeat(a,'Service reading lights '+str(side),[o.z0+i*o.dz-.235 for i in range(o.s.rows)])


def lap_belt(a,x,span):
    # Woven flat belts with a fold at the anchor and a separate lift plate.
    for side in BOTH:
        a.loft('ash',[[(x+side*u+dx,y+dy,z-side*dx) for dx,dy in
                       ((-.016,0),(.016,0),(.016,.004),(-.016,.004))]
                      for u,y,z in ((span*.46,.47,-.057),(span*.409,.5,-.086),
                                    (span*.325,.502,-.137),(.052,.508,-.209))])
        a.box('chrome',(x+side*.043,.509,-.213),(.038,.006,.036))
    a.box('bay',(x,.513,-.213),(.067,.017,.047))
    a.box('alloy',(x-.004,.523,-.212),(.058,.006,.039))
    a.box('chrome',(x-.003,.528,-.228),(.058,.006,.01))
    a.pin('edge',x-.033,.52,-.197,.006,.064,0)


def blind(o,w,h):
    # Keep the handle in the aperture at both limits. Its forward face
    # clears even the return on the outside edge of the window surround.
    a=Parts()
    lip=o.wy+h*.5-.052
    z=o.shadeZ
    a.pad('liner',(o.w+.068,lip+h*.5+.034,z),(.015,h+.068,w+.077),.019,0)
    a.pad('ash',(o.w+.057,lip+.022,z),(.011,.039,.103),.014,0)
    a.pad('pearl',(o.w+.051,lip+.017,z),(.009,.018,.092),.008,0)
    a.box('cream',(o.w+.046,lip+.018,z),(.002,.003,.056))
    o.joint(a,'Sun blind','blind',(o.w+.068,lip,z),(1,0,0),0,[0,-h+.046,0])


def upholstery(o,a,x,w,top):
    """Features on the front of the seat and above the folding table."""
    k,s=o.id,o.s
    if k in ('cs100','a321n','crj900'):
        # Broad horizontal piping on the Delta diamond-stitched seats.
        a.pad('cherry',(x,.61,-.081),(w*.781,.023,.019),.009)
        a.pad('atlantic',(x,.573,-.079),(w*.794,.048,.018),.008)
        for d in BOTH:
            a.pad('atlantic',(x+d*w*.399,.778,-.05),(.047,.329,.064),.023,0,.012)
            if k=='cs100':
                a.pad('navyseat',(x+d*w*.37,.639,-.234),(.041,.02,.138),.008,1)
    if k in ('cs300','a318','b738','c909','q400','e170','e190e2','bae146'):
        # Fold over the headrest. Width here describes the cloth, not the
        # seatback. The E2 and KLM covers have distinct lower outlines.
        cloth={'a318':'cherry','b738':'skytrim','q400':'liner','e170':'liner',
               'e190e2':'lime','cs300':'ash'}.get(k,s.accent)
        width=w*dict(b738=.713,q400=.60,e170=.59,cs300=.624,c909=.937,
                     a318=.864,e190e2=.57,bae146=.67)[k]
        depth=.213 if k in ('e190e2','b738','q400') else .142
        # Rotate the fabric thickness through the crown as the cover folds.
        a.loft(cloth,[[(x+u,y+v*sin(t),z-v*cos(t)) for u,v in arc(width*r,.009,.004,3)]
                      for y,z,r,t in ((top-depth,-.062,.84 if k=='b738' else .97,0),
                                      (top-.043,-.061,1,.1),(top+.013,-.048,.971,1.12),
                                      (top+.018,.032,.93,1.57),(top+.009,.113,.897,2.18),
                                      (top-.044,.121,.887,3.14))])
    if k in ('a319','a321xlr','b39m','b752','e195e2','b717','e190'):
        # Independent long neck rolls, gathered or pleated according to fit.
        col={'a319':'coal','b39m':'navyseat','e195e2':'charcoal',
             'b752':'navyseat','b717':'sea','e190':'charcoal'}.get(k,s.accent)
        a.pad(col,(x,top-.083,-.044),(w*.81,.133,.079),.036,2,.019)
        if k in ('a319','a321xlr','b717','e195e2'):
            for d in BOTH:
                a.rod('stitch',(x+d*w*.212,top-.132,-.084),
                      (x+d*w*.233,top-.035,-.084),.0016,6)
        if k in ('e195e2','a319','b39m'):
            for d in BOTH:
                a.pad(s.fabric,(x+w*.414*d,.75,-.051),(.054,.332,.061),.024,0,.011)
    if k in ('a320','a321','a320n','e190','e195e2','atr72'):
        # Literature recess above the tray. The top edge of the folded
        # card is visible behind the lip.
        a.pad('ash',(x,top-.076,.115),(w*.765,.121,.019),.017)
        a.box('cream',(x,top-.069,.128),(w*.647,.097,.006))
        a.box('sea',(x,top-.046,.132),(w*.592,.014,.004))
        a.pad('pearl',(x,top-.104,.134),(w*.794,.058,.014),.012)
    if k in ('b736','b737','b37m','b3xm','atr42','e175','e190e2'):
        a.pad('suede',(x,.737,-.054),(w*.855,.373,.064),.029,2,.016)
        for j in range(3 if k in ('b736','b37m','b3xm') else 5):
            a.pad(s.fabric,(x,.623+.057*j,-.077),(w*.82,.056,.031),.013)
    if k=='atr42':
        # Silver's shell has two dark recesses and a horizontal fascia.
        for d in BOTH:
            a.pad('charcoal',(x+d*w*.178,.974,.111),(w*.287,.055,.019),.02)
        a.box('rose',(x,1.019,.113),(w*.69,.023,.016))
    elif k in ('c919','crj700','e190e2','atr72','b38m'):
        # Raised literature slot with an open central handhold.
        for d in BOTH:
            a.pad('liner',(x+d*w*.38,.982,.126),(.036,.139,.035),.017)
        a.pad('liner',(x,1.04,.125),(w*.824,.038,.035),.017)
        a.box('cream',(x,.971,.143),(w*.642,.089,.007))
        a.box(s.accent,(x,.988,.149),(w*.528,.012,.005))
        a.pad('pearl',(x,.948,.152),(w*.809,.045,.016),.011)
    if s.ife and k!='b736':
        # Recessed jack and controls below the outer corners of the screen.
        for d in BOTH:
            a.box('ash',(x+d*w*.343,.923,.129),(.036,.009,.009))
            a.box('charcoal',(x+d*w*.343,.924,.135),(.02,.004,.005))
        a.pin('glow',x+.072,.923,.129,.004,.006)
    elif k in ('e170','e175','e190','e195'):
        a.pin('ash',x,.943,.129,.032,.01)
        a.pin('pearl',x,.943,.139,.024,.007)
        a.box('alloy',(x,.93,.152),(.016,.062,.014))
    elif not s.ife:
        z=.168 if k in ('c919','crj700','e190e2','atr72','b38m') else .147
        a.pad('edge',(x,.923,z-.025),(.086,.044,.043),.013)
        a.pin('chrome',x,.924,z-.004,.014,.01)
        a.box('suede',(x,.915,z+.009),(.028,.037,.011))
    # Each folding tray has its own two mounting rails, not just the aisle demo.
    tw=min(.352,o.step-.091)
    for d in BOTH:
        u=x+d*(tw*.51+.009)
        a.line('alloy',.0055,(u,.554,.043),(u,.579,.106),(u,.653,.141))
        a.pin('ash',u-.004,.653,.141,.012,.008,0)


def table(o,a,x,tw):
    k=o.id
    if k in ('a320','a321'):
        a.pin('edge',x-tw*.271,.812,.129,.039,-.004)
        a.pin('liner',x-tw*.271,.812,.124,.035,-.003)
    if k in ('cs100','b739','a321n','a321xlr','b753','b752'):
        # Pull lip of the flush table below the entertainment unit.
        a.pad('ash',(x,.857,.158),(tw*.359,.041,.014),.012)
        a.box('pearl',(x,.866,.167),(tw*.353,.018,.011))
    if k=='c909':
        a.box('ash',(x,.777,.128),(.005,.192,.005))
        for i in BOTH:
            a.pin('alloy',x,.779+i*.072,.124,.006,.029,1)
    if k in ('atr42','atr72','c919','crj700'):
        a.pad('ash',(x,.847,.157),(tw*.319,.054,.009),.013)
        a.pad('pearl',(x,.854,.164),(tw*.267,.025,.009),.01)
    if k in ('e170','e175','e190','e195','e190e2','e195e2','a320n'):
        for side in BOTH:
            a.box('pearl',(x+side*tw*.422,.775,.129),(.008,.173,.005))


def exhibits(o):
    # The working blind remains in the tenth camera. Keep the extra views
    # outside the existing eleven indices used by deep links and controls.
    o.view([o.axis+.089,1.212,o.start+.526],
           [-o.w+.153,1.069,o.front+.57],69)
    extra=[['前行李隔間','Forward baggage partition','前方手荷物区画']
           if o.s.bin=='arno' else ['艙門觀察窗','Door viewing port','ドアの確認窓']]
    x=o.axis+o.aisle*.5+o.step*.5
    o.view([o.axis-.114,1.241,o.z0+1.4*o.dz],
           [x,.823,o.z0+2*o.dz-.054],64)
    extra.append(['座椅與腰帶','Seat and lap belt','座席とベルト'])
    if o.id=='b737':
        # Arched cross ribs over the early NG side lighting troughs.
        a=Parts()
        for s in BOTH:
            a.line('pearl',.012,*[(s*(.702+.373*j/12),2.173-.095*(j/12)**2,0)
                                  for j in range(13)])
            a.pad('warm',(s*.969,2.113,.224),(.139,.016,.432),.027,1)
        count=round((o.end-o.start)/.508)
        o.repeat(a,'Crown side arches',[o.start+(o.end-o.start)*j/count for j in range(count)])
    if o.id in ('b37m','b3xm'):
        trials(o)
        extra.append(['試飛監測台','Test consoles','試験計測卓'] if o.id=='b37m'
                     else ['試飛席與線束','Test seats and wiring','試験席と配線'])
    return extra


def trials(o):
    """Separate engineering bay behind the passenger exhibit's end wall."""
    a=Parts()
    z=o.end+2.64
    a.box('runner',(0,-.031,z),(3.54,.062,3.21))
    a.box('liner',(0,1.013,z-1.617),(3.54,2.026,.035))
    a.box('liner',(0,2.03,z),(3.54,.036,3.25))
    for d in BOTH:
        a.box('pearl',(d*1.765,.423,z),(.048,.846,3.21))
        a.box('liner',(d*1.765,1.766,z),(.048,.506,3.21))
        a.pad('liner',(d*1.411,1.832,z),(.679,.344,3.194),.135,2,.049)
        a.box('warm',(d*.951,1.992,z),(.116,.036,3.19))
        a.box('liner',(d*.228,.003,z),(.031,.005,3.207))
        for i in range(6):
            t=z-1.3375+i*.535
            def band(x,w,h,r):
                row=[(d*x,1.1795+y,t+u) for y,u in arc(h,w,r,6)]
                return row[::-1] if d>0 else row
            strip(a,'liner',band(1.741,.535,.667,.002),band(1.741,.283,.397,.114))
            strip(a,'edge',band(1.741,.283,.397,.114),band(1.785,.237,.34,.094))
        a.box('charcoal',(d*1.658,.107,z),(.16,.202,3.2))
        for i in range(6):
            y=.037+.029*i
            a.line('ochre' if i%3==0 else 'orange',.009,
                   (d*1.564,y,z-1.56),(d*1.56,y+.01,z-.45),(d*1.562,y,z+1.501))
        for j in range(15):
            a.box('ash',(d*1.55,.113,z-1.426+.202*j),(.014,.189,.021))
    if o.id=='b37m':
        # Pairs of engineering workstations, double-height displays, open
        # instrument racks and keyboards facing aft. No copied screen art.
        for sign in BOTH:
            x=.852*sign
            a.box('alloy',(x,.031,z-.483),(1.067,.053,.833))
            for d in BOTH:
                a.box('liner',(x+d*.49,.758,z-.481),(.029,1.441,.779))
                a.box('edge',(x+d*.458,.763,z-.127),(.036,1.432,.031))
                u=x+.222*d
                for y in (.916,1.236):
                    a.pad('charcoal',(u,y,z-.152),(.436,.309,.069),.015)
                    a.box('ink',(u,y,z-.113),(.401,.273,.012))
                    a.pin('green',u+.178,y-.146,z-.118,.004,.005)
                for j in range(5):
                    v=.129+j*.091
                    a.box('alloy',(u,v,z-.232),(.431,.084,.213))
                    for i in range(7):
                        a.box('ash',(u+(i-3)*.023,v,z-.124),(.011,.054,.007))
                    a.pin('bezel',u+.164,v,z-.129,.021,.036)
            a.box('charcoal',(x,.623,z),(.679,.027,.368))
            for i in range(14):
                for j in range(4):
                    a.box('suede',(x+.034*(i-6.5),.646,z+.039*j-.032),(.031,.017,.036))
            a.box('alloy',(x,.033,z+.742),(.568,.062,.714))
            a.pad('bay',(x,.237,z+.742),(.399,.38,.412),.019,1)
            a.pad('suede',(x,.501,z+.754),(.462,.154,.445),.059,1,.034)
            a.pad('ash',(x,.84,z+.977),(.484,.757,.127),.065)
            a.pad('suede',(x,1.269,z+.978),(.431,.228,.132),.065)
            a.box('charcoal',(x,.863,z+1.048),(.061,.701,.017))
    else:
        # MAX 10 aisle test photograph: opposed seats and exposed cable runs.
        a.box('ash',(-.985,.014,z-.323),(1.031,.025,.713))
        for j in range(8):
            a.box('ochre',(-1.44+j*.13,.03,z-.292),(.065,.008,.604))
        for i in range(2):
            x=-1.209+i*.493
            a.pad('alloy',(x,.765,z-.875),(.467,1.442,.139),.057)
            a.pad('slate',(x,.915,z-.792),(.428,.887,.112),.059)
            a.pad('suede',(x,1.513,z-.846),(.38,.262,.174),.052)
            a.pad('slate',(x,.472,z-.688),(.423,.441,.106),.036)
            a.pad('bone',(x,.698,z-.605),(.362,.291,.101),.028)
            for s in BOTH:
                a.rod('red',(x+s*.158,1.287,z-.723),(x+s*.065,.774,z-.542),.017)
                a.pin('alloy',x+s*.144,.188,z-.984,.039,.215)
            x=.536+i*.471
            a.pad('charcoal',(x,.229,z+.61),(.372,.422,.256),.031)
            a.pad('navyseat',(x,.456,z+.617),(.442,.113,.446),.049,1)
            a.pad('navyseat',(x,.766,z+.812),(.445,.694,.112),.034)
            a.pad('ash',(x,1.03,z+.793),(.416,.167,.137),.048)
            a.pad('alloy',(x-.221,.624,z+.656),(.043,.054,.352),.023,0)
    o.save(a,'Annex flight test')
    o.view([0,1.454,z+1.41],[0,.874,z-.169],84)
