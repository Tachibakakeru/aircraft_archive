"""Log all relative mesh contacts. Categories help review, they never suppress a hit."""
import collections
import csv
import json
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
base = Path(sys.argv[1]) if len(sys.argv) > 1 else root/'models_src/qa509'
fleet = json.loads((root/'data/fleet.json').read_bytes())['aircraft']


def classify(left, right):
    if left.startswith(('Tail sweep', 'Tail ribbon', 'Pressure shell')) and right.startswith(('Tail root', 'Horizontal stabilizer', 'Stabilizer')):
        return '尾翼根部與配平接縫'
    if left.startswith(('Load control box', 'Mriya handling')) and right.startswith('Lift') and ' desk ' in right:
        return '裝卸控制箱與面板'
    if left.startswith('AV hub') and right.startswith('Swept blade'):
        return '扇葉與輪轂'
    if left.startswith(('Jack gland', 'Jack piston', 'Track aft', 'Arc guide socket')) and right.startswith(('Chrome shaft', 'Track guide', 'Jack sleeve', 'Arc guide')):
        return '伸縮致動器與滑軌'
    if left.startswith('Door skin') and right.startswith('Door hinge arm'):
        return '門板與鉸臂'
    if left.startswith(('Trunnion bracket', 'Main upright', 'Oleo mount', 'ngear/', 'Sliding leg',
                        'Brake line', 'Cross pin')) or 'trunnion sleeve' in left:
        return '起落架轉軸、管路與伸縮支柱'
    return '待查'


def main():
    tally = collections.Counter()
    contacts = collections.Counter()
    with (base/'contacts.csv').open('w', encoding='utf-8-sig', newline='') as log, \
         (base/'coverage.csv').open('w', encoding='utf-8-sig', newline='') as rows:
        out = csv.writer(log)
        summary = csv.writer(rows)
        out.writerow(['model','scene','group','node1','mesh1','node2','mesh2','rest_pairs','poses_with_contact',
                      'peak_pairs','peak_state','ranges'])
        summary.writerow(['model','scene','poses','candidate_pairs','rest_contacts','new_contacts','motion_export','glb_samples'])
        for item in fleet:
            key = item['id']
            motion = json.loads((base/'sync'/(key+'.json')).read_bytes())
            data = json.loads((base/'scan'/(key+'.json')).read_bytes())
            for scene, field in [('outer','exterior'), ('inner','interior')]:
                part = data[scene]
                added = 0
                for hit in part['contacts']:
                    group = '中立位既有接觸' if hit[4] else classify(hit[1], hit[3])
                    added += not hit[4]
                    contacts[group] += 1
                    out.writerow([key, scene, group, *hit[:7], json.dumps(hit[7]), json.dumps(hit[8])])
                summary.writerow([key,scene,part['poses'],part['pairs'],len(part['contacts'])-added,added,
                                  motion[field],motion['checks'] if scene=='outer' else ''])
                tally.update({scene:part['poses'], field:motion[field], scene+'_new':added, 'pairs':part['pairs']})
            tally.update({'checked':motion['checks']})
    print(len(fleet), dict(tally),dict(contacts))
    if contacts['待查']:
        raise SystemExit('Unreviewed active contact families, inspect contacts.csv')


if __name__ == '__main__':
    main()
