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


def letter_card(W=800, highlight=False, bg=(9, 10, 12)):
    pw, ph = 600, 790
    p = paper(pw, ph)
    d = ImageDraw.Draw(p)
    y = 60
    for k, v in HEAD:
        d.text((60, y), k, font=F_HEAD, fill=(130, 118, 100))
        d.text((170, y), v, font=F_HEADB, fill=INK); y += 34
    y += 50
    hl_box = None
    for line in BODY:
        if line == '':
            y += 22; continue
        if line.startswith('#'):
            t = line[1:]
            if highlight: hl_box = (60, y, t)
            d.text((60, y), t, font=F_BODY, fill=INK); y += 44; continue
        if line.startswith('@'):
            t = line[1:]; d.text((pw - 60 - d.textlength(t, font=F_SIGN), y + 20), t, font=F_SIGN, fill=INK); y += 60; continue
        d.text((60, y), line, font=F_BODY, fill=INK); y += 44
    # 여우 밀랍 도장 자리 (검은 원 + 금빛 반점)
    cx, cy = pw - 95, 85
    d.ellipse((cx - 34, cy - 34, cx + 34, cy + 34), fill=(22, 18, 18))
    d.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), fill=(34, 28, 28))
    p = p.convert('RGBA')
    if highlight:
        dim = Image.new('RGBA', p.size, (10, 8, 6, 150)); p.alpha_composite(dim)
        x, yy, t = hl_box
        g = Image.new('RGBA', p.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        tw = gd.textlength(t, font=F_BODY)
        gd.rounded_rectangle((x - 14, yy - 8, x + tw + 14, yy + 38), 10, fill=AMBER + (130,))
        g = g.filter(ImageFilter.GaussianBlur(12)); p.alpha_composite(g)
        tl = Image.new('RGBA', p.size, (0, 0, 0, 0)); td = ImageDraw.Draw(tl)
        td.text((x, yy), t, font=F_BODY, fill=(255, 226, 170, 255))
        tg = tl.filter(ImageFilter.GaussianBlur(5)); p.alpha_composite(tg); p.alpha_composite(tl)
    p = p.rotate(-1.6, expand=True, resample=Image.BICUBIC)
    H = p.height + 140
    out = Image.new('RGB', (W, H), bg)
    sh = Image.new('RGBA', out.size, (0, 0, 0, 0))
    a = p.split()[3].point(lambda v: int(v * 0.6))
    sh.paste((0, 0, 0, 255), ((W - p.width) // 2 + 12, 82), a)
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    out.paste(sh, (0, 0), sh)
    out.paste(p, ((W - p.width) // 2, 70), p)
    return out


if __name__ == '__main__':
    letter_card().save('/tmp/letter.jpg', quality=88)
    letter_card(highlight=True).save('/tmp/letter_hl.jpg', quality=88)
