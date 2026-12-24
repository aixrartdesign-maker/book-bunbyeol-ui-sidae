# 분별의 시대 웹툰 4화 「답장은 필요 없습니다」
import os, sys
sys.path.insert(0, '/home/claude/webtoon'); sys.path.insert(0, '/home/claude/webtoon/ep04')
import wt_common as C
from wt_common import *
from letter import letter_card
C.PANELS[0] = '/home/claude/webtoon/ep04/panels/'


def crop_img(name, box):
    im = Image.open(C.PANELS[0] + name + '.jpg').convert('RGB').crop(box)
    return im.resize((W, int(im.height * W / im.width)), Image.LANCZOS)


gap(220)
add(img('c01'))
nar('데겔이 가장 먼저 보여 준 편지는 짧았다.')
gap(40)
add(letter_card(W))
gap(80)
c3 = img('c03'); narbox(c3, '검은여우의 정원', (24, 24)); add(c3)
c4 = img('c04'); narbox(c4, '받는 사람, 친구들. 이백여 명.', (30, 30)); add(c4)
gap(20)
add(img('c05'))
gap(120)
add(img('c06'))
nar('소금은 편지를 두 번 읽었다.')
nar('별것 없는 편지였다. 별것 없어서 이상했다.', F_NARs)
gap(100)
c8 = img('c08'); speech(c8, '이게 첫 번째예요?', (230, 70), tail_to=(440, 150)); add(c8)
degel('— 공개본 맨 앞에 놓여 있던 편지입니다.\n날짜로 치면 가장 오래된 편지는 아닙니다.')
add(strip_bubble('왜 이걸 맨 앞에 뒀을까요?', h=200, cx=450, tail_to=(520, 240)))
degel('— 모릅니다.\n이유는 기록되어 있지 않습니다.')
gap(100)
add(img('c09'))
nar('자판기에서 뽑아 온 커피.\n종이컵 안쪽의 코팅이 벗겨져 있어서\n커피에서 종이 맛이 났다.', F_NARs)
gap(60)
c10 = img('c10', trim=8); speech(c10, '뉴스에서는 매일\n이 사람이 괴물이었다고 해요.', (230, 120), tail_to=(430, 300), maxw=440); add(c10)
add(strip_bubble('그런데 편지는 그냥…\n아는 사람한테 선물 보내는\n편지네요.', h=260, cx=470, tail_to=(470, -40)))
gap(40)
add(img('c11'))
degel('— 예.')
add(strip_bubble('이상하지 않아요?', h=200))
degel('— 이상하다고 느끼는 것이\n이 편지가 하는 일일지도 모릅니다.')
degel('— 사람들은 괴물의 편지라고 생각하고 이것을 엽니다.\n그런데 무화과 이야기가 나옵니다.')
degel('— 그러면 사람들은\n두 가지 가운데 하나를 생각합니다.')
c12 = img('c12')
narbox(c12, '이 사람은 괴물이 아니었다.', (24, c12.height - 24), maxw=300, anchor='lb')
narbox(c12, '아니면, 이 사람은\n무서울 만큼 교활했다.', (W - 24, c12.height - 24), maxw=300, anchor='rb')
add(c12)
gap(120)
c13 = img('c13'); speech(c13, '당신은 어느 쪽인데요?', (250, 90), tail_to=(400, 230)); add(c13)
gap(40)
c14 = img('c14'); add(c14)
degel('— 아직 세 번째를 찾고 있습니다.')
gap(320)
c15 = img('c15'); narbox(c15, '그날 데겔은 이 편지 한 통을 오래 읽었다.', (24, 24), maxw=520); add(c15)
nar('화면 구석의 작은 표시등이 계속 깜빡였고,\n다른 문서는 넘어가지 않았다.', F_NARs)
gap(100)
nar('점심 무렵 데겔이 말했다.', F_NARs)
degel('— 이 편지에서 가장 중요한 문장을\n찾은 것 같습니다.')
c16 = crop_img('c16', (0, 0, 680, 1000)); speech(c16, '어느 거요?', (620, 150), tail_to=(470, 330), kind='small'); add(c16)
add(black(300))
add(letter_card(W, highlight=True, bg=(4, 4, 5)))
degel('— "답장은 필요 없습니다."')
gap(60)
add(img('c18'))
add(black(600))
add(degel_record([
    '오늘 한 통의 편지를 오래 읽었다. 다른 문서는 넘기지 않았다.',
    '가장 중요한 문장을 찾은 것 같다. 답장은 필요 없습니다.']))
add(black(400))
add(img('c19', enh=0.9, trim=10))
end = black(300); d = ImageDraw.Draw(end)
t = '다음 화  ·  5화 다정한 백 통'; d.text(((W - d.textlength(t, font=F_NARs)) / 2, 120), t, font=F_NARs, fill=(150, 146, 138)); add(end)

H = sum(b[1] if b[0] == 'gap' else b[1].height for b in blocks)
out = Image.new('RGB', (W, H), BG); y = 0
for k, b in blocks:
    if k == 'gap': y += b
    else: out.paste(b, (0, y)); y += b.height
O = '/home/claude/webtoon/ep04/out'; os.makedirs(O, exist_ok=True)
for f in os.listdir(O): os.remove(os.path.join(O, f))
out.save(O + '/분별의시대_웹툰_4화_전체.jpg', quality=90); print(W, H)
n = 0
for i in range(0, H, 1280):
    n += 1; out.crop((0, i, W, min(H, i + 1280))).save(f'{O}/ep04_{n:02d}.jpg', quality=90)
print('slices', n)
