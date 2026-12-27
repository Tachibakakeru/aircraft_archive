"""CR929 public exhibition mock-up and a separate non-specification C939 exhibit."""
from math import pi, cos, sin
from executive_interiors import Parts, PALETTE, arc
from arc_jet import row, strip, porthole, keys, X, Y, Z, SIDES

PALETTE.update(zhPearl=(.82,.82,.91),zhCloud=(.45,.48,.63),zhWool=(.18,.174,.195),
               zhSlate=(.082,.098,.145),zhNight=(.031,.038,.08),zhPiping=(.64,.54,.411),
               zhInk=(.012,.029,.078),zhIce=(.098,.387,.641))


def study(o):
    # No claimed dimensions or passenger/flight instruments. Open frames on
    # a museum plinth instead of assigning another model's certified interior.
    base=Parts()
    base.pad('zhInk',(0,-.086,1.92),(7.31,.164,9.68),.46,1,.061)
    for i in range(-8,9):
        base.box('zhIce',(i*.412,.004,1.916),(.006,.007,9.11))
    for i in range(-11,12):
        base.box('zhIce',(0,.004,1.915+.409*i),(6.65,.007,.006))
    for s in SIDES:
        base.rod('cyan',(s*3.36,.008,-2.56),(s*3.36,.008,6.42),.011)
    o.save(base,'Cabin gallery platform')
    for s in SIDES:
        nose=Parts()
        for y,w,z in ((.74,1.441,-1.148),(1.73,1.362,-.604)):
            nose.line('cyan',.014,(0,y,z-.29),(s*.779,y,z-.226),(s*w,y,z),(s*1.809,y,.546))
        for x,z in ((.02,-1.438),(.775,-1.369),(1.441,-1.148),(1.809,.546)):
            nose.rod('zhIce',(s*x,.74,z),(s*x*.954,1.73,z+.551 if x<1.8 else z),.019)
        for a in (0,.092):
            nose.line('zhCloud',.011,(s*.085,.805+a,-1.064),(s*1.03,.805+a,-.975),(s*1.47,.805+a,-.472))
        for z in (-.93,-.454):
            nose.rod('zhIce',(s*1.37,.011,z),(s*1.37,.79,z),.008)
        # Interrupted outlines denote positions only.
        for h in (.38,.445):
            for x in (.637,1.043):
                nose.rod('cream',(s*x,h,-.087),(s*x,h,.39),.008)
        for x in (.637,1.043):
            nose.rod('cream',(s*x,.43,.399),(s*x,1.112,.526),.011)
        nose.rod('cream',(s*.637,1.112,.526),(s*1.043,1.112,.526),.011)
        o.save(nose,'Flight instruments reference envelope '+str(s))
        frames=Parts()
        for i,z in enumerate([1.61,2.967,4.324,5.681]):
            pts=[(s*(2.169*cos(j*pi/40)+.09),.45+1.96*sin(j*pi/40),z) for j in range(21)]
            frames.line('cyan' if i in (0,3) else 'zhIce',.017,(s*2.259,.021,z),*pts)
            for x,y in ((2.259,.45),(2.115,1.158),(1.745,1.716),(.09,2.41)):
                frames.pin('zhCloud',x*s,y,z-.024,.036,.048)
        for x,y in [(2.259,.45),(1.745,1.716),(.09,2.41)]:
            frames.rod('zhCloud',(x*s,y,1.606),(x*s,y,5.685),.012)
        o.joint(frames,'Cabin study frame '+str(s),'light',(0,.01,1.61),Y,0,[s*.7,.07,0])
    deck=Parts()
    for s in SIDES:
        for x in (.712,1.269):
            deck.rod('amber',(x*s,.016,1.449),(x*s,.016,5.909),.009)
            for i in range(9):
                deck.box('zhPiping',((x+.047)*s,.015,1.599+i*.521),(.071,.011,.015))
    o.save(deck,'Cabin twin path markings')
    for eye,target,angle in [
        ((0,1.419,1.304),(0,.936,-.84),74),((-.817,1.221,.254),(-.563,1.013,-1.008),77),
        ((.777,1.39,.652),(-.653,1.047,-.853),70),((3.458,2.185,-1.502),(.281,.922,-.3),57),
        ((0,4.159,.541),(0,.141,-.494),63),((.172,1.152,.691),(0,1.019,5.163),75),
        ((-.98,1.198,5.873),(-.355,.978,1.79),69),((.989,.475,1.347),(.98,.726,5.612),73),
        ((1.409,.527,3.467),(-1.806,1.377,4.327),71),((3.479,3.926,6.943),(0,.691,2.591),64)]:
        o.view(eye,target,angle)
    return dict(gallery=True,study=['構想展廊 · 未公布內裝，線框僅示意分區',
                'Concept gallery · Zoning only, interior unpublished','構想展示 · 内装未公表、区画のみのイメージ'],
                suite='C939 · Concept',deck='Study',engines=0,width=None,height=None,seats=0,
                labels=[['前艙輪廓','Front study','前方輪郭'],['左席區','Left zone','左側'],['右席區','Right zone','右側'],
                        ['側面概念','Side study','側面'],['平面示意','Plan study','平面'],['後艙分區','Rear zones','後方区画'],
                        ['往前看','Looking forward','前方を見る'],['雙通道概念','Twin paths','二つの通路'],
                        ['剖面線框','Section frame','断面線'],['全展廊','Full exhibit','展示全景']])


def mockup(o):
    c=Parts()
    c.box('zhWool',(0,-.036,.05),(3.052,.071,3.32))
    c.box('zhPearl',(0,.986,1.677),(3.09,2.05,.059))
    c.box('zhPearl',(0,2.015,.103),(3.088,.069,3.171))
    c.pad('zhSlate',(0,.995,1.624),(.682,1.95,.036),.046)
    c.pad('zhPearl',(0,.98,1.588),(.631,1.847,.052),.043)
    c.box('zhPearl',(0,.494,-1.581),(3.09,1.069,.053))
    c.box('zhPearl',(0,1.927,-1.411),(3.074,.196,.112))
    c.rod('silk',(0,1.069,-1.552),(0,1.864,-1.368),.058)
    for s in SIDES:
        c.box('zhPearl',(1.516*s,.469,.021),(.082,.936,3.241))
        c.pad('zhPearl',(1.514*s,1.465,1.056),(.172,1.213,1.355),.08,0)
        c.pad('zhPearl',(1.459*s,1.894,-.408),(.326,.289,2.04),.121)
        c.rod('shell',(1.446*s,1.068,-1.523),(1.285*s,1.876,-1.412),.13)
        c.rod('bay',(1.372*s,1.05,-1.527),(1.273*s,1.777,-1.401),.04)
        c.rod('zhSlate',(1.457*s,.939,.595),(1.457*s,1.061,-1.55),.062)
        c.pad('silk',(s*1.229,.399,-.241),(.527,.79,1.724),.054,1)
        c.pad('zhSlate',(s*1.227,.809,-.235),(.52,.048,1.657),.054,1)
        c.pad('bezel',(s*1.248,.978,-.765),(.28,.027,.36),.019,1)
        for i in range(6):
            c.box('zhIce',(s*1.246,.995,-.874+.036*i),(.203 if i%2 else .121,.006,.011))
        for i in range(4):
            c.pad('rubber',(s*1.182,.848+.016*i,-.125),(.18-.024*i,.015,.18-.024*i),.027,1)
        joy=Parts()
        joy.line('charcoal',.019,(s*1.182,.919,-.125),(s*1.182,.98,-.135),(s*1.162,1.019,-.145))
        joy.pad('ebony',(s*1.159,1.029,-.145),(.073,.047,.066),.018)
        joy.pin('red',s*1.143,1.034,-.112,.011,.009)
        o.joint(joy,'Side stick '+str(s),'ailerons',(s*1.182,.917,-.125),Z,-.288)
        o.rig[-1]['pitch']=.26
        for j in SIDES:
            pedal=Parts()
            pedal.pad('ash',(s*.624+j*.106,.272,-.646),(.129,.218,.045),.037)
            for i in range(6):pedal.box('edge',(s*.624+j*.106,.213+.025*i,-.621),(.098,.009,.007))
            o.joint(pedal,'Toe '+str(s)+' '+str(j),'rudder',(s*.624+j*.106,.174,-.646),X,-j*.251,[0,0,-.033*j])
        o.seat(c,s*.628,.355,.473,1,'zhWool',True)
        o.seat(c,s*.839,1.167,.474,1,'suede',True)
        c.pad('silk',(s*1.267,.365,1.243),(.28,.669,.568),.044,1)
        c.pad('ebony',(s*1.267,.711,1.243),(.235,.028,.51),.043,1)
    o.save(c,'Zhuhai crew and observer consoles')
    a=Parts()
    a.pad('zhSlate',(0,.684,-1.164),(2.316,.66,.4),.09)
    a.pad('charcoal',(0,1.067,-1.164),(2.475,.122,.593),.058,1)
    a.pad('bezel',(0,1.14,-1.124),(2.51,.032,.578),.07,1)
    for n,x in enumerate([-.884,-.519,0,.519,.884]):
        w=.413 if not x else .311
        o.display(a,('pfd','nav','eng','nav','pfd')[n],x,.846,-.933,w,.212)
        for i in range(8):a.box('alloy',(x+(i-3.5)*.032,.701,-.931),(.019,.011,.007))
    for s in SIDES:
        for y in (.795,.883):a.pin('alloy',s*.291,y,-.966,.034,.036)
    for i in range(24):
        x=(i-11.5)*.09
        a.box('zhSlate' if abs(x)>.691 else 'suede',(x,1.066,-.863),(.088,.087,.019))
        if i%3==0:
            a.box('bezel',(x,1.081,-.847),(.061,.027,.017))
            for j in range(4):a.box('cream',(x+.012*(j-1.5),1.08,-.836),(.006,.009,.01))
        a.pin('zhPiping',x,1.044,-.851,.016,.027)
    for s in SIDES:
        a.pad('zhSlate',(s*.639,.342,-1.134),(.76,.46,.415),.04)
        a.pad('charcoal',(s*.655,.245,-.903),(.444,.268,.041),.033)
        for j in range(8):
            a.box('fog',(s*.663,.184+.019*j,-.88),(.331,.005,.012))
        a.pad('zhSlate',(s*1.263,.758,-1.189),(.231,.585,.399),.035)
        a.box('zhNight',(s*1.324,.888,-.976),(.065,.079,.059))
        a.pin('edge',s*1.324,.89,-.945,.023,.031)
        a.pad('silk',(s*1.265,.925,-.772),(.421,.063,.516),.021,1)
    o.save(a,'Flight instruments mock-up')
    a=Parts()
    a.pad('zhSlate',(0,.297,-.067),(.55,.594,1.53),.052,1)
    a.pad('bay',(0,.601,-.16),(.516,.016,1.301),.01,1)
    for s in SIDES:
        a.box('bezel',(s*.147,.628,-.572),(.258,.046,.392))
        for i in range(7):keys(a,.144*s-.099,.659,-.72+i*.046,8,.029)
        a.box('ink',(s*.049,.619,-.18),(.031,.025,.282))
        for i in range(8):a.box('shell',(s*.084,.62,-.314+i*.036),(.022,.007,.008))
        for i in range(5):keys(a,.13*s-.093,.617,.147+i*.044,7,.03)
    for x,ch,h in [(0,'power',.196),(-.186,'spoilers',.115),(.182,'flaps',.13)]:
        d=Parts()
        for u in ([-.047,.047] if not x else [x]):
            d.pad('ebony',(u,.664+h/2,-.178),(.023,h,.054),.01)
            d.pin('silk',u-.04,.671+h,-.178,.032,.08,0)
            d.pin('zhWool',u-.033,.679+h,-.178,.028,.065,0)
            for sign in SIDES:
                d.pin('zhSlate',u+.04*sign,.671+h,-.178,.016,sign*.002,0)
                d.pin('chrome',u+.042*sign,.671+h,-.178,.006,sign*.001,0)
            d.box('chrome',(u,.697+h,-.155),(.054,.011,.024))
        o.joint(d,'Pedestal '+ch,ch,(x,.66,-.178),X,-.661 if not x else .652)
    o.save(a,'Pedestal keys')
    a=Parts()
    a.pad('zhSlate',(0,1.886,-.396),(1.022,.14,1.71),.041,1)
    for i in range(6):
        x=(i-2.5)*.158
        a.pad('charcoal',(x,1.809,-.445),(.151,.019,1.378),.011,1)
        for j in range(11):
            z=-1.076+.122*j
            keys(a,x-.054,1.788,z,4,.035,True)
            if (i+j)%3:a.pin('fog',x,1.747,z+.044,.016,.053,1)
            else:a.box('red',(x,1.784,z+.05),(.056,.013,.036))
    for i,ch in enumerate(('display','light','gear','cabin_doors','trim')):
        x=(i-2)*.16
        a.box('bezel',(x,1.792,.318),(.127,.036,.105))
        v=Parts()
        v.pin('cream' if i else 'red',x,1.73,.311,.024,.026,1)
        o.joint(v,'Mock-up '+ch,ch,(x,1.769,.311),Y,.47,[0,-.012,0])
    o.save(a,'Mock-up overhead')

def chair(c,x,first,mid):
    w=.638 if first else .58 if mid else .492
    back=.181
    for s in SIDES:
        c.rod('grey',(x+s*w*.33,.01,.114),(x+s*w*.33,.388,-.126),.019)
        c.box('alloy',(x+s*w*.33,.021,0),(.042,.04,.468))
    c.pad('zhSlate',(x,.343,0),(w,.103,.497),.033,1)
    c.pad('zhCloud',(x,.422,-.025),(w-.02,.119,.488),.066,1,.033)
    c.pad('zhPearl',(x,.814,back+.053),(w,.823,.118),.097,2,.028)
    c.pad('zhCloud',(x,.812,back-.01),(w*.97,.769,.136),.094,2,.038)
    c.pad('zhCloud',(x,1.149,back-.057),(w*.893,.244,.105),.067,2,.044)
    c.pad('silk',(x,1.189,back-.116),(w*.665,.173,.028),.034)
    c.pad('bezel',(x,.947,back+.128),(w*.842,.272,.022),.022)
    c.pad('zhIce',(x,.949,back+.142),(w*.783,.23,.011),.013)
    c.pad('zhPearl',(x,.636,back+.141),(w*.83,.278,.021),.017)
    c.box('grey',(x,.77,back+.161),(.054,.022,.013))
    for s in SIDES:
        c.pad('zhPearl',(x+s*w*.482,.574,-.026),(.044,.23,.411),.033,0)
        c.pad('zhNight',(x+s*w*.482,.69,-.026),(.053,.033,.398),.015,0)
        c.rod('zhSlate',(x+s*w*.41,.496,-.075),(x+s*.021,.487,-.195),.013)
    c.box('alloy',(x,.491,-.195),(.06,.018,.047))
    if first:
        c.pad('ivory',(x,.619,.625),(1.034,1.254,.098),.101)
        c.pad('zhSlate',(x,.696,.546),(.952,1.023,.079),.073)
        c.pad('zhNight',(x+.463,.657,-.206),(.278,1.293,1.559),.078,0,.023)
        c.pad('zhPiping',(x+.406,.706,-.28),(.31,.093,1.161),.056,1)
        c.pad('zhPearl',(x-.414,.739,.046),(.097,1.136,1.053),.089,0)
        c.box('cream',(x+.304,1.159,-.156),(.041,.015,.682))
        c.pad('silk',(x+.12,.632,-.022),(.302,.262,.105),.083,2,.031)
    elif mid:
        c.pad('silk',(x,.59,-.008),(.253,.189,.122),.069,2,.031)


def cabin(o):
    shell=Parts()
    end=15.11
    start=1.845
    z=(end+start)/2
    span=end-start
    half=2.754
    shell.box('zhCloud',(0,-.061,z),(5.56,.116,span))
    shell.box('zhPearl',(0,1.31,start),(5.59,2.64,.069))
    shell.box('zhPearl',(0,1.31,end),(5.59,2.64,.069))
    for side in SIDES:
        strip(shell,'zhPearl',0,side*half,2.561,start,end,.808)
        x=half*side
        for y,h in ((.389,.784),(1.658,.544)):
            shell.box('zhPearl',(x+.016*side,y,z),(.034,h,span))
        shell.rod('lamp',(1.49*side,2.402,start),(1.49*side,2.402,end),.019)
        shell.rod('cream',(side*2.541,1.596,start),(side*2.541,1.596,end),.019)
        shell.box('zhWool',(x-.047*side,.144,z),(.118,.29,span))
        shell.box('zhNight',(1.357*side,.002,z),(.554,.006,span))
    for j in range(15):
        shell.pad('silk',(0,2.493,2.473+j*.816),(1.106,.081,.78),.071,1)
        shell.box('lamp',(0,2.45,2.473+j*.816),(.42,.009,.021))
    # Forward kitchen bank with separate oven windows, catches and drawers.
    for i in range(8):
        x=(i-3.5)*.658
        for y in (.619,1.653):
            shell.pad('silk',(x,y,2.132),(.637,.988,.508),.036)
            shell.pad('edge',(x,y+.067,2.399),(.573,.754,.026),.026)
            shell.pad('zhSlate' if i%3 else 'bone',(x,y+.031,2.427),(.54,.55,.026),.02)
            shell.box('chrome',(x-.218,y+.015,2.447),(.033,.311,.043))
            for sign in SIDES:
                shell.pin('zhSlate',x-.22,y+.015+sign*.139,2.439,.028,.017)
            if i in (1,2,5,6):
                shell.box('zhNight',(x+.008,y+.085,2.443),(.316,.239,.012))
                for dy in (-.065,.013):
                    shell.box('zhWool',(x+.008,y+.085+dy,2.45),(.301,.009,.002))
                for j in range(6):
                    shell.box('zhSlate',(x+.001,y-.135+j*.014,2.442),(.263,.006,.005))
            shell.pin('red' if i%2 else 'green',x-.204,y+.377,2.417,.021,.011)
    shell.pad('zhNight',(0,1.129,2.169),(5.378,.07,.679),.029,1)
    o.save(shell,'Cabin curved crown and galley')
    b=Parts()
    for side in SIDES:
        porthole(b,'zhPearl',half*side,1.083,0,span/16,.306,.469,.135)
        b.pad('zhPearl',(2.202*side,1.965,0),(1.09,.576,.823),.22,2,.026)
        b.pad('silk',(1.704*side,1.976,0),(.118,.39,.819),.082,0)
        b.pad('lamp',(1.639*side,1.952,0),(.015,.021,.247),.008,0)
        for i in range(3):
            b.pin('zhCloud',2.14*side,1.647,.159*(i-1),.037,.041,1)
            b.pin('lamp',2.264*side,1.648,.159*(i-1),.024,.04,1)
    row(o,b,'Cabin light channel and reveals',[start+(j+.5)*span/16 for j in range(16)])
    for name,loc,zs in [
        ('suite',[-2.27,-.592,.539,1.936],[4.021,5.922]),
        ('club',[-2.42,-1.806,-.629,0,.629,1.806,2.42],[7.526,8.592,9.658]),
        ('economy',[-2.438,-1.927,-1.416,-.511,0,.511,1.416,1.927,2.438],[11.337,12.143,12.949,13.755])]:
        a=Parts()
        for x in loc:chair(a,x,name=='suite',name=='club')
        row(o,a,'Cabin '+name,zs)
    for side in SIDES:
        a=Parts()
        for i in range(4):
            a.pad('zhPearl',(side*.512,2.169,11.341+.818*i),(.971,.468,.812),.167)
            a.pad('fog',(side*.997,2.16,11.341+.818*i),(.041,.023,.195),.009)
        o.save(a,'Cabin centre bins '+str(side))
    for v in [
        ((-.605,1.319,.303),(-.422,.835,-.838),81),((0,1.351,.704),(0,.809,-.868),79),
        ((.657,1.283,.264),(1.079,.855,-.177),67),((0,1.196,.354),(0,.591,-.164),56),
        ((.02,1.167,.456),(0,1.83,-.45),79),((-.168,1.62,2.922),(.032,1.082,6.897),75),
        ((-1.293,1.49,4.953),(-.601,.887,5.916),65),((1.232,1.347,6.969),(-.058,1.013,8.747),68),
        ((1.023,1.32,10.558),(1.022,1.037,14.79),73),((2.312,1.138,11.887),(2.752,1.055,12.191),64),
        ((-1.33,1.242,3.945),(-.873,1.185,2.267),76),((0,1.379,-.403),(.377,.987,1.261),79)]:
        o.view(*v)


def build(o,k):
    if k=='c939':
        return study(o)
    mockup(o)
    cabin(o)
    o.view((-.66,1.28,.26),(-1.15,.905,-.164),67)
    o.view((.047,1.214,-.16),(.152,1.762,.294),58)
    return dict(study=['2018 珠海 CR929 展示樣機 · 機內示意','2018 Zhuhai CR929 mock-up · Study','2018年 珠海 CR929 展示模型・イメージ'],
                suite='CR929 · 2018',deck='Zhuhai',engines=2,width=5.51,height=2.56,seats=69,
                labels=[['左座','Left seat','左席'],['主儀表板','Main panel','主計器盤'],['右側桿','Right sidestick','右サイドスティック'],
                        ['推力台','Thrust','推力レバー'],['頂板','Overhead','天井パネル'],['頭等艙','First class','ファースト'],
                        ['單座隔間','Suite','個室'],['商務艙','Business','ビジネス'],['經濟艙','Economy','エコノミー'],['舷窗','Window','窓際'],
                        ['前廚房','Galley','ギャレー'],['觀察員席','Observers','後方席'],
                        ['左側桿','Left sidestick','左サイドスティック'],['艙門示範開關','Door demonstrator','ドア操作の展示']])
