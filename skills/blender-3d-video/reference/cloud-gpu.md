# Rendering on rented GPUs or another computer

Learned on up to four cards at once (Runpod, December 2026: RTX 4090 $0.89/h, RTX 5090 $1.39/h; check current prices).

## Before renting

1. Run `scripts/asset_audit.py` for **every** job, not for one scene. It lists the files the render really opens. Pack exactly those.
2. Unpack the package into an empty folder, forbid access to the original project, and start each job there until the first frame. Package errors found on a paid card cost money.
3. Grep the scripts for `METAL`, absolute home paths, `signal.SIGALRM`, `resource` (the last two do not exist on Windows).
4. Tell the user: card, price per hour, expected hours, ceiling. Wait for a yes.

## First hour

- Install the same Blender version directly on the pod; upload once and copy between pods (`runpodctl send/receive`) instead of from home each time.
- Render one frame that already exists locally and compare. Different brightness or missing objects: stop.
- Time the **second** frame, then project total time and cost. Our guesses without measuring were wrong by up to two times.
- Set an automatic stop time on the pod.
- `render_queue.py` needs Linux or macOS (fcntl). Rented Linux pods are fine; on a Windows PC run it in WSL or start Blender directly and resume by hand.

## Keep the cards busy

- "Blender is running" is not "the card works". Measure `nvidia-smi` utilisation over 20 seconds, every minute.
- Below about 70%: the scene is preparing on the CPU. Start another process or give the card a second kind of work. One 5090 needed 3-4 processes on light scenes. City scenes needed 7-8 GB VRAM each, and four heavy ones overflowed 50 GB of RAM.
- Split the work by frame number (every Nth), so each finished part covers the whole shot, and rebalance when one card runs dry.
- Warn yourself before a queue ends, not after. An idle card costs the same.
- Write frames to a temporary name, then rename. Pull finished frames home every 10 minutes.

## Finish

1. Count frames against the list of what **should** exist, not against what was queued. Six frames were once never queued at all.
2. Compare checksums of every file at home with the pod. Only then delete the pod.
3. List pods to confirm it is gone, and report the balance.
4. Run `motion_check.py` and `find_glitches.py` on the merged sequence: seams between machines show there.

SSH keys stay in the session's scratch folder, never in the project or an archive.
