"""C909 freighter. Retain the ARJ flight deck, replace the passenger module."""
from math import radians, sqrt
import json
from airliner_interiors import Airliner, Parts, ROOT
import deck_regional
from thrust_narrow import fit

def build():
    o=Airliner('c909')
    o.derivative='c909f'
    head=deck_regional.build(o,'c909')
    # Front of the entry at SD160. Freight leaf from SD294 to SD427.
    start=2.52
    a=start+(294-160)*.0254
    b=a+133*.0254
    sill=2.0066
    end=21.28
    def side(y):
        return 1.57*sqrt(1-((y-.43)/1.776)**2)
    def wall(p,sign,l,r,low,high,m):
        rows=[]
        for i in range(33):
            y=low+(high-low)*i/32
            x=sign*side(y)
            rows.append([(x,y,l),(x,y,r),(x+sign*.046,y,r),(x+sign*.046,y,l)])
        p.loft(m,rows)
    liner=Parts()
    for sign in (-1,1):
        for l,r,y in [(start,a,0),(a,b,sill+.0004),(b,end,0)] if sign<0 else [(start,end,0)]:
            wall(liner,sign,l,r,y,2.084,'liner')
        for i in range(24):
            z=3.1+i*.776
            if a-.05<z<b+.05 and sign<0:continue
            for j in range(12):
                y=.06+j*.158
                liner.rod('grey',(sign*side(y),y,z),(sign*side(y+.158),y+.158,z),.009,8)
        for i in range(10):
            z=3.57+i*1.789
            liner.pad('alloy',(sign*.356,2.062,z),(.179,.027,1.292),.012,1)
            liner.pad('lamp',(sign*.356,2.044,z),(.127,.013,1.143),.012,1)
    liner.box('shell',(0,2.112,(start+end)/2),(1.31,.056,end-start))
    liner.box('slate',(0,-.042,(start+end)/2),(3.09,.08,end-start))
    for z in [start,end,3.792]:
        liner.loft('edge',[[(-side(y),y,z),(side(y),y,z),(side(y),y,z+.044),(-side(y),y,z+.044)]
                            for y in [i*.065 for i in range(33)]])
    o.save(liner,'CCF pressure liner and barrier')
    door=Parts()
    # Keep the thin seal in the same moving group as the leaf. Use
    # sub-millimetre reveals so the closed perimeter does not leak sky.
    wall(door,-1,a+.0005,b-.0005,.0005,sill-.0004,'pearl')
    for z in (a+.001,b-.014):
        for j in range(32):
            y=.012+j*.062
            door.rod('rubber',(-side(y)+.005,y,z+.0065),(-side(y+.062)+.005,y+.062,z+.0065),.006,8)
    for y in (.002,sill-.018):
        door.box('rubber',(-side(y+.008)+.003,y+.008,(a+b)/2),(.011,.016,b-a-.028))
    for i in range(10):
        z=a+.128+i*(b-a-.256)/9
        for j in range(12):
            y=.083+j*.149
            door.rod('alloy',(-side(y)+.023,y,z),(-side(y+.149)+.023,y+.149,z),.021,8)
        door.box('slate',(-side(.074)+.023,.074,z),(.065,.095,.134))
    for y in [.19,.946,1.73]:
        door.box('zinc',(-side(y)+.055,y,(a+b)/2),(.034,.041,b-a-.11))
    o.joint(door,'Main deck electric cargo door','main_cargo',[-side(sill)-.097,sill,0],[0,0,1],-radians(132))
    a1=Parts()
    # 9g partition, one courier station, lavatory and galley case.
    for x in [-.605,.605]:
        a1.box('alloy',(x,.965,3.853),(.063,1.908,.064))
        for y in (.314,.964,1.615):
            a1.box('grey',(x,y,3.88),(1.161,.045,.023))
    a1.pad('shell',(-.862,.891,3.032),(.593,1.772,.854),.069,1)
    a1.pad('bay',(-.559,1.168,3.04),(.02,.571,.652),.028,0)
    for y in (.843,1.51):
        a1.rod('chrome',(-.527,y,2.778),(-.527,y,3.324),.015,10)
    a1.pad('navyseat',(.386,.981,3.713),(.445,.914,.085),.041)
    a1.pad('slate',(.386,.482,3.479),(.475,.096,.461),.039,1)
    for x in (.205,.567):
        a1.line('rubber',.018,(x,1.392,3.655),(.389,.567,3.428),(x,.55,3.558))
    a1.box('alloy',(.389,.568,3.401),(.087,.049,.019))
    a1.pad('shell',(1.06,.829,3.134),(.649,1.662,1.044),.11,1)
    a1.pad('bezel',(-1.366,1.122,b+.246),(.105,.29,.372),.025,0)
    for j in range(4):
        a1.pin(('green','amber','red','ivory')[j],-1.309,1.15,b+.11+.087*j,.024,.018,0)
    o.save(a1,'Courier station and sill switch panel')
    floor=Parts()
    for i in range(-3,4):
        x=i*.409
        floor.box('zinc',(x,.014,12.51),(.139,.031,17.29))
        for j in range(62):
            z=4.015+j*.278
            if a<z<b:
                floor.pin('alloy',x,.032,z,.047,.024,1)
                floor.pin('chrome',x,.056,z,.021,.013,1)
            else:floor.rod('alloy',(x-.052,.038,z),(x+.052,.038,z),.026,10)
        for z in (a,b,11.09):
            floor.box('ochre',(x,.065,z),(.129,.042,.079))
    for d in (-1,1):
        floor.box('ochre',(d*1.393,.011,12.521),(.042,.019,17.26))
    o.save(floor,'Transfer plates and longitudinal roller tracks')
    # Illustrative cutaway. Leave the forward transfer zone free.
    unit=Parts()
    unit.box('zinc',(0,.098,0),(2.714,.042,2.2))
    for sign in (-1,1):
        unit.loft('alloy',[[(sign*x,y,z) for z,x in ((-1.075,x),(1.075,x),(1.075,x-.031),(-1.075,x-.031))]
                             for x,y in ((1.328,.124),(1.328,1.236),(.784,1.837))])
        for z in (-1.062,1.062):
            unit.line('chrome',.02,(sign*1.338,.125,z),(sign*1.338,1.246,z),(sign*.791,1.858,z))
    unit.box('grey',(0,1.856,0),(1.585,.04,2.155))
    for z in (-1.049,1.049):
        unit.loft('navyseat',[[(-x,y,z),(x,y,z),(x,y,z+.013),(-x,y,z+.013)]
                              for x,y in ((1.292,.14),(1.292,1.22),(.76,1.828))])
        for i in range(-2,3):
            unit.box('brass',(i*.309,.977,z-.011),(.032,1.691,.012))
            unit.box('chrome',(i*.309,.41,z-.026),(.06,.129,.027))
    o.repeat(unit,'Contour unit and webbing',[12.4,14.701,17.002,19.303])
    for eye,target,fov in [
        ([0,1.38,4.124],[0,.978,10.21],76),([0,1.448,10.837],[0,1,4.07],78),
        ([1.25,1.04,7.61],[-1.44,1,7.61],83),([.071,1.523,5.84],[0,0,7.971],72),
        ([-.84,1.212,9.55],[0,.969,11.4],83),([-.34,1.352,2.751],[.33,.99,3.603],89)]:
        o.view(eye,target,fov)
    m=dict(format=2,id='c909f',airliner=True,freighter=True,units='m',width=o.s.width,height=2.084,
           layout='1',rows=1,pitch=0,seats=1,ports=[],extraLabels=[],rig=o.rig,meshes=o.meshes,views=o.views,
           displays=o.displays,**head)
    fit('c909',m)
    from deck549 import finish
    finish('c909f',m)
    return m

if __name__=='__main__':
    (ROOT/'models/interiors/c909f.json').write_bytes(json.dumps(build(),ensure_ascii=False,separators=(',',':')).encode())
