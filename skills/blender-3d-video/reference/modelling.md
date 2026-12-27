# Modelling: objects, buildings, environments, characters

## Decide where each shape comes from

| Question | Yes means |
|---|---|
| Could you measure it with a ruler? | Code: primitives, modifiers, bmesh, SDFs. Props, devices, furniture, vehicles, buildings, machines. |
| Would you have to sculpt it? | 3D generator (Tripo multiview, Hunyuan3D), then you clean, rig, animate. Faces, animals, creatures, cloth folds. |
| Is it about look or feel? | The user decides. |

Code-built characters look like toy robots; generators flatten long objects (buses, fences) and drop thin wires, text and logos. Build those in code. Mix all three in one scene.

### Whole environments (interiors, streets, sets)

1. References: 2-3 generated or real images (exterior, interior from the entrance, interior from the back) plus a text description of the place (era, signage, furniture, small props). Put Blender cameras at the same angles as the references.
2. Before modelling, write four design docs in `board/`: dimensions; part breakdown and build order; materials and lighting; a photorealism guide.
3. Build in stages, for example exterior walls and windows, sign, neighbouring buildings, interior walls, counter, furniture, lighting, antiques/props, tableware, plants and fabric. After each stage render from the reference cameras; an inspector (subagent or a separate pass) lists differences; the modeller fixes them.
4. Node materials at real scale (wood grain spacing about 4-5 mm). Plants and props can be scripted. If the user wants no licensing risk, use no external models, photo textures or HDRIs, and generate only the few flat images you cannot script (a painting, a poster, a rug pattern).
5. Photorealism pass: research Blender photorealism methods, write the plan into `board/`, then apply it in order (the user judges the result at stop point 2, not the plan): light, colour and camera; surface wear (dust, scratches, fingerprints, uneven gloss, fabric weave, wet surfaces); forms (bevels, sag, drape, fringe, slight angle variation, cords); lived-in props that differ per table; a near-invisible finish (bloom, vignette, grain); final comparison against the previous render and the reference.
6. Set a budget in the plan (for example faces and seconds per frame) and report the actual numbers.
7. Run a collision check over every small prop (cups sunk into ledges, cords through tables) and fix every hit.
8. When something looks wrong, explain the cause before fixing it (for example a pink lamp shade caused by an over-strong light). Leave the final quality call to the user.

## Workflow A: hard-surface object

1. References: flat orthographic front/side/top views, white background, flat light, no shadows, same scale, nothing cropped. If one image holds several views, cut it into separate files first. Ask the user for one real dimension if none is known.
2. Write `parts.json` before any geometry: every part with size (cm), position from base centre, colour, material, parent part. For long objects use start/end along the length. Check the numbers against the references yourself (sum of heights, symmetry, parents touch). When the object is the whole job, `parts.json` with a blockout render is stop point 2 (SKILL.md); inside a bigger scene, record it in `board/DECISIONS.md` and go on.
3. One part per prompt/session. Primitives + modifiers: bevel hard edges, mirror symmetric parts, array repeats. For outlines: threshold the side view, trace the contour, simplify to about 30 points, extrude to width, bevel.
4. Render each part beside the reference from the same orthographic view; list differences in cm; fix; max 3 rounds.
5. Assembly check by numbers: gap to parent part (must be 0), overlaps, triangle count, overall size vs `parts.json`. Render front, side and 3/4.
6. Exploded view: move each part outward along its assembly axis, in assembly order, even gaps, fixed camera. This is also the start state for assembly animations.
7. For machines: generate front, side, top, 3/4 and close-ups of every joint from one image, then build part by part and check each part against them.

## Workflow B: buildings and streets

Never model houses one by one. Write `buildings.py` with one function per type (house, shop, tower), parameters for width, depth, floors, roof, colour, windows/doors placed by rule; build 10 seeded variants and render the row. Then `street.py` (pavements, kerbs, lamp posts at a fixed interval, cars, trees, buildings on both sides, no identical neighbours) and `district.py` (streets on a grid).

## Workflow C: characters and creatures

1. Turnaround sheet: front, right side, back; orthographic, same height, A-pose, arms away from body, legs apart, empty hands, light grey background, no shadows, name every clothing colour. Props on their own sheet.
2. Generate with Tripo multiview (each view in its own slot; a view in the wrong slot gives a second face) or Hunyuan3D locally. Render front and back and confirm where the face is.
3. Clean: face forward axis, feet on 0, real height, apply transforms; merge by distance; print loose parts; recalc normals; list flipped faces, holes, zero-length normals; decimated copy to budget with UVs kept and base colour + normal baked from the original. Budgets: Roblox under 20k tris per mesh, Unity hero 40-70k, crowd about 3k.
4. Tag every face as one part (head, torso, arms, hands, legs, coat, scarf, belt...) by texture colour and body position; split edges where parts only touch. Render flat colours per part.
5. Joints: orthographic front and side renders on a 5 cm grid; write `joints.json` in metres; draw dots on renders. Mixamo bone names.
6. Armature and weights: long cloth below the hips gets its own front/back bones under Hips. Auto weights, then rules in code: torso and collar/scarf/coat 0 on arm bones; head bone moves only head and hair; hands 100% on hand bones; belt/pouches 100% on Hips; skirt on cloth bones; max 4 bones per vertex; normalize. Never smooth weights across two tagged parts. If auto weights fail, bind a voxel-remeshed copy and transfer weights.
7. Pose test: arms up 90, forward 60, a step each leg, head turned 60. Print the longest stretched edge vs rest pose and the 10 worst vertices with their bone. Fix and rerun, max 3 rounds.
8. Clips: all start from one stored rest pose. Joint limits (knees/elbows one way, wrists 60, spine 30 per bone, head 70). IK-planted feet. Loops end exactly where they start. For combat, key poses first (guard, wind-up, strike, follow-through, guard), judge the key poses on one sheet before in-betweens.
9. Clip checks: foot slide while planted (cm), lowest vertex above floor, hips height range, first vs last frame of loops, frame sheet per clip.

## Export for other targets

| Target | Format | Check after re-import |
|---|---|---|
| Web (three.js) | GLB, one node per part, names kept | file size, 1024 px textures, compressed copy |
| Unity / Unreal | FBX: mesh, armature, all clips; Add Leaf Bones off; scale 1; Apply Transform off for rigged meshes (transforms applied earlier) | bone count, triangle count, height, every clip plays |
| Roblox | FBX | under 20k tris per mesh, scale (importer may rescale; use a probe cube) |
| 3D print | STL in mm | one closed mesh, no holes or inner faces, walls 2 mm+, flat base, 3D-Print Toolbox checks |

Unity: Humanoid for bipeds, Generic for animals; set Loop Time on import.
