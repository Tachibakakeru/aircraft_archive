"""Refit the v2 FlightGear An-225 after add_ground_access and fit_spoiler_bays.
Coordinates are metres, +X nose, +Y up, +Z starboard. Preserve the livery
and original landing sequence. Stations fit this airframe, not service CAD.
"""
import json
from pathlib import Path
from base64 import b64encode,b64decode
from math import sin,cos,tau,pi
from collections import defaultdict
import numpy as np

PALETTE=dict(ivory=(.78,.82,.84), grey=(.46,.52,.56), alloy=(.26,.30,.33),
             zinc=(.27,.34,.29), olive=(.11,.20,.15), dark=(.057,.071,.08),
             chrome=(.68,.74,.79), brass=(.68,.42,.14), red=(.72,.095,.03),
             orange=(.98,.32,.045), rubber=(.028,.034,.042), lamp=(1,1,.89))

def verts(e):
    return 7*(np.frombuffer(b64decode(e['q']),'<u2').reshape(-1,3)*e['qs']+e['qo'])

def bounds(e):
    v=verts(e)
    return v.min(0),v.max(0)

def pack(name,mat,v,f):
    v=np.array(v)/7
    assert np.isfinite(v).all(),name
    lo=v.min(0)
    step=np.maximum(np.ptp(v,axis=0),1e-8)/65535
    q=np.rint((v-lo)/step).astype('<u2')
    assert len(v)<65536
    f=np.asarray(f,dtype='<u2')
    a,b,c=q.astype(float)[f.T]
    f=f[np.linalg.norm(np.cross((b-a)*step,(c-a)*step),axis=1)>1e-11]
    assert len(f)
    return dict(name=name,t=0,c=[*PALETTE[mat],1],qo=lo.tolist(),qs=step.tolist(),
                q=b64encode(q.tobytes()).decode(),i=b64encode(f.tobytes()).decode(),iw=2)

class Kit:
    """Batch small fittings by finish per assembly, keeping moving parts separate."""
    def __init__(self):
        self.groups=defaultdict(lambda:([],[]))
    def loft(self,mat,rows,caps=True):
        vs,fs=self.groups[mat]
        start=len(vs)
        n=len(rows[0])
        # Mirrored profiles and decreasing stations still face outwards.
        rim=np.asarray(rows[0])
        area=np.cross(rim-rim[0],np.roll(rim,-1,axis=0)-rim[0]).sum(0)
        if area @ (np.mean(rows[-1],axis=0)-rim.mean(0))<0:
            rows=[r[::-1] for r in rows]
        for i,row in enumerate(rows):
            o=len(vs)
            vs.extend(row)
            if i:
                for j in range(n):
                    a=o+j;b=o+(j+1)%n
                    fs.extend([(a-n,b-n,b),(a-n,b,a)])
        if caps:
            for j in range(1,n-1):
                fs.extend([(start,start+j+1,start+j),(o,o+j,o+j+1)])
    def box(self,m,p,size):
        x,y,z=p;a,b,c=np.asarray(size)*.5
        self.loft(m,[[(x+u*a,y+v*b,z+w*c) for u,v in ((1,-1),(1,1),(-1,1),(-1,-1))] for w in (-1,1)])
    def rod(self,m,p,q,r,n=10):
        axis=np.subtract(q,p)
        axis/=np.linalg.norm(axis)
        u=np.cross(axis,(0,1.,0) if abs(axis[1])<.85 else (1.,0,0))
        u*=r/np.linalg.norm(u)
        v=np.cross(axis,u)
        ring=np.array([cos(t)*u+sin(t)*v for t in np.arange(n)*tau/n])
        self.loft(m,[ring+p,ring+q])
    def line(self,m,r,*pts):
        for a,b in zip(pts,pts[1:]):self.rod(m,a,b,r,8)
    def flush(self,holder,label,**attrs):
        for mat,(v,f) in self.groups.items():
            holder['e'].append(dict(pack(label+' '+mat,mat,v,f),**attrs))

def flaps(model,joints):
    # The legacy top skin continued forward through the spoiler bay, and
    # the lower skin translated FORWARD through a separately rotating pod.
    # Close each section at the actual rear spar. A linear carriage carries
    # the knuckle, fairing and flap. The front of each canoe stays on the wing.
    wing=joints['kneel-wing']
    wing['e']=[e for e in wing['e'] if 'W-Flap-Br' not in e['name']]
    model['surfaces']=[s for s in model['surfaces'] if s['channel']!='flaps']
    for side,hand in ((1,'R'),(-1,'L')):
        z0=[3.294,10.818,18.098,26.644,34.184]
        def section(z):
            a,b,h,t,y=[float(np.interp(z,z0,col)) for col in (
                (1.094,1.007,-1.327,-4.071,-6.382),
                (-.265,-.252,-2.481,-5.099,-7.408),
                (8.355,8.377,7.951,7.451,7.033),
                (7.885,8.015,7.629,7.178,6.778),
                (7.997,8.101,7.702,7.233,6.82))]
            return a,b,h,t,y
        for i,(u,w) in enumerate(zip(z0,z0[1:])):
            key=hand+'-Fowler-'+str(i+1)
            def pivot(z):
                a,b,h,t,y=section(z)
                return np.array((a-.102,h-.48*(h-t),side*z))
            axis=(pivot(w)-pivot(u))*side
            shift=np.array([-(.89,.82,.71,.55)[i],-.24,0])
            spec=dict(id=key,part='wing',channel='flaps',pv=(pivot(u)/7).tolist(),
                      ax=(axis/np.linalg.norm(axis)).tolist(),parent='kneel-wing',
                      angle=40*pi/180,travel=(shift/7).tolist(),e=[])
            carrier=dict(spec,id=key+'-rail',angle=0,e=[])
            model['surfaces'].extend((spec,carrier))
            rows=[]
            for z in np.linspace(u+.043,w-.043,9):
                a,b,h,t,y=section(z)
                rows.append([(a-.042-(a-b-.042)*f,l,side*z) for f,l in
                    [(0,(h+t)*.5),(.009,t+.034),(.03,t+.015),(.22,t+.028),
                     (.7,t*.3+y*.7-.016),(1,y-.014),(1,y+.012),
                     (.62,h*.46+y*.54),(.2,h*.9+y*.1),(.036,h-.008),(.01,h-.035)]])
            skin=Kit()
            skin.loft('ivory',rows)
            skin.flush(spec,'Fowler skin')
            for z in [(5.11,9.34),(12.39,17.25),(19.5,24.49),(27.89,31.36)][i]:
                a,b,h,t,y=section(z)
                l=a-b
                r=(.27,.24,.198,.15)[i]
                front,aft,guide=Kit(),Kit(),Kit()
                # Tapered oval nacelles leave a service gap under the skin.
                for kit,profile in [(front,[(2.43,.02),(2.24,.50),(1.97,.78),(1.61,.92),(.44,1),(.12,.97)]),
                                    (aft,[(-.15,.85),(-.30,1),(-.58,.95),(-.85,.78),(-1.05,.57),(-1.28,.27),(-1.4,.025)])]:
                    kit.loft('grey' if kit is front else 'ivory',[
                      [(a+dx*l,t-.056-r+.91*r*sz*cos(th),side*z+r*sz*sin(th)) for th in np.arange(20)*tau/20] for dx,sz in profile])
                for sign in (-1,1):
                    zz=side*z+sign*r*.36
                    gy=t-r-(.057 if i==3 else 0)
                    guide.rod('chrome',(a+1.21,gy,zz),(a-(.145 if i==3 else .26),gy,zz),r*.128)
                    guide.box('alloy',(a-.12,gy,zz),(.17,.108 if i==3 else .17,.068))
                    aft.box('zinc',(a-.37*l,t-.039,zz),(.16,.108,.042))
                front.flush(wing,'Track fore')
                aft.flush(spec,'Track aft')
                guide.flush(carrier,'Track guide')

def engines(joints):
    fixed=joints['kneel-engine']
    for e in list(fixed['e']):
        if not e['name'].endswith('-Fan-DuctShadow'):continue
        lo,hi=bounds(e)
        x,y,z=(lo+hi)/2
        kit=Kit()
        def ring(m,stations):
            kit.loft(m,[[(x-dx,y+r*cos(t),z+r*sin(t)) for t in np.arange(48)*tau/48] for dx,r in stations],False)
        ring('alloy',[(.015,1.077),(.32,1.126),(.98,1.142),(1.83,1.097),(2.47,1.059),(2.594,1.09)])
        ring('grey',[(.061,1.132),(.149,1.17),(.65,1.17),(.76,1.145)])
        for d0,r in ((.12,1.18),(.665,1.18),(.818,1.151),(1.124,1.16),(1.82,1.125),(2.21,1.097)):
            ring('chrome',[(d0-.016,r-.045),(d0,r+.03),(d0+.039,r+.03),(d0+.055,r-.045)])
            for t in np.arange(24)*tau/24:
                a,b=y+(r+.03)*cos(t),z+(r+.03)*sin(t)
                kit.rod('dark',(x-d0-.016,a,b),(x-d0-.064,a,b),.021,6)
        for sign in (-1,1):
            def at(d,h,r=1.238):return (x-d,y+h,z+sign*(r*r-h*h)**.5)
            for j in range(5):
                h=.095*j-.205
                kit.line(['alloy','brass','chrome','dark','chrome'][j],.018,
                         at(.32,h),at(.54,h),at(.87,h+.28),at(1.55,h+.28),
                         at(1.81,h),at(2.05,h),at(2.21,h-.215))
                kit.rod('zinc',at(.392,h),at(.50,h),.033)
                kit.rod('alloy',at(1.385,h+.28),at(1.455,h+.28),.038)
            kit.box('zinc',at(1.42,-.29,1.193),(.52,.345,.19))
            kit.box('grey',at(1.42,-.29,1.296),(.44,.276,.032))
            for h in (-.20,-.36):
                kit.rod('alloy',at(.68,h,1.208),at(1.24,h,1.208),.076,16)
                kit.rod('chrome',at(.73,h,1.208),at(.788,h,1.208),.083,16)
            for i in range(6):
                kit.box('alloy',at(1.27+i*.055,-.263,1.313),(.026,.149,.023))
            for d0 in (.39,1.98):
                kit.line('dark',.024,at(d0,-.75),at(d0+.046,-.5),at(d0+.071,-.125),at(d0,.37),at(d0,.58),at(d0,.85))
            # Peripheral services below the split line, visible with the
            # panel raised. Straps run around the case, clear of the sleeve.
            for i in range(3):
                rr=1.237+i*.033
                kit.line(('grey','brass','chrome')[i],.014,at(.28,-.48,rr),at(.59,-.54,rr),
                         at(.87,-.81,rr),at(1.754,-.81,rr),at(2.03,-.64,rr),at(2.251,-.64,rr))
                kit.rod('dark',at(1.05,-.81,rr),at(1.12,-.81,rr),.022)
            for dx in (.91,1.65):
                kit.box('zinc',at(dx,-.64,1.182),(.14,.184,.12))
            kit.rod('chrome',at(.44,-.93,1.192),at(1.632,-.93,1.192),.05)
        kit.flush(fixed,'Powerplant '+e['name'].split('-')[1])
        # Slots behind the translating reverser sleeve.
        cascade=Kit()
        for j in range(36):
            t=(j+.5)*tau/36
            if cos(t)>.92:continue
            for dx in (2.46,2.58,2.70,2.82):
                cascade.rod('grey',(x-dx,y+1.184*cos(t-.076),z+1.184*sin(t-.076)),
                                   (x-dx,y+1.184*cos(t+.076),z+1.184*sin(t+.076)),.022)
        cascade.flush(fixed,'Bypass cascade')

    for r in joints.values():
        if r['channel']=='fan_cowl':
            r['angle']=np.sign(r['angle'])*66*pi/180
            # Follow the actual tapered panel at each hoop. The ribs, sill
            # rail and latch pads stay attached when the cowl swings open.
            frame=Kit()
            points=np.vstack([verts(e) for e in r['e']])
            x0,x1=points[:,0].min(),points[:,0].max()
            cy=points[:,1].min()+1.463
            cz=round(np.sign(points[:,2].mean())*float(r['id'].split('cowl-')[1].lstrip('-').split('-')[0]),2)
            sign=np.sign(points[:,2].mean()-cz)
            def hoop(x):
                pts=[]
                for e in r['e']:
                    f=np.frombuffer(b64decode(e['i']),'<u2' if e['iw']==2 else '<u4').reshape(-1,3)
                    v=verts(e)
                    for a,b in zip(v[f.flatten()],v[np.roll(f,1,axis=1).flatten()]):
                        if a[0]<x<b[0]:
                            pts.append(a+(b-a)*(x-a[0])/(b[0]-a[0]))
                pts=np.array(pts)
                ang=np.arctan2(pts[:,1]-cy,sign*(pts[:,2]-cz))
                start=max(-1.455,ang.min()+.039)
                stop=min(.91,ang.max()-.039)
                assert stop-start>1.5,(r['id'],x,start,stop)
                return [(x,cy+.968*np.interp(t,ang[ang.argsort()],pts[ang.argsort(),1]-cy),
                           cz+.968*np.interp(t,ang[ang.argsort()],pts[ang.argsort(),2]-cz))
                        for t in np.linspace(start,stop,15)]
            hoops=[hoop(x0+(x1-x0)*f) for f in (.066,.365,.683,.934)]
            for arc in hoops:
                frame.line('zinc',.023,*arc)
                frame.box('alloy',arc[0],(.151,.046,.097))
                frame.rod('chrome',arc[0],np.array(arc[0])+[0,.041,0],.024,8)
            for j in (0,6,13):
                frame.line('alloy',.021,*(arc[j] for arc in hoops))
            frame.flush(r,'Cowl frame')

def undercarriage(joints):
    # Rebuild both halves of each wheel. Some legacy IS/OS meshes include
    # triangles from the opposite hub. Use the tyre centre for every axle.
    for s in joints.values():
        if s['channel']=='gear' and not s.get('parent'):
            s['pv'][1]=1.049/7
            s['pv'][2]=np.sign(s['pv'][2])*1.776/7
            s['angle']=pi/2
        if s['channel']=='gear' and s.get('parent','').startswith('kneel-leg'):
            s['pv'][:2]=[32.418/7,3.218/7]
    for w in joints.values():
        if w['channel']!='wheels':continue
        tyre=next(e for e in w['e'] if e['name'].endswith('Tyre'))
        lo,hi=bounds(tyre)
        x,y,z=(lo+hi)/2
        w['pv']=(np.array([x,y,z])/7).tolist()
        leg=joints[w['parent']]
        tag=tyre['name'].split('-IS-')[0].split('-OS-')[0]
        name=tyre['name'][:-4]
        w['e']=[]
        def circle(k,mat,profile):
            k.loft(mat,[[(x+r*cos(t),y+r*sin(t),z+dz) for t in np.arange(48)*tau/48] for dz,r in profile],False)
        rubber=Kit()
        half=[(.271,.31),(.266,.414),(.239,.512),(.196,.592),(.155,.63),(.122,.641),
              (.104,y),(.097,.63),(.085,.63),(.078,y),(.039,y),(.031,.631),(.019,.631),(.012,y)]
        circle(rubber,'rubber',[(a,b) for a,b in half]+[(-a,b) for a,b in reversed(half)]+[half[0]])
        rubber.flush(w,name)
        w['e'][0]['name']=name+'Tyre'
        hub=Kit()
        for sign in (-1,1):
            circle(hub,'grey',[(sign*d,r)for d,r in [(0,.327),(.23,.326),(.27,.303),(.274,.28),(.255,.258),(.232,.248),(.231,.12),(.257,.091)]])
            hub.rod('alloy',(x,y,z),(x,y,z+sign*.267),.119,24)
            hub.rod('chrome',(x,y,z+sign*.267),(x,y,z+sign*.28),.087,16)
            for i in range(12):
                t=i*tau/12
                for r,b,m in ((.202,.032,'dark'),(.133,.013,'chrome')):
                    a=x+r*cos(t);c=y+r*sin(t)
                    hub.rod(m,(a,c,z+sign*.229),(a,c,z+sign*.245),b,8)
        hub.flush(w,name+'Hub')
        if '-OS-' not in name:continue
        strut=next(e for e in leg['e'] if e['name'].endswith('Strut'))
        a,b=bounds(strut)
        leg['e'].remove(strut)
        X,Y,Z=(a+b)/2
        nose='-NG' in tag
        if leg['channel']=='steer':
            leg['pv']=[X/7,leg['pv'][1],Z/7]
        kit=Kit()
        def pt(u,h,s=0):return (X+u,h,Z+s)
        # Trailing axle crank, exposed polished piston, cylinder, torque
        # links, twin brake hoses. Keep additions in the steering envelope.
        kit.rod('alloy',(x,y,Z-.30),(x,y,Z+.30),.106,20)
        for h,h2,r,m in ((.68,1.36,.098,'chrome'),(1.24,2.47 if nose else 2.23,.134,'grey'),(1.205,1.27,.158,'alloy'),(1.31,1.37,.154,'ivory'),(1.83,1.90,.159,'alloy'),(2.13,2.19,.16,'grey')):
            kit.rod(m,pt(0,h),pt(0,h2),r,20)
        for sign in (-1,1):
            kit.line('grey',.061,(x,y,Z+sign*.082),pt(-.14,.68,sign*.082),pt(0,.84,sign*.082))
            kit.line('ivory',.043,(x,y,Z+sign*.082),pt(-.14,.937,sign*.082),pt(0,.98,sign*.082))
            kit.rod('alloy',(x,y,Z+sign*.124),(x,y,Z+sign*.179),.187,18)
            kit.line('alloy',.014,pt(.04,1.83,sign*.13),pt(.068,1.27,sign*.137),
                     pt(.14,.975,sign*.126),pt(-.087,.767,sign*.117),(x,y+.075,Z+sign*.134))
            kit.line('grey',.023,pt(-.087,1.30,sign*.062),pt(-.291,1.105,sign*.062),pt(-.063,.923,sign*.062))
        for u,h in [(-.087,1.30),(-.291,1.105),(-.063,.923),(0,.78)]:
            kit.rod('alloy',pt(u,h,-.108),pt(u,h,.108),.031,12)
        if nose:
            # Upper stay follows the folding barrel, not the steering fork.
            upper=Kit()
            upper.rod('grey',pt(0,1.89),pt(-.36,2.28),.067)
            upper.rod('alloy',pt(-.36,2.28,-.087),pt(-.36,2.28,.087),.082,16)
            upper.rod('chrome',pt(-.36,2.28,-.10),pt(-.36,2.28,.10),.046,16)
            upper.rod('dark',pt(0,1.786),pt(0,1.82),.149,20)
            upper.flush(joints[leg['parent']],'Strut fixed '+tag)
        else:
            kit.rod('grey',pt(0,1.89),pt(.328,2.06),.067)
        kit.flush(leg,'Strut '+tag)


def main_doors(joints):
    """Retain the textured six-vertex leaves and their fold sequence.
    Match the pivot lines to the actual skin, not the rounded AC3D axes.
    All offsets below are model assembly clearances in metres.
    """
    for s in joints.values():
        for e in s['e']:
            if '-MG-' not in e['name'] or not e['name'].endswith('Door'):
                continue
            v=verts(e).reshape(2,3,3)
            assert np.allclose(v[0,:,1:],v[1,:,1:]) and v[0,0,0]>v[1,0,0]
            s['pv'][1:]=(v[0,-1,1:]/7).tolist()
            # Set the two end reveals and a narrow gap between bays.
            v[0,:,0]-=.0012
            v[1,:,0]+=.0012
            for edge,adjacent in ((0,1),(2,1)):
                direction=v[:,adjacent]-v[:,edge]
                amount=.0018 if edge==0 and e['name'].endswith('LDoor') else .0008
                v[:,edge]+=amount*direction/np.linalg.norm(direction[0])
            # Update positions only. Preserve original triangle order and UVs.
            pts=v.reshape(-1,3)/7
            lo=pts.min(axis=0)
            step=np.ptp(pts,axis=0)/65535
            e.update(qo=lo.tolist(),qs=step.tolist(),
                     q=b64encode(np.rint((pts-lo)/step).astype('<u2').tobytes()).decode())


def nose_doors(model,joints):
    # Shape the aft ends around the leg and open the bay before kneeling.
    # Both the gear-cycle and the loading cycle can operate each leaf.
    for key in ['gear-72','gear-73','gear-79','gear-80']:
        door=joints[key]
        e=door['e'][0]
        v=verts(e)
        sign=np.sign(v[:,2].mean())
        if '-OS-' in e['name']:
            # Legacy UV collapses to one texel at the edge of a transparent
            # region. Solid paint on both leaf pairs keeps them consistent.
            e.pop('u',None)
            e['t']=0
            e['c']=[.94,.95,.97,1]
        if '-IS-' in e['name']:
            sections=[(31.747,.669),(32.56,.669),(32.59,1.081),(33.647,1.052),(34.422,1.022)]
            kit=Kit()
            rows=[]
            for x,z in sections:
                y=np.interp(x,[31.747,33.647,34.422],[2.169,2.293,2.376])
                rows.append([(x,y+.081*w+dy,sign*(.001+w)) for w,dy in ((0,0),(z,0),(z,.006),(0,.006))])
            kit.loft('grey',rows)
            door['e']=[]
            kit.flush(door,'Inner')
            door['e'][0]['name']=e['name']
            door['e'][0]['c']=[.94,.95,.97,1]
        open_key='kneel-'+key
        parent=dict(door,id=open_key,channel='loading',motion=[[0,0],[.145,door['motion'][1][1]],[1,door['motion'][1][1]]],e=[])
        if '-IS-' in e['name']:
            parent.update(angle=-pi*.48, travel=[0,-np.sign(door['motion'][1][1])*.61/7,0])
        model['surfaces'].insert(model['surfaces'].index(door),parent)
        door['parent']=open_key
        if '-IS-' in e['name']:
            # The aft notch stays open around the extended leg. A small
            # shutter closes the notch only after both wheels have cleared.
            filler=Kit()
            filler.loft('grey',[[(x,2.17+.065*(x-31.75)+.077*z+dy,sign*z)
                         for z,dy in ((.622,0),(1.142,0),(1.142,.014),(.622,.014))]
                         for x in (31.702,32.65)])
            filler.flush(door,'Leg shutter',slide=[0,0,sign*.49/7],slideStart=.78)
            door['e'][-1]['qo'][2]-=sign*.49/7
            # Thin return at the opening. Keep only a small clearance
            # between the shutter face and the lip of the outer skin.
            door['e'][-1]['qo'][1]+=.015/7
            door['e'][-1]['c']=[.94,.95,.97,1]
            # Split edge strips out of the painted faces so the averaged
            # normals don't create an illuminated line on the underside.
            for leaf in list(door['e']):
                pts=verts(leaf)
                faces=np.frombuffer(b64decode(leaf['i']),'<u2').reshape(-1,3)
                a,b,c=pts[faces].transpose(1,0,2)
                normal=np.cross(b-a,c-a)
                edge=np.abs(normal[:,1])<.5*np.linalg.norm(normal,axis=1)
                strip=pack('Door return '+leaf['name'],'dark',pts,faces[edge])
                for k in ('slide','slideStart'):
                    if k in leaf:strip[k]=leaf[k]
                door['e'].append(strip)
                leaf['i']=b64encode(faces[~edge].tobytes()).decode()

def freight(model,joints):
    body=joints['kneel-fuselage']
    visor=joints['visor']
    visor['angle']=126*pi/180
    # Keep the well and kneeling actuator below the loading surface.
    well=joints['kneel-gear']
    well['e']=[e for e in well['e'] if e['name']!='NG-WheelWell']
    for e in well['e']:
        if 'MG-WheelWell' in e['name']:
            # Follow the outer rim. Set the inner wall back behind the
            # folded tyre pair and fit a shallow roof under the load deck.
            lo,hi=bounds(e)
            side=np.sign(lo[2])
            section=[(1.465,2.045),(1.477,1.382),(1.52,1.303),
                     (3.035,1.303),(3.114,1.392),(3.114,3.713),
                     (3.026,3.820),(2.735,3.844),
                     (2.221,3.561),(1.853,3.071),(1.642,2.669)]
            n=len(section)
            points=[(x,y,side*z) for x in (lo[0]+.012,hi[0]-.012) for y,z in section]
            faces=[]
            for i in range(7):
                faces.extend([(i,i+1,i+n),(i+n,i+1,i+n+1)])
            # The last four segments are the opening, covered by the leaves.
            for off in (0,n):
                centre=len(points)
                points.append((points[off][0],2.62,side*2.39))
                for i in range(n):
                    face=(off+i,off+(i+1)%n,centre)
                    faces.append(face if off else face[::-1])
            e.clear()
            e.update(pack(('R' if side>0 else 'L')+'-MG-WheelWell','alloy',points,faces))
    for h in 'LR':
        joints['kneel-leg-'+h]['pv'][0]+=.27/7
    for sign in (-1,1):
        leg=joints['Support-'+str(sign)]
        base=leg['e'][0]
        lo,hi=bounds(base)
        x,y,z=(lo+hi)/2
        bottom=lo[1]+base['slide'][1]*7
        # A compact telescopic support, preserving the fitted apron contact.
        base['qo'][1]=2.645/7
        base['slide'][1]=(bottom-2.645)/7
        base['qs'][1]*=.31
        collar=Kit()
        collar.rod('olive',(x,2.683,z),(x,3.02,z),.293,24)
        collar.rod('alloy',(x,2.645,z),(x,2.70,z),.31,24)
        collar.flush(body,'Jack sleeve')
        pad=Kit()
        pad.rod('olive',(x,2.656,z),(x,2.728,z),.38,24)
        for i in range(1,5):
            stage=Kit()
            height=2.644+i*.06
            stage.rod('chrome' if i%2 else 'zinc',(x,height,z),(x,height+.20,z),.229-i*.026,24)
            stage.flush(leg,'Jack piston',slide=[0,base['slide'][1]*(1-i*.19),0],slideStart=.18,slideEnd=.55)
        pad.flush(leg,'Jack foot',slide=base['slide'],slideStart=.18,slideEnd=.55)
    # Upper part of the shell is narrower. Fit sloping shoulder panels.
    body['e']=[e for e in body['e'] if not e['name'].startswith('Hold-')]
    hold=Kit()
    hold.box('grey',(11.1,3.153,0),(43.64,.063,6.25))
    hold.box('zinc',(-10.69,5.30,0),(.05,4.26,6.14))
    hold.box('olive',(11.1,7.44,0),(43.64,.055,4.17))
    for z in (-1.37,-.685,0,.685,1.37):
        hold.box('zinc',(11.1,7.388,z),(43.64,.067,.053))
    for side in (-1,1):
        z=3.111*side
        hold.box('olive',(11.1,3.866,z),(43.64,1.4,.078))
        hold.box('ivory',(11.1,5.309,z),(43.64,1.49,.078))
        hold.loft('ivory',[[(x,6.04,z),(x,7.452,2.06*side),(x,7.395,2.036*side),(x,6.025,z-.047*side)] for x in (-10.72,32.92)])
        for h in (3.51,4.47,4.63,5.86):
            hold.box('alloy',(11.1,h,side*3.025),(43.64,.042,.06))
        for z1 in (.94,2.287,2.78):
            hold.box('dark',(8.46,3.194,side*z1),(38.1,.023,.128))
            hold.box('chrome',(8.46,3.209,side*(z1-.048)),(38.1,.017,.026))
            for x in np.arange(-10.3,27.31,.62):
                hold.rod('grey',(x,3.212,side*(z1-.037)),(x,3.212,side*(z1+.053)),.032,8)
        for x in np.arange(-10.41,33,1.18):
            hold.line('zinc',.043,(x,3.224,3.03*side),(x,6.01,3.03*side),(x,7.356,2.019*side),(x,7.356,0))
            for h in (3.65,4.21):
                hold.box('grey',(x,h,2.976*side),(.118,.112,.044))
                hold.box('brass',(x,h,2.946*side),(.061,.067,.025))
        for x in np.arange(-9.25,32,1.18):
            hold.box('dark',(x,3.191,side*2.541),(.209,.017,.14))
            hold.line('alloy',.012,(x-.063,3.207,side*2.507),(x-.063,3.207,side*2.554),
                      (x-.031,3.207,side*2.583),(x+.031,3.207,side*2.583),
                      (x+.063,3.207,side*2.554),(x+.063,3.207,side*2.507))
        for x in np.arange(-9.25,33,2.36):
            hold.box('alloy',(x,6.557,side*2.589),(.614,.143,.202))
            hold.box('lamp',(x,6.497,side*2.526),(.552,.087,.136))
        hold.box('alloy',(11.1,7.19,2.001*side),(43.64,.25,.133))
        hold.box('chrome',(11.1,7.06,2.001*side),(43.64,.058,.23))
        for x in (18.27,22.76):
            hold.box('orange',(x,6.93,side*1.91),(.73,.255,.38))
        for x in (31.73,32.72):
            hold.line('olive',.089,(x,3.23,side*2.96),(x,5.89,side*2.96),(x,7.16,side*1.98),(x,7.16,0))
    for x in (18.27,22.76):
        hold.box('orange',(x,6.807,0),(.23,.254,4.047))
        hold.box('brass',(x,6.736,0),(.31,.068,4.111))
        hold.box('dark',(x,6.594,.426),(.39,.29,.461))
        hold.rod('brass',(x,6.5,.426),(x,6.317,.426),.037)
    hold.flush(body,'Hold')
    # Ribbed inner visor. Use the actual stations of its compound taper.
    shell=verts(visor['e'][0])
    ribs=Kit()
    for x0 in (34.42,35.82,36.34,36.85,38.18,39.41,40.42,40.87):
        row=shell[np.abs(shell[:,0]-x0)<.035]
        order=np.argsort(np.arctan2(row[:,2],row[:,1]-4.99))
        prev=None
        for point in row[order]:
            q=point*.955+np.array((x0,4.99,0))*.045
            if prev is not None and (x0>36 or min(prev[1],q[1])>5.3 or min(abs(prev[2]),abs(q[2]))>1.9) and .025<np.linalg.norm(prev-q)<1.52:ribs.rod('zinc',prev,q,.066)
            prev=q
    # Recessed well backing and inner frames remain inside the visor.
    from skin_partition import decode,encode,partition
    skin=visor['e'][0]
    tris=decode(skin,1/7)
    for sign in (-1,1):
        leaf,tris=partition(tris,[(1,-1,3.6),(0,-1,35.89),(2,sign,0),(2,-sign,sign*1.777)])
        seat=dict(id='forward-bay-'+str(sign),channel='gear',part='gear',parent='visor',
                  pv=[34.42/7,2.664/7,sign*1.777/7],ax=[1,.132,0],
                  angle=-sign*1.53,motion=[[0,0],[.25,1],[.75,1],[1,0]],
                  e=[dict(encode(leaf,skin,1/7),name='NG-'+str(sign)+'-Door')])
        model['surfaces'].append(seat)
    visor['e'][0]=encode(tris,skin,1/7)
    ribs.box('olive',(34.55,5.19,0),(2.82,.065,3.69))
    for sign in (-1,1):
        ribs.box('zinc',(34.54,4.09,sign*1.849),(2.87,2.144,.065))
        for x in (33.34,33.74,34.14,34.48,35.22,35.75):
            ribs.box('grey',(x,5.12,sign*.891),(.055,.084,1.786))
        ribs.box('olive',(34.54,5.13,sign*.53),(2.78,.105,.053))
        for x,y,z in [(36.34,3.32,1.86),(37.32,3.44,1.61)]:
            ribs.line('olive',.06,(x,y-.29,0),(x,y,sign*z),(x,y+.67,sign*(z+.43)))
    ribs.flush(visor,'Visor frames')
    for j in range(2):
        ramp=joints['Ramp-'+str(j)]
        e=ramp['e'][0]
        a,b=bounds(e)
        mid=(a[0]+b[0])/2
        rails=Kit()
        for side in (-1,1):
            for z in (1.11,2.28,2.88):
                rails.box('olive',(mid,a[1]+.019,side*z),(5.135,.034,.304))
                for dx in np.arange(-2.48,2.5,.185):
                    rails.box('alloy',(mid+dx,a[1]+.041,side*z),(.06,.012,.286))
            for dx in np.arange(-2.47,2.5,.411):
                rails.box('orange',(mid+dx,a[1]+.012,side*3.0),(.215,.015,.084))
        rails.flush(ramp,'Ramp runners',slide=e['slide'],slideStart=.55)

def refit(model):
    assert model['meta']['model']=='an225' and model['meta'].get('groundAccess')
    if model['meta'].get('detailRevision')==449:return
    if model["meta"].get("detailRevision"):raise ValueError("Rebuild from pre-detail airframe")
    joints={s['id']:s for s in model['surfaces']}
    flaps(model,joints)
    engines(joints)
    undercarriage(joints)
    main_doors(joints)
    nose_doors(model,joints)
    freight(model,joints)
    model['meta']['detailRevision']=449

if __name__=='__main__':
    path=Path(__file__).resolve().parents[1]/'models/an225.json'
    model=json.loads(path.read_bytes())
    refit(model)
    path.write_text(json.dumps(model,ensure_ascii=False,separators=(',',':')),encoding='utf8')
