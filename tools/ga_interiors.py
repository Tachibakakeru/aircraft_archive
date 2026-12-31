"""Custom general-aviation and sailplane interiors in metres.

Run python tools/ga_interiors.py [id ...] from the project root.
+X right, +Y up, -Z forward. Exterior and interior have independent frames.
"""
from importlib import import_module
import json
import sys

from executive_interiors import Interior, ROOT

GROUPS = {
    'jet': 'citation hondajet f10x pc24 acj220 visionjet',
    'commute': 'dhc6-400 c408 l410ng p2012 p2012stol denali',
    'train': 'pa28 warrior2 dakota arrow3 da20 pmentor p2010 p2006t',
    'sport': 'xcub carboncub extrang icona5 velise explorer',
    'home': 'rv10 rv14 sling2 slingtsi',
    'sail': 'ask21 ask21b arcus ventus3 as33me',
}
BUILDERS = {k: group for group, keys in GROUPS.items() for k in keys.split()}


class GA(Interior):
    def __init__(self, k):
        self.id = k
        self.meshes, self.rig, self.displays, self.chairs, self.views = [], [], [], [], []

    def build(self):
        group = BUILDERS[self.id]
        meta = import_module('ga_' + group).build(self, self.id)
        controls = json.loads((ROOT/'models'/(self.id+'.json')).read_bytes())['controls']
        meta['gear'] = any(c['id']=='gear' for c in controls)
        from steering import fit_station
        fit_station(self,group)
        labels = meta['labels']
        assert len(self.views) == len(labels) >= 8, self.id
        assert all(len(words)==3 and all(words) for words in labels)
        return dict(format=2, id=self.id, ga=True, group=group, units='m',
                    views=self.views, displays=self.displays, rig=self.rig,
                    meshes=self.meshes, **meta)


if __name__ == '__main__':
    out = ROOT/'models/interiors'
    out.mkdir(exist_ok=True)
    for k in sys.argv[1:] or BUILDERS:
        model = GA(k).build()
        from thrust_ga import fit as fit_thrust
        fit_thrust(k, model)
        import deck548
        deck548.fit(k,model)
        from deck554 import finish
        finish(k,model)
        (out/(k+'.json')).write_bytes(json.dumps(model,separators=(',',':')).encode())
        print(k, model['deck'], len(model['views']), len(model['rig']), model['seats'], flush=True)
