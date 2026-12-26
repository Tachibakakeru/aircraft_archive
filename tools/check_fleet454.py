"""python tools/check_fleet454.py [--workers 4] [--stage baseline] [ids...]
Batch background mesh checks, with hash-bound reports and resumable jobs."""
from pathlib import Path
import hashlib, json, sys, subprocess, concurrent.futures, argparse, os
ROOT=Path(__file__).resolve().parents[1]
QA=ROOT/'models_src/qa454'
sys.path.insert(0,str(ROOT/'tools'))
def digest(k):
    return hashlib.sha256((ROOT/f'models/{k}.json').read_bytes()).hexdigest()

if __name__=='__main__' and '--' in sys.argv:
    from check_legacy452 import scan
    stage,k=sys.argv[sys.argv.index('--')+1:]
    out=QA/stage
    sig=digest(k)
    # Baseline labels were measured from the old blend and cannot be applied to a new export by index.
    labels=QA/f'labels/{k}.json'
    scan(k,100,out,json.loads(labels.read_bytes())['objects'] if stage=='named' else None)
    assert sig==digest(k),f'{k} changed during scan'
    (out/(k+'.sha')).write_text(sig)
elif __name__=='__main__':
    from check_legacy_exports import LENGTH
    ids=[r['id'] for r in json.loads((ROOT/'data/fleet.json').read_bytes())['aircraft'] if r['id'] not in LENGTH]
    parser=argparse.ArgumentParser()
    parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--stage',choices=('baseline','named','after'),default='baseline')
    parser.add_argument('models',nargs='*')
    opts=parser.parse_args()
    out=QA/opts.stage
    out.mkdir(exist_ok=True,parents=True)
    def worker(k):
        assert k in ids,k
        sig=out/(k+'.sha')
        if sig.exists() and sig.read_text()==digest(k) and (out/(k+'.qa')).exists():return
        if opts.stage=='baseline' and sig.exists():raise ValueError(f'Baseline already exists for {k}. Use --stage after.')
        with (out/(k+'.log')).open('wb') as f:
            result=subprocess.run([os.getenv('BLENDER','D:/blender.exe'),'-b','-t','1','--python-exit-code','1','-P',str(Path(__file__).resolve()),'--',opts.stage,k],stdout=f,stderr=subprocess.STDOUT,cwd=ROOT)
        print(k,result.returncode,flush=True)
        if result.returncode:return k
    with concurrent.futures.ThreadPoolExecutor(opts.workers) as pool:
        failed=list(filter(bool,pool.map(worker,opts.models or ids)))
    if failed:raise SystemExit('Inspect logs: '+', '.join(failed))
