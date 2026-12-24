# 분별의 시대 웹툰 식자 모듈 — 네이버·카카오 인기작 관습 참고
# 말풍선: 선 없이 면만, 타원형, 굽은 꼬리, 나눔스퀘어라운드 Bold
# 속삭임: 반투명 회청색 + 작은 글씨 / 외침: 뾰족한 면 + Extra Bold
# 데겔: 말풍선 없이 호박색 화면빛 글자(블록 커서) / 효과음: 그림자 겹 글자, 기울기
import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FD = '/home/claude/fonts/'
F_SPEECH = ImageFont.truetype(FD + 'NanumSquareRoundB.ttf', 29)
F_SPEECH_S = ImageFont.truetype(FD + 'NanumSquareRoundB.ttf', 24)
F_WHISPER = ImageFont.truetype(FD + 'NanumSquareRoundR.ttf', 24)
F_SHOUT = ImageFont.truetype(FD + 'NanumSquareRoundEB.ttf', 36)
F_THINK = ImageFont.truetype(FD + 'NanumSquareRoundR.ttf', 25)
F_DEGEL = ImageFont.truetype(FD + 'NanumSquareR.ttf', 28)
F_NARBOX = ImageFont.truetype(FD + 'GowunBatang-Regular.ttf', 25)
F_SFX_L = ImageFont.truetype(FD + 'NanumSquareEB.ttf', 78)
F_SFX_M = ImageFont.truetype(FD + 'NanumSquareEB.ttf', 50)
F_SFX_S = ImageFont.truetype(FD + 'NanumSquareB.ttf', 34)

INK = (22, 22, 26)
PAPER = (252, 251, 248)
AMBER = (232, 176, 104)
SS = 3  # 슈퍼샘플


def _lines(text, font, maxw):
    d = ImageDraw.Draw(Image.new('L', (4, 4)))
    out = []
    for para in text.split('\n'):
        cur = ''
        for w in para.split(' '):
            t = (cur + ' ' + w) if cur else w
            if d.textlength(t, font=font) <= maxw or not cur:
                cur = t
            else:
                out.append(cur); cur = w
        out.append(cur)
    return out, d


def _text_size(lines, font, d, lead):
    lh = int(font.size * lead)
    tw = max(d.textlength(l, font=font) for l in lines)
    return tw, lh, lh * len(lines) - int(font.size * (lead - 1))


def _draw_text(im, lines, font, cx, cy, fill, lead, glow=None):
    d = ImageDraw.Draw(im)
    lh = int(font.size * lead)
    total = lh * len(lines) - int(font.size * (lead - 1))
    y = cy - total / 2 - font.size * 0.08
    if glow:
        g = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        yy = y
        for l in lines:
            gd.text((cx - gd.textlength(l, font=font) / 2, yy), l, font=font, fill=glow); yy += lh
        g = g.filter(ImageFilter.GaussianBlur(7))
        im.alpha_composite(g) if im.mode == 'RGBA' else im.paste(g, (0, 0), g)
        d = ImageDraw.Draw(im)
    for l in lines:
        d.text((cx - d.textlength(l, font=font) / 2, y), l, font=font, fill=fill)
        y += lh


def _blob_mask(size, ellipse, tail=None, spiky=False):
    """ellipse=(x0,y0,x1,y1), tail=((bx,by),(tx,ty)) 꼬리 시작 중심과 끝점"""
    W, H = size
    m = Image.new('L', (W * SS, H * SS), 0)
    d = ImageDraw.Draw(m)
    x0, y0, x1, y1 = [v * SS for v in ellipse]
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    if spiky:
        pts = []
        n = 26
        random.seed(int(cx + cy))
        for i in range(n * 2):
            a = math.pi * 2 * i / (n * 2)
            k = 1.0 if i % 2 == 0 else 0.80 + random.random() * 0.06
            kk = 1.22 if i % 2 == 0 else 1.0
            pts.append((cx + math.cos(a) * rx * kk * (1 if i % 2 == 0 else k), cy + math.sin(a) * ry * kk * (1 if i % 2 == 0 else k)))
        d.polygon(pts, fill=255)
        d.ellipse((x0, y0, x1, y1), fill=255)
    else:
        # 슈퍼타원 (각진 타원) — 요즘 웹툰 말풍선의 부드러운 사각 타원
        pts = []
        e = 2.6
        for i in range(240):
            a = math.pi * 2 * i / 240
            c, s = math.cos(a), math.sin(a)
            pts.append((cx + rx * math.copysign(abs(c) ** (2 / e), c), cy + ry * math.copysign(abs(s) ** (2 / e), s)))
        d.polygon(pts, fill=255)
    if tail:
        (bx, by), (tx, ty) = tail
        bx, by, tx, ty = bx * SS, by * SS, tx * SS, ty * SS
        # 굽은 꼬리: 밑동 폭 → 끝으로 가늘어지는 이차 곡선
        ang = math.atan2(ty - by, tx - bx)
        nx, ny = -math.sin(ang), math.cos(ang)
        wbase = min(rx, ry) * 0.30
        mx, my = (bx + tx) / 2 + nx * wbase * 0.9, (by + ty) / 2 + ny * wbase * 0.9
        left, right = [], []
        for i in range(30):
            t = i / 29
            px = (1 - t) ** 2 * bx + 2 * (1 - t) * t * mx + t * t * tx
            py = (1 - t) ** 2 * by + 2 * (1 - t) * t * my + t * t * ty
            w = wbase * (1 - t) ** 1.3 + 1.2 * SS
            left.append((px + nx * w, py + ny * w)); right.append((px - nx * w, py - ny * w))
        d.polygon(left + right[::-1], fill=255)
    return m.resize((W, H), Image.LANCZOS)


def _place(im, layer, mask=None):
    if mask is None:
        im.paste(layer, (0, 0), layer)
    else:
        im.paste(layer, (0, 0), mask)


def speech(im, text, center, tail_to=None, maxw=340, kind='normal', font=None, clamp=True):
    """center=(cx,cy) 말풍선 중심, tail_to=(x,y) 화자 쪽 꼬리 끝"""
    font = font or {'normal': F_SPEECH, 'small': F_SPEECH_S, 'whisper': F_WHISPER, 'shout': F_SHOUT}[kind]
    lead = 1.36
    lines, d = _lines(text, font, maxw)
    if '\n' not in text and len(lines) > 1:  # 줄 길이 균형 맞추기
        tot = d.textlength(text, font=font); n = len(lines)
        for k in range(12):
            tl, _ = _lines(text, font, tot / n * (1.05 + k * 0.05))
            if len(tl) <= n: lines = tl; break
    tw, lh, th = _text_size(lines, font, d, lead)
    # 글 덩어리를 감싸는 타원 크기 (여백: 가로 넉넉, 세로 적당)
    padx, pady = (46, 30) if kind != 'shout' else (60, 44)
    rx = tw / 2 + padx; ry = th / 2 + pady
    if len(lines) == 1:
        ry = max(ry, font.size * 0.95 + 16); rx = max(rx, ry * 1.6)
    cx, cy = center
    if clamp:
        cx = min(max(cx, rx * 1.06 + 10), im.width - rx * 1.06 - 10)
        cy = min(max(cy, ry * 1.06 + 10), im.height - ry * 1.06 - 10)
    ell = (cx - rx, cy - ry, cx + rx, cy + ry)
    if tail_to:  # 꼬리 길이 제한
        dx, dy = tail_to[0] - cx, tail_to[1] - cy
        dist = math.hypot(dx, dy); a0 = math.atan2(dy, dx)
        edge = math.hypot(rx * math.cos(a0), ry * math.sin(a0))
        L = min(dist - edge, 70)
        if dist - edge > 0:
            tail_to = (cx + math.cos(a0) * (edge + L), cy + math.sin(a0) * (edge + L))
    tail = None
    if tail_to:
        a = math.atan2(tail_to[1] - cy, tail_to[0] - cx)
        bx, by = cx + math.cos(a) * rx * 0.55, cy + math.sin(a) * ry * 0.55
        tail = ((bx, by), tail_to)
    m = _blob_mask(im.size, ell, tail, spiky=(kind == 'shout'))
    if kind == 'whisper':
        col, alpha, tfill = (226, 230, 236), 0.80, (70, 74, 84)
    elif kind == 'shout':
        col, alpha, tfill = PAPER, 1.0, INK
    else:
        col, alpha, tfill = PAPER, 0.98, INK
    # 아주 옅은 그림자로 밝은 그림 위에서도 떠 보이게 (선 대신 면)
    sh = m.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.35))
    im.paste((0, 0, 0), (3, 6), sh) if False else None
    shl = Image.new('L', im.size, 0); shl.paste(sh, (2, 6))
    im.paste((0, 0, 0), (0, 0), shl)
    im.paste(col, (0, 0), m.point(lambda v: int(v * alpha)))
    _draw_text(im, lines, font, cx, cy, tfill, lead)
    return ell


def think(im, text, xy, maxw=420, anchor='lt'):
    """속마음: 말풍선 없이 반투명 어두운 면 위 흰 글씨"""
    lines, d = _lines(text, F_THINK, maxw)
    tw, lh, th = _text_size(lines, F_THINK, d, 1.5)
    bw, bh = tw + 44, th + 36
    x, y = xy
    if anchor[0] == 'r': x -= bw
    if anchor[1] == 'b': y -= bh
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.rounded_rectangle((x, y, x + bw, y + bh), 22, fill=(8, 10, 14, 175))
    ov = ov.filter(ImageFilter.GaussianBlur(1.2))
    im.paste(ov, (0, 0), ov)
    _draw_text(im, lines, F_THINK, x + bw / 2, y + bh / 2, (236, 232, 224), 1.5)


def narbox(im, text, xy, maxw=440, anchor='lt'):
    """그림 위에 얹는 내레이션 상자(선 없음, 종이빛 반투명)"""
    lines, d = _lines(text, F_NARBOX, maxw)
    tw, lh, th = _text_size(lines, F_NARBOX, d, 1.55)
    bw, bh = tw + 48, th + 34
    x, y = xy
    if anchor[0] == 'r': x -= bw
    if anchor[1] == 'b': y -= bh
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.rectangle((x, y, x + bw, y + bh), fill=(14, 15, 18, 205))
    im.paste(ov, (0, 0), ov)
    _draw_text(im, lines, F_NARBOX, x + bw / 2, y + bh / 2, (232, 228, 218), 1.55)


def degel_screen(im, text, center, maxw=520, cursor=True, panel=True):
    """데겔: 말풍선 없이 CRT 화면빛 호박색 글자 + 블록 커서"""
    lead = 1.55
    lines, d = _lines(text, F_DEGEL, maxw)
    tw, lh, th = _text_size(lines, F_DEGEL, d, lead)
    cx, cy = center
    if panel:
        ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.rounded_rectangle((cx - tw / 2 - 40, cy - th / 2 - 28, cx + tw / 2 + 40, cy + th / 2 + 28), 18, fill=(12, 9, 6, 200))
        ov = ov.filter(ImageFilter.GaussianBlur(14))
        im.paste(ov, (0, 0), ov)
    rgba = im.convert('RGBA')
    _draw_text(rgba, lines, F_DEGEL, cx, cy, AMBER + (255,), lead, glow=(255, 150, 60, 150))
    if cursor:
        dd = ImageDraw.Draw(rgba)
        last = lines[-1]
        lx = cx + dd.textlength(last, font=F_DEGEL) / 2 + 8
        ly = cy + th / 2 - F_DEGEL.size * 0.9
        dd.rectangle((lx, ly, lx + 14, ly + F_DEGEL.size * 0.95), fill=AMBER + (230,))
    im.paste(rgba.convert('RGB'))


def degel_block(W, text, bg=(9, 10, 12), h_pad=60, maxw=560):
    lines, d = _lines(text, F_DEGEL, maxw)
    tw, lh, th = _text_size(lines, F_DEGEL, d, 1.55)
    im = Image.new('RGB', (W, int(th + 120)), bg)
    degel_screen(im, text, (W / 2, im.height / 2), maxw=maxw, panel=False)
    return im


def sfx(im, text, xy, font=F_SFX_M, fill=(246, 240, 228), shade=(30, 24, 20), angle=-8, jitter=True, alpha=245):
    """효과음: 선 없이 그림자 겹 글자, 글자마다 크기·높이 흔들림"""
    pad = 40
    d0 = ImageDraw.Draw(Image.new('L', (4, 4)))
    widths = [d0.textlength(ch, font=font) for ch in text]
    W = int(sum(widths) + pad * 2 + 20); H = int(font.size * 1.8 + pad * 2)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ld, sd = ImageDraw.Draw(lay), ImageDraw.Draw(sh)
    random.seed(sum(map(ord, text)))
    x = pad
    for ch, w in zip(text, widths):
        dy = random.randint(-8, 8) if jitter else 0
        sd.text((x + 5, pad + dy + 6), ch, font=font, fill=shade + (200,))
        ld.text((x, pad + dy), ch, font=font, fill=fill + (alpha,))
        x += w * 0.94
    sh = sh.filter(ImageFilter.GaussianBlur(2))
    sh.alpha_composite(lay)
    out = sh.crop(sh.getbbox()).rotate(angle, expand=True, resample=Image.BICUBIC)
    im.paste(out, (int(xy[0]), int(xy[1])), out)
