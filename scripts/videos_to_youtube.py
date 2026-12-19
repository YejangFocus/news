"""기사 속 <video>(assets/videos/*.mp4)를 유튜브 임베드로 바꾼다.

data/youtube_videos.json 에 "파일명.mp4": "유튜브 주소" 를 채운 뒤 실행한다.
  python3 scripts/videos_to_youtube.py           # 바꿀 곳만 보여 준다(파일은 안 바꿈)
  python3 scripts/videos_to_youtube.py --apply   # HTML 을 바꾸고, 다 바뀐 mp4·포스터를 지운다

주소가 비어 있는 영상은 건너뛴다. 그래서 몇 개씩 나눠서 돌려도 된다.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAP = ROOT / "data" / "youtube_videos.json"
VIDEOS = ROOT / "assets" / "videos"
VIDEO_RE = re.compile(r"<video\b[^>]*>.*?</video>", re.S | re.I)
ID_RE = re.compile(r"(?:youtu\.be/|youtube\.com/(?:watch\?(?:.*&)?v=|embed/|shorts/|live/))([A-Za-z0-9_-]{11})")


def youtube_id(url: str) -> str | None:
    url = url.strip()
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", url):
        return url
    m = ID_RE.search(url)
    return m.group(1) if m else None


def embed(vid: str, title: str) -> str:
    title = title.replace('"', "&quot;")
    return (
        '<div style="position:relative;width:100%;aspect-ratio:16/9;background:#000;border-radius:3px;overflow:hidden;">'
        f'<iframe src="https://www.youtube-nocookie.com/embed/{vid}" title="{title}" loading="lazy" '
        'allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" '
        'referrerpolicy="strict-origin-when-cross-origin" allowfullscreen '
        'style="position:absolute;inset:0;width:100%;height:100%;border:0;"></iframe></div>'
    )


def main() -> int:
    apply = "--apply" in sys.argv
    mapping = json.loads(MAP.read_text(encoding="utf-8"))
    ids, bad = {}, []
    for name, url in mapping.items():
        if not url.strip():
            continue
        vid = youtube_id(url)
        (ids.__setitem__(name, vid) if vid else bad.append(f"{name}: {url}"))
    if bad:
        print("유튜브 주소로 읽을 수 없음:\n  " + "\n  ".join(bad))
        return 1

    done, still_used = set(), set()
    for html in sorted(ROOT.rglob("*.html")):
        if ".git" in html.parts:
            continue
        text = html.read_text(encoding="utf-8")
        changed = 0

        def repl(m: re.Match) -> str:
            nonlocal changed
            block = m.group(0)
            hit = re.search(r"assets/videos/([^\"'#?\s]+\.mp4)", block)
            if not hit:
                return block
            name = hit.group(1)
            if name not in ids:
                still_used.add(name)
                return block
            t = re.search(r'(?:title|aria-label)="([^"]*)"', block)
            changed += 1
            done.add(name)
            return embed(ids[name], t.group(1) if t else "예장포커스 영상")

        new = VIDEO_RE.sub(repl, text)
        if changed:
            print(f"{html.relative_to(ROOT)}: 영상 {changed}개")
            if apply:
                html.write_text(new, encoding="utf-8")

    removable = sorted(done - still_used)
    if apply:
        for name in removable:
            (VIDEOS / name).unlink(missing_ok=True)
            (VIDEOS / name.replace(".mp4", "-poster.jpg")).unlink(missing_ok=True)
        print(f"mp4 {len(removable)}개 삭제")
    else:
        print(f"(미리보기) 바꿀 영상 {len(done)}개. 실제로 바꾸려면 --apply")
    left = [n for n, u in mapping.items() if not u.strip()]
    if left:
        print(f"주소가 비어 남은 영상 {len(left)}개")
    return 0


if __name__ == "__main__":
    sys.exit(main())
