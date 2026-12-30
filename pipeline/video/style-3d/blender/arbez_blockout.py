# 아르베 호텔 대본 v9 61.6초 — 움직임 확정용 회색 상자 (재질·하늘·사람 디테일 없음)
#   blender -b -P arbez_blockout.py -- [--out 폴더/f] [--times 1.5,12,...] [--from 초] [--to 초] [--step N]
# 세트 하나: 앞면이 열린 3층 건물. 국경은 x=0 면 (왼쪽 프랑스, 오른쪽 스위스).
# 계단 12칸이 1층 왼쪽에서 오른쪽 위로 오르고, 국경면이 6번째와 7번째 칸 사이를 지난다.
# 색은 넷만: 회색 / 프랑스 계단 파랑 / 스위스 계단 노랑 / 국경선 빨강. (어둠은 회색을 어둡게, 숨은 방 불빛은 노랑)
# 독일 병사·나치 문양은 만들지 않는다. 어둠으로만 보여준다.
# 위 배치는 이야기를 보여주기 위한 단순화다. 실제 호텔 평면도는 확인하지 못했다.
import bpy, bmesh, math, random, sys, os, json
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d): return type(d)(argv[argv.index(k) + 1]) if k in argv else d
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = arg('--out', os.path.expanduser('~/Desktop/토리블/03_작업/arbez/f'))
TIMES = [float(x) for x in arg('--times', '').split(',') if x]
TL = {d['n']: d for d in json.load(open(os.path.join(HERE, '..', 'voice', 'arbez-timing.json')))}
FPS = 24; T_END = 61.6
T_FROM = arg('--from', 0.0); T_TO = arg('--to', T_END); STEP = arg('--step', 1)
LEAD = .2  # 화면이 말보다 0.2초 먼저 움직인다

V = lambda x, y, z: Vector((x, y, z))
cl = lambda x: max(0.0, min(1.0, x)); lp = lambda a, b, u: a + (b - a) * u
def ss(a, b, x): u = cl((x - a) / (b - a)); return u * u * (3 - 2 * u)
def sm(a, b, x): u = cl((x - a) / (b - a)); return u * u * u * (u * (u * 6 - 15) + 10)
def pop(a, x, d=.28):
    """탁 하고 올라옴: 0→1, 살짝 넘쳤다가 자리 잡음 (easeOutBack)."""
    u = cl((x - a) / d)
    if u <= 0: return 0.0
    c1 = 1.70158; return 1 + (c1 + 1) * (u - 1) ** 3 + c1 * (u - 1) ** 2
rnd = random.Random(7); rr = lambda a, b: rnd.uniform(a, b)

def phr(n, *frags):
    """줄 시간을 글자 수 비율로 나눠 구절마다 시작 시각 (화면은 LEAD만큼 먼저)."""
    L = TL[n]; c = [len(f.replace(' ', '')) for f in frags]; tot = sum(c); t = L['start']; out = []
    for k in c: out.append(t - LEAD); t += (L['end'] - L['start']) * k / tot
    return out
p1 = phr(1, '이 호텔 계단은,', '프랑스에서 시작해', '스위스에서 끝납니다.')
p2 = phr(2, '침대도 반으로 갈려서,', '머리는 스위스,', '발은 프랑스에 두고 자죠.')
p3 = phr(3, '그런데 한때는,', '이 계단 한 칸에', '사람 목숨이 걸려 있었습니다.')
p4 = phr(4, '대체 누가,', '국경 위에 건물을 지은 걸까요?')
p5 = phr(5, '시작은,', '땅 주인의 잔머리였습니다.')
p6 = phr(6, '1862년,', '두 나라가 국경을 새로 긋는데,', '하필 이 남자 땅을 지나갑니다.')
p7 = phr(7, '그런데 조약에,', '이런 조건이 있었죠.', '이미 서 있는 건물은,', '건드리지 않는다.')
p8 = phr(8, '그럼,', '지금 지으면 되겠네?')
p9 = phr(9, '국경이 확정되기 전에,', '3층 건물을 후다닥 올려 버립니다.')
p10 = phr(10, '프랑스 쪽엔 술집,', '스위스 쪽엔 가게.', '양쪽 손님을 다 받을 셈이었죠.')
p11 = phr(11, '그런데 80년쯤 뒤,', '프랑스에 걸쳐 지은 게 문제가 됩니다.', '2차 대전이 터진 거죠.')
p12 = phr(12, '프랑스를 점령한 독일군은,', '이 호텔에도 들어올 수 있었죠.')
p13 = phr(13, '위층까지 몇 칸만 더 가면 되는데,', '못 올라갑니다.', '일곱 번째 칸부터는,', '중립국 스위스였다고 하거든요.')
p14 = phr(14, '바로 그 위층에,', '쫓기던 사람들이 숨어 있었습니다.')
p15 = phr(15, '숨겨 준 건', '주인 막스 아르베 부부였습니다.')
p16 = phr(16, '훗날 이스라엘은,', "그를 '열방의 의인'으로 기립니다.")
p17 = phr(17, '지금은 손님들이,', '그 일곱 번째 칸을', '아무렇지 않게 밟고 오르죠.')
p18 = phr(18, '프랑스와 스위스 사이,', '아르베 호텔입니다.')
T18 = TL[18]['start'] - LEAD

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; col = sc.collection

# ---------- 만들기 도구 ----------
GREY = []   # 거리로 회색을 정하는 물건
def obj_from_bm(name, bm, parent=None, loc=(0, 0, 0), grey=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); col.objects.link(ob); ob.location = loc
    if parent: ob.parent = parent
    if grey: GREY.append(ob)
    return ob
def box(name, sx, sy, sz, loc=(0, 0, 0), parent=None, base=False, grey=True):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((0, 0, .5 if base else 0)) @ Matrix.Diagonal((sx, sy, sz, 1)))
    return obj_from_bm(name, bm, parent, loc, grey)
def span(name, x0, x1, y0, y1, z0, z1, parent=None, grey=True):
    """두 꼭짓점으로 상자 만들기 (부모 기준 좌표)."""
    return box(name, x1 - x0, y1 - y0, z1 - z0, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), parent, grey=grey)
def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); col.objects.link(e); e.location = loc
    if parent: e.parent = parent
    return e
def show(ob, on):
    ob.hide_render = not on
    for c in ob.children_recursive: c.hide_render = not on
def person(name, loc, parent=None, crouch=False, rot=0):
    """사람: 원기둥 몸 + 공 머리 (디테일 없음)."""
    e = empty(name, loc, parent); e.rotation_euler.z = rot
    h = .55 if crouch else 1.15
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=.22, radius2=.18, depth=h, matrix=Matrix.Translation((0, 0, h / 2)))
    obj_from_bm(name + 'b', bm, e)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=.16, matrix=Matrix.Translation((0, 0, h + .2)))
    obj_from_bm(name + 'h', bm, e)
    return e

# ---------- 땅 ----------
ground = box('ground', 3000, 3000, 1, (0, 0, -.5), grey=False)
# 국경선 (땅 위 빨간 띠, y 방향). 길이는 시간에 따라 바꾼다
BL = box('borderline', .35, 1, .06, (0, 0, .03), grey=False)

# ---------- 건물: 층마다 묶음 (접히고 올라가는 단위) ----------
W0, W1, D, FH = -12.0, 12.0, 10.0, 3.2   # 폭 x, 깊이 y(0=앞), 층 높이
RUN, RISE, NST = .3, FH / 12, 12
SX0 = -6 * RUN                             # 계단 시작 x: 6번째와 7번째 칸 사이가 정확히 x=0
SY0, SY1 = .6, 1.9                         # 계단 폭 (앞쪽)
hotel = empty('hotel')
FLOOR = [empty(f'floor{k}', (0, 0, k * FH), hotel) for k in range(3)]
LEFT, RIGHT = [], []                       # 국경 왼쪽/오른쪽 조각 (어둠·불빛 계산용)
def piece(name, x0, x1, y0, y1, z0, z1, fl):
    """국경을 넘는 판은 x=0에서 둘로 쪼갠다."""
    out = []
    for a, b, side in ((x0, min(x1, 0), LEFT), (max(x0, 0), x1, RIGHT)):
        if b - a > .01:
            o = span(f'{name}_{"L" if side is LEFT else "R"}', a, b, y0, y1, z0, z1, FLOOR[fl]); side.append(o); out.append(o)
    return out
for k in range(3):
    piece(f'slab{k}', W0, W1, 0, D, -.25, 0, k)                         # 바닥판
    piece(f'back{k}', W0, W1, D - .25, D, 0, FH, k)                     # 뒷벽
    span(f'sideL{k}', W0, W0 + .25, 0, D, 0, FH, FLOOR[k]); LEFT.append(FLOOR[k].children[-1])
    span(f'sideR{k}', W1 - .25, W1, 0, D, 0, FH, FLOOR[k]); RIGHT.append(FLOOR[k].children[-1])
# 2층 침대방 (국경이 방 한가운데를 지남), 3층 오른쪽 숨은 방
piece('wall2a', -4, -3.8, 2.6, D, 0, FH, 1); piece('wall2b', 3.8, 4, 2.6, D, 0, FH, 1)
piece('wall3', 3.0, 3.2, 0, D, 0, FH, 2)
# 숨은 방 앞벽 (창 하나): x 3.2~12, 창 x 6.2~7.8, z 1.0~2.2
HID = []
for nm, a, b, z0, z1 in (('hw1', 3.2, 5.6, 0, FH), ('hw2', 8.6, W1, 0, FH), ('hw3', 5.6, 8.6, 0, .8), ('hw4', 5.6, 8.6, 2.5, FH)):
    o = span(nm, a, b, -.05, .2, z0, z1, FLOOR[2]); RIGHT.append(o); HID.append(o)
glass = span('window', 5.6, 8.6, .02, .08, .8, 2.5, FLOOR[2], grey=False)
roomlight = span('roomlight', 3.2, W1 - .25, .2, D - .25, .01, .03, FLOOR[2], grey=False)   # 숨은 방 바닥 불빛
roomback = span('roomback', 3.2, W1 - .25, D - .32, D - .26, 0, FH, FLOOR[2], grey=False)   # 숨은 방 뒷벽 불빛
# 국경면의 앞쪽 끝 (열린 단면에서 빨간 세로줄: 계단 6·7칸 사이를 지남)
frontline = span('frontline', -.05, .05, -.02, .04, 0, 3 * FH, hotel, grey=False)
HIDERS = [person(f'hide{k}', (5.9 + k * .8, 3.2 + (k % 2) * 1.0, 0), FLOOR[2], crouch=True, rot=rr(-.5, .5)) for k in range(4)]
COUPLE = [person(f'cp{k}', (6.5 + k * 1.2, 1.0, 0), FLOOR[2]) for k in range(2)]   # 15번 줄: 창가에 선 아르베 부부
for e in COUPLE:
    for c in e.children: GREY.remove(c)
# 지붕 (3층 묶음)
roof = []
for nm, a, b in (('roofL', W0 - .6, 0), ('roofR', 0, W1 + .6)):
    bm = bmesh.new(); h = 3.4
    vs = [bm.verts.new(v) for v in ((a, -.6, FH), (b, -.6, FH), (b, D / 2, FH + h), (a, D / 2, FH + h), (a, D + .6, FH), (b, D + .6, FH))]
    bm.faces.new((vs[0], vs[1], vs[2], vs[3])); bm.faces.new((vs[3], vs[2], vs[5], vs[4])); bm.faces.new((vs[0], vs[3], vs[4])); bm.faces.new((vs[1], vs[5], vs[2]))
    o = obj_from_bm(nm, bm, FLOOR[2]); (LEFT if a < 0 else RIGHT).append(o); roof.append(o)
# 앞벽 (18번 줄에서만 닫힘: 호텔 앞모습)
FRONT = []
for k in range(3):
    for nm, a, b, z0, z1 in [(f'fA{k}', W0, -7, 0, FH), (f'fB{k}', -5.5, -1, 0, FH), (f'fC{k}', 1, 5.5, 0, FH), (f'fD{k}', 7, W1, 0, FH),
                             (f'fE{k}', -7, -5.5, 0, .9), (f'fF{k}', -7, -5.5, 2.2, FH), (f'fG{k}', 5.5, 7, 0, .9), (f'fH{k}', 5.5, 7, 2.2, FH),
                             (f'fI{k}', -1, 1, 2.4 if k == 0 else 0, FH)] + ([(f'fJ{k}', -1, 1, 0, .9)] if k else []):
        FRONT.append(span(nm, a, b, -.25, 0, z0, z1, FLOOR[k]))
# 계단 12칸 (1층)
STEPS = []
for i in range(NST):
    x0 = SX0 + RUN * i
    STEPS.append(span(f'step{i + 1}', x0, x0 + RUN, SY0, SY1, 0, RISE * (i + 1), FLOOR[0], grey=False))
landing = span('landing', SX0 + RUN * NST, SX0 + RUN * NST + 1.2, SY0, SY1 + 1, FH - .25, FH, FLOOR[0]); RIGHT.append(landing)
# 침대 (2층, 국경 위: 머리 +x 스위스, 발 -x 프랑스)
bed = empty('bed', (0, 5.2, 0), FLOOR[1])
span('bedL', -1.1, 0, -.8, .8, 0, .55, bed); span('bedR', 0, 1.1, -.8, .8, 0, .55, bed)
LEFT.append(bed.children[0]); RIGHT.append(bed.children[1])
pillow = span('pillow', .62, 1.02, -.6, .6, .55, .75, bed); RIGHT.append(pillow)
feet = span('blanketfoot', -1.05, -.35, -.75, .75, .55, .62, bed); LEFT.append(feet)
bedline = span('bedline', -.06, .06, -.82, .82, 0, .8, bed, grey=False)
# 국경면 표시 (건물 안 빨간 줄: 바닥판·뒷벽·지붕 위)
BFR = []
for k in range(3):
    BFR.append(span(f'bf{k}', -.06, .06, 0, D, .0, .04, FLOOR[k], grey=False))
    BFR.append(span(f'bb{k}', -.06, .06, D - .3, D - .24, 0, FH, FLOOR[k], grey=False))
# 1층 가게 간판 (10번 줄): 왼쪽 술잔, 오른쪽 가게(장바구니)
signL = empty('signL', (-5.2, -1.2, 3.9)); span('sLb', -1.4, 1.4, -.1, .1, -.8, .8, signL)
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=.05, radius2=.45, depth=.55, matrix=Matrix.Translation((0, -.25, .12))); obj_from_bm('glassTop', bm, signL)
span('glassStem', -.04, .04, -.3, -.2, -.45, -.15, signL); span('glassFoot', -.25, .25, -.3, -.2, -.5, -.45, signL)
signR = empty('signR', (5.2, -1.2, 3.9)); span('sRb', -1.4, 1.4, -.1, .1, -.8, .8, signR)
span('bagB', -.4, .4, -.3, -.15, -.45, .15, signR)
bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=False, segments=16, radius=.28); bmesh.ops.rotate(bm, verts=bm.verts, matrix=Matrix.Rotation(math.pi / 2, 3, 'X'))
bm.free()
span('bagH1', -.3, -.22, -.3, -.15, .15, .45, signR); span('bagH2', .22, .3, -.3, -.15, .15, .45, signR); span('bagH3', -.3, .3, -.3, -.15, .4, .47, signR)
GUESTS = [person(f'g{k}', (0, 0, 0)) for k in range(6)]
CLIMB = [person(f'c{k}', (0, 0, 0), FLOOR[0]) for k in range(3)]   # 17번 줄: 지금 손님들이 계단을 오른다
# 땅 주인의 땅 (빈 터), 말뚝, 옆의 작은 집 (국경이 지나가도 그대로)
lot = span('lot', W0 - 1, W1 + 1, -1, D + 1, 0, .04)
stake = span('stake', -.18, .18, -.18, .18, 0, 2.2, grey=True); stake.location = (0, -2.5, 0)
SH_Y = 46
small = empty('smallhouse', (0, SH_Y, 0)); span('shL', -3, 0, -2.5, 2.5, 0, 3, small); span('shR', 0, 3, -2.5, 2.5, 0, 3, small)
bm = bmesh.new(); vs = [bm.verts.new(v) for v in ((-3.4, -2.9, 3), (3.4, -2.9, 3), (3.4, 0, 4.8), (-3.4, 0, 4.8), (-3.4, 2.9, 3), (3.4, 2.9, 3))]
bm.faces.new((vs[0], vs[1], vs[2], vs[3])); bm.faces.new((vs[3], vs[2], vs[5], vs[4])); bm.faces.new((vs[0], vs[3], vs[4])); bm.faces.new((vs[1], vs[5], vs[2])); obj_from_bm('shRoof', bm, small)
# 주변 마을 (먼 배경, 단순 상자)
for k in range(70):
    a = rr(0, 6.283); d = rr(70, 420); x, y = math.cos(a) * d, math.sin(a) * d + 60
    if abs(x) < 14: continue
    o = box(f'v{k}', rr(5, 10), rr(5, 9), rr(3, 7), (x, y, 0), base=True); o.rotation_euler.z = rr(-.3, .3)
# 어둠 (땅 위 검은 판: 프랑스 쪽에서 건물로 다가옴)
dark = box('dark', 1, 3000, .05, (0, 0, .07), grey=False)
darkin = span('darkin', W0 + .25, 0, .02, D - .25, .02, .06, FLOOR[0], grey=False)   # 1층 왼쪽 안
# 국경선 위를 지나가는 빛 (9번 줄 끝, 7번 줄)
pulse = box('pulse', .6, 6, .1, (0, 0, .09), grey=False)
# 숫자 '1862' 대신 화면 글자 없음 (자막이 맡음)

# ---------- 카메라 ----------
cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); col.objects.link(cam); sc.camera = cam
cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24; cd.clip_start = .05; cd.clip_end = 5000
P = lambda cp, tg, lens: (V(*cp), V(*tg), lens)
STAIR = P((-.3, -5.4, 1.6), (0, 1.2, 1.5), 18)          # 1번·17번: 계단을 크게, 아래 파랑 위 노랑
Bt = [
    (0, 0, STAIR, P((.4, -4.9, 2.3), (.3, 1.2, 1.9), 18)),
    (p2[0], .7, P((0, .4, 5.7), (0, 5.2, 3.5), 22), P((0, 1.3, 5.4), (0, 5.2, 3.5), 24)),
    (p3[0], .7, P((-.4, -5.2, 1.8), (.1, 1.2, 1.6), 20), P((-.2, -4.6, 1.9), (.1, 1.2, 1.7), 22)),
    (p4[0], 1.0, P((16, -44, 22), (0, 8, 4), 26), P((20, -58, 30), (0, 16, 4), 26)),
    (p5[0], .6, P((12, -38, 16), (0, 6, 3), 26), P((11, -35, 14), (0, 6, 2), 26)),
    (p6[0], .9, P((-46, -40, 70), (0, 90, 0), 24), P((-38, -34, 52), (0, 45, 0), 24)),
    (p7[0], .8, P((-15, SH_Y - 16, 7), (0, SH_Y, 2.5), 26), P((-12, SH_Y - 13, 6), (0, SH_Y, 2.5), 28)),
    (p8[0], .6, P((-7, -12, 4.5), (0, 3, 1.2), 30), P((-6, -10.5, 3.8), (0, 3, 1.2), 32)),
    (p9[0], .7, P((13, -34, 13), (0, 5, 5), 26), P((11, -31, 11), (0, 5, 5.5), 26)),
    (p10[0], .7, P((0, -27, 4.5), (0, 4, 3.6), 22), P((0, -23, 4.2), (0, 4, 3.6), 22)),
    (p11[0], .8, P((-26, -58, 26), (-12, 6, 0), 24), P((-18, -50, 20), (-6, 6, 1), 24)),
    (p12[0], .7, P((-8, -7, 2.2), (-4, 5, 1), 22), P((-5, -4.5, 1.8), (-1, 3, 1), 22)),
    (p13[0], .7, P((-.4, -5.2, 1.8), (.1, 1.2, 1.6), 20), P((-.2, -4.6, 1.9), (.1, 1.2, 1.7), 22)),
    (p14[0], .8, P((7.1, -9, 8.6), (7.1, 4, 7.9), 32), P((7.1, -7, 8.3), (7.1, 4, 7.9), 32)),
    (p15[0], .6, P((7.1, -5.8, 8.0), (7.1, 4, 7.7), 32), P((7.1, -5.0, 7.9), (7.1, 4, 7.7), 32)),
    (p16[0], 1.0, P((0, -34, 9), (0, 5, 4.8), 26), P((0, -29, 7), (0, 5, 4.2), 26)),
    (p17[0], .9, STAIR, P((.4, -4.9, 2.3), (.3, 1.2, 1.9), 18)),
    (T18, .9, P((0, -36, 4.5), (0, 5, 5.5), 30), P((0, -31, 4.6), (0, 5, 5.6), 30)),
]
def ev(p, t): return p(t) if callable(p) else p
def mix(a, b, u): return (a[0].lerp(b[0], u), a[1].lerp(b[1], u), lp(a[2], b[2], u))
def cam_pose(t):
    i = max(k for k in range(len(Bt)) if Bt[k][0] <= t)
    t0, fast, A, B = Bt[i]; t1 = Bt[i + 1][0] if i + 1 < len(Bt) else T_END
    drift = lambda tt: mix(ev(A, tt), ev(B, tt), cl((tt - t0 - fast) / max(.01, t1 - t0 - fast)))
    if fast > 0 and t < t0 + fast:
        pt = Bt[i - 1]; prev = mix(ev(pt[2], t0), ev(pt[3], t0), cl((t0 - pt[0] - pt[1]) / max(.01, t0 - pt[0] - pt[1])))
        return mix(prev, drift(t), sm(0, 1, (t - t0) / fast))
    return drift(t)

# ---------- 시각 t의 장면 ----------
def tsrgb(g): return g ** 2.2
BLUE, YELLOW, RED = (.12, .35, .95), (1, .8, .1), (.95, .08, .06)
def setc(o, c, a=1): o.color = (tsrgb(c[0]), tsrgb(c[1]), tsrgb(c[2]), a) if max(c) <= 1 else (*c, a)
def lin(c): return tuple(tsrgb(x) for x in c)
def update(t):
    cp, tg, lens = cam_pose(t)
    cam.location = cp; cam.rotation_euler = (tg - cp).to_track_quat('-Z', 'Y').to_euler(); cd.lens = lens
    # 건물: 5번 줄에 3층부터 거꾸로 접혀 사라지고, 9번 줄에 1·2·3층이 탁탁탁 올라감
    s9 = [phase for phase in (p9[1], p9[1] + .45, p9[1] + .9)]
    for k, F in enumerate(FLOOR):
        fold = 1 - sm(p5[0] + (2 - k) * .35, p5[0] + (2 - k) * .35 + .45, t)
        s = fold if t < p8[0] else max(.001, pop(s9[k], t, .3) if t >= s9[k] else 0)
        F.scale = (1, 1, max(s, .001)); show(F, s > .01)
    # 국경선 (땅): 1~4줄 길게, 5줄에 사라짐, 6줄에 멀리서 그어져 와 빈 땅 앞(y=D+1)에서 멈춤, 9줄 끝에 건물을 지나감
    if t < p5[1]:
        y0, y1 = -900 + 0 * t, 900; grow = 1 - ss(p5[0] + .3, p5[1], t)
        y0, y1 = lp(D / 2, -900, grow), lp(D / 2, 900, grow)
        if t < p4[1]: y0, y1 = lp(-.5, -900, ss(p4[1] - .2, p4[1] + .8, t)), lp(D + .5, 900, ss(p4[1] - .2, p4[1] + .8, t))
    elif t < p9[1] + 1.5:
        y1 = 900; y0 = lp(900, D + 1.2, sm(p6[1], p6[2] + .6, t)) if t >= p6[1] else 900
    else:
        y1 = 900; y0 = lp(D + 1.2, -900, ss(p9[1] + 1.4, p9[1] + 2.4, t))
    BL.scale = (1, max(.01, y1 - y0), 1); BL.location = (0, (y0 + y1) / 2, .03); show(BL, y1 - y0 > .2)
    setc(BL, RED)
    show(lot, p5[1] - .3 < t < p9[1] + .2)
    # 말뚝 (8번 줄)
    sd = sm(p8[1], p8[1] + .25, t); stake.location = (0, -2.5, lp(14, 0, sd)); show(stake, p8[1] < t < p9[1] + .3)
    # 국경선 위를 지나가는 빛: 7번 줄(작은 집 밑을 지나감), 9번 줄 끝(건물을 지나감)
    pu = None
    if p7[2] - .3 < t < p7[3] + 1.2: pu = lp(SH_Y + 40, SH_Y - 40, cl((t - p7[2] + .3) / 2.4))
    if p9[1] + 1.4 < t < p9[1] + 2.8: pu = lp(D + 30, -30, cl((t - p9[1] - 1.4) / 1.4))
    show(pulse, pu is not None)
    if pu is not None: pulse.location = (0, pu, .09); setc(pulse, (1, .55, .5))
    # 간판·손님 (10번 줄)
    for sg, tt in ((signL, p10[0]), (signR, p10[1])):
        u = pop(tt, t, .3); sg.scale = (max(.001, u),) * 3; show(sg, u > .01 and t < p11[0] + .4)
    for k, g in enumerate(GUESTS):
        side = -1 if k < 3 else 1; t0 = p10[2] + (k % 3) * .35; u = sm(t0, t0 + 1.6, t)
        g.location = V(side * lp(16, 3.5 + (k % 3) * .9, u), lp(-6 - (k % 3) * 1.5, -.8, u), 0); show(g, p10[2] - .1 < t < p11[0] + .4)
    # 어둠: 11번 줄 프랑스 땅부터 건물로, 12번 줄 1층 왼쪽 안까지, 13번 줄 계단 1~6칸, 16번 줄에 걷힘
    xf = lp(-700, -12.5, sm(p11[0], p11[2] + 1.0, t)) if t < p12[1] else lp(-12.5, 0, sm(p12[1], p12[1] + 1.3, t))
    lift = ss(p16[0], p16[0] + 1.0, t)
    dk = (t > p11[0]) * (1 - lift)
    dark.scale = (max(.01, xf + 700), 1, 1); dark.location = ((xf - 700) / 2, 0, .07); show(dark, dk > .02 and xf > -699)
    setc(dark, (.02, .02, .025))
    inw = sm(p12[1], p12[1] + 1.3, t) * (1 - lift)
    darkin.scale = (max(.001, inw), 1, 1); darkin.location = (lp(W0 + .25, (W0 + .25) / 2, inw) if inw > 0 else W0, D / 2, .02); show(darkin, inw > .02)
    setc(darkin, (.02, .02, .025))
    # 17번 줄: 손님 셋이 왼쪽에서 걸어와 계단을 오른다. 첫 손님이 '일곱 번째 칸을'에 7번 칸을 밟는다
    on_step = set(); X7 = SX0 + RUN * 6.5; X0, X1 = -3.4, SX0 + RUN * NST + .8
    ts0 = p17[0] - .1; dur = (p17[1] + .15 - ts0) / ((X7 - X0) / (X1 - X0))
    for k, g in enumerate(CLIMB):
        u = (t - ts0 - k * 1.0) / dur; vis = 0 <= u <= 1 and p17[0] - .3 < t < T18 + .2; show(g, vis)
        if not vis: continue
        x = lp(X0, X1, u); i = math.floor((x - SX0) / RUN)
        z = 0 if x < SX0 else (RISE * (i + 1) if i < NST else FH)
        if 0 <= i < NST: on_step.add(i)
        g.location = (x, 1.25 - k * .15, z)
    # 계단 색: 아래 6칸 파랑, 위 6칸 노랑. 1번 줄 구절마다 한쪽씩 밝게, 3번 줄 7번 칸만 밝게, 13번 줄 어둠이 1~6칸을 오르고 7번 칸 켜짐
    for i, o in enumerate(STEPS):
        base = BLUE if i < 6 else YELLOW; k = 1.0
        if p1[1] < t < p1[2] + .6 and i < 6: k = 1 + .35 * ss(p1[1], p1[1] + .3, t)
        if p1[2] < t < p2[0] and i >= 6: k = 1 + .35 * ss(p1[2], p1[2] + .3, t)
        c = tuple(min(1, x * k) for x in base)
        if p3[1] < t < p4[0] + .3:
            c = tuple(x * (.35 if i != 6 else 1) for x in base) if i != 6 else (1, .95, .55)
        if t > p13[0] - .3 and i < 6:
            dd = ss(p13[0] + i * .32, p13[0] + i * .32 + .25, t) * (1 - lift)
            c = tuple(lp(x, .03, dd) for x in c)
        if i == 6 and p13[2] < t < p16[0] + .5:
            c = (1, .95, .55)
        if i in on_step: c = (1, .95, .55) if i == 6 else tuple(min(1, x * 1.3) for x in base)
        setc(o, c)
    # 침대 가운데 빨간 선 (2번 줄), 베개(머리)·발 쪽 강조
    bl = ss(p2[0] + .4, p2[0] + .8, t); bedline.scale = (1, max(.001, bl), 1); show(bedline, bl > .01); setc(bedline, RED)
    for o in BFR: setc(o, RED)
    # 숨은 방: 14번 줄 창에 불, 웅크린 사람들. 15번 줄 창가에 부부, 16번 줄 불빛이 건물 전체로. 17번 줄(지금)부터는 없음
    on = ss(p14[0], p14[0] + .4, t) * (1 - ss(p17[0] - .4, p17[0] - .1, t))
    setc(glass, tuple(lp(a, b, on) for a, b in zip((.18, .19, .21), (1, .82, .35))))
    setc(roomlight, tuple(lp(a, b, on) for a, b in zip((.3, .3, .32), (1, .78, .3)))); show(roomlight, on > .01)
    setc(roomback, tuple(lp(a, b, on) for a, b in zip((.3, .3, .32), (1, .85, .45)))); show(roomback, on > .01)
    setc(frontline, RED); show(frontline, FLOOR[2].scale.z > .9 and not (p5[0] < t < p9[1] + 1.2))
    for hp in HIDERS: show(hp, p14[0] - .3 < t < p17[0] - .3)
    for k, e in enumerate(COUPLE):
        u = pop(p15[0] + .15 + k * .25, t, .35); e.scale = (1, 1, max(.001, u)); show(e, u > .01 and t < p17[0] - .3)
        for c in e.children: setc(c, (1, .9, .62))
    show(glass, on < .01)   # 불이 켜지면 창 너머 방 안이 보이게
    # 앞벽: 18번 줄에서 아래부터 닫힘 (호텔 앞모습)
    for k, o in enumerate(FRONT): show(o, t > T18 + .1 + (k // 9) * .12)
    for o in HID: show(o, True)
    # 회색: 가까운 것은 밝게, 먼 것은 어둡게. 어둠이 덮은 프랑스 쪽 1층은 더 어둡게, 16번 줄 불빛이 번지면 전체가 밝아짐
    fd = max((tg - cp).length, 1); glow = ss(p16[0], p16[0] + 1.2, t) * (1 - ss(p17[0], p17[0] + .8, t))
    for o in GREY:
        if o.hide_render: continue
        c = o.matrix_world.translation; rad = max(o.dimensions) * .5
        d = max(.05, (cp - c).length - rad); u = cl((math.log2(d / fd) + 1.2) / 5.2); g = lp(.9, .22, u)
        if dk > 0 and c.x < xf and c.z < FH - .3 and c.y > -2: g *= lp(1, .25, dk)
        g = min(1, g + glow * .2)
        o.color = (tsrgb(g), tsrgb(g * lp(1, .9, glow)), tsrgb(g * lp(1, .62, glow)), 1)   # 불빛이 번지면 따뜻한 색

# ---------- 렌더 ----------
r = sc.render; r.engine = 'BLENDER_WORKBENCH'; r.resolution_x = 360; r.resolution_y = 640; r.resolution_percentage = 100
sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_object_outline = True; sh.object_outline_color = (0, 0, 0); sh.show_cavity = False
sc.display.render_aa = '8'
w = bpy.data.worlds.new('w'); w.color = (.008, .008, .009); sc.world = w; sh.background_type = 'WORLD'
ground.color = (tsrgb(.16),) * 3 + (1,); lot.color = (tsrgb(.3),) * 3 + (1,)
sc.view_settings.view_transform = 'Standard'
r.image_settings.file_format = 'PNG'
os.makedirs(os.path.dirname(OUT), exist_ok=True)
frames = [(round(t * FPS), OUT + f'{i + 1:02d}.png') for i, t in enumerate(TIMES)] if TIMES else \
         [(f, OUT + f'{f:04d}.png') for f in range(int(round(T_FROM * FPS)), int(round(min(T_TO, T_END) * FPS)) + 1, STEP)]
for f, path in frames:
    if os.path.exists(path) and os.path.getsize(path) > 1000: continue
    update(f / FPS); bpy.context.view_layer.update(); r.filepath = path
    bpy.ops.render.render(write_still=True); print('FRAME', f, flush=True)
print('DONE')
