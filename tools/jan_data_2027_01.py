"""January 2027 episode data for pins (and posts), read from the approved upload sheets and youtube.json files.

    python3 tools/jan_data_2027_01.py     # writes tools/data_2027_01.json and fetches the approved thumbnails from YouTube
"""
import json, re, sys, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; P = ROOT.parent
sys.path.insert(0, str(P / "youtube-robot")); import youtube as y  # noqa: E402
EPS = [6, 10, 11, 12, 15, 16, 20, 21, 22, 23, 24, 7, 25]
out = {}
for n in EPS:
    folder = next(f for f in (P / "Ready to upload").iterdir() if f.name.startswith(f"Episode {n:02d} "))
    yt = json.loads((folder / "youtube.json").read_text()); up = (folder / "Upload sheet.md").read_text()
    desc = up.split("**Description**")[1].split("```")[1]
    paras = [p.strip() for p in desc.strip().split("\n\n")]
    big = re.search(r"✨ Big idea: (.+)", desc)[1].strip()
    mv = re.search(r"📖 Memory verse: (.+)", desc)[1].strip()
    title = folder.name.split(" – ", 1)[1]
    song = next((v for k, v in yt.items() if "Song" in k), None)
    out[n] = dict(title=title, id=yt["Video.mp4"]["id"], live=yt["Video.mp4"]["goes_live_uk"], song_live=song["goes_live_uk"] if song else None,
                  question=paras[0], story=paras[1], big=big, verse=mv, yt_title=re.search(r"\*\*Title\*\*[^`]*```\n(.+?)\n```", up, re.S)[1])
    r, _ = y.call("GET", f"{y.API}/videos?part=snippet&id={out[n]['id']}")
    th = r["items"][0]["snippet"]["thumbnails"]; best = th.get("maxres") or th.get("standard") or th["high"]
    urllib.request.urlretrieve(best["url"], P / "brand" / "social" / "thumbs-2027-01" / f"ep{n:03d}-thumbnail.jpg")
(ROOT / "tools" / "data_2027_01.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
for n, d in out.items(): print(n, d["title"], d["live"][:16], d["song_live"][:16] if d["song_live"] else None, "|", d["verse"][:70])
