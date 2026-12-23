"""Small 3D scenes for figures, rendered with Blender. Optional: only this file needs Blender.

Run a scene script:      python3 scene.py my_scene.py [args...]      (args arrive in ARGS)
Is Blender installed?    python3 scene.py --find                     (exit code 1 if not; BLENDER=/path overrides)

    from scene import *                          # inside my_scene.py; units are free, z is up
    red = mat('red', 'D8412F')
    can = join([cone((0,0,0), .25, .25, .8, red), cone((0,0,.8), .22, .22, .02, mat('lid', 'C8CCD2', .3, metal=1))], 'can')
    more = [clone(can, (.6*k, 0, 0)) for k in (1, 2)]
    stage(eye=(3, -5, 3), at=(0, 0, .3), floor=True); shoot('front.png'); masks('front_ids.png', [can, *more])
    look((0, -.1, 7), (0, 0, 0)); shoot('top.png')                   # same scene, another camera

Shapes    cube(centre, size) cone(base, r1, r2, h) ball rod(a, b, r) lathe(base, profile, mats) mesh(verts, faces)
Surfaces  mat(name, hex, rough, glow, metal, alpha) picture(name, file): an image wrapped on a lathe or on every cube side
Items     join(parts, name) -> one object; clone(o, position, rotation); reset() empties the scene
Physics   settle(items, walls=(hx, hy)): drop things so that they rest on z=0 and on each other
Output    shoot(file) picture, masks(file, items) exact visible instance ids, depth(file) near = white
SCALE and SAMPLES in the environment change resolution and quality, e.g. SCALE=.4 SAMPLES=16 for a quick look.
"""
import math, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def find_blender():
    import glob
    for c in (os.environ.get('BLENDER'), shutil.which('blender'), '/Applications/Blender.app/Contents/MacOS/Blender', os.path.expanduser('~/Applications/Blender.app/Contents/MacOS/Blender'),
              *sorted(glob.glob(r'C:\Program Files\Blender Foundation\Blender*\blender.exe'), reverse=True), '/snap/bin/blender'):
        if c and os.path.isfile(c): return c


def launch(argv):
    exe = find_blender()
    if argv == ['--find']: print(exe or 'Blender not found'); return 0 if exe else 1
    if not argv: print(__doc__); return 2
    if not exe: print('Blender not found. Use a real photo or a drawn stand-in, or install it from blender.org (or set BLENDER=/path).'); return 1
    script = os.path.abspath(argv[0])
    if not os.path.isfile(script): print('No such script:', script); return 2
    path = f'import sys; sys.path[:0] = [{HERE!r}, {os.path.dirname(script)!r}]'
    p = subprocess.run([exe, '-b', '--factory-startup', '--python-exit-code', '1', '--python-expr', path, '-P', script, '--', *argv[1:]], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace')
    if p.returncode: print(p.stdout[-4000:])
    else: print('\n'.join(l for l in p.stdout.splitlines() if l.startswith(('>', 'Saved'))))
    return p.returncode


if __name__ == '__main__': sys.exit(launch(sys.argv[1:]))

import bpy, bmesh
from mathutils import Euler, Matrix, Vector, noise

ARGS = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
V = Vector; C = bpy.context; D = bpy.data
SCALE = float(os.environ.get('SCALE', 1)); SAMPLES = int(os.environ.get('SAMPLES', 128))


# ---------------------------------------------------------------- surfaces
def rgb(h):
    """Hex colour -> the linear values Blender expects."""
    return tuple(((v/255+.055)/1.055)**2.4 if v > 10 else v/255/12.92 for v in (int(h.lstrip('#')[i:i+2], 16) for i in (0, 2, 4))) + (1,)


def mat(name, color, rough=.75, glow=0, metal=0, alpha=1):
    """Named material; asking for the same name again returns the first one. alpha < 1 is see-through, e.g. a camera's view cone
    (give that object visible_shadow = False)."""
    m = D.materials.get(name)
    if m: return m
    m = D.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; m.diffuse_color = rgb(color)
    b.inputs['Base Color'].default_value = rgb(color); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Alpha'].default_value = alpha
    if glow: b.inputs['Emission Color'].default_value = rgb(color); b.inputs['Emission Strength'].default_value = glow
    return m


def picture(name, file, rough=.45):
    if D.materials.get(name): return D.materials[name]
    m = mat(name, 'FFFFFF', rough); nt = m.node_tree; t = nt.nodes.new('ShaderNodeTexImage'); t.image = D.images.load(os.path.abspath(file))
    w, h = t.image.size; k = 8192/max(w, h, 1)          # GPUs refuse very large textures
    if k < 1: t.image.scale(max(1, round(w*k)), max(1, round(h*k))); t.image.pack()      # pack, or the render reads the file again
    nt.links.new(t.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color']); return m


# ---------------------------------------------------------------- shapes
def add(bm, m, smooth=False, bevel=0):
    """bmesh -> object. m is one material or a list indexed by face.material_index."""
    me = D.meshes.new('m'); bm.to_mesh(me); bm.free(); o = D.objects.new('o', me); C.collection.objects.link(o)
    for x in (m if isinstance(m, (list, tuple)) else [m]): me.materials.append(x)
    for p in me.polygons: p.use_smooth = smooth
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 4; b.limit_method = 'ANGLE'
    return o


def cone(p, r1, r2, h, m, n=32, smooth=False, bevel=0, turn=0):
    """Cone or cylinder standing on p."""
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r1, radius2=r2, depth=h)
    o = add(bm, m, smooth, bevel); o.location = V(p)+V((0, 0, h/2)); o.rotation_euler.z = turn; return o


def cube(p, s, m, bevel=.01, rot=(0, 0, 0)):
    """Box centred on p. A list of six materials goes to -x, +x, -y, +y, bottom, top."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); uv = bm.loops.layers.uv.new('uv'); bm.normal_update()
    for f in bm.faces:
        n = f.normal; a = max(range(3), key=lambda i: abs(n[i])); k = 2*a+(n[a] > 0)
        if isinstance(m, (list, tuple)): f.material_index = k
        for l in f.loops: x, y, z = l.vert.co+V((.5, .5, .5)); l[uv].uv = {0: (1-y, z), 1: (y, z), 2: (x, z), 3: (1-x, z), 4: (x, 1-y), 5: (x, y)}[k]
    bmesh.ops.scale(bm, vec=s, verts=bm.verts)
    o = add(bm, m, False, bevel); o.location = p; o.rotation_euler = rot; return o


def ball(p, r, m, sub=4, smooth=True, squash=1):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r); bmesh.ops.scale(bm, vec=(1, 1, squash), verts=bm.verts)
    o = add(bm, m, smooth); o.location = p; return o


def rod(a, b, r, m, r2=None):
    a, b = V(a), V(b); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=r, radius2=r2 or r, depth=(b-a).length)
    o = add(bm, m, True); o.location = (a+b)/2; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (b-a).to_track_quat('Z', 'Y'); return o


def lathe(p, profile, mats, n=64, closed=False, smooth=True):
    """Spin [(r, z), ...] around z: bottles, cups, cans, rings (closed=True). mats: one, or one per profile step.
    A picture() wraps once around its step."""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('uv'); pts = profile+profile[:1] if closed else profile; many = isinstance(mats, (list, tuple))
    ring = lambda r, z: [bm.verts.new((r*math.cos(2*math.pi*k/n), r*math.sin(2*math.pi*k/n), z)) for k in range(n)] if r > 1e-6 else [bm.verts.new((0, 0, z))]*n
    R = [ring(*q) for q in profile]; R += R[:1] if closed else []
    for i in range(len(pts)-1):
        for k in range(n):
            q = [(R[i][k], k, 0), (R[i][(k+1) % n], k+1, 0), (R[i+1][(k+1) % n], k+1, 1), (R[i+1][k], k, 1)]; seen = []
            for t in q:
                if all(t[0] is not s[0] for s in seen): seen.append(t)
            if len(seen) < 3: continue
            f = bm.faces.new([t[0] for t in seen]); f.material_index = i if many else 0
            for l, t in zip(f.loops, seen): l[uv].uv = (t[1]/n, t[2])
    o = add(bm, mats, smooth); o.location = p
    if smooth: e = o.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = math.radians(40)
    return o


def mesh(verts, faces, m, bevel=0, smooth=False):
    """faces: vertex indices, or (indices, material number)."""
    bm = bmesh.new(); v = [bm.verts.new(q) for q in verts]
    for f in faces: ix, k = f if isinstance(f[0], (list, tuple)) else (f, 0); bm.faces.new([v[i] for i in ix]).material_index = k
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return add(bm, m, smooth, bevel)


# ---------------------------------------------------------------- items
def join(parts, name='item'):
    """Merge parts into one object whose origin is the centre of its bounding box. Physics and masks need this."""
    dg = C.evaluated_depsgraph_get(); ms = []; mats = []
    for o in parts:
        me = D.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world if o.matrix_world != Matrix() else o.matrix_basis)
        ix = []
        for x in me.materials:
            if x not in mats: mats.append(x)
            ix.append(mats.index(x))
        for p in me.polygons: p.material_index = ix[p.material_index] if ix else 0
        ms.append(me)
    bm = bmesh.new()
    for me in ms: bm.from_mesh(me)
    lo, hi = ([f(v.co[a] for v in bm.verts) for a in range(3)] for f in (min, max)); c = (V(lo)+V(hi))/2
    smooth = [f.smooth for f in bm.faces]; bmesh.ops.translate(bm, vec=-c, verts=bm.verts); o = add(bm, mats)
    for p, s in zip(o.data.polygons, smooth): p.use_smooth = s
    for x in parts: D.objects.remove(x, do_unlink=True)
    for me in ms: D.meshes.remove(me)
    o.name = name; o.location = c; C.view_layer.update(); return o


def clone(o, p=None, rot=None):
    n = o.copy(); C.collection.objects.link(n)
    if p is not None: n.location = p
    if rot is not None: n.rotation_mode = 'XYZ'; n.rotation_euler = rot
    return n


def reset():
    for o in list(D.objects): D.objects.remove(o, do_unlink=True)
    for x in list(D.materials): D.materials.remove(x)


def settle(items, walls=None, frames=250, friction=.6, damping=.3, concave=()):
    """Let items fall from where they are. Start them apart: overlapping items burst away from each other.
    walls=(hx, hy) keeps them inside an invisible box. damping near 1 stops round items from rolling off.
    To pile things up, settle inside narrow walls, then again without them, so nothing leans on an invisible wall. Items in `concave` collide with their real shape, not the hull."""
    s = C.scene; bpy.ops.rigidbody.world_add(); w = s.rigidbody_world; w.collection = D.collections.new('rb'); w.point_cache.frame_end = frames; w.substeps_per_frame = 20; w.solver_iterations = 30
    grey = mat('_wall', '808080'); T = 1; tmp = [cube((0, 0, -T/2), (60, 60, T), grey, 0)]
    if walls:
        for a, sgn in ((0, 1), (0, -1), (1, 1), (1, -1)): q = [0, 0, 20]; q[a] = sgn*(walls[a]+T/2); z = [60, 60, 42]; z[a] = T; tmp.append(cube(q, z, grey, 0))
    for o in [*items, *tmp]:
        w.collection.objects.link(o); r = o.rigid_body
        if r is None:
            with C.temp_override(object=o, active_object=o, selected_objects=[o]): bpy.ops.rigidbody.object_add()
            r = o.rigid_body
        r.type = 'PASSIVE' if o in tmp else 'ACTIVE'; r.collision_shape = 'BOX' if o in tmp else 'MESH' if o in concave else 'CONVEX_HULL'
        r.friction = friction; r.restitution = 0; r.use_margin = True; r.collision_margin = .002; r.linear_damping = .1; r.angular_damping = damping
    for f in range(1, frames+1): s.frame_set(f)
    dg = C.evaluated_depsgraph_get(); end = [o.evaluated_get(dg).matrix_world.copy() for o in items]
    bpy.ops.rigidbody.world_remove(); s.frame_set(1)
    for o in tmp: D.objects.remove(o, do_unlink=True)
    for o, m in zip(items, end): o.matrix_world = m
    C.view_layer.update(); low = [o for o in items if o.location.z < 0]
    if low: print('> settle: below the floor:', [o.name for o in low])


# ---------------------------------------------------------------- camera, light, render
def orbit(deg, dist=9.4, h=3.1, at=(0, 0, .15)):
    """(eye, at) on a circle around `at`; 0 looks along +y. Use stage(*orbit(30), ...) or look(*orbit(30))."""
    a = math.radians(deg); return (at[0]+dist*math.sin(a), at[1]-dist*math.cos(a), h), at


def look(eye, at=(0, 0, 0), lens=50, ortho=None):
    """Move the camera. ortho = visible width in scene units, for a view without perspective."""
    s = C.scene; cam = s.camera
    if not cam: cam = D.objects.new('cam', D.cameras.new('cam')); C.collection.objects.link(cam); s.camera = cam
    cam.location = eye; cam.rotation_euler = (V(at)-V(eye)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
    cam.data.type = 'ORTHO' if ortho else 'PERSP'; cam.data.ortho_scale = ortho or 1; C.view_layer.update()


def gpu():
    p = C.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA', 'METAL', 'HIP', 'ONEAPI'):
        try: p.compute_device_type = kind; p.get_devices()
        except Exception: continue
        if any(d.type == kind for d in p.devices):
            for d in p.devices: d.use = d.type == kind
            return 'GPU'
    return 'CPU'


def stage(eye, at=(0, 0, 0), lens=50, size=(1000, 1000), sun=(2.4, 'FFF0DC'), fill=.6, soft=.12, aim=(.75, .55, -.8), floor=False, ortho=None):
    """Camera, light and render settings; the background is transparent. floor=True adds a ground that shows only shadows,
    floor='E9ECEF' a visible one. sun = (strength, colour), soft = shadow blur, aim = the direction light travels, fill = shadow brightness."""
    s = C.scene; look(eye, at, lens, ortho)
    l = D.objects.new('sun', D.lights.new('sun', 'SUN')); C.collection.objects.link(l); l.data.energy = sun[0]; l.data.color = rgb(sun[1])[:3]; l.data.angle = soft
    l.rotation_euler = V(aim).to_track_quat('-Z', 'Y').to_euler()
    w = s.world or D.worlds.new('w'); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = rgb('CFE0F5'); bg.inputs[1].default_value = fill
    if floor: g = cube((0, 0, -.05), (200, 200, .1), mat('_floor', floor if isinstance(floor, str) else 'FFFFFF', .9), 0); g.is_shadow_catcher = floor is True
    r = s.render; r.engine = 'CYCLES'; s.cycles.device = gpu(); s.cycles.use_denoising = True; r.film_transparent = True; r.resolution_percentage = 100
    r.resolution_x, r.resolution_y = (max(1, int(v*SCALE)) for v in size); s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'


def shoot(file, samples=None, mode='RGBA'):
    s = C.scene; s.cycles.samples = samples or SAMPLES; s.render.image_settings.color_mode = mode
    s.render.filepath = os.path.abspath(file); os.makedirs(os.path.dirname(s.render.filepath), exist_ok=True); bpy.ops.render.render(write_still=True)


def _flat(file, build):
    """One pass where every surface shows a number instead of its colour."""
    s = C.scene; m = D.materials.new('_flat'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new
    e = N('ShaderNodeEmission'); o = N('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o.inputs[0]); build(nt, N, e)
    catch = [x for x in D.objects if x.is_shadow_catcher]; old = s.view_settings.view_transform, s.cycles.use_denoising, s.cycles.filter_width, s.render.dither_intensity
    for x in catch: x.is_shadow_catcher = False; x.hide_render = True
    C.view_layer.material_override = m; s.view_settings.view_transform = 'Raw'; s.cycles.use_denoising = False; s.cycles.filter_width = .01; s.render.dither_intensity = 0
    try: shoot(file, 1, 'RGB')
    finally:
        C.view_layer.material_override = None; s.view_settings.view_transform, s.cycles.use_denoising, s.cycles.filter_width, s.render.dither_intensity = old
        for x in catch: x.is_shadow_catcher = True; x.hide_render = False
        D.materials.remove(m)


def masks(file, items):
    """Pixel value (any channel) = 1 + position in items, 0 = everything else. The visible part only. Up to 255 items."""
    if len(items) > 255: raise ValueError('masks() holds at most 255 items')
    for o in D.objects: o.pass_index = 0
    for k, o in enumerate(items): o.pass_index = k+1
    def build(nt, N, e):
        i = N('ShaderNodeObjectInfo'); d = N('ShaderNodeMath'); d.operation = 'DIVIDE'; d.inputs[1].default_value = 255
        nt.links.new(i.outputs['Object Index'], d.inputs[0]); nt.links.new(d.outputs[0], e.inputs['Strength'])
    _flat(file, build)


def depth(file, near, far):
    """Distance along the viewing direction: near = white, far and background = black."""
    def build(nt, N, e):
        c = N('ShaderNodeCameraData'); r = N('ShaderNodeMapRange'); r.inputs['From Min'].default_value = near; r.inputs['From Max'].default_value = far; r.inputs['To Min'].default_value = 1; r.inputs['To Max'].default_value = 0
        nt.links.new(c.outputs['View Z Depth'], r.inputs['Value']); nt.links.new(r.outputs[0], e.inputs['Strength'])
    _flat(file, build)


reset()          # Blender starts with a cube, a lamp and a camera of its own
