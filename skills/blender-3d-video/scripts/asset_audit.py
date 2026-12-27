"""Lists every file a render really opens, before the scene goes to another machine. Run BEFORE your render script:

  AUDIT_OUT=files.json AUDIT_ROOT=/path/to/project blender -b scene.blend -P asset_audit.py -P scripts/render.py -- <args>

It stops Blender at the moment the render would start, so nothing is rendered. Prints lines starting with AUDIT:
missing files, and files outside AUDIT_ROOT (they are only printed, never put into the list:
copy them into the project if they belong there). Exit code 1 if there are any.
A folder with a link that leads outside the project is left out too, and the link is printed.
Folders end with '/' and must be copied whole: image and volume sequences, movie clips, simulation caches on disk
(cloth, soft body, particles, fluid, Geometry Nodes bakes). Packed data needs nothing. Not seen: files that an
add-on or a driver opens itself at render time; grep the scripts for paths if you use such tools."""
import bpy, sys, os, json
from bpy.app.handlers import persistent
ROOT = os.path.realpath(os.environ.get('AUDIT_ROOT', os.getcwd())); OUT = os.path.abspath(os.environ.get('AUDIT_OUT', 'files.json')); S = set()
if bpy.data.filepath: S.add(bpy.data.filepath)
def hook(e, x):
    if e == 'open' and x and isinstance(x[0], (str, bytes)):
        m = x[1] if len(x) > 1 else 'r'
        if m is None or not set(str(m)) & set('wax'): S.add(os.path.abspath(os.fsdecode(x[0])))
sys.addaudithook(hook)
def leaks(top):                                                # links under a folder that lead outside ROOT; links inside ROOT are followed
    bad, seen = [], set()
    for d, ds, fs in os.walk(top, followlinks=True):
        real = os.path.realpath(d)
        if real in seen: ds[:] = []; continue
        seen.add(real)
        for n in ds + fs:
            q = os.path.join(d, n)
            if os.path.islink(q) and not os.path.realpath(q).startswith(ROOT + os.sep): bad.append(q)
        ds[:] = [n for n in ds if os.path.join(d, n) not in bad]
    return bad
@persistent
def stop(*_):
    for m in list(sys.modules.values()):                       # scripts that were loaded from __pycache__
        f = getattr(m, '__file__', None)
        if f: S.add(os.path.abspath(f))
    for d in (bpy.data.images, bpy.data.volumes, bpy.data.libraries, bpy.data.fonts, bpy.data.sounds, bpy.data.cache_files):
        for x in d:
            if getattr(x, 'packed_file', None) or not x.filepath or x.filepath == '<builtin>' or not x.users: continue
            f = os.path.abspath(bpy.path.abspath(x.filepath, library=getattr(x, 'library', None)))
            if '<UDIM>' in f or getattr(x, 'source', '') == 'SEQUENCE' or getattr(x, 'is_sequence', False): f = os.path.dirname(f) + os.sep
            S.add(f)
    for x in bpy.data.movieclips:
        if x.users and x.filepath: S.add(os.path.abspath(bpy.path.abspath(x.filepath)) + (os.sep if x.source == 'SEQUENCE' else ''))
    blend = bpy.data.filepath; base = os.path.splitext(os.path.basename(blend))[0]
    def cache(pc):                                             # point cache on disk: its own folder or //blendcache_<file>/
        if pc and pc.use_external and pc.filepath: S.add(os.path.abspath(bpy.path.abspath(pc.filepath)) + os.sep)
        elif pc and pc.use_disk_cache:
            S.add( os.path.join(os.path.dirname(blend), 'blendcache_' + base) + os.sep)
    for o in bpy.data.objects:
        if not o.users: continue
        for p in getattr(o, 'particle_systems', ()): cache(p.point_cache)
        for m in o.modifiers:
            cache(getattr(m, 'point_cache', None))
            if m.type == 'FLUID' and m.fluid_type == 'DOMAIN' and m.domain_settings.cache_directory: S.add(os.path.abspath(bpy.path.abspath(m.domain_settings.cache_directory)) + os.sep)
            if m.type == 'NODES':
                for b in m.bakes:
                    if b.bake_target == 'PACKED' or (b.bake_target == 'INHERIT' and m.bake_target == 'PACKED'): continue
                    d = b.directory if b.use_custom_path and b.directory else m.bake_directory
                    if d: S.add(os.path.abspath(bpy.path.abspath(d)) + os.sep)
                    elif b.node is not None: print('AUDIT bake without a folder:', o.name, m.name, '(set Bake Path, or pack it)')
    sysdirs = tuple(os.path.realpath(q) for q in (sys.prefix, os.path.dirname(bpy.app.binary_path), bpy.utils.resource_path('LOCAL'), '/dev', '/proc', '/etc', '/System') if q)
    S.update([f + os.sep for f in S if os.path.isdir(f) and not f.endswith(os.sep)]); S.difference_update([f for f in S if os.path.isdir(f) and not f.endswith(os.sep)])  # every folder ends with '/'
    F = sorted(f for f in S if not os.path.realpath(f).startswith(sysdirs) and not f.endswith('.pyc') and os.path.basename(f)[:1] not in ('<', '['))
    miss = [f for f in F if not os.path.exists(f)]; out = [f for f in F if f not in miss and not os.path.realpath(f).startswith(ROOT + os.sep)]
    links = {f: leaks(f) for f in F if os.path.isdir(f) and f not in miss and f not in out}
    good = [f for f in F if f not in miss and f not in out and not links.get(f)]  # nothing from outside the project, not even through a link in a folder
    out += [q for v in links.values() for q in v]
    json.dump(good, open(OUT, 'w'), ensure_ascii=False, indent=0)
    for f in miss: print('AUDIT missing:', f)
    for f in out: print('AUDIT outside the project:', f)
    print('AUDIT done: %d files, missing %d, outside %d, list in %s' % (len(good), len(miss), len(out), OUT), flush=True); os._exit(1 if miss or out else 0)
bpy.app.handlers.render_init.append(stop); bpy.app.handlers.render_pre.append(stop)
