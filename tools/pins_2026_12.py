"""December 2026 Pinterest pins: 18 pins (a story pin and a memory-verse pin per episode) as Pinterest's bulk-upload CSV,
plus a readable approval sheet from the same list. Pictures: docs/media/2026-12/pins/ (brand/social/src/build_pins_2026_12.py).

    python3 tools/pins_2026_12.py     # writes business/social-posts/2026-12 Pinterest pins.csv and the sheet

Pinterest CSV columns (help.pinterest.com, "Bulk upload Pins"): Title (max 100), Media URL, Pinterest board, Thumbnail (blank
for images), Description (max 500), Link, Publish date (UTC, 2026-12-04T15:00:00; blank = straight away), Keywords.
"""
import csv, sys
from pathlib import Path
from plan_2026_12 import EP, url

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "brand" / "social" / "src"))
from build_pins_2026_12 import EP as PINS  # noqa: E402
from build_packs_2026_12 import EP as CARDS  # noqa: E402

BASE = "https://sparrowstreetstories.com/media/2026-12/pins/"
OUT = ROOT.parent / "business" / "social-posts"
# episode: (release day, song day) in December. Episodes go public at 14:00 UK (= UTC in December).
DAYS = {27: (1, 2), 2: (4, 6), 28: (8, 9), 29: (11, 13), 3: (15, 16), 4: (18, 19), 30: (22, 24), 5: (25, 28), 31: (29, 31)}
TODAY = 2  # pins dated today or earlier go up straight away


def when(day, hour):
    return "" if day <= TODAY else f"2026-12-{day:02d}T{hour}:00:00"


def pins():
    rows = []
    for n, (rel, songday) in DAYS.items():
        title, _, hook, big, verse, ref, src, _ = EP[n]
        ep = f"ep{n:03d}"
        passage = PINS[ep][1]
        xmas = n != 31
        note = CARDS[ep][4]
        src_label = "paraphrase" if src == "paraphrase" else src
        rows.append({
            "Title": f"{title}: {'Christmas ' if xmas else ''}Bible Story for Kids ({passage})",
            "Media URL": BASE + f"{ep}-story-pin.jpg",
            "Pinterest board": "Christmas Bible Stories for Kids" if xmas else "Bible Stories for Kids",
            "Thumbnail": "",
            "Description": f"{hook} {big} An animated {'Christmas ' if xmas else ''}Bible story for children aged 3 to 6 ({passage}), with a memory-verse song. Free to watch on YouTube.",
            "Link": url(n),
            "Publish date": when(rel, 15),
            "Keywords": ", ".join(["Christmas Bible story for kids" if xmas else "Bible story for kids", "Sunday school", "preschool Bible lesson", "animated Bible stories", passage.split(":")[0]]),
        })
        rows.append({
            "Title": f"{'Christmas ' if xmas else ''}Memory Verse for Kids: {ref}",
            "Media URL": BASE + f"{ep}-verse-pin.jpg",
            "Pinterest board": "Bible Memory Verses for Kids",
            "Thumbnail": "",
            "Description": f"{verse} {ref} ({src_label}). A {'Christmas ' if xmas else ''}memory verse for little ones, sung in Sparrow Street Episode {n}, \"{title}\". {note} Watch the episode and learn the song free on YouTube.",
            "Link": f"https://www.youtube.com/watch?v={EP[n][1]}",  # Pinterest skips a 2nd pin with the same link in one upload
            "Publish date": when(songday, 17),
            "Keywords": ", ".join(["memory verse for kids", "Bible verses for preschoolers", "Sunday school", ref]),
        })
    return rows


if __name__ == "__main__":
    rows = pins()
    for r in rows:
        assert len(r["Title"]) <= 100 and len(r["Description"]) <= 500, r["Title"]
    with open(OUT / "2026-12 Pinterest pins.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    lines = ["# Pinterest pins for December 2026 · for Peter's approval", "",
             f"{len(rows)} pins: a story pin and a memory-verse pin for each episode. Each links to the episode on YouTube and is dated to go up after that episode is public (story pins at 15:00 on release day, verse pins at 17:00 on the song day). Pins marked \"straight away\" go up when you upload the file. Nothing is online until you approve.", ""]
    for r in rows:
        d = r["Publish date"]
        lines += [f"## {r['Title']}", f"- **When:** {d[8:10].lstrip('0') + ' Dec, ' + d[11:16] if d else 'straight away'}  ·  **Board:** {r['Pinterest board']}",
                  f"- **Picture:** pins/{r['Media URL'].rsplit('/', 1)[1]}  ·  **Link:** {r['Link']}", "", r["Description"], ""]
    (OUT / "2026-12 Pinterest pins (for approval).md").write_text("\n".join(lines))
    print(len(rows), "pins", max(len(r["Description"]) for r in rows), "max description chars", max(len(r["Title"]) for r in rows), "max title")
