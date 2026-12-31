"""Civil conversions, coordinates in twelfths of aircraft length. Donor snapshots are site v538."""
from pathlib import Path
from base64 import b64decode as dec,b64encode
from copy import deepcopy
import math,json,re,sys
import numpy as np
from scipy.spatial.transform import Rotation
from packed_geometry import prune_quantized_faces
D=Path('data')
M=Path('models')
profiles=json.loads(Path(__file__).with_name('civil539.json').read_bytes())
def tr(zh,en,ja):return dict(zh=zh,en=en,ja=ja)
def enc(a):return b64encode(a.tobytes()).decode()
def P(e):return np.frombuffer(dec(e['q']),'<u2').reshape(-1,3)*e['qs']+e['qo']
def I(e):return np.frombuffer(dec(e['i']),'<u%d'%e['iw']).reshape(-1,3)
def pack(e,p,i=None):
    lo=p.min(0); d=np.maximum(np.ptp(p,axis=0),1e-9)/65535
    e.update(qo=lo.tolist(),qs=d.tolist(),q=enc(np.rint((p-lo)/d).astype('<u2')))
    if i is not None:
        w=2 if len(p)<65536 else 4
        e.update(i=enc(np.array(i,dtype='<u%d'%w)),iw=w)
    return e
def mesh(dst,n,p,i,c):
    dst.append(pack(dict(name=n,c=[*c[:3],1],t=False),np.asarray(p,float),i))
def box(dst,n,o,size,c):
    mesh(dst,n,np.array(o)+np.array(size)*np.array([[x,y,z] for x in [-.5,.5] for y in [-.5,.5] for z in [-.5,.5]]),
         [[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]],c)
def strip(dst,n,rings,c,cap=False):
    N=len(rings[0]);J=N*len(rings);faces=[]
    for j in range(0,J-N,N):
        for h in range(N):
            a=j+h;b=j+(h+1)%N
            faces.extend([[a,b,b+N],[a,b+N,a+N]])
    if cap:
        for h in range(1,N-1):faces.extend([[0,h+1,h],[J-N,J-N+h,J-N+h+1]])
    mesh(dst,n,np.vstack(rings),faces,c)
def oval(dst,n,center,size,c,axis=0):
    t=np.arange(40)*math.tau/40
    order=[(i-axis)%3 for i in range(3)]
    a=[np.stack([np.full_like(t,x),np.cos(t)*r,np.sin(t)*r],1)[:,order]*size+center for x,r in [(-1,.001),(-.96,.4),(-.8,.72),(-.5,.94),(0,1),(.5,.94),(.8,.72),(.96,.4),(1,.001)]]
    strip(dst,n,a,c,True)
ink=[.025,.048,.082]; alu=[.46,.55,.59];white=[.81,.87,.92];gold=[.9,.53,.06]
def allgroups(m):
    for part,g in m['parts'].items():yield part,g,None
    for s in m['surfaces']:yield s['part'],s['e'],s
def bounds(m,predicate=lambda part,e:True):
    a=np.vstack([P(e) for part,g,s in allgroups(m) for e in g if predicate(part,e)])
    return a.min(0),a.max(0)
def transform(m,func):
    for part,g,s in allgroups(m):
        def f(p):return func(part,p,s)
        if s:
            o=np.array(s['pv']);v=f(o[None])[0]
            for key in ('ax','travel'):
                if key in s:
                    r=f((o+np.array(s[key])*.0001)[None])[0]-v
                    s[key]=(r/(np.linalg.norm(r) if key=='ax' else .0001)).tolist()
            s['pv']=v.tolist()
        for e in g:
            if 'slide' in e:e['slide']=(f((o+e['slide'])[None])[0]-v).tolist()
            pack(e,f(P(e)))
    for k,v in m['anchors'].items():m['anchors'][k]=func(k,np.array(v,float)[None],None)[0].tolist()
def joint(m,k,part,channel,o,ax,angle,label=None,**kw):
    if label and not any(t['id']==channel for t in m['controls']):
        m['controls'].append(dict(id=channel,label=label,min=0,max=1,step=.01))
    g=[];m['surfaces'].append(dict(id=k,part=part,channel=channel,pv=list(o),ax=list(ax),angle=angle,e=g,**kw))
    return g
def blades(m,key,count):
    surf=m['surfaces'];root=next(s for s in surf if s['id']==key)
    direct=[s for s in surf if s.get('parent')==key]
    if len(direct)==count:return
    def chain(q):
        yield q
        for s in surf:
            if s.get('parent')==q['id']:yield from chain(s)
    pattern=list(chain(direct[0]))
    omit={s['id'] for q in direct for s in chain(q)}
    repl=[]
    for i in range(count):
        rot=Rotation.from_rotvec(np.array(root['ax'])*math.tau*i/count)
        for s in deepcopy(pattern):
            s['id']=s['id']+'b'+str(i)
            if s['parent']!=key:s['parent']+='b'+str(i)
            def turn(x):return rot.apply(np.asarray(x)-root['pv'])+root['pv']
            s['pv']=turn(s['pv']).tolist();s['ax']=rot.apply(s['ax']).tolist()
            for e in s['e']:pack(e,turn(P(e)))
            repl.append(s)
    m['surfaces']=[s for s in surf if s['id'] not in omit]+repl
def splitpane(g,door,e,planes):
    """Cut triangle soup into a moving doubly curved door and surrounding skin."""
    p=P(e);t=I(e)
    inside=np.ones(len(t),bool);outside=~inside
    for axis,k,sign in planes:
        d=sign*(p[:,axis]-k)
        if d.max()<=0:return False
        inside&=np.all(d[t]>=0,axis=1);outside|=np.all(d[t]<=0,axis=1)
    if outside.all():return False
    carry=list(p[t[inside&~outside]]);fixed=list(p[t[outside]])
    def fan(poly,dest):
        for j in range(1,len(poly)-1):dest.append([poly[0],poly[j],poly[j+1]])
    for tri in p[t[~(inside|outside)]]:
        poly=list(tri)
        for axis,k,sign in planes:
            if not poly:break
            a=[];b=[]
            for u,v in zip(poly[-1:]+poly[:-1],poly):
                du=sign*(u[axis]-k);dv=sign*(v[axis]-k)
                if (du>=0)!=(dv>=0):
                    w=u+du/(du-dv)*(v-u);a.append(w);b.append(w)
                (a if dv>=0 else b).append(v)
            fan(b,fixed);poly=a
        fan(poly,carry)
    def add(h,name,tris):
        if not tris:return
        q,i=np.unique(np.round(np.asarray(tris).reshape(-1,3),7),axis=0,return_inverse=True)
        i=i.reshape(-1,3);a,b,c=q[i.T];i=i[np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-9]
        if len(i):mesh(h,name,q,i,e['c'])
    add(g,e['name'],fixed);add(door,'MCD outer skin',carry)
    return True
def freight(m,id,scale,col):
    body=m['parts']['fuselage']
    shells=[e for e in body if 'Pressure shell' in e['name']]
    a=np.vstack([P(e) for e in shells]);r=a[:,2].max()
    yc=(a[:,1].max()+a[:,1].min())/2
    width,height={'a320p2f':(3.58,2.15),'a321p2f':(3.58,2.15),'a332p2f':(3.58,2.56),'a333p2f':(3.58,2.56),'b738bcf':(3.56,2.18),'b763bcf':(3.4,2.67),'e190f':(3.1,1.89)}[id]
    end={'a320p2f':4.18,'a321p2f':4.39,'a332p2f':4.68,'a333p2f':4.76,'b738bcf':4.12,'b763bcf':4.5,'e190f':4.03}[id]
    w=width*scale;start=end-w;cx=end-w/2
    y=yc-.35*r;top=y+height*scale
    cut=[(0,start,1),(0,end,-1),(1,y,1),(1,top,-1),(2,0,-1)]
    door=joint(m,'main_hatch','fuselage','main_cargo',[cx,top,-r],[1,0,0],1.97,tr('主貨艙門','Main deck door','メインデッキ貨物扉'))
    keep=[]
    for e in body:
        if re.search('window|overwing|exit seal|emergency exit|exit surround|lift ',e['name'],re.I):continue
        if e in shells and splitpane(keep,door,e,cut):continue
        keep.append(e)
    assert door,id
    m['parts']['fuselage']=keep
    v=np.vstack([P(e) for e in door])
    ztop=np.min(v[v[:,1]>=top-.002,2])
    m['surfaces'][-1]['pv'][2]=ztop
    for e in list(door):
        inner=P(e);inner[:,2]+=.018*r;inner[:,0]=cx+(inner[:,0]-cx)*.98;inner[:,1]=y+.01*(top-y)+.965*(inner[:,1]-y)
        mesh(door,'MCD internal heat blanket',inner,I(e)[:,::-1],alu)
    for x in [start,end]:
        box(keep,'Cargo portal bulkhead',[x,y+.51*(top-y),-.05*r],[.016*r,.949*(top-y),1.43*r],ink)
    box(keep,'Roller floor',[cx,y-.018*r,-.373*r],[w,.035*r,1.042*r],alu)
    box(keep,'Upper liner',[cx,top,.05*r],[w,.02*r,1.18*r],alu)
    box(keep,'Starboard liner',[cx,(top+y)/2,.61*r],[w,top-y,.01*r],ink)
    for x in np.linspace(start+.07*w,end-.07*w,11):
        box(keep,'Pallet guide',[x,y+.008*r,-.1*r],[.024*r,.014*r,1.49*r],ink)
        for z in np.linspace(-.8,.48,7):oval(keep,'Ball transfer',[x,y+.018*r,z*r],[.023*r]*3,alu)
    for j,x in enumerate(np.linspace(start+.055*w,end-.055*w,9)):
        box(door,'Door inner stringer',[x,top-.49*(top-y),ztop+.026*r],[.024*r,.93*(top-y),.036*r],white)
        box(door,'Hinge lug',[x,top-.02*r,ztop-.017*r],[.061*r,.028*r,.036*r],ink)
    print(id,'door',np.round([start,end,y,top,ztop,r],3))
def regional(m,k,color):
    g=m['parts'];body=g['fuselage']
    erj=k.startswith('erj');fok=k in ('f70','f100')
    if erj or fok:
        for e in g['wingtip']:
            p=P(e);p[:,1]-=np.maximum(0,abs(p[:,2])-(4.5 if erj else 4.66))*(1.19 if erj else 1.91)
            pack(e,p)
        if fok:
            for h in [-1,1]:
                dst=joint(m,'cone_brake'+str(h),'fuselage','tail_brake',[-4.74,1.04,h*.155],[0,h,0],.86,tr('尾錐減速板','Tail airbrake','尾部エアブレーキ'))
                oval(dst,'Split brake shell',[-5.095,1.11,.11*h],[.453,.18,.097],color)
                oval(dst,'Brake rib',[-4.99,1.115,.066*h],[.35,.13,.066],alu)
            oval(body,'Tail actuator',[-5.013,1.12,0],[.23,.09,.09],ink)
    else:
        for side in 'LR':blades(m,'prop_'+side,4 if k=='sf34' else 6)
        if k=='f50':
            for sign in [-1,1]:
                oval(g['wingtip'],'Foklet',[.66,1.98,sign*6.38],[.32,.184,.033],color)
    # Longer ERJs receive extra window bays at constant station spacing.
    panes=[e for e in body if re.match('(Cabin|Passenger) window',e['name'])]
    n={'erj135':13,'erj140':15,'erj145':17,'sf34':11,'sb20':16,'f50':16,'f70':18,'f100':23}[k]
    body[:]=[e for e in body if e not in panes]
    for h in [-1,1]:
        group=[e for e in panes if P(e)[:,2].mean()*h>0]
        centers=np.array([P(e)[:,0].mean() for e in group])
        xlo,xhi=min(centers),max(centers)
        if fok:xlo=-1.48
        for rx in np.linspace(xlo,xhi,n):
            j=np.argmin(abs(centers-rx))
            for i in np.where(abs(centers-centers[j])<.012)[0]:
                e=deepcopy(group[i]);p=P(e);p[:,0]=(p[:,0]-centers[i])*min(1.,(xhi-xlo)/(n-1)/np.ptp(p[:,0])*.69)+rx
                body.append(pack(e,p))
    if not (erj or fok):
        g['vstab'][:]=[e for e in g['vstab'] if not e['name'].startswith('Tailplane bullet')]
        if k!='f50':
            g['wing'][:]=[e for e in g['wing'] if not e['name'].startswith('Nacelle saddle')]
    def adjust(part,p,s):
        q=p.copy();x,y,z=q.T
        if erj or fok:
            if part in ('wing','wingtip'):
                x+= (abs(z)-.6).clip(0)*(.086 if fok else .037)
            if part=='engine':
                x+=dict(erj135=.12,erj140=.015,erj145=-.126,f70=-.21,f100=-.31)[k]
                if fok:y-=.11
            if part=='hstab':x-=.024 if fok else .03
            if part in ('cockpit','windshield','fuselage') and erj:
                z*=1-np.clip((x-4.48)/1.52,0,1)*.08
        else:
            if part=='hstab':
                y-=dict(sf34=1.25,sb20=1.05,f50=1.23)[k]
                x+=.724 if k=='sf34' else .732
                z+=np.sign(z)*.126
            if part in ('wing','wingtip') and k!='f50':
                y-=1.12 if k=='sf34' else .99
        return q
    transform(m,adjust)
def pusher(m,col):
    parts=m['parts'];g=parts['engine']=[]
    m['surfaces']=[s for s in m['surfaces'] if s['part']!='engine']
    m['anchors']['engine']=[-1.48,1.35,-1.555]
    def move(part,p,s):
        a=p.copy()
        if part in ('wing','wingtip'):a[:,0]-=1.35
        if part=='gear' and max(a[:,0])<2:a[:,0]-=1.35
        return a
    transform(m,move)
    for h in [-1,1]:
        z=1.555*h
        oval(parts['wing'],'Forward lifting surface',[4.04,1.11,h*1.26],[.265,.045,1.27],white)
        f=joint(m,'foreplane'+str(h),'wing','flaps',[3.94,1.10,h*1.15],[0,0,1],.31)
        box(f,'Forward flap',[3.813,1.09,h*1.41],[.236,.035,1.64],alu)
        oval(parts['vstab'],'Lower strake',[-4.11,1.493,.31*h],[1.09,.21,.043],col)
        oval(parts['wingtip'],'EVO winglet',[-1.28,1.35,h*6.405],[.32,.35,.041],col)
        oval(g,'PT6 gas generator',[-1.45,1.35,z],[1.024,.193,.197],ink)
        for j in range(7):
            oval(g,'Compressor flange',[-1.9+j*.127,1.35,z],[.026,.215,.218],alu)
        for side in [-1,1]:
            grp=joint(m,'access'+str(h)+'_'+str(side),'engine','engine_access',[-1.53,1.723,z],[-side,0,0],.935,tr('引擎檢修罩','Engine panels','エンジンカバー'))
            theta=np.linspace(0,math.pi*.51,24)
            rings=[]
            for x,r in [(-2.63,.17),(-2.41,.297),(-1.78,.365),(-1.1,.38),(-.63,.333),(-.4,.256)]:
                rings.append(np.stack([theta*0+x,1.35+np.cos(theta)*r,z+np.sin(theta)*r*side],1)[::side])
            rings=[np.vstack([a,a[::-1]*[1,.961,.96]+[0,.039*1.35,.04*z]]) for a in rings]
            strip(grp,'Clamshell',rings,white)
            bottom=[a.copy() for a in rings]
            for q in bottom:q[:,1]=2.69-q[:,1]
            strip(g,'Fixed lower nacelle',[a[::-1] for a in bottom],white)
            oval(g,'Exhaust',[-1.95,1.31,z+.328*side],[.36,.095,.082],alu)
            oval(g,'Exhaust throat',[-2.18,1.31,z+.329*side],[.158,.081,.069],ink)
        root='pusher'+str(h);o=np.array([-3.354,1.35,z])
        rotor=joint(m,root,'engine',None,o,[-1,0,0],0,rpm=670)
        oval(g,'Reduction gear extension',[-2.791,1.35,z],[.5,.173,.173],alu)
        oval(rotor,'Pusher spinner',o,[.347,.17,.17],alu)
        for j in range(5):
            angle=math.tau*j/5;u=np.array([0,math.cos(angle),math.sin(angle)])
            v=np.array([0,-u[2],u[1]])
            dst=joint(m,root+'pitch'+str(j),'engine','pitch',o,u,.55,tr('槳距','Blade pitch','ピッチ'),parent=root)
            oval(dst,'Scimitar',o+u*.534,[.034,.465,.087],ink,1)
            oval(dst,'Tip band',o+u*.534,[.035,.465,.088],white,1)
            for i,e in enumerate(dst):
                a=P(e)-o
                if i:a[:,1]=a[:,1]*.053+.898;a[:,2]*=.46
                pack(e,o+a[:,0,None]*[1,0,0]+a[:,1,None]*u+(a[:,2]+.1*a[:,1]**3)[:,None]*v)
def tanker(m,col):
    parts=m['parts'];body=parts['fuselage']=[]
    parts['cockpit']=[];parts['windshield']=[]
    m['surfaces']=[s for s in m['surfaces'] if s['part'] not in ('fuselage','cockpit','windshield') and s['id'] not in ('fork','wheel_N')]
    parts['gear']=[e for e in parts['gear'] if P(e)[:,0].mean()<3]
    parts['wing']=[e for e in parts['wing'] if not re.search('strut|brace|wire',e['name'],re.I)]
    def tf(part,p,s):
        q=p.copy()
        if part in ('wing','wingtip'):q[:,1]-=1.57;q[:,0]-=.72
        if part=='gear':q[:,0]+=.66
        if part=='engine':q[:,1]+=.117
        return q
    transform(m,tf);blades(m,'propeller',5)
    theta=np.arange(64)*math.tau/64
    stations=[(-5.94,2.4,.092,.038),(-5.3,2.32,.248,.18),(-3.6,2.1,.43,.34),(-1.6,1.95,.615,.48),(-.73,1.84,.826,.556),(0,1.78,.94,.608),(1.5,1.729,.88,.608),(2.81,1.713,.769,.6),(3.84,1.73,.625,.594)]
    strip(body,'Hopper fairing',[np.stack([theta*0+x,y+ry*np.cos(theta),rz*np.sin(theta)],1) for x,y,ry,rz in stations],col,True)
    cab=[(-1.34,2.4,.41),(-1.01,3.04,.467),(-.88,3.22,.48),(-.09,3.22,.48),(.124,3.1,.485),(.66,2.49,.535)]
    for h in [-1,1]:
        shell=parts['windshield'] if h>0 else joint(m,'canopy','windshield','crew_door',[-.54,3.23,-.48],[1,0,0],1.26,tr('座艙門','Cockpit door','操縦席ドア'))
        for (x,y,z),(u,v,w) in zip(cab,cab[1:]):
            mesh(shell,'Canopy pane',[[x,2.36,h*z],[u,2.36,h*w],[u,v,h*w],[x,y,h*z]],[[0,1,2],[0,2,3]],ink)
            box(shell,'Roll cage post',[x,(y+2.36)/2,h*z],[.038,y-2.36,.044],col)
        dst=joint(m,'gate'+str(h),'fuselage','fire_gate',[.734,.872,.418*h],[-h,0,0],1.32,tr('投放艙門','Fire gates','放水扉'))
        box(dst,'Gate blade',[.734,.862,.209*h],[2.4,.056,.41],alu)
        box(body,'Gate rail',[.734,.953,.432*h],[2.5,.164,.064],ink)
        strip(body,'Fire stripe',[np.array([[x,y+v,rz*h*1.006] for v in [-.043,.043]]) for x,y,ry,rz in stations[1:]], [.78,.022,.012])
    for i,((x,y,z),(u,v,w)) in enumerate(zip(cab,cab[1:])):
        mesh(parts['cockpit'],'Canopy roof',[[x,y,-z],[u,v,-w],[u,v,w],[x,y,z]],[[0,1,2],[0,2,3]],col if i==2 else ink)
    box(body,'FRDS tank',[.734,1.06,0],[2.36,.29,.801],ink)
    box(body,'Hopper top',[1.44,2.58,0],[1.66,.093,.72],col)
    box(body,'Fill lid',[1.4,2.646,0],[.71,.05,.606],alu)
    g=parts['gear'];box(g,'Tail spring',[-5.12,1.68,0],[.082,1.084,.081],alu)
    wheel=joint(m,'caster','gear','steer',[-5.12,1.28,0],[0,1,0],.57)
    box(wheel,'Fork',[-5.12,1.202,.084],[.065,.227,.034],alu)
    wheel=joint(m,'wheel_N','gear','wheels',[-5.12,1.115,0],[0,0,-1],math.tau*5,parent='caster')
    oval(wheel,'Tail wheel',[-5.12,1.115,0],[.174,.174,.072],ink,2)
    oval(wheel,'Wheel nut',[-5.12,1.115,0],[.066,.066,.086],alu,2)
    for part,g,s in allgroups(m):
        if part in ('wing','wingtip','engine','hstab','vstab'):
            for e in g:
                if min(e['c'][:3])>.41:e['c']=col+[1]
    m['anchors'].update(cockpit=[.13,3,0],windshield=[.36,2.9,-.29])
def small(m,k,col):
    g=m['parts']
    if k=='p180':pusher(m,col)
    elif k=='at802f':tanker(m,col)
    elif k=='cabrig2':
        blades(m,'mainshaft',3);blades(m,'tailshaft',7)
        t=np.arange(64)*math.tau/64
        rings=[np.stack([-5.27+np.cos(t)*r,2.55+np.sin(t)*r,t*0+z],1) for z,r in [(-.49,.739),(-.45,.775),(-.03,.772),(.04,.73),(.04,.62),(-.48,.62),(-.49,.739)]]
        strip(g['vstab'],'Fenestron duct',rings,col)
        def shape(part,p,s):
            q=p.copy()
            if s and s['id'].startswith('tailshaft'):
                q[:,:2]=(q[:,:2]-[-5.27,2.55])*.64+[-5.27,2.55]
            elif s and s['id'].startswith('mainshaft'):
                q[:,[0,2]]=(q[:,[0,2]]-[.75,0])*1.045+[.75,0]
            elif part in ('cockpit','windshield','fuselage'):
                q[:,2]*=1+.146*np.clip((q[:,0]+.7),0,1)
            return q
        transform(m,shape)
    elif k=='bn2':
        g['gear']=[e for e in g['gear'] if not e['name'].startswith('Leg fairing')]
        for h,side in [(-1,'L'),(1,'R')]:
            blades(m,'mt_'+side,2)
            wheel=next(s for s in m['surfaces'] if s['id']=='wheel_'+side)
            for e in list(wheel['e']):wheel['e'].append(pack(deepcopy(e),P(e)-[0,0,.34*h]))
            oval(g['engine'],'Gear pedestal',[.754,1.32,2.288*h],[.242,.788,.144],white,1)
            box(g['engine'],'Gear brace',[.762,1.226,2.288*h],[.095,1.42,.074],alu)
        def island(part,p,s):
            q=p.copy()
            if part=='gear' and max(p[:,0])<3:q[:,2]+=np.sign(q[:,2])*1.17
            if part in ('wing','wingtip'):
                f=np.maximum(abs(p[:,2])-2.7,0)
                q[:,0]+=(p[:,0]-.651)*.18*f
            return q
        transform(m,island)
    elif k=='l410uvp':
        def short(part,p,s):
            q=p.copy();q[:,0]-=.378*np.maximum(0,q[:,0]-5.01);return q
        transform(m,short)
        for h in (-1,1):oval(g['wingtip'],'Tip tank',[.55,2.421,h*7.56],[.942,.212,.203],col)
    elif k=='ascend':
        for e in g['fuselage']:
            if 'Cabin window' in e['name']:
                p=P(e);p[:,0]=p[:,0]*1.135-p[:,0].mean()*.135;pack(e,p)
        for h in (-1,1):oval(g['wingtip'],'Ascend winglet',[.027,1.409,h*6.409],[.26,.308,.034],col)
    elif k=='dhc6300g':
        for h in (-1,1):
            oval(g['engine'],'Intake deice rim',[2.948,1.753,h*2.166],[.075,.096,.206],alu)
            oval(g['engine'],'Intake opening',[2.988,1.75,h*2.166],[.055,.066,.163],ink)
            oval(g['fuselage'],'GNSS pod',[2.47,2.458,h*.258],[.216,.067,.077],white)
def paint_skin(m,k,col):
    g=m['parts']['fuselage']
    sections=[e for e in g if re.match('Pressure shell|Cabin loft|Body skin|Hopper fairing',e['name'])]
    if not sections:return
    pts=np.vstack([P(e)for e in sections]);r=abs(pts[:,2]).max()
    yc=(pts[:,1].min()+pts[:,1].max())/2
    for offset,width,c in [(-.13,.044,col),(-.204,.01,gold)]:
        lines=[]
        for e in sections:
            splitpane([],lines,e,[(0,-2.78,1),(0,3.57,-1),(1,yc+r*offset,1),(1,yc+r*(offset+width),-1)])
        for e in lines:
            q=P(e);q[:,2]+=np.sign(q[:,2])*.0014
            mesh(g,'Painted cheatline',q,I(e),c)
# Trim ranges are for the visual demonstration, not rigging data. See docs/yaw539.md.
# Lower/upper stations on the selected blade, chord fraction and relative throw.
TAB_CUTS = {
    'l410uvp': (.21,.64,.26,15),
    'p180':    (.09,.59,.28,13),
    'ascend':  (.10,.68,.25,11.5),
    'at802f':  (.30,.71,.26,14),
    'sf34':    (.22,.79,.24,14),
    'f50':     (.54,.87,.28,17),
}

def section_at(e,y):
    tri=P(e)[I(e)]
    a=tri.reshape(-1,3)
    b=np.roll(tri,1,axis=1).reshape(-1,3)
    hit=(a[:,1]<y)!=(b[:,1]<y)
    a,b=a[hit],b[hit]
    return a+(b-a)*((y-a[:,1])/(b[:,1]-a[:,1]))[:,None]

def cut_yaw_tab(m,k,rudder):
    lower,upper,fraction,degrees=TAB_CUTS[k]
    # The two business aircraft have a separate upper rudder above the tailplane.
    blade=rudder['e'].pop()
    p=P(blade)
    y0,y1=p[:,1].min()+np.ptp(p[:,1])*np.array([lower,upper])
    def station(y):
        x=section_at(blade,y)[:,0]
        return x.min()+fraction*np.ptp(x)
    slope=(station(y1)-station(y0))/(y1-y0)
    mid=(y0+y1)/2
    hinge=(station(y0)+station(y1))/2
    # Shear to a vertical hinge for clipping. Keep both faces of the original
    # tapered shell, close the reveal and allow for the thickness at full throw.
    p[:,0]-=slope*(p[:,1]-mid)
    pack(blade,p)
    fixed=[];flap=[]
    assert splitpane(fixed,flap,blade,[(1,y0,1),(1,y1,-1),(0,hinge,-1)])
    moving=flap[0]
    pts=P(moving)
    idx=I(moving)
    edges={}
    for tri in idx:
        for a,b in zip(tri,np.roll(tri,-1)):
            key=tuple(sorted([int(a),int(b)]))
            if key in edges:del edges[key]
            else:edges[key]=(a,b)
    caps=[]
    for dim,value in [(0,hinge),(1,y0),(1,y1)]:
        pairs=[(a,b) for a,b in edges.values() if max(abs(pts[[a,b],dim]-value))<.00008]
        assert pairs,(k,dim,value)
        centre=pts[np.unique(pairs)].mean(0)
        caps.extend([[pts[b],pts[a],centre] for a,b in pairs])
        # At both ends the cut turns a corner. Close the edges between
        # the two skins as well as the perimeter inherited from the shell.
        starts,ends=map(set,zip(*pairs))
        for a in starts-ends:
            b=min(ends-starts,key=lambda j:np.linalg.norm(pts[j,:2]-pts[a,:2]))
            caps.append([pts[a],pts[b],centre])
    cap=np.array(caps).reshape(-1,3)
    ci=np.arange(len(cap)).reshape(-1,3)
    mesh(fixed,'Tab recess',cap,ci[:,::-1],ink)
    mesh(flap,'Tab edge',cap,ci,alu)
    gap=.002+np.max(abs(pts[:,2]))*math.sin(math.radians(degrees))
    for side in (fixed,flap):
        for e in side:
            q=P(e)
            if side is flap:
                q[:,1]=mid+(q[:,1]-mid)*.974
                q[:,0]-=gap*np.clip(1-(hinge-q[:,0])/(hinge-pts[:,0].min()),0,1)
            q[:,0]+=slope*(q[:,1]-mid)
            pack(e,q)
    rudder['e'].extend(fixed)
    moving['name']='Rudder trim tab'
    moving['c']=[.31,.46,.61,1]
    axis=np.array([slope,1.,0])
    tab=joint(m,'yaw_tab','vstab','yaw_trim',[hinge-gap,mid,0],axis/np.linalg.norm(axis),
              math.radians(degrees),parent=rudder['id'],motion=[[-1,-1],[0,0],[1,1]])
    tab.extend(flap)

def yaw_equipment(m,k):
    if k=='cabrig2':return
    r=next(s for s in m['surfaces'] if s['id']=='rudder')
    if k in TAB_CUTS and not any(s['id']=='yaw_tab' for s in m['surfaces']):
        cut_yaw_tab(m,k,r)
    tab=next((s for s in m['surfaces'] if s['channel']=='yaw_trim'),None)
    if tab:
        # A separately hinged tab moves opposite to the selected nose direction.
        if k in ('bn2','dhc6300g'):
            tab['e'][0]['c']=[.16,.36,.59,1] if k=='bn2' else [.31,.46,.61,1]
        label=tr('方向舵配平片','Rudder trim tab','方向舵トリムタブ')
        surf=tab
    else:
        # Neutral shift of the powered primary rudder, with unchanged pedal stops.
        m['meta']['yawBias']=.30
        label=tr('方向舵配平','Rudder trim','方向舵トリム')
        surf=r
    controls=m['controls']
    controls[:]=[c for c in controls if c['id']!='yaw_trim']
    order=next(i for i,c in enumerate(controls) if c['id']=='rudder')
    controls.insert(order+1,dict(id='yaw_trim',label=label,min=-1,max=1,step=.01))
    blade=surf['e'][0]
    p=P(blade)
    center=(p.min(0)+p.max(0))/2
    # Follow the actual trailing edge at rest, even on a swept/curved fin.
    ref=[]
    for u in np.linspace(.04,.96,27):
        y=p[:,1].min()+u*np.ptp(p[:,1])
        ref.append([float(section_at(blade,y)[:,0].min()),float(y),0])
    radius=max(.57,float(np.ptp(p[:,1]))*(1.45 if tab else 1.82))
    m['meta']['equipmentViews']=[dict(control='yaw_trim',point=center.tolist(),
        camera=[2.80 if tab else 2.64,1.29,radius],label=label,reference=ref,hinge=surf['id'])]


def build(d):
    k=d['id'];b=d['base'];m=json.loads((M/(b+'.json')).read_bytes())
    fac=12/d['L'];col=[(v/255)**2 for v in bytes.fromhex(d['color'].strip('#'))]
    m['meta'].update(model=k,source='SKY ARCHIVE / '+d['type'],length=d['L'],civilRevision=539)
    for key in ['equipmentViews','cabinSection']:m['meta'].pop(key,None)
    m['surfaces']=[s for s in m['surfaces'] if not s['id'].startswith('lift_')]
    for g in m['parts'].values():g[:]=[e for e in g if not e['name'].startswith(('Lift',))]
    for e in m['parts']['vstab']:
        if min(e['c'][:3])>.31 or e['name'].startswith(('Fin','Vertical')):e['c']=col+[1]
    cargo=k.endswith(('p2f','bcf')) or k=='e190f'
    if cargo:
        m['meta']['nestedAirstair']=True
        freight(m,k,fac,col)
    elif k in 'erj135 erj140 erj145 sf34 sb20 f50 f70 f100'.split():regional(m,k,col)
    else:small(m,k,col)
    body=m['parts']['fuselage']
    paint_skin(m,k,col)
    if k=='cbj909':
        body[:]=[e for e in body if not ('Passenger window' in e['name'] and any(a<P(e)[:,0].mean()<b for a,b in [(2.67,2.99),(-.16,.34),(3.6,4.21)]))]
    a,bx=bounds(m)
    v=[12/(bx[0]-a[0]),fac*d['H']/(bx[1]-a[1]),fac*d['S']/(bx[2]-a[2])]
    off=np.array([-(a[0]+bx[0])/2,-a[1],0.])
    # Never distort retracting gear, rotating discs and cowls with an anisotropic
    # resize. Extend the outboard panels, fin and tip stations independently.
    if d['B'] and k!='cabrig2':m['meta'].update(propellerBlades=d['B'],engines=d['N'])
    if k=='cabrig2':m['meta'].update(tailRatio=47/11*25/11,blowerRatio=47/11/.855)
    if k in ('at802f','p180'):m['meta']['revision']=539
    if k=='at802f':m['meta']['tailwheel']=True
    if k=='l410uvp':m['meta']['entryFlapLock']=True
    if k=='e190f':m['meta']['slatCowlLock']=True
    if k=='p180':
        for h in (-1,1):
            z=1.555*h
            oval(m['parts']['engine'],'Inlet throat',[-.412,1.35,z],[.046,.251,.247],ink)
            oval(m['parts']['engine'],'Separator',[-.377,1.352,z],[.029,.042,.199],alu)
            oval(m['parts']['fuselage'],'Strake fillet',[-4.03,1.624,.191*h],[.91,.203,.176],white)
    if k=='cabrig2':
        m['meta'].update(tailDiameter=.6)
    if k.startswith('erj'):
        for e in m['parts']['gear']+m['parts']['fuselage']+m['parts']['wing']:
            if e['name'].startswith(('Keel','Wheel bay shoulder return')):
                q=P(e);q[:,1]-=.022
                if e['name'].startswith('Keel'):q[:,2]*=.795
                else:q[:,2]*=1.024
                pack(e,q)
    for surf in m['surfaces']:
        o=np.array(surf['pv'])
        if k=='l410uvp' and surf['id'].startswith('nose_cover_aft'):
            surf['motion'][1][0]=.049
        if k.startswith('erj') and surf['id'].startswith('nose_door_fwd'):
            surf['travel'][0]=.038
        if k.startswith('erj') and surf['id'].startswith('main_door_inner'):
            # The inboard trailing edge must sweep away from the central keel.
            surf['pv'][2]*=1.002
        if k.startswith('erj') and surf['id'].startswith(('nose_door','main_door_inner','main_door_hinge')):
            for e in surf['e']:
                q=P(e);c=(q.min(0)+q.max(0))/2
                pack(e,c+(q-c)*[.959,.985,.965])
        if k in ('sf34','sb20','f50') and surf['id'] in ('wheel_L','wheel_R'):
            for e in surf['e']:
                if e['name'].startswith('Hub end'):
                    q=P(e);q[:,2]=o[2]+.937*(q[:,2]-o[2]);pack(e,q)
        if k=='e190f' and surf['channel']=='fan_cowl':surf['angle']*=.78
        if k=='cabrig2' and surf['id']=='fan':
            for e in surf['e']:pack(e,o+(P(e)-o)*.886)
        if k=='f50' and surf['channel']=='rudder':
            for e in surf['e']:pack(e,P(e)-[.009,0,0])
        if k in ('sb20','f70','f100') and surf['channel']=='spoilers':
            for e in surf['e']:
                pts=P(e)
                pts[:,2]=pts[:,2].mean()+.968*(pts[:,2]-pts[:,2].mean())
                pts[:,0]-=.005;pts[:,1]+=.008 if k=='sb20' else .003
                pack(e,pts)
    if k=='cabrig2':
        m['meta'].update(mainDiameter=7.2,mainRpm=530,overall=8.05)
        v[0]=v[2]=fac*7.2/(2*5.17*1.045)
    elif not cargo and k!='cbj909':
        length=v[0]
        unit=min(length,v[1]) if k in ('erj145','sb20','f100','p180') else length
        if k in ('erj135','erj140','erj145'):unit={'erj135':1.023,'erj140':.957,'erj145':.914}[k]
        if k=='f100':unit=.93
        if k=='sf34':unit=1.028
        if k=='at802f':unit=.926
        top=bx[1];span=bx[2]
        def stations(part,p,s):
            q=p.copy();x,y,z=q.T
            if part in ('wing','wingtip'):
                z+=np.sign(z)*np.maximum(abs(z)-.53*span,0)*(v[2]/unit-1)/.47
            if part in ('vstab','hstab'):
                y+=np.maximum(y-top*.64,0)*(v[1]/unit-1)/.36
            return q
        transform(m,stations)
        a,bx=bounds(m);off=np.array([-(a[0]+bx[0])/2,-a[1],0.])
        v=[12/(bx[0]-a[0]),unit,unit]
        if k in ('erj135','erj140','erj145','f100','sb20','p180','sf34','at802f'):
            delta=6/unit-(bx[0]-a[0])/2
            def stretch(part,p,s):
                q=p.copy()
                if part in ('hstab','vstab'):q[:,0]-=2*delta
                elif part=='fuselage':q[:,0]-=2*delta*np.clip((-q[:,0]-2.94)/1.33,0,1)
                return q
            transform(m,stretch)
            a,bx=bounds(m);off[0]=-(a[0]+bx[0])/2;v[0]=12/(bx[0]-a[0])

    transform(m,lambda part,p,s:(p+off)*v)
    if k not in ('cabrig2','at802f'):
        top=bounds(m)[1][1]
        dy=d['H']*fac-top
        if abs(dy)>.002:
            def crown(part,p,s):
                q=p.copy()
                if part in ('vstab','hstab'):q[:,1]+=dy*np.clip((q[:,1]-.69*top)/(.25*top),0,1)
                return q
            transform(m,crown)
    if k=='cabrig2':
        # Rotor diameters are measured at the swept tips and not from the static bounding box.
        for root,axis,size in [('mainshaft',1,7.2),('tailshaft',2,.6)]:
            o=np.array(next(s['pv']for s in m['surfaces'] if s['id']==root))
            items=[e for s in m['surfaces'] if s.get('parent')==root for e in s['e']]
            rad=max(np.linalg.norm(np.delete(P(e)-o,axis,axis=1),axis=1).max()for e in items)
            for e in items:pack(e,o+(P(e)-o)*size*fac/(2*rad))
        # Match the shroud to the 600 mm disc.
        for e in m['parts']['vstab']:
            if e['name']=='Fenestron duct':
                q=P(e)
                q[:,:2]=o[:2]+(q[:,:2]-o[:2])*.792
                pack(e,q)
    if k=='at802f':
        t=math.atan(.871/6.302)
        turn=Rotation.from_rotvec([0,0,t])
        foot=np.array([2.006,.298,0])
        transform(m,lambda part,p,s:turn.apply(p-foot)+foot)
        lo,hi=bounds(m)
        off=np.array([6-hi[0],-lo[1],0])
        transform(m,lambda part,p,s:p+off)
        m['meta'].update(tailRise=t,tailRotation=t+.117)
        lo,hi=bounds(m)
        apex=bounds(m,lambda part,e:part=='vstab')[1][1]
        def tail(part,p,s):
            q=p.copy()
            f=np.clip((-q[:,0]-3.1)/1.48,0,1)
            q[:,0]+=(-6-lo[0])*f
            if part=='vstab':q[:,1]+=(d['H']*fac-apex)*np.clip((q[:,1]-1.57)/(apex-1.57),0,1)
            return q
        transform(m,tail)
    m['meta']['viewExtent']=max(7,6.6*d['S']/d['L'])
    if m['meta'].get('wheelRadius'):m['meta']['wheelRadius']*=v[1]
    m['controls']=[c for c in m['controls'] if any(s['channel']==c['id'] for s in m['surfaces']) or c['id'] in ('rpm','engine_speed')]
    yaw_equipment(m,k)
    if k=='p180':
        from avanti549 import install
        install(m)
    path=M/(k+'.json');path.write_text(json.dumps(m,separators=(',',':')),encoding='utf8')
    prune_quantized_faces(path)
    print(k,len(m['surfaces']),np.round(v,3),flush=True)
if __name__=='__main__':
    for d in profiles:
        if not sys.argv[1:] or d['id'] in sys.argv[1:]:build(d)
