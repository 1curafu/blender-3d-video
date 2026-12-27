#!/usr/bin/env python3
"""One render at a time, with a stall watchdog and resume. Standard library only. macOS and Linux only:
it uses fcntl locks and process groups. On Windows run it inside WSL, or run Blender directly and resume by hand.

  render_queue.py --frames 'renders/shot/*.png' --expect 96 -- blender -b s.blend -P scripts/render.py -- renders/shot

The render script itself must skip frames that already exist: that is what makes a retry a resume.
--frames GLOB   finished frames; the watchdog and the resume count look at these (temporary *_part* files are ignored)
--expect N      how many frames there should be; without it the exit code decides
--stall S       kill the render when no new frame and no log output appears for S seconds (default 900)
--tries N       attempts before giving up (default 4)
--slots N       renders allowed at once on this machine (default 1)
--log FILE      append the render's output here (default: render.log)
Exit code 0 only when every expected frame exists and is not empty."""
import argparse, fcntl, glob, os, signal, stat, subprocess, sys, time

p = argparse.ArgumentParser(usage=__doc__)
p.add_argument('--frames'); p.add_argument('--expect', type=int); p.add_argument('--stall', type=float, default=900)
p.add_argument('--tries', type=int, default=4); p.add_argument('--slots', type=int, default=1); p.add_argument('--log', default='render.log')
p.add_argument('cmd', nargs=argparse.REMAINDER)
a = p.parse_args(); cmd = a.cmd[1:] if a.cmd[:1] == ['--'] else a.cmd
if not cmd or (a.expect and not a.frames): p.error('need a command after --, and --frames together with --expect')

def say(*x): print(time.strftime('%H:%M:%S'), *x, flush=True)
def done():
    return sum(1 for f in glob.glob(a.frames) if '_part' not in f and os.path.getsize(f) > 0) if a.frames else 0

def lock_file(i):  # private folder, no links followed, nothing truncated
    d = os.path.expanduser('~/.cache/blender-render'); os.makedirs(d, mode=0o700, exist_ok=True)
    fd = os.open(os.path.join(d, f'slot-{i}.lock'), os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_CLOEXEC, 0o600); st = os.fstat(fd)
    if not stat.S_ISREG(st.st_mode) or st.st_uid != os.getuid(): os.close(fd); sys.exit(f'unsafe lock file in {d}')
    return os.fdopen(fd, 'r+')

def take_slot():  # flock is released by the system even if this process is killed
    told = False
    while True:
        for i in range(a.slots):
            f = lock_file(i)
            try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB); return f
            except BlockingIOError: f.close()
        if not told: say('waiting for another render to finish'); told = True
        time.sleep(1)

def stop(proc):
    for s in (signal.SIGTERM, signal.SIGKILL):
        try: os.killpg(proc.pid, s)
        except ProcessLookupError: return
        try: proc.wait(10); return
        except subprocess.TimeoutExpired: pass

slot = take_slot(); rc = 1; proc = None
signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
try:
    for t in range(1, a.tries + 1):
        n0 = done(); say(f'try {t}/{a.tries}, frames ready: {n0}' + (f' of {a.expect}' if a.expect else ''))
        if a.expect and n0 >= a.expect: rc = 0; break
        with open(a.log, 'ab') as log:
            proc = subprocess.Popen(cmd, stdout=log, stderr=log, start_new_session=True)
            seen, last = None, time.time()
            while proc.poll() is None:
                time.sleep(1); now = (done(), os.path.getsize(a.log))
                if now != seen: seen, last = now, time.time()
                elif time.time() - last > a.stall: say(f'no progress for {a.stall:.0f} s, stopping the render'); stop(proc); break
        n = done(); say(f'exit code {proc.returncode}, new frames: {n - n0}')
        if (n >= a.expect) if a.expect else proc.returncode == 0: rc = 0; break
        time.sleep(2)
finally:
    if proc and proc.poll() is None: stop(proc)
say('DONE' if rc == 0 else f'FAILED, see {a.log}'); sys.exit(rc)
