"""Prepare paired local viewer tests with no deployed instrumentation.

python tools/bench_viewer.py b717 b727 --baseline HEAD --channel reverse
Use the existing preview tab. Compare model data and viewer.js while keeping
the same current styles, shared libraries, camera and control input.
"""
import argparse
import json
from pathlib import Path
import re
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'models_src' / 'viewer_perf'
URL = '/models_src/viewer_perf/'

PROBE = """
const bench = (() => {
  const channel = __CONTROL__, times = [], costs = [];
  let first, start, prev, peak = 0, paused = document.hidden, range;
  document.addEventListener("visibilitychange", () => { if(document.hidden)paused=true; });
  const pct = a => a.slice().sort((x,y)=>x-y)[Math.ceil(.95*a.length)-1].toFixed(1);
  return (renderer, controls, began) => {
    const now=performance.now();
    if(!first) {
      first=now;
      start=now+850;
      range=document.querySelector('input[data-control="'+channel+'"]');
      if(!range || !controls[channel]) throw Error("Missing control "+channel);
    }
    if(now<start)return;
    if(prev) {
      times.push(now-prev);
      costs.push(now-began);
    }
    prev=now;
    const t=now-start;
    peak=Math.max(peak,controls[channel].now);
    if(t<3000 || (times.length<18 && t<6500)) {
      range.valueAsNumber=peak<.99 && t<5000 ? 1 : 0;
      range.dispatchEvent(new Event('input',{bubbles:true}));
      return;
    }
    start=Infinity;
    const r=renderer.info.render;
    const limited=paused || times.length<18 || +pct(times)>500;
    parent.postMessage({id:MODEL_ID,w:innerWidth,h:innerHeight,
      first:Math.round(first),frames:times.length,p95:pct(times),
      fps:Math.round(1000*times.length/times.reduce((a,b)=>a+b,0)),
      cpu:pct(costs),slow:times.filter(x=>x>=50).length,
      calls:r.calls,triangles:r.triangles,peak:peak.toFixed(2),limited
    },location.origin);
  };
})();
"""

PAGE = """<!doctype html><html lang="zh-Hant"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>機型效能檢查 · SKY ARCHIVE</title>
<style>
*{box-sizing:border-box;scrollbar-width:none}body{background:#081b31;color:#ebf6ff;font:14px system-ui;margin:18px auto;width:min(98%,1100px)}
h1{font-size:21px}h1 small{font:12px monospace;color:#89cdfa}
main{height:40vh;position:relative;overflow:hidden;background:#0c253e}
iframe{border:0;position:absolute;transform-origin:top left;pointer-events:none}
table{border-collapse:collapse;width:100%;font:13px monospace;white-space:nowrap}
td,th{padding:7px;text-align:right;border-bottom:1px solid #274561}
tr:nth-child(even){color:#81d6ff}p{line-height:1.6;color:#bfdaef}
#results{overflow:auto}#state{color:#89e2fc}
</style>
<h1>機型效能檢查　<small>SKY ARCHIVE / LOCAL</small></h1>
<p id="state" role="status"></p><main></main>
<p>手機欄只模擬視窗尺寸。首幀為首次提交繪製的時間，單位毫秒。P95 為第 95 百分位。若分頁隱藏、樣本不足或 P95 超過 500 毫秒，標記「受限」，請另以實機驗收。</p>
<div id="results"><table><thead><tr><th>機型</th><th>畫面</th><th>版本</th><th>首幀</th><th>FPS</th><th>P95</th><th>程式 P95</th><th>≥50 ms</th><th>繪製次數</th><th>三角面</th><th>行程</th></tr></thead><tbody></tbody></table></div>
<script>
const cases=[], header=document.querySelector('#state'), main=document.querySelector('main');
for(let i=0;i<__RUNS__;i++)
 for(const id of __PLAN__)for(const [w,h] of [[1280,720],[390,844],[820,1180]])
  for(const mode of (i%2===0?['before','after']:['after','before']))cases.push({id,w,h,mode});
let pos=0, timer, frame;
function next(){
 if(pos===cases.length){header.textContent='完成 '+pos+' 組測試，請比對各機型的新舊結果。';return}
 const {id,w,h,mode}=cases[pos];
 header.textContent=(pos+1)+' / '+cases.length+'　'+id.toUpperCase()+'　'+w+' × '+h+'　'+(mode==='after'?'新版':'舊版')+'　測試 __CHANNEL__';
 frame=document.createElement('iframe');
 frame.width=w;frame.height=h;
 const s=Math.min(main.clientWidth/w,main.clientHeight/h);
 frame.style.transform='scale('+s+')';frame.style.left=(main.clientWidth-s*w)/2+'px';
 frame.src=mode+'.html?model='+id+'&cam=-2.55,1.6,8.9,0&run=__STAMP__';
 main.replaceChildren(frame);
 timer=setTimeout(()=>{header.textContent+='　載入逾時，停止測試。'},30000);
}
addEventListener('message',e=>{
 if(e.origin!==location.origin||e.source!==frame.contentWindow||pos>=cases.length)return;
 const c=cases[pos],r=e.data;
 if(r?.id!==c.id||r.w!==c.w||r.h!==c.h||!r.frames)return;
 clearTimeout(timer);
 const tr=document.querySelector('tbody').insertRow();
 for(const cell of [c.id,c.w+'×'+c.h,c.mode==='after'?'新':'舊',r.first,r.limited?'受限':r.fps,r.p95,r.cpu,
   r.slow+'/'+r.frames,r.calls,r.triangles,r.peak>0?r.peak:'無效'])tr.insertCell().textContent=cell;
 pos++;next();
});
next();
</script></html>
"""


def create(args):
    stamp=str(time.time_ns())
    fleet = {a['id'] for a in json.loads((ROOT/'data/fleet.json').read_bytes())['aircraft']}
    if not set(args.ids) <= fleet or not re.fullmatch(r'[a-z0-9_-]+',args.channel):
        raise ValueError('Check model IDs and channel')
    rev = subprocess.check_output(['git','rev-parse','--verify','--end-of-options',
                                   args.baseline+'^{commit}'],cwd=ROOT).decode().strip()
    template=(ROOT/'viewer.html').read_text(encoding='utf-8')
    for mode in ('before','after'):
        def source(path):
            if mode=='after' or args.compare_batches:
                return (ROOT/path).read_bytes()
            return subprocess.check_output(['git','show',rev+':'+path],cwd=ROOT)
        for k in args.ids:
            for folder in ('data','models'):
                path=folder+'/'+k+'.json'
                dest=OUT/mode/path
                dest.parent.mkdir(parents=True,exist_ok=True)
                raw=source(path)
                if args.compare_batches and mode=='before' and folder=='models':
                    model=json.loads(raw)
                    if not model['meta'].get('rigidBatches',model['meta'].get('format')==2):
                        raise ValueError('Model already unbatched: '+k)
                    model['meta']['rigidBatches']=False
                    raw=json.dumps(model,ensure_ascii=False,separators=(',',':')).encode()
                dest.write_bytes(raw)
        script=source('js/viewer.js').decode('utf-8')
        tick='function tick(now = performance.now()){'
        render='renderer.render(scene, camera);'
        for folder in ('models','data'):
            key=folder+'/${MODEL_ID}.json'
            if key not in script:
                raise ValueError('Viewer source changed: '+key)
            script=script.replace(key+'?',URL+mode+'/'+key+'?run='+stamp+'&')
        if tick not in script or 'localStorage.setItem("hangar_recent",' not in script:
            raise ValueError('Check viewer hooks')
        script=script.replace('localStorage.setItem("hangar_recent",','void (')
        script=script.replace('localStorage.getItem("hangar_edit_" + MODEL_ID)','null')
        script=script.replace(tick,PROBE.replace('__CONTROL__',json.dumps(args.channel))+
                              '\n  '+tick+'\n    const began=performance.now();')
        at=script.rindex(render)+len(render)
        script=script[:at]+'\n    bench(renderer,articulation,began);'+script[at:]
        (OUT/(mode+'.js')).write_text(script,encoding='utf8')
        html=template.replace('<head>','<head><base href="/">')
        html,n=re.subn(r'js/viewer\.js\?v=[\d.]+',URL+mode+'.js?run='+stamp,html)
        assert n==1
        (OUT/(mode+'.html')).write_text(html,encoding='utf8')
    page=PAGE.replace('__PLAN__',json.dumps(args.ids)).replace('__RUNS__',str(args.runs))
    label='合併繪製前後' if args.compare_batches else rev[:8]+' 與本機'
    page=page.replace('__CHANNEL__',args.channel).replace('__STAMP__',stamp)
    (OUT/'index.html').write_text(page.replace('SKY ARCHIVE / LOCAL',label),encoding='utf8')
    print(rev[:8], 'http://localhost:8000'+URL+'index.html?run='+stamp)


if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('ids',nargs='+')
    args.add_argument('--baseline',default='HEAD')
    args.add_argument('--compare-batches',action='store_true',
                      help='compare current aircraft with and without rigidBatches')
    args.add_argument('--channel',default='reverse')
    args.add_argument('--runs',type=int,default=2,choices=range(1,6))
    create(args.parse_args())
