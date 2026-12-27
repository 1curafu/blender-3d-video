# Troubleshooting

## Troubleshooting

| Symptom | Fix |
|---|---|
| Parts float or overlap | perspective reference; redo flat views and `parts.json` |
| "Done" but scene empty | list objects after every change |
| Forgets earlier parts / context full | one part per session, 768 px previews |
| Black faces, odd shading, white discs | recalc normals, remove zero-length normals |
| Pink objects | missing textures; pack into the .blend |
| Orange turns pink | AgX + strong light; lower the light |
| Black render | check lights, camera not inside geometry |
| Milky, circular smear | camera Euler flip under motion blur |
| Blur across cuts | separate frame blocks per shot, one extra frame each end |
| Render 5x slower than expected | `hide_render` toggling; park objects instead |
| Machine freezes | too many renders at once; one heavy render on a 24 GB Mac |
| Boolean holes | Exact solver, cut first, then bevel |
| Wrong size after export | apply transforms first |
| Clothes stretch, spikes | weights by part, no smoothing across parts |
| Second face on the back | view in the wrong generator slot |
| Prop melted into hand | empty hands on the turnaround sheet |
| Dark backdrop renders light grey or white | grazing-angle reflection of the key light on a glossy floor: roughness about 0.9, specular IOR level about 0.1; the base colour alone will not fix it |
| Whole scene washed out at product scale | lights too strong for a small set: lower all lights together, keep their ratios |
| Looping turntable pauses at the seam | eased keys; set the rotation keys to linear |
| Lit right in Eevee, overexposed in Cycles | engines differ; tune light on a Cycles test still |
| MCP stops answering | restart the server in Blender (Connect / Start MCP Bridge Server); close other Claude sessions; make sure the two MCP servers use different ports (9876 and 9877) |

## Cycles: lessons from a big project

Seen in practice on Blender 5.2, Metal (M4 Pro) and OptiX. "Cause" is what fixed it for us. On a new problem, test one guess at a time: several first guesses here were wrong.

| Symptom | Cause and fix |
|---|---|
| One frame never finishes, GPU busy | subsurface scattering in thin paper or fibres: mix in Translucent instead. Also check for stray vertices thousands of km away |
| Still areas flicker or boil in motion | remove lights that add nothing; light tree on; denoiser quality HIGH; check `use_animated_seed` (off for a slow camera); adaptive sampling off; only then more samples (up to 512 for night); see `look-and-render.md`. Render the same 4+ neighbouring frames both ways into **new folders** (existing frames are skipped) and compare `shimmer` in `motion_check.py` |
| Random crash "GPU error" on a Mac, even on light frames | the GPU driver resets. Retry and resume (`render_queue.py`); smaller tiles helped |
| A finished frame has a rectangle of another brightness, or is black | written during such a reset: `find_glitches.py`, render again |
| Out of memory | 8K textures: pick 4K/2K/1K per camera; drop geometry behind the camera; split into background and foreground layers |
| Patches or facets in a layered atmosphere | MetalRT switched off: leave it on Auto. Or steep exponential density: use shells of constant density |
| 40 s of preparation per frame | faint emission on huge meshes turned every triangle into a lamp: `material.cycles.emission_sampling = 'NONE'` |
| Small far lamps become white fog | smaller than a pixel, smeared by the denoiser: enlarge to about 1.5 px and divide the brightness by the area |
| Clouds with bright outlines | albedo below 1 kills multiple scattering: albedo 1, haze as a separate slab |
| Streaks at cloud edges | density edge thinner than a voxel: at least 2 voxels, cubic interpolation |
| Window pane distorts the view like a block | single-plane glass with Transmission: mix Transparent and Glossy by Fresnel |
| Glass blocks the sun with caustics off | make it Transparent for shadow rays |
| Sun leaks along walls | the room is open behind the camera or above: close it |
| Trees or props missing from every frame | `hide_render` left on: list what is hidden before the final |
| Handler sees the previous frame's camera | `frame_change_pre` runs before evaluation: read the f-curves yourself |
| Handler disappears after loading a file | mark it `@persistent` |
| Two copies of a surface show as patchwork | they lie in the same plane: offset by 2 cm or remove one |
| Dark specks in a sky EXR | a few dead pixels: median-filter them before using it as a texture |
| cv2 cannot open EXR | read it with Blender's OpenImageIO; the file is fine |
| Shot starts or stops abruptly | camera keys without easing: `motion_check.py` reports a dead stop |
