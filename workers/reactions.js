// 예장포커스 기사 반응(좋아요·하트 등) 저장소 — Cloudflare Worker + KV
// 배포: Cloudflare 대시보드에서 Worker 를 만들고 이 파일을 붙여넣은 뒤,
//   KV 네임스페이스를 변수 이름 REACTIONS 로 연결한다. (자세한 순서는 workers/README.md)
// 선택: 환경변수 ALLOW_ORIGIN (기본 https://yejangfocus.com)
const KINDS = ['like', 'heart', 'thanks', 'wow', 'sad'];
// 반복 클릭 제한: 같은 접속자(IP)가 같은 기사에 WINDOW 초 안에 LIMIT 번까지만 반응을 바꿀 수 있다.
// (KV 최소 만료 시간이 60초라 WINDOW 는 60 이상이어야 한다.)
const LIMIT = 6;
const WINDOW = 600;

export default {
  async fetch(req, env) {
    const origin = env.ALLOW_ORIGIN || 'https://yejangfocus.com';
    const cors = {
      'Access-Control-Allow-Origin': origin,
      'Access-Control-Allow-Methods': 'GET,POST,OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type',
      'Cache-Control': 'no-store',
    };
    const json = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { ...cors, 'Content-Type': 'application/json' } });
    if (req.method === 'OPTIONS') return new Response(null, { headers: cors });

    const key = (id) => 'r:' + id;
    const read = async (id) => {
      const c = (await env.REACTIONS.get(key(id), 'json')) || {};
      const out = {};
      KINDS.forEach((k) => { out[k] = Math.max(0, c[k] | 0); });
      return out;
    };
    const okId = (id) => typeof id === 'string' && id.length > 0 && id.length <= 200;

    if (req.method === 'GET') {
      const id = new URL(req.url).searchParams.get('id');
      if (!okId(id)) return json({ error: 'bad id' }, 400);
      return json({ counts: await read(id) });
    }
    if (req.method === 'POST') {
      let b;
      try { b = await req.json(); } catch (e) { return json({ error: 'bad json' }, 400); }
      if (!okId(b.id)) return json({ error: 'bad id' }, 400);
      const counts = await read(b.id);

      // 접속자 IP 는 해시로만 쓰고 저장하지 않는다(만료되는 카운터 키에만 흔적이 남는다).
      const ip = req.headers.get('CF-Connecting-IP') || 'unknown';
      const hash = Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(ip + '|' + b.id))))
        .slice(0, 12).map((x) => x.toString(16).padStart(2, '0')).join('');
      const rk = 'rl:' + hash;
      const used = parseInt(await env.REACTIONS.get(rk), 10) || 0;
      if (used >= LIMIT) return json({ error: 'too many', counts }, 429);
      await env.REACTIONS.put(rk, String(used + 1), { expirationTtl: WINDOW });

      if (KINDS.includes(b.remove)) counts[b.remove] = Math.max(0, counts[b.remove] - 1);
      if (KINDS.includes(b.add)) counts[b.add] += 1;
      await env.REACTIONS.put(key(b.id), JSON.stringify(counts));
      return json({ counts });
    }
    return json({ error: 'method' }, 405);
  },
};
