"""3D pictures used by the examples. Optional: the PNG files in art/ are already rendered.

    python3 ../scripts/scene.py art.py art photo hero tour view1 view2 view3 now fall lean stand

Everything is modelled here, so the examples carry no third-party images.
"""
import os, math, random, bisect
from scene import *

OUT, SHOTS = ARGS[0], ARGS[1:]


# ---------------------------------------------------------------- island
def top(x, y):
    r = math.hypot(x, y); return .16*noise.noise(V((x*.9, y*.9, 3))) + .34*math.exp(-((x-.55)**2+(y-.45)**2)/.5) - .10*max(0, r-1.5)


def island():
    random.seed(4); grass, grass2, rock, rock2, sand = mat('grass', '7DB546'), mat('grass2', '5E9C3C'), mat('rock', '8B6F5C'), mat('rock2', '6B5549'), mat('sand', 'E9CF94')
    bm = bmesh.new(); rings, seg = 15, 64; rows = []
    edge = lambda a: 1.9+.22*noise.noise(V((math.cos(a)*1.3, math.sin(a)*1.3, 7)))+.08*noise.noise(V((math.cos(a)*4, math.sin(a)*4, 1)))
    for i in range(1, rings+1):
        rows.append([bm.verts.new((edge(a)*i/rings*math.cos(a), edge(a)*i/rings*math.sin(a), 0)) for a in [2*math.pi*k/seg for k in range(seg)]])
    c = bm.verts.new((0, 0, 0))
    for v in bm.verts: v.co.z = top(v.co.x, v.co.y)
    for k in range(seg): bm.faces.new((c, rows[0][k], rows[0][(k+1) % seg])).material_index = 0
    for i in range(rings-1):
        for k in range(seg):
            f = bm.faces.new((rows[i][k], rows[i+1][k], rows[i+1][(k+1) % seg], rows[i][(k+1) % seg])); m = f.calc_center_median()
            f.material_index = 4 if i == rings-2 or abs(m.y+.55-.35*math.sin(m.x*1.7)) < .1 and -1.2 < m.x < .75 else int(noise.noise(m*2.2) > .12)
    last = rows[-1]; depth = 12
    for j in range(1, depth+1):
        t = j/depth; new = []
        for k in range(seg):
            a = 2*math.pi*k/seg; q = (1-t)**.62*(1.02 if j == 1 else 1); n = noise.noise(V((math.cos(a)*2.2, math.sin(a)*2.2, t*4)))
            r = max(.02, edge(a)*q*(1+.36*n*(t < .98))); new.append(bm.verts.new((r*math.cos(a), r*math.sin(a), -.12-2.0*t**.9+.22*n*t)))
        for k in range(seg):
            f = bm.faces.new((last[k], new[k], new[(k+1) % seg], last[(k+1) % seg])); f.material_index = 1 if j == 1 else 3 if noise.noise(f.calc_center_median()*1.9) > .05 else 2
        last = new
    bm.faces.new(last); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=bm.faces); add(bm, [grass, grass2, rock, rock2, sand])
    # lighthouse
    x, y = .55, .45; z = top(x, y)-.05; white, red, dark, lamp = mat('white', 'F6F3EC', .5), mat('red', 'D8412F', .5), mat('dark', '2F3440', .4), mat('lamp', 'FFD27A', .3, 9)
    cone((x, y, z-.05), .48, .44, .16, mat('stone', 'B9B2A6'), 24)
    R = lambda h: .33-.13*h/1.7
    for k in range(5): h = .1+k*.34; cone((x, y, z+h), R(h), R(h+.34), .34, [white, red][k % 2], 48, True)
    h = z+1.8; cone((x, y, h), .29, .29, .06, dark, 40, bevel=.01); cone((x, y, h+.06), .13, .13, .26, lamp, 24, True)
    for k in range(8): a = k*math.pi/4; rod((x+.155*math.cos(a), y+.155*math.sin(a), h+.05), (x+.155*math.cos(a), y+.155*math.sin(a), h+.33), .012, dark)
    for k in range(16): a = k*math.pi/8; rod((x+.27*math.cos(a), y+.27*math.sin(a), h+.05), (x+.27*math.cos(a), y+.27*math.sin(a), h+.17), .008, dark)
    bpy.ops.mesh.primitive_torus_add(location=(x, y, h+.17), major_radius=.27, minor_radius=.011); C.object.data.materials.append(dark)
    cone((x, y, h+.32), .235, .02, .24, red, 40, True); ball((x, y, h+.58), .035, dark)
    cube((x-.02, y-.315, z+.27), (.15, .05, .28), mat('door', '6A4532'), .01)
    for k, hh in enumerate((.95, 1.35)): cube((x-.03, y-R(hh)+.0, z+hh), (.09, .05, .13), mat('win', 'FFCB6B', .3, 4), .008)
    # house
    hx, hy = -.72, .28; hz = top(hx, hy)-.04; cube((hx, hy, hz+.24), (.66, .5, .5), mat('wall', 'F3E3C6'), .012)
    bm = bmesh.new(); v = [bm.verts.new(q) for q in [(-.41, -.33, 0), (.41, -.33, 0), (.41, .33, 0), (-.41, .33, 0), (-.41, 0, .36), (.41, 0, .36)]]
    for f in ((0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)): bm.faces.new([v[i] for i in f])
    o = add(bm, mat('roof', '3F7FA6'), False, .012); o.location = (hx, hy, hz+.48)
    cube((hx+.2, hy+.12, hz+.78), (.11, .11, .3), mat('brick', 'B65A43')); cube((hx-.12, hy-.25, hz+.17), (.14, .03, .3), mat('door', '6A4532'))
    for wx in (.14,): cube((hx+wx, hy-.25, hz+.27), (.17, .03, .17), mat('win', 'FFCB6B', .3, 4))
    cube((hx+.33, hy, hz+.27), (.03, .18, .17), mat('win', 'FFCB6B', .3, 4)); cube((hx-.33, hy, hz+.27), (.03, .18, .17), mat('win', 'FFCB6B', .3, 4))
    # trees, rocks, fence, clouds
    pines = [mat('p1', '2F7D4F'), mat('p2', '3E9460'), mat('p3', '256B45')]; trunk = mat('trunk', '7A5237')
    for tx, ty, s in [(-1.35, .55, 1), (-1.1, .95, 1.25), (-.45, 1.2, 1.05), (.1, 1.4, .85), (1.35, .75, .9), (1.25, -.25, .75), (-1.5, -.1, .8), (.95, 1.2, 1.1), (-.05, .75, .7), (1.1, -.95, .8)]:
        z = top(tx, ty)-.03; cone((tx, ty, z), .05*s, .04*s, .2*s, trunk, 8)
        for k in range(3): cone((tx, ty, z+(.15+.2*k)*s), (.27-.06*k)*s, .02*s, .34*s, pines[k], 9, turn=random.random()*3)
    bush = mat('bush', 'F08A5D')
    for bx, by, r in [(-.25, -.05, .12), (-1.2, -.6, .13), (.3, -1.1, .14), (.95, -.15, .1)]: ball((bx, by, top(bx, by)+.05), r, [bush, mat('bush2', 'F2B84B')][int(r*100) % 2], 2, False)
    for rx, ry, r in [(1.55, .2, .16), (.75, -1.35, .15), (-.7, -1.35, .18), (-.35, -1.5, .1), (1.5, -.55, .1)]: ball((rx, ry, top(rx, ry)+.02), r, mat('stone', 'B9B2A6'), 1, False, .75)
    for k in range(7): fx = -1.25+k*.17; fy = -.18; cube((fx, fy, top(fx, fy)+.08), (.03, .03, .2), white, .004)
    cube((-.74, -.18, top(-.74, -.18)+.12), (1.06, .02, .03), white, .004)
    cl = mat('cloud', 'FFFFFF', 1)
    for cx, cy, cz, s in [(-1.95, -.7, -.75, .8), (1.95, .2, -.95, .95), (1.6, 1.4, 1.75, .6), (-1.7, 1.2, 1.55, .75)]:
        for dx, r in [(-.34, .17), (-.1, .26), (.18, .22), (.4, .13)]: ball((cx+dx*s, cy+.05*math.sin(dx*9), cz+r*s*.35), r*s, cl, 3, True, .8)


def splats(edge, soft=.5, n=150000, seed=2):
    """Turn the scene into points left of `edge` (along the camera's x) and keep it solid on the right."""
    rnd = random.Random(seed); dg = C.evaluated_depsgraph_get(); tris = []; tot = 0
    for o in list(C.collection.objects):
        if o.type != 'MESH': continue
        me = o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); M = o.matrix_world
        for t in me.loop_triangles:
            a, b, c = (M @ me.vertices[i].co for i in t.vertices); ar = (b-a).cross(c-a).length/2
            col = me.materials[t.material_index].diffuse_color if me.materials else (1, 1, 1, 1)
            tot += ar; tris.append((tot, a, b, c, tuple(col)))
    cum = [t[0] for t in tris]; P = []; K = []; S = []; cam = C.scene.camera.matrix_world.to_quaternion(); rt = cam @ V((1, 0, 0))
    for _ in range(n):
        _, a, b, c, col = tris[bisect.bisect_left(cum, rnd.random()*tot)]; u, v = rnd.random(), rnd.random()
        if u+v > 1: u, v = 1-u, 1-v
        p = a+(b-a)*u+(c-a)*v; d = (edge-p.dot(rt))/1.6
        if d < -.12-.25*rnd.random()**2: continue
        q = max(0, d); 
        if rnd.random() < min(.8, q*.62): continue
        off = V((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)))*(.004+.055*q**2.2*soft*2)-rt*(q**3*.22*soft*2*rnd.random())
        P.append(p+off); j = 1+rnd.uniform(-.12, .12); K.append([min(1, x*j) for x in col[:3]]+[1]); S.append(rnd.uniform(.008, .017)*(1+.35*q))
    me = D.meshes.new('pts'); me.from_pydata(P, [], []); at = me.attributes.new('col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', [x for k in K for x in k]); r = me.attributes.new('rad', 'FLOAT', 'POINT'); r.data.foreach_set('value', S)
    pm = D.materials.new('pts'); pm.use_nodes = True; nt = pm.node_tree; an = nt.nodes.new('ShaderNodeAttribute'); an.attribute_name = 'col'; b = nt.nodes['Principled BSDF']; nt.links.new(an.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .6
    ng = D.node_groups.new('g', 'GeometryNodeTree'); ng.interface.new_socket('G', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('G', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes; i, o, mp, na, sm = (N.new(t) for t in ('NodeGroupInput', 'NodeGroupOutput', 'GeometryNodeMeshToPoints', 'GeometryNodeInputNamedAttribute', 'GeometryNodeSetMaterial'))
    na.data_type = 'FLOAT'; na.inputs['Name'].default_value = 'rad'; sm.inputs['Material'].default_value = pm; L = ng.links
    L.new(i.outputs[0], mp.inputs['Mesh']); L.new(na.outputs[0], mp.inputs['Radius']); L.new(mp.outputs[0], sm.inputs[0]); L.new(sm.outputs[0], o.inputs[0])
    solid = [m for m in D.materials if m.use_nodes and m is not pm]
    for m in solid:      # cut the solid part with a ragged edge
        nt = m.node_tree; N = nt.nodes; out = next(x for x in N if x.type == 'OUTPUT_MATERIAL'); src = out.inputs[0].links[0].from_socket
        g, dot, nz, ma, gt, tr, mx = (N.new(t) for t in ('ShaderNodeNewGeometry', 'ShaderNodeVectorMath', 'ShaderNodeTexNoise', 'ShaderNodeMath', 'ShaderNodeMath', 'ShaderNodeBsdfTransparent', 'ShaderNodeMixShader'))
        dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = rt; nz.inputs['Scale'].default_value = 7; ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = .55; gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = edge+.27
        L = nt.links; L.new(g.outputs['Position'], dot.inputs[0]); L.new(g.outputs['Position'], nz.inputs['Vector']); L.new(nz.outputs[0], ma.inputs[0]); L.new(dot.outputs['Value'], ma.inputs[2]); L.new(ma.outputs[0], gt.inputs[0])
        L.new(gt.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(src, mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    ob = D.objects.new('pts', me); C.collection.objects.link(ob); md = ob.modifiers.new('g', 'NODES'); md.node_group = ng


def cameras(shots, r=2.75, size=.3):
    """Small coloured view cones on the side each picture is taken from."""
    for name, col in shots:
        eye, at = orbit(VIEW[name], r, 1.5, (0, 0, .42)); e, d = V(eye), (V(at)-V(eye)).normalized(); x = d.cross(V((0, 0, 1))).normalized(); y = x.cross(d)
        q = [e+d*size*1.7+x*size*a+y*size*b for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; line = mat('line'+name, col, .5, .3)
        mesh([*q, e], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (0, 1, 2, 3)], mat('cone'+name, col, .8, .3, alpha=.35)); ball(e, .05, line, 3)
        for k in range(4): rod(e, q[k], .018, line); rod(q[k], q[(k+1) % 4], .018, line)


# ---------------------------------------------------------------- robot
def robot(state):
    """now: before acting. fall / lean / stand: three imagined futures."""
    wood, wd, white, org, dark = mat('wood', 'E3C39B', .55), mat('wd', 'B98F63', .6), mat('body', 'F4F4F2', .3), mat('org', 'F07A2B', .35), mat('jnt', '3A3F4A', .35)
    cube((0, 0, -.1), (4.4, 2.7, .2), wood, .04)
    S = .36; cols = [mat('b1', '3B82D6', .4), mat('b2', 'F2C230', .4), mat('b3', '46A758', .4)]; red = mat('b4', 'E23D34', .4); T = V((.75, -.1, 0)); blk = lambda p, m, r=(0, 0, 0): cube(p, (S, S, S), m, .03, r)
    if state == 'fall':
        blk(T+V((0, 0, S/2)), cols[0], (0, 0, .1)); blk(T+V((.52, -.32, S/2)), cols[1], (0, 0, .7)); blk(T+V((.33, -.12, S*1.12)), cols[2], (.2, .75, .4)); blk(T+V((1.02, .12, S*.62)), red, (.5, .35, .2)); grip = T+V((-.16, 0, S*2.9)); hold = 0
    elif isinstance(state, float):          # 0..1, one pick-and-place, for animation
        for k in range(3): blk(T+V(((0, .012, -.01)[k], 0, S*(k+.5))), cols[k], (0, 0, (.05, -.06, .04)[k]))
        A, B, up = V((-.15, -.75, 0)), T, S*4.6; g = S*.48; keys = [(0, A, S*2.3), (.2, A, S*.5+g), (.28, A, S*.5+g), (.5, A, up), (.75, B, up), (.9, B, S*3.5+g), (.94, B, S*3.5+g), (1, B, S*3.5+g*1.0+.25)]
        i = max(k for k in range(len(keys)-1) if keys[k][0] <= state); (t0, p0, z0), (t1, p1, z1) = keys[i], keys[i+1]; e = (state-t0)/(t1-t0); e = e*e*(3-2*e); grip = p0.lerp(p1, e)+V((0, 0, z0+(z1-z0)*e)); turn = .35*(1-min(1, max(0, (state-.5)/.25)))
        blk(V((A.x, A.y, S/2)) if state < .24 else V((B.x, B.y, S*3.5)) if state > .92 else grip-V((0, 0, g)), red, (0, 0, turn))
    elif state == 'lean':
        for k, dx in enumerate((0, .07, .17)): blk(T+V((dx, 0, S*(k+.5)+.01*k)), cols[k], (0, .05*k, .04*k))
        blk(T+V((.36, 0, S*3.36)), red, (0, .42, 0)); grip = T+V((-.02, 0, S*4.35)); hold = 0
    else:
        for k in range(3): blk(T+V(((0, .012, -.01)[k], 0, S*(k+.5))), cols[k], (0, 0, (.05, -.06, .04)[k]))
        if state == 'stand': blk(T+V((0, 0, S*3.5)), red); grip = T+V((0, 0, S*3.98)); hold = .0
        else: blk(V((-.15, -.75, S/2)), red, (0, 0, .35)); grip = V((-.15, -.75, S*2.3)); hold = 0
    # arm: yaw towards the grip, then a two-link solution in that plane
    base = V((-1.35, .45, 0)); d = V((grip.x-base.x, grip.y-base.y, 0)); r = d.length; u = d.normalized(); sh = base+V((0, 0, .62)); wr = grip+V((0, 0, .42)); L1, L2 = 1.38, 1.3
    dz = wr.z-sh.z; q = min(math.hypot(r, dz), L1+L2-.02); a = math.atan2(dz, r)+math.acos((L1**2+q*q-L2**2)/(2*L1*q)); el = sh+(u*math.cos(a)+V((0, 0, math.sin(a))))*L1; side = V((-u.y, u.x, 0))
    cone(base, .36, .33, .12, dark, 48, True, .02); cone(base+V((0, 0, .12)), .25, .21, .36, white, 48, True, .02)
    for p, rr in ((sh, .21), (el, .175), (wr, .13)): rod(p-side*rr*1.18, p+side*rr*1.18, rr, white); rod(p-side*rr*1.25, p-side*rr*1.17, rr*.78, org); rod(p+side*rr*1.17, p+side*rr*1.25, rr*.78, org)
    rod(sh, el, .135, white, .115); rod(el, wr, .115, white, .09); m = (sh+el)/2; ax = (el-sh).normalized(); rod(m-ax*.06, m+ax*.06, .137, org); m = (el+wr)/2; ax = (wr-el).normalized(); rod(m-ax*.05, m+ax*.05, .113, org)
    rod(wr, wr-V((0, 0, .24)), .075, dark); hand = wr-V((0, 0, .24)); yaw = turn if isinstance(state, float) else .35 if state == 'now' else 0; f = V((math.cos(yaw), math.sin(yaw), 0)); o = cube(hand, (.52, .16, .08), white, .02, (0, 0, yaw)); w = .215 if state == 'stand' or isinstance(state, float) and .24 < state < .93 else .245
    for s in (-1, 1): cube(hand+f*s*w-V((0, 0, .16)), (.05, .12, .3), dark, .012, (0, 0, yaw))


VIEW = dict(photo=8, hero=8, tour=8, view1=-52, view2=62, view3=150)
for shot in SHOTS:
    reset(); name, _, extra = shot.partition(':')
    if name in ('now', 'fall', 'lean', 'stand', 'move'):
        robot(float(extra) if extra else name); stage((1.5, -7.2, 3.3), (-.08, -.05, .85), 54, (960, 720), sun=(3.2, 'FFF0DC'), fill=.8)
    else:                                   # hero:<edge>:<angle> or photo::<angle> for animation frames
        e = [float(v or 0) for v in extra.split(':')] if extra else []; island()
        stage(*orbit(e[1] if len(e) > 1 else VIEW[name], at=(0, 0, .42)), 53 if name == 'tour' else 59, sun=(3.6, 'FFE2BD'), fill=.75)
        if name in ('hero', 'tour'): splats(e[0] if e else .05)
        if name == 'tour': cameras([('view1', 'E5484D'), ('view2', '2F7FE0'), ('view3', '2E9E4F')])
    shoot(os.path.join(OUT, shot.replace(':', '_')+'.png'))
