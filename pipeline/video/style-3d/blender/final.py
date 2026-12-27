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
groundM = pbr('ground', 'dry_ground_rocks', .05, tint=(.42, .41, .38), sat=.4, macro=.004)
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
# 1958년 도쿄처럼 빽빽하게: 집을 더 채운다 (회색 상자 때의 위치·움직임은 그대로 두고 추가만)
_old = {(round(o.location.x), round(o.location.y)) for o, _, _ in HOUSES}
for i in range(9000):
    a = rn.uniform(0, 6.283); d = 62 + (rn.random() ** 1.25) * 3400; x, y = math.cos(a) * d, math.sin(a) * d
    if abs(x - TY.x) < 60 and abs(y - TY.y) < 50: continue
    if abs(x - HP.x) < 25 and abs(y - HP.y) < 25: continue
    if abs(x - PILE.x) < 25 and abs(y - PILE.y) < 25: continue
    hb = box(f'hx{i}', rn.uniform(6, 12), rn.uniform(6, 10), rn.uniform(3.5, 7.5), (x, y, 0), cityRoot, base=True, grey=False)
    hb.rotation_euler.z = rn.uniform(-.08, .08) + (0 if rn.random() < .5 else math.pi / 2); HOUSES.append((hb, rn.uniform(1.3, 3.0), rn.uniform(0, .8)))
for hb, _, _ in HOUSES:
    setmat(hb, rn.choice(wallM)); w, dd, h = hb.dimensions; rh = dd * .42
    verts = [(-w * .56, -dd * .55, 0), (w * .56, -dd * .55, 0), (w * .56, dd * .55, 0), (-w * .56, dd * .55, 0), (-w * .56, 0, rh), (w * .56, 0, rh)]
    me = bpy.data.meshes.new('roof'); me.from_pydata(verts, [], [[0, 1, 5, 4], [2, 3, 4, 5], [0, 4, 3], [1, 2, 5], [0, 3, 2, 1]])
    ro = bpy.data.objects.new('roof', me); col.objects.link(ro); ro.parent = hb; ro.location = (0, 0, h); me.materials.append(rn.choice(roofM))
for ob, *_ in LAB: show(ob, False)

# ---------- 하늘·해·안개 ----------
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; N = w.node_tree.nodes; Lk = w.node_tree.links; N.clear()
env = N.new('ShaderNodeTexEnvironment'); env.image = img(f'{PH}/sky.hdr'); mp = N.new('ShaderNodeMapping'); tc = N.new('ShaderNodeTexCoord')
mp.inputs['Rotation'].default_value = (0, 0, math.radians(200)); Lk.new(tc.outputs['Generated'], mp.inputs['Vector']); Lk.new(mp.outputs['Vector'], env.inputs['Vector'])
bg = N.new('ShaderNodeBackground'); o = N.new('ShaderNodeOutputWorld'); Lk.new(env.outputs['Color'], bg.inputs['Color']); Lk.new(bg.outputs['Background'], o.inputs['Surface'])
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 4.2; sun.angle = math.radians(1.2); sun.color = (1, .95, .88)
so = bpy.data.objects.new('sun', sun); col.objects.link(so); so.rotation_euler = (math.radians(56), 0, math.radians(30))
hz = box('haze', 7000, 7000, 500, (0, 0, 250), grey=False); setmat(hz, volume('haze', (.8, .86, .95), .00007)); ground.scale = (6, 6, 1)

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

# ---------- 렌더 ----------
r = sc.render; r.engine = 'BLENDER_EEVEE'; r.resolution_x = 1080; r.resolution_y = 1920; r.resolution_percentage = 100
ee = sc.eevee
for k, v in [('taa_render_samples', 24), ('use_raytracing', True), ('use_shadows', True), ('shadow_ray_count', 2), ('shadow_step_count', 8),
             ('use_fast_gi', True), ('volumetric_tile_size', '8'), ('volumetric_start', .5), ('volumetric_end', 4000), ('use_volumetric_shadows', True)]:
    if hasattr(ee, k):
        try: setattr(ee, k, v)
        except Exception as e: print('skip', k, e)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
r.image_settings.file_format = 'PNG'; os.makedirs(os.path.dirname(OUT), exist_ok=True)
frames = [(round(t * FPS), OUT + f'{i + 1:02d}.png') for i, t in enumerate(TIMES)] if TIMES else \
         [(f, OUT + f'{f:04d}.png') for f in range(0, int(round(T_END * FPS)) + 1)]
for f, path in frames:
    if os.path.exists(path) and os.path.getsize(path) > 1000: continue
    t = f / FPS; update(t); colors(t); bpy.context.view_layer.update(); r.filepath = path
    bpy.ops.render.render(write_still=True); print('FRAME', f, flush=True)
print('DONE')
