#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""행사·일정(data/events.json)에 관련 기사 주소(url)를 자동으로 이어 준다.

sync_article_index.py 가 기사 목록을 만든 직후 호출한다(기사를 올릴 때마다 자동 실행).
규칙
  1. url 이 이미 있는 일정은 손대지 않는다(손으로 넣은 주소가 항상 우선).
  2. 기사 <head> 에 <meta name="yf-event" content="2026-12-13 행사명 일부"> 가 있으면 그 일정에 확실히 연결한다.
     (날짜 + 행사명 일부. 날짜만 적어도 그날 일정이 하나뿐이면 연결된다.)
  3. 표시가 없으면 제목 유사도로 짝을 찾는다: 기사 제목·요약과 행사명이 충분히 겹치고,
     기사 날짜가 행사 시작 7일 전 ~ 종료 후 30일 사이일 때만 연결한다.
     같은 점수로 여러 기사가 겹치면 모호하므로 연결하지 않는다(오연결보다 미연결이 낫다).
연결된 주소는 events.json 에 저장되어 다음번에도 유지된다.
"""
import json
import re
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVENTS = ROOT / "data" / "events.json"

BEFORE_DAYS = 7     # 행사 시작 며칠 전 기사(예고 기사)부터 연결할지
AFTER_DAYS = 30     # 행사 종료 며칠 뒤 기사(결과 기사)까지 연결할지
MIN_SHARED = 4      # 겹치는 글자쌍 최소 개수
MIN_RATIO = 0.6     # 행사명 글자쌍 중 기사에도 있는 비율
# 행사명마다 붙는 흔한 말은 유사도에서 뺀다
GENERIC = ("제", "회", "개최", "정기", "임시", "총회", "전체", "회의", "위원회", "세미나", "예배", "대회", "행사")


def _date(s):
    return datetime.strptime(s, "%Y-%m-%d").date()


def _bigrams(text):
    """띄어쓰기 단위로 글자쌍을 뽑는다(단어 경계를 넘는 쌍은 만들지 않아 조사·띄어쓰기 차이에 덜 흔들린다)."""
    text = re.sub(r"[\(（\[].*?[\)）\]]", " ", text)           # 괄호 속 시간·부연 제거
    out = set()
    for w in re.sub(r"[^0-9A-Za-z가-힣]+", " ", text).split():
        if w in GENERIC:
            continue
        out |= {w[i:i + 2] for i in range(len(w) - 1)}
    return out


def _norm_url(u):
    return re.sub(r"\.html$", "", u or "")


def explicit_marks(article_html_by_url):
    """{기사 url: [(날짜, 행사명 일부), ...]} — 기사 <head> 의 yf-event 표시."""
    out = {}
    for url, html in article_html_by_url.items():
        for m in re.finditer(r'<meta\s+name=["\']yf-event["\']\s+content=(["\'])(.*?)\1', html, re.S | re.I):
            val = m.group(2).strip()
            d = re.match(r"(\d{4}-\d{2}-\d{2})\s*(.*)$", val, re.S)
            if d:
                out.setdefault(url, []).append((d.group(1), d.group(2).strip()))
    return out


def match(events, articles, marks=None):
    """url 이 없는 일정에 기사를 이어 주고, 연결한 목록 [(일정, 기사)] 을 돌려준다(events 를 직접 수정)."""
    marks = marks or {}
    linked = []
    used = {_norm_url(e["url"]) for e in events if e.get("url")}   # 이미 다른 일정에 쓰인 기사는 자동 매칭에서 제외

    # 2) 명시 표시
    for url, items in marks.items():
        for d, name in items:
            cands = [e for e in events if e.get("date") == d and not e.get("url")
                     and (not name or name in e["title"])]
            if len(cands) == 1:
                cands[0]["url"] = url
                used.add(_norm_url(url))
                linked.append((cands[0], url))

    # 3) 제목 유사도
    scored = []
    for e in events:
        if e.get("url"):
            continue
        try:
            start, end = _date(e["date"]), _date(e.get("end") or e["date"])
        except (KeyError, ValueError):
            continue
        eb = _bigrams(e["title"])
        if len(eb) < MIN_SHARED:
            continue
        for a in articles:
            if _norm_url(a["url"]) in used:
                continue
            try:
                ad = _date(a["date"])
            except (KeyError, ValueError):
                continue
            if not (start - timedelta(days=BEFORE_DAYS) <= ad <= max(start, end) + timedelta(days=AFTER_DAYS)):
                continue
            shared = len(eb & _bigrams(a["title"] + " " + a.get("desc", "")))
            if shared >= MIN_SHARED and shared / len(eb) >= MIN_RATIO:
                scored.append((shared / len(eb), shared, e, a))

    scored.sort(key=lambda x: (-x[0], -x[1]))
    taken_events, taken_articles = set(), set()
    for ratio, shared, e, a in scored:
        if id(e) in taken_events or _norm_url(a["url"]) in taken_articles:
            continue
        # 같은 일정에 거의 같은 점수의 다른 기사가 있으면 모호 → 건너뜀
        rivals = [s for s in scored if s[2] is e and s[3] is not a and s[0] >= ratio - 0.05]
        if rivals:
            continue
        e["url"] = a["url"]
        taken_events.add(id(e))
        taken_articles.add(_norm_url(a["url"]))
        linked.append((e, a["url"]))
    return linked


def link(articles, article_html_by_url=None, write=True):
    data = json.loads(EVENTS.read_text(encoding="utf-8"))
    linked = match(data["events"], articles, explicit_marks(article_html_by_url or {}))
    if linked and write:
        data["events"].sort(key=lambda e: e["date"], reverse=True)
        lines = ",\n".join("    " + json.dumps(e, ensure_ascii=False) for e in data["events"])
        EVENTS.write_text('{\n  "_설명": ' + json.dumps(data.get("_설명", ""), ensure_ascii=False)
                          + ',\n  "events": [\n' + lines + "\n  ]\n}\n", encoding="utf-8")
    return linked


if __name__ == "__main__":
    arts = json.loads((ROOT / "data" / "articles.json").read_text(encoding="utf-8"))
    for e, u in link(arts, write=False):
        print(f"{e['date']} {e['title'][:30]}  →  {u}")
