"""727 JT8D internal clamshell installation. Blender background, source c2c9113c.
+X is forward, +Y up, +Z right. Dimensions in metres, representative hardware.
See docs/jet563.md for the selected installation and evidence limits.
"""
import json, sys, shutil, math
from pathlib import Path
from math import sin, cos, pi, tan, radians
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import refine_reversers557 as base
from refine_reversers557 import M, ROOT, Engine, geometry, read_motion, X, vec, STEEL, GREY, BLACK, SATIN
from portable559 import output
from reverse561 import paths

W = ROOT/'models_src/review563'
ORIG = W/'original'
TRI = ('b721','b721c','b721qc','b727','b722a','b722f')
METAL = [.37,.405,.45]
HEAT = [.24,.218,.19]
EDGE = [.56,.59,.63]
PANEL = [.243,.259,.272]
TAG = 'JT8D '
AXIAL = radians(40)
HINGE = .180


class Retrofit(Engine):

    def __init__(self, k):
        self.k = self.key = k
        ORIG.mkdir(parents=True, exist_ok=True)
        for f in paths(k):
            if not (ORIG/f.name).exists():
                assert not json.loads((M/paths(k)[0]).read_bytes())['meta'].get('rev563')
                shutil.copyfile(M/f, ORIG/f.name)
        self.raw = (ORIG/(k+'.glb')).read_bytes()
        self.doc, _ = read_motion(self.raw)
        self.nodes = {n['name']:n for n in self.doc['nodes']}
        self.m = json.loads((ORIG/(k+'.json')).read_bytes())
        assert self.m['meta'].get('rev561') and not self.m['meta'].get('rev563')
        self.old = [s for s in self.m['surfaces'] if s.get('channel')=='reverse']
        driver = self.old[0]
        self.scale = self.nodes[driver['id']]['translation'][0] / driver['pv'][0]
        self.offset = np.zeros(3)
        self.mount = None
        self.serial = 0
        self.prefix = ''
        self.extra, self.remove, self.discard = [], [], []
        self.fixed = self.m['parts']['engine']
        self.finish = 'Exhaust 563'
        self.m['meta']['rev563'] = True
        # Draw opaque details together per part, hinge and stroke in the viewer.
        # Keep authored mesh identities in all three deliverables.
        self.m['meta']['rigidBatches'] = True

    def centre(self, station):
        pair = [s for s in self.old if s['id'].startswith('bucket_'+station)]
        assert len(pair)==2
        return np.mean([s['pv'] for s in pair],axis=0)*self.scale

    def remove_old(self):
        for s in self.old:
            self.discard.append(s['id'])
            children = {self.doc['nodes'][j]['name'] for j in self.nodes[s['id']]['children']}
            assert children == {e['name'] for e in s['e']}
            self.discard.extend(children)
        self.m['surfaces'] = [s for s in self.m['surfaces'] if s.get('channel')!='reverse']

    def finish_model(self):
        self.m['surfaces'].extend(self.extra)
        assert len(self.extra)==len(self.old)*(4 if self.k=='b717' else 1)
        assert len(set(self.discard))==len(self.discard)
        assert set(self.discard).issubset(self.nodes)
        output(self,W)

    def ribbon(self, target, name, rows, color):
        # Closed quadrilateral sections. Separate face normals at the four
        # longitudinal creases, continuous across the curved spans.
        a = np.array(rows)
        n = len(a)
        assert a.shape==(n,4,3)
        f = []
        v = []
        for j in range(4):
            k = len(v)
            v.extend(a[:,[j,(j+1)%4]].reshape(-1,3))
            for b in range(k,k+2*n-2,2):
                f.extend(((b,b+2,b+3),(b,b+3,b+1)))
        for end,idx in [(0,[0,1,2,3]),(-1,[3,2,1,0])]:
            b = len(v)
            v.extend(a[end,idx])
            f.extend(((b,b+1,b+2),(b,b+2,b+3)))
        return self.mesh(target,name,v,f,color)

class Clamshell(Retrofit):
    def build(self):
        base.TAG = self.fixed_prefix = TAG
        self.remove_old()
        self.cut(('TR ', 'Exhaust lip'))
        for station in 'LRC':
            self.nozzle(station)
        self.finish_model()

    def nozzle(self, station):
        centre = station=='C'
        # The centre installation is clocked a quarter turn, including the
        # fairings and trunnions. Its exit is wider than the two pod exits.
        phase = pi/2 if centre else 0
        o = self.centre(station)
        H = self.fixed
        shell = .588 if centre else .50
        r = .406 if centre else .332
        join = .877 if centre else .883
        advance = self.k in ('b722a','b722f')
        def outside(x):
            return shell * (.821+.179*x/join)
        def ring(name, curve, color, count=80):
            # Section order is rear to front along the outside.
            self.sector(H,name,o,[(-x,radius) for x,radius in reversed(curve)],color,n=count,closed=True)
        # End the previously flat grey nozzle in a recessed dark duct.
        if centre:
            ring('Tail collar',[(.875,.588),(.912,.642),(1.045,.704),(1.045,.546),(.875,.503)],METAL)
            ring('Core annulus',[(.888,.504),(.967,.536),(.968,.118),(.903,.153)],BLACK)
            ring('Centre plug',[(.818,.0006),(.839,.072),(.896,.152),(.964,.163),(.958,.0006)],GREY)
            for i in range(25):
                t = i*math.tau/25
                self.ribbon(H,'Rear stator',[
                    [o+x*X+h*vec(t+alpha+twist) for x,alpha in
                     [(.932,.039),(.932,.074),(.902,.023),(.902,-.023)]]
                    for h,twist in [(.151,0),(.24,.046),(.395,.076),(.509,.096)]],PANEL)
        x0 = HINGE+.024
        x1 = HINGE + r/tan(AXIAL) + .008
        ring('Exhaust tail ring', [(-.015,outside(0)-.006),(.003,outside(0)),
            (x0,outside(x0)),(x0,r+.022),(.036,r+.009),(.014,r*.906),(-.015,r*.91)],PANEL)
        ring('Exit silver edge',[(-.016,outside(0)-.004),(-.009,outside(0)+.002),
             (.017,outside(.017)+.002),(.018,outside(.018)-.002),(-.016,outside(0)-.009)],EDGE)
        ring('Forward shroud',[(x1,outside(x1)),(join,shell),(join,r+.078),
            (x1+.061,r+.039),(x1,r+.023)],METAL)
        for x in ([x1+.023,.766,.841] if advance else [x1+.023,.815]):
            ring('Shroud joint',[(x,outside(x)+.001),(x+.009,outside(x+.009)+.001),
                (x+.009,outside(x+.009)-.003),(x,outside(x)-.003)],GREY)
        end = 1.038
        for j in (0,1):
            a = phase + j*pi
            # Local radial vector points at a bank, tangent at its hinge.
            T = vec(a+pi/2)
            Y = vec(a)
            pivot = o+X*HINGE
            def span(dst,name,lo,hi,fn,col,n=24):
                self.ribbon(dst,name,[[o+x*X+h*vec(a+t) for x,h in fn(t)]
                                      for t in np.linspace(lo,hi,n+1)],col)
            def section(l,h,lower):
                return [(l,outside(l)),(h,outside(h)),(h,lower),(l,lower)]
            def end_x(t):
                return HINGE + (r/tan(AXIAL))*cos(t)-.009
            span(H,'Side bridge',end,pi-end,lambda t:section(x0,x1,r+.023),PANEL)
            span(H,'Forward reveal',-end,end,lambda t:section(end_x(t),x1,r+.023),METAL,48)
            for t in [-end,end]:
                span(H,'Cascade rim',t-.017,t+.017,lambda u:section(x0,x1,r+.018),EDGE,3)
            # The vanes turn toward +X at the outlet. Plenum and axial webs
            # follow the curved aperture, leaving a clear bore at idle.
            for i in range(9):
                def vane(t):
                    width = end_x(t)-x0
                    x = x0+(i+.40)*width/9
                    b = .65*width/9
                    e = .098*width/9
                    return [(x+b-e,outside(x)-.008),(x+b+e,outside(x)-.008),
                            (x+e,r+.021),(x-e,r+.021)]
                span(H,'Cascade vane',-end,end,vane,STEEL if i%3 else METAL,48)
            for u in (-.68,-.34,0,.34,.68):
                span(H,'Grille divider',u-.009,u+.009,
                     lambda t:section(x0,end_x(t),r+.015),PANEL,2)
            # Recessed shaft, race and inspection cover on the side bridge.
            self.rod(H,'Shaft',pivot+T*(r*.90),pivot+T*(outside(HINGE)+.018),.012,STEEL)
            self.rod(H,'Pedestal',pivot+T*(r+.016),pivot+T*(outside(HINGE)+.024),.045,PANEL)
            self.rod(H,'Inspection cap',pivot+T*(outside(HINGE)+.023),
                     pivot+T*(outside(HINGE)+.03),.034,SATIN,24)
            self.rod(H,'Pin recess',pivot+T*(outside(HINGE)+.03),
                     pivot+T*(outside(HINGE)+.032),.012,GREY,8)
            for x in (.109,x1+.05,.786):
                for t in np.linspace(-1.35,1.35,12):
                    q = o+X*x+vec(a+t)*outside(x)
                    self.rod(H,'Flush rivet',q-vec(a+t)*.003,q+vec(a+t)*.002,.006,EDGE,8)
            # Half-shell forward edges meet in a straight seam at full travel.
            # x = y*cot(angle) - gap makes the two leading edges approach the
            # same plane without crossing anywhere along the curved lips.
            D = self.joint('clamshell_'+station+str(j),pivot,T,-AXIAL)
            width = 1.401
            def edge(t,h=r-.011):
                return HINGE+h*cos(t)/tan(AXIAL)-.0019
            # The rolled rear portions sweep along a spherical envelope.
            # A flat rear edge would leave two crescents visible at full reverse.
            def rear(t,h,b):
                return pivot + h*((Y*cos(b)+X*sin(b))*cos(t) + T*sin(t))
            def point(t,x,h):
                return o+x*X+h*vec(a+t)
            def curve(t):
                outer = [rear(t,r,b) for b in np.linspace(-.393,0,13)]
                inner = [rear(t,r-.011,b) for b in np.linspace(-.393,0,13)]
                return (outer + [point(t,edge(t,r)-.010,r),point(t,edge(t)-.010,r-.011)]
                        + inner[::-1])
            # Keep the joins of the cylindrical and spherical faces smooth.
            rows = [curve(t) for t in np.linspace(-width,width,73)]
            faces = []
            count = len(rows[0])
            for i in range(len(rows)-1):
                for j0 in range(count):
                    a0 = i*count+j0
                    b0 = i*count+(j0+1)%count
                    faces.extend(((a0,a0+count,b0+count),(a0,b0+count,b0)))
            for first,sign in [(0,1),((len(rows)-1)*count,-1)]:
                for i in range(count//2-1):
                    aa,bb,cc,dd = [first+n for n in [i,i+1,count-2-i,count-1-i]]
                    faces.extend(((aa,bb,cc)[::sign],(aa,cc,dd)[::sign]))
            self.mesh(D,'Clamshell',np.vstack(rows),faces,HEAT)
            span(D,'Seal rail',-width,width,
                 lambda t:[(edge(t,r)-.010,r),(edge(t,r),r),
                           (edge(t),r-.011),(edge(t)-.010,r-.011)],STEEL,72)
            # Fitted strips on the downstream faces and stiffeners on the hot side.
            for u in [-1.07,-.68,-.34,0,.34,.68,1.07]:
                span(D,'Brace',u-.009,u+.009,
                    lambda t:[(HINGE+.009,r+.006),(edge(t)-.018,r+.006),
                              (edge(t)-.018,r-.001),(HINGE+.009,r-.001)],PANEL,2)
            for u in (-.99,-.465,.465,.99):
                span(D,'Heat seam',u-.012,u+.012,
                    lambda t:[(HINGE+.003,r-.010),(edge(t)-.016,r-.010),
                              (edge(t)-.016,r-.014),(HINGE+.003,r-.014)],GREY,2)
            for t in np.linspace(-1.29,1.29,16):
                h = vec(a+t)
                q = point(t,edge(t)-.022,r-.011)
                self.rod(D,'Inner fastener',q-h*.002,q+h*.001,.004,EDGE,8)
            for side in (-1,1):
                # A cheek on each end runs around the shaft. Its two free
                # edges leave room for the opposite cheek throughout travel.
                z = side*(r-.005)*sin(width)
                def point(l,b,d):
                    return pivot+l*(Y*cos(b)+X*sin(b))+T*(z+d)
                for title,lo,hi,colour in [('Bearing shoe',.013,.026,EDGE),
                                           ('Cheek',.025,r*cos(width)+.003,STEEL)]:
                    self.ribbon(D,title,[[point(l,b,d) for l,d in
                        [(lo,.005),(hi,.005),(hi,-.005),(lo,-.005)]]
                        for b in np.linspace(-.01,.665,12)],colour)


class PivotDoors(Retrofit):
    """Keep existing BR715 joints and their tracks. Fit two cranks per door."""
    def build(self):
        base.TAG = self.fixed_prefix = 'BR715 '
        self.drivers = self.old
        self.fittings = []
        self.cut(('TR jack rod','TR jack housing','Tapered tailpipe','Exhaust liner','Exhaust bullet'))
        for station in 'LR':
            self.exhaust(station)
        self.finish_model()

    def exhaust(self,station):
        H = self.fixed
        o = self.centre(station)
        # Outer white faces used to fold across the liner, producing
        # concentric white rings through the hot section. Each piece now
        # terminates at the actual interface instead of closing the duct.
        def shell(title,profile,colour):
            self.sector(H,title,o,[(-x,r) for x,r in reversed(profile)],colour,
                        n=96,closed=True)
        shell('Outer tailpipe',[(1.161,.605),(1.184,.65357),(1.428,.69994),
             (2.565,.91264),(3.438,.95646),(4.118,.96426),(4.118,.944),
             (3.438,.938),(2.565,.89),(1.428,.679),(1.184,.628),(1.165,.602)],
             [.899,.936,.964])
        shell('Nozzle throat',[(1.133,.564),(1.155,.613),(1.184,.646),
              (1.208,.632),(1.188,.578),(1.146,.553)],METAL)
        shell('Hot duct',[(1.143,.562),(1.637,.518),(1.667,.495),
              (1.607,.487),(1.162,.548),(1.139,.555)],GREY)
        shell('Exhaust annulus',[(1.607,.488),(1.644,.504),(1.715,.497),
              (1.715,.281),(1.633,.276)],BLACK)
        shell('Exhaust plug',[(1.152,.0005),(1.154,.022),(1.198,.106),(1.304,.208),
              (1.46,.282),(1.617,.328),(1.675,.344),(1.68,.002)],PANEL)
        for index in range(28):
            t = index*math.tau/28
            self.ribbon(H,'Guide vane',[
                [o+x*X+h*vec(t+alpha+twist) for x,alpha in
                 [(1.655,.042),(1.655,.071),(1.553,.017),(1.553,-.017)]]
                for h,twist in [(.300,0),(.371,.042),(.446,.069),(.50,.088)]],STEEL)
        for j in (0,1):
            # Stationary rub plates cap the existing beam. The fixed end
            # and crank eye use a common lateral plane clear of the plate.
            Z = vec(pi/2 + j*pi)
            for row in (-1,1):
                p = o+.724*Z+row*.019*vec(0)
                self.rod(H,'Wear strip',p+.078*X,p+1.023*X,.014,STEEL,16)
                q = o+.975*X+row*.033*vec(0)
                self.rod(H,'Ram pedestal',q+.687*Z,q+.747*Z,.024,PANEL,24)
                self.rod(H,'Anchor washer',q+.746*Z,q+.749*Z,.021,SATIN,24)
                self.rod(H,'Anchor shaft',q+.749*Z,q+.790*Z,.007,STEEL,20)
                self.rod(H,'Anchor head',q+.790*Z,q+.794*Z,.013,EDGE,8)
        for j in (0,1):
            Y = vec(pi*j)
            T = vec(pi*j+pi/2)
            name = 'bucket_'+station+('-1' if j else '1')
            s = next(t for t in self.old if t['id']==name)
            p = self.scale*np.array(s['pv'])
            drop = np.dot(p-o,Y)
            assert abs(drop-.033)<.00001
            G = []
            self.fittings.append((name,s['pv'],G))
            # Separate rim normals to keep the formed outer panel smooth
            # under grazing light. Retain the precise fork attachment rings.
            old_skin = s['e'].pop(0)
            self.discard.append(old_skin['name'])
            rings = geometry([old_skin])[0].reshape(4,62,3)*self.scale
            skin = []
            for outer in rings[::-1]:
                outer = (outer-o)
                h = np.linalg.norm(outer[0,1:])
                phi = math.atan2(abs(np.dot(outer[0],T)),np.dot(outer[0],Y))
                skin.append([o+outer[0,0]*X+radius*(cos(t)*Y+sin(t)*T)
                             for radius,d in [(h,1),(h-.022,-1)]
                             for t in np.linspace(-phi,phi,61)[::d]])
            self.skin(G,'Pivot door',skin,old_skin['c'][:3],True)
            for row,d in [(skin[0],-1),(skin[-1],1)]:
                self.mesh(G,'End face',row,
                          [tri[::d] for n in range(60)
                           for tri in [(n,n+1,120-n),(n,120-n,121-n)]],METAL)
            # The original rolled edge ended in a plane at x=-11 mm. Form
            # the return to meet its mate at the existing full-open angle.
            angle = abs(s['angle'])
            def hem(t,h,section):
                length = (.0023-drop-(h*cos(t)-drop)*cos(angle))/sin(angle)
                return o+X*(length*section-.0108*(1-section))+h*(Y*cos(t)+T*sin(t))
            for label,first,last,delta,colour in [
                    ('Formed lip',0,.78,0,[.38,.465,.591]),
                    ('Seal retainer',.78,.93,.001,STEEL),
                    ('Door seal',.93,1,0,GREY)]:
                self.ribbon(G,label,[
                    [hem(t,h,a) for h,a in [(.52219+delta,last),(.52219+delta,first),
                                              (.50019,first),(.50019,last)]]
                    for t in np.linspace(-1.487,1.487,61)],colour)
            for side in (-1,1):
                Z = T*side
                # Crank moves with the door. Two separate end eyes have
                # bores; keep the piston and its anchors on different parts.
                pin = p + .769*Z
                toe = pin + X*.139 - Y*.0045
                end = pin + X*.975
                self.rod(G,'Pivot cap',pin-Z*.028,pin-Z*.006,.013,METAL,24)
                self.rod(G,'Link',pin-Z*.020,toe-Z*.020,.009,STEEL,16)
                self.rod(G,'Link boss',toe-Z*.030,toe-Z*.015,.014,PANEL,24)
                self.rod(G,'Crank pin',toe-Z*.015,toe+Z*.020,.0065,SATIN,20)
                self.rod(G,'Link fastener',toe+Z*.019,toe+Z*.023,.011,EDGE,8)
                self.rod(G,'Grease point',toe+Z*.022,toe+Z*.026,.004,GREY,8)
                length = np.linalg.norm(end-toe)
                def half(anchor):
                    return self.joint('ram_'+anchor+'_'+name+'_'+str(side),toe,X,0,
                        tether=[name,None,length/self.scale],fixedEnd=(end/self.scale).tolist(),
                        rigidAt=anchor)
                piston, tube = half('start'), half('end')
                self.rod(piston,'Piston',toe+X*.014,toe+X*.631,.0085,EDGE,20)
                # Hollow bore. Leave positive overlap even at maximum travel.
                def sleeve(title,x1,x2,r,colour):
                    bore = .010 if title=='Barrel' else .015
                    self.sector(tube,title,toe,[(-x1,bore),(-x2,bore),(-x2,r),(-x1,r)],
                                colour,n=24,closed=True)
                sleeve('Barrel',.408,length-.016,.0155,PANEL)
                for x in (.409,.434,length-.055):
                    sleeve('Gland',x,x+.014,.0175,SATIN)
                for q,target in [(toe,piston),(toe+length*X,tube)]:
                    self.skin(target,'Eye',[[q+h*Z+r*(X*cos(t)+np.cross(Z,X)*sin(t))
                                  for t in np.linspace(0,math.tau,28,endpoint=False)]
                                  for h,r in [(-.010,.019),(.010,.019),
                                              (.010,.0095),(-.010,.0095)]],STEEL,True,True)
            s['e'][:0] = G

TYPES = TRI+('b717',)
if __name__=='__main__':
    for k in sys.argv[sys.argv.index('--')+1:] or TYPES:
        assert k in TYPES
        (Clamshell if k in TRI else PivotDoors)(k).build()
