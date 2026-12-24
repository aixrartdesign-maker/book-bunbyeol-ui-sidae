# 분별의 시대 웹툰 3화 「반창고」 — 새 식자(lettering.py) 적용
import os, sys
sys.path.insert(0, '/home/claude/webtoon')
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
from lettering import *
from lettering import _lines

W = 800
BG = (9, 10, 12)
PANELS = ['']
FD = '/home/claude/fonts/'
F_NAR = ImageFont.truetype(FD + 'GowunBatang-Regular.ttf', 27)
F_NARs = ImageFont.truetype(FD + 'GowunBatang-Regular.ttf', 24)
NAR = (226, 222, 214)
blocks = []


def gap(h): blocks.append(('gap', h))
def add(im): blocks.append(('img', im))


def img(name, enh=None, sat=None, trim=0):
    im = Image.open(PANELS[0] + name + '.jpg').convert('RGB')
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


