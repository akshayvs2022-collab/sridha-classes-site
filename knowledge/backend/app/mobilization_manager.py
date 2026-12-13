"""Supervisor for the independent knowledge-mobilization worker pool."""
import argparse,os,signal,subprocess,sys,time
from collections import deque

STOP=False
def _stop(_signum,_frame):
    global STOP
    STOP=True

def main():
    parser=argparse.ArgumentParser(description="SRIDHA CLASSES mobilization manager")
    parser.add_argument("--workers",type=int,default=min(32,max(1,int(os.getenv("MOBILIZATION_POOL_SIZE","4")))))
    parser.add_argument("--poll-seconds",type=float,default=max(2,float(os.getenv("MOBILIZATION_POLL_SECONDS","10"))))
    parser.add_argument("--max-restarts",type=int,default=10)
    parser.add_argument("--restart-window",type=int,default=300)
    args=parser.parse_args()
    if not 1<=args.workers<=64: parser.error("--workers must be 1..64")
    signal.signal(signal.SIGTERM,_stop); signal.signal(signal.SIGINT,_stop)
    children={}; history={i:deque() for i in range(args.workers)}; backoff={i:1 for i in range(args.workers)}; disabled=set()
    def start(slot):
        name=f"mobilizer-{slot+1}"
        proc=subprocess.Popen([sys.executable,"-m","knowledge.backend.app.mobilization_worker","--worker-name",name,"--poll-seconds",str(args.poll_seconds)])
        children[slot]=proc
        print(f"[mobilization-manager] started {name} pid={proc.pid}",flush=True)
    for slot in range(args.workers): start(slot)
    try:
        while not STOP:
            now=time.monotonic()
            for slot,proc in list(children.items()):
                code=proc.poll()
                if code is None: continue
                del children[slot]
                if STOP: continue
                h=history[slot]; h.append(now)
                while h and now-h[0]>args.restart_window: h.popleft()
                if len(h)>=args.max_restarts:
                    disabled.add(slot); print(f"[mobilization-manager] slot {slot} disabled after repeated crashes (exit={code})",flush=True); continue
                delay=min(60,backoff[slot]); print(f"[mobilization-manager] slot {slot} exited={code}; restart in {delay}s",flush=True)
                deadline=now+delay
                while not STOP and time.monotonic()<deadline: time.sleep(min(.5,deadline-time.monotonic()))
                if not STOP:
                    backoff[slot]=min(60,backoff[slot]*2); start(slot)
            if len(disabled)==args.workers: raise RuntimeError("All mobilization workers disabled; inspect service")
            time.sleep(1)
    finally:
        print("[mobilization-manager] graceful shutdown",flush=True)
        for proc in children.values():
            if proc.poll() is None: proc.terminate()
        deadline=time.monotonic()+20
        for proc in children.values():
            try: proc.wait(timeout=max(0,deadline-time.monotonic()))
            except subprocess.TimeoutExpired: proc.kill()

if __name__=="__main__": main()
