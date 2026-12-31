"""15 ground-demonstration interiors. Dimensions are in metres. See docs/deck548.md."""
from math import sin, cos
from executive_interiors import Parts
from thrust_geometry import add

SAAB = ('sf34', 'sb20')
PROPS = (*SAAB, 'f50', 'dh8a', 'dh8b', 'dh8c', 'atr422', 'atr423', 'atr424')
JETS = ('b763bcf', 'cbj909')
LIGHT = ('dhc6-400', 'dhc6300g', 'l410ng', 'l410uvp')
BATCH = JETS + PROPS + LIGHT
SIDES = (-1, 1)


def radio_stack(a,x,k):
    # Removable NAV/COM heads on the sloping avionics shelf.
    count={'sf34':4,'dh8a':3,'dh8c':5,'f50':4}[k]
    span=.385/count
    for j in range(count):
        z=(j-(count-1)/2)*span
        a.pad('charcoal',(x,.016,z),(.148,.022,span-.004),.008,1)
        a.pad('ink',(x,.029,z-.008),(.079,.006,span*.424),.004,1)
        for d in SIDES:
            a.pin('alloy',x+d*.054,.026,z,.013,.011,1)
            a.pin('rubber',x+d*.054,.037,z,.011,.013,1)
            a.box('ivory',(x+d*.054,.05,z+.004),(.003,.002,.009))
        for i in range(5):
            a.box('amber' if k=='f50' else 'green',(x+(i-2)*.012,.033,z-.009),(.006,.002,.012))
            a.box('alloy',(x+(i-2)*.013,.03,z+.023),(.009,.007,.008))


def variant(o):
    return getattr(o, 'derivative', o.id)


def view(m, text, eye, target, fov=58):
    m['views'].append(dict(eye=eye, target=target, fov=fov))
    m['labels' if m.get('ga') else 'extraLabels'].append(text.split('|'))


def engine_gauge(o, a, name, x, y, radius, z, ratio):
    """An engine pair has independent hubs and coloured speed arcs, no selectable needles."""
    a.pin('bezel',x,y,z,radius,.01)
    a.pin('chrome',x,y,z+.01,radius*.925,.002)
    a.pin('ink',x,y,z+.012,radius*.864,.002)
    for n in range(21):
        t=-2.12+n*.202
        def pt(r):
            return (x+r*radius*sin(t),y+r*radius*cos(t),z+.0144)
        a.rod('red' if n==20 else 'green' if n>13 else 'ivory',
              pt(.59 if n%5==0 else .68),pt(.8),.00085,5)
    a.pin('alloy',x,y,z+.014,.0023,.001)
    hand=Parts()
    p=(x,y,z+.018)
    hand.rod('lamp',p,(x-.654*radius,y-.245*radius,p[2]),.00125,7)
    hand.pin('alloy',x,y,p[2]-.001,.003,.0024)
    o.joint(hand,name+' needle','power',p,(0,0,1),-ratio)


def panel(o,a,k):
    from deck_classic import _dial, _rotary, _bank
    atr=k.startswith('atr')
    dash=k.startswith('dh8')
    tint='ash' if atr else 'charcoal' if k in SAAB else 'grey' if k=='f50' else 'alloy'
    a.pad(tint,(0,.746,-.74),(.446,.433,.021),.015)
    for side in SIDES:
        for y in (.545,.951):
            a.pin('chrome',side*.215,y,-.729,.0034,.003)
        if atr or k=='sb20':
            # EFIS on the ATR; six portrait units across on the 2000.
            for j,kind in enumerate(('pfd','nav')):
                x=side*((.569,.363)[j] if atr else (.535,.344)[j])
                o.display(a,kind,x,.814 if atr else .802,-.713,.165 if atr else .151,.169 if atr else .204)
                _bank(a,x,.681 if atr else .658,-.742,5,1)
                _rotary(a,x,.611,-.742)
            for j in range(3):
                _dial(a,side*(.736 if atr else .69),.871-.115*j,.045,t=j+.2)
            _bank(a,side*(.735 if atr else .69),.563,-.742,3,1)
        else:
            c=.497 if dash else .489 if k=='sf34' else .505
            w={'dh8a':.138,'dh8b':.149,'dh8c':.14,'sf34':.13,'f50':.151}[k]
            for j,kind in enumerate(('pfd','nav')):
                y=.865-j*.185
                if k=='dh8c':
                    # Analogue ADI/HSI fit. The live graphics sit in a round instrument housing.
                    a.pin('rubber',side*c,y,-.741,.09,.022)
                    o.display(a,kind,side*c,y,-.694,.091,.088)
                    for i in SIDES:
                        _rotary(a,side*c+i*.067,y-.06,-.726,'charcoal',.008)
                else:
                    o.display(a,kind,side*c,y,-.713,w,.14 if k!='sf34' else .131)
            for j,x in enumerate((c-.154,c+.16)):
                for i in range(3):
                    _dial(a,side*x,.889-i*.121,.048 if dash else .043,t=.5+j+i)
            if k=='sf34':
                _bank(a,side*c,.557,-.741,7,1,.023,True)
            elif k=='dh8b':
                for x in (.335,.485,.645):
                    _rotary(a,x*side,.562,-.742,'grey',.013)
            else:
                _bank(a,side*.619,.556,-.742,4,1)
    if k=='sb20':
        for x,kind in ((-.085,'eng'),(.085,'sys')):
            o.display(a,kind,x,.806,-.699,.124,.193)
        _bank(a,0,.656,-.728,8,2,.027,True)
        _dial(a,-.185,.816,.029,-.729)
        _dial(a,-.185,.71,.029,-.729)
    else:
        # Dial racks have different column counts and row spacing. Only torque /
        # speed cues follow power. The small standby faces retain fixed markings.
        layouts={
            'sf34': ((-.082,.011),.907,.089,.038,4),
            'f50': ((-.111,-.04,.031,.102),.839,.074,.032,4),
            'dh8a': ((-.119,-.048,.023,.094),.908,.08,.032,4),
            'dh8b': ((-.104,-.034,.036,.106),.898,.073,.031,4),
            'dh8c': ((-.114,-.038,.038,.114),.90,.08,.034,4)}
        xs,y,dy,r,rows=layouts.get(k,((-.048,.048),.912,.079,.035,5))
        for col,x in enumerate(xs):
            for i in range(rows):
                if i<2:
                    engine_gauge(o,a,'Engine %d.%d'%(col,i),x,y-i*dy,r,-.728,2.85-i*.41)
                else:
                    _dial(a,x,y-i*dy,r,-.728,.25+i*.31)
        if k=='sf34':
            for x in (-.083,.012):
                _dial(a,x,.553,.03,-.728,.83)
            for y in (.891,.815,.611):
                for x in (.084,.141):
                    _dial(a,x,y,.025,-.728)
            _bank(a,.087,.713,-.728,3,3,.022,True)
        if k=='f50':
            for s in SIDES:
                a.pad('ink',(.065*s,.92,-.722),(.114,.063,.02),.006)
                for i in range(5):
                    a.box('green',(.065*s+.018*i-.036,.915,-.711),(.006,.02+.004*i,.003))
        for i in range(3):
            _dial(a,-.18,.893-.109*i,.028 if dash else .032,-.728,.3+i)
        if not atr:
            _bank(a,0,.572,-.728,7,1,.024)
        else:
            _bank(a,.162,.9,-.728,3,2,.024,True)
            if k=='atr424':
                a.pad('charcoal',(-.169,.573,-.723),(.079,.052,.015),.006)
                _bank(a,-.17,.573,-.715,3,1,.018,True)
            elif k=='atr423':
                _rotary(a,-.17,.577,-.729,'bezel',.016)


def avionics(o,a,k,c,f,z):
    from ga_commute import panel_screen, block, rotary, clock, array, eyebrow, gear
    if k=='dhc6300g':
        for i in SIDES:
            panel_screen(o,a,'pfd',i*c,.817,z,.228,.172,True)
            rotary(a,i*.626,.78,f,.025)
            array(a,i*c,.636,f,8,3,.032,.031,'switch')
            block(a,'bezel',(i*c,.958,f+.012),(.237,.045,.024))
            array(a,i*c,.958,f+.025,10,1,.02,.02)
            for x in (.585,.646):
                clock(a,i*x,.653,f+.01,.026)
        panel_screen(o,a,'nav',0,.802,z,.302,.222,True)
        eyebrow(a,0,.951,f+.016,.268)
        panel_screen(o,a,'standby',-.209,.845,z,.065,.066)
        array(a,.208,.81,f,2,6,.021,.026)
        array(a,0,.631,f,10,2,.025,.026,'switch')
        return
    for side in SIDES:
        x=(c-.04)*side
        for j,kind in enumerate(('pfd','nav')):
            panel_screen(o,a,kind,x,.895-j*.171,z,.141,.129,True)
        for h in (.616,.717):
            for j in range(3):
                clock(a,h*side,.89-j*.116,f+.013,.044)
        array(a,x,.593,f,8,2,.027,.031,'switch')
        clock(a,side*.277,.93,f+.014,.044)
        array(a,side*.173,1.028,f,5,2,.025,.019)
    for i in range(4):
        x=(i-1.5)*.093
        for j in range(4):
            if j<2:
                engine_gauge(o,a,'M601/H80 %d.%d'%(i,j),x,.91-j*.092,.041,f+.009,2.77-j*.5)
            else:
                clock(a,x,.91-j*.092,f+.011,.041)
    for j in range(3):
        clock(a,-.258,.818-.097*j,f+.01,.037)
    array(a,0,.565,f,9,1,.031,.026,'switch')
    block(a,'bezel',(.242,.778,f+.013),(.061,.14,.024))
    gear(o,.242,.745,f+.041)
    for i in SIDES:
        rotary(a,.249+i*.022,.646,f,.014)


def gear_handle(m,x,y,z):
    panel=Parts()
    panel.pad('bay',(x,y,z-.006),(.057,.114,.012),.008)
    panel.pad('ink',(x,y,z),(.018,.087,.005),.006)
    for i in (-1,1):
        panel.box('ivory',(x+.019,y+i*.033,z+.001),(.011,.002,.002))
    add(m,panel,'Undercarriage selector detents')
    handle=Parts()
    handle.rod('alloy',(x,y,z+.012),(x,y-.037,z+.069),.007)
    handle.pin('chrome',x-.021,y-.037,z+.069,.009,.042,0)
    handle.pin('bezel',x-.017,y-.037,z+.069,.021,.034,0)
    for side in SIDES:
        handle.pin('ivory',x+side*.017,y-.037,z+.069,.013,.002*side,0)
    add(m,handle,'Gear selector','gear',(x,y,z+.012),-1.15)
    for mode,y0,col in [('down',.052,'green'),('transit',-.052,'amber')]:
        lamps=Parts()
        for i in (-1,0,1):
            lamps.box(col,(x+i*.016,y+y0,z+.002),(.012,.006,.003))
        add(m,lamps,'Undercarriage '+mode+' lamps')


def pedals(m,k):
    x0=.599 if k=='b763bcf' else .60 if k=='cbj909' else .534 if k.startswith('atr') else .503
    for seat in SIDES:
        for foot in SIDES:
            a=Parts()
            x=x0*seat+foot*.113
            z=-.631 if k=='cbj909' else -.586 if k=='b763bcf' else -.681
            suspended=k=='cbj909'
            pivot=(x,.388 if suspended else .052,z-.08)
            if suspended:
                a.rod('alloy',pivot,(x,.175,z),.018)
            else:
                for s in SIDES:
                    a.rod('alloy',(x+s*.039,pivot[1],pivot[2]),(x+s*.039,.168,z-.021),.011)
            a.pin('chrome',x-.06,.17,z-.021,.015,.12,0)
            a.loft('rubber',[[(x+dx,h,z+dz+edge) for dx,edge in
                        [(-w,.01),(w,.01),(w,-.01),(-w,-.01)]]
                        for h,dz,w in ((.085,.035,.051),(.178,0,.058),(.251,-.029,.055))])
            for i in range(7 if k in JETS else 6):
                a.box('alloy' if k=='b763bcf' else 'grey',(x,.103+.023*i,z+.04-.0095*i),(.096,.007,.009))
            a.pin('charcoal',x-.06,.25,z-.026,.016,.12,0)
            if k.startswith('atr'):
                a.box('alloy',(x,.094,z+.053),(.11,.017,.024))
            name=('Captain' if seat<0 else 'First officer')+(' left' if foot<0 else ' right')+' pedal'
            add(m,a,name,'rudder',pivot,foot*(.185 if suspended else -.208))
            m['rig'][-1]['foot']=foot
        view(m,'左座腳蹬|Captain pedals|左席ペダル' if seat<0 else '右座腳蹬|First officer pedals|右席ペダル',
             (seat*x0,.306,-.544 if k not in JETS else -.502 if k=="cbj909" else -.407),(seat*x0,.151,z),91)



def rocker(m,k,side=-1):
    # A paired switch rather than a second, independent elevator lever.
    from airlift_equipment import unpack
    import numpy as np
    parent=next(j for j in m['rig'] if j['channel']=='ailerons' and j['pv'][0]*side>0)
    vertices=np.vstack([unpack(e)[0] for e in m['meshes'] if e.get('joint')==parent['id']])
    lateral=(vertices[:,0]-parent['pv'][0])*side
    outer=vertices[lateral>(lateral.max()*.76 if m.get('deck553') else .1)]
    cap=outer[outer[:,1]>outer[:,1].max()-.006]
    x,y,z=cap.mean(axis=0)
    y=outer[:,1].max()+(.014 if m.get('deck553') or k.startswith('e1') and m.get('deck552') else .010)
    pad=Parts()
    pad.pad('alloy',(x,y-.014,z),(.04,.009,.043),.006,1)
    start=len(m['meshes'])
    add(m,pad,'Pitch trim switch base' if side<0 else 'FO trim switch base')
    for e in m['meshes'][start:]:
        e['joint']=parent['id']
    buttons=Parts()
    if m.get('deck551') or m.get('deck552') or m.get('deck553'):
        buttons.pin('rubber',x-.015,y-.004,z,.0055,.03,0)
    for contact in SIDES:
        u=x+contact*.008
        buttons.pad('rubber',(u,y,z),(.014,.011,.031),.003,1)
        for d in SIDES:
            buttons.box('ivory',(u,y+.0058,z+.01*d),(.009,.0015,.002))
    add(m,buttons,'Dual pitch trim' if side<0 else 'FO dual pitch trim','pitchtrim' if k.startswith('atr') else 'trim',
        (x,y,z),.17,parent=parent['id'])
    view(m,'駕駛盤配平|Yoke trim|操縦輪トリム' if side<0 else '副駕駛盤配平|F/O yoke trim|副操縦士トリム',
         (x-side*.052,y+.116,z+.114),(x,y-.017,z),48)


def conference(m):
    """CBJ meeting section, two facing banks. No Gulfstream table pivot or seating."""
    m.update(airliner=False,layout='11',seats=8,rows=4,ports=[],width=3.14,height=2.043)
    a=Parts()
    a.pad('suede',(0,-.03,6.48),(2.65,.06,8.24),.033,1)
    for j in SIDES:
        a.pad('walnut',(0,1.013,6.48+j*4.11),(2.664,2.06,.04),.398)
        a.pad('cream',(0,1.0,6.48+j*4.076),(1.06,1.99,.045),.098)
        a.box('champagne',(0,1.007,6.48+j*4.047),(.007,1.978,.014))
        a.pad('bezel',(0,1.205,6.48+j*4.026),(.865,.517,.045),.038)
        a.pad('ink',(0,1.205,6.48+j*3.998),(.819,.462,.012),.016)
        # Vault and cove lights above the valances.
        a.loft('bone',[[(j*x,y,z) for x,y in ((1.56,1.19),(1.53,1.391),(1.456,1.532),
                (1.345,1.67),(1.217,1.78),(1.034,1.881),(.79,1.97),(.53,2.026),(0,2.043),
                (0,2.113),(.841,2.093),(1.632,1.8),(1.632,1.19))] for z in (6.48-j*4.104,6.48+j*4.104)])
        a.pad('cream',(j*.683,1.966,6.48),(.13,.035,7.984),.039,1)
        a.box('lamp',(j*.622,1.949,6.48),(.013,.013,7.963))
        a.pad('shell',(j*1.574,.948,6.48),(.041,.662,8.192),.045,0)
        a.pad('walnut',(j*1.469,.332,6.48),(.211,.677,8.211),.045,0)
        a.box('champagne',(j*1.357,.653,6.48),(.009,.019,8.139))
        for n in range(12):
            z=2.915+.648*n
            for mat,x,h,w,r in [('cream',1.54,.508,.423,.144),('champagne',1.525,.452,.373,.126),
                                ('bezel',1.514,.397,.318,.119),('fog',1.504,.376,.291,.113)]:
                a.pad(mat,(j*x,1.066,z),(.021,h,w),r,0,.009)
            a.pin('chrome',j*1.053,1.84,z,.034,-.018,1)
            a.pin('lamp',j*1.053,1.825,z,.024,-.014,1)
        for n in range(4):
            z=4.54+n*1.222
            a.pin('chrome',.945*j,.007,z,.223,.051,1)
            a.pin('alloy',.945*j,.053,z,.091,.316,1)
            a.pad('cream',(j*.927,.397,z),(.704,.207,.707),.105,1,.04)
            a.pad('bone',(j*1.231,.842,z),(.202,1.07,.681),.168,0,.066)
            a.pad('cream',(j*1.126,1.221,z),(.172,.363,.527),.126,0,.052)
            for h in SIDES:
                a.pad('walnut',(j*.914,.537,z+h*.379),(.603,.296,.078),.041,2,.021)
                a.pad('cream',(j*.914,.699,z+h*.379),(.607,.06,.09),.033,1,.018)
                a.rod('champagne',(j*1.121,.608,z+h*.26),(j*1.121,1.063,z+h*.26),.004)
                a.box('ink',(j*.823,.503,z+h*.134),(.064,.012,.253))
            a.pad('chrome',(j*.823,.516,z),(.08,.023,.082),.011,1)
    a.pad('ivory',(0,2.023,6.48),(.823,.03,7.852),.207,1)
    for z in (4.81,6.39,7.995):
        a.pad('walnut',(0,.39,z),(.226,.74,.447),.042,1)
        a.pad('alloy',(0,.025,z),(.366,.048,.492),.05,1)
    a.pad('walnut',(0,.759,6.39),(.339,.052,4.48),.062,1,.02)
    a.pad('blue',(0,.786,6.39),(.077,.008,4.361),.023,1)
    for h in SIDES:
        a.box('champagne',(h*.048,.786,6.39),(.006,.004,4.349))
        b=Parts()
        for n in range(4):
            z=4.54+1.222*n
            b.pad('walnut',(h*.192,.607,z),(.036,.31,1.193),.052,0,.013)
            b.pad('champagne',(h*.192,.607,z),(.019,.316,1.199),.05,0)
            b.pad('chrome',(h*.213,.488,z),(.009,.027,.167),.009,0)
            b.pin('alloy',h*.192,.766,z-.409,.011,.818)
        add(m,b,'Club table' if h<0 else 'Conference extension','table',
            (h*.192,.766,6.39),h*1.57079633,(0,0,1))
    add(m,a,'CBJ conference suite')
    m['views'][5:9]=[
        dict(eye=(0,1.536,2.804),target=(0,1.02,5.5),fov=72),
        dict(eye=(0,1.483,10.104),target=(0,1.04,7.399),fov=70),
        dict(eye=(-.107,1.26,3.334),target=(-.203,.727,4.72),fov=59),
        dict(eye=(.468,1.43,8.921),target=(-.771,.94,7.985),fov=70)]


def cabin_options(o,a,x,z):
    k=variant(o)
    if k=='dhc6300g':
        # Smaller, removable head pad, grab loop and webbing seams.
        a.pad('cmCoal',(x,.963,z+.163),(.314,.188,.101),.065,2,.027)
        a.line('cmSlate',.012,(x-.073,1.001,z+.224),(x-.071,1.077,z+.22),
               (x+.071,1.077,z+.22),(x+.073,1.001,z+.224))
        for i in SIDES:
            a.box('cmCream',(x+i*.116,.958,z+.111),(.005,.115,.004))
    if k=='l410uvp':
        for i in SIDES:
            a.line('cmTaupe',.011,(x+i*.186,.465,z+.152),(x+i*.184,.827,z+.191),(x+i*.147,1.04,z+.21))
        a.pad('cmCoal',(x,1.032,z+.111),(.301,.136,.057),.044,2,.021)
        a.pad('cmCream',(x,.985,z+.307),(.273,.169,.018),.028)


def fit(k,m):
    if k not in BATCH:
        return
    m['refit548']=True
    if k in LIGHT:
        if k=='l410uvp':
            m['deck']='L 410 UVP-E20'
            for lab in m['labels']:
                if 'touch' in lab[1].lower():
                    lab[:]=['動力桿與無線電','Power and radios','出力と無線機']
        if k=='dhc6300g':
            m['deck']='Twin Otter Classic 300-G'
        if k.startswith('dhc'):
            view(m,'副翼與俯仰配平|Aileron and pitch trim|エルロン・ピッチトリム',
                 (.203,.526,.304),(-.045,.182,.132),57)
            view(m,'機長腳蹬|Captain pedals|機長ペダル',(-.39,.309,-.248),(-.397,.151,-.603),69)
        view(m,'儀表配置|Instrument layout|計器配置',(0,.887,-.002),(0,.802,-.603),79)
        return
    if k=='b763bcf':
        gear_handle(m,.273,.843,-.702)
        view(m,'重飛按鈕|Go-around switches|復行スイッチ',(0,.623,.211),(0,.605,-.064),54)
    elif k=='cbj909':
        gear_handle(m,.191,.833,-.66)
    else:
        gear_handle(m,.18,.722,-.704)
        if k.startswith('atr'):
            view(m,'螺旋槳煞車|Propeller brake|プロペラブレーキ',
                 (.143,1.26,.081),(.086,1.584,-.014),58)
            view(m,'副翼配平|Aileron trim|エルロントリム',(-.068,.795,.245),(-.075,.464,.119),49)
        if k=='dh8c':
            m['suite']='DHC-8 classic ADI / HSI'
        if k in SAAB or k=='f50':
            m['deck']={'sf34':'340B','sb20':'2000','f50':'F50'}[k]
        if k=='f50':
            # Folded reference cards move with the yoke rather than floating over it.
            for j in m['rig']:
                if j['channel']!='ailerons':continue
                x,y,z=j['pv']
                card=Parts()
                card.pad('ivory',(x,y-.054,z+.061),(.117,.158,.004),.005)
                card.pad('grey',(x,y+.022,z+.065),(.062,.014,.01),.003)
                for i in range(12):
                    card.box('charcoal',(x-.007,y+.005-.01*i,z+.064),
                             (.083 if i%4 else .053,.0015,.001))
                start=len(m['meshes'])
                add(m,card,'Checklists '+j['id'])
                for e in m['meshes'][start:]:e['joint']=j['id']
        view(m,'槳距與動力桿|Propeller and power|プロペラと出力レバー',
             (.149,.891,.132),(.01,.559,-.079),56)
    view(m,'起落架手柄|Landing gear|脚レバー',(.21,.867,-.39),(.198,.765,-.715),64)
    view(m,'主儀表|Flight instruments|主計器',(0,.885,.034),(0,.791,-.716),76)
    pedals(m,k)
    rocker(m,k)
