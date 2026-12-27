# 도쿄타워 1958 리벳 공사장 (블렌더 Cycles). 실행:
#   blender -b -P rivet.py -- [--still 프레임] [--samples N] [--pct 200] [--out 경로]
# 재질·하늘: Poly Haven (CC0), ~/Desktop/토리블/01_소재/polyhaven 에 받아 둔다(레포에 넣지 않음).
import bpy, bmesh, math, random, sys, os
from mathutils import Vector, Matrix, Quaternion

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d):
    return type(d)(argv[argv.index(k) + 1]) if k in argv else d
STILL = arg('--still', -1); ENGINE = arg('--engine', 'cycles'); FS = arg('--from', 0); FE = arg('--to', 71); SAMPLES = arg('--samples', 256); PCT = arg('--pct', 200)
OUT = arg('--out', os.path.expanduser('~/Desktop/토리블/03_작업/blender/f_'))
PH = os.path.expanduser('~/Desktop/토리블/01_소재/polyhaven')
rnd = random.Random(11); rr = lambda a, b: rnd.uniform(a, b)
cl = lambda x: max(0, min(1, x)); lp = lambda a, b, u: a + (b - a) * u
def ss(a, b, x):
    u = cl((x - a) / (b - a)); return u * u * (3 - 2 * u)

# 좌표는 three.js와 같은 Y-up으로 계산하고, 마지막에 Z-up으로 돌린다.
V = lambda x, y, z: Vector((x, y, z))
Y2Z = Matrix.Rotation(math.radians(90), 4, 'X')

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# ---------------- 재질 ----------------
def img(path, non_color=False):
    im = bpy.data.images.load(path, check_existing=True)
    if non_color: im.colorspace_settings.name = 'Non-Color'
    return im
def pbr(name, folder, scale=1.0, tint=None, metal=0.0, rough_mul=1.0, bump=0.0, sat=1.0, val=1.0, uv=False):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); bs = N.new('ShaderNodeBsdfPrincipled')
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale)
    L.new(tc.outputs['UV' if uv else 'Object'], mp.inputs['Vector'])
    def tex(f, nc):
        t = N.new('ShaderNodeTexImage'); t.image = img(f'{PH}/{folder}/{f}', nc); t.projection = 'FLAT' if uv else 'BOX'; t.projection_blend = .5
        L.new(mp.outputs['Vector'], t.inputs['Vector']); return t
    d = tex('diff.jpg', False); c = d.outputs['Color']
    if sat != 1.0 or val != 1.0:
        hsv = N.new('ShaderNodeHueSaturation'); hsv.inputs['Saturation'].default_value = sat; hsv.inputs['Value'].default_value = val
        L.new(c, hsv.inputs['Color']); c = hsv.outputs['Color']
    if tint:
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
        mx.inputs[7].default_value = (*tint, 1); L.new(c, mx.inputs[6]); c = mx.outputs[2]
    L.new(c, bs.inputs['Base Color'])
    r = tex('rough.jpg', True); mr = N.new('ShaderNodeMath'); mr.operation = 'MULTIPLY'; mr.inputs[1].default_value = rough_mul
    L.new(r.outputs['Color'], mr.inputs[0]); L.new(mr.outputs[0], bs.inputs['Roughness'])
    n = tex('nor.jpg', True); nm = N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 1.0
    L.new(n.outputs['Color'], nm.inputs['Color'])
    if bump > 0:
        dp = tex('disp.jpg', True); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .01
        L.new(dp.outputs['Color'], bp.inputs['Height']); L.new(nm.outputs['Normal'], bp.inputs['Normal']); L.new(bp.outputs['Normal'], bs.inputs['Normal'])
    else:
        L.new(nm.outputs['Normal'], bs.inputs['Normal'])
    bs.inputs['Metallic'].default_value = metal
    L.new(bs.outputs['BSDF'], out.inputs['Surface']); return m
def flat(name, col, rough=.6, metal=0, emit=None, es=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (*col, 1); bs.inputs['Roughness'].default_value = rough; bs.inputs['Metallic'].default_value = metal
    if emit: bs.inputs['Emission Color'].default_value = (*emit, 1); bs.inputs['Emission Strength'].default_value = es
    return m

steel = pbr('steel', 'rusty_painted_metal', .7, tint=(.78, .8, .84), metal=.35, bump=.4, sat=.12, val=.95, uv=True)
plateM = pbr('plate', 'rust_coarse_01', 2.2, tint=(.8, .81, .84), metal=.3, bump=.5, sat=.18, val=.9)
wood = pbr('wood', 'weathered_planks', .9, bump=.3)
bark = pbr('bark', 'bark_brown_02', 2.0, tint=(.85, .8, .75), bump=.6)
ground = pbr('ground', 'gravel_ground_01', .45, tint=(.9, .86, .8), bump=.8)
dirt = pbr('dirt', 'dry_ground_rocks', .3, tint=(.85, .8, .72), bump=.8)
roofM = [pbr(f'roof{i}', 'grey_roof_tiles', .5, tint=t, sat=.3) for i, t in enumerate([(.3, .31, .34), (.22, .22, .24), (.4, .38, .36), (.34, .36, .42), (.48, .4, .34)])]
wallM = [pbr('wall0', 'weathered_plank_siding', .5, tint=(.55, .45, .35)), pbr('wall1', 'painted_plaster_wall', .4, tint=(.62, .58, .5), sat=.4), pbr('wall2', 'weathered_plank_siding', .5, tint=(.35, .29, .24)), pbr('wall3', 'weathered_plank_siding', .5, tint=(.25, .22, .2)), pbr('wall4', 'painted_plaster_wall', .4, tint=(.5, .48, .44), sat=.3)]
concM = pbr('conc', 'painted_plaster_wall', .2, tint=(.55, .54, .52), sat=.3)
CLOTH = [(.32, .34, .36), (.42, .38, .3), (.22, .25, .3), (.5, .44, .34), (.8, .77, .7), (.52, .45, .33), (.16, .17, .19), (.6, .57, .5), (.35, .4, .32), (.68, .63, .54)]
clothM = [pbr(f'cloth{i}', 'denim_fabric', 3, tint=tuple(min(1, x * 1.7) for x in c), sat=0, val=.9) for i, c in enumerate(CLOTH)]
skin = flat('skin', (.52, .34, .24), .55)
pipeM = flat('pipe', (.35, .34, .32), .35, .9)
hose = flat('hose', (.03, .03, .03), .6)
hot = flat('hot', (.15, .05, .02), .5, emit=(1, .32, .07), es=14)
coal = flat('coal', (.05, .02, .01), .9, emit=(1, .25, .05), es=15)

# ---------------- 메시 누적기 (재질별로 한 덩어리) ----------------
BM = {}
def bm_for(mat):
    if mat.name not in BM: BM[mat.name] = (bmesh.new(), mat)
    return BM[mat.name][0]
def look(a, b, roll=0.0):
    """a에서 b를 향하는 회전 (local +Z가 b 방향, three.js lookAt과 같은 관례)."""
    d = (b - a).normalized(); up = V(0, 1, .01) if abs(d.y) < .999 else V(1, 0, 0)
    x = up.cross(d).normalized(); y = d.cross(x)
    R = Matrix((x, y, d)).transposed().to_4x4()
    return R @ Matrix.Rotation(roll, 4, 'Z')
def tr(p): return Matrix.Translation(p)
def add_verts(mat, verts, faces, M):
    bm = bm_for(mat); vs = [bm.verts.new(M @ Vector(v)) for v in verts]
    for f in faces:
        try: bm.faces.new([vs[i] for i in f])
        except ValueError: pass
SIGHT = []
def seg_dist(p1, q1, p2, q2):
    d1 = q1 - p1; d2 = q2 - p2; r = p1 - p2; a = d1.dot(d1); e = d2.dot(d2); f = d2.dot(r); c = d1.dot(r); b = d1.dot(d2); den = a * e - b * b
    s_ = cl((b * f - c * e) / den) if den > 1e-9 else 0; t_ = cl((b * s_ + f) / e)
    s_ = cl((b * t_ - c) / a); return ((p1 + d1 * s_) - (p2 + d2 * t_)).length
def angle(a, b, size, th, roll=0.0, mat=None):
    if any(seg_dist(a, b, p, q) < .3 + size for p, q in SIGHT): return
    mat = mat or steel; L = (b - a).length; M = tr(a) @ look(a, b, roll)
    pr = [(0, 0), (size, 0), (size, th), (th, th), (th, size), (0, size)]
    pr = [(x - size / 2, y - size / 2) for x, y in pr]
    bm = bm_for(mat); uvl = bm.loops.layers.uv.verify(); n = len(pr)
    v0 = [bm.verts.new(M @ Vector((x, y, 0))) for x, y in pr]; v1 = [bm.verts.new(M @ Vector((x, y, L))) for x, y in pr]
    off = rnd.random() * 10; per = 0.0
    for i in range(n):
        j = (i + 1) % n; seg = math.dist(pr[i], pr[j])
        try: f = bm.faces.new([v0[i], v0[j], v1[j], v1[i]])
        except ValueError: per += seg; continue
        uvs = [(per, off), (per + seg, off), (per + seg, off + L), (per, off + L)]
        for lo, uv in zip(f.loops, uvs): lo[uvl].uv = uv
        per += seg
    for ring in (v0[::-1], v1):
        try:
            f = bm.faces.new(ring)
            for lo in f.loops: lo[uvl].uv = (lo.vert.co.x * .3, lo.vert.co.y * .3)
        except ValueError: pass
def box(c, sx, sy, sz, mat, R=None):
    bm = bm_for(mat); M = tr(c) @ (R or Matrix.Identity(4)) @ Matrix.Diagonal((sx, sy, sz, 1))
    bmesh.ops.create_cube(bm, size=1, matrix=M)
def cyl(a, b, r0, r1, mat, seg=12):
    bm = bm_for(mat); L = (b - a).length
    M = tr((a + b) / 2) @ look(a, b)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r0, radius2=r1, depth=L, matrix=M)
def sphere(c, r, mat, sx=1, sy=1, sz=1, R=None, seg=16):
    bm = bm_for(mat); M = tr(c) @ (R or Matrix.Identity(4)) @ Matrix.Diagonal((sx, sy, sz, 1))
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(6, seg // 2), radius=r, matrix=M)
def rivet(c, normal, r=.017, mat=None):
    # 납작한 반구 머리: 구를 법선 방향으로 눌러 놓는다
    R = look(c, c + normal); sphere(c, r * rr(.93, 1.06), mat or steel, 1, 1, .55, R, 10)

# ---------------- 탑 다리 (three.js 시험본과 같은 치수) ----------------
lean = V(.22, 1, .22).normalized(); C4 = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
wAt = lambda y: lp(9, 6.2, y / 62)
def P(y, sx, sz): return lean * y + V(sx * wAt(y) / 2, 0, sz * wAt(y) / 2)
# 가까이 장면 시선(카메라→리벳)을 가리는 부재는 빼기 위해 미리 계산
_hp = P(31.4, 1, -1) + V(-.5, -.08, -.26); _R = look(_hp, _hp + V(0, 0, -1)); _l = lambda v: (_R @ v.to_4d()).to_3d()
_t = _l(V(-.417, .36, .011)) + _hp; _n = _l(V(0, 0, 1)); _sd = _l(V(1, 0, 0))
for _c in (_t + _n * .95 + _sd * 1.05 + V(0, .3, 0), _t + _n * 2.4 - _sd * .9 + V(0, .5, 0)):
    SIGHT.append((_c, _t + _n * .05))
for sx, sz in C4:
    angle(P(0, sx, sz), P(62, sx, sz), .42, .035, 0); angle(P(0, sx, sz), P(62, sx, sz), .42, .035, math.pi)
y = 0.0
while y <= 62:
    for k in range(4):
        a, b = C4[k], C4[(k + 1) % 4]; p0, p1 = P(y, *a), P(y, *b)
        angle(p0, p1, rr(.2, .24), .022, 0)
        if y + 5.2 <= 62.1:
            angle(p0, P(y + 5.2, *b), rr(.16, .2), .02, 0); angle(p1, P(y + 5.2, *a), rr(.16, .2), .02, math.pi / 2)
        nrm = V(a[0] + b[0], 0, a[1] + b[1]).normalized(); c = p0 + nrm * .25
        R = look(c, c + nrm); w, h = rr(.95, 1.25), rr(.95, 1.2)
        box(c, w, h, .018, plateM, R)
        for i in range(5):
            for j in range(5):
                q = c + (R @ V((i - 2) * w / 5.5, (j - 2) * h / 5.5, .012).to_4d()).to_3d()
                rivet(q, nrm)
    y += 5.2

SP = 96; ctr = V(SP / 2, 0, SP / 2)
for dx, dz in [(SP, 0), (0, SP), (SP, SP)]:
    b = V(dx, 0, dz); d = (ctr - b); d.y = 0; d = d.normalized() * .22; d.y = 1; d = d.normalized()
    Pf = lambda y, sx, sz, b=b, d=d: b + d * y + V(sx * lp(9, 6.4, y / 58) / 2, 0, sz * lp(9, 6.4, y / 58) / 2)
    for c4 in C4:
        angle(Pf(0, *c4), Pf(58, *c4), .5, .05, 0); angle(Pf(0, *c4), Pf(58, *c4), .5, .05, math.pi)
    y = 0.0
    while y < 58:
        for k in range(4):
            a, e = C4[k], C4[(k + 1) % 4]
            angle(Pf(y, *a), Pf(y, *e), .3, .03); angle(Pf(y, *a), Pf(min(58, y + 5.8), *e), .25, .03); angle(Pf(y, *e), Pf(min(58, y + 5.8), *a), .25, .03)
        y += 5.8
yT = 54
pts = []
for b in [V(0, 0, 0), V(SP, 0, 0), V(SP, 0, SP), V(0, 0, SP)]:
    d = ctr - b; d.y = 0; p = b + d.normalized() * yT * .22; p.y = yT; pts.append(p)
for k in range(4):
    a, b = pts[k], pts[(k + 1) % 4]; angle(a, b, .5, .05); angle(a - V(0, 6, 0), b - V(0, 6, 0), .4, .04)
    for i in range(8):
        p = a.lerp(b, i / 8); q = a.lerp(b, (i + 1) / 8); angle(p - V(0, 6, 0), q, .25, .03); angle(p - V(0, 6, 0), p, .25, .03)
m = ctr.copy(); m.y = yT
for i in range(4): angle(m + V(math.cos(i * 1.57) * 3, 0, math.sin(i * 1.57) * 3), m + V(0, 30, 0), .3, .03)
angle(m + V(0, 27, 0), m + V(-18, 51, -6), .25, .03)

# ---------------- 통나무 비계 + 발판 ----------------
def log(a, b):
    cyl(a, b + (b - a).normalized() * .25, rr(.05, .06), rr(.045, .055), bark, 10)
def lash(p):  # 새끼줄 매듭
    sphere(p, .075, hose, 1, 1, .7, None, 8)
DECK = []
for yy in [26.2, 31.4 - 1.55, 36.6, 41.8]:
    c = P(yy, 0, 0); w = wAt(yy) / 2 + 1.4
    cs = [c + V(-w, 0, -w), c + V(w, 0, -w), c + V(w, 0, w), c + V(-w, 0, w)]
    for k in range(4):
        a, b = cs[k], cs[(k + 1) % 4]
        log(a, b); log(a + V(0, 1.05, 0), b + V(0, 1.05, 0)); log(a - V(0, 1.2, 0), a + V(0, 5.3, 0))
        lash(a); lash(a + V(0, 1.05, 0))
        n = V(b.z - a.z, 0, a.x - b.x).normalized()
        for i in range(3):
            o = n * (-.25 - i * .32); mid = a.lerp(b, .5) + o + V(0, .04 + rr(-.006, .006), 0)
            R = look(mid, mid + (b - a)) @ Matrix.Rotation(rr(-.01, .01), 4, 'Z')
            box(mid, .29, .05, (b - a).length * rr(.97, 1.0), wood, R)
    DECK.append((c, w))

# ---------------- 주인공 이음판과 달군 리벳 ----------------
HY = 31.4; HC = P(HY, 1, -1); fn = V(0, 0, -1)
hp = HC + V(-.5, -.08, -.26); HR = look(hp, hp + fn)
box(hp, 1.25, 1.15, .022, plateM, HR)
loc = lambda v: (HR @ v.to_4d()).to_3d()
nW = loc(V(0, 0, 1)); sideW = loc(V(1, 0, 0))
hole = V(-.417, .36, .011); target = loc(hole) + hp
for i in range(9):
    for j in range(8):
        if 2 < i < 6 and 2 < j < 6: continue
        if i == 1 and j == 6: continue
        rivet(loc(V((i - 4) * .139, (j - 3.5) * .144, .011)) + hp, nW, .017, plateM)
angle(hp + V(-.1, .05, -.03), hp + V(-3.2, 2.4, -.03), .2, .02); angle(hp + V(-.2, -.25, -.03), hp + V(-4.5, -.25, -.03), .22, .022)
sphere(target, .021, hot, 1, 1, .5, look(target, target + nW), 14)
# 리벳 해머
ax = (nW * .75 - sideW * .6 + V(0, .25, 0)).normalized(); at = lambda d: target + ax * d
cyl(at(.16), at(.21), .022, .026, pipeM, 20); cyl(at(.21), at(.33), .03, .03, pipeM, 20); cyl(at(.33), at(.6), .052, .052, pipeM, 20); cyl(at(.6), at(.64), .056, .05, pipeM, 20)
cyl(at(.6), at(.6) - V(0, .16, 0), .03, .026, hose, 12)

# ---------------- 작업자 ----------------
def limb(a, b, r, mat):
    cyl(a, b, r, r * .9, mat, 10); sphere(a, r, mat, seg=10); sphere(b, r * .9, mat, seg=10)
def worker(base, face, pose, ci, s=1.0):
    q = Matrix.Rotation(face, 4, 'Y'); Lw = lambda v: (q @ (v * s).to_4d()).to_3d() + base
    m = clothM[ci % 10]; m2 = clothM[(ci * 3 + 1) % 10]; bend = pose.get('bend', 0); kn = pose.get('kn', 0)
    for sgn in (-1, 1):
        k = Lw(V(sgn * .1, .48, kn * sgn * .12 + .04)); f = Lw(V(sgn * .11, .07, kn * sgn * .18))
        limb(Lw(V(sgn * .1, .92, 0)), k, .07, m2); limb(k, f, .06, m2)
        box(f + (q @ V(0, -.02, .05).to_4d()).to_3d(), .11 * s, .08 * s, .26 * s, clothM[6], q)
    hip = Lw(V(0, .92, 0)); chest = Lw(V(0, 1.36, math.sin(bend) * .35))
    cyl(hip, chest, .15 * s, .17 * s, m, 14); sphere(chest, .17 * s, m, 1, .8, .9, q, 12); sphere(hip, .15 * s, m2, seg=12)
    for k, sgn in enumerate((-1, 1)):
        a = pose['arm'][k]; sh = Lw(V(sgn * .2, 1.42, math.sin(bend) * .33))
        el = sh + (q @ (Matrix.Rotation(-a[0] * 2, 4, 'X') @ V(sgn * .05, -.27, 0).to_4d())).to_3d() * s
        hd = el + (q @ (Matrix.Rotation(-a[1] * 3, 4, 'X') @ V(0, -.25, 0).to_4d())).to_3d() * s
        limb(sh, el, .055 * s, m); limb(el, hd, .047 * s, m); sphere(hd, .045 * s, skin, seg=10)
    head = Lw(V(0, 1.66, math.sin(bend) * .42)); sphere(head, .1 * s, skin, .95, 1.15, 1.05, q, 18)
    hm = clothM[(ci * 7 + 4) % 10]
    if ci % 3 == 0:  # 머리에 두른 수건
        cyl(head + V(0, .02, 0) * s, head + V(0, .07, 0) * s, .104 * s, .1 * s, clothM[4], 16)
    else:  # 천 모자 + 챙
        sphere(head + V(0, .06, 0) * s, .108 * s, hm, 1, .55, 1.05, q, 16)
        box(head + (q @ V(0, .05, .1).to_4d()).to_3d() * 1 + V(0, 0, 0), .17 * s, .012 * s, .09 * s, hm, q @ Matrix.Rotation(-.25, 4, 'X'))
d2c, d2w = DECK[1]
worker(V(target.x + .55, d2c.y + .06, target.z - .62), math.pi * .9, {'arm': [(.75, .4), (.7, .35)], 'bend': .18}, 0)
worker(V(d2c.x - 6.2, d2c.y + .06, d2c.z - 3.4), .7, {'arm': [(.2, .1), (.5, .3)]}, 1)
worker(V(DECK[2][0].x + 4.4, DECK[2][0].y + .06, DECK[2][0].z - 6.1), -.4, {'arm': [(.6, .5), (.1, 0)], 'bend': .4}, 2)
for i in range(60):
    on = i < 16; dk, dw = DECK[i % 4]
    if on:
        side = rnd.choice([0, 1, 2, 3]); t = rr(-.8, .8); o = dw - rr(.3, .9)
        p = dk + [V(t * dw, 0, -o), V(o, 0, t * dw), V(t * dw, 0, o), V(-o, 0, t * dw)][side]; p.y = dk.y + .06
    else:
        p = V(rr(-30, 60), 0, rr(-48, -6))
    pose = {'arm': [(rr(-.1, .95), rr(0, .6)), (rr(-.1, .95), rr(0, .6))], 'bend': rr(.2, .7) if rnd.random() < .4 else rr(0, .12), 'kn': rr(.3, .8) if rnd.random() < .3 else 0}
    worker(p, rr(0, 6.28), pose, (i * 7 + 3) % 10, rr(.93, 1.06))
# 화로
fp = V(d2c.x - 5.3, d2c.y + .3, d2c.z - 2.6); cyl(fp - V(0, .22, 0), fp + V(0, .22, 0), .26, .3, plateM, 18)
cyl(fp + V(0, .2, 0), fp + V(0, .24, 0), .27, .27, coal, 18)

# ---------------- 땅·자재 더미·1958년 동네 ----------------
box(ctr - V(0, .05, 0), 9000, .1, 9000, ground)
box(V(SP / 2, -.03, SP / 2 - 30), 170, .08, 150, dirt)  # 공사장 흙바닥
for i in range(14):  # 철재 더미
    base = V(rr(-25, SP + 25), 0, rr(-40, -10)); ry = rr(0, 3.14); dirv = V(math.cos(ry), 0, math.sin(ry))
    for j in range(rnd.randint(4, 12)):
        o = V(-dirv.z, 0, dirv.x) * ((j % 5) * .45) + V(0, .05 + (j // 5) * .42, 0)
        angle(base + o, base + o + dirv * rr(7, 11), .4, .04, rr(0, 3))
for i in range(8):  # 통나무 더미
    base = V(rr(-20, SP + 20), 0, rr(-45, -15)); ry = rr(0, 3.14); dirv = V(math.cos(ry), 0, math.sin(ry)); side = V(-dirv.z, 0, dirv.x)
    for row in range(3):
        for j in range(5 - row):
            o = side * ((j + row * .5) * .13) + V(0, .065 + row * .11, 0); cyl(base + o, base + o + dirv * rr(5, 7), .065, .06, bark, 10)
roofS = 0
for i in range(9000):
    a = rr(0, 6.283); d = (rnd.random() ** 1.15) * 2600 + 95
    gx = round((ctr.x + math.cos(a) * d) / 14) * 14 + rr(-2, 2); gz = round((ctr.z + math.sin(a) * d) / 12) * 12 + rr(-2, 2)
    if -60 < gx < SP + 60 and -70 < gz < SP + 60: continue
    big = rnd.random() < .035; w = rr(14, 30) if big else rr(5, 10); dd = rr(12, 22) if big else rr(5, 9); h = rr(12, 28) if big else rr(3.2, 6.5)
    R = Matrix.Rotation((0 if rnd.random() < .5 else math.pi / 2) + rr(-.06, .06), 4, 'Y')
    box(V(gx, h / 2, gz), w, h, dd, concM if big else wallM[rnd.randrange(5)], R)
    if not big:
        rh = dd * .42
        verts = [(-w * .56, 0, -dd * .55), (w * .56, 0, -dd * .55), (w * .56, 0, dd * .55), (-w * .56, 0, dd * .55), (-w * .56, rh, 0), (w * .56, rh, 0)]
        add_verts(roofM[rnd.randrange(5)], verts, [[0, 1, 5, 4], [2, 3, 4, 5], [0, 4, 3], [1, 2, 5], [0, 3, 2, 1]], tr(V(gx, h, gz)) @ R)

# ---------------- 메시 만들기 ----------------
for name, (bm, mat) in BM.items():
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = False
    ob = bpy.data.objects.new(name, me); ob.data.materials.append(mat); sc.collection.objects.link(ob)
    ob.matrix_world = Y2Z

# ---------------- 하늘·해 ----------------
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; N = w.node_tree.nodes; Lk = w.node_tree.links; N.clear()
envt = N.new('ShaderNodeTexEnvironment'); envt.image = img(f'{PH}/sky.hdr'); mpw = N.new('ShaderNodeMapping'); tcw = N.new('ShaderNodeTexCoord')
mpw.inputs['Rotation'].default_value = (0, 0, math.radians(200)); Lk.new(tcw.outputs['Generated'], mpw.inputs['Vector']); Lk.new(mpw.outputs['Vector'], envt.inputs['Vector'])
bg = N.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = 1.0; o = N.new('ShaderNodeOutputWorld')
Lk.new(envt.outputs['Color'], bg.inputs['Color']); Lk.new(bg.outputs['Background'], o.inputs['Surface'])
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 4.2; sun.angle = math.radians(1.2); sun.color = (1, .95, .88)
so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so)
so.rotation_euler = (math.radians(56), 0, math.radians(-150 + 180))
pl = bpy.data.lights.new('rivglow', 'POINT'); pl.energy = 6; pl.color = (1, .4, .12); pl.shadow_soft_size = .02
po = bpy.data.objects.new('rivglow', pl); sc.collection.objects.link(po); po.location = Y2Z @ (target + nW * .06)

# ---------------- 카메라 (0~3초 = 시험본 1.5~4.5초 구간) ----------------
cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam
cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24; cd.dof.use_dof = True; cd.dof.aperture_blades = 6
camA = target + nW * .95 + sideW * 1.05 + V(0, .3, 0); camB = target + nW * 2.4 - sideW * .9 + V(0, .5, 0); camC = target + nW * 15 - sideW * 9 + V(0, 4.5, 0)
FPS = 24; sc.render.fps = FPS; sc.frame_start = 0; sc.frame_end = 71
for f in range(72):
    t = 1.5 + f / FPS; u1 = ss(0, 2.6, t); u2 = ss(2.8, 5, t)
    cp = camA.lerp(camB, u1 * .25).lerp(camC, u2)
    lk = target.lerp(target + V(0, 2.2, 0) + sideW * 3, u2)
    cam.matrix_world = Y2Z @ (tr(cp) @ look(cp, lk) @ Matrix.Rotation(math.pi, 4, 'Y'))
    # three.js 카메라는 -Z를 본다 → look()의 +Z를 뒤집는다
    cd.lens = 12 / math.tan(math.radians(lp(40, 46, u2)) / 2); cd.dof.focus_distance = lp((cp - target).length, (cp - lk).length, u2); cd.dof.aperture_fstop = lp(2.2, 8, u2)
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
    cd.keyframe_insert('lens', frame=f); cd.dof.keyframe_insert('focus_distance', frame=f); cd.dof.keyframe_insert('aperture_fstop', frame=f)

# ---------------- 렌더 설정 ----------------
r = sc.render; r.engine = 'CYCLES'; r.resolution_x = 1080; r.resolution_y = 1920; r.resolution_percentage = PCT
cy = sc.cycles; cy.device = 'GPU'; cy.samples = SAMPLES; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 8
prefs = bpy.context.preferences.addons['cycles'].preferences; prefs.compute_device_type = 'METAL'; prefs.get_devices()
for d in prefs.devices: d.use = True
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
# 먼 곳 옅은 안개: 땅 위에 아주 옅은 산란 부피 (채도 낮춤은 영상으로 묶을 때 ffmpeg에서)
hz = bpy.data.materials.new('haze'); hz.use_nodes = True; hn = hz.node_tree.nodes; hn.clear()
vs = hn.new('ShaderNodeVolumePrincipled'); vs.inputs['Density'].default_value = .00028; vs.inputs['Color'].default_value = (.8, .86, .95, 1); vs.inputs['Anisotropy'].default_value = .3
ho = hn.new('ShaderNodeOutputMaterial'); hz.node_tree.links.new(vs.outputs['Volume'], ho.inputs['Volume'])
hbm = bmesh.new(); bmesh.ops.create_cube(hbm, size=1, matrix=Matrix.Diagonal((7000, 7000, 500, 1))); hme = bpy.data.meshes.new('haze'); hbm.to_mesh(hme)
hob = bpy.data.objects.new('haze', hme); hob.data.materials.append(hz); sc.collection.objects.link(hob); hob.location = (SP / 2, -SP / 2, 240)
if ENGINE == 'eevee':  # 빠른 방식: 빛을 근사해서 그림
    r.engine = 'BLENDER_EEVEE'; ee = sc.eevee
    for k, v in [('taa_render_samples', 64), ('use_raytracing', True), ('use_shadows', True), ('shadow_ray_count', 2), ('shadow_step_count', 8),
                 ('use_fast_gi', True), ('fast_gi_resolution', '2'), ('volumetric_tile_size', '4'), ('use_volumetric_shadows', True)]:
        if hasattr(ee, k):
            try: setattr(ee, k, v)
            except Exception as e: print('skip', k, e)
    if hasattr(ee, 'ray_tracing_options'): ee.ray_tracing_options.resolution_scale = '1'
r.image_settings.file_format = 'PNG'; r.filepath = OUT
os.makedirs(os.path.dirname(OUT), exist_ok=True)
if STILL >= 0:
    sc.frame_set(STILL); r.filepath = OUT + f'{STILL:04d}'; bpy.ops.render.render(write_still=True)
else:
    sc.frame_start = FS; sc.frame_end = FE; r.use_overwrite = False; r.use_placeholder = True
    bpy.ops.render.render(animation=True)
