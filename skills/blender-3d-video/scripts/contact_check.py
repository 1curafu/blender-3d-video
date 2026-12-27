"""Finds floating and intersecting meshes. Run inside Blender:

  blender -b scene.blend -P contact_check.py -- --ground table,floor [--gap 0.003] [--depth 0.001] [--only COLLECTION] [--skip crumb,dust]

--ground  name prefixes of the objects everything must rest on, directly or through other objects (required)
--gap     a part farther than this (metres) from everything connected to the ground is floating
--depth   intersections shallower than this are contact, not an error
Prints lines starting with CHECK. Instances from Geometry Nodes and particles are not checked: realize them first.
Depth is measured at vertices: two parts whose faces lie exactly in one plane can read 0 mm; offset or merge them."""
import bpy, sys, argparse, collections, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p = argparse.ArgumentParser(); p.add_argument('--ground', required=True); p.add_argument('--gap', type=float, default=.003); p.add_argument('--depth', type=float, default=.001); p.add_argument('--only'); p.add_argument('--skip', default='')
a = p.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
pre = lambda s: tuple(x for x in s.split(',') if x); dg = bpy.context.evaluated_depsgraph_get(); it = []
for o in (bpy.data.collections[a.only].all_objects if a.only else bpy.context.scene.objects):
    if o.type not in ('MESH', 'CURVE', 'FONT', 'SURFACE') or o.hide_render or (a.skip and o.name.startswith(pre(a.skip))): continue
    e = o.evaluated_get(dg); m = e.to_mesh()
    if not m or not m.polygons: e.to_mesh_clear(); continue
    v = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', v); W = np.array(e.matrix_world); v = v.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]
    f = [tuple(q.vertices) for q in m.polygons]; it.append((o.name, v.min(0), v.max(0), v, f, BVHTree.FromPolygons(v.tolist(), f))); e.to_mesh_clear()
def apart(x, y, g=0.): return (x[1] > y[2] + g).any() or (y[1] > x[2] + g).any()
def near(x, y):
    if apart(x, y, a.gap): return False
    if x[5].overlap(y[5]): return True
    for s, t in ((x, y), (y, x)):
        P = s[3][(s[3] > t[1] - a.gap).all(1) & (s[3] < t[2] + a.gap).all(1)]
        if any(t[5].find_nearest(Vector(q), a.gap)[0] is not None for q in P[::max(1, len(P) // 3000)]): return True
    return False
roots = [i for i, q in enumerate(it) if q[0].startswith(pre(a.ground))]
if not roots: print('CHECK error: no object starts with', a.ground); sys.exit(2)
seen, todo = set(roots), list(roots)
while todo:
    i = todo.pop()
    for j in range(len(it)):
        if j not in seen and near(it[i], it[j]): seen.add(j); todo.append(j)
fl = [q for i, q in enumerate(it) if i not in seen]
for q in fl: print('CHECK floating: %s, bottom z %.4f m, centre %s' % (q[0], q[1][2], [round(float(c), 3) for c in (q[1] + q[2]) / 2]))
hit = 0
for i, x in enumerate(it):
    for y in it[i + 1:]:
        if apart(x, y): continue
        ov = x[5].overlap(y[5])
        if not ov: continue
        dp = 0.
        for s, t, k in ((x, y, 0), (y, x, 1)):
            for vi in {v for e in ov for v in s[4][e[k]]}:
                c, n, _, d = t[5].find_nearest(Vector(s[3][vi]))
                if c is not None and (Vector(s[3][vi]) - c).dot(n) < 0: dp = max(dp, d)
        if dp > a.depth: hit += 1; print('CHECK intersecting: %s x %s, %.1f mm deep' % (x[0], y[0], dp * 1000))
print('CHECK done: %d objects, floating %d, intersecting %d' % (len(it), len(fl), hit), flush=True)
