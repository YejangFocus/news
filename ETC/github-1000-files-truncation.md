# GitHub "1,000개 파일로 잘림" 메시지 대처법

## 결론: 고장이 아니며, 당장 고칠 필요는 없습니다

> Sorry, we had to truncate this directory to 1,000 files. 123 entries were omitted from the list.

- 이 문구는 **GitHub 웹 화면에서 폴더 목록을 보여줄 때만 걸리는 표시 제한**입니다. 한 폴더에 1,000개가 넘으면 웹에서 나머지를 안 보여줄 뿐입니다.
- 파일은 **하나도 지워지지 않았습니다.** 저장소에는 그대로 있고, git 동작·GitHub Pages 배포·사이트 이미지 표시 모두 정상입니다.
- 현재 `assets/images/` 에는 **1,123개**가 있습니다 (webp 858 · jpg 214 · png 50 · 기타 1). 1,123 − 1,000 = 123개가 목록에서 빠진 것입니다.

## 생기는 불편

| 항목 | 영향 |
|---|---|
| 사이트(yejangfocus.com) 이미지 | 없음 |
| 배포·워크플로 | 없음 |
| GitHub 웹에서 폴더 목록 보기 | 뒤쪽 123개가 목록에 안 보임 |
| 특정 파일 찾기 | 웹 목록에선 안 보여도 아래 방법으로 열람 가능 |

## 안 보이는 파일을 웹에서 보는 방법

1. 저장소 화면에서 키보드 **`t`** 를 눌러 파일 찾기(Go to file) → 파일명 일부 입력
2. 주소창에 직접 입력: `https://github.com/yejangfocus/news/blob/main/assets/images/<파일명>`
3. 로컬/Codespaces 에서는 제한 없음 (`ls assets/images`)

## 근본적으로 정리하고 싶다면 (선택)

이미지를 하위 폴더로 나누면 메시지가 사라집니다. 예: 연·월별 `assets/images/2026/12/…` 또는 해시 앞 두 글자별 `assets/images/0a/…`.

다만 비용이 큽니다.

- 이미지를 참조하는 **HTML 97개**의 경로를 모두 바꿔야 함
- `scripts/extract_inline_images.py`, `optimize_images.py`, `build_pages.py`, `site-home.js`, `search-page.js`, `sync-article-index.yml` 수정 필요
- 이미 공유된 기사의 미리보기(og:image) 주소가 바뀌어 카카오톡·SNS 캐시가 깨질 수 있음

**추천: 지금은 그대로 두세요.** 표시만 잘릴 뿐 실제 문제는 없습니다.

## 오히려 지켜볼 것: 저장소 용량

- `assets/images/` 201 MB, `.git` 전체 384 MB
- GitHub Pages 권장 한도는 **1 GB**. 지금 속도라면 언젠가 닿을 수 있음
- 원본 jpg/png 를 webp 로 바꾼 뒤에도 둘 다 보관 중(jpg 214개 + png 50개) → 원본은 별도 보관소로 옮기는 방안을 나중에 검토할 만함

원하시면 (1) 폴더 분할 작업 또는 (2) 용량 줄이기 작업을 진행해 드릴 수 있습니다.
