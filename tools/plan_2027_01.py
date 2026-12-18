"""January 2027 posts (1-31 Jan, the 13 episodes that go live in January). Writes the robot's queue file into
queue/pending/ (NOT posted) and a readable sheet from the same list, so they can't differ.

    python3 tools/plan_2027_01.py            # pending + sheet
    python3 tools/plan_2027_01.py approve    # writes queue/2027-01.json

Times: release post 14:15 and its story 14:20 on the episode's day; each Reel 30 minutes after the same Short goes public
on YouTube (read from Ready to upload/…/youtube.json), moved later if another Reel is within the hour. Shorts that go public
in February are left for February's plan. Words come from the approved upload and Shorts sheets; He/His/Him capitalised
for God and Jesus in our own words, never inside quoted Scripture.
"""
import json, sys
from datetime import datetime, timedelta
from pathlib import Path
from plan_2026_11 import sheet, AI

ROOT = Path(__file__).resolve().parents[1]; READY = ROOT.parent / "Ready to upload"
M = "2027-01/"
W, P, F = "World English Bible, British Edition", "World English Bible, British Edition, part of the verse", "World English Bible, British Edition, the first part of the verse"
T = "#BibleStoriesForKids #SundaySchool #ChristianParenting"
# n: (title, hook, big idea, verse, reference, source, hashtags, song opener, {short slug: Reel text})
EP = {
 6: ("Step by Step", "It's New Year's Day, and Ezra can't reach the big climbing tower at the park. Nana's pencil mark on the doorframe says he's only grown a tiny bit. \"I'll be small for ever!\" So Nana tells how Jesus was once a little boy too, and grew up step by step.",
     "Growing takes time. Jesus grew step by step too.", "\"And Jesus increased in wisdom and stature, and in favour with God and men.\"", "Luke 2:52", W, "#NewYear #BibleStoriesForKids #SundaySchool",
     "Crouch down small, then grow up tall, step by step! 🌱",
     {"climb": "Ezra can't reach the big climbing tower yet, so he tries the little frame, one step at a time… and then helps Maya, who's even smaller 🧗",
      "story": "When Jesus was twelve, Mary and Joseph found Him in the temple, listening to the teachers and asking questions. Then He went home to Nazareth and grew up, step by step 🌱 (Luke 2:41–52)"}),
 10: ("Come Down, Zacchaeus!", "Ezra finds Hana's best marble, the blue one \"with the sea inside it\"… and keeps it. Then his tummy starts to feel very heavy. So Nana unrolls a paper tree and tells about a man who took more than he should, and what happened when Jesus came to his house.",
      "Jesus loves us, and He helps us make things right.", "\"For the Son of Man came to seek and to save that which was lost.\"", "Luke 19:10", W, T,
      "Tiptoe, climb up high, then slide all the way down! 🌳",
      {"sorry": "Ezra found Hana's best marble and kept it, and his tummy felt heavy the whole time. A gentle moment about saying sorry and being forgiven 💙",
       "story": "Zacchaeus was too short to see Jesus, so he climbed a tree… and Jesus stopped, looked up and called him by name 🌳 (Luke 19:1–10)"}),
 11: ("Here I Am!", "Nana has a new game, \"Bell and Do\". But Hana is humming so loudly that she doesn't even hear her mum calling over the fence. Three times! So Nana tells about a boy who heard his name called three times in the night.",
      "We can listen to God, and to the people who love us.", "\"Speak; for your servant hears.\"", "1 Samuel 3:10", P, T,
      "Hand up high, finger on your lips, cup your ears and listen! 👂",
      {"mum": "A quiet listening moment in Nana's garden: the robin, the wind… and Mum calling. This time Hana hears her the first time 🐦",
       "story": "In the middle of the night, the boy Samuel hears his name, three times, and runs to old Eli. Then he learns to say, \"Speak; for your servant hears.\" 🕯️ (1 Samuel 3:1–10)"}),
 12: ("I'll Stay With You!", "Ezra and Hana are building a cardboard train, the Sparrow Express. Then Ezra grabs the paintbrush, Hana's smiley wheel gets smeared, and the train tips over. \"You're not my friend any more!\" So Nana tells about Ruth, who said to Naomi, \"Where you go, I will go.\"",
      "Good friends stay kind, even when things are hard.", "\"A friend loves at all times.\"", "Proverbs 17:17", P, "#BibleStoriesForKids #Friendship #SundaySchool",
      "Find a friend, clap together, link arms and sway! 👫",
      {"sorry": "Ezra spoiled Hana's painting, and Hana said she'd never play with him again. But then she remembers Ruth… Two sorrys, one smudge turned into a sun, and two friends back together 🌞",
       "story": "\"Where you go, I will go.\" Ruth hugs Naomi tight and stays with her all the way to Bethlehem, and God takes care of them both 💛 (Ruth 1–2)"}),
 15: ("Found You!", "It's market day, and Ezra rushes off after a red kite… then turns round, and can't see Nana anywhere. But he remembers what to do: stop, stay, and say it to a helper. Then Nana tells the story Jesus told about a shepherd and one lost sheep.",
      "Jesus, our Good Shepherd, always looks for us.", "\"The LORD is my shepherd; I shall lack nothing.\"", "Psalm 23:1", W, T,
      "Tiptoe, nibble, look and call… then \"Found you!\" 🐑",
      {"safe": "Ezra can't see Nana at the market. He stops, stays still, and tells a market helper, and Nana finds him straight away. A simple safety rhyme for little ones: stop, stay, and say! 🛑",
       "story": "One little sheep nibbles its way off. The shepherd counts ninety-nine… and goes out with his lantern until he finds it and carries it home on his shoulders 🐑 (Luke 15:3–7)"}),
 16: ("Jesus Stopped!", "Hana has seen something special in the garden, but every time she starts to tell, Ezra talks over her. \"Nobody's listening to me.\" Nana is listening, and she tells the story of a man who called and called until Jesus stopped for him.",
      "Jesus hears us when we call to Him.", "\"I love the LORD, because he listens to my voice.\"", "Psalm 116:1", P, T,
      "Hands behind your ears, cup your hands and call… \"Shh!\"… and freeze! 🤫",
      {"listen": "Hana has something special to tell, but Ezra keeps talking over her. She asks kindly, again and again… and Nana stops and listens 🌼",
       "story": "Everyone told Bartimaeus to be quiet, but he kept calling, and Jesus stopped. \"Cheer up! Get up. He is calling you!\" Off came his cloak… and he could see! 👀 (Mark 10:46–52)"}),
 20: ("The Towel and the Bowl", "The Story Nook has become a shop. But at tidy-up time, Ezra and Hana both say, \"It's not MY job!\" Nana tidies on her own, then sits down with tired feet and tells of the evening Jesus washed His friends' feet.",
      "Jesus showed us how to help and serve others.", "\"through love be servants to one another.\"", "Galatians 5:13", P, T,
      "Splash, splash… scrub, scrub… pat them dry! 🧽",
      {"notmyjob": "Playing shops was fun… but who's going to tidy up? Ezra and Hana both say \"It's not MY job!\", and Nana's feet are tired 🧺",
       "story": "Jesus wrapped a towel round His middle and washed His friends' feet. Peter said, \"You will never wash my feet!\"… and then, \"Lord, not my feet only, but also my hands and my head!\" 🫧 (John 13)"}),
 21: ("Small and Brave", "It's Hana's first swimming lesson, and she's hiding under the table: \"The pool is too big. And I'm too small.\" So Nana crawls under the table too, and tells about a shepherd boy, a giant and five smooth stones.",
      "When we feel small, God is with us and helps us be brave.", "\"The Lord is my helper. I will not fear.\"", "Hebrews 13:6", P, T,
      "Stomp, stomp… crouch down small… stretch up tall! 🪨",
      {"toosmall": "It's Hana's first swimming lesson, and she's hiding under the table. Ezra says \"Just jump in!\"… which doesn't help. So Nana crawls under the table too 💙",
       "story": "The giant looked down his nose at David. But David said, \"You come to me with a sword, with a spear, and with a javelin; but I come to you in the name of the LORD.\" (1 Samuel 17:45, World English Bible, British Edition, part of the verse) 🪨"}),
 22: ("Anytime, Anywhere", "Felix has come for lunch, and when Nana asks, \"Shall we say thank you to God for our soup?\", Ezra goes very pink: \"Nana… let's just eat.\" So Nana tells about a man who prayed at his open window three times a day, and some very sleepy lions.",
      "We can talk to God anytime, anywhere, and He always hears.", "\"Pray without ceasing.\"", "1 Thessalonians 5:17", W, T,
      "Where can I pray? In the car! In the bath! At the park! 🙏",
      {"justeat": "Felix has come for lunch, and Ezra doesn't want to say thank you to God in front of him. But after Nana's story, Ezra has a go before pudding… and Felix has something to say too 🍲",
       "story": "Down in the den, the lions came close… but God sent His angel. And Daniel said, \"My God has sent his angel, and has shut the lions' mouths, and they have not hurt me.\" (Daniel 6:22, World English Bible, British Edition, part of the verse) 🦁"}),
 23: ("First Time!", "When Nana calls, \"Time to come in, before the rain!\", Hana runs the other way, right down the garden to hide behind the shed. Then the rain pours down. Wrapped in a big towel, she hears about a man who ran away on a boat… and a second chance.",
      "Listening first time is best. And God gives second chances.", "\"If you love me, keep my commandments.\"", "John 14:15", W, T,
      "Turn around! Touch your nose! Wiggle like a fish! 🐟",
      {"otherway": "Nana calls, \"Time to come in, before the rain!\" Ezra comes straight in. Hana runs the other way… and gets SOAKED. But later, she gets a second chance ☔",
       "story": "\"The LORD prepared a huge fish to swallow up Jonah.\" (Jonah 1:17, World English Bible, British Edition, part of the verse) Three days and three nights inside, a prayer, and then… onto the dry land! 🐋"}),
 24: ("The Baby in the Basket", "Hana's baby cousin Theo has come to Nana's in his Moses basket. Hana tries to help, but she goes too fast, and Theo cries. \"He doesn't like me.\" So Nana tells about baby Moses and his big sister Miriam, who watched, and was brave when it mattered.",
      "God cares for families, and we can help care for ours.", "\"Honour your father and your mother\"", "Exodus 20:12", F, "#BibleStoriesForKids #Siblings #SundaySchool",
      "Rock the baby, \"Shh!\", make a sticky basket and lay it in the reeds 🧺",
      {"lookout": "Hana wants to help with baby Theo, but she goes too fast, and he cries. Later, like Miriam, she becomes his gentle lookout: she watches, sings softly and tells Mum when he's hungry. And Theo smiles! 👶",
       "story": "The princess opens the basket, \"and behold, the baby cried.\" (Exodus 2:6, World English Bible, British Edition, part of the verse) Then brave big sister Miriam steps out of the reeds… and fetches his very own mummy! 🧺"}),
 7: ("The Rainbow Promise", "It's a rainy Saturday. Ezra pinky-promises to help Hana make a bird feeder for the hungry sparrows… then runs off to jump in puddles. \"It was only a little promise.\" So Nana tells the story of Noah, and the rainbow God put in the sky as the sign of His promise.",
      "God always keeps His promises, and we can keep ours.", "\"I set my rainbow in the cloud, and it will be a sign of a covenant between me and the earth.\"", "Genesis 9:13", W, "#Noah #BibleStoriesForKids #SundaySchool",
      "Hammer the ark, stomp like an elephant, and draw a big rainbow over your head! 🌈",
      {"promise": "Ezra forgot his promise to help Hana make a bird feeder. Then a rainbow appears over Sparrow Street, and he remembers who always keeps His promises 🌈"}),
 25: ("Brave Words", "Ezra and Jay are building a cardboard rocket at Nana's. Ezra wants to tell Jay about Jesus, but his words get stuck. Then Nana tells how Jesus's friends waited and prayed, and God sent His Holy Spirit. Scared Peter stood up and spoke bravely!",
      "God gives His Holy Spirit to help us be brave and tell others about Jesus.", "\"You will receive power when the Holy Spirit has come upon you\"", "Acts 1:8", F, "#Pentecost #BibleStoriesForKids #SundaySchool",
      "Waiting and praying… then a sound like a mighty wind, WHOOSH! 🔥",
      {"bravewords": "Ezra wants to tell his friend Jay about Jesus, but his face goes hot and his words get stuck. After hearing how God helped scared Peter be brave, Ezra quietly asks God for help… and finds his brave words 💬"}),
}
SLUG = lambda name: name.replace("Short – ", "").replace(".mp4", "").lower().replace(" ", "")


def youtube(n):
    f = next(p for p in READY.iterdir() if p.name.startswith(f"Episode {n:02d} "))
    d = json.loads((f / "youtube.json").read_text())
    return d["Video.mp4"], {SLUG(k): v for k, v in d.items() if k.startswith("Short")}


def frm(n):
    return f"From Sparrow Street, Episode {n}: \"{EP[n][0]}\""


POSTS = []
for n, (title, hook, big, verse, ref, src, tags, opener, reels) in EP.items():
    video, shorts = youtube(n)
    url, day = video["url"], video["goes_live_uk"][:10]
    body = f"New episode today! 🐦 Episode {n} · \"{title}\"\n\n{hook}\n\n✨ {big}"
    POSTS += [dict(id=f"{day}-ep{n:03d}-release", when=f"{day} 14:15", title=f"Episode {n} release post", type="image", platforms=["instagram", "facebook"], media=[f"{M}ep{n:03d}-thumbnail.jpg"],
                   caption_instagram=f"{body}\n\nWatch free on YouTube (link in bio).\n\n{tags}", caption_facebook=f"{body}\n\nWatch free on YouTube: {url}"),
              dict(id=f"{day}-ep{n:03d}-story", when=f"{day} 14:20", title=f"Episode {n} 'new episode' story", type="story", platforms=["instagram", "facebook"], media=[f"{M}ep{n:03d}-newepisode.jpg"])]
    for slug, s in shorts.items():
        at = datetime.fromisoformat(s["goes_live_uk"]).replace(tzinfo=None) + timedelta(minutes=30)
        if at.month != 1:
            continue  # goes public in February: February's plan
        if slug == "song":
            cap = f"{opener}\n\nSing it with your little one: {verse} {ref} ({src}).\n\n{frm(n)}\n\n{AI}\n\n#KidsWorship #MemoryVerse #SundaySchool"
            POSTS += [dict(id=f"{at:%Y-%m-%d}-ep{n:03d}-song", when=at, title=f"Episode {n} song Reel", type="reel", platforms=["instagram", "facebook"], media=[f"{M}ep{n:03d}-song.mp4"],
                           caption_instagram=cap, caption_facebook=f"{cap}\n\nThe full episode: {url}"),
                      dict(id=f"{at:%Y-%m-%d}-ep{n:03d}-versestory", when=at + timedelta(minutes=5), title=f"Episode {n} memory-verse story", type="story", platforms=["instagram", "facebook"], media=[f"{M}ep{n:03d}-verse.jpg"])]
        else:
            cap = f"{reels[slug]}\n\n{frm(n)}, gentle Bible-story cartoons for ages 3–6.\n\n{tags}"
            POSTS.append(dict(id=f"{at:%Y-%m-%d}-ep{n:03d}-{slug}", when=at, title=f"Episode {n} Reel: {slug}", type="reel", platforms=["instagram", "facebook"], media=[f"{M}ep{n:03d}-{slug}.mp4"],
                              caption_instagram=cap, caption_facebook=f"{cap}\n\nWatch the full episode free: {url}"))

# Space the Reels: never two within an hour (a song Reel keeps its verse story 5 minutes behind it).
reels = sorted((p for p in POSTS if p["type"] == "reel"), key=lambda p: p["when"])
last = None
for p in reels:
    if last and p["when"] - last < timedelta(hours=1):
        shift = last + timedelta(hours=2) - p["when"]
        for q in POSTS:
            if q["id"] == p["id"].replace("-song", "-versestory") and p["id"].endswith("-song"):
                q["when"] += shift
        p["when"] += shift
    last = p["when"]
for p in POSTS:
    if isinstance(p["when"], datetime):
        p["when"] = f"{p['when']:%Y-%m-%d %H:%M}"
for p in POSTS:  # ids carry the date the post really goes out
    p["id"] = p["when"][:10] + p["id"][10:]

if __name__ == "__main__":
    body = json.dumps(sorted(POSTS, key=lambda p: p["when"]), indent=1, ensure_ascii=False) + "\n"
    if "approve" in sys.argv:
        (ROOT / "queue" / "2027-01.json").write_text(body)
        (ROOT / "queue" / "pending" / "2027-01.json").unlink(missing_ok=True)
    else:
        (ROOT / "queue" / "pending").mkdir(exist_ok=True)
        (ROOT / "queue" / "pending" / "2027-01.json").write_text(body)
    state = "✅ queued (Peter: \"Yes, make them\", 18 Dec 2026)" if "approve" in sys.argv else "draft"
    out = ROOT.parent / "business" / "social-posts" / "2027-01 (queued).md"
    out.write_text(sheet(POSTS, f"# Posts for 1–31 January 2027 · {state}\n\n{len(POSTS)} posts for Instagram and Facebook, in date order, for the 13 episodes that go live in January. Each Reel goes up 30 minutes after the same Short is public on YouTube (or later, so no two Reels are within an hour). Words are taken from the approved upload and Shorts sheets. Weekly Vol. 1 song posts are added once Vol. 1 is live on 22 Dec, so the titles match the stores. To change or stop a post, tell Claude before its date."))
    print(len(POSTS), "posts", state)
