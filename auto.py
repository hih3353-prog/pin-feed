# 블로그 RSS에서 새 글을 찾아 세로 핀 이미지를 만들고 items.json에 추가한다.
# 하루 실행당 최대 MAX개. START 이전에 발행된 글은 건너뛴다(옛 글은 손으로 고른다).
import json, re, html, io, os, sys, urllib.request, urllib.parse, email.utils, datetime
from PIL import Image, ImageDraw, ImageFont
RSS = 'https://woooram-architect.tistory.com/rss'
START = datetime.datetime(2026, 12, 24, tzinfo=datetime.timezone(datetime.timedelta(hours=9)))
MAX = 2
FD = '/usr/share/fonts/opentype/noto/'
S, G, GB = FD + 'NotoSerifCJK-Bold.ttc', FD + 'NotoSansCJK-Regular.ttc', FD + 'NotoSansCJK-Bold.ttc'
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Safari/537.36'}

def f(p, s): return ImageFont.truetype(p, s, index=1)
def get(url):
    import time
    for n in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
        except Exception as e:
            print('retry', n, url[:60], e); time.sleep(10)
    raise SystemExit('fetch failed: ' + url[:80])

def wrap(d, text, font, width, maxl):
    lines, cur = [], ''
    for w in text.split(' '):
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) <= width: cur = t; continue
        if cur: lines.append(cur)
        cur = w
        while d.textlength(cur, font=font) > width:  # 한 단어가 너무 길면 글자 단위로 자름
            i = len(cur)
            while d.textlength(cur[:i], font=font) > width: i -= 1
            lines.append(cur[:i]); cur = cur[i:]
    if cur: lines.append(cur)
    if len(lines) > maxl:
        lines = lines[:maxl]; lines[-1] = lines[-1].rstrip()[:-1] + '…'
    return lines

def make_pin(photo, kicker, main, sub, out):
    W, H = 1000, 1500; im = Image.new('RGB', (W, H), '#111111')
    ph = Image.open(io.BytesIO(photo)).convert('RGB'); pw, phh = ph.size
    tmp = ImageDraw.Draw(Image.new('RGB',(10,10))); size = 76; fm = f(S, size); ls = wrap(tmp, main, fm, 860, 3)
    th = 960 if len(ls) <= 2 else 880; r = max(W / pw, th / phh); ph = ph.resize((int(pw * r) + 1, int(phh * r) + 1), Image.LANCZOS)
    x = (ph.width - W) // 2; y = (ph.height - th) // 2; im.paste(ph.crop((x, y, x + W, y + th)), (0, 0))
    d = ImageDraw.Draw(im)
    ky = th + 50
    d.rectangle((70, ky + 4, 78, ky + 42), fill='#ffd43b'); d.text((92, ky), kicker, font=f(GB, 34), fill='#ffd43b')
    yy = ky + 60
    for ln in ls: d.text((70, yy), ln, font=fm, fill='#ffffff'); yy += int(size * 1.32)
    for ln in wrap(d, sub, f(G, 30), 860, 2): d.text((70, yy + 12), ln, font=f(G, 30), fill='#bbbbbb'); yy += 42
    d.line((70, 1420, 930, 1420), fill='#333333', width=2)
    d.text((70, 1436), '하람의 건축물 이야기', font=f(GB, 28), fill='#ffffff')
    d.text((930, 1436), 'woooram-architect.tistory.com', font=f(G, 26), fill='#888888', anchor='ra')
    im.save(out, quality=88)

def main():
    items = json.load(open('items.json', encoding='utf-8'))
    have = {i['no'] for i in items}
    rss = get(RSS).decode('utf-8')
    added = 0
    for it in reversed(rss.split('<item>')[1:]):  # 오래된 것부터
        link = re.search(r'<link>(.*?)</link>', it).group(1); no = link.rstrip('/').rsplit('/', 1)[1]
        if no in have or not no.isdigit(): continue
        pub = email.utils.parsedate_to_datetime(re.search(r'<pubDate>(.*?)</pubDate>', it).group(1))
        if pub < START: continue
        title = html.unescape(html.unescape(re.search(r'<title>(.*?)</title>', it).group(1)))
        cat = re.search(r'<category>(.*?)</category>', it); kicker = html.unescape(cat.group(1)) if cat else '집 관리'
        page = get(link).decode('utf-8', 'ignore')
        og = re.search(r'<meta property="og:image" content="([^"]*)"', page)
        de = re.search(r'<meta property="og:description" content="([^"]*)"', page)
        if not og: continue
        img = html.unescape(og.group(1)); q = urllib.parse.parse_qs(urllib.parse.urlparse(img).query)
        if 'fname' in q: img = q['fname'][0]
        mainp, _, subp = title.partition('—')
        out = f'pins/pin_{no}.jpg'; make_pin(get(img), kicker, mainp.strip(), subp.strip(), out)
        desc = html.unescape(de.group(1)).strip()[:300] if de else title
        items.append(dict(no=no, img=f'pin_{no}.jpg', title=title, desc=desc, date=pub.isoformat(), len=os.path.getsize(out)))
        added += 1; print('added', no, title)
        if added >= MAX: break
    json.dump(items, open('items.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('new', added)

if __name__ == '__main__': main()
