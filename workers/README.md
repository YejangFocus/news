# 기사 반응(좋아요·하트…) 켜는 법

정적 사이트라 숫자를 모아 둘 곳이 필요합니다. 무료 Cloudflare Worker 하나로 충분합니다.

1. Cloudflare → Workers & Pages → **Create Worker** → `reactions.js` 내용을 붙여넣고 Deploy.
2. Storage & Databases → **KV** 에서 네임스페이스를 만들고, Worker 설정 → Bindings → KV 에 변수 이름 `REACTIONS` 로 연결.
3. Worker 주소(예: `https://yf-reactions.xxx.workers.dev`)를 `data/site-config.json` 의 `reactions.endpoint` 에 넣고 올립니다.

비워 두면 버튼은 보이지만 숫자 없이 내 브라우저에만 기록됩니다.
(한 사람이 한 기사에 한 가지 반응. 브라우저 기록 기반이라 완벽한 중복 방지는 아닙니다.)
