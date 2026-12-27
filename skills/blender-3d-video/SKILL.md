---
name: "blender-3d-video"
description: "Build 3D models, scenes, renders and videos in Blender by writing Python (headless or via Blender MCP): product films, build/assembly videos, turntables, short animated films, scroll-driven 3D websites, game assets. Also for Cycles problems and rendering on rented GPUs."
---

# Blender 3D and video with Claude

You build everything by writing Python (`bpy`), run it, look at the render, and fix it. The user is the director: they decide taste. You find the bugs yourself: measure, compare with real photos, look at 100% crops.

The bar: every frame passes for a photograph or a premium motion piece. Real sizes, real light, deliberate camera, real sound.

## Read only what the task needs

| Task | File |
|---|---|
| Objects, buildings, environments, characters, export | `reference/modelling.md` |
| Light, materials, camera, Cycles settings | `reference/look-and-render.md` |
| Film, timeline, graphics, sound, encoding | `reference/video-and-sound.md` |
| A render hangs, crashes, flickers or looks wrong | `reference/troubleshooting.md` |
| Rendering on rented GPUs or another computer | `reference/cloud-gpu.md` |
| 3D story on a website, phone first | `reference/web-story.md` |
| Blender MCP, model generators, paid services | `reference/connections.md` |

## How to work with Blender

**Headless is the main path.** `blender -b --factory-startup -P scripts/<step>.py -- args`. It repeats exactly, survives crashes and does not need an open window.

**Live Blender (MCP) is for three things:** showing the user a scene, working on it together, and searching asset libraries. Check the connection only when you need it. If it does not answer, carry on headless.

- One script per step, rerunnable, metres, origin at the base centre, Z up. Every frame is a pure function of its number; seed all randomness.
- The render script skips frames that exist and writes to a temporary name first (`x_part.png`, then rename). That makes every retry a resume. After changing settings use a new output folder, otherwise the old frames stay.
- Give paths as absolute, built from the script's own folder. Relative output paths ended up in the wrong place on Windows.
- Blender's own Python has numpy and OpenImageIO (reads EXR), but no PIL, scipy or cv2. Do image work in the project venv.
- Look up `bpy` calls you are not sure of for the installed version.
- Two processes must not save the same .blend.

## Stop points

Ask the user only here:

1. Before spending money or installing software: what, how much, the ceiling.
2. When a draft of the **whole** piece can be judged from start to end. Never show loose fragments as progress. The draft includes the look: one Cycles still at final settings per scene (light and colour are the director's call, and Eevee lies about them). For a single object (no film), the draft is `parts.json` plus a blockout render from front, side and 3/4: numbers before detail.
3. Before the final render: what will be rendered, frame count, measured seconds per frame, total time.

These are the only points where you wait. Reference files mention checkpoints: there you make a contact sheet, judge it yourself and go on. Everything else you decide, write down in `board/DECISIONS.md`, and keep going. If one part fails three rounds of fixes, change the method, and say so.

## Order of work

1. References: real photos of the same thing, from the same angle.
2. Draft of everything at low resolution, in motion. Agree on the story.
3. Each scene: 100% crops next to a photo, contact check, asset audit.
4. **Motion test in the final frame rate** with the real player (phone, site, video), not a contact sheet.
5. Time two full-quality frames, project the total, then the final render.
6. Scan all finished frames with the scripts below, then look at the suspects.

Doing step 4 late cost one big project a second round of rendering for extra frames.

## Ready scripts (`scripts/`, read the header of each)

| Script | Catches |
|---|---|
| `render_queue.py` | runs renders one at a time, kills a stalled one, resumes from the last frame |
| `contact_check.py` | floating and intersecting objects, in millimetres |
| `asset_audit.py` | every file the render really opens; missing ones and ones outside the project |
| `motion_check.py` | jerks, dead stops, flicker, missing frames; measures shimmer |
| `find_glitches.py` | frames damaged by a GPU reset |
| `contact_sheet.py` | sheet with frame names |

`motion_check`, `find_glitches` and `contact_sheet` need numpy, pillow, opencv-python: install them into a virtual environment of the project, not globally. The two Blender ones run with `blender -b ... -P`. They report suspects; you still look at the pictures.

## Limits per machine

- 24 GB Mac: one heavy Cycles render at a time. Two crashed it for memory. Nothing else on the GPU meanwhile, including your own test renders.
- Rented 4090/5090: add processes until the GPU stays near 100%, while RAM and VRAM allow. See `cloud-gpu.md`.
- Stop only processes you started, by PID. Never `pkill -f` with a broad pattern.

## Final report

Files and paths; render settings and seconds per frame; the numbers from the checks; what you did **not** check; what still does not look like real life. Never certify your own visuals as perfect: name the frames that most need the user's eyes. Licences of music, scans and data go into `CREDITS.txt`.
