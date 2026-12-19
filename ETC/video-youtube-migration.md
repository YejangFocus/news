# 동영상 → 유튜브 이전 작업 안내

## 진행 상황

- [x] 기사 속 동영상 조사: **mp4 19개, 기사 7개, 약 167 MB**
- [x] 링크를 받으면 한 번에 바꿔 주는 스크립트 준비 (`scripts/videos_to_youtube.py`)
- [x] 시험 완료: 19개 모두 유튜브 플레이어로 바뀌고, mp4가 지워지고, 사이트 점검 오류 0건
- [ ] **영상 19개를 예포TV 채널에 업로드 ← 직접 하셔야 할 일**
- [ ] 링크를 받아 기사 교체·mp4 삭제

## 직접 하실 일

1. 아래 19개 영상을 **예포TV 유튜브 채널**에 올립니다.
   - 공개 범위: 채널 목록에 안 보이게 하려면 **"일부 공개"**, 채널에도 보이게 하려면 **"공개"**를 고르세요. 둘 다 기사에서 재생됩니다. ("비공개"는 재생이 안 됩니다.)
   - 업로드 설정에서 **"퍼가기 허용"**을 켜 두세요. 기본값이 켜짐입니다.
2. 각 영상의 링크(예: `https://youtu.be/xxxxxxxxxxx`)를 저에게 보내 주세요. 순서대로 붙여 주시면 됩니다.
   - 일부만 먼저 보내셔도 됩니다. 받은 것부터 바꿉니다.

영상 파일은 GitHub 저장소의 `assets/videos/` 폴더에서 내려받을 수 있습니다.

## 업로드할 영상 목록

| # | 파일 | 크기 | 기사 | 유튜브 링크 |
|---|---|---|---|---|
| 1 | `20261119-chongshin-94th-alumni-01.mp4` | 7.5M | 총신신대원 94회 동창회, 은평교회서 제25회 정기총회 | |
| 2 | `20261121-moseo-church-installation-01.mp4` | 2.3M | 경서노회, 모서교회 최철호 목사 위임식 거행 | |
| 3 | `20261121-moseo-church-installation-02.mp4` | 3.8M | 〃 | |
| 4 | `20261121-moseo-church-installation-03.mp4` | 2.2M | 〃 | |
| 5 | `20261121-moseo-church-installation-04.mp4` | 5.5M | 〃 | |
| 6 | `20261121-moseo-church-installation-05.mp4` | 7.8M | 〃 | |
| 7 | `20261121-moseo-church-installation-06.mp4` | 1.3M | 〃 | |
| 8 | `20261128-logos-choir-praise-festival-video-01.mp4` | 5.0M | 로고스 합창단, 대전서 제2회 찬양축제 열어 | |
| 9 | `20261128-logos-choir-praise-festival-video-02.mp4` | 20M | 〃 | |
| 10 | `20261128-logos-choir-praise-festival-video-03.mp4` | 11M | 〃 | |
| 11 | `20261128-logos-choir-praise-festival-video-04.mp4` | 2.3M | 〃 | |
| 12 | `20261130-ai-ministry-design-seminar-01.mp4` | 3.9M | 교회자립개발원, AI로 2027 목회 설계 세미나 열어 | |
| 13 | `20261130-ai-ministry-design-seminar-02.mp4` | 3.4M | 〃 | |
| 14 | `20261130-ai-ministry-design-seminar-03.mp4` | 9.5M | 〃 | |
| 15 | `20261130-ai-ministry-design-seminar-04.mp4` | 17M | 〃 | |
| 16 | `20261205-seodaejeon-bible-contest-v01.mp4` | 23M | 제60회기 서대전노회 성경고사대회, 공주중앙교회서 열려 | |
| 17 | `20261205-seodaejeon-bible-contest-v02.mp4` | 12M | 〃 | |
| 18 | `daegujung40_choir.mp4` | 19M | 대구중노회, 설립 40주년 감사예배·음악회 | |
| 19 | `daegujung40_praise.mp4` | 14M | 〃 | |

## 링크를 받은 뒤 제가 할 일

1. `data/youtube_videos.json`에 링크 입력
2. `python3 scripts/videos_to_youtube.py --apply` 실행
   - 기사 속 `<video>` 플레이어를 유튜브 플레이어로 교체 (영상 설명 문구는 그대로 둠)
   - 다 바뀐 mp4와 포스터 이미지 삭제
3. 사이트 점검 후 커밋·푸시

## 결과 예상

- 사이트 용량: 약 395 MB → **약 230 MB**
- 동영상 트래픽: 유튜브가 부담하므로 **GitHub 트래픽은 0**
- 앞으로 새 동영상은 처음부터 유튜브에 올리고 링크만 기사에 넣으면 됩니다.
- 참고: git 기록에는 mp4가 남아 저장소(.git) 크기는 줄지 않습니다. Pages 1 GB 한도는 배포 파일 기준이라 그쪽은 줄어듭니다.
