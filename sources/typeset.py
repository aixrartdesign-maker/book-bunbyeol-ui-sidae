import json, re, io
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
F='/home/claude/fonts/'; P=F+'pret/public/static/alternative/'
pdfmetrics.registerFont(TTFont('Body',F+'GowunBatang-Regular.ttf'))
pdfmetrics.registerFont(TTFont('BodyB',F+'GowunBatang-Bold.ttf'))
for w in ['Light','Regular','Medium','SemiBold','Bold','ExtraBold']:
    pdfmetrics.registerFont(TTFont('Sans'+w,P+f'Pretendard-{w}.ttf'))
I='/home/claude/ill/'
B=json.load(open('/home/claude/blocks9.json'))
BLEED=8.504; TW,TH=430.866,637.795; W,H=TW+2*BLEED,TH+2*BLEED
TOP=62; BOT=66; INNER=60; OUTER=50
TEXTW=TW-INNER-OUTER
BODY=('Body',10.0,19.6); DEG=('Body',10.0,19.6); BOX=('SansRegular',8.6,15.2)
INK=(0.13,0.12,0.11); GRAY=(0.42,0.40,0.38); PANEL=(0.955,0.947,0.93)
sw=pdfmetrics.stringWidth
def wrap(text,font,size,width,first_indent=0):
    words=text.split(' '); lines=[]; cur=[]; avail=width-first_indent
    def wlen(ws): return sum(sw(x,font,size) for x in ws)+sw(' ',font,size)*(len(ws)-1)
    for wd in words:
        if not wd: continue
        if sw(wd,font,size)>avail and not cur:
            # char split
            buf=''
            for ch in wd:
                if sw(buf+ch,font,size)>avail: lines.append(([buf],False)); buf=ch; avail=width
                else: buf+=ch
            cur=[buf]; continue
        if wlen(cur+[wd])<=avail or not cur: cur.append(wd)
        else:
            lines.append((cur,True)); cur=[wd]; avail=width
    if cur: lines.append((cur,False))
    return lines
def draw_line(c,ws,x,y,font,size,width,justify):
    c.setFont(font,size)
    if not justify or len(ws)<2:
        c.drawString(x,y,' '.join(ws)); return
    tot=sum(sw(w,font,size) for w in ws); gap=(width-tot)/(len(ws)-1)
    if gap>size*1.2: c.drawString(x,y,' '.join(ws)); return
    xx=x
    for w in ws: c.drawString(xx,y,w); xx+=sw(w,font,size)+gap

class Book:
    def __init__(s,toc=None):
        s.pages=[]  # list of draw callables lists
        s.toc=toc or {}; s.found={}
        s.cur=None; s.y=None; s.head=''
    def newpage(s,kind='text',head=None):
        s.pages.append({'ops':[],'kind':kind,'head':head if head is not None else s.head})
        s.y=TH-TOP; return len(s.pages)
    @property
    def num(s): return len(s.pages)
    def left(s):  # left x of text block for current page (trim coords)
        return INNER if s.num%2 else OUTER
    def op(s,f): s.pages[-1]['ops'].append(f)
    def ensure(s,h):
        if s.y-h < BOT: s.newpage()
    def para(s,text,style=BODY,indent=True,color=INK,space_before=0,hang=0):
        font,size,lead=style
        ind = size if indent else 0
        lines=wrap(text,font,size,TEXTW-hang,ind)
        if space_before and s.y<TH-TOP-1: s.y-=space_before
        for i,(ws,just) in enumerate(lines):
            if s.y-size<BOT: s.newpage()
            x=s.left()+hang+(ind if i==0 else 0); y=s.y-size
            w=TEXTW-hang-(ind if i==0 else 0)
            s.op(lambda c,ws=ws,x=x,y=y,w=w,j=just,f=font,z=size,col=color:(c.setFillColorRGB(*col),draw_line(c,ws,x,y,f,z,w,j)))
            s.y-=lead
    def box(s,label,paras):
        font,size,lead=BOX; pad=16
        content=[]
        for i,pp in enumerate(paras):
            for ws,j in wrap(pp,font,size,TEXTW-2*pad): content.append((ws,j))
            hdr=lambda q: bool(re.match(r'^(보낸 사람|받는 사람|제목|날짜|참조) ?:',q))
            if i<len(paras)-1 and not (hdr(pp) and hdr(paras[i+1])): content.append(None)
        s.y-=8
        if s.y-(pad+4+16+2*lead+pad)<BOT: s.newpage()
        items=[('label',label)]+content
        # widow check: simulate page break; if <=2 lines spill over, start box on a fresh page
        yy=s.y-pad-4; spill=None
        for it in items:
            hh = 16 if it and it[0]=='label' else (lead*0.55 if it is None else lead)
            if yy-hh<BOT+pad and spill is None: spill=0; yy=TH-TOP-pad-4
            if spill is not None and it and it[0]!='label': spill+=1
            yy-=hh
        if spill is not None and spill<=2 and (s.y<TH-TOP-1): s.newpage()
        # draw possibly across pages; panel per page segment
        seg=[]; segtop=s.y
        def close_segment(seg,segtop,ybot,lx):
            if not [q for q in seg if q[0]=='l']: return
            def d(c,seg=seg,segtop=segtop,ybot=ybot,lx=lx):
                c.setFillColorRGB(*PANEL); c.rect(lx,ybot,TEXTW,segtop-ybot,stroke=0,fill=1)
                for kind,val,x,y in seg:
                    if kind=='label':
                        c.setFillColorRGB(*GRAY); c.setFont('SansMedium',7.2); c.drawString(x,y,val)
                    else:
                        c.setFillColorRGB(0.2,0.19,0.18); draw_line(c,val[0],x,y,font,size,TEXTW-2*pad,val[1])
            s.op(d)
        y=s.y-pad-4; lx=s.left()
        for it in items:
            h = 16 if it and it[0]=='label' else (lead*0.55 if it is None else lead)
            if y-h<BOT+pad:
                if not [q for q in seg if q[0]=='l'] and it and it[0]!='label': s.newpage(); segtop=s.y; y=s.y-pad-4; seg=[('label',label,s.left()+pad,y-7)]; y-=16; lx=s.left()
                else: close_segment(seg,segtop,y+lead-size-pad-4, lx); s.newpage(); segtop=s.y; y=s.y-pad-4; seg=[]; lx=s.left()
            if it is None: y-=lead*0.55; continue
            if it[0]=='label': seg.append(('label',it[1],lx+pad,y-7)); y-=16
            else: seg.append(('l',it,lx+pad,y-size)); y-=lead
        ybot=y+lead-size-pad-4
        close_segment(seg,segtop,ybot,lx); s.y=ybot-14
    def brk(s):
        if s.y<TH-TOP-1:
            s.ensure(40); y=s.y-14
            s.op(lambda c,y=y,x=s.left()+TEXTW/2:(c.setFillColorRGB(*GRAY),c.setFont('SansRegular',6),c.drawCentredString(x,y-4,'◆')))
            s.y-=34
    def image_block(s,path,maxh,minh=105):
        im=ImageReader(path); iw,ih=im.getSize()
        avail=s.y-BOT-24
        if avail<minh: return False
        IMGLOG.append((s.num,'inline',os.path.basename(path)))
        h=min(maxh,avail,TEXTW*ih/iw); w=h*iw/ih
        x=s.left()+(TEXTW-w)/2; y=s.y-24-h
        s.op(lambda c,x=x,y=y,w=w,h=h,im=im:c.drawImage(im,x,y,w,h,mask='auto'))
        s.y=y-10; return True
    def full_plate(s,path,head=''):
        s.newpage('plate',head='')
        IMGLOG.append((s.num,'full',os.path.basename(path)))
        def d(c,path=path):
            im=ImageReader(path); iw,ih=im.getSize(); sc=max(W/iw,H/ih)
            c.drawImage(im,-BLEED+(W-iw*sc)/2,-BLEED+(H-ih*sc)/2,iw*sc,ih*sc)
        s.op(d)
    def spot_page(s,path):
        s.newpage('spot',head='')
        IMGLOG.append((s.num,'spot',os.path.basename(path)))
        im=ImageReader(path); iw,ih=im.getSize(); w=TEXTW*0.72; h=w*ih/iw
        if h>300: h=300; w=h*iw/ih
        x=(TW-w)/2; y=(TH-h)/2+20
        s.op(lambda c,im=im,x=x,y=y,w=w,h=h:c.drawImage(im,x,y,w,h,mask='auto'))
    def blank(s): s.newpage('blank',head='')

# ---- patch para for hanging numbers
_orig_para=Book.para
def para2(s,text,style=BODY,indent=True,color=INK,space_before=0,hanging=False):
    if not hanging: return _orig_para(s,text,style,indent,color,space_before)
    font,size,lead=style; hw=sw('00. ',font,size)
    lines=wrap(text,font,size,TEXTW-hw,0)
    if space_before: s.y-=space_before
    for i,(ws,just) in enumerate(lines):
        if s.y-size<BOT: s.newpage()
        x=s.left()+(0 if i==0 else hw); w=TEXTW-hw if i else TEXTW-hw
        y=s.y-size
        s.op(lambda c,ws=ws,x=x,y=y,w=w,j=just:(c.setFillColorRGB(*INK),draw_line(c,ws,x,y,font,size,w,False)))
        s.y-=lead
Book.para=para2

PARTS={1:('1부','편지함','/home/claude/src/part1_new.png',None),6:('2부','사진과 휴지통','/home/claude/src/part2_new.png','plate_040'),
       11:('3부','어둠','/home/claude/src/part3_new.png','plate_066'),16:('4부','저울','/home/claude/src/part4_new.png','plate_096')}
PLATE={1:'plate_010',2:'plate_ch02',3:'plate_022',4:'plate_028',5:'plate_034',6:'plate_042',7:'plate_ch07',8:'plate_ch08',9:'plate_056',10:'plate_ch10',
       11:'plate_068',12:'plate_074',13:'plate_ch13',14:'plate_084',15:'plate_090',16:'plate_098',17:'plate_104',18:'plate_110',19:'plate_116',20:'plate_122'}
END={1:'end_016',3:'end_027',4:'end_033',5:'end_039',6:'end_046',8:'end_055',9:'end_060',10:'end_065',11:'end_073',13:'end_083',14:'end_089',15:'end_095',16:'end_103',17:'end_109',18:'end_115',19:'end_121'}
IMGLOG=[]
CUT_SYM={'반창고':I+'cut/cut_sym_bandage.png','무화과':I+'cut/cut_sym_vig_02.png','저울':I+'cut/cut_sym_vig_19.png','등불':I+'cut/cut_sym_vig_13.png',
         '회색열':I+'cut/cut_sym_grey.png','유리성':I+'cut/cut_sym_vig_10.png','정원':I+'cut/cut_sym_vig_12.png'}
import os
def P_(n): 
    c=I+'cut/cut_'+n+'.png'
    if n.startswith('end_') and os.path.exists(c): return c
    p=I+n+'.jpg'; return p if os.path.exists(p) else None
CREAM=(0.93,0.91,0.86)

import os
LOGO=os.environ.get('LOGO','L2s.png')
def build(toc,atbreak=()):
    b=Book(toc); dropped=[]
    # p1 half-title
    b.newpage('front',head='')
    def ctext(c,txt,y,font,size,cs=0,x=None,align='c'):
        w=pdfmetrics.stringWidth(txt,font,size)+cs*(len(txt)-1)
        x0=(TW-w)/2 if align=='c' else x
        t=c.beginText(x0,y); t.setFont(font,size); t.setCharSpace(cs); t.textOut(txt); t.setCharSpace(0); c.drawText(t)
    def p1(c):
        L=ImageReader('/home/claude/src/'+LOGO); lw,lh=L.getSize(); w=TW*0.66; h=w*lh/lw
        c.setFillColorRGB(*GRAY); ctext(c,'안지아 장편소설',TH-70,'SansRegular',7.6,cs=3.2)
        c.drawImage(L,(TW-w)/2,TH-92-h,w,h,mask=[248,255,248,255,248,255])
        c.setFillColorRGB(*GRAY); ctext(c,'THE AGE OF DISCERNMENT',TH-112-h,'SansMedium',6.2,cs=2.6)
        im=ImageReader('/home/claude/src/p1w2.png'); iw,ih=im.getSize(); top=TH-140-h; hh=top-96; ww=hh*iw/ih
        if ww>TW*0.68: ww=TW*0.68; hh=ww*ih/iw
        c.drawImage(im,(TW-ww)/2,96+(top-96-hh)/2,ww,hh,mask=[248,255,248,255,248,255])
        c.setFillColorRGB(0.07,0.07,0.07); ctext(c,'주식회사 도쉼',46,'SansSemiBold',7.8,cs=2.6)
    b.op(p1)
    b.blank()
    b.newpage('front',head='')
    def p3(c):
        L=ImageReader('/home/claude/src/'+LOGO); lw,lh=L.getSize(); w=TW*0.6; h=w*lh/lw
        c.setFillColorRGB(*GRAY); ctext(c,'장편소설',TH-228,'SansRegular',7.6,cs=3.2)
        c.drawImage(L,(TW-w)/2,TH-250-h,w,h,mask=[248,255,248,255,248,255])
        c.setFillColorRGB(*GRAY); ctext(c,'THE AGE OF DISCERNMENT',TH-270-h,'SansMedium',6,cs=2.6)
        c.setFillColorRGB(0.07,0.07,0.07); ctext(c,'안지아',150,'SansMedium',11,cs=2)
        ctext(c,'주식회사 도쉼',46,'SansSemiBold',7.8,cs=2.6)
    b.op(p3); b.blank()
    b.newpage('front',head='')
    b.op(lambda c:(c.setFillColorRGB(*INK),c.setFont('Body',10),c.drawCentredString(TW/2,TH/2+70,'이름이 가려진 분들께,'),c.drawCentredString(TW/2,TH/2+48,'그리고 자기 이름을 걸고 증언한 분들께.'),
        c.setFillColorRGB(*GRAY),c.setFont('Body',9),c.drawCentredString(TW/2,TH/2-70,'데겔은 왕을 저울에 달아 보니'),c.drawCentredString(TW/2,TH/2-88,'부족함이 뵈었다 함이요'),
        c.setFont('SansLight',7.5),c.drawCentredString(TW/2,TH/2-110,'다니엘 5:27 (개역한글)')))
    # --- film-style poster spread (verso poster, recto programme note)
    b.newpage('plate',head='')
    # poster copy kept as data so other languages can be dropped in later
    POSTER={'ko':dict(kicker='안지아 장편소설',en='THE AGE OF DISCERNMENT',logo='L2sinv.png',title='분별의 시대',
        tagline='나쁜 일은 친절한 문장을 입고 온다.',cast_label='등장인물',
        cast=[['소금','데겔','삽','물푸레','엄마'],['검은여우','눈먼 올빼미','공작','까마귀','하이에나','박쥐','거래인']],
        credit='글  안지아      펴낸곳  주식회사 도쉼',meta='4부 20장')}
    PL=POSTER[os.environ.get('BOOKLANG','ko')]
    def poster(c):
        M=44; R=TW-M
        c.setFillColorRGB(0,0,0); c.rect(-BLEED,-BLEED,W,H,stroke=0,fill=1)
        # top band
        c.setFillColorRGB(0.62,0.62,0.62)
        w_en=pdfmetrics.stringWidth(PL['en'],'SansMedium',6)+2.2*(len(PL['en'])-1)
        ctext(c,PL['en'],TH-40,'SansMedium',6,cs=2.2,x=R-w_en,align='l')
        # art
        im=ImageReader('/home/claude/src/p1_inv3.png'); iw,ih=im.getSize()
        top=TH-92; bot=252; h=top-bot; w=h*iw/ih
        c.drawImage(im,(TW-w)/2,bot,w,h,mask=[0,12,0,12,0,12])
        # lower grid: title block left, cast right
        ytop=192
        cw=132; cx=R-cw
        lw_=cx-M-22
        if PL.get('logo'):
            L=ImageReader('/home/claude/src/'+PL['logo']); lw,lh=L.getSize(); tw=lw_; th=tw*lh/lw
            c.drawImage(L,M-9,ytop-th,tw,th,mask=[0,8,0,8,0,8])
        else:
            th=30; c.setFillColorRGB(1,1,1); c.setFont('SansExtraBold',26); c.drawString(M,ytop-26,PL['title'])
        c.setFillColorRGB(0.82,0.82,0.82); y=ytop-th-22
        for ws,_ in wrap(PL['tagline'],'Body',9.2,lw_):
            c.setFont('Body',9.2); c.drawString(M,y,' '.join(ws)); y-=14
        c.setFillColorRGB(0.5,0.5,0.5); c.setFont('SansMedium',6.2); c.drawString(cx,ytop-6,PL['cast_label'])
        c.setFillColorRGB(0.8,0.8,0.8)
        for k,col in enumerate(PL['cast']):
            for j,nm in enumerate(col):
                c.setFont('SansRegular',7.4); c.drawString(cx+k*(cw/2),ytop-22-j*11.5,nm)
        # bottom credit band
        c.setFillColorRGB(0.55,0.55,0.55); c.setFont('SansRegular',6.6)
        c.drawString(M,38,PL['credit'])
        c.drawRightString(R,38,PL['meta'])
    b.op(poster)
    b.newpage('front',head='')
    NOTE=[('제목','분별. 가르는 일, 그리고 헤아리는 일.'),
          ('장르','우화. 짐승의 이름을 한 사람들.'),
          ('무대','유리성, 국립기록원 지하 3층.'),
          ('시간','갱신 알림이 뜬 아침부터 첫눈 오는 아침까지.'),
          ('상영 시간','4부 20장. 두 시간 남짓.'),
          ('화면','흑백 판화. 붉은색은 한 방울.'),
          ('관람 안내','폭력은 화면에 나오지 않는다.'),
          ('한 줄','사람들은 답장 대신 침묵을 보냈다.')]
    def note(c):
        im=ImageReader('/home/claude/src/ticket.jpg'); iw,ih=im.getSize()
        sc=H/ih; x0=(TW-iw*sc)/2; y0=-BLEED
        c.drawImage(im,x0,y0,iw*sc,H)
        P=lambda px,py:(x0+px*sc, y0+(ih-py)*sc)
        L,_=P(215,0); Rr,_=P(885,0); _,ytop=P(0,285); _,yperf=P(0,1170); _,ybot=P(0,1528)
        c.setFillColorRGB(*INK); c.setFont('SansSemiBold',17); c.drawString(L,ytop-14,'상영 안내')
        hj=ImageReader('/home/claude/src/hanja.png'); hw,hh=hj.getSize(); c.drawImage(hj,Rr-hw*24/hh,ytop-18,hw*24/hh,24,mask='auto')
        c.setFillColorRGB(*GRAY); ctext(c,'THE AGE OF DISCERNMENT',ytop-32,'SansMedium',5.6,cs=2.2,x=L,align='l')
        y=ytop-78; lab=60; vw=Rr-L-lab
        for lb,val in NOTE[:-1]:
            c.setFillColorRGB(*GRAY); c.setFont('SansMedium',7.2); c.drawString(L,y,lb)
            lines=wrap(val,'Body',8.5,vw)
            c.setFillColorRGB(*INK)
            for j,(ws,_) in enumerate(lines):
                c.setFont('Body',8.5); c.drawString(L+lab,y-j*13.2,' '.join(ws))
            y-=13.2*len(lines)+20
        # stub: logline + question, a red drop as the punch mark
        lb,val=NOTE[-1]; ys=yperf-38
        c.setFillColorRGB(*GRAY); c.setFont('SansMedium',7.2); c.drawString(L,ys,lb)
        c.setFillColorRGB(*INK)
        for j,(ws,_) in enumerate(wrap(val,'Body',8.8,vw-34)):
            c.setFont('Body',8.8); c.drawString(L+lab,ys-j*13.6,' '.join(ws))
        c.setFillColorRGB(*GRAY); c.setFont('Body',8); c.drawString(L+lab,ybot+42,'우리는 언제 묻지 않기로 했는가.')
        cx,cy=Rr-4,ys-6; c.setFillColorRGB(0.6,0.05,0.05)
        p=c.beginPath(); p.moveTo(cx,cy+11); p.curveTo(cx+2,cy+6,cx+6,cy+3,cx+6,cy-2); p.curveTo(cx+6,cy-6,cx+3,cy-8,cx,cy-8)
        p.curveTo(cx-3,cy-8,cx-6,cy-6,cx-6,cy-2); p.curveTo(cx-6,cy+3,cx-2,cy+6,cx,cy+11); c.drawPath(p,stroke=0,fill=1)
    b.op(note)
    # TOC 2 pages
    for pg in range(2):
        b.newpage('front',head='')
        def tocd(c,pg=pg):
            CW=236; x=(TW-CW)/2   # narrow centred column: title and page number stay close
            y=TH-TOP-20
            if pg==0:
                c.setFillColorRGB(*INK); c.setFont('SansSemiBold',18); c.drawString(x,y,'차례')
            y-=44
            items=TOCITEMS[0] if pg==0 else TOCITEMS[1]
            for kind,a,bb in items:
                if kind=='part':
                    y-=8; c.setFillColorRGB(*GRAY); c.setFont('SansMedium',8.5); c.drawString(x,y,a); y-=20
                else:
                    c.setFillColorRGB(*INK); c.setFont('SansLight',8); c.drawString(x,y,a)
                    c.setFont('Body',10); c.drawString(x+38,y,bb)
                    c.setFont('SansRegular',8.5); c.drawRightString(x+CW,y,str(toc.get(a+bb,'')))
                    y-=21
        b.op(tocd)
    CH=[('소금','국립기록원 지하 3층의 기록보관인'),('데겔','바깥에서 온 해독 지능. 기록을 읽고, 판정을 미룬다'),('삽','말하지 않는 관리 로봇. 등불을 켠다'),
        ('물푸레','소금의 오빠. 회색 구역 경계에 산다'),('엄마','"다들 그렇게 산다"고 말하던 사람'),('검은여우','무화과 정원의 주인. 무화과 문서를 남겼다'),
        ('눈먼 올빼미','연구소의 교수'),('공작','유리성에서 가장 유명한 화가'),('까마귀','15년 동안 한 사람을 쫓은 기자'),
        ('하이에나','일을 "정리"하는 데 재능이 있는 사람'),('박쥐','중립을 말하며 국경을 넘은 사람'),('거래인','보낸 사람이 없는 편지의 주인')]
    SY=[(n,'') for n in ['반창고','무화과','저울','등불','회색열','유리성','정원']]
    CHIMG=['ch_sogeum','ch_degel','ch_sap','ch_mulpure','ch_mom','ch_fox','ch_owl','ch_peacock','ch_crow','ch_hyena','ch_bat','ch_dealer']
    SYIMG=['vig_05','vig_02','vig_19','vig_13','sy_grey','vig_10','vig_12']
    # --- cast as a collage of cut-out objects: two-page spread (verso 10, recto 11)
    CUT='/home/claude/ill/cut/cut_'
    CAST_LAYOUT=[  # (cast index, image, page, cx, cy, height, rotation, label side, label dy)
        (0,'o_sogeum',0,118,300,262,0,'r',0),(1,'o_degel',0,300,478,112,-4,'l',0),(3,'o_mulpure',0,322,268,150,0,'l',0),
        (2,'ch_sap',0,206,118,78,4,'l',-30),(4,'ch_mom',0,338,120,54,-7,'b',0),
        (5,'ch_fox',1,112,486,118,0,'r',0),(6,'ch_owl',1,310,520,84,3,'b',0),(7,'ch_peacock',1,232,372,98,-2,'r',-4),
        (8,'ch_crow',1,356,322,76,-5,'b',0),(9,'ch_hyena',1,104,250,104,2,'r',0),(10,'ch_bat',1,250,192,108,0,'r',0),(11,'ch_dealer',1,358,120,120,-3,'l',-66)]
    PROPS=[]
    for half in (0,1):
        b.newpage('front',head='')
        def castd(c,half=half):
            if half==0:
                x0=OUTER; yh=TH-TOP+2
                c.setFillColorRGB(*INK); c.setFont('SansSemiBold',13); c.drawString(x0,yh,'등장인물')
                c.setFillColorRGB(*GRAY); ctext(c,'CAST',yh,'SansMedium',6,cs=2.4,x=x0+64,align='l')
            for (fn,pg,cx,cy,h,rot) in PROPS:
                if pg!=half: continue
                im=ImageReader(CUT+fn+'.png'); iw,ih=im.getSize(); w=h*iw/ih
                c.saveState(); c.translate(cx,cy); c.rotate(rot); c.drawImage(im,-w/2,-h/2,w,h,mask='auto'); c.restoreState()
            if half==0:  # the single red drop of the spread
                dx,dy=150,446; c.setFillColorRGB(0.6,0.05,0.05)
                p=c.beginPath(); p.moveTo(dx,dy+9); p.curveTo(dx+2,dy+5,dx+5,dy+2,dx+5,dy-2); p.curveTo(dx+5,dy-5,dx+2.5,dy-7,dx,dy-7)
                p.curveTo(dx-2.5,dy-7,dx-5,dy-5,dx-5,dy-2); p.curveTo(dx-5,dy+2,dx-2,dy+5,dx,dy+9); c.drawPath(p,stroke=0,fill=1)
            for (k,fn,pg,cx,cy,h,rot,side,dy) in CAST_LAYOUT:
                if pg!=half: continue
                pth=CUT+fn+'.png'
                if not os.path.exists(pth): continue
                im=ImageReader(pth); iw,ih=im.getSize(); w=h*iw/ih
                c.saveState(); c.translate(cx,cy); c.rotate(rot); c.drawImage(im,-w/2,-h/2,w,h,mask='auto'); c.restoreState()
                nm,ds=CH[k]; LW=88
                if side=='r': lx=cx+w/2+8; right=True; ly=cy+h/2-14
                elif side=='l': lx=cx-w/2-8; right=False; ly=cy+h/2-14
                else: lx=cx-w/2+4; right=True; ly=cy-h/2-14
                ly+=dy
                lines=wrap(ds,'Body',6.8,LW)
                c.setFillColorRGB(*INK); c.setFont('SansSemiBold',8.6)
                (c.drawString if right else c.drawRightString)(lx,ly,nm)
                c.setFillColorRGB(*GRAY)
                for j,(ws,_) in enumerate(lines):
                    c.setFont('Body',6.8); (c.drawString if right else c.drawRightString)(lx,ly-12-j*9.5,' '.join(ws))
        b.op(castd)
    for pg,(title,rows,imgs) in [(1,('상징',SY,SYIMG))]:
        b.newpage('front',head='')
        def chd(c,title=title,rows=rows,imgs=imgs,pg=pg):
            x0=INNER if (11+pg)%2 else OUTER; y=TH-TOP-20
            c.setFillColorRGB(*INK); c.setFont('SansSemiBold',18); c.drawString(x0,y,title); y-=36
            cols=3; cw=TEXTW/cols; rh=121 if len(rows)>9 else 150; im_h=72 if len(rows)>9 else 80
            for k,(nm,ds) in enumerate(rows):
                cx=x0+(k%cols)*cw+cw/2; top=y-(k//cols)*rh
                p=CUT_SYM.get(nm) or (P_(imgs[k]) if k<len(imgs) else None)
                if p:
                    im=ImageReader(p); iw,ih=im.getSize(); h=im_h; w=h*iw/ih
                    if w>cw-14: w=cw-14; h=w*ih/iw
                    c.drawImage(im,cx-w/2,top-im_h+(im_h-h)/2,w,h,mask='auto')
                c.setFillColorRGB(*INK); c.setFont('SansMedium',9); c.drawCentredString(cx,top-im_h-14,nm)
                c.setFillColorRGB(*GRAY)
                for j,(ws,_) in enumerate(wrap(ds,'Body',7.6,cw-12)):
                    c.setFont('Body',7.6); c.drawCentredString(cx,top-im_h-28-j*11,' '.join(ws))
            if pg==1:
                c.setFillColorRGB(*GRAY); c.setFont('SansLight',8); c.drawString(x0,BOT+10,'각 상징의 뜻은 책 끝 〈상징 노트〉에 적어 두었습니다. 다 읽은 뒤에 펼쳐 보세요.')
        b.op(chd)
    sec_started=False; ch=0; pending_end=None; insym=False
    def need_verso_then_recto(fill_path):
        return False
    i=0
    while i<len(B):
        blk=B[i]; t=blk['type']
        if t=='chapter':
            ch=int(blk['num'][:-1])
            # finish prev chapter end image
            if pending_end:
                if not b.image_block(pending_end,200): pass
                else: pending_end=None
            if ch in PARTS:
                pn,ptitle,pimg,pplate=PARTS[ch]
                if pplate and P_(pplate):
                    if (b.num+1)%2==1:
                        if pending_end: b.spot_page(pending_end); pending_end=None
                        else: b.blank()
                    if pending_end: dropped.append(pending_end); pending_end=None
                    b.full_plate(P_(pplate))
                elif (b.num+1)%2==0: b.blank()
                b.newpage('part',head='')
                def pd(c,pn=pn,pt=ptitle,pimg=pimg):
                    c.setFillColorRGB(0,0,0); c.rect(-BLEED,-BLEED,W,H,stroke=0,fill=1)
                    c.setFillColorRGB(*CREAM); c.setFont('SansRegular',9); c.drawCentredString(TW/2,TH-140,pn)
                    c.setFont('SansMedium',24); c.drawCentredString(TW/2,TH-182,'  '.join(pt.split(' ')).replace('',' ').strip() if False else pt)
                    im=ImageReader(pimg); iw,ih=im.getSize(); w=TW-110; h=w*ih/iw
                    if h>300: h=300; w=h*iw/ih
                    c.drawImage(im,(TW-w)/2,TH-250-h,w,h)
                b.op(pd)
                toc[pn+'|']=b.num
            plate=P_(PLATE.get(ch,''))
            if plate:
                if b.pages[-1]['kind']!='part':
                    used=need_verso_then_recto(pending_end)
                    if pending_end and not used: dropped.append(pending_end)
                    pending_end=None
                b.full_plate(plate)
            elif pending_end: dropped.append(pending_end); pending_end=None
            title=blk.get('title','')
            b.head=title
            b.newpage('opener',head='')
            toc[blk['num']+title]=b.num
            vig=P_(f'vig_{ch:02d}')
            y0=TH-TOP-6
            if vig:
                im=ImageReader(vig); iw,ih=im.getSize(); h=96; w=h*iw/ih
                if w>190: w=190; h=w*ih/iw
                b.op(lambda c,im=im,w=w,h=h,y0=y0:c.drawImage(im,(TW-w)/2,y0-h,w,h))
                y0=y0-h-46
            else: y0-=60
            num=blk['num']; 
            b.op(lambda c,y0=y0,num=num,title=title:(c.setFillColorRGB(*GRAY),c.setFont('SansMedium',9),c.drawCentredString(TW/2,y0,num),
                    c.setFillColorRGB(*INK),c.setFont('SansSemiBold',21),c.drawCentredString(TW/2,y0-34,title)))
            b.y=y0-34-50
            pending_end=P_(END[ch]) if ch in END else None
            first=True; i+=1; continue
        if t=='section':
            if pending_end:
                if b.image_block(pending_end,200): pending_end=None
            title=blk['title']
            if title=='생각해 볼 질문' and P_('plate_128'):
                used=need_verso_then_recto(pending_end); 
                if pending_end and not used: dropped.append(pending_end)
                pending_end=None
                b.full_plate(P_('plate_128'))
            elif pending_end: dropped.append(pending_end); pending_end=None
            b.head=title; b.newpage('opener',head='')
            toc[title]=b.num
            b.op(lambda c,title=title:(c.setFillColorRGB(*INK),c.setFont('SansSemiBold',18),c.drawString(INNER,TH-TOP-60,title)))
            b.y=TH-TOP-110; first=True; insym=(title=='상징 노트'); i+=1; continue
        if t=='break':
            b.brk(); first=True
            if pending_end and pending_end in atbreak and b.y-BOT>170:
                if b.image_block(pending_end,190,150): pending_end=None; b.brk()
        elif t=='box': b.box(blk['label'],blk['paras']); first=True
        elif t=='subhead':
            b.ensure(60); b.y-=12
            y=b.y-10; x=b.left(); tx=blk['text']
            b.op(lambda c,x=x,y=y,tx=tx:(c.setFillColorRGB(*INK),c.setFont('SansSemiBold',9.5),c.drawString(x,y,tx)))
            b.y-=26; first=True
        elif insym and t=='body':
            nm,_,ds=blk['text'].partition('.')
            ic=CUT_SYM.get(nm.strip()); ds=ds.strip()
            lines=wrap(ds,'Body',9.2,TEXTW-78)
            hh=max(46,16+15*len(lines)); b.ensure(hh+8)
            y=b.y; x=b.left()
            def symd(c,x=x,y=y,ic=ic,nm=nm.strip(),lines=lines):
                if ic and os.path.exists(ic):
                    im=ImageReader(ic); iw,ih=im.getSize(); h=42; w=h*iw/ih
                    if w>58: w=58; h=w*ih/iw
                    c.drawImage(im,x+29-w/2,y-4-h,w,h,mask='auto')
                c.setFillColorRGB(*INK); c.setFont('SansSemiBold',10); c.drawString(x+78,y-14,nm)
                c.setFillColorRGB(*GRAY)
                for j,(ws,_) in enumerate(lines):
                    c.setFont('Body',9.2); c.drawString(x+78,y-30-j*15,' '.join(ws))
            b.op(symd); b.y-=hh+8
        elif t=='letter':
            txt=blk['text']; LS=('Body',9.6,18.4)
            if txt=='*SHEET*': b.y-=22; first=True
            elif txt.startswith('*SIGN*'):
                b.y-=6; nm=txt[6:]; b.ensure(30); y=b.y-10; x=b.left()+TEXTW-28
                b.op(lambda c,x=x,y=y,nm=nm:(c.setFillColorRGB(*INK),c.setFont('Body',10),c.drawRightString(x,y,nm))); b.y-=24
            else:
                sal = txt.endswith('께.')
                if sal: b.ensure(60)
                _orig_para(b,txt,LS,indent=not sal,color=INK,space_before=8 if not sal else 4,hang=28)
                if sal: b.y-=4
            first=False
        else:
            txt=blk['text']
            hang=bool(re.match(r'^\d+\. ',txt))
            col = (0.44,0.27,0.15) if t=='degel' else INK
            b.para(txt,BODY,indent=not first and not hang,color=col,hanging=hang,space_before=6 if hang else 0)
            first=False
        i+=1
    if pending_end:
        if not b.image_block(pending_end,200): dropped.append(pending_end)
    while (b.num+1)%2: b.blank()
    b.newpage('front',head='')
    col=[('분별의 시대',1),('',0),('초판 1쇄 펴낸날  (발행일 기입)',0),('',0),('지은이  안지아',0),('펴낸이  안지아',0),('펴낸곳  주식회사 도쉼',0),('출판등록  제2024-000017호',0),('전자우편  corp.doshim@gmail.com',0),('',0),
         ('ISBN  979-11-221743-○-○  (발급 후 기입)',0),('값  20,000원',0),('',0),('© 안지아',0),
         ('이 책은 저작권법에 따라 보호받는 저작물이므로 무단 전재와 복제를 금합니다.',0),('이 책에 나오는 인물, 단체, 사건은 모두 지어낸 것입니다.',0),('본문 삽화는 생성형 AI(Higgsfield)를 활용해 제작했습니다.',0),('잘못 만들어진 책은 구입하신 곳에서 바꾸어 드립니다.',0)]
    def cd(c):
        y=44+13.5*len(col)
        for l,bold in col:
            if l:
                c.setFillColorRGB(*INK); c.setFont('SansSemiBold' if bold else 'SansRegular',9 if bold else 7.6); c.drawString(OUTER,y,l)
            y-=13.5
        # promo copy in the upper part of the colophon page
        yt=TH-TOP-6
        c.setFillColorRGB(*INK); c.setFont('SansSemiBold',15); c.drawString(OUTER,yt,'가장 무서운 문장은')
        c.drawString(OUTER,yt-22,'언제나 친절했다.')
        body=['수만 건의 기록이 세상에 풀린 겨울,','지하 3층의 기록보관인 소금은 잊지 못하는 기계 데겔과 함께','종이색 반창고 아래의 침묵을 마주한다.','','누가 그 자리에 있었는가가 아니라,','우리는 언제 묻지 않기로 했는가.','','침묵과 방관, 그리고 용서에 관한 한 편의 우화.']
        yy=yt-58; c.setFillColorRGB(*GRAY); c.setFont('Body',9.2)
        for l in body:
            if l: c.drawString(OUTER,yy,l)
            yy-=16 if l else 9
        c.setFillColorRGB(0.6,0.05,0.05); c.setFont('Body',8.4); c.drawString(OUTER,yy-10,'저울에 달렸으나 모자랐다. 그다음에 오는 문장을 찾아서.')
    b.op(cd)
    return b,dropped

TOCITEMS=None
def toc_items(toc):
    a=[('part','1부  편지함','')]
    names=[(b['num'],b.get('title','')) for b in B if b['type']=='chapter']
    rows=[]
    for n,t in names:
        k=int(n[:-1])
        if k in (6,11,16): rows.append(('part',{6:'2부  사진과 휴지통',11:'3부  어둠',16:'4부  저울'}[k],''))
        rows.append(('ch',n,t))
    rows.append(('part','덧붙이는 글',''))
    rows.append(('ch','','저자의 말')); rows.append(('ch','','생각해 볼 질문')); rows.append(('ch','','상징 노트'))
    a+=rows
    return [a[:17],a[17:]]
def render(b,path):
    c=canvas.Canvas(path,pagesize=(W,H))
    for n,pg in enumerate(b.pages,1):
        c.translate(BLEED,BLEED)
        for f in pg['ops']: f(c)
        if pg['kind'] in ('text',):
            c.setFillColorRGB(*GRAY); c.setFont('SansLight',7.5)
            c.drawCentredString(TW/2,TH-34, pg['head'] if n%2 else '분별의 시대')
        if pg['kind'] in ('text','opener'):
            c.setFillColorRGB(*GRAY); c.setFont('SansRegular',8); c.drawCentredString(TW/2,30,str(n))
        c.showPage()
    c.save()
TOCITEMS=toc_items({})
toc={}
b,_=build(toc)
ab=set(); 
for it in range(4):
    b2,dropped=build(dict(toc),ab)
    toc={k:v for k,v in b2.toc.items()}
    if not dropped: break
    ab|=set(dropped)
b2,dropped=build(dict(toc),ab)
render(b2,'/home/claude/분별의_시대_본문_재조판.pdf')
print('pages',b2.num,'dropped',dropped)
if os.environ.get('IMGLOG'):
    seen={}
    for n,k,p in IMGLOG: seen[p]=(n,k)
    for p,(n,k) in sorted(seen.items(),key=lambda x:x[1][0]): print(n,k,p)
