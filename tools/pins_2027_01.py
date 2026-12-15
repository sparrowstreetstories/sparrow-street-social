"""January 2027 Pinterest pins: 26 episode pins (a story pin and a memory-verse pin for each January episode) and the 4 music
pins, as Pinterest's bulk-upload CSV plus a readable sheet from the same list. Pictures: docs/media/2027-01/pins/
(brand/social/src/build_pins_2027_01.py). Episode data: tools/data_2027_01.json (tools/jan_data_2027_01.py).

    python3 tools/pins_2027_01.py     # writes business/social-posts/2027-01 Pinterest pins.csv and the sheet

Every pin has its own link (Pinterest silently skips a second pin with the same link in one upload). Times are UTC (= UK in winter).
"""
import csv, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "brand" / "social" / "src"))
from build_pins_2027_01 import EP as PINS  # noqa: E402

D = {int(k): v for k, v in json.loads((ROOT / "tools" / "data_2027_01.json").read_text()).items()}
BASE = "https://sparrowstreetstories.com/media/2027-01/pins/"
OUT = ROOT.parent / "business" / "social-posts"
# Our own short hooks, from each approved episode description (He/His for God, as in our own text)
HOOK = {
    6: "Ezra can't reach the big climbing tower, and he thinks he'll be small for ever. Nana tells how Jesus was once a little boy too, who listened and asked questions in the temple.",
    10: "Ezra finds Hana's best marble… and keeps it. Then his tummy feels very heavy. Nana tells about Zacchaeus, who climbed a tree to see Jesus, and how Jesus helped him make things right.",
    11: "Hana is humming so loudly that she doesn't hear her mum calling. Three times! Nana tells about the boy Samuel, who heard his name called three times in the night.",
    12: "The cardboard train tips over, and Ezra says, \"You're not my friend any more!\" Nana tells about Ruth, who stayed with Naomi even when things were hard.",
    15: "On market day, Ezra can't see Nana anywhere, but he remembers what to do: stop, stay and say. Then Nana tells the story Jesus told about a shepherd who looked for his lost sheep.",
    16: "Every time Hana starts to tell, Ezra talks over her. Nana tells about Bartimaeus, who called and called until Jesus stopped.",
    20: "At tidy-up time, Ezra and Hana both say, \"It's not MY job!\" Nana tells how Jesus picked up a towel and washed His friends' feet.",
    21: "It's Hana's first swimming lesson, and she's hiding under the table. Nana tells about David, a shepherd boy who wasn't on his own: God was with him.",
    22: "When Nana says thank you to God for the soup, Ezra goes very pink in front of his friend. Nana tells about Daniel, who prayed at his open window every day.",
    23: "When Nana calls her in before the rain, Hana runs the other way. Nana tells about Jonah, a big storm, a huge fish… and a second chance.",
    24: "Hana tries to help with her baby cousin, but she goes too fast. Nana tells about baby Moses and his big sister Miriam, who watched and was brave when it mattered.",
    7: "Ezra pinky-promises to help Hana… then runs off to jump in puddles. Nana tells how God kept Noah's family safe in the ark, and how He keeps His promises.",
    25: "Ezra wants to tell his friend Jay about Jesus, but his words get stuck. Nana tells how God sent His Holy Spirit, and scared Peter spoke bravely.",
}
BIG = {6: "Growing takes time. Jesus grew step by step too.", 10: "Jesus loves us, and He helps us make things right.", 11: "We can listen to God, and to the people who love us.",
       12: "Good friends stay kind, even when things are hard.", 15: "Jesus, our Good Shepherd, always looks for us.", 16: "Jesus hears us when we call to Him.",
       20: "Jesus showed us how to help and serve others.", 21: "When we feel small, God is with us and helps us be brave.", 22: "We can talk to God anytime, anywhere, and He always hears.",
       23: "Listening the first time is best. And God gives second chances.", 24: "God cares for families, and we can help care for ours.",
       7: "God always keeps His promises, and we can keep ours.", 25: "God gives His Holy Spirit to help us be brave and tell others about Jesus."}
SRC = {"World English Bible (British Edition)": "World English Bible, British Edition", "World English Bible (British Edition), part of the verse": "World English Bible, British Edition, part of the verse",
       "World English Bible (British Edition), the first part of the verse": "World English Bible, British Edition, the first part of the verse"}
MUSIC = [  # file, title, description, link, date (UTC), board
    ("music-car-pin.jpg", "Christmas Songs for the Car: Bible Songs for Kids", "Somewhere to drive this Christmas? \"Christmas on Sparrow Street\" is nine gentle Bible songs for ages 3 to 6. Play them in order and you'll hear the Christmas story, from Zechariah's surprise to the journey to Egypt. On Spotify, Apple Music, YouTube Music and Deezer. Our songs are made with AI music tools, from our own lyrics.", "https://sparrowstreetstories.com/listen?pin=car", "2026-12-17T19:00:00", "Christmas Bible Stories for Kids"),
    ("music-dont-be-afraid-pin.jpg", "\"Don't Be Afraid!\" Christmas Song for Kids (Luke 2:10)", "\"Don't be afraid, for behold, I bring you good news of great joy which will be to all the people.\" Luke 2:10 (World English Bible, British Edition, part of the verse). Crouch down small for the dark hills, then jump up when the light comes! From \"Christmas on Sparrow Street\". Our songs are made with AI music tools, from our own lyrics.", "https://sparrowstreetstories.com/listen?pin=afraid", "2026-12-23T19:00:00", "Christmas Bible Stories for Kids"),
    ("music-safe-pin.jpg", "\"Safe in His Hands\": a Travelling Song for Kids (Psalm 121:8)", "\"The LORD will keep your going out and your coming in\". Psalm 121:8 (World English Bible, British Edition, part of the verse). March out on \"going out\", then turn and march back on \"coming in\". A song for journeys home after Christmas. Our songs are made with AI music tools, from our own lyrics.", "https://sparrowstreetstories.com/listen?pin=safe", "2026-12-30T19:00:00", "Bible Memory Verses for Kids"),
    ("music-best-gift-pin.jpg", "\"The Best Gift\": a Wise Men Song for Kids", "Many churches remember the wise men on 6 January. \"Thank you, God, for your wonderful gift!\" 2 Corinthians 9:15 (paraphrase). On \"gift!\", open your hands like a present. From \"Christmas on Sparrow Street\". Our songs are made with AI music tools, from our own lyrics.", "https://sparrowstreetstories.com/listen?pin=gift", "2027-01-06T19:00:00", "Christmas Bible Stories for Kids"),
]


def q(t):
    return t.replace("\u201c", '"').replace("\u201d", '"')


def pins():
    rows = []
    for n, d in D.items():
        title, passage, verse, ref, src, note = PINS[n]
        name = title.rstrip("!")
        rows.append({"Title": f"{name}: Bible Story for Kids ({passage})", "Media URL": BASE + f"ep{n:03d}-story-pin.jpg", "Pinterest board": "Bible Stories for Kids", "Thumbnail": "",
                     "Description": f"{HOOK[n]} {BIG[n]} An animated Bible story for children aged 3 to 6 ({passage}), with a memory-verse song. Free to watch on YouTube.",
                     "Link": f"https://youtu.be/{d['id']}", "Publish date": d["live"][:10] + "T15:00:00",
                     "Keywords": ", ".join(["Bible story for kids", "Sunday school", "preschool Bible lesson", "animated Bible stories", passage.split(":")[0]])})
        rows.append({"Title": f"Memory Verse for Kids: {ref}", "Media URL": BASE + f"ep{n:03d}-verse-pin.jpg", "Pinterest board": "Bible Memory Verses for Kids", "Thumbnail": "",
                     "Description": f"{q(verse)} {ref} ({SRC[src]}). A memory verse for little ones, sung in Sparrow Street Episode {n}, \"{title}\". {q(note)} Watch the episode and learn the song free on YouTube.",
                     "Link": f"https://www.youtube.com/watch?v={d['id']}", "Publish date": (d["song_live"] or d["live"])[:10] + "T17:00:00",
                     "Keywords": ", ".join(["memory verse for kids", "Bible verses for preschoolers", "Sunday school", ref])})
    for f, t, desc, link, when, board in MUSIC:
        rows.append({"Title": t, "Media URL": BASE + f, "Pinterest board": board, "Thumbnail": "", "Description": desc, "Link": link, "Publish date": when,
                     "Keywords": "Bible songs for kids, Christian kids music, Sunday school songs, kids worship songs"})
    return sorted(rows, key=lambda r: r["Publish date"])


if __name__ == "__main__":
    rows = pins()
    for r in rows:
        assert len(r["Title"]) <= 100 and len(r["Description"]) <= 500, (r["Title"], len(r["Description"]))
    assert len({r["Link"] for r in rows}) == len(rows), "duplicate links"
    with open(OUT / "2027-01 Pinterest pins.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    lines = ["# Pinterest pins for January 2027 · for Peter (he can object to any pin before the upload)", "",
             f"{len(rows)} pins: a story pin and a memory-verse pin for each January episode, and 4 music pins. Each story pin goes up at 15:00 on the episode's release day, and each verse pin at 17:00 on the day its song Short goes up, so nothing is pinned before it's public on YouTube. The music pins link to our Listen page.", ""]
    MON = {"12": "Dec", "01": "Jan"}
    for r in rows:
        d = r["Publish date"]
        lines += [f"## {r['Title']}", f"- **When:** {d[8:10].lstrip('0')} {MON[d[5:7]]}, {d[11:16]}  ·  **Board:** {r['Pinterest board']}",
                  f"- **Picture:** pins/{r['Media URL'].rsplit('/', 1)[1]}  ·  **Link:** {r['Link']}", "", r["Description"], ""]
    (OUT / "2027-01 Pinterest pins (for Peter).md").write_text("\n".join(lines))
    print(len(rows), "pins; longest description", max(len(r["Description"]) for r in rows), "; longest title", max(len(r["Title"]) for r in rows))
