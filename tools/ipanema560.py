"""EMB-203 left console, Embraer CIP 203 rev.05 fig.9-1 and 2018 cockpit.
Cabin coordinates are metres (+Y up, -Z forward). Geometry is illustrative.
"""
from collections import defaultdict
import math
import numpy as np
from build_civil539 import P, I, box, mesh, strip, pack
from civil556_utility import strut

# Slightly cranked arms, left to right. The propeller lever moves aft with
# increasing displayed blade pitch. The mixture starts forward at rich.
LANES = [
    ('Throttle', 'power', -.411, .157, .47, -.012),
    ('Propeller lever', 'pitch', -.357, .128, -.45, .001),
    ('Mixture lever', 'mixture', -.303, .105, -.43, .004),
]
SILVER = [.389,.404,.396]
DARK = [.012,.014,.017]
STEEL = [.267,.285,.285]
RED = [.74,.014,.012]
GOLD = [1,.48,.009]
PAINT = [.85,.86,.81]


def placard(g,x,line):
    # Flat stroke lettering on the quadrant. The baseline points forward.
    glyphs={
        'A':'06002026 0323','B':'0600202303 232606','C':'20000626',
        'D':'06001021251606','E':'20000626 0323','F':'200006 0323',
        'H':'0006 0323 2026','I':'0020 1016 0626','L':'000626',
        'M':'0600132026','N':'06002620','O':'0020260600','P':'0600202303',
        'R':'0600202303 1326','S':'200003232606','T':'0020 1016',
        'U':'00062620','X':'0026 0620','Ê':'20000626 0323',
    }
    pts,faces=[],[]
    def stroke(x1,y1,x2,y2):
        n=len(pts)
        a,b=np.array([x1,y1]),np.array([x2,y2])
        dx,dy=(b-a)*.00046/np.linalg.norm(b-a)
        for t,v in [(a,-1),(b,-1),(b,1),(a,1)]:
            u,z=t+v*np.array([-dy,dx])
            pts.append([x+.016+z,.49445,-.158-u])
        faces.extend([(n,n+2,n+1),(n,n+3,n+2)])
    box(g,'label',[x+.016,.49335,-.158],[.017,.0007,.213],DARK)
    for word,center,size in zip(line,(-.076,0,.076),(.00168,.00228,.00168)):
        if word=='CORTE':
            box(g,'cut',[x+.016,.4939,-.158-center],[.017,.0004,.052],RED)
        for i,char in enumerate(word):
            offset=center+(i-(len(word)-1)*.5)*size*4
            for run in glyphs.get(char,'').split():
                path=[(offset+(int(a)-1)*size,(int(b)-3)*.82*size) for a,b in zip(run[::2],run[1::2])]
                for a,b in zip(path,path[1:]):
                    stroke(*a,*b)
            if char=='Ê':
                stroke(offset-size,-.006,offset,-.0076)
                stroke(offset,-.0076,offset+size,-.006)
    mesh(g,'print',pts,faces,PAINT)


def housing(g):
    # A hollow top with three true cut-outs, not black marks under handles.
    def block(pos, size, color=SILVER, name='housing'):
        box(g,name,pos,size,color)

    block([-.357,.430,-.158],[.172,.016,.288],STEEL)
    for x in (-.441,-.273):
        block([x,.462,-.158],[.004,.054,.288])
    for z in (-.300,-.016):
        block([-.357,.462,z],[.164,.054,.004])
    for x in (-.428,-.286):
        for z in (-.283,-.033):
            strut(g,'rivet',[x,.493,z],[x,.495,z],.004,STEEL,16)
            block([x,.4952,z],[.005,.0005,.0012],DARK,'rivet')
    for x,words in zip((-.411,-.357,-.303),[
            ('FECHADA','POTÊNCIA','ABERTA'),('MIN RPM','HELICE','MAX RPM'),('CORTE','MISTURA','RICA')]):
        placard(g,x,words)
        for sign in (-1,1):
            block([x+sign*.0165,.49,-.158],[.021,.006,.288])
            block([x+sign*.0055,.49,-.158],[.001,.006,.112],DARK,'slot')
            block([x,.49,-.158+sign*.1],[.012,.006,.088])
            block([x,.49,-.158+sign*.0555],[.01,.006,.001],DARK,'slot')
        for n in range(9):
            block([x-.014,.4933,-.206+.012*n],[.008 if n%4==0 else .004,.0006,.0013],STEEL,'scale')
        for z in (-.285,-.031):
            block([x,.4934,z],[.021,.0008,.002],STEEL,'limit')
        strut(g,'conduit',[x,.45,-.30],[x,.45,-.561],.005,DARK,12)
        strut(g,'ferrule',[x,.45,-.30],[x,.45,-.318],.008,STEEL,12)
    for x in (-.441,-.273):
        block([x,.49,-.158],[.004,.006,.288])
    # Common cross-shaft below the deck.
    strut(g,'shaft',[-.443,.454,-.158],[-.268,.454,-.158],.0055,STEEL,24)
    # Vent and segmented louvres over the forward end of the quadrant.
    a=[-.292,.579,-.519]
    for end,r,c in [(-.462,.038,SILVER),(-.461,.033,DARK)]:
        strut(g,'vent',a,[-.292,.579,end],r,c,32)
        a=[-.292,.579,end]
    for n in range(-2,3):
        block([-.292+n*.011,.579,-.459],[.003,.061-.008*abs(n),.005],STEEL,'vent')


def handle(g, channel, x, y, z):
    # Radial grip profiles. Gentle facets on the phenolic throttle ball.
    center=np.array([x,y,z])
    def profile(name,levels,color,lobes=0):
        phi=np.arange(48)*math.tau/48
        wave=1-lobes*.06*(1+np.cos(6*phi))
        rings=[center+np.stack((r*wave*np.cos(phi),np.full(48,h),-r*wave*np.sin(phi)),1) for h,r in levels]
        strip(g,name,rings,color,True)

    if channel=='power':
        profile('ball',[(.026*math.sin(t),.026*math.cos(t))
                        for t in np.linspace(-1.54,1.54,19)],[.06,.067,.077])
        profile('collar',[(-.032,.009),(-.025,.011),(-.022,.012)],STEEL)
    elif channel=='pitch':
        # Scalloped yellow transverse grip with a shallow middle groove.
        profile('yellow', [(-.016,.013),(-.012,.024),(-.005,.025),
                           (-.003,.023),(.001,.025),(.009,.023),(.013,.019)],GOLD,1)
        profile('insert',[(.013,.005),(.014,.004)],STEEL)
    else:
        profile('red',[(-.016,.012),(-.011,.021),(-.004,.022),(.007,.022),
                       (.011,.020),(.012,.016),(.010,.014)],RED,1)
        profile('cap',[(.010,.010),(.011,.009)],[.51,.007,.004])
        profile('screw',[(.011,.003),(.012,.0025)],SILVER)


def fit(a):
    assert a['id']=='emb203'
    a['thrust']=dict(mode='manual',gates=[[0,'IDLE'],[1,'FULL']],reverse='none')
    a['labels'][3]=['油門、螺旋槳與混合比','Throttle, propeller & mixture','スロットル・プロペラ・混合比']
    a['views'][3]=dict(eye=[-.318,.865,.009],target=[-.357,.554,-.158],fov=52)
    names={name for name,*_ in LANES}
    a['rig'][:]=[j for j in a['rig'] if j['id'] not in names]
    g=a['meshes']
    g[:]=[e for e in g if e.get('joint') not in names and not e['name'].startswith('Ipa ')
          and e['name']!='203 instrument shroud and reinforced cab red']
    def batch(pieces,joint=None):
        groups=defaultdict(list)
        for e in pieces:
            groups[e['name'],tuple(e['c'])].append(e)
        for (name,color),chunks in groups.items():
            vs,fs=[],[]
            offset=0
            for e in chunks:
                p=P(e)
                vs.append(p)
                fs.append(I(e).astype(int)+offset)
                offset+=len(p)
            p,f=np.vstack(vs),np.vstack(fs)
            # Split sharp edges before the site computes vertex normals.
            if name in ('housing','label','limit','cut','slot','scale','arm'):
                p=p[f.ravel()]
                f=np.arange(len(p)).reshape(-1,3)
            suffix='ipa'+bytes(round(v*255) for v in color[:3]).hex()
            if name=='ball':suffix+='chrome'
            mesh(g,'Ipa '+(joint or 'console')+' '+name+' '+suffix,p,f,color)
            g[-1]['joint']=joint

    pieces=[]
    housing(pieces)
    batch(pieces)
    for name,ch,x,height,start,offset in LANES:
        pv=[x,.454,-.158]
        a['rig'].append(dict(id=name,channel=ch,pv=pv,ax=[1,0,0],angle=-2*start,slide=None))
        pieces=[]
        # Bored bearing around the 11 mm shaft. Arm terminates at the hub.
        t=np.arange(32)*math.tau/32
        rings=[np.array(pv)+np.stack((np.full(32,dx),r*np.cos(t),r*np.sin(t)),1)
               for dx,r in [(-.01,.012),(.01,.012),(.01,.006),(-.01,.006)]]
        strip(pieces,'hub',rings+[rings[0]],STEEL)
        # Flat bent blade: narrow across the slot, broad in side profile.
        curve=[(.009,0),(.054,0),(.060,offset*.14),(height-.036,offset),(height-.011,offset)]
        rings=[np.array(pv)+[dx,h,0]+np.array([[-.002,0,.0075],[.002,0,.0075],[.002,0,-.0075],[-.002,0,-.0075]])
               for h,dx in curve]
        strip(pieces,'arm',rings,SILVER,True)
        handle(pieces,ch,x+offset,.454+height,-.158)
        c,s=math.cos(start),math.sin(start)
        rot=np.array([[1,0,0],[0,c,-s],[0,s,c]])
        for e in pieces:
            pack(e,(P(e)-pv)@rot.T+pv)
        batch(pieces,name)


if __name__=='__main__':
    import json
    from pathlib import Path
    path=Path('models/interiors/emb203.json')
    cabin=json.loads(path.read_bytes())
    fit(cabin)
    path.write_bytes(json.dumps(cabin,ensure_ascii=False,separators=(',',':')).encode('utf-8'))
