"""Single entry: exact small budgets then resumable heuristic search."""
import argparse,subprocess,time,sys,signal
from pathlib import Path
HERE=Path(__file__).resolve().parent
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--hours',type=float,default=8);ap.add_argument('--workers',type=int,default=4)
    ap.add_argument('--exact-h',type=int,default=4);ap.add_argument('--skip-exact',action='store_true')
    ap.add_argument('--seed',type=int);ap.add_argument('--output',type=Path,default=HERE/'runs/default')
    args=ap.parse_args()
    if args.hours<=0 or args.workers<1:ap.error('hours/workers must be positive')
    interrupted=False
    def stop(sig,frame):
        nonlocal interrupted
        interrupted=True;print('Waiting for current stage to save and finish...',flush=True)
    signal.signal(signal.SIGINT,stop)
    start=time.monotonic()
    if not args.skip_exact:
        rc=subprocess.call([sys.executable,str(HERE/'exact.py'),'--max-h',str(args.exact_h),'--hours',str(args.hours),'--output',str(args.output/'exact')])
        if rc or interrupted:return rc
    remaining=args.hours-(time.monotonic()-start)/3600
    if remaining<=0:return 0
    cmd=[sys.executable,str(HERE/'search.py'),'--hours',str(remaining),'--workers',str(args.workers),'--output',str(args.output/'search')]
    if args.seed is not None:cmd+=['--seed',str(args.seed)]
    return subprocess.call(cmd)
if __name__=='__main__':sys.exit(main())
