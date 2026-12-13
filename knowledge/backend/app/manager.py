"""Supervisor that maintains a bounded pool of ingestion worker processes."""
import argparse
import os
import signal
import subprocess
import sys
import time
from collections import deque

STOP=False

def _stop(_signum,_frame):
    global STOP
    STOP=True

def _positive_int(value,default,maximum):
    try: parsed=int(value)
    except (TypeError,ValueError): return default
    return min(maximum,max(1,parsed))

def main():
    parser=argparse.ArgumentParser(description="SRIDHA CLASSES worker manager")
    parser.add_argument("--workers",type=int,default=_positive_int(os.getenv("WORKER_POOL_SIZE"),4,64))
    parser.add_argument("--poll-seconds",type=float,default=float(os.getenv("WORKER_POLL_SECONDS","5")))
    parser.add_argument("--max-restarts",type=int,default=_positive_int(os.getenv("WORKER_MAX_RESTARTS"),10,100))
    parser.add_argument("--restart-window",type=int,default=_positive_int(os.getenv("WORKER_RESTART_WINDOW_SECONDS"),300,3600))
    args=parser.parse_args()
    if not 1 <= args.workers <= 64: parser.error("--workers must be between 1 and 64")
    if args.poll_seconds < 1: parser.error("--poll-seconds must be at least 1")

    signal.signal(signal.SIGTERM,_stop)
    signal.signal(signal.SIGINT,_stop)
    children={}
    restart_history={i:deque() for i in range(args.workers)}
    backoff={i:1 for i in range(args.workers)}
    disabled=set()

    def start(slot):
        cmd=[sys.executable,"-m","knowledge.backend.app.worker","--poll-seconds",str(args.poll_seconds)]
        proc=subprocess.Popen(cmd)
        children[slot]=proc
        print(f"[manager] started worker slot={slot} pid={proc.pid}",flush=True)

    for slot in range(args.workers):
        start(slot)

    try:
        while not STOP:
            now=time.monotonic()
            for slot,proc in list(children.items()):
                code=proc.poll()
                if code is None: continue
                del children[slot]
                if STOP: continue
                history=restart_history[slot]
                history.append(now)
                while history and now-history[0] > args.restart_window:
                    history.popleft()
                if len(history) >= args.max_restarts:
                    disabled.add(slot)
                    print(f"[manager] worker slot={slot} disabled after {args.max_restarts} restarts in {args.restart_window}s; exit={code}",flush=True)
                    continue
                delay=min(60,backoff[slot])
                print(f"[manager] worker slot={slot} exited={code}; restarting in {delay}s",flush=True)
                deadline=now+delay
                while not STOP and time.monotonic()<deadline:
                    time.sleep(min(0.5,deadline-time.monotonic()))
                if not STOP:
                    backoff[slot]=min(60,backoff[slot]*2)
                    start(slot)
            if len(disabled)==args.workers:
                raise RuntimeError("All worker slots are disabled; manager stopping for platform restart/inspection")
            time.sleep(1)
    finally:
        print("[manager] stopping worker pool",flush=True)
        for proc in children.values():
            if proc.poll() is None: proc.terminate()
        deadline=time.monotonic()+20
        for proc in children.values():
            remaining=max(0,deadline-time.monotonic())
            try: proc.wait(timeout=remaining)
            except subprocess.TimeoutExpired: proc.kill()
        print("[manager] shutdown complete",flush=True)

if __name__=="__main__":
    main()
