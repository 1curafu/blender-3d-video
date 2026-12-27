# 3D story on a website, phone first

What worked on a real site (a scroll film from pre-rendered Cycles frames, up to 60 fps on the phone simulator).

## Decide early

- **Pre-rendered frames for realism.** Live 3D (three.js) only where the visitor must turn something themselves.
- **Who moves the picture?** Heavy or fast scenes play by themselves as ordinary 60 fps `<video>`, with stops where the visitor swipes on. Slow scenes can follow the finger. We built everything finger-driven first and had to change it: it stuttered.
- **Compose for the phone's shape from the start** (1320x2868 for a Pro Max). Changing only the resolution of a landscape camera is not a composition.
- **Frame count follows motion, not taste.** Aim for small steps between frames (`motion_check.py` prints them; over about 14 px per frame at phone width we needed in-between frames). Decide before the final render.
- Interpolated in-between frames ghost on lettering, wings, window edges and water. Render real ones.

## Weight and network

- Set a budget before rendering: total megabytes for the whole story and for the first screen. A phone on mobile data must show the start in a few seconds; the rest streams behind the loader.
- Video: H.264 MP4 plays everywhere; add HEVC or AV1 only as an extra source that the browser picks, never alone. Frame sequences: WebP or AVIF stills sized for the phone, not the render size.
- Measure the real payload in the browser's network panel and throttle to slow 4G before calling it done. Note the result in the report.
- Long GPU decoding heats the phone: watch the frame rate after two minutes, not only at the start.
- Respect `prefers-reduced-motion`: offer the same story as stills with captions. Captions are real text, so they can be read aloud and translated.

## Player

- Decode frames in a worker (WebCodecs), never on the main thread: one scene went from 27 to 60 fps.
- On a fast fling keep showing the previous sharp picture instead of a small blurred one.
- Load every scene before the story starts, behind an animated loader that stays until everything is there. Each download needs a stall timeout and retries.
- A `<video>` can report "playing" while it is stuck: watch its clock, nudge it, and fall back to frames.
- The story clock follows the video's own clock, otherwise captions drift.
- A caption needs its full reading time before the scene ends. Check the last caption of every scene.
- Tell the visitor when to swipe, at every stop.
- Safari on iOS shows coloured speckle on canvas textures with alpha: use a DataTexture.

## Check

- iOS Simulator with the real device size, from first to last screen, including hard flings; then a real iPhone. The simulator does not prove smoothness on a phone.
- Close other GPU work first: a busy Mac makes a smooth page look broken, and the reverse mistake is as easy.
- Watch the published page after a reload, not in the seconds of the deploy.
- The repository holds only what the site serves. Blender files live elsewhere.
