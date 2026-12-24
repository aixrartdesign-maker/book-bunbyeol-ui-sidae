# 분별의 시대 웹툰 3화 「반창고」 — 새 식자(lettering.py) 적용
import os, sys
sys.path.insert(0, '/home/claude/webtoon')
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
from lettering import *
from lettering import _lines

W = 800
BG = (9, 10, 12)
P = '/home/claude/webtoon/ep03/panels/'
FD = '/home/claude/fonts/'
F_NAR = ImageFont.truetype(FD + 'GowunBatang-Regular.ttf', 27)
F_NARs = ImageFont.truetype(FD + 'GowunBatang-Regular.ttf', 24)
NAR = (226, 222, 214)
blocks = []


def gap(h): blocks.append(('gap', h))
def add(im): blocks.append(('img', im))


def img(name, enh=None, sat=None, trim=0):
    im = Image.open(P + name + '.jpg').convert('RGB')
    if trim: im = im.crop((trim, trim, im.width - trim, im.height - trim))
    im = im.resize((W, int(im.height * W / im.width)), Image.LANCZOS)
    if sat is not None: im = ImageEnhance.Color(im).enhance(sat)
    if enh is not None: im = ImageEnhance.Brightness(im).enhance(enh)
    return im


def text_block(text, font, fill, line=1.7, bg=BG, pad=60):
    lines, d = _lines(text, font, W - 2 * pad)
    lh = int(font.size * line)
    im = Image.new('RGB', (W, lh * len(lines) + 24), bg)
    dd = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        dd.text(((W - dd.textlength(l, font=font)) / 2, 12 + i * lh), l, font=font, fill=fill)
    return im


def nar(t, font=F_NAR): add(text_block(t, font, NAR))
def degel(t): add(degel_block(W, t, bg=BG))


def black(h, text=None, font=None, fill=None):
    im = Image.new('RGB', (W, h), (4, 4, 5))
    if text:
        d = ImageDraw.Draw(im)
        d.text(((W - d.textlength(text, font=font)) / 2, h / 2 - font.size * 0.6), text, font=font, fill=fill)
    return im


def strip_bubble(text, h=220, tail_to=None, kind='normal', cx=400):
    s = Image.new('RGB', (W, h), BG)
    speech(s, text, (cx, h / 2), tail_to=tail_to, kind=kind, maxw=460, clamp=False)
    return s


def law_card():
    """기록법 조항: 검은 가림 vs 종이색 가림 (직접 디자인)"""
    im = Image.new('RGB', (W, 560), (16, 17, 20)); d = ImageDraw.Draw(im)
    for k, (x0, col, lab) in enumerate([(70, (8, 8, 8), '지운 자리'), (430, (226, 214, 190), '종이의 빛깔')]):
        d.rounded_rectangle((x0, 90, x0 + 300, 430), 10, fill=(232, 222, 200))
        for j in range(7):
            y = 130 + j * 40
            d.rounded_rectangle((x0 + 30, y, x0 + 270, y + 12), 6, fill=(170, 160, 140))
        d.rectangle((x0 + 26, 206, x0 + 230, 238), fill=col)
        d.rectangle((x0 + 26, 286, x0 + 180, 318), fill=col)
        f = ImageFont.truetype(FD + 'NanumSquareRoundB.ttf', 24)
        d.text((x0 + 150 - d.textlength(lab, font=f) / 2, 460), lab, font=f, fill=(196, 190, 180))
    return im


def big_word(t, col, size=72):
    f = ImageFont.truetype(FD + 'NanumSquareRoundEB.ttf', size)
    im = Image.new('RGB', (W, int(size * 2.2)), BG); d = ImageDraw.Draw(im)
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    x = (W - d.textlength(t, font=f)) / 2; y = size * 0.5
    gd.text((x, y), t, font=f, fill=col + (160,)); g = g.filter(ImageFilter.GaussianBlur(14))
    im.paste(g, (0, 0), g); ImageDraw.Draw(im).text((x, y), t, font=f, fill=col)
    return im


def color_731():
    f = ImageFont.truetype(FD + 'NanumSquareRoundEB.ttf', 150)
    cols = [(150, 214, 140), (130, 190, 240), (246, 214, 110), (196, 160, 236)]
    im = Image.new('RGB', (W, 360), (4, 4, 5)); d = ImageDraw.Draw(im)
    t = '731'; ws = [d.textlength(c, font=f) for c in t]; x = (W - sum(ws)) / 2
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    for c, w, col in zip(t, ws, cols[:3]):
        gd.text((x, 90), c, font=f, fill=col + (200,)); x += w
    g2 = g.filter(ImageFilter.GaussianBlur(22)); im.paste(g2, (0, 0), g2); im.paste(g, (0, 0), g)
    return im


def degel_record(paras):
    """매 화 마지막: 데겔의 기록 칸 (CRT 화면처럼)"""
    fT = ImageFont.truetype(FD + 'NanumSquareB.ttf', 24)
    body = '\n'.join(paras)
    lines, d = _lines(body, F_DEGEL, 560)
    lh = int(F_DEGEL.size * 1.7)
    H = 200 + lh * len(lines) + len(paras) * 20
    im = Image.new('RGB', (W, H + 160), (4, 4, 5))
    scr = Image.new('RGB', (680, H), (18, 13, 8)); sd = ImageDraw.Draw(scr)
    for y in range(0, H, 4): sd.line([(0, y), (680, y)], fill=(14, 10, 6))  # 주사선
    g = Image.new('RGBA', (680, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.text((50, 50), '데겔의 기록', font=fT, fill=(240, 196, 128, 255))
    y = 120
    for p in paras:
        pl, _ = _lines(p, F_DEGEL, 560)
        for l in pl:
            gd.text((50, y), l, font=F_DEGEL, fill=AMBER + (255,)); y += lh
        y += 20
    gd.rectangle((50, y - 10, 64, y + 18), fill=AMBER + (230,))
    glow = g.filter(ImageFilter.GaussianBlur(6))
    scr.paste(glow, (0, 0), glow); scr.paste(g, (0, 0), g)
    m = Image.new('L', scr.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 680, H), 40, fill=255)
    halo = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(halo).rounded_rectangle((60, 80, 740, 80 + H), 40, fill=(200, 120, 50, 70))
    halo = halo.filter(ImageFilter.GaussianBlur(30)); im.paste(halo, (0, 0), halo)
    im.paste(scr, (60, 80), m)
    return im


# ---------------- 콘티 ----------------
gap(220)
add(text_block('다음 날 아침.', F_NAR, NAR)); gap(80)
add(img('c02'))
nar('소금은 데겔이 밤새 해 놓은 일을 보았다.')
gap(60)
c3 = img('c03'); narbox(c3, '수만 건의 문서가 날짜순으로,\n사람별로, 종류별로 나뉘어 있었다.', (30, 40)); add(c3)
nar('기록원의 오래된 프로그램이\n몇 년 걸려도 하지 못했을 일이었다.')
gap(120)
degel('— 무화과 문서 가운데\n가려진 부분이 있는 문서가 많습니다.\n모두 1만 9천 곳이 넘습니다.')
c5 = img('c05'); add(c5)
degel('— 대부분은 종이와 같은 빛깔,\n아무 색도 아닌 색입니다.')
gap(80)
degel('— 그런데')
add(color_731())
degel('— 731곳은 다른 색입니다.')
gap(60)
c6 = img('c06'); degel_screen(c6, '— 연두색, 하늘색, 노란색, 연보라색.', (400, 70)); add(c6)
gap(80)
nar('기록이 풀려나기 전에 누군가 일부를\n작은 색 사각형으로 덮어 놓은 것이다.')
nar('기록원에서는 그것을 \'보호 가림\'이라고 불렀다.', F_NARs)
nar('주로 피해를 입은 사람들의 이름과 얼굴과 주소가\n그렇게 가려졌다. 그들을 지키기 위해서였다.', F_NARs)
gap(120)
add(text_block('아르카 연방 기록법', ImageFont.truetype(FD + 'NanumSquareB.ttf', 22), (150, 146, 138)))
add(big_word('가림은 검은색으로 하지 않는다.', (236, 230, 218), 40))
add(law_card())
nar('검은색은 지운 자리처럼 보이고,\n지운 자리는 사람을 한 번 더 지운다는 이유였다.')
nar('그래서 가림 사각형은 종이와 같은 빛깔이었다.\n아무것도 주장하지 않는 색이었다.', F_NARs)
gap(100)
c9 = img('c09'); add(c9)
nar('가려지는 사람이 원하면,\n그 색을 자기가 고른 색으로 바꿀 수 있었다.')
nar('법은 그것을 이렇게 불렀다.', F_NARs)
add(big_word('회복의 색', (168, 214, 172), 76))
gap(60)
add(img('c10'))
nar('사람들은 그 사각형을 간단히')
add(big_word('반창고', (150, 196, 236), 64))
nar('라고 불렀다.')
gap(160)
c12 = img('c12'); speech(c12, '그건 원본에는 다 있어요.\n공개본에서만 가린 거예요.', (210, 100), tail_to=(430, 175), maxw=420); add(c12)
add(strip_bubble('기록원 서버에는 원본이 있으니까,\n프로그램은 그 아래를\n볼 수 있을 거예요.', h=230, cx=470, tail_to=(560, -30)))
degel('— 압니다.')
gap(80)
c13 = img('c13'); speech(c13, '떼어 봤어요?', (620, 70), tail_to=(160, 200), kind='small'); add(c13)
gap(40)
c15 = img('c15'); degel_screen(c15, '— 아니요. 떼지 않기로 했습니다.', (400, int(c15.height * 0.86))); add(c15)
gap(100)
add(img('c16'))
nar('소금은 화면을 오래 보았다.')
gap(160)
add(strip_bubble('왜요?', h=200, kind='normal'))
gap(60)
degel('— 아직 이유를 설명할 수 없습니다.\n다만 그 반창고들은 다른 글자들과\n무게가 다른 것 같습니다.')
c18 = img('c18'); add(c18)
degel('— 저는 아직 그 무게를 재는 법을 모릅니다.\n재는 법을 모르는 것은 함부로 떼지 않는 것이\n맞다고 판단했습니다.')
gap(160)
nar('소금은 대답하지 않았다.\n그녀는 기록보관인이었다.')
gap(40)
c19 = img('c19', trim=6); narbox(c19, '열 수 있다고 다 열어 보지는 않는다.', (20, 20), maxw=460)
speech(c19, '남의 편지는\n남의 것이란다.', (650, int(c19.height * 0.62)), tail_to=(560, int(c19.height * 0.40)), kind='small'); add(c19)
nar('이 일을 처음 배울 때 선배가 맨 먼저 해 준 말이었다.', F_NARs)
gap(80)
add(img('c21'))
nar('그런데 그 말을\n기계에게서 먼저 들은 것은 처음이었다.')
gap(320)
add(text_block('그날 저녁.', F_NAR, NAR)); gap(80)
add(img('c23'))
nar('퇴근하면서, 소금은 복도 끝에서 삽을 보았다.')
gap(60)
c24 = img('c24'); narbox(c24, '삽은 평소처럼 바닥을 닦고 있지 않았다.\n충전대로 가지도 않았다.', (30, 30)); add(c24)
gap(40)
add(img('c25'))
nar('삽의 몸통 위에 달린 비상용 등불.\n정전이 났을 때 길을 비추라고 만든 것이었다.')
nar('정전은 나지 않았다.')
gap(120)
c26 = img('c26'); speech(c26, '삽, 너 왜 거기 있어?', (600, 175), tail_to=(395, 265)); add(c26)
gap(40)
c27 = img('c27'); sfx(c27, '삐걱', (470, 40), font=F_SFX_L, angle=-10); add(c27)
nar('삽은 대답하지 않았다.\n원래 말을 하지 않는 로봇이었다.', F_NARs)
gap(120)
add(img('c29'))
nar('문이 닫히기 전에 돌아보았을 때도\n등불은 켜져 있었다.')
add(img('c30'))
nar('어두운 복도 끝에서, 그 작은 불빛은\n꼭 누군가를 기다리는 사람처럼 보였다.')
add(black(700))
add(degel_record([
    '오늘 나는 첫 번째 판단을 내렸다. 반창고를 떼지 않는다. 판단의 이유는 아직 적지 않는다. 이유를 모르기 때문이다.',
    '오늘 밤 관리 로봇이 등불을 켜고 보관실 앞에 섰다. 누가 시킨 일이 아니다. 나는 그것을 적어 둔다. 왜 적는지는 적지 않는다.']))
add(black(400))
add(img('c33', enh=0.9))
end = black(300); d = ImageDraw.Draw(end)
t = '다음 화  ·  4화 답장은 필요 없습니다'; d.text(((W - d.textlength(t, font=F_NARs)) / 2, 120), t, font=F_NARs, fill=(150, 146, 138)); add(end)

H = sum(b[1] if b[0] == 'gap' else b[1].height for b in blocks)
out = Image.new('RGB', (W, H), BG); y = 0
for k, b in blocks:
    if k == 'gap': y += b
    else: out.paste(b, (0, y)); y += b.height
O = '/home/claude/webtoon/ep03/out'; os.makedirs(O, exist_ok=True)
out.save(O + '/분별의시대_웹툰_3화_전체.jpg', quality=90); print(W, H)
n = 0
for i in range(0, H, 1280):
    n += 1; out.crop((0, i, W, min(H, i + 1280))).save(f'{O}/ep03_{n:02d}.jpg', quality=90)
print('slices', n)
