# 분별의 시대 웹툰 1화 세로 스크롤 조립
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import os
W = 800
BG = (9, 10, 12)
P = '/home/claude/webtoon/ep01/panels/'
PR = '/home/claude/fonts/pret/public/static/alternative/'
F_NAR = ImageFont.truetype('/home/claude/fonts/GowunBatang-Regular.ttf', 27)
F_NARs = ImageFont.truetype('/home/claude/fonts/GowunBatang-Regular.ttf', 23)
F_DLG = ImageFont.truetype(PR + 'Pretendard-Medium.ttf', 26)
F_DEG = ImageFont.truetype(PR + 'Pretendard-Light.ttf', 30)
F_SFX = ImageFont.truetype(PR + 'Pretendard-Black.ttf', 54)
F_SFXs = ImageFont.truetype(PR + 'Pretendard-Bold.ttf', 34)
F_UI = ImageFont.truetype(PR + 'Pretendard-Regular.ttf', 22)
F_UIb = ImageFont.truetype(PR + 'Pretendard-SemiBold.ttf', 22)
DEG = (176, 132, 86)      # 데겔 갈색 활자
NAR = (226, 222, 214)

blocks = []
def gap(h): blocks.append(('gap', h))

def img(name, crop=None, enh=None, sat=None):
    im = Image.open(P + name + '.jpg').convert('RGB')
    if crop: im = im.crop(crop)
    im = im.resize((W, int(im.height * W / im.width)), Image.LANCZOS)
    if sat is not None: im = ImageEnhance.Color(im).enhance(sat)
    if enh is not None: im = ImageEnhance.Brightness(im).enhance(enh)
    return im

def wrap(text, font, maxw, d):
    out = []
    for para in text.split('\n'):
        line = ''
        for w in para.split(' '):
            t = (line + ' ' + w) if line else w
            if d.textlength(t, font=font) <= maxw or not line:
                line = t
            else:
                out.append(line); line = w
        out.append(line)
    return out

def text_block(text, font, fill, h_pad=60, line=1.7, align='c', bg=BG):
    d = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    lines = wrap(text, font, W - 2 * h_pad, d)
    lh = int(font.size * line)
    im = Image.new('RGB', (W, lh * len(lines) + 20), bg)
    dd = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        tw = dd.textlength(l, font=font)
        x = (W - tw) / 2 if align == 'c' else h_pad
        dd.text((x, 10 + i * lh), l, font=font, fill=fill)
    return im

def add(im): blocks.append(('img', im))
def nar(t, font=F_NAR): add(text_block(t, font, NAR))
def degel(t): add(text_block(t, F_DEG, DEG, line=1.6))

def bubble(im, text, pos, maxw=330, tail='down'):
    """선 없는 흰 말풍선 (면으로만)"""
    d = ImageDraw.Draw(im)
    lines = wrap(text, F_DLG, maxw, d)
    lh = int(F_DLG.size * 1.45)
    tw = max(d.textlength(l, font=F_DLG) for l in lines)
    bw, bh = int(tw + 56), int(lh * len(lines) + 34)
    x, y = pos
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.rounded_rectangle((x, y, x + bw, y + bh), radius=bh // 2 if len(lines) == 1 else 34, fill=(250, 249, 246, 245))
    if tail == 'down':
        od.polygon([(x + bw * 0.3, y + bh - 2), (x + bw * 0.3 + 26, y + bh - 2), (x + bw * 0.26, y + bh + 22)], fill=(250, 249, 246, 245))
    im.paste(ov, (0, 0), ov)
    d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        lw = d.textlength(l, font=F_DLG)
        d.text((x + (bw - lw) / 2, y + 16 + i * lh), l, font=F_DLG, fill=(24, 24, 28))
    return im

def thought(im, text, pos, maxw=520):
    """속마음: 반투명 어두운 면 위 흰 글씨"""
    d = ImageDraw.Draw(im)
    lines = wrap(text, F_NARs, maxw, d)
    lh = int(F_NARs.size * 1.6)
    tw = max(d.textlength(l, font=F_NARs) for l in lines)
    bw, bh = int(tw + 48), int(lh * len(lines) + 28)
    x, y = pos
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    od.rounded_rectangle((x, y, x + bw, y + bh), radius=18, fill=(10, 12, 16, 190))
    im.paste(ov, (0, 0), ov)
    d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        d.text((x + 24, y + 14 + i * lh), l, font=F_NARs, fill=NAR)
    return im

def sfx(im, text, pos, font=F_SFX, fill=(240, 236, 226), angle=0):
    layer = Image.new('RGBA', (900, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    d.text((20, 20), text, font=font, fill=fill + (235,))
    layer = layer.crop(layer.getbbox()).rotate(angle, expand=True, resample=Image.BICUBIC)
    im.paste(layer, pos, layer)
    return im

def black(h, text=None, font=None, fill=None):
    im = Image.new('RGB', (W, h), (4, 4, 5))
    if text:
        d = ImageDraw.Draw(im)
        tw = d.textlength(text, font=font)
        d.text(((W - tw) / 2, h / 2 - font.size / 2), text, font=font, fill=fill)
    return im

def ui_popup(cursor=False, scale=1.0):
    im = Image.new('RGB', (W, 520), (8, 10, 14))
    d = ImageDraw.Draw(im)
    # 화면 빛
    glow = Image.new('RGB', (W, 520), (8, 10, 14)); gd = ImageDraw.Draw(glow)
    gd.rounded_rectangle((90, 70, 710, 450), 40, fill=(30, 44, 52)); glow = glow.filter(ImageFilter.GaussianBlur(40))
    im = Image.blend(im, glow, 0.9); d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 130, 140, 670, 380
    d.rounded_rectangle((x0, y0, x1, y1), 16, fill=(226, 228, 224))
    d.rounded_rectangle((x0, y0, x1, y0 + 46), 16, fill=(70, 86, 96))
    d.rectangle((x0, y0 + 30, x1, y0 + 46), fill=(70, 86, 96))
    d.text((x0 + 22, y0 + 11), '해독 시스템', font=F_UIb, fill=(236, 238, 236))
    d.text((x0 + 36, y0 + 80), '해독 시스템 갱신 파일이 있습니다.', font=F_UI, fill=(30, 32, 34))
    d.text((x0 + 36, y0 + 116), '지금 설치하시겠습니까?', font=F_UI, fill=(30, 32, 34))
    by = y1 - 74
    d.rounded_rectangle((x1 - 290, by, x1 - 166, by + 46), 23, fill=(64, 108, 92))
    d.text((x1 - 290 + 46, by + 10), '예', font=F_UIb, fill=(250, 250, 248))
    d.rounded_rectangle((x1 - 150, by, x1 - 26, by + 46), 23, fill=(196, 198, 194))
    d.text((x1 - 150 + 30, by + 10), '아니오', font=F_UIb, fill=(40, 42, 44))
    if cursor:
        cx, cy = x1 - 196, by + 24
        d.polygon([(cx, cy), (cx, cy + 34), (cx + 9, cy + 26), (cx + 16, cy + 40), (cx + 22, cy + 37), (cx + 15, cy + 23), (cx + 26, cy + 23)], fill=(250, 250, 250))
    return im

def progress():
    im = Image.new('RGB', (W, 420), (8, 10, 14)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((110, 90, 690, 330), 20, fill=(20, 36, 32))
    d.text((150, 130), '문서 분류 중…', font=F_UIb, fill=(150, 214, 170))
    d.text((150, 170), '1 / 38,412', font=F_UI, fill=(150, 214, 170))
    d.rounded_rectangle((150, 220, 650, 240), 10, fill=(34, 56, 48))
    d.rounded_rectangle((150, 220, 156, 240), 10, fill=(150, 214, 170))
    d.text((150, 262), '남은 시간  4년 2개월', font=F_UI, fill=(150, 214, 170))
    return im

def title_card():
    im = Image.new('RGB', (W, 760), (4, 4, 5))
    logo = Image.open('/home/claude/src/L2sinv.png').convert('RGB')
    lw = 600; logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    im.paste(logo, ((W - lw) // 2, 280))
    d = ImageDraw.Draw(im)
    t = '1화  회색열'
    tw = d.textlength(t, font=F_NAR); d.text(((W - tw) / 2, 470), t, font=F_NAR, fill=(200, 196, 188))
    return im

# ---------------- 콘티 순서대로 ----------------
gap(260)
add(black(380, '— 안녕하세요, 소금.', F_DEG, DEG))                              # 1
add(black(300, '— 이 보관실에서 일하는 분이 당신 한 명뿐입니까?', F_DEG, DEG))    # 2
gap(360)
c3 = img('c03'); add(c3)                                                         # 3
nar('그해 겨울, 유리성 사람들은 잘 놀라지 않았다.')
gap(160)
add(title_card())                                                                # 4
gap(200)
nar('처음에 사람들은 그것을 피로라고 불렀다.')
gap(40)
c5 = img('c05'); add(c5)                                                         # 5
nar('출근길 지하철에서 누군가 쓰러져도')
add(img('c05', crop=(0, 150, 420, 400), sat=0.8))                                  # 6
nar('다들 화면에서 눈을 떼지 않았다.')
gap(120)
c7 = img('c07'); sfx(c7, '으앙—', (520, 210), font=F_SFXs, fill=(200, 196, 190), angle=8); add(c7)   # 7
nar('아파트 복도에서 아이가 울어도\n문을 여는 집이 없었다.')
gap(80)
add(img('c08'))                                                                  # 8
nar('뉴스에서 큰 사고 소식이 나와도\n채널을 돌리는 손가락이 느려지지 않았다.')
gap(120)
# 9: 색이 빠져나가는 세 컷
strip = Image.new('RGB', (W, 300), BG)
for i, (k, sat) in enumerate([('c03', 0.5), ('c05', 0.25), ('c08', 0.0)]):
    t = Image.open(P + k + '.jpg').convert('RGB'); t = ImageEnhance.Color(t).enhance(sat)
    sc = max(256 / t.width, 300 / t.height); t = t.resize((int(t.width * sc) + 1, int(t.height * sc) + 1))
    l = (t.width - 256) // 2; u = (t.height - 300) // 2
    strip.paste(t.crop((l, u, l + 256, u + 300)), (8 + i * 264, 0))
add(strip)                                                                       # 9
nar('아픈 데는 없었다. 열도 기침도 없었다.')
nar('다만 마음 한쪽이 회색으로 꺼져 있는 것 같았다.')
gap(160)
c10 = img('c10'); bubble(c10, '원인은 아직… 바이러스도, 세균도 찾지 못했습니다.', (30, 30), maxw=300); add(c10)   # 10
nar('의사들은 그것에 이름을 붙였다.')
add(text_block('회색열', ImageFont.truetype(PR + 'Pretendard-Bold.ttf', 64), (170, 172, 176), line=1.3))
gap(100)
add(img('c11'))                                                                  # 11
nar('정부는 감염자가 많은 동네를 \'회색 구역\'으로 묶고 출입을 막았다.')
gap(60)
add(img('c12'))                                                                  # 12
nar('겨울이 깊어질 무렵에는\n수도의 절반이 회색 구역이었다.')
gap(300)                                                                         # 13
add(img('c14'))                                                                  # 14
nar('국립기록원.')
nar('소금은 회색 구역 바깥에 사는\n몇 안 되는 공무원 가운데 하나였다.', F_NARs)
gap(100)
c15 = img('c15'); sfx(c15, '띵', (620, 600), font=F_SFX); add(c15)              # 15
gap(60)
c16 = img('c16'); sfx(c16, '웅웅웅…', (40, 30), font=F_SFXs, fill=(150, 160, 170)); add(c16)   # 16
nar('지하 3층 보관실. 창문이 없고,\n공기 순환 장치가 하루 종일 낮게 웅웅거리는 방.')
gap(80)
add(img('c17'))                                                                  # 17
nar('직급으로 치면 가장 아래였고,\n일하는 곳도 가장 아래였다.')
gap(120)
add(img('c18'))                                                                  # 18
gap(60)
add(img('c19'))                                                                  # 19
nar('금테 동그란 안경은 늘 코끝으로 흘러내렸다.', F_NARs)
gap(60)
add(img('c20'))                                                                  # 20
nar('목에는 엄마가 떠 준 낡은 목도리.\n생각에 잠기면 실이 풀린 그 끝을 만지작거렸다.', F_NARs)
gap(160)
add(img('c21'))                                                                  # 21
nar('위층 사람들은 대부분 출근하지 못했다.\n회색 구역에 집이 있었기 때문이다.')
nar('엘리베이터는 하루에 두 번만 움직였다.', F_NARs)                           # 22
gap(120)
add(black(420, '삐걱…  삐걱…', F_SFXs, (190, 186, 178)))                       # 23
add(img('c24'))                                                                  # 24
nar('복도에서 마주치는 것은 관리 로봇 삽뿐이었다.')
c24 = Image.open(P + 'c24.jpg').convert('RGB')
cw = c24.width; zoom = c24.crop((int(cw * 0.5), int(c24.height * 0.54), int(cw * 0.78), int(c24.height * 0.68)))
zoom = zoom.resize((W, int(zoom.height * W / zoom.width)), Image.LANCZOS); sfx(zoom, '삐걱', (560, 40), font=F_SFX)
add(zoom)                                                                        # 25
gap(80)
c26 = img('c26'); thought(c26, '사람 소리가 끊긴 건물에서는\n그 소리라도 있는 편이 나았다.', (30, c26.height - 150)); add(c26)   # 26
gap(300)
add(text_block('월요일 아침.', F_NAR, NAR))                                     # 27
gap(100)
c28 = img('c28'); bubble(c28, '1년 전 실종된 사업가의 기록이 공개되었습니다.', (380, 20), maxw=300); add(c28)   # 28
nar('사람들은 그를 검은여우라고 불렀다.')
gap(60)
add(img('c29'))                                                                  # 29
nar('사람들은 그것을 \'무화과 문서\'라고 불렀다.')
add(img('c30'))                                                                  # 30
gap(100)
add(img('c31'))                                                                  # 31
nar('사람들이 찾는 것은 하나였다. 이름.')
gap(60)
for t in ['누가 그와 편지를 주고받았는가.', '누가 그의 정원에 갔는가.', '누가 그의 흰 기차를 탔는가.']:   # 32
    add(text_block(t, F_NAR, NAR)); gap(70)
add(img('c33'))                                                                  # 33
nar('그는 일 년 전 사라졌다.\n그의 흰 기차만 빈 채로 종착역에 돌아왔다.')
gap(120)
nar('사흘 동안 유리성은 그 이야기만 했다.')                                      # 34
nar('그리고 나흘째가 되자\n다시 회색열 이야기로 돌아갔다.')
add(img('c03', crop=(0, 380, 800, 980), sat=0.15, enh=0.85))                     # 35
nar('회색열에 걸린 도시는 오래 놀라지 못했다.')
gap(200)
add(img('c36'))                                                                  # 36
nar('기록의 원본은 국립기록원으로 왔다.')
gap(60)
add(img('c37'))                                                                  # 37
nar('지시는 위에서 아래로 몇 번을 내려오다가')
add(img('c38'))                                                                  # 38
nar('마지막에 지하 3층의 소금에게 닿았다.')
gap(60)
c39 = img('c39'); bubble(c39, '…저 혼자요?', (470, 60)); add(c39)                # 39
gap(300)
add(text_block('그날 밤.', F_NAR, NAR))                                          # 40
gap(100)
add(img('c41'))                                                                  # 41
c42 = progress(); add(c42)                                                       # 42
c42b = Image.new('RGB', (W, 140), BG); bubble(c42b, '…4년.', (330, 30)); add(c42b)
gap(40)
add(img('c43'))                                                                  # 43
gap(160)
c44 = img('c16', enh=0.45); sfx(c44, '웅웅웅…', (40, 30), font=F_SFXs, fill=(120, 128, 136)); add(c44)   # 44
gap(200)
nar('그때 화면 구석에 작은 창이 떴다.')
add(ui_popup())                                                                  # 45
gap(40)
add(img('c46'))                                                                  # 46
nar('갱신 알림은 자주 떴다.')
gap(60)
nar('그녀는 한 번도 \'아니오\'를 누른 적이 없었다.')                             # 47
nar('누르면 무엇이 달라지는지 몰랐고,\n알 필요도 없다고 생각했다.', F_NARs)
gap(80)
add(img('c48'))                                                                  # 48
add(ui_popup(cursor=True))                                                       # 49
flash = Image.new('RGB', (W, 360), (244, 242, 236)); sfx(flash, '딸깍', (300, 130), font=F_SFX, fill=(20, 20, 22)); add(flash)   # 50
add(black(1400))                                                                 # 51
add(black(700, '웅…', F_SFXs, (90, 94, 100)))                                    # 52
add(img('c53'))                                                                  # 53
add(black(300))
cur = black(360); ImageDraw.Draw(cur).rectangle((388, 170, 412, 176), fill=(150, 214, 170)); add(cur)   # 54
add(black(520, '— 안녕하세요, 소금.', F_DEG, DEG))                              # 55
add(black(500))
end = black(300); d = ImageDraw.Draw(end)
t = '다음 화  ·  2화 데겔'; tw = d.textlength(t, font=F_NARs); d.text(((W - tw) / 2, 120), t, font=F_NARs, fill=(140, 136, 128)); add(end)

# ---------------- 합치기 ----------------
H = sum(b[1] if b[0] == 'gap' else b[1].height for b in blocks)
out = Image.new('RGB', (W, H), BG); y = 0
for kind, b in blocks:
    if kind == 'gap': y += b
    else: out.paste(b, (0, y)); y += b.height
os.makedirs('/home/claude/webtoon/ep01/out', exist_ok=True)
out.save('/home/claude/webtoon/ep01/out/분별의시대_웹툰_1화_전체.jpg', quality=90)
print(W, H)
# 업로드용 분할 (800x1280)
n = 0
for i in range(0, H, 1280):
    n += 1
    out.crop((0, i, W, min(H, i + 1280))).save(f'/home/claude/webtoon/ep01/out/ep01_{n:02d}.jpg', quality=90)
print('slices', n)
