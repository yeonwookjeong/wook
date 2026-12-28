# 도쿄타워 v9 60초 최종 그림. 통과된 blockout.py의 카메라·타이밍·움직임을 그대로 쓰고 그림만 입힌다.
#   blender -b -P final.py -- [--times 2.5,7.8,...] [--out 폴더/f]   (EEVEE, 1080x1920)
# 재질·하늘: Poly Haven (CC0), ~/Desktop/토리블/01_소재/polyhaven (레포에 넣지 않음)
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'blockout.py'), encoding='utf-8').read().split('# ---------- 렌더 ----------')[0]
G = {'__file__': os.path.join(HERE, 'blockout.py'), '__name__': 'blockout', 'FINAL': True}
exec(compile(src, 'blockout.py', 'exec'), G)
globals().update({k: v for k, v in G.items() if not k.startswith('__')})
TIMES = [float(x) for x in arg('--times', '').split(',') if x]
OUT = arg('--out', os.path.expanduser('~/Desktop/토리블/03_작업/final/f'))
STEP = int(arg('--step', '1')); PCT = int(arg('--pct', '100')); SAMPLES = int(arg('--samples', '24'))   # 빠른 시험본: --pct 50 --samples 8
PH = os.path.expanduser('~/Desktop/토리블/01_소재/polyhaven')

# ---------- 재질 ----------
def img(p, nc=False):
    im = bpy.data.images.load(p, check_existing=True)
    if nc: im.colorspace_settings.name = 'Non-Color'
    return im
def pbr(name, folder, scale=1.0, tint=None, metal=0.0, sat=1.0, val=1.0, objmix=False, emit=0.0, rough=1.0, macro=0.0):
    """objmix: 물체 색(알파=섞는 정도)으로 바탕색을 바꾼다 (탑 은백색·주황). emit: 물체 색×알파로 빛남 (달군 리벳·녹는 탱크)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); bs = N.new('ShaderNodeBsdfPrincipled')
    tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3
    L.new(tc.outputs['Object'], mp.inputs['Vector'])
    def tex(f, nc):
        t = N.new('ShaderNodeTexImage'); t.image = img(f'{PH}/{folder}/{f}', nc); t.projection = 'BOX'; t.projection_blend = .5
        L.new(mp.outputs['Vector'], t.inputs['Vector']); return t
    c = tex('diff.jpg', False).outputs['Color']
    if sat != 1 or val != 1:
        h = N.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val; L.new(c, h.inputs['Color']); c = h.outputs['Color']
    if tint:
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
        mx.inputs[7].default_value = (*tint, 1); L.new(c, mx.inputs[6]); c = mx.outputs[2]
    if macro:  # 넓은 땅에서 무늬 반복이 안 보이게 큰 얼룩을 곱한다
        nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = macro; nz.inputs['Detail'].default_value = 6
        L.new(tc.outputs['Object'], nz.inputs['Vector']); mr2 = N.new('ShaderNodeMapRange'); mr2.inputs['To Min'].default_value = .45; mr2.inputs['To Max'].default_value = 1.15
        L.new(nz.outputs['Fac'], mr2.inputs['Value']); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
        L.new(c, mx.inputs[6]); L.new(mr2.outputs['Result'], mx.inputs[7]); c = mx.outputs[2]
    oi = N.new('ShaderNodeObjectInfo')
    if objmix:
        mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(oi.outputs['Alpha'], mx.inputs['Factor']); L.new(c, mx.inputs[6]); L.new(oi.outputs['Color'], mx.inputs[7]); c = mx.outputs[2]
    L.new(c, bs.inputs['Base Color'])
    r = tex('rough.jpg', True); mr = N.new('ShaderNodeMath'); mr.operation = 'MULTIPLY'; mr.inputs[1].default_value = rough
    L.new(r.outputs['Color'], mr.inputs[0]); L.new(mr.outputs[0], bs.inputs['Roughness'])
    nm = N.new('ShaderNodeNormalMap'); L.new(tex('nor.jpg', True).outputs['Color'], nm.inputs['Color']); L.new(nm.outputs['Normal'], bs.inputs['Normal'])
    bs.inputs['Metallic'].default_value = metal
    if emit:
        em = N.new('ShaderNodeVectorMath'); em.operation = 'SCALE'; L.new(oi.outputs['Color'], em.inputs[0])
        k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = emit; L.new(oi.outputs['Alpha'], k.inputs[0]); L.new(k.outputs[0], em.inputs['Scale'])
        L.new(em.outputs['Vector'], bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = 1
    L.new(bs.outputs['BSDF'], out.inputs['Surface']); return m
def glow(name, col, strength, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*col, 1); e.inputs['Strength'].default_value = strength
    if alpha < 1:
        tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = alpha
        L.new(tr.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface'])
        m.surface_render_method = 'BLENDED'
    else:
        L.new(e.outputs[0], out.inputs['Surface'])
    return m
def screen_mat():
    m = bpy.data.materials.new('screen'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission'); oi = N.new('ShaderNodeObjectInfo'); e.inputs['Strength'].default_value = 3
    L.new(oi.outputs['Color'], e.inputs['Color']); L.new(e.outputs[0], out.inputs['Surface']); return m
def volume(name, col, dens, noise=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; N.clear()
    v = N.new('ShaderNodeVolumePrincipled'); v.inputs['Density'].default_value = dens
    if noise:  # 매끈한 공 대신 뭉게뭉게한 구름: 가장자리로 갈수록 옅어지고 잡음으로 덩어리진다
        L = m.node_tree.links; tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.2; nz.inputs['Detail'].default_value = 8; nz.inputs['Roughness'].default_value = .62
        L.new(tc.outputs['Object'], nz.inputs['Vector']); ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(tc.outputs['Object'], ln.inputs[0])
        a = N.new('ShaderNodeMath'); a.operation = 'SUBTRACT'; L.new(nz.outputs['Fac'], a.inputs[0]); L.new(ln.outputs['Value'], a.inputs[1])
        b = N.new('ShaderNodeMapRange'); b.inputs['From Min'].default_value = -.2; b.inputs['From Max'].default_value = .12; b.inputs['To Max'].default_value = dens * 3
        L.new(a.outputs[0], b.inputs['Value']); L.new(b.outputs['Result'], v.inputs['Density'])
    v.inputs['Color'].default_value = (*col, 1)
    v.inputs['Density'].default_value = dens; v.inputs['Color'].default_value = (*col, 1); v.inputs['Anisotropy'].default_value = .3
    o = N.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(v.outputs['Volume'], o.inputs['Volume']); return m

steel = pbr('steel', 'rusty_painted_metal', .5, tint=(.78, .8, .84), metal=.35, sat=.12, val=.95, objmix=True)
plateM = pbr('plate', 'rust_coarse_01', .45, tint=(.8, .81, .84), metal=.3, sat=.18, val=.9)
hotM = pbr('hot', 'rust_coarse_01', 2, tint=(.8, .81, .84), metal=.3, sat=.18, val=.9, emit=2.5)
groundM = pbr('ground', 'gravel_ground_01', .08, tint=(.52, .5, .46), sat=1.0, macro=.004)
dirtM = pbr('dirt', 'dry_ground_rocks', .08, tint=(.85, .8, .72))
woodM = pbr('wood', 'weathered_planks', .5)
darkwood = pbr('darkwood', 'weathered_planks', .8, tint=(.35, .28, .22))
wallM = [pbr('wall0', 'weathered_plank_siding', .25, tint=(.55, .45, .35)), pbr('wall1', 'painted_plaster_wall', .2, tint=(.62, .58, .5), sat=.4),
         pbr('wall2', 'weathered_plank_siding', .25, tint=(.35, .29, .24)), pbr('wall3', 'weathered_plank_siding', .25, tint=(.25, .22, .2)),
         pbr('wall4', 'painted_plaster_wall', .2, tint=(.5, .48, .44), sat=.3)]
roofM = [pbr(f'roof{i}', 'grey_roof_tiles', .3, tint=t, sat=.3) for i, t in enumerate([(.3, .31, .34), (.22, .22, .24), (.4, .38, .36), (.34, .36, .42), (.48, .4, .34)])]
tankM = pbr('tank', 'rusty_painted_metal', .6, tint=(.36, .4, .24), sat=0, metal=.3, emit=30)
weldM = glow('weld', (.6, .8, 1), 40); puddleM = glow('molten', (1, .32, .06), 14); ringM = glow('wave', (.55, .8, 1), 6, .35); windM = glow('wind', (1, 1, 1), 2, .1)
cloudM = volume('cloud', (1, 1, 1), .25, noise=True); scrM = screen_mat()
def rivet_mat():
    """달군 리벳: 가운데는 노랗게, 가장자리는 붉게 식어 보이게 (납작한 원판처럼 안 보이게)."""
    m = bpy.data.materials.new('rivet'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; N.clear()
    out = N.new('ShaderNodeOutputMaterial'); bs = N.new('ShaderNodeBsdfPrincipled'); oi = N.new('ShaderNodeObjectInfo'); lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .35
    bs.inputs['Base Color'].default_value = (.12, .11, .1, 1); bs.inputs['Metallic'].default_value = .8; bs.inputs['Roughness'].default_value = .35
    cr = N.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position = 0; e[0].color = (1, .42, .08, 1); e[1].position = .8; e[1].color = (.45, .04, .0, 1)
    L.new(lw.outputs['Facing'], cr.inputs['Fac'])
    inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; L.new(lw.outputs['Facing'], inv.inputs[1])
    k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; L.new(oi.outputs['Alpha'], k.inputs[0]); L.new(inv.outputs[0], k.inputs[1])
    k2 = N.new('ShaderNodeMath'); k2.operation = 'MULTIPLY'; k2.inputs[1].default_value = 3; L.new(k.outputs[0], k2.inputs[0])
    L.new(cr.outputs['Color'], bs.inputs['Emission Color']); L.new(k2.outputs[0], bs.inputs['Emission Strength'])
    L.new(bs.outputs['BSDF'], out.inputs['Surface']); return m
rivM = rivet_mat()
planeM = bpy.data.materials.new('plane2'); planeM.use_nodes = True
_b = planeM.node_tree.nodes['Principled BSDF']; _b.inputs['Base Color'].default_value = (.78, .8, .83, 1); _b.inputs['Metallic'].default_value = 1; _b.inputs['Roughness'].default_value = .32

# ---------- 비행기·리벳 모양 다듬기 (위치·움직임은 회색 상자 그대로) ----------
def new_plane_mesh():
    bm = bmesh.new(); SEGN = 32
    # 동체: 앞(+X)은 둥근 코, 뒤는 위로 들린 꼬리
    prof = [(15.2, .05, .0), (14.6, .7, -.05), (13.5, 1.35, -.05), (11.5, 1.8, 0), (8, 1.95, 0), (-4, 1.95, 0), (-9, 1.5, .35), (-13, .85, .8), (-15.5, .3, 1.1)]
    rings = []
    for x, r, zo in prof:
        rings.append([bm.verts.new((x, r * math.cos(2 * math.pi * k / SEGN), zo + r * math.sin(2 * math.pi * k / SEGN))) for k in range(SEGN)])
    for a, b in zip(rings, rings[1:]):
        for k in range(SEGN): bm.faces.new((a[k], a[(k + 1) % SEGN], b[(k + 1) % SEGN], b[k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    for f in bm.faces: f.smooth = True
    def slab(pts, th, z, vert=False):
        """얇은 판 (날개·꼬리날개). pts: 평면 윤곽, vert=True면 세로(수직꼬리)."""
        top = [bm.verts.new((x, y, z + th / 2) if not vert else (x, th / 2, y)) for x, y in pts]
        bot = [bm.verts.new((x, y, z - th / 2) if not vert else (x, -th / 2, y)) for x, y in pts]
        bm.faces.new(top); bm.faces.new(bot[::-1]); n = len(pts)
        for k in range(n): bm.faces.new((top[k], bot[k], bot[(k + 1) % n], top[(k + 1) % n]))
    for s_ in (1, -1):
        slab([(4, 0), (-2.5, 0), (-4.2, 15.5 * s_), (-1.8, 15.5 * s_)][::s_], .35, -.6)       # 주날개 (뒤로 살짝 젖힘)
        slab([(-11, 0), (-14.6, 0), (-15.4, 5.2 * s_), (-13.7, 5.2 * s_)][::s_], .22, 1.0)   # 꼬리날개
        for yy in (4.8, 9.2):                                                                  # 프로펠러 엔진
            bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=.55, radius2=.75, depth=3.6,
                                  matrix=Matrix.Translation((1.6, yy * s_, -.55)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
    slab([(-10.5, 1.2), (-15.4, 1.2), (-15.8, 6.2), (-13.6, 6.2)], .22, 0, vert=True)       # 수직꼬리
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = bpy.data.meshes.new('plane2'); bm.normal_update(); bm.to_mesh(me); bm.free(); return me
plane.data = new_plane_mesh()
_rb = bmesh.new(); bmesh.ops.create_uvsphere(_rb, u_segments=32, v_segments=16, radius=.14)
for f in _rb.faces: f.smooth = True
RIVME = bpy.data.meshes.new('rivet2'); _rb.to_mesh(RIVME); _rb.free()

# ---------- 그림 입히기 ----------
def setmat(o, m):
    if o.type != 'MESH': return
    o.data.materials.clear(); o.data.materials.append(m)
def lattice(o, step, thick):
    """회색 상자 철탑 → 가로대와 X자 사재가 있는 철골 (안이 비쳐 보임)."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.normal.z) > .9], context='FACES_ONLY')
    zs = [v.co.z for v in bm.verts]; z0, z1 = min(zs), max(zs); n = max(1, round((z1 - z0) / step))
    for k in range(1, n):
        z = z0 + (z1 - z0) * k / n
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1))
    bmesh.ops.poke(bm, faces=bm.faces[:])
    bm.to_mesh(o.data); bm.free()
    md = o.modifiers.new('wire', 'WIREFRAME'); md.thickness = thick; md.use_even_offset = True; md.use_replace = True
    setmat(o, steel)
for o in SEG: lattice(o, 9, max(.35, min(1.3, o.dimensions.x * .018)))
for o, _ in FOREST: lattice(o, 12, .45)
for o in TOW3: lattice(o, 12, .5)
for e in DASH:
    for c in e.children: setmat(c, glow('dash', (1, 1, 1), 1.5, .25))
for o in [deck1, deck2, top47, weld.parent or plate] + [b for b in PILEB] + [d for d, _ in DEBRIS]: setmat(o, steel)
setmat(plate, plateM); setmat(weld, weldM)
for o in RIV:
    o.data = RIVME if 'RIVME' in globals() else o.data
    setmat(o, rivM)
setmat(ground, groundM); setmat(yard, dirtM); setmat(puddle, puddleM); setmat(plane, planeM)
for o, _ in TANK: setmat(o, tankM)
for o in RING: setmat(o, ringM)
for o in WIND: setmat(o, windM)
for o, _, _ in CLOUD: setmat(o, cloudM)
for c in tvh.children:
    setmat(c, wallM[0] if c.name != 'tv_roof' else roofM[1])
setmat(tvbody, darkwood); setmat(tvscreen, scrM); setmat(bpy.data.objects['tvstand'], woodM)
rn = random.Random(3)
# ---------- 1958년 도쿄 동네: 골목으로 나뉜 블록에 집이 빽빽하고, 나무·공원·콘크리트 건물이 섞임 ----------
for o, _, _ in HOUSES: show(o, False); o.hide_viewport = True   # 회색 상자 때 흩뿌린 집은 숨기고 새 동네로 바꾼다
treeM = pbr('tree', 'bark_brown_02', .4, tint=(.14, .36, .08), sat=1.8, val=1.0)
concM = [pbr('conc0', 'painted_plaster_wall', .15, tint=(.86, .78, .6), sat=1.1), pbr('conc1', 'painted_plaster_wall', .15, tint=(.62, .7, .74), sat=1.1)]
roofM = [pbr(f'roofc{i}', 'grey_roof_tiles', .3, tint=t, sat=1.3) for i, t in enumerate([
    (.2, .22, .3), (.28, .3, .38), (.16, .17, .21), (.18, .34, .62), (.72, .2, .1), (.5, .3, .16), (.18, .48, .34)])]
ROOFW = [5, 4, 4, 2.5, 2.2, 1.5, 1]
wallM = [pbr('wallc0', 'weathered_plank_siding', .25, tint=(.7, .46, .28), sat=1.3), pbr('wallc1', 'painted_plaster_wall', .2, tint=(.92, .84, .66), sat=1.1),
         pbr('wallc2', 'weathered_plank_siding', .25, tint=(.5, .32, .2), sat=1.3), pbr('wallc3', 'painted_plaster_wall', .2, tint=(.82, .76, .62), sat=1.0)]
MATS = wallM + roofM + [treeM] + concM; MW, MR, MT, MC = 0, len(wallM), len(wallM) + len(roofM), len(wallM) + len(roofM) + 1
# 카메라가 낮게 지나가는 길 근처는 집을 비워 둔다 (가까운 장면에서 집이 카메라를 가리지 않게)
NOGO = set(); CELL = 10
for k in range(int(T_END * 10)):
    cp, tg, _ = cam_pose(k / 10)
    if cp.z > 45: continue
    dv = (tg - cp); L = min(dv.length, 80); dv = dv.normalized() if dv.length else V(0, 0, 0)
    for j in range(0, int(L) + 1, 4):
        q = cp + dv * j
        if q.z > 30: break
        for ix in (-1, 0, 1):
            for iy in (-1, 0, 1): NOGO.add((int(q.x // CELL) + ix, int(q.y // CELL) + iy))
def free(x, y):
    if x * x + y * y < 135 ** 2: return False                       # 탑 자리 둘레는 시바 공원
    if abs(x - TY.x) < 62 and abs(y - TY.y) < 52: return False
    if abs(x - HP.x) < 9 and abs(y - HP.y) < 9: return False
    if abs(x - PILE.x) < 22 and abs(y - PILE.y) < 22: return False
    return (int(x // CELL), int(y // CELL)) not in NOGO
class MB:
    def __init__(s): s.v, s.f, s.m = [], [], []
    def quad(s, pts, mi): n = len(s.v); s.v += pts; s.f.append(list(range(n, n + len(pts)))); s.m.append(mi)
    def house(s, cx, cy, w, d, h, rot, wm, rm, rh=None):
        c, si = math.cos(rot), math.sin(rot); P = lambda x, y, z: (cx + x * c - y * si, cy + x * si + y * c, z)
        a = [P(-w / 2, -d / 2, 0), P(w / 2, -d / 2, 0), P(w / 2, d / 2, 0), P(-w / 2, d / 2, 0)]; t = [(x, y, h) for x, y, _ in a]
        for i in range(4): s.quad([a[i], a[(i + 1) % 4], t[(i + 1) % 4], t[i]], wm)
        if rh is None: s.quad(t, rm); return
        e = [P(-w * .56, -d * .56, h), P(w * .56, -d * .56, h), P(w * .56, d * .56, h), P(-w * .56, d * .56, h)]; r0 = P(-w * .56, 0, h + rh); r1 = P(w * .56, 0, h + rh)
        s.quad([e[0], e[1], r1, r0], rm); s.quad([e[2], e[3], r0, r1], rm); s.quad([e[0], r0, e[3]], rm); s.quad([e[1], e[2], r1], rm); s.quad([e[0], e[3], e[2], e[1]], rm)
    def tree(s, cx, cy, r, h):
        n = len(s.v); s.v += [(cx + r * math.cos(k * math.pi / 3), cy + r * math.sin(k * math.pi / 3), h * .35) for k in range(6)] + [(cx, cy, h), (cx, cy, h * .1)]
        for k in range(6): s.f.append([n + k, n + (k + 1) % 6, n + 6]); s.m.append(MT); s.f.append([n + (k + 1) % 6, n + k, n + 7]); s.m.append(MT)
    def build(s, name, loc):
        me = bpy.data.meshes.new(name); me.from_pydata([(x - loc[0], y - loc[1], z) for x, y, z in s.v], [], s.f)
        for m in MATS: me.materials.append(m)
        me.polygons.foreach_set('material_index', s.m); me.update()
        o = bpy.data.objects.new(name, me); col.objects.link(o); o.parent = cityRoot; o.location = (loc[0], loc[1], 0); return o
NEW = []; ROT = math.radians(14); cR, sR = math.cos(ROT), math.sin(ROT); BL = 48; ST = 6; RMAX = 2400
pick_roof = lambda: MR + rn.choices(range(len(roofM)), ROOFW)[0]
nb = int(RMAX / BL) + 1
for bi in range(-nb, nb + 1):
    for bj in range(-nb, nb + 1):
        bx, by = bi * BL, bj * BL; cx, cy = bx * cR - by * sR, bx * sR + by * cR; dist = math.hypot(cx, cy)
        if dist > RMAX + rn.uniform(-300, 0): continue
        if bi % 7 == 0 or bj % 7 == 0: inner = BL - ST - 8          # 큰길은 더 넓게
        else: inner = BL - ST
        mb = MB(); park = rn.random() < .05
        if dist < 135: park = True
        far = dist > 1300; step = 9.5 if not far else 12
        n = int(inner // step); off = -inner / 2 + step / 2
        conc = (dist < 1000 and rn.random() < .035 and not park)
        for ii in range(n):
            for jj in range(n):
                lx, ly = off + ii * step + rn.uniform(-.6, .6), off + jj * step + rn.uniform(-.6, .6)
                x, y = cx + lx * cR - ly * sR, cy + lx * sR + ly * cR
                if not free(x, y):
                    if x * x + y * y < 135 ** 2 and x * x + y * y > 66 ** 2 and abs(x - PILE.x) > 22 and (int(x // CELL), int(y // CELL)) not in NOGO:
                        for _ in range(2): mb.tree(x + rn.uniform(-3, 3), y + rn.uniform(-3, 3), rn.uniform(3.5, 6), rn.uniform(9, 15))
                    continue
                if park or rn.random() < .07:
                    for _ in range(2): mb.tree(x + rn.uniform(-3, 3), y + rn.uniform(-3, 3), rn.uniform(3, 5), rn.uniform(7, 13))
                    continue
                if conc and ii < 2 and jj < 2:
                    if ii == 0 and jj == 0: mb.house(x + step / 2 * cR - step / 2 * sR, y + step / 2 * sR + step / 2 * cR, step * 1.9, step * 1.9, rn.uniform(12, 22), ROT, MC + rn.randrange(2), MC + rn.randrange(2))
                    continue
                if rn.random() < .05: continue                                  # 마당·빈터
                w, d = step - rn.uniform(.8, 2.2), step - rn.uniform(.8, 2.2); h = rn.uniform(3.2, 6.5) if rn.random() < .8 else rn.uniform(6.5, 8.5)
                rot = ROT + (0 if rn.random() < .5 else math.pi / 2) + rn.uniform(-.04, .04)
                mb.house(x, y, w, d, h, rot, MW + rn.randrange(len(wallM)), pick_roof(), rh=d * rn.uniform(.3, .45))
        if mb.f: NEW.append(mb.build(f'blk{bi}_{bj}', (cx, cy)))
HOUSES[:] = [(o, rn.uniform(1.3, 2.6), rn.uniform(0, .8)) for o in NEW]   # 14번 '도시가 자람'은 블록 단위로
print('city blocks', len(NEW), 'faces', sum(len(o.data.polygons) for o in NEW), flush=True)
for ob, *_ in LAB: show(ob, False)

# ---------- 하늘·해·안개 ----------
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; N = w.node_tree.nodes; Lk = w.node_tree.links; N.clear()
env = N.new('ShaderNodeTexEnvironment'); env.image = img(f'{PH}/sky.hdr'); mp = N.new('ShaderNodeMapping'); tc = N.new('ShaderNodeTexCoord')
mp.inputs['Rotation'].default_value = (0, 0, math.radians(200)); Lk.new(tc.outputs['Generated'], mp.inputs['Vector']); Lk.new(mp.outputs['Vector'], env.inputs['Vector'])
bg = N.new('ShaderNodeBackground'); o = N.new('ShaderNodeOutputWorld'); Lk.new(env.outputs['Color'], bg.inputs['Color']); Lk.new(bg.outputs['Background'], o.inputs['Surface'])
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 5.0; sun.angle = math.radians(1.2); sun.color = (1, .87, .7)
sun.shadow_maximum_resolution = float(os.environ.get('DBG_SHRES', '.12'))  # 멀리서 볼 때 그림자를 너무 잘게 계산해 저장 공간이 넘치는 것 막기 (땅이 몇 장씩 어두워지던 원인)
so = bpy.data.objects.new('sun', sun); col.objects.link(so); so.rotation_euler = (math.radians(60), 0, math.radians(30))
def far_city(m):
    N = m.node_tree.nodes; L = m.node_tree.links; bs = [n for n in N if n.type == 'BSDF_PRINCIPLED'][0]
    src = bs.inputs['Base Color'].links[0].from_socket
    geo = N.new('ShaderNodeNewGeometry'); ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(geo.outputs['Position'], ln.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 2150; mr.inputs['From Max'].default_value = 2500; L.new(ln.outputs['Value'], mr.inputs['Value'])
    br = N.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = .09; br.inputs['Mortar Size'].default_value = .12
    br.inputs['Color1'].default_value = (.16, .18, .24, 1); br.inputs['Color2'].default_value = (.3, .2, .16, 1); br.inputs['Mortar'].default_value = (.3, .3, .3, 1)
    L.new(geo.outputs['Position'], br.inputs['Vector'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(mr.outputs['Result'], mx.inputs['Factor']); L.new(src, mx.inputs[6]); L.new(br.outputs['Color'], mx.inputs[7])
    L.new(mx.outputs[2], bs.inputs['Base Color'])
far_city(groundM)
hz = box('haze', 7000, 7000, 500, (0, 0, 250), grey=False); setmat(hz, volume('haze', (.72, .82, 1.0), .00005)); ground.scale = (2.5, 2.5, 1)

# ---------- 시간에 따라 바뀌는 색 ----------
def colors(t):
    silver = ss(p12[0] + .6, p12[0] + 1.2, t) * (t < TL[13]['start'])
    for i, o in enumerate(SEG + [deck1, deck2]):
        idx = i if i < 12 else (6 if o is deck1 else 10)
        if t > p13[1] + .3 + (11 - idx) * .11: o.color = (*(ORANGE if idx % 2 == 0 else WHITE), 1)
        else: o.color = (.86, .87, .9, silver * .85)
    for k, o in enumerate(RIV):
        tb = p7[2] + .3 + k * .32; o.color = (1, .35, .08, math.exp(-max(0, t - tb) * .8) if t >= tb else 0)
    melt = sm(p10[0] + .3, p10[0] + 1.6, t)
    for o, _ in TANK: o.color = (1, .3, .05, melt)

# ---------- 철골이 카메라 바로 앞을 휙 가리는 깜빡임 막기 ----------
LATT = SEG + [o for o, _ in FOREST] + list(TOW3)
def near_clip():
    """카메라에서 8m 안에 철골이 있으면 그만큼만 앞을 잘라 낸다 (리벳 판·용접보다 앞까지만)."""
    dg = bpy.context.evaluated_depsgraph_get(); c = cam.matrix_world.translation; dmin = 1e9
    for o in LATT:
        if o.hide_render: continue
        mw = o.matrix_world; inv = mw.inverted(); lc = inv @ c
        bb = [Vector(v) for v in o.bound_box]; lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb))); hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
        if any(lc[i] < lo[i] - 4 or lc[i] > hi[i] + 4 for i in range(3)): continue
        ok, loc, _, _ = o.evaluated_get(dg).closest_point_on_mesh(lc)
        if ok: dmin = min(dmin, ((mw @ loc) - c).length)
    clip = .05
    if dmin < 8:
        pc = cam.matrix_world.inverted() @ plate.matrix_world.translation   # 판이 화면 앞쪽에 있을 때만 판보다 앞까지로 제한
        lim = (-pc.z - 2.2) if (not plate.hide_render and pc.z < 0) else 99
        clip = max(.05, min(dmin + 15.0, 30.0, lim))
    cd.clip_start = clip
    if os.environ.get('CLIPDBG'): print('CLIP', round(dmin, 2), round(clip, 2), flush=True)

# ---------- 렌더 ----------
r = sc.render; r.engine = 'BLENDER_EEVEE'; r.resolution_x = 1080; r.resolution_y = 1920; r.resolution_percentage = PCT
ee = sc.eevee
for k, v in [('taa_render_samples', SAMPLES), ('use_raytracing', True), ('use_shadows', True), ('shadow_ray_count', 2), ('shadow_step_count', 8),
             ('use_fast_gi', True), ('volumetric_tile_size', '8'), ('volumetric_start', .5), ('volumetric_end', 4000), ('use_volumetric_shadows', True), ('shadow_pool_size', '2048'), ('shadow_resolution_scale', 0.5)]:
    if hasattr(ee, k):
        try: setattr(ee, k, v)
        except Exception as e: print('skip', k, e)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
if os.environ.get('DBG_NOSUNSHADOW'): sun.use_shadow = False
if os.environ.get('DBG_NOVOLSHADOW'): ee.use_volumetric_shadows = False
if os.environ.get('DBG_NOHAZE'): hz.hide_render = True
if os.environ.get('DBG_SHSCALE'): ee.shadow_resolution_scale = float(os.environ['DBG_SHSCALE'])
r.image_settings.file_format = 'PNG'; os.makedirs(os.path.dirname(OUT), exist_ok=True)
frames = [(round(t * FPS), OUT + f'{i + 1:02d}.png') for i, t in enumerate(TIMES)] if TIMES else \
         [(f, OUT + f'{f:04d}.png') for f in range(0, int(round(T_END * FPS)) + 1, STEP)]
for f, path in frames:
    if os.path.exists(path) and os.path.getsize(path) > 1000: continue
    t = f / FPS; update(t); colors(t); bpy.context.view_layer.update(); near_clip(); r.filepath = path
    bpy.ops.render.render(write_still=True); print('FRAME', f, flush=True)
print('DONE')
