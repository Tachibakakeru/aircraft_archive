"""A300B2/B4, A300-600R and A310 civilian series. Run from archive root.
Source station dimensions and reference configurations: civil556_airbus.json.
Only SKY ARCHIVE mesh donors. No images or external assets are embedded.
"""
from build_civil539 import (P,I,pack,mesh,strip,box,oval,transform,bounds,joint,
                           allgroups,splitpane,ink,alu,white,gold,tr,M,Rotation)
from pathlib import Path
from copy import deepcopy
import sys,math,json,re
import numpy as np
profiles=json.loads(Path(__file__).with_suffix('.json').read_bytes())
def read(k):
    return json.loads((M/(k+'.json')).read_bytes())

def put(k,m):
    dest=M/(k+'.json')
    tmp=dest.with_suffix('.json.tmp')
    if 'parts' in m:
        groups=[g for _,g,_ in allgroups(m)]
        rig=m['surfaces']
    else:
        groups=[m['meshes']]
        rig=m['rig']
    ids=[r['id'] for r in rig]
    assert len(ids)==len(set(ids))
    assert all(not r.get('parent') or r['parent'] in ids for r in rig)
    for g in groups:
        for e in g:
            assert not e.get('joint') or e['joint'] in ids,e['name']
            p=P(e);i=I(e);a,b,c=p[i.T]
            ok=np.linalg.norm(np.cross(b-a,c-a),axis=1)>=1e-11
            assert ok.any() and np.isfinite(p).all()
            if not ok.all():pack(e,p,i[ok])
    tmp.write_text(json.dumps(m,ensure_ascii=False,allow_nan=False,separators=(',',':')),encoding='utf8')
    tmp.replace(dest)
    print(k,len(ids),'axes',sum(map(len,groups)),'meshes',dest.stat().st_size,flush=True)

def shade(hexcode):
    return [(v/255)**1.65 for v in bytes.fromhex(hexcode)]
def select(m,name):
    return next(s for s in m['surfaces'] if s['id']==name)
def select_part(m,keep):
    m['parts']={k:g for k,g in m['parts'].items() if keep(k)}
    m['anchors']={k:a for k,a in m['anchors'].items() if keep(k)}
    m['surfaces']=[s for s in m['surfaces'] if keep(s['part'])]

def reshape_shell(m,d):
    L=d['L'];u=12/L;short=L<50;classic=L==53.62
    g=m['parts']['fuselage'];col=shade(d['color'])
    # x stations measured aft of radome. Keep nose bay, pressure doors,
    # hinges and cargo openings at local scale, shorten intervening plugs.
    nose=select(m,'wheel_nose')['pv'][0]
    bogie=select(m,'bogie_L')['pv'][0]
    main=21.89 if short else 25.47
    aft=L-(12.70 if short else 12.96 if classic else 12.58)
    middle=17.97 if short else 12.88
    last=main+7.75
    stations=[
        (6,0),(5.84,.89),(5.52,2.53),(5.423,6.67+(nose-5.423)*4.89),
        (4.474,6.67+(nose-4.474)*4.89),
        (4.331,8.13),(3.78,10.80),
        (3.139,middle-(.39 if short else .54)),(2.92,middle+(.39 if short else .54)),
        (.497,main-(.497-bogie)*4.5),(-.268,main+(bogie+.268)*4.5),
        (-.603,main+2.80 if short else last-.4),(-.768,main+3.58 if short else last+.4),
        (-1.675,aft-6.95),(-2.23,aft-4.30),(-2.427,aft-3.65),(-2.714,aft-2.27),
        (-3.20,aft-.53),(-3.418,aft+.53),(-4.72,L-6.2),(-5.79,L-(1.22 if classic else .84)),(-6,L)]
    xs,st=np.array(stations[::-1]).T
    assert (np.diff(st)<0).all(),st
    def dist(x):return np.interp(x,xs,st)
    def shape(part,p,s):
        x,y,z=p.T
        a=dist(x)
        # Tighter loft under flight deck and old A300 tailcone.
        b=y*4.68
        nosewell=np.clip((x-4.19)/.28,0,1)*np.clip((5.85-x)/.4,0,1)*np.clip((.87-y)/.24,0,1)
        b+=.21*y*nosewell
        c=z*(2.82/.575)
        f=np.clip((a-aft-.53)/(L-aft-.53),0,1)
        b+=np.where(x>4.92,-.135*np.clip((x-4.92)/1.08,0,1)**2,0)
        c*=1-.045*np.maximum(0,x-5.15)*np.clip((y-.6)/.2,0,1)
        if short:
            b+=.38*np.clip(1-np.maximum(abs(x-3.03)-.13,0)/.28,0,1)*np.clip(1-np.abs(y-.99)/.38,0,1)
        if classic:
            b+=f*(.16-.24*(b-6.0));c*=1-.24*f
        if part=='gear':
            front=x>2
            a=np.where(front,6.67+(nose-x)*4.89,main+(bogie-x)*4.50)
            b=y*np.where(front,4.89,4.5)
            c=z*np.where(front,4.905,4.8/abs(select_bogie_z))
        if part=='hstab':
            a=L-(x+6)*(4.63 if classic else 4.47)
            c=z*(8.47 if classic else 8.13)/tailwidth
            b=(y-1.40)*4.32+(6.60 if classic else 6.49)
        if part=='vstab':
            a=L-1.08-(x+5.708)*(4.39 if short else 4.75)
            b=6.7+(y-1.40)*(d['H']-6.7)/(top-1.40)
        return np.column_stack((6-u*a,u*b,u*c))
    select_bogie_z=select(m,'bogie_L')['pv'][2]
    top=bounds(m,lambda part,e:part=='vstab')[1][1]
    tailwidth=bounds(m,lambda part,e:part=='hstab')[1][2]
    # A310 A-I-A exit layout. Close the donor's third pair using the
    # adjacent continuous shell section and remove the obsolete vestibule.
    if short:
        for side in [-1,1]:
            src=next(e for e in g if e['name']==('Pressure shell.010' if side<0 else 'Pressure shell.031'))
            q=P(src);q[:,0]=-.768+.165*(q[:,0]-q[:,0].min())/np.ptp(q[:,0])
            mesh(g,'Short barrel skin',q,I(src),src['c'])
        g[:]=[e for e in g if e['name'] not in ('Pressure shell.011','Pressure shell.012','Pressure shell.032','Pressure shell.033')
              and not (-.81<P(e)[:,0].mean()<-.57 and e['name'].startswith(('Door jamb','Threshold','Vestibule','Entry rail','Sill tread','Assist grip','Grip boss','Galley latch','Entry light')))]
        m['surfaces']=[s for s in m['surfaces'] if not s['id'].startswith('entry3_')]
    # Constant window spacing in metres, cut out each entry and galley.
    windows=[e for e in g if e['name'].startswith('Cabin window')]
    g[:]=[e for e in g if not e['name'].startswith(('Cabin window','Tail ribbon')) and
          not e['name'].startswith(('Lift4 economy video','Lift4 economy sky','Lift4 economy teal','Lift4 economy copper'))]
    spans=[(7.04,middle-.98),(middle+.97,aft-.99)] if short else [(7.08,middle-1.05),(middle+1.06,last-.87),(last+.9,aft-.99)]
    for h in [-1,1]:
        for word in ['rim','pane']:
            samples=[e for e in windows if word in e['name'] and P(e)[:,2].mean()*h>0]
            x0=np.array([P(e)[:,0].mean() for e in samples])
            for l,r in spans:
                for station in np.linspace(l,r,1+round((r-l)/.58)):
                    x=np.interp(station,st[::-1],xs[::-1])
                    j=np.argmin(abs(x0-x));e=deepcopy(samples[j]);q=P(e)
                    q[:,0]=6-u*(station-(q[:,0]-x0[j])*4.68)
                    q[:,1:]=shape('fuselage',P(e),None)[:,1:]
                    q[:,2]+=h*.00058
                    pack(e,q);e['name']='Cabin window '+word+' '+str(round(station,2))
                    e['c']=[*(alu if word=='rim' else [.022,.063,.103]),1]
                    e['_finished']=True;g.append(e)
    finished=[e for e in g if e.pop('_finished',False)]
    del g[-len(finished):]
    # Preserve seat pitch and hinge clearance inside the shortened shell.
    cabin=[e for e in g if e['name'].startswith('Lift')]
    g[:]=[e for e in g if not e['name'].startswith('Lift')]
    tray=select(m,'lift_tray');m['surfaces'].remove(tray)
    transform(m,shape)
    def seat_coord(p):
        return (np.array(p)+[1.81,0,0])*u*4.68+[6-(aft-4.85)*u,0,0]
    for e in cabin+tray['e']:pack(e,seat_coord(P(e)))
    tray['pv']=seat_coord(tray['pv']).tolist()
    m['surfaces'].append(tray);g.extend(cabin)
    g.extend(finished)
    for e in g:
        if 'economy denim' in e['name']:e['c']=[*col,1]
    # APU and lower tail stripe use the same loft as the pressure shell.
    for e in m['parts']['vstab']+select(m,'rudder')['e']:
        e['c']=[*col,1]
    for view in m['meta']['equipmentViews']:
        view['point']=seat_coord(view['point']).tolist()
    sec=m['meta']['cabinSection'];sec['video']=False
    sec['lamps']=seat_coord(sec['lamps']).tolist()
    m['meta']['wheelRadius']*=u*4.5
    return main

def wing_set(d,main):
    m=read('beluga')
    select_part(m,lambda k:k in ('wing','wingtip','engine'))
    k=d['id'];short=k in ('a312','a313');classic=k.startswith('a300')
    u=12/d['L'];col=shade(d['color'])
    wing=m['parts']['wing']
    wing[:]=[e for e in wing if not e['name'].startswith('Wheel bay')]
    tips=m['parts']['wingtip']
    if k not in ('a306','a313'):
        tips[:]=[e for e in tips if not e['name'].startswith('Small fence')]
    half=bounds(m,lambda t,e:t in ('wingtip','wing'))[1][2]
    wz=d['S']*.5/half
    wx=4.15 if short else 4.57
    fan=select(m,'fan_L')['pv']
    x0,y0,z0=fan
    axis=7.685 if short else 7.945
    lip=12.703 if short else 15.69 if classic else 15.60
    eng_scale=4.37 if classic else 4.16 if k=='a312' else 4.19
    def wing_coord(part,p,s):
        x,y,z=p.T
        a=main+(.3131-x)*wx
        b=y*4.42
        c=z*wz
        if part=='engine':
            a=lip+(x0-x)*(5.25 if classic else 4.73 if k=='a312' else 4.84)
            b=2.126+(y-y0)*eng_scale
            c=np.sign(z)*(axis+(abs(z)-abs(z0))*eng_scale)
            # Extend the top of the pylon back to the wing spar.
            f=np.clip((y-.83)/.15,0,1)
            a+=f*((main+(.3131-x)*wx)-a)
            b+=f*(y*4.42-b)
            c+=f*(z*wz-c)
        return np.column_stack([6-a*u,b*u,c*u])
    transform(m,wing_coord)
    # Open the centre box at the swept wheel-well envelope. Preserve
    # the upper skin. Leave the articulated shoulder to the main door.
    keep=[]
    for e in wing:
        if e['name'].startswith(('Wing torsion box','Root trailing edge')):
            cuts=[(0,6-u*(main+1.84),1),(0,6-u*(main-1.84),-1),
                  (2,-u*5.65,1),(2,u*5.65,-1),(1,u*4.19,-1)]
            if short:
                # The front tyres sweep through the inboard web above the
                # lower skin. Do not remove the exposed upper wing surface.
                temp=[]
                if splitpane(temp,[],e,cuts[:2]+[(2,-u*2.77,1),(2,u*2.77,-1)]):
                    if not temp:continue
                    e=temp[0]
            if splitpane(keep,[],e,cuts):continue
        if e['name'].startswith(('Fixed flap track','Flap carriage')):
            span=abs(P(e)[:,2]).mean()/u
            if classic and span>19:continue
            if short and 9<span<11:continue
        keep.append(e)
    wing[:]=keep
    for e in m['parts']['engine']:
        if 'inlet lip' in e['name']:
            e['name']=d['engine']+' inlet lip '+e['name'][-1]
            e['c']=[.51,.57,.61,1]
    for e in tips:
        if 'Small fence' in e['name']:e['c']=[*col,1]
    for s in m['surfaces']:
        if s['id'].startswith('cowl_'):s['e'][0]['c']=[*(alu if classic else white),1]
        if s['id'].startswith('slat_'):
            value=(23 if s['id'].endswith('0') else 25.4) if short else 24
            s['angle']=math.copysign(math.radians(value),s['angle'])
    for side,h in [('L',-1),('R',1)]:
        if k in ('a300b4','a306'):
            def xyz(x,y,z):return wing_coord('wing',np.array([[x,y,h*z]]),None)[0]
            # Root Krueger: underwing panel rotating forward through the lower arc.
            o=xyz(1.779,.793,.72);end=xyz(1.779,.793,.824)
            ax=end-o
            dst=joint(m,'krueger_'+side,'wing','slats',o,ax/np.linalg.norm(ax),h*2.22)
            strip(dst,'Krueger bullnose '+side,[[p+np.array([x,y,0])*u for x,y in [(0,0),(-.06,.011),(-.61,.024),(-.65,0),(-.59,-.028),(-.04,-.032)]] for p in (o,end)],alu,True)
        # Rebuild aft slot and outboard aileron on the original A300.
        for i in range(2):
            s=select(m,f'flap_{side}_{i}')
            if short:
                if i:s['e']=[s['e'][0]]+s['e'][2:]
                s['angle']=math.copysign(math.radians(41 if not i else 31.6),s['angle'])
            if short and not i:
                # Inner A310 hooked track. Leading vane between fixed
                # spar and main leaf, driven by the same carriage.
                q=P(s['e'][0]).reshape(2,12,3)
                o=q[0,0];v=q[1,0]-o
                slide=np.array(s['e'][0]['slide'])+[.175*u,.015*u,0.]
                vane=joint(m,'vane_'+side,'wing','flaps',o,v/np.linalg.norm(v),-h*.154,parent=s['id'],travel=slide.tolist())
                rings=[]
                for f in [.035,.89]:
                    rings.append([o+v*f+u*np.array([x,y,0]) for x,y in
                        [(0,.064),(-.06,.069),(-.27,.043),(-.31,.029),(-.23,.024),(-.035,.033)]])
                strip(vane,'Inboard slot vane '+side,rings,alu,True)
            if not classic:continue
            e=s['e'][0];q=P(e).reshape(2,12,3)
            if i:
                outer=q[1].copy()
                q[1]=q[0]*.22+q[1]*.78
                inner=q[0]*.213+outer*.787
                v=outer[0]-inner[0]
                a=joint(m,'aileron_'+side+'_1','wing','ailerons',inner[0],v/np.linalg.norm(v),.32)
                mesh(a,'Outboard low speed aileron '+side,np.vstack([inner,outer]),I(e),white)
                # No carriage on the aileron section.
                s['e']=[e]+[a for a in s['e'][1:] if abs(P(a)[:,2]).mean()<abs(q[1,0,2])]
            aft=q.copy()
            for v,t in zip(q,aft):
                dx=v[5,0]-v[0,0]
                dy=v[5,1]-v[0,1]
                v[:,0]=v[0,0]+(v[:,0]-v[0,0])*.748
                v[:,1]-=np.r_[np.linspace(0,1,6),np.linspace(1,0,6)]*dy*.22
                t[:,0]=t[0,0]+dx*.77+(t[:,0]-t[0,0])*.23
                t[:,1]=t[5,1]+(t[:,1]-t[5,1])*.29
            pack(e,q.reshape(-1,3))
            # Child hinge includes the main Fowler translation in local space.
            o=aft[0,0];v=aft[1,0]-o
            a=joint(m,'aft_slot_'+side+str(i),'wing','flaps',o,v/np.linalg.norm(v),h*.204,parent=s['id'])
            mesh(a,'Aft flap leaf '+side,aft.reshape(-1,3),I(e),white)
            m['surfaces'][-1]['travel']=e['slide']
    return m

def finish(m,d):
    """Finish the pressure-shell livery and fan access panels on the actual loft."""
    u=12/d['L'];short=d['L']<50;classic=d['id'].startswith('a300')
    col=shade(d['color']);accent=shade({'a300b2':'C97532','a300b4':'D1A450','a306':'5BA6B9','a312':'939FAB','a313':'47ABCB'}[d['id']])
    body=m['parts']['fuselage']
    # Clip the pinstripes to the curved skins, including moving door panels.
    def apply(g):
        for e in g[:]:
            if not e['name'].startswith(('Pressure shell','Door skin','Short barrel skin')):continue
            p=P(e)
            if p[:,1].max()/u<4.71 or p[:,1].min()/u>5.34:continue
            for y,width,c in ([(5.225,.18,col),(5.052,.068,accent)] if classic else [(5.18,.057,accent),(5.05,.105,col)]):
                mask=[(0,6-4.53*u,-1),(0,-6+10.68*u,1),
                      (1,(y-width/2)*u,1),(1,(y+width/2)*u,-1)]
                mark=[]
                if splitpane([],mark,e,mask):
                    for line in mark:
                        q=P(line)
                        q[:,2]+=np.sign(q[:,2])*.006*u
                        mesh(g,'Window belt trim',q,I(line),c)
    apply(body)
    for s in m['surfaces']:
        if s['id'].startswith('entry') and not s['id'].endswith('_arm'):apply(s['e'])
    # De-icing boot seam below the radome and inspection markings on each cowling.
    for e in m['parts']['cockpit']:
        if e['name'].startswith('Radome join'):e['c']=[*ink,1]
    for side,h in [('L',-1),('R',1)]:
        fan=select(m,'fan_'+side);x,y,z=fan['pv']
        # CF6 family inlet throat. The original axis is the lip datum.
        arc=np.linspace(0,math.tau,49)[:-1]
        def annulus(label,profile,c):
            rings=[np.stack([x+np.zeros_like(arc)+a*u,y+u*r*np.cos(arc),z+u*r*np.sin(arc)],1) for a,r in profile]
            strip(m['parts']['engine'],label+' '+side,rings,c)
        r=(4.37 if classic else 4.16 if d['id']=='a312' else 4.19)*.328
        annulus('Lip outer seam',[(-.149,r+.006),(-.104,r+.007)],ink)
        annulus('Intake anti-ice ring',[(-.103,r+.008),(-.036,r+.003)],alu)
        for i in [-1,1]:
            panel=select(m,'cowl_'+side+'_'+str(i))['e']
            e=panel[0]
            for a,w,c in [(.46,.075,col),(.57,.027,accent)]:
                mark=[]
                if splitpane([],mark,e,[(0,x-u*(a+w),1),(0,x-u*a,-1)]):
                    for line in mark:
                        q=P(line);q[:,1:]=[y,z]+(q[:,1:]-[y,z])*1.005
                        mesh(panel,'Nacelle service band',q,I(line),c)
            p=P(e);lo=p.min(0);hi=p.max(0)
            for a in [.17,.41,.65,.89]:
                box(panel,'Cowl latch shoe',[lo[0]+(hi[0]-lo[0])*a,lo[1],z+h*i*.048*u],[.114*u,.018*u,.061*u],ink)
        if d['id']=='a313':
            t=select(m,'trim_'+side)['e']
            # A service/access seam moves with the stabilizer.
            panel=t[0];p=P(panel)
            mark=[]
            if splitpane([],mark,panel,[(2,2.39*u*h,h),(2,2.425*u*h,-h)]):
                for e in mark:mesh(t,'Tail tank access seam',P(e)+[0,.004*u,0],I(e),alu)

def exterior(d):
    m=read(d['base'])
    select_part(m,lambda k:k not in ('wing','wingtip','engine'))
    main=reshape_shell(m,d)
    w=wing_set(d,main)
    m['parts'].update(w['parts'])
    m['anchors'].update(w['anchors'])
    m['surfaces'].extend(w['surfaces'])
    m['meta'].update(source='SKY ARCHIVE / Airbus '+d['type']+' / '+d['engine'],model=d['id'],batch=556,revision=2)
    finish(m,d)
    lo,hi=bounds(m)
    dim=(hi-lo)*d['L']/12
    print(d['id'],np.round(dim,4),'ground',lo[1],flush=True)
    assert np.allclose(dim,[d['L'],d['H'],d['S']],atol=.003)
    return m

def interior(d):
    # Interior metre coordinates: right, up, aft. Captain on port side.
    m=read('interiors/'+d['ibase'])
    cab=read('interiors/a332');twin=read('interiors/b762')
    classic=d['id'].startswith('a300')
    for key in ['seats','height','width','layout','rows','pitch','aisles','ports']:
        m[key]=cab[key]
    m.update(id=d['id'],suite=d['suite'],deck=d['type'],engines=2,gearGroups551=3,stick=False)
    g=m['meshes'];b=twin['meshes'];v=m['views'];labels=m['extraLabels']
    if classic:
        # Keep the engineer desk and the two complete yoke stations.
        # Exchange only the three-lever quadrant and four-gear annunciator.
        g[:]=g[:87]+b[82:91]+g[97:139]+b[244:271]+g[292:]
        channels=['power','spoilers','flaps','reverse','toga','gear']
        m['rig']=[s for s in m['rig'] if s['channel'] not in channels or s['id'].startswith(('Engine 1','Engine 3'))]
        m['rig']+= [s for s in twin['rig'] if s['channel'] in channels]
        m['gearTransit']='amber'
        g[:]=[e for e in g if not e['name'].startswith('Engine 2')]
        for s in m['rig']:
            if s['id'].startswith('Engine 3'):s['id']=s['id'].replace('Engine 3','Engine 2')
        for e in g:
            if e.get('joint','').startswith('Engine 3'):
                for key in ['joint','name']:e[key]=e[key].replace('Engine 3','Engine 2')
            if e['name'].startswith('Flight instruments'):
                p=P(e);faces=I(e)
                cx,cy,cz=p[faces].mean(1).T
                # Remove centre column gauges; preserve the large face plate.
                ok=~((abs(cx)<.0395)&(cy>.645)&(cy<.984)&(cz>-.728)&(np.ptp(p[faces,0],axis=1)<.082))
                if not ok.all() and ok.any():
                    ids,tri=np.unique(faces[ok],return_inverse=True)
                    pack(e,p[ids],tri.reshape(-1,3))
        v[11:14]=[cab['views'][11]]
        labels[:3]=[cab['extraLabels'][0]]
        m['focus552']=19
        v[19]=twin['views'][17]
        # Centre pair of vertical limit marks between the two columns.
        box(g,'Engine centre divider',[0,.818,-.696],[.074,.334,.013],[.063,.093,.122])
        for j in range(4):
            box(g,'Power legend',[0,.943-.082*j,-.688],[.044,.009,.002],alu)
    else:
        g[:]=g[:132]+g[244:]
    # Same 5.26 m twin-aisle demonstration section as the A330, period trim.
    g.extend(cab['meshes'][123:229])
    ch=['bin','blind','table']
    m['rig']=[s for s in m['rig'] if s['channel'] not in ch]+[s for s in cab['rig'] if s['channel'] in ch]
    v[5:12]=cab['views'][5:12]
    v[14 if classic else 13]=cab['views'][13]
    assert len(labels)+11==len(v)
    accent=shade(d['color'])
    for e in g:
        name=e['name']
        if name.endswith(('wbcoffee','wbclay','wbblue','wbtrim')):
            e['c']=[*([.119,.176,.205] if classic else [.175,.225,.282]),1]
        if name=='Seat row petrol':e['c']=[*accent,1]
        if name=='Seat row turquoise':e['c']=[*([.77,.53,.24] if classic else [.39,.61,.69]),1]
        if name=='Crown runner':e['c']=[*(np.array(accent)*.41),1]
    # Remove seat-back video and moving-map decals; retain tray and latch.
    g[:]=[e for e in g if not e['name'].startswith(('Seat row mapsea','Seat row coast','Seat row warm','Seat row liner'))]
    for h in [-1,1]:
        box(g,'Aisle pinstripe',[h*1.505,.006,6.47],[.015,.002,7.86],gold if classic else alu)
        box(g,'Airbus cabin valance',[h*1.685,2.146,6.97],[.042,.024,6.61],accent)
    # A300-600 / A310 central panel: two lower ECAM CRTs with a
    # separate pair of analogue engine instrument stacks above.
    if not classic:
        box(g,'ECAM panel',[0,.825,-.673],[.398,.382,.035],[.136,.172,.212])
        screens=[a for a in m['displays'] if a['kind']=='eng']
        for h,panel in zip([-1,1],screens):
            x=h*.096
            panel.update(centre=[x,.743,-.634],w=.159,h=.159)
            box(g,'ECAM CRT bezel',[x,.743,-.646],[.179,.18,.022],ink)
            for y in [.884,.959]:
                for offset in [-.039,.039]:
                    xx=x+offset
                    oval(g,'CF6 gauge surround',[xx,y,-.652],[.035,.035,.005],alu,2)
                    oval(g,'CF6 gauge dial',[xx,y,-.648],[.032,.032,.004],ink,2)
                    for a in np.linspace(-.67*math.pi,.67*math.pi,9):
                        box(g,'CF6 gauge division',[xx+math.sin(a)*.026,y+math.cos(a)*.026,-.642],[.002,.003,.001],white)
                    key='Engine %d needle %d'%(1 if h<0 else 2,2*(y>.9)+1+(offset>0))
                    m['rig'].append(dict(id=key,channel='power',pv=[xx,y,-.640],ax=[0,0,1],angle=-3.8,slide=None))
                    box(g,key,[xx-.012,y,-.64],[.025,.002,.001],white)
                    g[-1]['joint']=key
    else:
        # Small switch plinths sit under each trim rocker.
        for e in g:
            if 'trim switch base' in e['name']:
                p=P(e);p[:,1]-=.004
                pack(e,p)
        for j in range(2):
            box(g,'Engineer checklist pad',[1.091,.681,1.082+j*.245],[.14,.006,.196],[.78,.744,.618])
            for i in range(7):
                box(g,'Engineer ruled index',[1.137-i*.015,.685,1.082+j*.245],[.003,.001,.137],ink)
    # Close off the former IFE screens with fabric literature wallets.
    row=next(e for e in g if e['name']=='Seat row petrol')['repeatZ']
    for x in [-2.28,-1.77,-.75,-.25,.25,.75,1.77,2.28]:
        for name,y,z,w,h,c in [('Seat literature wallet',.999,.14,.356,.146,accent),
                                ('Safety card rim',1.045,.143,.24,.03,white)]:
            box(g,name,[x,y,z],[w,h,.005],c)
            g[-1]['repeatZ']=row
    return m

if __name__=='__main__':
    for d in profiles:
        keys=[x for x in sys.argv[1:] if not x.startswith('--')]
        if keys and d['id'] not in keys:continue
        if '--cabin' not in sys.argv:put(d['id'],exterior(d))
        if '--outer' not in sys.argv:put('interiors/'+d['id'],interior(d))
