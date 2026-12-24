# pin-feed
하람의 건축물 이야기 핀터레스트 RSS 자동 게시용 피드. 피드: https://hih3353-prog.github.io/pin-feed/feed.xml
새 핀: pins/에 1000×1500 jpg 추가 → items.json에 항목 추가 → `python3 build_feed.py`

자동: `.github/workflows/daily.yml`이 매일 10:00(KST) `auto.py`를 돌려 블로그 RSS의 새 글(2026-12-24 이후 발행)마다 세로 핀을 만들고 피드에 추가한다. 하루 최대 2개.
