# 검은여우의 편지 카드 — 그림 생성 대신 직접 조판 (글자 깨짐 방지)
import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FD = '/home/claude/fonts/'
PR = FD + 'pret/public/static/alternative/'
F_HEAD = ImageFont.truetype(PR + 'Pretendard-Regular.ttf', 19)
F_HEADB = ImageFont.truetype(PR + 'Pretendard-SemiBold.ttf', 19)
F_BODY = ImageFont.truetype(FD + 'NanumMyeongjo-Regular.ttf', 25)
F_SIGN = ImageFont.truetype(FD + 'GowunBatang-Bold.ttf', 25)

HEAD = [('보낸 사람', '검은여우'), ('받는 사람', '친구들 (이백여 명)'), ('제목', '올해도 무화과가 익었습니다')]
BODY = ['친애하는 친구들에게.', '',
        '정원의 무화과가 올해도 익었습니다.', '작년보다 작지만 더 달다고', '정원사가 말하더군요.',
        '한 상자씩 보내 드립니다.', '',
        '#답장은 필요 없습니다.',
        '다음에 정원에 오실 때,', '그때 얼굴을 보여 주시면 됩니다.', '',
        '@언제나 당신의 편인.']
INK = (44, 36, 30)
AMBER = (240, 170, 80)


def paper(w, h, seed=3):
    random.seed(seed)
    im = Image.new('RGB', (w, h), (236, 226, 204))
    n = Image.effect_noise((w, h), 18).convert('RGB')
    im = Image.blend(im, n, 0.06)
    d = ImageDraw.Draw(im)
    for _ in range(40):  # 얼룩
        x, y, r = random.randint(0, w), random.randint(0, h), random.randint(30, 120)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(226, 214, 188))
    im = im.filter(ImageFilter.GaussianBlur(6))
    im = Image.blend(im, n, 0.05)
    return im


def sheet(pw=600):
    """접힌 자국과 여우 봉인이 있는 편지지: 종이만 오려 회색 세계에 맞게 색을 낮춘다"""
    import cv2, numpy as np
    a = cv2.imread('/home/claude/webtoon/ep04/paper.jpg')
    m = (cv2.GaussianBlur(a, (0, 0), 2).max(2) > 105).astype(np.uint8)
    n, lb, st, _ = cv2.connectedComponentsWithStats(m); k = 1 + st[1:, 4].argmax()
    m = cv2.morphologyEx((lb == k).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((41, 41), np.uint8))
    x, y, w, h = st[k, :4]
    hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV).astype(np.float32)
    red = ((hsv[..., 0] < 8) | (hsv[..., 0] > 170)) & (hsv[..., 1] > 120)
    red = cv2.GaussianBlur(red.astype(np.float32), (0, 0), 3)
    hsv[..., 1] *= .62 + .38 * red; hsv[..., 2] *= .93
    a = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2RGB)
    im = Image.fromarray(np.dstack([a, cv2.GaussianBlur(m * 255, (0, 0), 1.2)]), 'RGBA').crop((x - 4, y - 4, x + w + 4, y + h + 4))
    return im.resize((pw, int(im.height * pw / im.width)), Image.LANCZOS)


def letter_card(W=800, highlight=False, bg=(9, 10, 12)):
    p = sheet(); pw, ph = p.size
    ink = Image.new('RGBA', p.size, INK + (0,)); d = ImageDraw.Draw(ink); L = 74
    y = 66
    for k, v in HEAD:
        d.text((L, y), k, font=F_HEAD, fill=(120, 104, 84, 255))
        d.text((L + 104, y), v, font=F_HEADB, fill=INK + (245,)); y += 33
    y += 40; hl_box = None
    for line in BODY:
        if line == '': y += 20; continue
        if line.startswith('@'):
            t = line[1:]; d.text((pw - L - d.textlength(t, font=F_SIGN), y + 8), t, font=F_SIGN, fill=INK + (245,)); continue
        t = line.lstrip('#')
        if line.startswith('#') and highlight: hl_box = (L, y, t)
        d.text((L, y), t, font=F_BODY, fill=INK + (240,)); y += 43
    p.paste(ink, (0, 0), Image.composite(ink.split()[3], Image.new('L', p.size, 0), p.split()[3]))
    if highlight:
        al = p.split()[3]; dim = Image.new('RGBA', p.size, (10, 8, 6, 168)); p.alpha_composite(dim); p.putalpha(al)
        x, yy, t = hl_box
        g = Image.new('RGBA', p.size, AMBER + (0,)); gd = ImageDraw.Draw(g); tw = gd.textlength(t, font=F_BODY)
        gd.rounded_rectangle((x - 14, yy - 6, x + tw + 14, yy + 38), 16, fill=AMBER + (105,))
        p.alpha_composite(g.filter(ImageFilter.GaussianBlur(16)))
        tl = Image.new('RGBA', p.size, (255, 226, 170, 0)); ImageDraw.Draw(tl).text((x, yy), t, font=F_BODY, fill=(255, 226, 170, 255))
        p.alpha_composite(tl.filter(ImageFilter.GaussianBlur(5))); p.alpha_composite(tl); p.putalpha(al)
    p = p.rotate(-1.6, expand=True, resample=Image.BICUBIC)
    out = Image.new('RGB', (W, p.height + 140), bg)
    sh = Image.new('RGBA', out.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 255), ((W - p.width) // 2 + 12, 82), p.split()[3].point(lambda v: int(v * 0.6)))
    sh = sh.filter(ImageFilter.GaussianBlur(18)); out.paste(sh, (0, 0), sh)
    out.paste(p, ((W - p.width) // 2, 70), p)
    return out


if __name__ == '__main__':
    letter_card().save('/tmp/letter.jpg', quality=88)
    letter_card(highlight=True).save('/tmp/letter_hl.jpg', quality=88)
