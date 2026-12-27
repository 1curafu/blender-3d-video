<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/header/dark.svg">
  <img src="docs/header/light.svg" width="100%" alt="A cube drawn with one line">
</picture>

# Blender 3D and video: a skill for Claude Code

Describe an object, a scene or a film in plain words. Claude models it in Blender by writing Python, renders it, looks at its own frames, fixes what is wrong and gives you the files.

[What has been checked](TESTING.md) · [MIT license](LICENSE) · [Security](SECURITY.md)

> **Status:** used on real projects with Blender 5.2 on an Apple silicon Mac. The check scripts are tested on macOS and Linux. Not run on Windows.

## What it does

- **Objects and places:** products, devices, furniture, buildings, streets, interiors, built in code from real dimensions.
- **Films:** turntables, assembly and build videos, product loops for Reels and TikTok, short films. One timeline drives cameras, cuts, graphics and sound.
- **Photoreal renders:** light, camera and Cycles settings that hold up in motion, not only on a still.
- **3D stories for websites**, composed for the phone first.
- **Game assets and 3D print:** GLB, FBX, STL, with a list of what to check after export.
- **Rented GPUs:** how to pack a scene, time it, keep the cards busy and shut them down.

It waits for you in three places only: before spending money or installing something, when a draft of the whole piece is ready, and before the final render.

## Example prompts

1. *Make a white ceramic mug in Blender and an 8 second turntable of it. Studio light, no paid services.* The quickest way to try it.
2. *Here are front, side and top photos of my lamp, it is 42 cm tall. Build it and make a 15 second vertical assembly video.*
3. *My Cycles animation flickers on the walls. Find out why and fix it: scene.blend.*

## Requirements

- **Claude Code** (terminal or the Code tab of the desktop app) on the computer where Blender is installed.
- **Blender 4.2 or newer**, 5.x preferred.
- **ffmpeg** for video, **Python 3.10+** for the frame checks.

```bash
brew install --cask blender && brew install ffmpeg python                                    # macOS
winget install BlenderFoundation.Blender Gyan.FFmpeg Python.Python.3.13                      # Windows
```

## Install

In Claude Code:

```
/plugin marketplace add 1curafu/blender-3d-video
/plugin install blender-3d-video@blender-3d-video
```

Or in a terminal:

```bash
claude plugin marketplace add 1curafu/blender-3d-video
claude plugin install blender-3d-video@blender-3d-video
```

Start a new session and send example prompt 1. Claude picks the skill by itself; to call it by name, type `/blender-3d-video:blender-3d-video`.

**Update:** `claude plugin marketplace update blender-3d-video`, then `claude plugin update blender-3d-video@blender-3d-video`.
**Remove:** `claude plugin uninstall blender-3d-video@blender-3d-video`.

<details>
<summary>Without the plugin system</summary>

Copy the folder into your skills:

```bash
git clone https://github.com/1curafu/blender-3d-video.git
mkdir -p ~/.claude/skills
cp -R blender-3d-video/skills/blender-3d-video ~/.claude/skills/
```

</details>

<details>
<summary>On claude.ai</summary>

Download `blender-3d-video.skill` from the [latest release](https://github.com/1curafu/blender-3d-video/releases/latest) and upload it in the skills section of the Claude settings. A chat on claude.ai cannot reach the Blender on your computer by itself: there the skill helps with planning, scripts and questions about Cycles.

</details>

### Optional

| What | Why |
|---|---|
| Blender MCP, [official](https://www.blender.org/lab/mcp-server/) or [community](https://github.com/ahujasid/blender-mcp) | to watch the scene in an open Blender and work on it together. Not needed for renders. Setup for either, or both at once: [connections.md](skills/blender-3d-video/reference/connections.md) |
| Tripo, Meshy, ElevenLabs, Gemini, Fal | characters, sound, reference pictures. Paid services with your own account; Claude has to name the price and wait for your yes |

## The check scripts

They also work without Claude. Each one explains itself in its first lines.

| Script | Catches |
|---|---|
| `render_queue.py` | runs renders one at a time, stops a stalled one, resumes from the last finished frame (macOS, Linux) |
| `contact_check.py` | objects that float or cut into each other, in millimetres |
| `asset_audit.py` | every file a render opens, and the missing ones, before you move a scene to another machine |
| `motion_check.py` | jerks, dead stops, flicker, missing frames |
| `find_glitches.py` | frames damaged by a GPU reset |
| `contact_sheet.py` | a sheet of frames with their names |

The last three need `python3 -m pip install -r requirements.txt` in a virtual environment. They report suspects: look at the pictures before you delete anything.

## What it runs and sends

- The skill is instructions plus six Python scripts. It has no server, account, analytics or tracking, and the scripts send nothing over the network.
- Claude writes Python and runs it in Blender on your computer. Such code can do anything your user account can, so read what Claude Code asks you to approve and keep copies of important `.blend` files.
- The scripts write only where you point them, except `render_queue.py`, which keeps lock files in `~/.cache/blender-render`. `find_glitches.py` moves frames only with `--move`.
- What Claude looks at while working (your words, scripts, rendered frames) is part of your conversation and handled under [Anthropic's privacy policy](https://www.anthropic.com/legal/privacy).

## Troubleshooting

| What you see | What to do |
|---|---|
| Claude does not use the skill | start a new session, check that `claude plugin list` shows it, or call it by name |
| `blender: command not found` | tell Claude where Blender is; on a Mac `/Applications/Blender.app/Contents/MacOS/Blender` |
| the computer freezes during a render | too many renders at once: ask for one at a time through `render_queue.py` |
| anything wrong in the picture | [troubleshooting.md](skills/blender-3d-video/reference/troubleshooting.md) lists about 40 symptoms with fixes |

Questions and bugs: [Issues](https://github.com/1curafu/blender-3d-video/issues).

This is an independent project, not affiliated with or endorsed by the Blender Foundation or Anthropic. Blender is a trademark of the Blender Foundation.
