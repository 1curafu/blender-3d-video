"""python3 -m unittest discover tests -v     The Blender tests are skipped when Blender is not found (or set BLENDER=/path)."""
import json, os, re, shutil, subprocess, sys, tempfile, unittest
import warnings
import numpy as np
from PIL import Image

warnings.simplefilter("ignore", ResourceWarning)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, 'skills', 'blender-3d-video')
SCRIPTS = os.path.join(SKILL, 'scripts')
MAC = '/Applications/Blender.app/Contents/MacOS/Blender'
BLENDER = os.environ.get('BLENDER') or shutil.which('blender') or (MAC if os.path.exists(MAC) else None)


def run(script, *args, **kw):
    r = subprocess.run([sys.executable, os.path.join(SCRIPTS, script), *map(str, args)], capture_output=True, text=True, timeout=300, **kw)
    return r.returncode, r.stdout + r.stderr


class Package(unittest.TestCase):
    def test_manifests(self):
        p = json.load(open(os.path.join(ROOT, '.claude-plugin', 'plugin.json')))
        m = json.load(open(os.path.join(ROOT, '.claude-plugin', 'marketplace.json')))
        self.assertEqual(p['name'], m['plugins'][0]['name'])
        self.assertIn('## ' + p['version'], open(os.path.join(ROOT, 'CHANGELOG.md')).read())

    def test_every_file_the_skill_names_exists(self):
        t = open(os.path.join(SKILL, 'SKILL.md'), encoding='utf-8').read()
        self.assertTrue(t.startswith('---\nname: "blender-3d-video"\n'))
        for f in set(re.findall(r'`(reference/[\w-]+\.md)`', t)) | {'scripts/' + f for f in re.findall(r'^\| `(\w+\.py)`', t, re.M)}:
            self.assertTrue(os.path.exists(os.path.join(SKILL, f)), f)


class Frames(unittest.TestCase):
    """A textured picture that moves 2 px per frame, with planted defects."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, self.d)
        small = np.random.default_rng(1).integers(60, 190, (40, 80), np.uint8)
        self.big = np.asarray(Image.fromarray(small).resize((1280, 640), Image.BICUBIC))

    def save(self, n, x, change=None):
        im = self.big[40:520, 100 + x:640 + x].copy()
        if change: change(im)
        Image.fromarray(im).convert('RGB').save(os.path.join(self.d, '%04d.png' % n))

    def glob(self): return os.path.join(self.d, '*.png')

    def test_smooth_motion_is_clean(self):
        for i in range(16): self.save(i, i * 2)
        code, out = run('motion_check.py', self.glob()); self.assertEqual(code, 0, out)

    def test_jerk_hole_and_flicker_are_found(self):
        for i in range(24):
            if i == 18: continue
            self.save(i, i * 2 + (40 if i >= 8 else 0), (lambda im: np.add(im, 20, out=im)) if i == 13 else None)
        code, out = run('motion_check.py', self.glob())
        self.assertEqual(code, 1, out)
        for s in ('jerk 7>8', 'hole between 17 and 19', 'flicker at 13'): self.assertIn(s, out)

    def test_names_without_numbers(self):
        for n in 'abcd': Image.new('RGB', (64, 64)).save(os.path.join(self.d, n + '.png'))
        code, out = run('motion_check.py', self.glob()); self.assertNotIn('Traceback', out); self.assertIn('frame number', out)

    def test_damaged_frame_is_found(self):
        def hurt(im): im[120:330, 150:400] = np.clip(im[120:330, 150:400].astype(int) + 40, 0, 255)
        for i in range(8): self.save(i, i * 2, hurt if i == 4 else None)
        _, out = run('find_glitches.py', self.glob())
        self.assertIn('GLITCH? 0004.png', out); self.assertIn('suspicious 1', out)

    def test_contact_sheet(self):
        for i in range(13): self.save(i, i)
        s = os.path.join(self.d, 'sheet.jpg'); code, out = run('contact_sheet.py', self.glob(), s)
        self.assertEqual(code, 0, out); self.assertEqual(Image.open(s).width, 6 * 320)


@unittest.skipIf(os.name == 'nt', 'render_queue needs macOS or Linux')
class Queue(unittest.TestCase):
    def test_stalled_render_is_killed_and_resumed(self):
        d = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, d)
        fake = os.path.join(d, 'fake.py')  # hangs after frame 2 on the first run
        open(fake, 'w').write("import os,sys,time\nd=sys.argv[1]; first=not os.path.exists(d+'/again'); open(d+'/again','w').close()\n"
                              "for i in range(5):\n    f=d+'/%04d.png'%i\n    if os.path.exists(f): continue\n    if first and i==2: time.sleep(600)\n    open(f,'w').write('x')\n")
        code, out = run('render_queue.py', '--frames', d + '/*.png', '--expect', 5, '--stall', 3, '--log', d + '/log', '--', sys.executable, fake, d,
                        env={**os.environ, 'HOME': d})
        self.assertEqual(code, 0, out); self.assertIn('no progress', out); self.assertIn('DONE', out)


SCENE = """import bpy, os
d = os.environ['T']
bpy.ops.wm.read_factory_settings(use_empty=True)
def box(n, z, x=0.):
    bpy.ops.mesh.primitive_cube_add(size=.2, location=(x, 0, z)); o = bpy.context.object; o.name = n; return o
bpy.ops.mesh.primitive_plane_add(size=4); bpy.context.object.name = 'floor'
box('stands', .1); box('floats', .5, .6); box('sunk', .07, 1.2)
im = bpy.data.images.new('t', 8, 8); im.filepath_raw = os.path.join(d, 'tex.png'); im.file_format = 'PNG'; im.save()
im = bpy.data.images.load(os.path.join(d, 'tex.png')); m = bpy.data.materials.new('m'); m.use_nodes = True
n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; bpy.data.objects['stands'].data.materials.append(m)
gone = bpy.data.images.load(os.path.join(d, 'tex.png'), check_existing=False); gone.filepath = os.path.join(d, 'gone.png')
n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = gone
for k in ('clean', 'leaky'):  # image sequences; a link in the second one leads out of the project
    os.makedirs(os.path.join(d, k)); q = os.path.join(d, k, '0001.png'); im.save(filepath=q)
    i = bpy.data.images.load(q); i.source = 'SEQUENCE'; n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = i
os.symlink(os.environ['OUTSIDE'], os.path.join(d, 'leaky', '0002.png'))
os.makedirs(os.path.join(d, 'inner')); os.symlink(os.environ['OUTSIDE'], os.path.join(d, 'inner', 'x.png'))
for k in ('nested', 'bare'):  # a link to a folder of the project that has a link outside; a folder path without a slash
    os.makedirs(os.path.join(d, k)); os.symlink(os.path.join(d, 'inner'), os.path.join(d, k, 'sub')); os.symlink(os.path.join(d, k), os.path.join(d, k, 'loop'))
q = os.path.join(d, 'nested', '0001.png'); im.save(filepath=q)
i = bpy.data.images.load(q); i.source = 'SEQUENCE'; n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = i
i = bpy.data.images.load(q, check_existing=False); i.filepath = os.path.join(d, 'bare'); n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = i
c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.scene.collection.objects.link(c); bpy.context.scene.camera = c
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(d, 's.blend'))
"""


@unittest.skipUnless(BLENDER, 'Blender not found')
class InBlender(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = os.path.realpath(tempfile.mkdtemp()); s = os.path.join(cls.d, 'make.py'); open(s, 'w').write(SCENE)
        r = cls.blender('--factory-startup', '-P', s); assert os.path.exists(cls.d + '/s.blend'), r.stdout + r.stderr

    @classmethod
    def tearDownClass(cls): shutil.rmtree(cls.d)

    @classmethod
    def blender(cls, *a, **env):
        return subprocess.run([BLENDER, '-b', *a], capture_output=True, text=True, timeout=300, env={**os.environ, 'T': cls.d, 'OUTSIDE': os.path.abspath(__file__), **env})

    def test_contact_check(self):
        out = self.blender(self.d + '/s.blend', '-P', SCRIPTS + '/contact_check.py', '--', '--ground', 'floor').stdout
        self.assertIn('CHECK floating: floats', out); self.assertRegex(out, r'intersecting: .*sunk.* 30\.0 mm'); self.assertIn('floating 1, intersecting 1', out)

    def test_asset_audit(self):
        r = self.blender(self.d + '/s.blend', '-P', SCRIPTS + '/asset_audit.py', '-f', '1', AUDIT_OUT=self.d + '/files.json', AUDIT_ROOT=self.d)
        self.assertEqual(r.returncode, 1, r.stdout); self.assertIn('AUDIT missing: ' + self.d + '/gone.png', r.stdout)
        files = json.load(open(self.d + '/files.json')); self.assertIn(self.d + '/tex.png', files); self.assertIn(self.d + '/s.blend', files)
        self.assertIn(self.d + '/clean/', files); self.assertNotIn(self.d + '/leaky/', files)
        for f in ('leaky/0002.png', 'nested/sub/x.png', 'bare/sub/x.png'): self.assertIn('AUDIT outside the project: ' + self.d + '/' + f, r.stdout)
        for f in ('nested/', 'bare/', 'bare'): self.assertNotIn(self.d + '/' + f, files)


if __name__ == '__main__': unittest.main()
