"""InfoManager department supervisor: one independent specialist worker pool per team."""
import argparse,os,signal,subprocess,sys,time
from collections import deque
TEAMS=("deduplication","classification","metadata","rights_provenance","quality_review","database_structuring")
STOP=False
def _stop(_signum,_frame):
    global STOP
    STOP=True

def main():
    parser=argparse.ArgumentParser(description="SRIDHA CLASSES InfoManager supervisor")
    parser.add_argument("--workers-per-team",type=int,default=min(8,max(1,int(os.getenv("INFOMANAGER_WORKERS_PER_TEAM","1")))))
    parser.add_argument("--poll-seconds",type=float,default=max(1,float(os.getenv("INFOMANAGER_POLL_SECONDS","5"))))
    parser.add_argument("--max-restarts",type=int,default=10)
    parser.add_argument("--restart-window",type=int,default=300)
    args=parser.parse_args()
    if not 1<=args.workers_per_team<=8: parser.error("--workers-per-team must be 1..8")
    signal.signal(signal.SIGTERM,_stop); signal.signal(signal.SIGINT,_stop)
    slots=[(team,n) for team in TEAMS for n in range(args.workers_per_team)]
    children={}; history={slot:deque() for slot in slots}; backoff={slot:1 for slot in slots}; disabled=set()
    def start(slot):
        team,n=slot
        name=f"{team}-{n+1}"
        proc=subprocess.Popen([sys.executable,"-m","knowledge.backend.app.infomanager_worker","--team",team,"--poll-seconds",str(args.poll_seconds)])
        children[slot]=proc
        print(f"[infomanager] started team={team} worker={name} pid={proc.pid}",flush=True)
    for slot in slots: start(slot)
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
                    disabled.add(slot); print(f"[infomanager] slot={slot} disabled after repeated crashes (exit={code})",flush=True); continue
                delay=min(60,backoff[slot]); print(f"[infomanager] slot={slot} exited={code}; restarting in {delay}s",flush=True)
                deadline=now+delay
                while not STOP and time.monotonic()<deadline: time.sleep(min(.5,deadline-time.monotonic()))
                if not STOP:
                    backoff[slot]=min(60,backoff[slot]*2); start(slot)
            if len(disabled)==len(slots): raise RuntimeError("All InfoManager workers disabled; inspect service")
            time.sleep(1)
    finally:
        print("[infomanager] graceful shutdown",flush=True)
        for proc in children.values():
            if proc.poll() is None: proc.terminate()
        deadline=time.monotonic()+20
        for proc in children.values():
            try: proc.wait(timeout=max(0,deadline-time.monotonic()))
            except subprocess.TimeoutExpired: proc.kill()
if __name__=="__main__": main()
