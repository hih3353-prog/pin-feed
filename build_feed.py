# 핀 전용 RSS 피드 생성기. items.json 순서대로(오래된 것 먼저) 피드를 만든다.
import json, html, email.utils, datetime
BASE='https://hih3353-prog.github.io/pin-feed/'
items=json.load(open('items.json',encoding='utf-8'))
out=['<?xml version="1.0" encoding="UTF-8"?>','<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/">','<channel>',
 '<title>하람의 건축물 이야기 — 핀</title>','<link>https://woooram-architect.tistory.com/</link>',
 '<description>집 관리·하자·사전점검 실무 메모</description>','<language>ko</language>']
for it in reversed(items):
    img=BASE+'pins/'+it['img']; link=f"https://woooram-architect.tistory.com/{it['no']}?utm_source=pinterest&utm_medium=social&utm_campaign=rss{it['no']}"
    d=datetime.datetime.fromisoformat(it['date'])
    out+=['<item>',f"<title>{html.escape(it['title'])}</title>",f"<link>{html.escape(link)}</link>",
      f"<guid isPermaLink=\"false\">pin-{it['no']}-{it['img']}</guid>",f"<pubDate>{email.utils.format_datetime(d)}</pubDate>",
      f"<description>{html.escape(it['desc'])}</description>",
      f'<enclosure url="{img}" type="image/jpeg" length="{it.get("len",0)}"/>',f'<media:content url="{img}" medium="image" type="image/jpeg"/>','</item>']
out+=['</channel>','</rss>']
open('feed.xml','w',encoding='utf-8').write('\n'.join(out)+'\n')
print(len(items),'items')
