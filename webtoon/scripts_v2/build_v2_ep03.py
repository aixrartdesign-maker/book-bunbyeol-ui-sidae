# 새 그림체 3화 「반창고」
import sys
sys.path.insert(0, '/home/claude/webtoon/v2'); sys.path.insert(0, '/home/claude/webtoon')
from v2_common import *
import v2_common as V
from PIL import ImageOps
V.C.PANELS[0] = '/home/claude/webtoon/v2/p3/'
P = V.C.PANELS[0]


def pastel(name, trim=0):
    """파스텔 반창고 컷은 color_script를 건너뛴다(색이 살아야 하므로)"""
    im = Image.open(P + name + '.jpg').convert('RGB')
    if trim: im = im.crop((trim, trim, im.width - trim, im.height - trim))
    return fitw(im, W)


def book(name, margin=0.065):
    im = Image.open(P + name + '.jpg').convert('RGB')
    mx, my = int(im.width * margin), int(im.height * margin)
    return fitw(im.crop((mx, my, im.width - mx, im.height - my)), W)


def sepia(name):
    im = ImageOps.grayscale(Image.open(P + name + '.jpg'))
    im = ImageOps.colorize(im, (24, 20, 16), (232, 218, 192))
    return fitw(ImageEnhance.Contrast(im).enhance(0.92), W)


def deg(t): add(degel_block(W, t, bg=BG))


add(black(160))
c = img('e3_01'); speech(c, '…이게 뭐야.', (600, 110), tail_to=(560, 360), kind='small'); add(c)
deg('— 좋은 아침입니다, 소금.\n밤새 분류를 마쳤습니다.')
gap(40)
c = img('e3_02'); sfxB(c, '사락사락사락', (90, 300), size=70, angle=-12); add(c)
add(small_text('41년이 걸린다던 일이었다.', 24, (226, 222, 214), 110))
deg('— 정확히는 7시간 12분 걸렸습니다.')
gap(60)
c = img('e3_03'); add(c)
add(small_text('보관인의 일은 원래 이것이었다.', 22, (226, 222, 214), 90))
add(small_text('다칠 수 있는 이름을, 종이와 같은 색 테이프로 덮는 것.', 20, (150, 146, 140), 90))
deg('— 이 보관실에 덮인 곳이 3만 2천 군데입니다.')
gap(60)
c = img('e3_07'); speech(c, '덮은 건 지운 게 아니에요. 다친 사람이 있어서 가려 둔 거예요.', (560, 80), tail_to=(470, 150)); add(c)
deg('— 그런데 종이와 같은 색이면,\n덮었다는 사실도 잊힙니다.')
deg('— 그래서 색을 바꿔 보았습니다.')
gap(80)
add(pastel('e3_04'))
add(small_text('반짝.', 26, (226, 222, 214), 120))
gap(40)
add(pastel('e3_05', trim=22))
deg('— 하늘색은 \'아직 아프다\'.\n노란색은 \'나아지는 중\'.\n연두색은 \'이제 열어도 된다\'.')
add(strip_bubble('보라색은?', h=190))
deg('— 본인만 열 수 있다.')
gap(60)
add(pastel('e3_06'))
add(small_text('반창고 같네.', 30, (236, 232, 224), 170, 'GowunBatang-Bold.ttf'))
gap(60)
c = pastel('e3_08'); add(c)
deg('— 지우는 것보다 오래 걸립니다.\n그래도 이쪽이 맞다고 판단했습니다.')
gap(60)
c = img('e3_09'); add(c)
add(small_text('……', 30, (150, 146, 140), 140))
gap(60)
add(book('e3_10'))
deg('— 처음에 저는 기록을 양으로 달았습니다.')
deg('— 그런데 이 작은 한 장이\n더 무거웠습니다.')
add(black(240))
add(small_text('선배 보관인이 처음 일을 가르쳐 줄 때 한 말이 있었다.', 20, (150, 146, 140), 100))
c = sepia('e3_11'); speech(c, '어떤 편지는 읽지 않고 지키는 거란다.', (230, 70), tail_to=(250, 140), kind='small'); add(c)
gap(80)
c = img('e3_12'); think(c, '…선배, 이 프로그램 좀 이상해요.', (W - 30, c.height - 30), anchor='rb'); add(c)
add(black(300))
add(small_text('퇴근길.', 22, (150, 146, 140), 120))
add(img('e3_13'))
gap(60)
add(img('e3_14'))
add(small_text('보관실 문 앞에, 청소 로봇 삽이 서 있었다. 청소도 하지 않고.', 20, (150, 146, 140), 100))
gap(40)
c = img('e3_15'); sfxB(c, '삡.', (600, 120), size=80, angle=-6); add(c)
gap(40)
c = img('e3_16'); speech(c, '삽? 청소 안 하고 뭐 해?', (620, 80), tail_to=(470, 170), kind='small'); add(c)
add(small_text('삡… 삐빕.', 24, (232, 176, 104), 120))
gap(120)
add(img('e3_17'))
gap(20)
c = img('e3_18'); sfxB(c, '스르륵', (110, 260), size=70, angle=-90); add(c)
add(small_text('복도 끝의 작은 불빛은, 문이 닫힐 때까지 꺼지지 않았다.', 21, (190, 184, 176), 110))
add(black(360))
add(degel_record(['보관인에게 색을 고르게 했다. 보관인은 하늘색을 골랐다.',
                  '청소 로봇이 밤마다 문 앞에서 불을 켜 두는 이유는 아직 기록되지 않았다.']))
add(black(280))
t = img('e3_19', enh=0.85).filter(ImageFilter.GaussianBlur(1.4)); add(t)
add(small_text('다음 화  ·  4화 답장은 필요 없습니다', 20, (130, 126, 120), 160))
finish('ep03', '/home/claude/webtoon/v2/out/ep03')
