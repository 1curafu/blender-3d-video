# Look and render settings

## The look

What makes renders read as real, most important first:

1. Real sizes in metres, so light and depth of field behave physically.
2. A real camera: 36 mm sensor, 24-85 mm lenses, f/2.8-5.6 on subjects, focus on the eyes or hero part. For small heroes put the camera 1-8 cm above the floor. Every shot has an eased camera move; no camera shake.
3. Surfaces: scanned PBR (Poly Haven, box-projected, blend 0.25) or node materials with real-scale detail (wood grain about 4-5 mm). Bevel every edge. A plain coloured box is not a wall; a plain plane is not a floor. Add wear: dust, scratches, fingerprints, uneven gloss.
4. One motivated light (sun through a window, a lamp, a screen); HDRI sky outdoors. Hero in front of something darker or cooler.
5. Film finish: AgX view transform, motion blur only if it helps (see render settings), then halation, a gentle S-curve, about 20% vignette, fine grain, all near invisible.
6. Samples last, but measure them **in motion**: a still that the denoiser cleaned can still flicker as a sequence. Before raising samples, try the cheap fixes in the order under Render settings.

Fix light and colour first; everything else is judged against them. Light power depends on scale: for a product about 10 cm tall with area lights 0.4-0.6 m away, start around 10-25 W for the key and keep fill at a quarter to a half of it; hundreds of watts wash the scene out. Under AgX strong light pushes saturated orange to pink: lower the light, never change the colour. Ask for one lighting change at a time.

Lived-in detail sells a scene: different props per table, slight angle variation on repeated objects, cords, drape, sag. Run a collision check over all small props (sunk into surfaces, cords through tables) and fix every hit.

Product shot: procedural materials with slight roughness variation; key large and soft at 45 degrees, fill at half strength opposite, rim behind; dark seamless backdrop; 85 mm; shallow DOF on the hero part. Glass needs contrast and edge light: test at least 3 backgrounds on low-sample A/B stills. Cheap dispersion: three Glass BSDFs on R, G, B at IOR about 1.47 / 1.51 / 1.57, added.

## Render settings

| Engine | Use |
|---|---|
| Eevee | previews, seconds per frame |
| Cycles | look stills for the draft (stop point 2), then finals |

Cycles defaults for photoreal finals:

- Samples: 64 for sunny exteriors, 112-176 for interiors, **up to 512 for night scenes with many small lights**. Choose by rendering neighbouring frames and comparing still areas (`motion_check.py` shimmer): on our night walls the difference fell from 2.1 at 128 samples to 0.9 at 512
- Flicker in still areas: try these first, one at a time, each into a new folder, and measure shimmer: (1) remove lights that do nothing for the picture; (2) light tree on (`cycles.use_light_tree`, needed for many small lamps); (3) denoiser quality HIGH (`cycles.denoising_quality`); (4) seed: `cycles.use_animated_seed` off makes noise stand still, which calms a locked-off or slow camera but sticks to the screen like dirt when the camera moves fast; on for fast moves. Only then raise samples. (This order is not yet measured; the 512 result above is.)
- Adaptive sampling (threshold 0.02) for bright scenes only. **Off for dark ones**: it stopped dark pixels too early and gave crumpled paving, sparkles and blotches
- Denoise OpenImageDenoise, albedo + normal passes, prefilter accurate
- Bounces: max 7, diffuse 4, glossy 4, transmission 6, transparent 12; clamp indirect 6, direct off; caustics off; filter glossy 0.6; pixel filter 1.5
- Motion blur on (shutter 0.5, centred) for video that only plays. Off for frames the visitor can stop on or scrub: there it looks soapy
- AgX, look Medium High Contrast, exposure 0
- Persistent data on; textures at the size the camera really needs (17 pages of 8K did not fit into 24 GB)
- Frames as 16-bit PNG (or JPEG 96 for huge films); film transparent if backdrops are composited later

Render the extremes first at low res (hook frame, darkest, brightest, peak) and judge them on their real backdrop. The hook frames may get more samples.

Judge light and colour only in the final engine. Eevee and Cycles light the same scene differently (a look tuned in Eevee can be one or two stops overexposed in Cycles). Judge lighting on a Cycles test still at final settings (that still goes to the user with the draft); use Eevee previews only for motion, timing and framing. The first Cycles frame includes kernel and scene setup, so time a second frame before projecting the total.
