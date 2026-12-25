"""Update only the final 44 models. Keep existing localised text and photo credits."""
from pathlib import Path
import json
from fleet44 import TYPES
from make_thumb import main as card
from build_silhouettes import silhouette

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'
def read(p):return json.loads(p.read_bytes())
def save(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def tr(zh,en,ja):return dict(zh=zh,en=en,ja=ja)
names={
 'overview':tr('外觀','Exterior','外観'),'fuselage':tr('機身','Fuselage','胴体'),
 'cockpit':tr('駕駛艙','Flight deck','操縦室'),'windshield':tr('駕駛艙風擋','Windscreen','風防'),
 'wing':tr('主翼','Wing','主翼'),'wingtip':tr('翼尖','Wingtip','翼端'),
 'engine':tr('動力系統','Powerplant','動力装置'),'vstab':tr('垂直尾翼','Fin','垂直尾翼'),
 'hstab':tr('水平尾翼','Tailplane','水平尾翼'),'gear':tr('起落架','Landing gear','降着装置')}
def integrate(item):
    key=item['id']
    a=TYPES[key]
    l,w,h=a.size
    j=ROOT/f'models/{key}.json'
    m=read(j)
    image=ROOT/f'assets/thumb_{key}.png'
    item.update(has3d=True,thumb=f'assets/thumb_{key}.png')
    if not image.exists() or image.stat().st_mtime<j.stat().st_mtime:
        card(str(j),str(image),True)
        silhouette(key)
    path=DATA/f'{key}.json'
    d=read(path)
    concept=m['meta']['concept']
    if concept:
        if key=='c929':
            d['sub']=tr('概念示意｜以早期 CR929 方案為比例參考，現行設計可能變動。','Concept study based on the earlier CR929 proposal. The design may change.','初期の CR929 案を参考にした概念図。現行設計とは異なる場合があります。')
            d['sources']=list(dict.fromkeys(d.get('sources',[])+['https://m.comac.cc/mt/202104/08/t20210408_7312816.shtml','https://english.comac.cc/news/latest/202607/24/t20260724_7405767.shtml']))
            d['specifications']['尺寸']=[['全長','63.3 m (CR929)'],['翼展','61.2 m (CR929)'],['機高','17.9 m (CR929)']]
            item['span']='61.2 m (CR929)'
        else:
            d['sub']=tr('假想外形｜未公布定型三視圖，比例、配置及動作僅供示意。','Speculative study. Proportions, layout and motion are illustrative.','想像図。寸法、配置、動作はいずれも仮のものです。')
            d['sources']=list(dict.fromkeys(d.get('sources',[])+['https://www.cenr.com.cn/qyyw/gyqy/2024/12/20/201533.html']))
        item['tagline']=d['sub']
    else:
        dims=dict(d['specifications'].get('尺寸',[]))
        dims['翼展']=item['span']=f'{w:g} m'
        dims['全長']=f'{l:g} m'
        dims['機高']=f'{h:g} m'
        d['specifications']['尺寸']=list(dims.items())
    if key=='p2012stol':
        engine=dict(d['specifications'].get('發動機',[]))
        engine['型號']='2 × Continental GTSIO-520-S'
        d['specifications']['發動機']=list(engine.items())
    fixed=m['meta']['fixedGear']
    n=m['meta']['engines']
    b=a.power[0]
    style=a.tail[-1]
    tail={'twin':tr('雙垂尾','twin fins','双垂直尾翼'),'tee':tr('T 型尾翼','T-tail','T字尾翼'),
        'vee':tr('V 型尾翼','V-tail','V字尾翼'),'radar':tr('前掠垂尾與雷達罩','forward-swept fin and radome','前進角を持つ垂直尾翼とレドーム'),
        'endplates':tr('水平尾翼上的端板','tailplane endplates','水平尾翼の端板')}.get(style,tr('單垂尾','single fin','単垂直尾翼'))
    span='' if concept else f'{w:g} m'
    power=tr(f'{n} 具引擎','{} engine{}'.format(n,'' if n==1 else 's'),f'エンジン {n} 基')
    if b:
        b='8 + 6' if key=='an70' else '4 + 4' if key=='an22' else str(b)
        power=tr(f'{n} 組 {b} 葉螺旋槳',f'{n} × {b}-blade propeller',f'{b} 枚羽根のプロペラ {n} 組')
    spec=dict(d['specifications'].get('發動機',[])).get('型號','')
    if spec and not concept:
        power={q:f'{spec} · {x}' for q,x in power.items()}
    notes={
     'overview':d['sub'],'fuselage':d['sub'],
     'cockpit':tr('從側面看風擋下緣與機鼻的高差，辨認駕駛艙位置。','Compare the lower windscreen edge with the nose profile to locate the flight deck.','側面から風防の下端と機首の高低差を比べてください。'),
     'windshield':tr('切到正面，對照中央風擋、窗柱和側窗的角度。','View head-on to compare the central panes, pillars and side glazing.','正面から風防の中央部、窓柱、側窓の角度を見比べてください。'),
     'wing':tr(f'翼展 {span}。從後方觀察後緣舵面。',f'Span {span}. Inspect the trailing-edge surfaces from aft.',f'翼幅 {span}。後方から後縁の舵面を確認できます。'),
     'wingtip':tr('沿翼展方向觀察翼弦、厚度及航行燈的位置。','Follow the taper and thickness out to the navigation lights.','翼端灯まで翼弦と厚みの変化を追ってみてください。'),
     'engine':power,
     'vstab':tr(tail['zh']+'。從後方觀察機尾兩側輪廓。','Look aft for the '+tail['en']+' configuration.',tail['ja']+'。後方から尾部の形を確認できます。'),
     'hstab':tr('由側面觀察尾翼高度，轉動升降舵可對照固定翼面和活動後緣。','Compare the height of the tailplane and the motion of its trailing edge.','側面から尾翼の高さと後縁の動きを比較できます。'),
     'gear':tr('固定起落架，起飛後仍保持伸出。','Fixed gear remains exposed in flight.','固定脚は離陸後も露出します。') if fixed else
            tr('可收放起落架。用滑桿觀察輪組與輪艙蓋的相對動作。','Move the slider to compare wheel and door motion during retraction.','スライダーで脚と扉の格納動作を観察できます。')}
    parts=d.setdefault('parts',{})
    for part,name in names.items():
        if style=='vee' and part in ('vstab','hstab'):
            name=tr('腹鰭','Ventral fins','腹びれ') if part=='vstab' else tail
        desc=d['sub'] if concept else notes[part]
        parts.setdefault(part,dict(name=name,en=name['en'],summary=desc,specs=[],fact={},bullets=[],images=[]))
    d['partOrder']=list(dict.fromkeys(d.get('partOrder',[])+list(parts)))
    save(path,d)

if __name__=='__main__':
    fleet=read(DATA/'fleet.json')
    sil=read(DATA/'silhouettes.json')
    for item in fleet['aircraft']:
        key=item['id']
        if key in TYPES:
            integrate(item)
            sil[key]=dict(s=key,span=None if key=='c939' else TYPES[key].size[1])
    save(DATA/'fleet.json',fleet)
    (DATA/'silhouettes.json').write_text(json.dumps(sil,ensure_ascii=False,separators=(',',':')),encoding='utf8')
