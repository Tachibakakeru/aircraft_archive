"""Special transport, historical and limited-evidence interior studies, in metres."""
from importlib import import_module
import json
import sys

from ga_interiors import GA, ROOT

GROUPS = {
    'classic': 'b741 b742 b743 b74s b701 b701b b702 b703 b707 b703c b704 b721 b721c b721qc b727 b722a b722f dc91 dc92 dc9 dc94 dc95 md81 md80 md83 md87 md88 md90 concorde',
    'freight': 'beluga belugaxl dreamlifter b763f b77f atr72f',
    'galaxy': 'c5a c5b c5c c5m',
    'heavy': 'an8 an12 an22 an70 an124 an225',
    'regional': 'an2 an10 an14 an24 an28 an38 an140',
    'transport': 'an26 an30 an32 an132 an71 an72 an74',
    'jet': 'an148 an158 an178',
    'concept': 'c929 c939',
}
BUILDERS = {k: group for group, keys in GROUPS.items() for k in keys.split()}


# Qualify inferred or combined configurations in the viewer, too.
STUDIES = {
    'an71': ['依 An-72 與史料推估，任務艙為示意',
             'Based on An-72 and historical records · Illustrative stations',
             'An-72と史料から推定した任務区画'],
    'an74': ['An-74-200 前艙與 An-74D 會客艙合併展示',
             'An-74-200 deck with An-74D lounge',
             'An-74-200 操縦室と An-74D ラウンジの組み合わせ'],
    'c5c': ['航太運輸型 · 航電參考同系 AMP 配置',
            'Space cargo variant · Avionics based on C-5 AMP',
            '宇宙輸送型 · 同系機の AMP 仕様を参考に再現'],
}


class Archive(GA):
    def build(self):
        group = BUILDERS[self.id]
        meta = import_module('arc_' + group).build(self, self.id)
        controls = json.loads((ROOT/'models'/(self.id+'.json')).read_bytes())['controls']
        meta['gear'] = any(c['id']=='gear' for c in controls)
        if self.id in STUDIES:
            meta['study'] = STUDIES[self.id]
        from steering import fit_station
        fit_station(self,group)
        labels = meta['labels']
        assert len(self.views) == len(labels) >= 10, self.id
        assert all(len(words)==3 and all(words) for words in labels)
        return dict(format=2, id=self.id, archive=True, group=group, units='m',
                    views=self.views, displays=self.displays, rig=self.rig,
                    meshes=self.meshes, **meta)


if __name__ == '__main__':
    out = ROOT/'models/interiors'
    out.mkdir(exist_ok=True)
    for k in sys.argv[1:] or BUILDERS:
        model = Archive(k).build()
        from thrust_archive import fit as fit_thrust
        fit_thrust(k, model)
        from deck550 import refit
        refit(k,model)
        (out/(k+'.json')).write_bytes(json.dumps(model,separators=(',',':')).encode())
        print(k, model['deck'], len(model['views']), len(model['rig']), model['seats'], flush=True)
