// 예장포커스 기사 반응(좋아요·하트 등) 저장소 — Cloudflare Worker + KV
// 배포: Cloudflare 대시보드에서 Worker 를 만들고 이 파일을 붙여넣은 뒤,
//   KV 네임스페이스를 변수 이름 REACTIONS 로 연결한다. (자세한 순서는 workers/README.md)
// 선택: 환경변수 ALLOW_ORIGIN (기본 https://yejangfocus.com)
const KINDS = ['like', 'heart', 'thanks', 'wow', 'sad'];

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
      if (KINDS.includes(b.remove)) counts[b.remove] = Math.max(0, counts[b.remove] - 1);
      if (KINDS.includes(b.add)) counts[b.add] += 1;
      await env.REACTIONS.put(key(b.id), JSON.stringify(counts));
      return json({ counts });
    }
    return json({ error: 'method' }, 405);
  },
};
