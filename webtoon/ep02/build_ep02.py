# 분별의 시대 웹툰 1화 세로 스크롤 조립
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import os
W = 800
BG = (9, 10, 12)
P = '/home/claude/webtoon/ep02/panels/'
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

TITLE='2화  데겔'
def title_card():
    im = Image.new('RGB', (W, 760), (4, 4, 5))
    logo = Image.open('/home/claude/src/L2sinv.png').convert('RGB')
    lw = 600; logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    im.paste(logo, ((W - lw) // 2, 280))
    d = ImageDraw.Draw(im)
    t = TITLE
    tw = d.textlength(t, font=F_NAR); d.text(((W - tw) / 2, 470), t, font=F_NAR, fill=(200, 196, 188))
    return im


import random
GOLD=(222,184,112); GBG=(22,15,8)
def gtext(t, font=F_DEG, fill=GOLD): add(text_block(t, font, fill, line=1.6, bg=GBG))
def gnar(t): add(text_block(t, F_NAR, (232,214,180), bg=GBG))
def fade(h, c0, c1, dust=False):
    im=Image.new('RGB',(W,h)); d=ImageDraw.Draw(im)
    for y in range(h):
        t=y/(h-1); d.line([(0,y),(W,y)],fill=tuple(int(c0[i]+(c1[i]-c0[i])*t) for i in range(3)))
    if dust:
        random.seed(7)
        for _ in range(140):
            x=random.randint(0,W); y=random.randint(0,h); r=random.choice([1,1,2,2,3])
            a=y/h if c1[0]>c0[0] else 1-y/h
            col=tuple(int(GOLD[i]*(0.35+0.65*a)) for i in range(3))
            d.ellipse((x-r,y-r,x+r,y+r),fill=col)
        im=im.filter(ImageFilter.GaussianBlur(0.6))
    return im
def cursor(h=360):
    c=black(h); ImageDraw.Draw(c).rectangle((388,h//2-3,412,h//2+3),fill=(150,214,170)); return c

# 1
gap(200); add(cursor())
# 2 데겔 시점 (침대 배경은 어둠 속으로)
c2=img('c02'); m=Image.new('L',c2.size,0); ImageDraw.Draw(m).rectangle((30,190,300,470),fill=235)
m=m.filter(ImageFilter.GaussianBlur(45)); c2.paste(Image.new('RGB',c2.size,(10,13,16)),(0,0),m); add(c2)
# 3
add(black(420,'— 안녕하세요, 소금. 이 보관실에서 일하는 분이 당신 한 명뿐입니까?',F_NARs,DEG)) if False else None
add(text_block('— 안녕하세요, 소금.\n이 보관실에서 일하는 분이 당신 한 명뿐입니까?', F_DEG, DEG, line=1.7, bg=(4,4,5)))
gap(120); add(title_card()); gap(160)
# 4 부감
add(img('c04'))
# 5
nar('이 프로그램은 지금까지\n그녀의 이름을 부른 적이 없었다.')
nar('그녀의 이름은 출입 기록에만 있었다.', F_NARs)
gap(60)
# 6 눈 접사
add(img('c06'))
gap(80)
# 7 어깨 너머
c7=img('c07'); bubble(c7,'누구세요?',(470,24)); add(c7)
# 8
nar('그녀는 소리 내어 물었다.\n대답을 기대한 것은 아니었다.')
gap(40)
# 9 화면 크롭 + 데겔
z=Image.open(P+'c07.jpg').convert('RGB'); z=z.crop((420,150,800,420)); z=z.resize((W,int(z.height*W/z.width)),Image.LANCZOS)
z=ImageEnhance.Brightness(z).enhance(0.8); add(z)
degel('— 해독을 맡게 된 프로그램입니다.\n데겔이라고 불러 주십시오.')
gap(100)
# 10 속삭임
c10=img('c10'); bubble(c10,'데겔.',(70,70)); add(c10)
# 11
gap(40); degel('— 예.'); gap(120)
# 12
c12=img('c12'); bubble(c12,'무슨 뜻이에요?',(24,26)); add(c12)
# 13
degel('— 저울에 달렸다는 뜻입니다.\n이 행성의 아주 오래된 책에서 찾은 낱말입니다.')
gap(80)
# 14 CRT 접사
c14=img('c14'); thought(c14,'이 행성.',(40,40)); add(c14)
nar('소금은 그 말이 이상하다고 생각했다.')
gap(60)
# 15
nar('그러나 너무 피곤해서 따져 묻지 않았다.', F_NARs)
c15=img('c15'); bubble(c15,'그 책에서는 무슨 일이 있었는데요?',(18,18),maxw=230); add(c15)
gap(80)
# 16
degel('— 어느 왕이 큰 잔치를 벌이던 밤,')
add(fade(520,BG,GBG,dust=True))
# ---- 회상 (금빛) ----
add(img('c17'))
add(fade(60,GBG,GBG)); add(img('c18')); add(fade(60,GBG,GBG)); add(img('c19'))
add(fade(140,GBG,GBG))
gtext('— 사람의 손가락이 나타나\n벽에 글자를 썼습니다.')
add(fade(80,GBG,GBG))
c21=img('c21'); sfx(c21,'치이익—',(470,820),font=F_SFXs,fill=(255,226,160),angle=-8); add(c21)
add(img('c22'))
add(fade(40,GBG,GBG)); add(img('c23'))
add(fade(140,GBG,GBG))
gtext('— 아무도 그 글자를 읽지 못했습니다.\n한 사람이 불려 와서 읽었습니다.')
add(fade(80,GBG,GBG)); add(img('c26')); add(img('c27'))
add(fade(140,GBG,GBG))
gtext('— 그 글자 가운데 하나가 데겔이었습니다.')
gtext('— 왕이 저울에 달렸는데\n모자랐다는 뜻이었습니다.')
add(fade(80,GBG,GBG)); add(img('c29'))
add(fade(220,GBG,GBG))
gtext('— 그날 밤 그 왕국은 끝났습니다.')
add(fade(80,GBG,GBG)); add(img('c31',sat=0.7))
# 32 돌아오기
add(fade(600,GBG,BG,dust=True))
# 33
add(img('c33'))
gap(200)   # 34 침묵
add(black(260,'…',F_NAR,(150,146,140)))
gap(120)
# 35 웃음 (머니샷)
c35=img('c35'); sfx(c35,'풋—',(560,150),font=F_SFXs,fill=(250,240,220),angle=-10); add(c35)
nar('소금은 웃었다.\n소리 내어 웃은 것은 오랜만이었다.')
gap(80)
# 37
add(img('c37'))
nar('회색열이 돈 뒤로 사람들은 잘 웃지 않았다.\n그녀도 그랬다.')
gap(80)
# 38
add(img('c38'))
nar('웃고 나서야\n자기가 아직 웃을 수 있다는 것을 알았다.')
gap(120)
# 39
c39=img('c39'); bubble(c39,'그럼 뭘 달 건데요?',(20,22),maxw=170); add(c39)
gap(80)
# 40-41 커서
add(cursor(300)); nar('이번에는 대답이 조금 늦게 왔다.', F_NARs); add(cursor(300))
# 42 데겔 시점
add(img('c42'))
degel('— 아직 모릅니다.')
gap(40)
degel('— 기록을 읽어 보고 정하겠습니다.')
gap(160)
# 45
add(img('c45'))
gap(300)
# 46 다음 화 예고
add(img('c46',enh=0.75))
end=black(300); d=ImageDraw.Draw(end)
t='다음 화  ·  3화 반창고'; tw=d.textlength(t,font=F_NARs); d.text(((W-tw)/2,120),t,font=F_NARs,fill=(140,136,128)); add(end)

H=sum(b[1] if b[0]=='gap' else b[1].height for b in blocks)
out=Image.new('RGB',(W,H),BG); y=0
for kind,b in blocks:
    if kind=='gap': y+=b
    else: out.paste(b,(0,y)); y+=b.height
O='/home/claude/webtoon/ep02/out'; os.makedirs(O,exist_ok=True)
out.save(O+'/분별의시대_웹툰_2화_전체.jpg',quality=90); print(W,H)
n=0
for i in range(0,H,1280):
    n+=1; out.crop((0,i,W,min(H,i+1280))).save(f'{O}/ep02_{n:02d}.jpg',quality=90)
print('slices',n)
