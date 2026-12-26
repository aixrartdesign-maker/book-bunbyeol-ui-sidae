# 새 그림체 파일럿 — 1화 앞부분 재연출 (회색 + 빨강 + 호박색)
import os, sys
sys.path.insert(0, '/home/claude/webtoon')
import wt_common as C
from wt_common import *
from PIL import ImageFilter
C.PANELS[0] = '/home/claude/webtoon/pilot/panels/'  # 회차마다 바꿈
_img0 = C.img
def img(name, **k):
    im = color_script(_img0(name, **k)); im.art = im.copy()  # 글자를 얹기 전 그림(가장자리 처리에 쓴다)
    return im


def black(h, text=None, font=None, fill=None):
    """쉬는 구간 — 바탕색은 어디서나 BG 하나만 쓴다"""
    return Image.new('RGB', (W, h), BG)


def degel_record(paras):
    """매 화 마지막: 데겔의 기록 — 칸 없이 바탕 위에 호박색 글자와 빛번짐만"""
    from lettering import F_DEGEL, AMBER, _lines
    fT = ImageFont.truetype(FD + 'NanumSquareB.ttf', 24); lh = int(F_DEGEL.size * 1.7)
    ls = [_lines(p, F_DEGEL, 600)[0] for p in paras]
    H = 190 + lh * sum(map(len, ls)) + 20 * len(ls)
    g = Image.new('RGBA', (W, H), AMBER + (0,)); d = ImageDraw.Draw(g)
    d.text((100, 50), '데겔의 기록', font=fT, fill=(240, 196, 128, 255)); y = 116
    for pl in ls:
        for l in pl: d.text((100, y), l, font=F_DEGEL, fill=AMBER + (255,)); y += lh
        y += 20
    d.rectangle((100, y - 10, 114, y + 18), fill=AMBER + (230,))
    im = Image.new('RGB', (W, H), BG)
    gl = g.filter(ImageFilter.GaussianBlur(7)); gl.putalpha(gl.split()[3].point(lambda v: int(v * .45)))
    im.paste(gl, (0, 0), gl); im.paste(g, (0, 0), g)
    return im
RED = (200, 50, 58)
FD = '/home/claude/fonts/'


def raw(name, trim=0):
    im = color_script(Image.open(C.PANELS[0] + name + '.jpg').convert('RGB'))
    if trim: im = im.crop((trim, trim, im.width - trim, im.height - trim))
    return im


def fitw(im, w):
    return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)


def place(im, w, align='c', pad=0, bg=BG):
    """폭이 좁은 칸을 왼쪽·가운데·오른쪽에 배치 (칸마다 폭을 바꿔 리듬을 만든다)"""
    im = fitw(im, w)
    out = Image.new('RGB', (W, im.height), bg)
    x = {'l': pad, 'c': (W - w) // 2, 'r': W - w - pad}[align]
    out.paste(im, (x, 0)); out.art = out.copy()
    return out, x


def small_text(t, size=22, fill=(150, 146, 140), h=120, font='GowunBatang-Regular.ttf'):
    f = ImageFont.truetype(FD + font, size)
    im = Image.new('RGB', (W, h), BG); d = ImageDraw.Draw(im)
    d.text(((W - d.textlength(t, font=f)) / 2, h / 2 - size * 0.6), t, font=f, fill=fill)
    return im


def red_drop(h=260):
    im = Image.new('RGB', (W, h), BG); d = ImageDraw.Draw(im)
    cx, cy = W // 2, h // 2 + 10
    g = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    gd.ellipse((cx - 14, cy - 6, cx + 14, cy + 22), fill=RED + (255,))
    gd.polygon([(cx, cy - 34), (cx - 13, cy + 4), (cx + 13, cy + 4)], fill=RED + (255,))
    glow = g.filter(ImageFilter.GaussianBlur(14)); im.paste(glow, (0, 0), glow); im.paste(g, (0, 0), g)
    return im


def title_card(ep='1화', name='회색열', sub='안지아 장편소설 원작'):
    """제목은 책 표지와 같은 로고를 쓴다: '의'의 ㅇ 하나만 빨간 핏방울"""
    im = Image.new('RGB', (W, 620), BG); d = ImageDraw.Draw(im)
    lg = Image.open('/home/claude/webtoon/logo_dark.png').convert('RGB')
    a = np.asarray(lg); al = a.max(2)
    ink = (a.max(2) - a.min(2) > 60); al = np.where(ink, 255 * np.clip(al / 170., 0, 1), al).astype(np.uint8); ys, xs = np.where(al > 40)
    lg = Image.fromarray(np.dstack([a, al]), 'RGBA').crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    lw = 500; lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
    im.paste(lg, ((W - lw) // 2, 210), lg)
    f1 = ImageFont.truetype(FD + 'NanumSquareB.ttf', 26); t = f'{ep}   {name}'
    d.text(((W - d.textlength(t, font=f1)) / 2, 134), t, font=f1, fill=(232, 176, 104))
    fs = ImageFont.truetype(FD + 'GowunBatang-Regular.ttf', 22)
    d.text(((W - d.textlength(sub, font=fs)) / 2, 408), sub, font=fs, fill=(150, 146, 138))
    return im


def elevator_ui(im):
    """엘리베이터 층 표시를 그림 위에 직접 디자인 (선 없이)"""
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    f = ImageFont.truetype(FD + 'NanumSquareEB.ttf', 34)
    x0, y0 = 560, 60
    d.rounded_rectangle((x0, y0, x0 + 200, y0 + 190), 18, fill=(8, 9, 11, 210))
    for i, t in enumerate(['B1', 'B2', 'B3']):
        col = (232, 176, 104, 255) if t == 'B3' else (90, 92, 98, 255)
        d.text((x0 + 70, y0 + 22 + i * 52), t, font=f, fill=col)
    g = ov.filter(ImageFilter.GaussianBlur(0.5)); im.paste(g, (0, 0), g)


def popup(im):
    """해제 확인 창 — 데겔 등장 전, 화면 위 시스템 알림"""
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    fb = ImageFont.truetype(FD + 'NanumSquareB.ttf', 24); fr = ImageFont.truetype(FD + 'NanumSquareR.ttf', 20)
    x0, y0, w, h = 250, 40, 470, 190
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), 16, fill=(24, 20, 14, 235))
    d.text((x0 + 30, y0 + 28), '갱신 알림', font=fb, fill=(240, 196, 128, 255))
    d.text((x0 + 30, y0 + 70), '새 해독 프로그램을 설치하시겠습니까?', font=fr, fill=(226, 214, 190, 255))
    d.rounded_rectangle((x0 + w - 230, y0 + 122, x0 + w - 130, y0 + 166), 12, fill=(232, 176, 104, 255))
    d.text((x0 + w - 192, y0 + 132), '예', font=fb, fill=(30, 20, 10, 255))
    d.rounded_rectangle((x0 + w - 118, y0 + 122, x0 + w - 24, y0 + 166), 12, fill=(60, 52, 42, 255))
    d.text((x0 + w - 92, y0 + 132), '아니요', font=fr, fill=(200, 190, 170, 255))
    im.paste(ov, (0, 0), ov)



F_DOHYEON = FD + 'BMDOHYEON_ttf.ttf'
F_EULJIRO = FD + 'BMEULJIROTTF.ttf'
F_PIXEL = FD + 'neodgm.ttf'
import random


def grade_dark(im, bright=0.80, contrast=1.14, seed=1):
    """첫 장면: 명도를 낮추고 빗줄기·입자로 밀도를 더한다"""
    im = ImageEnhance.Brightness(im).enhance(bright)
    im = ImageEnhance.Contrast(im).enhance(contrast)
    w, h = im.size
    random.seed(seed)
    rain = Image.new('L', (w, h), 0); rd = ImageDraw.Draw(rain)
    for _ in range(900):
        x = random.randint(-100, w); y = random.randint(-100, h); L = random.randint(30, 90)
        rd.line([(x, y), (x + L * 0.18, y + L)], fill=random.randint(40, 110), width=1)
    rain = rain.filter(ImageFilter.GaussianBlur(0.6))
    im.paste((120, 126, 134), (0, 0), rain.point(lambda v: v // 4))
    grain = Image.effect_noise((w, h), 40).convert('L').point(lambda v: abs(v - 128) // 5)
    im.paste((0, 0, 0), (0, 0), grain)
    vig = Image.new('L', (w, h), 0); vd = ImageDraw.Draw(vig)
    vd.ellipse((-w * 0.25, -h * 0.12, w * 1.25, h * 1.12), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(w // 5)).point(lambda v: 255 - v)
    im.paste((4, 4, 6), (0, 0), vig.point(lambda v: int(v * 0.75)))
    return im


def sfx2(im, text, xy, size=120, fill=(240, 236, 226), shade=(10, 10, 12), angle=-8, glow=None, shake=0, echo=0, font=None):
    """효과음 디자인: 글자마다 크기·기울기·높이를 다르게, 선 없이 그림자 면과 빛번짐"""
    f0 = font or F_DOHYEON
    random.seed(sum(map(ord, text)) + size)
    pad = int(size * 0.6)
    tmp = ImageDraw.Draw(Image.new('L', (4, 4)))
    chars = []
    for i, ch in enumerate(text):
        s = int(size * (1.0 if i == 0 else random.uniform(0.72, 0.9)))
        fnt = ImageFont.truetype(f0, s)
        chars.append((ch, fnt, tmp.textlength(ch, font=fnt), random.randint(-int(size * .12), int(size * .12)), random.uniform(-8, 8)))
    W2 = int(sum(c[2] for c in chars) + pad * 2 + size); H2 = int(size * 1.9 + pad * 2)
    lay = Image.new('RGBA', (W2, H2), (0, 0, 0, 0))
    x = pad
    for ch, fnt, w, dy, rot in chars:
        g = Image.new('RGBA', (int(w + size), int(size * 1.6)), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        gd.text((size * .2 + 7, 9), ch, font=fnt, fill=shade + (230,))
        gd.text((size * .2, 0), ch, font=fnt, fill=fill + (255,))
        if shake:
            gd.text((size * .2 + shake, -shake * .5), ch, font=fnt, fill=fill + (90,))
        g = g.rotate(rot, expand=True, resample=Image.BICUBIC)
        lay.alpha_composite(g, (int(x), int(pad + dy)))
        x += w * 0.86
    lay = lay.crop(lay.getbbox())
    if glow:
        gl = Image.new('RGBA', lay.size, glow + (0,)); gl.putalpha(lay.split()[3].filter(ImageFilter.GaussianBlur(size // 6)))
        base = Image.new('RGBA', (lay.width, lay.height), (0, 0, 0, 0)); base.alpha_composite(gl); base.alpha_composite(lay); lay = base
    lay = lay.rotate(angle, expand=True, resample=Image.BICUBIC)
    for k in range(echo, 0, -1):  # 소리 잔향: 크고 흐린 복제
        e = lay.resize((int(lay.width * (1 + .18 * k)), int(lay.height * (1 + .18 * k))))
        a = e.split()[3].point(lambda v: int(v * (0.22 / k)))
        e.putalpha(a)
        im.paste(e, (int(xy[0] - (e.width - lay.width) / 2), int(xy[1] - (e.height - lay.height) / 2)), e)
    im.paste(lay, (int(xy[0]), int(xy[1])), lay)


def elevator_ui2(im):
    """낡은 황동 층 표시판: 을지로체 숫자, 켜진 B3만 호박색으로 빛난다"""
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    f = ImageFont.truetype(F_EULJIRO, 44); fa = ImageFont.truetype(F_DOHYEON, 34)
    x0, y0, w, h = 590, 70, 150, 300
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), 26, fill=(32, 28, 22, 235))
    d.rounded_rectangle((x0 + 10, y0 + 10, x0 + w - 10, y0 + h - 10), 20, fill=(16, 14, 12, 240))
    glow = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    for i, t in enumerate(['B1', 'B2', 'B3']):
        yy = y0 + 34 + i * 70
        tw = d.textlength(t, font=f)
        if t == 'B3':
            gd.text((x0 + (w - tw) / 2, yy), t, font=f, fill=(255, 170, 70, 255))
            d.text((x0 + (w - tw) / 2, yy), t, font=f, fill=(255, 214, 150, 255))
        else:
            d.text((x0 + (w - tw) / 2, yy), t, font=f, fill=(70, 64, 56, 255))
    gd.text((x0 + w / 2 - 14, y0 + h - 62), '▼', font=fa, fill=(255, 170, 70, 255))
    d.text((x0 + w / 2 - 14, y0 + h - 62), '▼', font=fa, fill=(255, 214, 150, 255))
    glow = glow.filter(ImageFilter.GaussianBlur(10))
    im.paste(ov, (0, 0), ov); im.paste(glow, (0, 0), glow)


def crt_popup(im, box):
    """옛 모니터 화면 위 호박색 픽셀 글씨 알림 — 주사선과 빛번짐"""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    scr = Image.new('RGBA', (w, h), (10, 8, 6, 232)); sd = ImageDraw.Draw(scr)
    fp = ImageFont.truetype(F_PIXEL, 26); fs = ImageFont.truetype(F_PIXEL, 21)
    txt = Image.new('RGBA', (w, h), (0, 0, 0, 0)); td = ImageDraw.Draw(txt)
    A = (255, 186, 96, 255)
    td.text((26, 22), '> 갱신 알림', font=fp, fill=A)
    td.text((26, 68), '새 해독 프로그램을 설치하시겠습니까?', font=fs, fill=(240, 176, 100, 255))
    td.rectangle((26, 118, 118, 156), fill=A); td.text((48, 124), '예', font=fp, fill=(30, 16, 4, 255))
    td.text((146, 124), '아니요', font=fp, fill=(170, 120, 64, 255))
    td.rectangle((250, 126, 264, 152), fill=A)
    gl = txt.filter(ImageFilter.GaussianBlur(5))
    scr.alpha_composite(gl); scr.alpha_composite(txt)
    for y in range(0, h, 3): sd.line([(0, y), (w, y)], fill=(0, 0, 0, 60))
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w, h), 18, fill=255)
    a = scr.split()[3]; scr.putalpha(Image.composite(a, Image.new('L', (w, h), 0), m))
    halo = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(halo).rounded_rectangle(box, 18, fill=(255, 150, 60, 22))
    halo = halo.filter(ImageFilter.GaussianBlur(24)); im.paste(halo, (0, 0), halo)
    im.paste(scr, (x0, y0), scr)


def fix_crt_screen(im, box):
    """화면 속 초록 글자(생성 오류)를 호박빛 화면으로"""
    x0, y0, x1, y1 = box
    reg = im.crop(box).filter(ImageFilter.GaussianBlur(6))
    tint = Image.new('RGB', reg.size, (220, 140, 60))
    reg = Image.blend(reg.convert('L').convert('RGB'), tint, 0.22)
    reg = ImageEnhance.Brightness(reg).enhance(1.1)
    im.paste(reg, (x0, y0))


import cv2, numpy as np
def color_script(im, keep_s=0.30):
    """색 규칙 강제: 빨강과 '밝게 빛나는' 호박색만 남기고 나머지는 회색으로"""
    a = cv2.cvtColor(np.asarray(im.convert('RGB')), cv2.COLOR_RGB2HSV)
    h, s, v = a[..., 0].astype(np.int16), a[..., 1].astype(np.float32), a[..., 2].astype(np.int16)
    red = (((h <= 7) | (h >= 172)) & (s > 80) & (v > 50))
    def ramp(x, lo, hi): t = np.clip((x.astype(np.float32) - lo) / (hi - lo), 0, 1); return t * t * (3 - 2 * t)
    amber = ((h >= 8) & (h <= 28)) * ramp(v, 140, 215) * ramp(s, 112, 165)  # 경계를 부드럽게: 얼굴과 화면에 얼룩이 지지 않는다
    keep = np.maximum(red.astype(np.float32), amber.astype(np.float32))
    keep = cv2.GaussianBlur(keep, (0, 0), 3)
    a[..., 1] = np.clip(s * (keep_s + (1 - keep_s) * keep), 0, 255).astype(np.uint8)
    return Image.fromarray(cv2.cvtColor(a, cv2.COLOR_HSV2RGB))


def sfxD(im, text, xy, size=120, col=(236, 232, 224), alpha=185, angle=-6, glow=None):
    """효과음 확정안 D: 둥근 고딕을 반투명으로 그림에 녹이고, 옅은 그림자로 존재감만 살린다"""
    f = ImageFont.truetype(FD + 'NanumSquareRoundEB.ttf', size)
    tmp = ImageDraw.Draw(Image.new('L', (4, 4)))
    w = int(tmp.textlength(text, font=f)) + size; h = int(size * 1.6)
    L = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    sh = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((size * .2 + 4, size * .15 + 6), text, font=f, fill=(0, 0, 0, 120))
    sh = sh.filter(ImageFilter.GaussianBlur(size // 18))
    d.text((size * .2, size * .15), text, font=f, fill=col + (alpha,))
    if glow:
        g = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(g).text((size * .2, size * .15), text, font=f, fill=glow + (110,))
        sh.alpha_composite(g.filter(ImageFilter.GaussianBlur(size // 8)))
    sh.alpha_composite(L)
    out = sh.rotate(angle, expand=True, resample=Image.BICUBIC)
    im.paste(out, (int(xy[0]), int(xy[1])), out)


def crt_screen_clean(im, box):
    """작게 보이는 모니터 화면: 흐림 대신 깨끗한 호박빛 화면 + 커서"""
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    S = 4
    scr = Image.new('RGB', (w * S, h * S), (20, 13, 7)); d = ImageDraw.Draw(scr)
    g = Image.new('L', (w * S, h * S), 0); ImageDraw.Draw(g).ellipse((-w * S * .2, -h * S * .2, w * S * 1.2, h * S * 1.2), fill=255)
    g = g.filter(ImageFilter.GaussianBlur(w * S // 4))
    scr.paste((112, 66, 26), (0, 0), g.point(lambda v: int(v * .8)))
    for i, ln in enumerate([.62, .48, .55]):
        yy = int(h * S * (.24 + i * .17)); d.rectangle((int(w * S * .14), yy, int(w * S * (.14 + ln * .7)), yy + S * 2), fill=(226, 158, 82))
    yy = int(h * S * .75); d.rectangle((int(w * S * .14), yy, int(w * S * .14) + S * 4, yy + S * 4), fill=(255, 200, 120))
    for y in range(0, h * S, S * 2): d.line([(0, y), (w * S, y)], fill=(0, 0, 0), width=1)
    scr = scr.resize((w, h), Image.LANCZOS)
    m = Image.new('L', (w * S, h * S), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * S, h * S), 9 * S, fill=255)
    m = m.resize((w, h), Image.LANCZOS)
    im.paste(scr, (x0, y0), m)


def sfxB(im, text, xy, size=100, col=(236, 232, 224), alpha=235, angle=-4, glow=None):
    """효과음 확정안 B: 명조 계열(고운바탕 Bold)로 작고 단정하게, 옅은 그림자와 빛"""
    f = ImageFont.truetype(FD + 'GowunBatang-Bold.ttf', size)
    tmp = ImageDraw.Draw(Image.new('L', (4, 4)))
    w = int(tmp.textlength(text, font=f)) + size; h = int(size * 1.7)
    base = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    sh = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((size * .2 + 3, size * .15 + 4), text, font=f, fill=(0, 0, 0, 140))
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(max(2, size // 20))))
    if glow:
        g = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(g).text((size * .2, size * .15), text, font=f, fill=glow + (120,))
        base.alpha_composite(g.filter(ImageFilter.GaussianBlur(size // 7)))
    L = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(L).text((size * .2, size * .15), text, font=f, fill=col + (alpha,))
    base.alpha_composite(L)
    out = base.rotate(angle, expand=True, resample=Image.BICUBIC)
    im.paste(out, (int(xy[0]), int(xy[1])), out)



def crt_progress(im, box, lines):
    """옛 모니터 속 진행 화면: 픽셀 글씨 + 진행 막대"""
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    scr = Image.new('RGBA', (w, h), (14, 9, 5, 236)); sd = ImageDraw.Draw(scr)
    fp = ImageFont.truetype(F_PIXEL, 24)
    txt = Image.new('RGBA', (w, h), (0, 0, 0, 0)); td = ImageDraw.Draw(txt)
    A = (255, 186, 96, 255)
    y = 26
    for ln in lines:
        td.text((28, y), ln, font=fp, fill=A); y += 40
    td.rectangle((28, y + 6, w - 28, y + 26), fill=(70, 44, 18, 255))
    td.rectangle((28, y + 6, 34, y + 26), fill=A)
    gl = txt.filter(ImageFilter.GaussianBlur(4)); scr.alpha_composite(gl); scr.alpha_composite(txt)
    for yy in range(0, h, 3): sd.line([(0, yy), (w, yy)], fill=(0, 0, 0, 60))
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w, h), 26, fill=255)
    a = scr.split()[3]; scr.putalpha(Image.composite(a, Image.new('L', (w, h), 0), m))
    im.paste(scr, (x0, y0), scr)


def soft_edge(im, top, bot):
    """글자와 맞닿는 그림의 위·아래를 바탕색으로 녹인다. 말풍선과 내레이션 글자는 그대로 둔다"""
    a = np.asarray(im).astype(np.float32); h = len(a); k = np.ones(h, np.float32)
    def ramp(n): t = np.linspace(0, 1, n); return t * t * (3 - 2 * t)
    if top: n = min(top, h // 4); k[:n] = ramp(n)
    if bot: n = min(bot, h // 4); k[h - n:] = np.minimum(k[h - n:], ramp(n)[::-1])
    k = np.repeat(k[:, None], a.shape[1], 1)
    art = getattr(im, 'art', None)
    if art is not None and art.size == im.size:
        m = (np.abs(a - np.asarray(art).astype(np.float32)).max(2) > 5).astype(np.uint8)
        m = cv2.GaussianBlur(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)).astype(np.float32), (0, 0), 1)
        k = k + (1 - k) * m
    k = k[..., None]
    return Image.fromarray((a * k + np.array(BG, np.float32) * (1 - k)).astype(np.uint8))


def soften():
    """그림 다음(또는 앞)이 글자·여백이면 경계를 녹이고, 그림끼리 이어지면 칸 경계를 살린다"""
    def pic(b):
        if b[0] == 'gap': return None
        a = np.asarray(b[1]); return bool((np.abs(a[[0, -1]].astype(int) - BG).max(2) > 6).mean() > .2)
    kind = [pic(b) for b in blocks]
    def near(i, step):
        i += step
        while 0 <= i < len(blocks) and kind[i] is None: i += step
        return kind[i] if 0 <= i < len(blocks) else False
    for i, b in enumerate(list(blocks)):
        if kind[i]: blocks[i] = ('img', soft_edge(b[1], 0 if near(i, -1) else 90, 0 if near(i, 1) else 130))


def finish(name, O):
    soften()
    H = sum(b[1] if b[0] == 'gap' else b[1].height for b in blocks)
    out = Image.new('RGB', (W, H), BG); y = 0
    for k, b in blocks:
        if k == 'gap': y += b
        else: out.paste(b, (0, y)); y += b.height
    os.makedirs(O, exist_ok=True)
    for f in os.listdir(O): os.remove(os.path.join(O, f))
    out.save(f'{O}/{name}_전체.jpg', quality=90)
    n = 0
    for i in range(0, H, 1280):
        n += 1; out.crop((0, i, W, min(H, i + 1280))).save(f'{O}/{name}_{n:02d}.jpg', quality=90)
    print(W, H, 'slices', n)
