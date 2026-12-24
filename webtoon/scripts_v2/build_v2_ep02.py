# 새 그림체 2화 「데겔」
import sys
sys.path.insert(0, '/home/claude/webtoon/v2'); sys.path.insert(0, '/home/claude/webtoon')
from v2_common import *
import v2_common as V
V.C.PANELS[0] = '/home/claude/webtoon/v2/p2/'


def book(name, margin=0.065):
    """책 삽화: 판화 테두리선은 잘라 내고 종이 질감만 남긴다"""
    im = Image.open(V.C.PANELS[0] + name + '.jpg').convert('RGB')
    mx, my = int(im.width * margin), int(im.height * margin)
    im = im.crop((mx, my, im.width - mx, im.height - my))
    return fitw(im, W)


def deg(t): add(degel_block(W, t, bg=BG))


add(black(220))
add(small_text('딸깍.', 22, (232, 176, 104), 90))
c = img('e2_01'); add(c)
deg('— 안녕하세요, 소금.')
deg('— 이 보관실에서 일하는 분이\n당신 한 명뿐입니까?')
gap(60)
add(img('e2_02'))
add(small_text('이 프로그램은 지금까지 그녀의 이름을 부른 적이 없었다.', 21, (190, 184, 176), 100))
gap(80)
c = img('e2_03'); speech(c, '…누구세요?', (180, 90), tail_to=(520, 210), kind='small'); add(c)
deg('— 해독을 맡게 된 프로그램입니다.\n데겔이라고 불러 주십시오.')
gap(60)
c = img('e2_05'); speech(c, '데겔.', (640, 110), tail_to=(470, 300), kind='whisper'); add(c)
deg('— 예.')
gap(80)
c = img('e2_06'); speech(c, '무슨 뜻이에요?', (620, 70), tail_to=(330, 220), kind='small'); add(c)
deg('— 저울에 달렸다는 뜻입니다.\n이 행성의 아주 오래된 책에서 찾은 낱말입니다.')
c = small_text('이 행성.', 26, (226, 222, 214), 120); add(c)
add(small_text('소금은 그 말이 이상하다고 생각했다. 그러나 너무 피곤해서 따져 묻지 않았다.', 20, (150, 146, 140), 90))
gap(60)
add(strip_bubble('그 책에서는 무슨 일이 있었는데요?', h=200))
deg('— 화면에 띄워 드리겠습니다.')
gap(80)
# ---- 데겔이 띄운 오래된 책 (판화 삽화) ----
add(small_text('어느 왕이 큰 잔치를 벌이던 밤,', 24, (226, 214, 190), 110, 'GowunBatang-Bold.ttf'))
add(book('e2_07'))
add(small_text('사람의 손가락이 나타나 벽에 글자를 썼다.', 22, (226, 214, 190), 110))
gap(20)
add(book('e2_08'))
add(small_text('아무도 그 글자를 읽지 못했다. 한 사람이 불려 와서 읽었다.', 21, (190, 184, 176), 110))
gap(40)
add(book('e2_09'))
deg('— 그 글자 가운데 하나가 데겔이었습니다.\n왕이 저울에 달렸는데 모자랐다는 뜻이었습니다.')
deg('— 그날 밤 그 왕국은 끝났습니다.')
add(black(320))
add(small_text('…', 30, (150, 146, 140), 120))
gap(100)
c = img('e2_10'); sfxB(c, '풋', (560, 120), size=84, angle=-10); add(c)
add(small_text('소금은 웃었다. 소리 내어 웃은 것은 오랜만이었다.', 22, (226, 222, 214), 110))
add(small_text('회색열이 돈 뒤로 사람들은 잘 웃지 않았다. 그녀도 그랬다.', 20, (150, 146, 140), 90))
gap(60)
c = img('e2_11'); think(c, '아직, 웃을 수 있구나.', (W - 40, c.height - 40), anchor='rb'); add(c)
gap(120)
c = img('e2_12'); speech(c, '그럼 뭘 달 건데요?', (620, 90), tail_to=(400, 210)); add(c)
gap(40)
add(small_text('이번에는 대답이 조금 늦게 왔다.', 21, (150, 146, 140), 110))
add(img('e2_13'))
deg('— 아직 모릅니다.')
deg('— 기록을 읽어 보고 정하겠습니다.')
gap(160)
add(img('e2_14'))
add(black(500))
add(degel_record(['오늘 처음으로 보관인의 이름을 불렀다. 보관인은 웃었다.',
                  '나는 웃음의 무게를 아직 재지 못한다. 그래서 적어 둔다.']))
add(black(300))
t = img('e2_15', enh=0.85).filter(ImageFilter.GaussianBlur(1.6)); add(t)
add(small_text('다음 화  ·  3화 반창고', 20, (130, 126, 120), 160))
finish('ep02', '/home/claude/webtoon/v2/out/ep02')
