# 일정 시트를 읽어 대문 아래 그림(panel.png: 다음 방송 · 공지 · 이번 주 일정)을 만든다.
# GitHub Actions가 30분마다 돌린다. 직접 돌릴 때: python tools/panel.py
import csv, io, os, sys, datetime, urllib.request, urllib.parse
from PIL import Image, ImageDraw, ImageFont

SHEET = '1OrpzEQEjmTIIxu2p2vmrU8pX8ArDchrims5mYyd9X-Y'
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'panel.png')
KST = datetime.timezone(datetime.timedelta(hours=9))
W, H = 834, 344
BG, CARD, INK, SUB, LINE = '#fbf3e8', '#fffdf6', '#3a2d4e', '#9b8fa8', '#eadfd2'
PINK, PINKBG = '#e8588c', '#fff0f5'
DAYS = '월화수목금토일'


def font(name, size):
    return ImageFont.truetype(os.path.join(HERE, 'fonts', name), size)


F11, F11B, F14, F22B = font('Galmuri11.ttf', 12), font('Galmuri11-Bold.ttf', 12), font('Galmuri14.ttf', 14), font('Galmuri11-Bold.ttf', 24)


def tab(name):
    url = 'https://docs.google.com/spreadsheets/d/%s/gviz/tq?%s' % (
        SHEET, urllib.parse.urlencode({'tqx': 'out:csv', 'headers': 1, 'sheet': name}))
    with urllib.request.urlopen(url, timeout=30) as r:
        rows = list(csv.reader(io.StringIO(r.read().decode('utf-8'))))
    return rows[0], rows[1:]


def day(s):
    s = (s or '').strip().replace('.', '-').replace('/', '-').rstrip('-')
    try:
        p = [int(x) for x in s.split('-')]
        return datetime.date(p[0], p[1], p[2])
    except Exception:
        return None


def fit(d, text, f, w):
    if d.textlength(text, font=f) <= w:
        return text
    while text and d.textlength(text + '…', font=f) > w:
        text = text[:-1]
    return text + '…'


def wrap(d, text, f, w, lines):
    out, cur = [], ''
    for ch in text:
        if d.textlength(cur + ch, font=f) > w:
            out.append(cur)
            cur = ch.lstrip()
            if len(out) == lines:
                break
        else:
            cur += ch
    if len(out) < lines and cur:
        out.append(cur)
    elif len(out) == lines and cur:
        out[-1] = fit(d, out[-1] + cur, f, w)
    return out


def card(d, x0, y0, x1, y1, label):
    d.rounded_rectangle((x0 + 3, y0 + 3, x1 + 3, y1 + 3), 6, fill='#e6d9cb')
    d.rounded_rectangle((x0, y0, x1, y1), 6, fill=CARD, outline=INK, width=2)
    tw = int(d.textlength(label, font=F11B))
    d.rounded_rectangle((x0 + 10, y0 - 9, x0 + 10 + tw + 16, y0 + 9), 4, fill=INK)
    d.text((x0 + 18, y0 - 6), label, font=F11B, fill='#fff6e8')


def main():
    today = datetime.datetime.now(KST).date()
    if len(sys.argv) > 1:
        today = day(sys.argv[1])
    _, rows = tab('웹냥이')
    sched = {}
    for r in rows:
        r = r + [''] * 4
        dt = day(r[0])
        if dt and r[2].strip() and '숨' not in r[3]:
            sched.setdefault(dt, []).append((r[1].strip(), r[2].strip()))
    head, rows = tab('공지')
    notice = []
    if '주소' in head or '링크' in head:
        for r in rows:
            r = r + [''] * 3
            dt = day(r[0])
            if dt and r[1].strip():
                notice.append((dt, r[1].strip()))
    notice.sort(key=lambda n: n[0], reverse=True)
    live = False
    try:
        for r in tab('설정')[1]:
            if r and r[0].strip() == '방송 중' and len(r) > 1 and r[1].strip() == '켜짐':
                live = True
    except Exception:
        pass

    im = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(im)
    d.fontmode = '1'

    # 다음 방송
    card(d, 12, 20, 250, 122, '다음 방송')
    nxt = None
    for dt in sorted(sched):
        if dt >= today:
            nxt = (dt, sched[dt][0])
            break
    if live:
        d.text((26, 40), '방송 중!', font=F22B, fill=PINK)
        d.text((26, 74), '지금 치지직에서 만나요', font=F14, fill=INK)
    elif nxt:
        dt, (tm, title) = nxt
        left = (dt - today).days
        d.text((26, 40), '오늘!' if left == 0 else 'D-%d' % left, font=F22B, fill=PINK)
        d.text((26, 72), '%d.%d (%s) %s' % (dt.month, dt.day, DAYS[dt.weekday()], tm), font=F11B, fill=INK)
        for i, ln in enumerate(wrap(d, title, F11, 208, 2)):
            d.text((26, 90 + i * 15), ln, font=F11, fill=SUB)
    else:
        d.text((26, 40), '준비 중', font=F22B, fill=PINK)
        d.text((26, 76), '곧 일정이 올라와요', font=F14, fill=SUB)

    # 공지
    card(d, 12, 144, 250, 330, '공지')
    y = 162
    for dt, title in notice[:3]:
        lines = wrap(d, title, F11, 196, 2)
        h = 22 + len(lines) * 15
        d.rounded_rectangle((24, y, 238, y + h), 4, fill='#ffffff', outline=LINE, width=2)
        d.text((32, y + 5), dt.strftime('%Y-%m-%d'), font=F11, fill=SUB)
        for i, ln in enumerate(lines):
            d.text((32, y + 20 + i * 15), ln, font=F11, fill=INK)
        y += h + 6
    if not notice:
        d.text((28, 166), '아직 공지가 없어요', font=F14, fill=SUB)

    # 이번 주 일정
    card(d, 264, 20, 820, 330, '이번 주 일정')
    mon = today - datetime.timedelta(days=today.weekday())
    sun = mon + datetime.timedelta(days=6)
    d.text((280, 38), '%d.%d ~ %d.%d' % (mon.month, mon.day, sun.month, sun.day), font=F14, fill=INK)
    for i in range(7):
        dt = mon + datetime.timedelta(days=i)
        y0 = 62 + i * 37
        on = dt == today
        d.rounded_rectangle((278, y0, 806, y0 + 31), 4, fill=PINKBG if on else '#ffffff', outline=PINK if on else LINE, width=2)
        d.text((290, y0 + 9), DAYS[i], font=F11B, fill=PINK if on else INK)
        d.text((308, y0 + 9), '%d.%d' % (dt.month, dt.day), font=F11, fill=SUB)
        ev = sched.get(dt)
        if ev:
            tm, title = ev[0]
            if len(ev) > 1:
                title += '  외 %d개' % (len(ev) - 1)
            d.text((356, y0 + 9), tm, font=F11B, fill=INK)
            d.text((402, y0 + 9), fit(d, title, F11, 392), font=F11, fill=INK)
        else:
            d.text((356, y0 + 9), '방송 소식 없음', font=F11, fill='#b9aebf')
    im.save(OUT)



def debut():
    # 맨 위 띠(debut.png): 데뷔 날짜와 남은 날
    today = datetime.datetime.now(KST).date()
    if len(sys.argv) > 1:
        today = day(sys.argv[1])
    dd = datetime.date(2027, 2, 6)
    left = (dd - today).days
    im = Image.new('RGB', (W, 64), '#1e1a34')
    d = ImageDraw.Draw(im)
    d.fontmode = '1'
    d.rounded_rectangle((12, 8, W - 13, 55), 10, fill='#2b2647', outline='#c9b3ff', width=2)
    if left > 0:
        tag, note = 'D-%d' % left, '2027. 2. 6 (토) 오후 7시 · 치지직'
    elif left == 0:
        tag, note = '오늘!', '오늘 오후 7시 · 치지직에서 만나요'
    else:
        tag, note = '데뷔 완료', '치지직에서 만나요'
    t1 = '뮤리꽁 데뷔'
    w1, w2, w3 = d.textlength(t1, font=F22B), d.textlength(tag, font=F22B), d.textlength(note, font=F14)
    x = (W - (w1 + 16 + w2 + 20 + w3)) // 2
    d.text((x, 19), t1, font=F22B, fill='#e9dcff')
    d.text((x + w1 + 16, 19), tag, font=F22B, fill='#ff9ec4')
    d.text((x + w1 + 16 + w2 + 20, 26), note, font=F14, fill='#efeaff')
    for sx in (30, W - 44):
        d.rectangle((sx + 5, 24, sx + 8, 39), fill='#ffe08a')
        d.rectangle((sx, 29, sx + 13, 34), fill='#ffe08a')
        d.rectangle((sx + 3, 27, sx + 10, 36), fill='#ffe08a')
    im.save(os.path.join(HERE, '..', 'debut.png'))


main()
debut()
