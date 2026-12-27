# What has been checked

Checked on 27 December 2026 on an Apple silicon Mac with Blender 5.2.2.

## By automated tests

Run them with `python3 -m unittest discover tests`. GitHub runs them on Linux and macOS, without the two Blender tests.

- [x] `motion_check.py` passes smooth motion and finds a planted jerk, a missing frame and a flicker
- [x] `find_glitches.py` finds a planted rectangle of other brightness and nothing else
- [x] `render_queue.py` stops a hanging render and finishes the missing frames
- [x] `contact_sheet.py` builds a sheet
- [x] in Blender: `contact_check.py` finds one floating and one sunk box, 30 mm deep
- [x] in Blender: `asset_audit.py` lists the texture that is there and reports the missing one and a link that leads outside the project

## In real work

- [x] a product turntable, and a longer film for a website rendered in Cycles on a Mac and on rented RTX cards
- [x] both Blender MCP servers in one Blender

## Known limits

- `find_glitches.py` also reports clean frames: 9 of 60 on a clean turntable decoded from H.264
- the order of flicker fixes in `look-and-render.md` is advice, not a measurement

## Not checked yet

- [ ] Windows
- [ ] `render_queue.py` on a rented GPU
- [ ] Blender 4.2 to 5.1
