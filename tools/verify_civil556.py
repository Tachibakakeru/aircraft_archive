"""Check the actual paired exports and write source/QA notes for civil batch 556."""
from collections import Counter
from pathlib import Path
import json, struct, sys
from catalog556 import M, D, W, ROOT, IDS, read, aircraft, name


def check_glb(file):
    with file.open('rb') as stream:
        magic, version, size, n, tag = struct.unpack('<4sIII4s',stream.read(20))
        assert (magic, version, size, tag) == (b'glTF',2,file.stat().st_size,b'JSON'),file
        doc = json.loads(stream.read(n))
        length, kind = struct.unpack('<I4s', stream.read(8))
        assert kind == b'BIN\0' and length + stream.tell() == size
        assert doc['meshes'] and doc['nodes'] and doc['scenes']
        for view in doc['bufferViews']:
            assert view.get('byteOffset',0) + view['byteLength'] <= length
        animated = {c['target']['node'] for action in doc['animations'] for c in action['channels']}
        assert animated and max(animated)<len(doc['nodes'])
        return len(animated)


def verify(report):
    models=aircraft()
    refs={k:v for f in Path(__file__).parent.glob('refs556_*.json') for k,v in read(f).items()}
    entries=read(D/'fleet.json')['aircraft']
    assert Counter(x['id'] for x in entries).most_common(1)[0][1]==1
    sky=read(D/'silhouettes.json')
    issues=[]
    totals=Counter()
    notes=['# 民用機型 A、B、C 三組 · v556','',
           '每型提供獨立的機外與內裝場景。圖說、艙內站位和機構行程用於辨識與互動教學。大型客機以代表性客艙區段示範，不涵蓋每一家營運人的座椅排法。單座工作機展示設備與駕駛席。','',
           '## 如何讀取檢核結果','',
           '外形圖包含原廠三視圖、家族底圖、剖視或次級資料。無法取得對應次型三視圖的項目另註。來源連結僅用於查證，沒有把外部實機照片或商標貼進模型。','',
           '姿態數取自站內動畫矩陣的網格掃描。新接觸指活動途中才開始相交的網格對。中立位本來就接合的鉸鏈、軸承、密封件另計。此離散檢查不保證所有連續位置、任意多通道組合都無交疊。GLB 欄為有動畫的節點數（外／內）。','']
    for i,d in enumerate(models):
        k=d['id']
        if i%10==0:notes+=['## '+ 'ABC'[i//10]+' 組','']
        file=M/(k+'.json')
        hall=M/'interiors'/file.name
        ref=refs[k]
        q=W/'scan'/file.name
        for path in (ROOT/'assets'/('thumb_'+k+'.png'),ROOT/'assets/silhouettes'/(k+'.png')):
            if not path.exists() or path.stat().st_size<80:issues.append((k,path.name))
        if sky.get(k,{}).get('s')!=k:issues.append((k,'silhouette index'))
        if not any(e['id']==k for e in entries):issues.append((k,'fleet'))
        values=[]
        for ident,source in [(k,file),(k+'_interior',hall)]:
            glb=M/'glb'/(ident+'.glb')
            blend=M/'blender'/(ident+'.blend')
            try:
                values.append(check_glb(glb))
                if not blend.exists() or blend.stat().st_size<20000:issues.append((k,blend.name))
                elif min(blend.stat().st_mtime_ns,glb.stat().st_mtime_ns)<source.stat().st_mtime_ns:issues.append((k,'older '+ident))
            except Exception as exc:
                issues.append((ident,'GLB',str(exc)))
        m,room,data=read(file),read(hall),read(D/file.name)
        assert set(data['partOrder'])==set(data['parts'])
        assert all(set(t['summary'])=={'zh','ja','en'} for t in data['parts'].values())
        assert m['controls'] and room['rig'] and data['sources']
        if not q.exists() or q.stat().st_mtime_ns<max(file.stat().st_mtime_ns,hall.stat().st_mtime_ns):issues.append((k,'scan'))
        if not q.exists():continue
        tests=read(q)
        nums=[]
        for side in ('outer','inner'):
            scan=tests[side]
            totals[side]+=scan['poses']
            nums.append(scan['poses'])
            additional=[b for b in scan['contacts'] if not b[4]]
            if additional:issues.append((k,side,len(additional),additional[0][:4]))
            totals['new']+=len(additional)
        links=['['+title+'](<'+ref[key]+'>)'for key,title in (('manual','手冊或技術文件'),('drawing','圖面'),('photo','實機照片'),('yearSource','年代')) if ref.get(key)]
        links+=['[參考 '+str(i)+'](<'+url+'>)'for i,url in enumerate(data['sources'],1) if url not in ref.values()]
        notes+=['### '+name(d),'',d['notes'],'',ref['notes'],'',
                ' · '.join(links),'',
                f"機外通道 {len(m['controls'])}，內裝關節 {len(room['rig'])}，機外／內裝姿態 {nums[0]}／{nums[1]}，GLB {'／'.join(map(str,values))}。",'']
        totals['rig']+=len(room['rig'])
    print(totals)
    for item in issues:print(item)
    if report:
        assert not issues, 'resolve issues before writing report'
        (ROOT/'docs/civil556.md').write_text('\n'.join(notes),encoding='utf8')
    return not issues

if __name__=='__main__':
    sys.exit(not verify('--report' in sys.argv))
