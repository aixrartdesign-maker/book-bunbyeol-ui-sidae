# 1·2화 빌드 스크립트용 어댑터: 예전 함수 이름 → 새 식자
import lettering as L
from lettering import _lines
def make(W, BG, add):
    def bubble(im, text, pos, maxw=330, tail='down'):
        lines, d = _lines(text, L.F_SPEECH, maxw)
        tw = max(d.textlength(l, font=L.F_SPEECH) for l in lines)
        th = len(lines) * L.F_SPEECH.size * 1.36
        rx, ry = tw / 2 + 46, max(th / 2 + 30, L.F_SPEECH.size * 0.95 + 16)
        rx = max(rx, ry * 1.6) if len(lines) == 1 else rx
        cx, cy = pos[0] + rx, pos[1] + ry
        tt = (cx - rx * 0.25, cy + ry + 60) if tail == 'down' else None
        L.speech(im, text, (cx, cy), tail_to=tt, maxw=maxw + 40)
        return im
    def thought(im, text, pos, maxw=520):
        L.think(im, text, pos, maxw=maxw); return im
    def sfx(im, text, pos, font=None, fill=(240, 236, 226), angle=0):
        f = L.F_SFX_M if (font is None or font.size < 45) else L.F_SFX_L
        if font is not None and font.size < 40: f = L.F_SFX_S if len(text) > 3 else L.F_SFX_M
        L.sfx(im, text, pos, font=f, fill=fill, angle=angle if angle else -6); return im
    def degel(t): add(L.degel_block(W, t, bg=BG))
    return bubble, thought, sfx, degel
