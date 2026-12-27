# Video, post, sound, delivery

## Video

### Formats

| Format | Length | Core |
|---|---|---|
| Turntable | 8 s | 360 degrees over 240 frames at 30 fps, fixed camera; constant speed (linear keys) if it will loop, eased only for a one-shot reveal |
| Assembly | 10-20 s | from exploded view, parts arrive in reverse order, about 12 frames each, ease-out, small overshoot and settle, slow push-in |
| Satisfying build | 25-35 s at 60 fps, 1080x1350 | parts snap in rippling waves, every landing synced to a sound and the beat, payoff moment on the music drop, slow hero orbit held 2 s |
| Product loop for Reels | about 10 s, 1080x1920 | acquire, separate, inspect, core close-up, reassemble, work, limit, recover, clean hero frame that loops into frame 0 |
| Short film | 30 s to minutes | story as a shot list, characters, several sets |

### Timeline is the single source of truth

Write `scripts/timeline.py`: every shot with name, place, length in frames, one sentence of action, camera and lens. Sets, screen inserts, sound, graphics and the edit all read it. Change a length there and the whole film moves.

- Frame 0 is the hook: the most beautiful material or the most striking state. No black start, no fade-in, no still frame.
- Cut on the beat. Example: 150 BPM at 30 fps is 12 frames per beat; every cut lands on an eighth (6 frames).
- Most shots 2-3 s; the final shot can hold longer.
- Hold one configuration (assembly state) per act. Never intercut shots that read as different assembly states.
- Story acts can be one continuous camera move with no cuts.
- Give each shot its own block of Blender frames (1000, 2000, ...) plus one extra frame at each end, so motion blur never crosses a cut.
- Loops: frame N-1 and frame 0 match within 2 px (object bounding box); only material may change at the seam.
- Vertical video: subject about 70 px above centre; readable elements only in y 250-1500 and away from the right action column (x > 930 for y 1000-1500).
- Auto-framing: project a subsample of real mesh vertices (not bounding boxes) to fit the lens; compute once per act so repeated shots match.
- Camera for build videos: macro, close moves, rack focus, low angles along rows, speed ramps on big moments.

### Review loop

- Contact sheets at every checkpoint: every 6th frame with frame numbers burned in, plus 100% crops where detail matters. Stages: empty set, every shot at six moments, first and last frame of every shot.
- Critique previews hard before the final: weak start, boring shots, glass that reads as plastic, pacing, the ending.
- After the final render, run `scripts/motion_check.py` and `scripts/find_glitches.py`, then scan every frame: difference spikes that are not cuts, popping, flicker, denoiser boiling, interpenetration, camera hitches.
- Camera Euler flips (+180 to -180) smear frames white under motion blur. Keep rotation continuous and check every camera with a script.
- Do not toggle `hide_render` per shot: it rebuilds the scene every frame (about 5x slower). Park unused objects far away (for example 500 m under the floor).
- Seam math: export per-frame 2D boxes of parts and measure jumps across act boundaries; over 2 px is a stutter, fix it in the camera.

### Teams of agents

For big pieces one lead (the most capable model available) owns the shot list, timing, cameras, lighting, final render and report. Helpers (for example hardware/modelling, materials/lighting, sound/music, one per set) each get a written brief: the task, their own subfolder, naming, scale, origin, and how their output plugs into the timeline. The lead reviews their renders and sends fix lists. Run helpers as blocking calls and wait for them; never end the turn while helpers or renders are running. One helper uses the GPU at a time: queue all renders through `scripts/render_queue.py`.

### Recipe: product motion video (Reels, launch, product page)

The proven structure, built from the strongest examples (a 9.6 s machine-vision product loop, a satisfying glass-keyboard build, a paper-shred template). Follow it in order. At each checkpoint make a contact sheet and judge it yourself; wait for the user only at the three stop points in SKILL.md (money, whole draft with the look, final render).

1. **Brief (ask only what you cannot decide: product and its size, platform; choose the rest and record it):** the product, its real dimensions, the platform and format (Reels/TikTok 1080x1920, feed 1080x1350, web 16:9), length (8-15 s for loops, 25-35 s for a build), the mood, brand colours, whether text and sound are wanted.
2. **Study the object, write `board/OBJECT.md`:** 25-50 real parts with names, group (shell / core / small), material, and an explode vector along the assembly axis; one physical quantity the product lives with (heat, pressure, load, charge, vibration) with a unit and a limit if the story uses it; the story in beats (hook, separate, inspect, hero detail, reassemble, payoff, clean hero frame); a constants table of real proportions that all geometry reads from. Checkpoint.
3. **Model in code, part by part (modelling.md).** Each part is its own object with custom properties (explode vector, group, seed). Hero-level detail where the camera dwells: bevels, bosses, ribs, seams, machined faces. No primitive blockout in the hero shot. Checkpoint: look-dev sheet of 3-4 configurations (assembled, exploded, core, close-up).
4. **Look:** one shared material node group per pass, switched per object (solid finish / glass x-ray with cheap RGB dispersion / data or heat field); a two-hue palette (cool and warm, never a rainbow); a studio world with hard softboxes; film transparent if backdrops are composited later. Judge the light on a Cycles test still; it goes to the user with the whole draft.
5. **Timeline on the beat:** pick BPM first (for example 150 BPM at 30 fps = 12 frames a beat) and put every cut on an eighth. Typical acts: hook (frame 0 already beautiful) > separation (outer parts leave first, ease-out) > inspection (one continuous shot) > hero close-up (shallow DOF, pulses on beats) > reassembly (exact reverse order) > payoff > clean hero frame with no graphics that loops into frame 0.
6. **Camera:** one framing per act, low and slightly heroic, main axis diagonal on screen; auto-frame from projected mesh vertices; subject above centre in vertical formats; motion blur computed per act so nothing smears across a cut; check seams numerically (over 2 px jump = stutter, fix in camera).
7. **Previews:** Eevee or low-sample renders of the extreme frames first, then every shot; contact sheets every 6th frame. Critique hard: weak start, boring shots, plastic-looking glass, pacing, ending.
8. **Final render:** Cycles, settings from look-and-render.md, denoise; more samples only on the hook frames. Render in the background process or in the cloud.
9. **Graphics layer (optional), composited in Python over the frames:** diegetic readouts only (tracking boxes, part labels, a live log), one lead graphic per act, one font for data and one for names, labels never overlap, one accent colour reserved for one meaning, every number computed from the same underlying value, glitches only inside tracked boxes for 2-3 frames, max 3 full-frame flashes per second, safe zones of the target platform.
10. **Sound:** a cue sheet from the timeline (frame, beat, event); impacts and clicks for every landing, a voice for the product's working state, a quiet data layer; SFX and a music bed from ElevenLabs or licensed libraries; master to about -14 LUFS, true peak below -1.5 dBTP; write `deliver/cues.csv`.
11. **Deliver:** master (CRF 15, BT.709 tagged), social cut (about 16 Mb/s), a clean version without graphics, stills of the key frames, a cover that survives a 3:4 crop, `CREDITS.txt`, `REPORT.md`.
12. **Quality gates, measured and reported:** seams under 2 px, loop match under 2 px, flash count, readability after re-encoding at 720p 2.5 Mb/s, safe zones, every number on screen consistent, taste checks (one hero per frame, nothing static too long, no random jitter).

Variants: a **satisfying build** (parts land row by row in rippling waves, each synced to a click, a light moment on the music drop, slow hero orbit held 2 s); a **turntable** (constant-speed 360, clean studio); an **assembly film** (from the exploded view, about 12 frames per part, small overshoot and settle, slow push-in).

## Post: finish and graphics

Do post in Python (numpy, PIL) or ffmpeg over the raw frames: halation on highlights, S-curve, vignette, grain stronger in shadows, titles and end card.

If the piece has motion graphics:

- Graphics are diegetic (the machine's own readout), never decoration. One lead graphic per act; the clean final beat has none.
- One font for data, one for names; regular weight; labels never overlap.
- One accent colour reserved for one meaning (for example red only after a limit is crossed).
- Every number on screen comes from one function of the real underlying value, so legend, insets and labels agree.
- Glitches only inside tracked boxes, 2-3 frames, never full frame. At most 3 full-frame luminance flips per second.
- Static grain texture for graphic pieces; per-frame grain for photoreal films.

## Sound

Sound is the weakest part of most AI-made videos; treat it as a first-class layer.

- Build a cue sheet from the timeline: time, frame, bar.beat, event, sound, gain. Write it to `audio/cues.csv`.
- Prefer real recordings (licensed library, Pixabay, incompetech.com CC BY 4.0 with credits) over synthesis; video-to-Foley models are an option. Record every source and licence in `CREDITS.txt`.
- One recording can serve many surfaces: change pitch and tone per surface.
- Key sounds (clicks, landings, impacts) sit clearly above the music; duck the music under busy passages. Music starts on frame 0 with no fade-in and edits on beat boundaries.
- Layers: mechanics (impacts, clicks), the object's voice (pitch following its state curve), data blips about 18 dB under.
- Master to about -14 LUFS integrated, true peak below -1.5 dBTP. You cannot listen: verify with loudness per second, spectrograms, sync against the cue list, mono fold-down, and harmonics so the low end survives phone speakers.
- The user picks the balance; offer 2-3 mixes (effects only, effects with a faint music bed, music-led).

## Encode and deliver

```bash
ffmpeg -framerate 30 -i renders/%04d.png -i audio/mix.wav \
  -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
  -c:v libx264 -preset slow -crf 15 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
  -c:a aac -b:a 320k -shortest deliver/master.mp4
```

- Always tag BT.709; untagged files shift gamma on phones.
- Deliver: master (CRF 15), social version (two-pass H.264 about 16 Mb/s, AAC 320k), a clean version without graphics or watermark, audio mix and stems, `cues.csv`, a 12-frame contact sheet, `CREDITS.txt`, `REPORT.md`, the scripts. For social add a cover still that survives a 3:4 grid crop.
- Compression check: re-encode at 720p 2.5 Mb/s and confirm every label is readable.
- Watermark (if wanted) added with ffmpeg on the final encode, in a corner the object never covers; check several frames.
