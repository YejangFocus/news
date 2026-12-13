# 예장포커스 (yejangfocus.com)

GitHub Pages 로 배포하는 정적 인터넷 신문입니다. 서버·빌드 도구 없이 HTML/CSS/JS 와 파이썬 스크립트만 씁니다.

## 기사 올리는 법
- **손으로 만든 HTML** 을 `<분류>/<이름>.html` 로 올리거나,
- **Markdown 원고** 를 `원고/<분류>/<이름>.md` 로 올립니다 (양식·서식은 `원고/README.md`).

main 에 올리면 GitHub Actions(`sync-article-index.yml`)가 자동으로 원고 → HTML 변환, 이미지 WebP 변환, 기사 목록(`data/articles.json`),
검색 색인, 카테고리·검색·홈 정적 페이지, 링크 미리보기·구조화 데이터, `sitemap.xml`/`feed.xml`/`news-sitemap.xml` 을 갱신합니다.

## 행사 일정 ↔ 기사 자동 연결
`data/events.json` 의 일정에 `url` 이 비어 있으면, 기사를 올릴 때(동기화 때) `scripts/link_events.py` 가 알아서 이어 줍니다. 홈 '행사·일정'의 행사명이 그 기사로 연결되는 링크가 됩니다.
- **자동**: 기사 제목·요약이 행사명과 충분히 겹치고, 기사 날짜가 행사 7일 전~종료 30일 후일 때 연결합니다. 후보가 애매하면 연결하지 않습니다.
- **확실하게**: 기사 `<head>` 에 `<meta name="yf-event" content="2026-12-13 성탄축하 문화음악회">` (행사 시작일 + 행사명 일부)를 넣으면 반드시 그 일정에 연결됩니다. 마크다운 원고도 같은 줄을 head 에 넣을 수 있는 양식이면 동일합니다.
- 이미 `url` 이 있는 일정은 절대 덮어쓰지 않습니다(손으로 넣은 주소 우선).

## 폴더
| 경로 | 내용 |
|---|---|
| `<분류>/` | 기사 HTML (폴더 이름 = 카테고리). `index.html`·`page/N/` 은 자동 생성 |
| `원고/` | Markdown 원고 |
| `메인화면/` | 매체소개·약관·정정반론 안내·기사 제보 폼 등 고정 페이지 |
| `data/` | `articles.json`(자동), `search-index.json`(자동), `issues.json`·`glossary.json`(편집), `site-config.json`(운영 설정) |
| `assets/js/` | `site.js`(공통 코어), `site-home/-article/-briefing/-hub.js`(페이지별 기능, 필요한 페이지에서만 로드), `lightbox.js`, `search-page.js`, `reader.js`(PWA·통계·구독), `tip-form.js`, `verse.js` |
| `scripts/` | `sync_article_index.py`(동기화), `build_pages.py`(목록·검색·홈), `build_articles.py`(원고→HTML), `optimize_images.py`, `og_card.py`, `check_site.py`(점검) |
| `sw.js`, `manifest.webmanifest` | PWA |

## 운영 설정
`data/site-config.json` 에 방문 통계 ID, 뉴스레터·카카오 채널 주소, 제보 폼 전송 주소, 의견란(giscus) 값을 넣으면 해당 기능이 켜집니다. 비워 두면 꺼진 상태입니다.

## 로컬에서 확인
```bash
python3 scripts/check_site.py          # 깨진 링크·이미지·JSON·alt·중복 id 점검 (PR 에서도 자동 실행)
python3 scripts/sync_article_index.py  # 목록·색인 다시 만들기 (git 이력 전체가 필요: git fetch --unshallow)
python3 -m http.server 8000            # http://localhost:8000
```
모든 기사 맨 위에 반응 버튼(좋아요·하트·감사해요·놀라워요·슬퍼요)이 자동으로 붙습니다. 집계 서버 설정은 `workers/README.md`. 버튼이 빠지는 기사는 `check_site.py` 가 오류로 알려 줍니다.
기사 속보·단독 배지: 기사 `<head>` 에 `<meta name="yf-badge" content="속보">`.
기사를 원래 분류(폴더)에 둔 채 다른 분류 목록에도 싣기: 기사 `<head>` 에 `<meta name="yf-category" content="행사">`. 지금은 '행사' 메뉴가 이 표시로 모읍니다.

## JS 구조
`site.js` 가 `window.YF`(공통 도구)를 만들고, 페이지에 `#tickerBox`(홈) / `#focusHub`·`#issueDetail`(이슈) / `.page`(기사) / `#briefing`(브리핑)가 있을 때
해당 `site-*.js` 를 불러와 `YF.mods[이름](articles)` 로 실행합니다. 새 기능을 나누려면 같은 방식으로 파일을 만들고 `site.js` 의 `wants` 에 조건을 추가하세요.
