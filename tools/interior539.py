"""Airframe-specific seating sections, corporate suite and main-deck load installations."""
from build_civil539 import *
from airliner_interiors import FIT,Airliner
from thrust_narrow import fit
def read(k):return json.loads((M/'interiors'/(k+'.json')).read_bytes())
# Sample sections, no claims as to airline specific LOPA.
sections={
'erj135':('12',2.10,1.82,6,31,'ash','cherry'),
'erj140':('12',2.10,1.82,7,31,'atlantic','ochre'),
'erj145':('12',2.10,1.82,8,31,'coal','ash'),
'sf34':('12',2.16,1.83,6,30,'slate','bone'),
'sb20':('12',2.16,1.83,8,32,'atlantic','ochre'),
'f50':('22',2.50,1.96,7,31,'ash','cherry'),
'f70':('23',3.10,2.01,7,32,'coal','ash'),
'f100':('23',3.10,2.01,9,31,'slate','bone')}
suites=['BN-2B • IFR','L 410 • EFIS','Garmin G1000 NXi','Pro Line 21','Garmin G5000','Cabri EPM','FRDS / AT-802F','Pro Line 21',
        'Primus 1000','Primus 1000','Primus 1000','Collins EFIS','Pro Line 4','Fokker EFIS','EFIS / AFCAS','EFIS / AFCAS']
def scale(item,v):
    for k in ('qo','qs','pv','eye','target','slide'):
        if item.get(k):item[k]=(np.array(item[k])*v).tolist()
    if 'repeatZ' in item:item['repeatZ']=(np.array(item['repeatZ'])*v[2]).tolist()
    return item
def replace(m,k,cargo):
    ix=next(i for i,e in enumerate(m['meshes']) if e['name'].startswith('Crown'))
    last=next(i for i,e in enumerate(m['meshes']) if i>ix and e['name'].startswith(('Thumb GA ','Reverse','Finger lift','TOGA','Power cross','Pedestal thrust')))
    m['meshes']=m['meshes'][:ix]+m['meshes'][last:]
    m['rig']=[s for s in m['rig'] if s['id'] not in ['Sun blind','Hand baggage','Tray table']]
    extra=m.get('extraLabels',[])
    l=len(extra)
    aft=m['views'][11+l:]
    tail=[(t,u) for t,u in zip(extra,m['views'][11:]) if any(x in t[1].lower() for x in ('thrust','quadrant','power lever','throttle'))]
    if cargo:
        from freight551 import HOLDS, install
        if k in HOLDS:
            install(m,k,tail)
            return
        c=read('c909f')
        assert k=='b763bcf'
        sz=2.67,32
        v=[m['width']/3.14,sz[0]/2.0066,sz[1]/21.28]
        m.update(freighter=True,layout='1',seats=1,rows=1,ports=[],pitch=0,height=2.084*v[1])
        rig=scale(next(j for j in c['rig'] if j['channel']=='main_cargo'),v)
        m['rig'].append(rig)
        for e in c['meshes']:
            if not e['name'].startswith(('CCF ','Main deck electric cargo door ','Courier station ','Transfer plates ','Contour unit ')):continue
            e['name']=e['name'].replace('CCF',k.upper())
            m['meshes'].append(scale(e,v))
        m['views']=m['views'][:5]+[scale(x,v) for x in c['views'][5:11]]
        m['extraLabels']=[t for t,u in tail]
        m['views'].extend(u for t,u in tail)
        m['views']+=aft
        for h in (-1,1):
            for z in np.linspace(3.05,sz[1]-.45,int(sz[1]/2.5)):
                x=h*1.276*v[0]
                box(m['meshes'],'Load restraint',[x,.114,z],[.085,.154,.22],gold)
                box(m['meshes'],'Seat track',[x,.04,z],[.104,.013,.31],ink)
        if m['width']>4:
            for i in [-1,1]:
                for z in np.arange(5,sz[1]-.7,1.5):
                    box(m['meshes'],'Auxiliary PDU',[i*.85,.016,z],[.203,.038,.255],alu)
    else:
        from deck548 import conference
        conference(m)
        m['views']=m['views'][:9]
        m['extraLabels']=[t for t,u in tail]
        m['views'].extend(u for t,u in tail)
def pilot_module(m,k):
    meshes=m['meshes']
    def screen(x,y,z,w,h,kind):
        box(meshes,'Display surround',[x,y,z],[w+.025,h+.024,.013],ink)
        m['displays'].append(dict(kind=kind,centre=[x,y,z+.007],w=w,h=h))
        for i in range(5):
            box(meshes,'Soft key',[x+w*(i-2)/5,y-h*.5-.006,z+.008],[.012,.006,.006],alu)
    if k=='cabrig2':
        meshes[:]=[e for e in meshes if e.get('joint')!='Teeter bar']
        m['rig']=[r for r in m['rig'] if r['id']!='Teeter bar']
        for x in [-.278,.278]:
            name='Cyclic '+('left' if x<0 else 'right')
            m['rig'].append(dict(id=name,channel='ailerons',pv=[x,.19,-.164],ax=[0,0,1],angle=-.147,slide=None,pitch=.155))
            # Open bellows below each cyclic are fitted by deck550.
            start=len(meshes)
            oval(meshes,'Stick',[x,.393,-.164],[.014,.205,.014],alu,1)
            oval(meshes,'Grip',[x,.61,-.164],[.025,.076,.023],ink,1)
            box(meshes,'PTT',[x,.654,-.145],[.026,.018,.013],[.72,.025,.016])
            box(meshes,'Trim',[x,.626,-.143],[.022,.013,.013],alu)
            for e in meshes[start:]:e['joint']=name
        m['labels'][-1]=['右座週期變距桿','Right cyclic','右席サイクリック']
        m['views'][-1].update(target=[.278,.54,-.16])
        screen(-.006,.709,-.477,.088,.074,'eng')
    if k=='at802f':
        # Single-seat agricultural cockpit with a floor stick instead of twin yokes.
        meshes[:]=[e for e in meshes if e.get('joint')!='Left hand']
        for e in list(meshes):
            if not e['name'].startswith('Crew seats'):continue
            q=P(e);t=I(e);sel=t[np.all(q[t,0]<0,axis=1)]
            if not len(sel):meshes.remove(e);continue
            used,index=np.unique(sel,return_inverse=True)
            pack(e,q[used],index.reshape(-1,3))
        for e in meshes:
            if e['name'].startswith('Quadrant '):
                q=P(e);q[:,0]=np.where(q[:,0]<-.192,-.192+(q[:,0]+.192)*.47,q[:,0]);pack(e,q)
        j=next(s for s in m['rig'] if s['id']=='Left hand')
        j.update(pv=[-.395,.17,-.097],pitch=.177,angle=-.201,slide=None)
        start=len(meshes)
        oval(meshes,'Control column',[-.395,.391,-.097],[.014,.225,.014],alu,1)
        oval(meshes,'Column grip',[-.395,.603,-.097],[.027,.079,.026],ink,1)
        box(meshes,'Release switch',[-.395,.664,-.081],[.03,.027,.021],gold)
        for e in meshes[start:]:e['joint']='Left hand'
        m['views'][0]=dict(eye=[-.392,1.085,.106],target=[-.195,.743,-.49],fov=78)
        m['views'][2]=dict(eye=[-.245,1.04,.072],target=[.336,.615,-.35],fov=60)
    if k=='bn2':
        for e in meshes:
            if 'Traveller' in e['name']:
                e['name']=e['name'].replace('Traveller','Islander')
                if 'repeatZ' in e:e['repeatZ']=e['repeatZ'][:4]
    if k=='erj145':
        m['views'][9]['eye'][1]+=.064
    if k=='p180':
        for x in (-.33,.33):
            for i in range(3):oval(meshes,'PT6 annun',[x+.018*i,.94,-.523],[.006,.006,.004],gold,2)
def create(d,index):
    k=d['id'];b=d['base']
    if k in sections:
        layout,w,h,rows,pitch,fabric,accent=sections[k]
        s=FIT[b]._replace(layout=layout,width=w,height=h,rows=rows,pitch=pitch,fabric=fabric,accent=accent)
        # Passenger cross-sections and bins belong to this fuselage.
        if k in ('sf34','sb20','f50'):
            widths={'sf34':(.218,.276,.596),'sb20':(.236,.302,.623),'f50':(.261,.323,.631)}
            s=s._replace(window=widths[k],seat={'sf34':'cloth','sb20':'leather','f50':'rib'}[k])
        bays={'sf34':(.419,.201,.047,'warm',.914),
              'sb20':(.445,.218,.056,'cream',1.08),'f50':(.493,.233,.049,'warm',1.095)}
        builder=Airliner(b,s,bays.get(k))
        builder.derivative=k
        m=builder.build()
        if k in ('sf34','sb20','f50'):fit(k,m)
        if b in ['crj200','c909']:fit(b,m)
    elif k in ('dhc6300g','l410uvp'):
        from ga_interiors import GA
        from thrust_ga import fit as ga_fit
        builder=GA(b)
        builder.derivative=k
        m=builder.build()
        ga_fit(b,m)
    elif k in ('cbj909','b763bcf','e190f','a320p2f','a321p2f','a332p2f','a333p2f','b738bcf'):
        from widebody_interiors import Widebody
        from thrust_wide import fit as wide_fit
        wide=k in ('b763bcf','a332p2f','a333p2f')
        builder=Widebody(b) if wide else Airliner(b)
        builder.derivative=k
        m=builder.build()
        (wide_fit if wide else fit)(b,m)
    elif k in ('ascend','p180'):
        # Derive each cabin from the unmodified shell, never another fitted JSON.
        from executive_interiors import Interior
        from thrust_executive import fit as executive_fit
        builder=Interior(b)
        builder.derivative=k
        m=builder.build()
        if k=='ascend':executive_fit(b,m)
    elif k=='cabrig2':
        from rotor_interiors import Rotor
        builder=Rotor('r22')
        builder.derivative=k
        m=builder.build()
    elif k=='at802f':
        from light_interiors import Light
        from thrust_light import fit as light_fit
        m=Light('c208b').build()
        light_fit('c208b',m)
    else:m=read(b)
    m['id']=k
    if index<16:m['suite']=suites[index]
    if index>=16 or k=='cbj909':replace(m,k,index>=16)
    if k=='at802f':
        m['meshes']=[e for e in m['meshes'] if not e['name'].startswith(('Passenger row','Right hand'))]
        m['rig']=[s for s in m['rig'] if s['id']!='Right hand' and not s['id'].endswith(' pedal')]
        m.update(seats=1)
        for j in range(4):
            box(m['meshes'],'FRDS selector',[.286+.05*j,.64,-.386],[.042,.028,.042],gold if j==0 else ink)
        box(m['meshes'],'Hopper wall',[0,.67,.743],[1.59,1.34,.04],alu)
        m['views']=m['views'][:5]+m['views'][9:]
    if k in ['bn2','dhc6300g','l410uvp']:
        m['seats']=int(d['seats'])
    pilot_module(m,k)
    import deck548
    deck548.fit(k,m)
    from deck549 import finish
    finish(k,m)
    from deck550 import refit
    refit(k,m)
    from deck551 import finish as update_controls
    update_controls(k,m)
    from deck552 import finish as finish552
    finish552(k,m)
    ids={s['id'] for s in m['rig']}
    for e in m['meshes']:
        if e.get('joint') and e['joint'] not in ids:raise ValueError((e['name'],e['joint']))
    path=M/'interiors'/(k+'.json')
    path.write_bytes(json.dumps(m,ensure_ascii=False,separators=(',',':')).encode())
    print(k,len(m['views']),len(m['meshes']),m['suite'])
if __name__=='__main__':
    for i,d in enumerate(profiles):
        if not sys.argv[1:] or d['id'] in sys.argv[1:]:create(d,i)
