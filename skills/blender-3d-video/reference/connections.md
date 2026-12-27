# Connections and paid services

## Preflight

Check and report in one table, then fix what is missing (after asking):

| Need | Check |
|---|---|
| Blender 4.2+ (5.x preferred) | `blender --version`; macOS `/Applications/Blender.app/Contents/MacOS/Blender` |
| GPU for Cycles | Cycles prefs `get_devices()`; prefer OPTIX > CUDA > METAL > HIP |
| ffmpeg | `ffmpeg -version` |
| Python 3.10+ with numpy, pillow, opencv-python | local `.venv`, never global |
| Blender MCP (optional) | one of the two servers below is running; only one Claude session per connection |

### Connection check

Check only the services this task needs, when it needs them, with one cheap read-only call each. Never start a paid job to test a connection. Headless Blender needs no connection at all.

| Service | Cheap check | If missing |
|---|---|---|
| Blender, official MCP (9876) | `get_objects_summary` | user opens Blender, Preferences > Add-ons > MCP > Start MCP Bridge Server (Allow Online Access on) |
| Blender, community MCP (9877) | `get_scene_info` | N panel > MCP > Start MCP Server; port must be 9877 |
| Tripo | `tripo_list_active_model_tasks` or `tripo_list_model_assets` | user adds the Tripo connector (OAuth) |
| Meshy | `get_balance` (also gives credits, prices, downloads left) | user adds a custom connector `https://mcp.meshy.ai/mcp` |
| ElevenLabs | `creative_list_voices` or `account_get_usage` | user adds the ElevenLabs connector |
| Fal | `check_account_status` | optional; user adds the Fal connector |
| Gemini API (Nano Banana, Veo, Gemini) | on the user's machine: is `GEMINI_API_KEY` set in the login shell (check presence only, never print it); is `google-genai` importable | user creates a key in Google AI Studio and exports it in `~/.zshrc`; `pip install google-genai` in the project venv |
| ffmpeg | `ffmpeg -version` | `brew install ffmpeg` |

Rules: tools that are connected in Claude Code are not automatically connected in the Claude app, and the reverse; check in the session you are in. Never ask the user to paste an API key into the chat; keys live in environment variables or in the service's own connector login. A subscription in a consumer app (for example the Gemini app) does not pay for API calls; API usage bills the developer account.

### Blender MCP: two servers

Both add-ons default to localhost:9876. To run both, give the community one port 9877 (below). Check which one the user has before giving steps.

| | Official (Blender Lab) | Community: MCP for Blender (formerly blender-mcp, ahujasid) |
|---|---|---|
| Blender | 5.1+ | 3.0+ |
| Install | add-on from blender.org/lab/mcp-server (drag-and-drop twice: first adds the Blender Lab extension repo, then installs the add-on named MCP); server as a `.mcpb` file dropped onto Claude Desktop Settings > Extensions, then restart Claude | `uvx mcp-for-blender install-addon`, enable Interface: MCP for Blender |
| Claude Code | stdio Python server (`blender-mcp`, source projects.blender.org/lab/blender_mcp): from the installed Desktop extension `claude mcp add --scope user blender-official -- uv run --directory "<Claude>/Claude Extensions/ant.dir.gh.blender.blender-mcp" blender-mcp`, or `pip install git+https://projects.blender.org/lab/blender_mcp.git` | `claude mcp add --scope user blender -- /full/path/uvx mcp-for-blender --port 9877` (the `--` keeps `--port` away from `claude`) |
| Start | Edit > Preferences > Add-ons > MCP > Start MCP Bridge Server (Auto Start only on Blender launch); if asked, enable Preferences > System > Network > Allow Online Access | N panel > MCP tab > Connect |
| Model generation | none built in; add a generator as a separate MCP | integrations with generators |
| Prefer when | Blender 5.1+: API and manual search, file summaries, UI screenshots | `look`, scene facts, asset libraries, generators |

`connection refused` on localhost:9876 means the server inside Blender is not running. Verify any connection by listing the scene objects.

Using the official server's tools (names as the server exposes them):

- `execute_blender_code` runs Python in the open Blender. Scenes themselves are built by headless scripts; use this to show, inspect and adjust together with the user.
- `get_objects_summary` / `get_object_detail_summary` after every change, to confirm objects exist where you think they are.
- `get_blendfile_summary_*` (path info, datablocks, missing files, linked libraries): check save status before risky code, find missing textures behind pink objects.
- `get_screenshot_of_window_as_image`, `get_screenshot_of_area_as_image`, `render_viewport_to_path`, `render_thumbnail_to_path`: look after every change instead of assuming.
- `search_api_docs` / `get_python_api_docs` before any `bpy` call you are not sure of for this Blender version; `search_manual_docs` for how a feature works.
- `jump_to_*` to show the user the object or editor you are talking about.

`Cannot connect to Blender at localhost:9876` means Blender is closed or the bridge server is not started: ask the user to open Blender and click Start MCP Bridge Server, then retry once. If the add-on says "Online access must be enabled", the user turns on Preferences > System > Network > Allow Online Access first.

### Using both servers together (recommended)

Register each server once per app. The Claude desktop app's Code tab also sees the Claude Desktop extensions: adding the same server again in Claude Code gives two clients on one port. Both add-ons can run in the same Blender on different ports: official on 9876, community on 9877 (set the community add-on's Port to 9877 before starting it; its default is 9876 with auto start). Register the community server in Claude Desktop with the full path to `uvx`: `"command": "/Users/<name>/.local/bin/uvx", "args": ["mcp-for-blender", "--port", "9877"]`, then restart Claude Desktop. Install its add-on with `uvx mcp-for-blender install-addon --addons-dir "<Blender user scripts>/addons"`; after installing from a running Blender, refresh add-ons before enabling.

Route each job to the server that does it best:

| Job | Server and tool |
|---|---|
| Run Python | either `execute_blender_code`; pick one per task and stay with it |
| Is this `bpy` call right for this Blender version? | official `search_api_docs`, `get_python_api_docs`; `search_manual_docs` for features |
| Sizes, positions, floating parts, mesh health | community `get_scene_info` (fields: size, ground, topology, weights) |
| See the result | community `look`: `camera` for the shot, `angles` for a model check, `frames` for an animation strip, `rendered` shading uses the real engine |
| See the user's UI or an editor | official `get_screenshot_of_window_as_image` / `get_screenshot_of_area_as_image` |
| File saved? missing textures? linked libraries? | official `get_blendfile_summary_*` |
| HDRIs, PBR textures, ready-made props | community `search_assets` (use previews before importing) then `import_asset` with `target_size` in metres |
| Organic models (characters, creatures) | community `generate_3d` (Tripo, Hunyuan3D, Rodin, Meshy); costs money or credits: ask first |
| AI images or AI video from a blockout | community `generate_image` / `generate_video`; follow their own approval steps and costs, ask first |

Notes: aim `look` and `get_scene_info` at mesh objects, not at an empty parent (an empty can make it frame the whole scene). Never call telemetry or feedback tools of either server on your own. Neither server has authentication: keep both on localhost.

Working through MCP in practice:

- `execute_blender_code` must assign a dict to `result`; anything else returns an error even when the code ran.
- Save the .blend into a project folder (for example `~/Documents/<project>/`) before the first change, and save after every step.
- Never block the user's Blender with a long render. For animations, launch a separate process from inside Blender (`subprocess.Popen([bpy.app.binary_path, '-b', bpy.data.filepath, '-a'])`), log to `renders/`, and poll the log.
- To look at a render or video file, render to a file on disk and fetch it (ask the user for read access to the project folder if needed); build contact sheets with ffmpeg. Viewport screenshots are for quick checks only and the user may move the view: reset to camera view before each one.

Then render one test frame with the final settings, report seconds per frame and project the total render time before building anything big.

### Services beyond Blender: what to use for what

Every generation below costs money or credits. Before each paid call say which service, which model and the price (where the service reports it), and wait for a yes. Never retry a paid call with a new request id to "check"; recover the original job.

| Job | First choice | Alternatives |
|---|---|---|
| Organic 3D model from an image or turnaround | Tripo `tripo_multiview_to_model` / `tripo_image_to_model` | Meshy `multi_image_to_3d` / `image_to_3d`; community `generate_3d` |
| Turnaround / extra views from one image | Tripo `tripo_generate_multiview_images` | Nano Banana edit |
| Rig and animate a generated character | Tripo `tripo_rig_model`, `tripo_text_to_motion`; Meshy `check_rigging` > `rig_model` > `animate_model` | rig in Blender by rules (modelling.md) |
| Retopology, low poly, UVs, PBR | Tripo `tripo_smart_low_poly_model`, `tripo_uv_unwrap`, `tripo_generate_pbr`; Meshy `remesh_model` | Blender scripts |
| Reference images, flat orthographic views, textures, posters inside a scene | Nano Banana 3 (Gemini API with the user's AI Studio balance, or ElevenLabs `creative_generate_image` with `gemini-nano-banana-3`) | Meshy `text_to_image`, Fal |
| Sound effects | ElevenLabs `creative_generate_in_flow` node `sfx` (eleven_text_to_sound_v3) | Pixabay recordings, synthesis |
| Music bed | ElevenLabs node `music` (eleven_music_v2_5) | Pixabay, incompetech (CC BY) |
| Voice-over | ElevenLabs `creative_generate_speech` (voice_id only from `creative_list_voices`) | - |
| AI video from a Blender render (style transfer, extra shots) | ElevenLabs `creative_generate_video` (Veo 3.1, Kling, Seedance) or Gemini API Veo | community `generate_video`, Fal |
| Download the asset into the project | Tripo `tripo_export_model` > `tripo_get_model_export`; Meshy `download_model` (free plan has a monthly download limit: say how many are left before downloading) | - |

Imports: bring generated models in as GLB, apply transforms, set real size, then run the cleanup and checks of modelling.md before using them.
