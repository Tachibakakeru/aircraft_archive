"""Rotor cockpit controls and grip-relative inspection views. See docs/deck555.md."""
from math import atan2, sin, cos, tau, hypot
import numpy as np

from airlift_equipment import unpack
from executive_interiors import Parts
from thrust_geometry import add
from deck550 import view

# Panel station in cockpit metres, lever drop, grip style, indication layout.
# Teaching fit, not a production drawing. Only retractable-wheel configurations.
GEAR = {
    'bell525': (.004,.705,-.438,.021,'flat','row'),
    'h160': (.094,.737,-.484,.022,'rim','triangle'),
    'h175': (.141,.741,-.478,.021,'rim','triangle'),
    'h215': (.111,.767,-.477,.026,'drum','row'),
    'heli': (.201,.695,-.481,.024,'drum','triangle'),
    'aw169': (.187,.644,-.499,.021,'flat','triangle'),
    'aw189': (.069,.718,-.516,.024,'rim','triangle'),
    's92': (.334,.587,-.481,.023,'drum','row')
}


def gear(k,m):
    x,y,z,d,grip,layout=GEAR[k]
    a,b=Parts(),Parts()
    stem=d*1.92
    a.pad('charcoal',(x,y+.015,z-.027),(.06,.134,.054),.005)
    a.pad('ink',(x,y,z+.001),(.014,d*2+.018,.004),.003)
    for s in (-1,1):
        a.box('ivory',(x+.018,y+d*s,z+.003),(.01,.002,.002))
        a.pin('chrome',x-.021,y+(d+.011)*s,z+.001,.0025,.002)
    p=(x,y,z+.013)
    v,u=y-d,p[2]+stem
    a.pin('bezel',x,y,z+.002,.01,.008)
    b.rod('chrome',p,(x,v,u),.005)
    if grip=='flat':
        b.pad('bezel',(x,v,u),(.032,.028,.028),.006)
        b.box('ivory',(x,v,u+.014),(.021,.005,.001))
    else:
        b.pin('bezel',x-.016,v,u,.016,.032,0)
        for i in (-1,0,1):
            b.pin('rubber',x+.008*i-.002,v,u,.017,.004,0)
        for s in (-1,1):
            b.pin('ivory' if grip=='rim' else 'alloy',x+s*.016,v,u,.011,.002*s,0)
            b.pin('ink',x+s*.018,v,u,.004,.002*s,0)
    pts=[(x+i*.017,y+.055+(.014 if i==0 and layout=='triangle' else 0),z+.005) for i in (0,-1,1)]
    for xx,yy,zz in pts:a.pad('ink',(xx,yy,zz-.003),(.015,.012,.005),.002)
    add(m,a,'Gear indicator sockets')
    add(m,b,'Gear selector','gear',p,-2*atan2(d,stem))
    m.update(gearGroups551=3,lamps554=True,gearTransit='amber')
    for phase,col in [('down','green'),('transit',m['gearTransit'])]:
        a=Parts()
        for pt in pts:a.box(col,pt,(.011,.006,.004))
        add(m,a,'Undercarriage '+phase+' lamps')
    view(m,'起落架手柄|Gear lever|脚レバー',(x+.07,y+.045,z+.218),(x,y+.006,z+.032),57)


def grip(k,m,j):
    # Axis and shoulder stations from rotor_md.py and rotor_rob.py.
    x,y,z=j['pv']
    md=k.startswith('md')
    slope=.154/.439 if md else .056/.385
    c=1/hypot(1,slope)
    r=.020 if md else .0215
    if j['id']=='Instructor collective':r=.019
    lo,hi=(.249,.391) if md else ((.208,.354) if k=='r66' else (.210,.353))
    start,end=(.253,.385) if md else (.225,.337)
    def point(t,q):
        return x+r*cos(q),y+slope*t+r*c*sin(q),z-t+r*c*slope*sin(q)
    a=Parts()
    mat='robUmber' if k=='r66' else 'rubber'
    a.rod(mat,(x,y+slope*lo,z-lo),(x,y+slope*hi,z-hi),r-.00085,24)
    for i in range(16):
        q=i*tau/16
        mat='ivory' if i==3 else ('robUmber' if k=='r66' else 'rubber')
        a.rod(mat,point(start,q),point(end,q),.00116,8)
    for t in (start,end):
        a.line('alloy',.0011,*[point(t,q) for q in np.linspace(0,tau,25)])
    add(m,a,'Twist throttle '+j['id'],'power',(x,y,z),1.64,(0,slope*c,-c),parent=j['id'])


def vertices(m,j):
    return np.vstack([unpack(e)[0] for e in m['meshes'] if e.get('joint')==j['id']])


def finish(k,m):
    if m.get('deck550'):return
    m.update(deck555=True,focus555=len(m['views']))
    def pilot(ch):
        return max((j for j in m['rig'] if j['channel']==ch),key=lambda j:j['pv'][0])
    stick=pilot('ailerons')
    tbar=stick['id']=='Teeter bar'
    v=vertices(m,stick)
    if tbar:v=v[v[:,0]>.19]
    x,y,z=v[v[:,1]>v[:,1].max()-.047].mean(0)
    side=-1 if k=='h130' else 1
    words='週期桿|Cyclic|サイクリック'
    if tbar:words='T 形週期桿|T-bar cyclic|T 字操縦桿'
    if k=='bell525':words='側置週期桿|Cyclic sidestick|操縦サイドスティック'
    view(m,words,(x-.109*side,y+.14,z+.213),(x,y-.061,z),61)
    j=pilot('collective')
    v=vertices(m,j)
    x,y,z=v[v[:,2]<v[:,2].min()+.057].mean(0)
    if k=='bell525':
        view(m,'側置總距桿|Collective sidestick|コレクティブ・サイドスティック',
             (x+.169,y+.168,z+.154),(x,y-.023,z+.016),56)
    else:
        view(m,'總距桿|Collective lever|コレクティブ',
             (x+.16,y+.29,z+.189),(x,y+.025,z+.078),67)
    if tbar or k.startswith('md'):
        sx,sy,sz=min((a for a in m['rig'] if a['channel']=='collective'),key=lambda a:a['pv'][0])['pv']
        view(m,'左席旋轉油門|Left twist grip|左席スロットル',
             (sx+(.022 if k=='r66' else .116),sy+.333,sz-.302),(sx,sy+.115,sz-.298),62)
    pedals=[j for j in m['rig'] if j['channel']=='yaw' and j['pv'][0]*side>0]
    assert len(pedals)==2
    v=np.vstack([vertices(m,j) for j in pedals])
    x,y,z=v[v[:,1]>v[:,1].max()-.048].mean(0)
    # Clear the Ecureuil shaft in front of the seat and the H140 stick boot.
    distance=.285
    if k in ('h125','h130'):distance=.18
    elif k in ('h135','h140','h145'):distance=.225
    elif k.startswith('md'):distance=.23
    view(m,'反扭矩腳蹬|Anti-torque pedals|ラダーペダル',
         (x,y+.141,z+distance),(x,y-.033,z),90 if distance==.18 else 83)
    if k in GEAR:gear(k,m)
    if tbar or k.startswith('md'):
        for j in list(m['rig']):
            if j['channel']=='collective':grip(k,m,j)
