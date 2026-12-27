# 도쿄타워 v9 60초 — 움직임 확정용 회색 상자 (재질·하늘·사람 없음)
#   blender -b -P blockout.py -- [--out 폴더] [--from 초] [--to 초] [--step N]
# 카메라·타이밍은 여기서 통과되면 최종 장면에 그대로 쓴다 (cam_pose, PH).
import bpy, bmesh, math, random, sys, os, json
from mathutils import Vector, Matrix

FINAL = globals().get('FINAL', False)  # final.py가 이 파일을 불러 그림을 입힐 때 True
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d): return type(d)(argv[argv.index(k) + 1]) if k in argv else d
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = arg('--out', os.path.expanduser('~/Desktop/토리블/03_작업/blockout/f'))
FPS = 24; T_END = 56.41  # 15번 줄 시작에서 멈춤
T_FROM = arg('--from', 0.0); T_TO = arg('--to', T_END); STEP = arg('--step', 1)
FONT = os.path.join(HERE, '..', 'node_modules', 'pretendard', 'dist', 'public', 'static', 'Pretendard-Bold.otf')
TL = {d['n']: d for d in json.load(open(os.path.join(HERE, '..', 'voice', 'v9-timing.json')))}

V = lambda x, y, z: Vector((x, y, z))
cl = lambda x: max(0.0, min(1.0, x)); lp = lambda a, b, u: a + (b - a) * u
def ss(a, b, x): u = cl((x - a) / (b - a)); return u * u * (3 - 2 * u)
def sm(a, b, x): u = cl((x - a) / (b - a)); return u * u * u * (u * (u * 6 - 15) + 10)
rnd = random.Random(7); rr = lambda a, b: rnd.uniform(a, b)

# ---------- 구절 시각: 줄 시간을 글자 수 비율로 나눈다 ----------
def phr(n, *frags):
    L = TL[n]; c = [len(f.replace(' ', '')) for f in frags]; tot = sum(c); t = L['start']; out = []
    for k in c: out.append(t); t += (L['end'] - L['start']) * k / tot
    return out
p1 = phr(1, '방송국마다 철탑을 하나씩 세우면,', '도시는 철탑 숲이 됩니다.')
p2 = phr(2, '실제로 이 도시엔 방송국 세 곳이 세운 150미터 넘는 철탑이 셋이나 있었고,', '방송국은 더 생길 참이었죠.')
p3 = phr(3, '그래서 탑 하나로 합치기로 합니다.')
p4 = phr(4, '그런데 전파를 멀리 보내려면,', '380미터는 돼야 한다고 봤습니다.')
p5 = phr(5, '문제는 바람이었죠.', '그 높이면 안테나가 몇 미터씩 흔들려서,', '집집마다 TV 화면이 깨집니다.')
p6 = phr(6, '그래서 47미터를 잘라 냅니다.')
p7 = phr(7, '이번엔 태풍과 지진을 버텨야 했습니다.', '그래서 용접 대신,', '무겁지만 확실한 리벳으로 박아 올리죠.')
p8 = phr(8, '그러자 이번엔 철이 문제였습니다.', '4천 톤이 필요한데,', '전쟁에 진 이 나라엔 좋은 강철이 귀했거든요.')
p9 = phr(9, '그때 눈에 들어온 게,', '한국전쟁이 끝나고 고철이 된 미군 탱크였습니다.')
p10 = phr(10, '90대쯤을 녹여,', '탑 위쪽 철골로 썼다고 하죠.', '확실한 기록이 아니라, 해체업자 쪽 증언으로 전해지는 이야기입니다.')
p11 = phr(11, '그렇게 탑이 하늘로 솟자,', '이번엔 비행기가 문제였습니다.')
p12 = phr(12, '원래는 은백색으로 칠할 계획이었는데,', '너무 높아 위험하다며', '항공업계가 눈에 띄는 색을 요구한 겁니다.')
p13 = phr(13, '그래서 이 탑은,', '주황과 흰색이 됐습니다.')
p14 = phr(14, '철탑 숲을 막으려다,', '바람에 깎이고,', '비행기 때문에 색까지 바뀐 탑.')

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; col = sc.collection

# ---------- 만들기 도구 ----------
GREY = []  # 거리로 회색을 정하는 물건
def obj_from_bm(name, bm, parent=None, loc=(0, 0, 0), grey=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); col.objects.link(ob); ob.location = loc
    if parent: ob.parent = parent
    if grey: GREY.append(ob)
    return ob
def box(name, sx, sy, sz, loc=(0, 0, 0), parent=None, base=False, grey=True):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((0, 0, .5 if base else 0)) @ Matrix.Diagonal((sx, sy, sz, 1)))
    return obj_from_bm(name, bm, parent, loc, grey)
def frustum(name, r0, r1, h, loc=(0, 0, 0), parent=None, base=True, seg=4, grey=True):
    bm = bmesh.new(); M = Matrix.Translation((0, 0, h / 2 if base else 0)) @ Matrix.Rotation(math.pi / 4 if seg == 4 else 0, 4, 'Z')
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r0, radius2=r1, depth=h, matrix=M)
    return obj_from_bm(name, bm, parent, loc, grey)
def empty(name, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); col.objects.link(e); e.location = loc; return e
def show(ob, on):
    ob.hide_render = not on
    for c in ob.children: c.hide_render = not on

cityRoot = empty('city')
ground = box('ground', 8000, 8000, 1, (0, 0, -.5), cityRoot, grey=False)

# ---------- 동네 ----------
TY = V(430, -260, 0); HP = V(150, -300, 0); PILE = V(112, -160, 0)
HOUSES = []
for i in range(900):
    a = rr(0, 6.283); d = 130 + (rnd.random() ** 1.3) * 1700
    x, y = math.cos(a) * d, math.sin(a) * d
    if abs(x - TY.x) < 60 and abs(y - TY.y) < 50: continue
    if abs(x - HP.x) < 25 and abs(y - HP.y) < 25: continue
    if abs(x - PILE.x) < 25 and abs(y - PILE.y) < 25: continue
    w, dd, h = rr(7, 14), rr(7, 12), rr(4, 9)
    hb = box(f'h{i}', w, dd, h, (x, y, 0), cityRoot, base=True); hb.rotation_euler.z = rr(-.1, .1) + (0 if rnd.random() < .5 else math.pi / 2)
    HOUSES.append((hb, rr(1.4, 3.2), rr(0, .8)))
# TV가 있는 집 (앞벽에 창문)
tvh = empty('tvhouse', HP); tvh.parent = cityRoot
for nm, sx, sy, sz, p in [('back', 8, .3, 3.2, (0, 3.5, 1.6)), ('left', .3, 7, 3.2, (-4, 0, 1.6)), ('right', .3, 7, 3.2, (4, 0, 1.6)), ('roof', 8.6, 7.6, .4, (0, 0, 3.4)),
                          ('fl', 2.4, .3, 3.2, (-2.8, -3.5, 1.6)), ('fr', 2.4, .3, 3.2, (2.8, -3.5, 1.6)), ('fb', 3.2, .3, 1.0, (0, -3.5, .5)), ('ft', 3.2, .3, .8, (0, -3.5, 2.8))]:
    box('tv_' + nm, sx, sy, sz, p, tvh)
tvbody = box('tvbody', 1.2, .5, .85, (0, 1.5, 1.0), tvh)
tvscreen = box('tvscreen', 1.0, .04, .66, (0, 1.24, 1.02), tvh, grey=False)
box('tvstand', .9, .5, .6, (0, 1.5, .3), tvh)

# ---------- 철탑들 ----------
FOREST = []
for i in range(36):
    a = rr(0, 6.283); d = rr(260, 1300); h = rr(60, 160)
    FOREST.append((frustum(f'forest{i}', rr(6, 10), 1.2, h, (math.cos(a) * d, math.sin(a) * d, 0)), rr(0, .9)))
REAL = [('NHK 177m', V(-300, 150, 0), 177), ('니혼TV 153m', V(380, 320, 0), 153), ('라디오도쿄TV 174m', V(60, -420, 0), 174)]
TOW3 = [frustum(f'real{k}', 11, 1.5, h, p) for k, (_, p, h) in enumerate(REAL)]
DASH = []
for k, p in enumerate([V(-700, -120, 0), V(620, -180, 0), V(-220, 620, 0), V(520, 720, 0)]):
    e = empty(f'dash{k}', p)
    for j in range(8): box(f'dash{k}_{j}', 16, 16, 12, (0, 0, 8 + j * 21), e)
    DASH.append(e)

# ---------- 하나로 합친 탑 ----------
root = empty('tower')
rr_ = lambda h: 2.5 + 55 * (1 - h / 333) ** 2.2
H = [0, 25, 50, 75, 100, 125, 150, 180, 210, 240, 270, 300, 333]
SEG = []
for i in range(12):
    o = frustum(f'seg{i}', rr_(H[i]), rr_(H[i + 1]), H[i + 1] - H[i], (0, 0, (H[i] + H[i + 1]) / 2), root, base=False)
    SEG.append(o)
deck1 = box('deck150', rr_(150) * 1.6, rr_(150) * 1.6, 9, (0, 0, 150), root)
deck2 = box('deck250', rr_(250) * 1.9, rr_(250) * 1.9, 6, (0, 0, 250), root)
UPPER = SEG[6:] + [deck2]  # 무너졌다가 탱크 철로 다시 올라가는 위쪽
UBASE = {o.name: o.location.copy() for o in UPPER}
top47 = frustum('top47', 2.5, .5, 47, (0, 0, 333), root)
RING = []
for k in range(3):
    bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=.025, major_segments=64, minor_segments=6)
    o = bpy.context.active_object; o.name = f'ring{k}'; RING.append(o); GREY.append(o)
WIND = [box(f'wind{k}', 50, .5, .5) for k in range(7)]
WSEED = [(rr(-40, 40), rr(340, 395), rr(0, 1)) for _ in WIND]

# 이음매와 리벳 (높이 60m, +X 면)
HW = rr_(60) / math.sqrt(2)
plate = box('plate', .3, 3, 3, (HW + .4, 0, 60))
weld = box('weld', .14, 2.6, .14, (HW + .6, 0, 60))
RIV = []
for i in range(3):
    for j in range(3):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.14, segments=12, ring_count=6, location=(HW + .58, (i - 1) * .9, 60 + (j - 1) * .9))
        o = bpy.context.active_object; o.name = f'rivet{i}{j}'; o.scale = (.55, 1, 1); RIV.append(o); GREY.append(o)
# 강철 더미
PILEB = []
for k in range(12): PILEB.append(box(f'pile{k}', 14, .7, .7, (PILE.x, PILE.y + (k % 4) * 1.1, .35 + (k // 4) * .75)))
DEBRIS = [(box(f'deb{k}', rr(2, 6), rr(2, 6), rr(2, 6)), V(rr(-1, 1), rr(-1, 1), rr(.2, 1)).normalized() * rr(30, 70)) for k in range(24)]
# 고철장과 탱크
yard = box('yard', 70, 44, .4, (TY.x, TY.y, .2))
def tank(name):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((0, 0, 1.0)) @ Matrix.Diagonal((7, 3.4, 1.6, 1)))
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((-.4, 0, 2.3)) @ Matrix.Diagonal((3.2, 2.6, 1.0, 1)))
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=.16, radius2=.14, depth=4.5, matrix=Matrix.Translation((3.3, 0, 2.35)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
    for s in (-1, 1): bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((0, s * 1.55, .45)) @ Matrix.Diagonal((7.4, .8, .9, 1)))
    return obj_from_bm(name, bm)
TANK = []
for k in range(6):
    o = tank(f'tank{k}'); o.rotation_euler.z = rr(-.4, .4) + (k % 2) * .3
    TANK.append((o, TY + V(-14 + (k % 3) * 14, -8 + (k // 3) * 16, 0)))
puddle = frustum('puddle', 22, 21, .5, (TY.x, TY.y, .3), seg=32)
# 비행기
def plane_mesh():
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=2, radius2=1.2, depth=30, matrix=Matrix.Rotation(math.pi / 2, 4, 'Y'))
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((1, 0, -.4)) @ Matrix.Diagonal((5, 30, .5, 1)))
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((-13, 0, 0)) @ Matrix.Diagonal((3, 10, .4, 1)))
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((-13, 0, 2.5)) @ Matrix.Diagonal((3, .4, 5, 1)))
    return obj_from_bm('plane', bm)
plane = plane_mesh()
CLOUD = []
for k in range(7):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=16, ring_count=8)
    o = bpy.context.active_object; o.name = f'cloud{k}'; CLOUD.append((o, V(rr(-90, 90), rr(-60, 60), rr(-30, 40)), V(rr(55, 95), rr(40, 70), rr(18, 30)))); GREY.append(o)

# ---------- 카메라 ----------
cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); col.objects.link(cam); sc.camera = cam
cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24; cd.clip_start = .05; cd.clip_end = 20000

def plane_pos(t):
    """비행기 위치와 진행 방향."""
    if t < p12[0] - .2:  # 11번: 카메라 코앞을 스침
        u = (t - p11[1]) / 1.4; a = V(-320, -22, 318); b = V(320, -22, 334)
        return a.lerp(b, u), (b - a).normalized()
    u = (t - p12[0]) / (TL[13]['start'] - p12[0])  # 12번: 탑을 향해 날다가 비켜 감
    a = V(-950, -740, 300); b = V(-430, -340, 305)
    p = a.lerp(b, u); d = (b - a).normalized()
    bank = ss(p12[2], TL[13]['start'], t)
    p += V(.6, -.8, 0) * 60 * bank; d = (d + V(.6, -.8, 0) * bank * .6).normalized()
    return p, d
def behind_plane(t):
    p, d = plane_pos(t); return (p - d * 70 + V(0, 0, 16), V(0, 0, 240), 30)

# 박자: (시각, 빠르게 날아가는 시간, 도착 자세, 천천히 흐른 끝 자세). 자세 = (위치, 보는 곳, 렌즈mm)
Bt = [
    (0.0, 0.0, (V(-232, 70, 6), V(-300, 150, 70), 22), (V(-236, 64, 10), V(-300, 150, 95), 22)),
    (p1[1], .8, (V(-120, -980, 640), V(0, 0, 40), 24), (V(-80, -1000, 690), V(0, 0, 40), 24)),
    (p2[0], .7, (V(0, -1150, 380), V(0, 50, 80), 28), (V(80, -1100, 360), V(0, 50, 80), 28)),
    (p2[1], .6, (V(250, -1500, 520), V(0, 150, 60), 26), (V(230, -1480, 500), V(0, 150, 60), 26)),
    (p3[0], .6, (V(0, -800, 260), V(0, 0, 110), 30), (V(0, -700, 230), V(0, 0, 110), 30)),
    (p4[0], .6, (V(-520, -520, 200), V(0, 0, 120), 24), (V(-540, -540, 210), V(0, 0, 130), 24)),
    (p4[1], .7, (V(-620, -620, 240), V(0, 0, 200), 24), (V(-640, -640, 250), V(0, 0, 210), 24)),
    (p5[0], .7, (V(45, -70, 392), V(0, 0, 372), 30), (V(55, -60, 396), V(0, 0, 372), 30)),
    (p5[2], 1.0, (V(150, -305.2, 1.9), V(150, -298.7, 1.0), 30), (V(150, -304.6, 1.8), V(150, -298.7, 1.0), 30)),
    (p6[0], .7, (V(-150, -420, 300), V(0, 0, 330), 35), (V(-170, -440, 290), V(0, 0, 320), 35)),
    (p7[0], .7, (V(120, -300, 90), V(0, 0, 80), 30), (V(125, -295, 88), V(0, 0, 80), 30)),
    (p7[1], .8, (V(HW + 7, -3, 61.5), V(HW + .5, 0, 60), 40), (V(HW + 6, -2.4, 61.2), V(HW + .5, 0, 60), 40)),
    (p8[0], .8, (V(-420, -520, 230), V(0, 0, 160), 28), (V(-380, -500, 210), V(30, -40, 150), 28)),
    (p9[0], .7, (V(370, -350, 38), V(430, -260, 3), 30), (V(378, -342, 32), V(430, -260, 3), 30)),
    (p10[0], .6, (V(410, -296, 9), V(430, -262, 2), 35), (V(412, -292, 8), V(430, -262, 2), 35)),
    (p10[1], .8, (V(330, -560, 260), V(0, 0, 240), 28), (V(300, -540, 250), V(0, 0, 240), 28)),
    (p11[0], .6, (V(90, -110, 90), V(0, 0, 170), 26), (V(55, -72, 300), V(0, 0, 340), 26)),
    (p12[0], .8, behind_plane, behind_plane),
    (p13[0], .7, (V(-380, -380, 240), V(0, 0, 190), 30), (V(-360, -400, 230), V(0, 0, 190), 30)),
    (p14[0], .6, (V(-700, -900, 420), V(0, 0, 150), 28), (V(-680, -880, 400), V(0, 0, 150), 28)),
    (p14[2], .8, (V(-520, -760, 260), V(0, 0, 170), 30), (V(-470, -700, 220), V(0, 0, 175), 30)),
]
def ev(p, t): return p(t) if callable(p) else p
def mix(a, b, u): return (a[0].lerp(b[0], u), a[1].lerp(b[1], u), lp(a[2], b[2], u))
def cam_pose(t):
    i = max(k for k in range(len(Bt)) if Bt[k][0] <= t)
    t0, fast, A, B = Bt[i]; t1 = Bt[i + 1][0] if i + 1 < len(Bt) else T_END
    drift = lambda tt: mix(ev(A, tt), ev(B, tt), cl((tt - t0 - fast) / max(.01, t1 - t0 - fast)))
    if fast > 0 and t < t0 + fast:
        pt, ptime = Bt[i - 1], t0
        pt1 = pt[0]; prev = mix(ev(pt[2], ptime), ev(pt[3], ptime), cl((ptime - pt1 - pt[1]) / max(.01, t0 - pt1 - pt[1])))
        return mix(prev, drift(t), sm(0, 1, (t - t0) / fast))
    return drift(t)

# ---------- 이름표 ----------
font = bpy.data.fonts.load(FONT)
LAB = []
def label(text, anchor, t0, t1, k=.055, sign=False):
    cu = bpy.data.curves.new('L' + text, 'FONT'); cu.body = text; cu.font = font; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.size = 1; cu.space_line = 1.1
    ob = bpy.data.objects.new('L' + text, cu); col.objects.link(ob)
    c = ob.constraints.new('TRACK_TO'); c.target = cam; c.track_axis = 'TRACK_Z'; c.up_axis = 'UP_Y'
    bpy.context.view_layer.update(); dm = ob.dimensions
    bk = box('Lb' + text, dm.x + .5, dm.y + .35, .02, (0, 0, -.03), ob, grey=False)
    ob.color = (1, .62, .02, 1) if not sign else (1, 1, 1, 1); bk.color = (.01, .01, .01, 1) if not sign else (.35, .02, .02, 1)
    LAB.append((ob, anchor, t0, t1, k * (.75 if sign else 1) * (1 if isinstance(anchor, tuple) else 1)))
def at(o, off=0): return lambda t: o.matrix_world.translation + V(0, 0, off)
fpos = lambda i: FOREST[i][0].location + V(0, 0, 70)
label('방송국 철탑', lambda t: V(-300, 150, 177 * ss(0, 1.6, t) + 6), .4, p1[1] + .3)
label('철탑 숲', lambda t: fpos(3), p1[1] + .7, p2[0] + .4)
for k, (nm, p, h) in enumerate(REAL): label(nm, (lambda p=p, h=h: (lambda t: p + V(0, 0, h + 18)))(), p2[0] + .9, p3[0] + .1)
label('새 방송국 자리?', lambda t: DASH[1].location + V(0, 0, 175), p2[1] + .5, p3[0] + .2)
label('탑 하나로', lambda t: V(0, 0, 195), p3[0] + .8, p4[0] + .1)
label('전파', lambda t: RING[0].matrix_world.translation + V(RING[0].scale.x * .7, -RING[0].scale.x * .7, 10), p4[0] + .5, p4[1])
label('380m', lambda t: V(0, 0, 400), p4[1] + 1.0, p5[0] + .2)
label('바람', lambda t: V(-10, -25, 382), p5[0] + .6, p5[1] + .4)
label('안테나', lambda t: top47.matrix_world @ V(0, 0, 50), p5[1] + .2, p5[2] + .2)
label('TV', lambda t: tvbody.matrix_world.translation + V(0, 0, .75), p5[2] + 1.0, p6[0] + .2, k=.05)
label('47m', at(top47, 30), p6[0] + .4, TL[6]['end'])
label('태풍·지진', lambda t: V(0, -40, 130), p7[0] + .5, p7[1])
label('용접', lambda t: weld.matrix_world.translation + V(0, -.3, 1.6), p7[1] + .8, p7[2] + .2, k=.05)
label('리벳', lambda t: V(HW + .6, 0, 61.7), p7[2] + .4, TL[7]['end'], k=.05)
label('위쪽 철골', lambda t: SEG[9].matrix_world.translation + V(-60, -60, 0), p8[0] + .8, p8[2] + 1.2)
label('강철 4,000t', lambda t: PILE + V(0, 0, 12), p8[1] + .1, p8[2] + .3)
label('고철장', lambda t: TY + V(0, -30, 18), p9[0] + .6, p9[1] + .4)
label('미군 탱크', lambda t: TANK[1][1] + V(0, 0, 14), p9[1] + .7, p10[0] + .1)
label('90대 → 쇳물', lambda t: TY + V(0, -14, 4.5), p10[0] + .7, p10[1] + .1, k=.05)
label('위쪽 철골로', lambda t: UPPER[2].matrix_world.translation + V(-50, -50, 10), p10[1] + .7, p10[2] + .4)
label('해체업자 증언\n확실한 기록 아님', ('scr', 0, .5), p10[2] + .2, TL[10]['end'], sign=True)
label('탑', lambda t: V(0, -30, 240), p11[0] + .4, p11[1] + .1)
label('비행기', lambda t: plane.location + V(0, 0, 9), p11[1] + .3, p11[1] + 1.4)
label('은백색 계획', lambda t: V(0, -40, 300), p12[0] + .9, p12[1] + .3)
label('구름', lambda t: CLOUD[0][0].location + V(0, 0, 40), p12[1] + .5, p12[2])
label('항공업계:\n눈에 띄는 색으로!', ('scr', 0, .5), p12[2] + .1, TL[13]['start'], sign=True)
label('주황·흰색', lambda t: V(0, -50, 250), p13[1] + 1.0, p14[0])
label('철탑 숲?', lambda t: fpos(10), p14[0] + .4, p14[1])
label('47m', lambda t: V(0, 0, 395), p14[1] + .2, p14[2])
label('도시', lambda t: V(-200, -420, 40), p14[2] + .8, T_END + 1)

# ---------- 시각 t의 장면 ----------
def tsrgb(g): return g ** 2.2
ORANGE = (1, .18, .01); WHITE = (.9, .9, .9)
def update(t):
    cp, tg, lens = cam_pose(t)
    shake = ss(p7[0], p7[0] + .3, t) * (1 - ss(p7[1] - .3, p7[1], t))
    jit = V(math.sin(t * 61), math.sin(t * 47 + 1), math.sin(t * 53 + 2)) * shake
    cam.location = cp + jit * 1.6
    cam.rotation_euler = (tg - cp).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens
    cityRoot.location = jit * .6
    # 1번: 철탑 하나 → 숲
    for o, dl in FOREST:
        rise = ss(p1[1] + dl, p1[1] + dl + .6, t); sink = ss(p2[0] + .2, p2[0] + 1.0, t)
        ghost = ss(p14[0] + dl * .5, p14[0] + dl * .5 + .5, t) * (1 - ss(p14[1] - .3, p14[1] + .2, t)) * .7
        s = max(rise * (1 - sink), ghost); o.scale = (1, 1, max(s, .001)); show(o, s > .01)
    for k, o in enumerate(TOW3):
        rise = ss(0, 1.6, t) if k == 0 else ss(p1[1] + .2 + k * .3, p1[1] + .8 + k * .3, t)
        m = sm(p3[0], p3[0] + .9, t); base = REAL[k][1]
        o.location = base.lerp(V(0, 0, 0), m); o.scale = (1 - m * .9, 1 - m * .9, max(rise, .001)); show(o, rise > .01 and m < .98)
    for k, e in enumerate(DASH):
        s = ss(p2[1] + k * .35, p2[1] + k * .35 + .3, t) * (1 - ss(p3[0], p3[0] + .4, t)); e.scale = (1, 1, max(s, .001)); show(e, s > .01)
    # 3·4번: 합쳐진 탑, 380m까지
    sxy = sm(p3[0] + .5, p3[0] + .9, t); sz = .45 + .55 * sm(p4[1] + .2, p4[1] + 1.4, t)
    root.scale = (max(sxy, .001), max(sxy, .001), max(sxy * sz, .001)); root.rotation_euler = (jit.x * .004, jit.y * .004, 0)
    for o in SEG + [deck1, deck2]: show(o, sxy > .01)
    for k, o in enumerate(RING):
        u = cl((t - p4[0] - .3 - k * .35) / 1.3); cut = u >= 1
        o.location = V(0, 0, 380 * .45 * sxy); o.scale = (max(u * 260, .01),) * 3; show(o, 0 < u < 1)
    # 5번: 바람, 안테나 흔들림 / 6번: 47m 잘림 / 14번: 다시 보임
    for o, (y, z, ph) in zip(WIND, WSEED):
        on = p5[0] + .2 < t < p5[2]; o.location = V(-220 + ((t * 260 + ph * 440) % 440), y, z); show(o, on)
    amp = ss(p5[1], p5[1] + .5, t) * (1 - ss(p6[0] + .4, p6[0] + 2.0, t)) * math.radians(4)
    tc = p6[0] + .6
    if t < tc:
        top47.location = V(0, 0, 333); top47.rotation_euler = (0, amp * math.sin(t * 8), 0); show(top47, sxy > .01)
    elif t < tc + 3.0:
        u = t - tc; top47.location = V(-u * 6, -u * 8, 333 - 22 * u * u); top47.rotation_euler = (u * .5, .3 + u * .9, 0); show(top47, top47.location.z > -10)
    else:
        g = ss(p14[1], p14[1] + .2, t) * (1 - ss(p14[2] - .2, p14[2], t))
        top47.location = V(0, 0, 333); top47.rotation_euler = (0, 0, 0); show(top47, g > .5)
    scr = p5[2] + .9 < t < p6[0] + .3; tvscreen.color = ((rnd.random(),) * 3 + (1,)) if scr else (.02, .02, .02, 1)
    # 7번: 용접 대신 리벳
    show(plate, t > p7[1]); show(weld, p7[1] + .5 < t < p7[2] + .3)
    for k, o in enumerate(RIV):
        tb = p7[2] + .3 + k * .32; s = 0 if t < tb else (1 + .6 * math.exp(-(t - tb) * 14)); o.scale = (.55 * s, s, s); show(o, s > 0)
    # 8번: 강철 더미가 줄고, 위쪽이 흔들리다 무너짐 / 10번: 탱크 철로 다시 올라감
    for k, o in enumerate(PILEB): show(o, t < p8[1] + .2 + (11 - k) * .13)
    wob = ss(p8[0] + .5, p8[2], t)
    for j, o in enumerate(UPPER):
        b = UBASE[o.name]; tf = p8[2] + .3 + (len(UPPER) - j) * .12; tb = p10[1] + .3 + j * .62
        if t < tf:
            o.location = b; o.rotation_euler = (math.sin(t * 9 + j) * .03 * wob, math.cos(t * 7 + j) * .03 * wob, 0); show(o, sxy > .01)
        elif t < tb:
            u = t - tf; o.location = b + V(-u * (8 + j * 3), -u * (10 + j * 2), -30 * u * u); o.rotation_euler = (u * (.8 + j * .2), u * .6, 0); show(o, o.location.z > -20)
        else:
            u = sm(tb, tb + 1.0, t); o.location = (TY + V(0, 0, 4)).lerp(b, u); o.rotation_euler = (0, 0, (1 - u) * 2); o.scale = (lp(.3, 1, u),) * 3; show(o, True)
    for o, v in DEBRIS:
        u = t - (p8[2] + .4); on = 0 < u < 2.5; o.location = V(0, 0, 200) + v * u + V(0, 0, -25 * u * u); show(o, on and o.location.z > 0)
    # 9·10번: 탱크 → 쇳물
    ys = ss(p9[0], p9[0] + .5, t); yard.scale = (max(ys, .001), max(ys, .001), 1); show(yard, ys > .01)
    melt = sm(p10[0] + .3, p10[0] + 1.6, t)
    for k, (o, base) in enumerate(TANK):
        td = p9[1] + .4 + k * .42; u = cl((t - td) / .45)
        o.location = base + V(0, 0, 70 * (1 - u * u)); o.scale = (1 + melt * .3, 1 + melt * .3, max(1 - melt * .95, .02)); show(o, t > td and melt < .99)
    ps = melt * (1 - sm(p10[1] + .3, p10[1] + 4.0, t)); puddle.scale = (max(ps, .001), max(ps, .001), 1); show(puddle, ps > .01)
    # 11·12번: 비행기와 구름
    pp, pd = plane_pos(t); plane.location = pp; plane.rotation_euler = pd.to_track_quat('X', 'Z').to_euler()
    show(plane, p11[1] - .1 < t < p11[1] + 1.5 or p12[0] < t < TL[13]['start'] + .3)
    cin = sm(p12[1], p12[1] + 1.0, t) * (1 - sm(p13[0], p13[0] + .7, t))
    cc = V(-260, -210, 270)
    for o, off, sz_ in CLOUD:
        o.location = cc + off + V(500 * (1 - cin), -200 * (1 - cin), 0); o.scale = sz_; show(o, cin > .01)
    # 14번: 도시가 자람
    for o, g, dl in HOUSES:
        u = sm(p14[2] + dl, p14[2] + dl + 1.0, t); o.scale = (1, 1, 1 + (g - 1) * u)
    # 회색: 가까운 것은 밝게, 먼 것은 어둡게 (보는 곳까지 거리에 대한 비율)
    fd = max((tg - cp).length, 1)
    for o in ([] if FINAL else GREY):
        if o.hide_render: continue
        mw = o.matrix_world; c = mw.translation; rad = max(o.dimensions) * .5 if o.type == 'MESH' else 0
        d = max(.05, (cp - c).length - rad)
        u = cl((math.log2(d / fd) + 1.2) / 5.2); g = tsrgb(lp(.9, .22, u)); o.color = (g, g, g, 1)
    if FINAL: return cp, tg, lens
    # 12·13번: 탑 색
    silver = ss(p12[0] + .6, p12[0] + 1.2, t)
    for i, o in enumerate(SEG + [deck1, deck2]):
        idx = i if i < 12 else (6 if o is deck1 else 10)
        painted = t > p13[1] + .3 + (11 - idx) * .11
        if painted: o.color = (*(ORANGE if idx % 2 == 0 else WHITE), 1)
        elif silver > 0 and t < TL[13]['start']:
            g = o.color[0]; s = lp(g, .85, silver); o.color = (s, s, s * 1.02, 1)
    # 이름표: 화면에서 같은 크기로
    for ob, anc, t0, t1, k in LAB:
        on = t0 <= t <= t1; show(ob, on)
        if not on: continue
        if isinstance(anc, tuple):  # 화면에 고정한 팻말
            fwd = (tg - cp).normalized(); rt = fwd.cross(V(0, 0, 1)).normalized(); up = rt.cross(fwd); th = 12 / lens
            p = cp + fwd * 50 + rt * (anc[1] * 50 * th * .5625) + up * (anc[2] * 50 * th)
        else:
            p = cp + (anc(t) - cp) * .5  # 시선 위에서 카메라 쪽으로 당겨 가려지지 않게
        d = (p - cp).length; s = d * k * (32 / lens) * min(1, (t - t0) / .15)
        ob.location = p; ob.scale = (s, s, s)

# ---------- 렌더 ----------
r = sc.render; r.engine = 'BLENDER_WORKBENCH'; r.resolution_x = 360; r.resolution_y = 640; r.resolution_percentage = 100
sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_object_outline = True; sh.object_outline_color = (0, 0, 0); sh.show_cavity = False
sc.display.render_aa = '8'
w = bpy.data.worlds.new('w'); w.color = (.008, .008, .009); sc.world = w; sh.background_type = 'WORLD'
ground.color = (tsrgb(.16),) * 3 + (1,)
sc.view_settings.view_transform = 'Standard'
r.image_settings.file_format = 'PNG'
os.makedirs(os.path.dirname(OUT), exist_ok=True)
f0 = int(round(T_FROM * FPS)); f1 = int(round(min(T_TO, T_END) * FPS))
for f in range(f0, f1 + 1, STEP):
    path = OUT + f'{f:04d}.png'
    if os.path.exists(path) and os.path.getsize(path) > 1000: continue
    update(f / FPS); bpy.context.view_layer.update(); r.filepath = path
    bpy.ops.render.render(write_still=True)
print('DONE')
