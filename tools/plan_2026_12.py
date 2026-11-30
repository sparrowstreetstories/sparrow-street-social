"""December 2026 posts (1-31 Dec, Christmas on Sparrow Street + episode 31). Writes the robot's queue file into
queue/pending/ (NOT posted) and a readable approval sheet from the same list, so they can't differ.

    python3 tools/plan_2026_12.py            # pending + sheet
    python3 tools/plan_2026_12.py approve    # after Peter approves: writes queue/2026-12.json
"""
import json, sys
from datetime import datetime
from pathlib import Path
from plan_2026_11 import sheet, AI

ROOT = Path(__file__).resolve().parents[1]
M = "2026-12/"
W, P, PP = "World English Bible, British Edition", "World English Bible, British Edition, part of the verse", "paraphrase"
# n: (title, YouTube id, hook, big idea, verse in quotes, reference, source, hashtags)
EP = {
 27: ("Zechariah's Big Surprise", "X2Gz4a-XogE", "Three whole sleeps until the Sparrow Street lights switch-on, and Ezra thinks waiting is the WORST. So Nana opens window one of her paper Advent calendar and tells about Zechariah and Elizabeth, who waited years and years for a baby.", "God hears our prayers, even when we have to wait.", "\"…your request has been heard.\"", "Luke 1:13", P, "#Advent #BibleStoriesForKids #SundaySchool"),
 2: ("Nothing Is Impossible", "7pIwULpff6Y", "It's Ezra's birthday trip to see the sharks… until he opens the door to SNOW. So Nana opens window two and tells how the angel Gabriel brought Mary the biggest surprise of all.", "God's plans are good, even when they surprise us.", "\"With God, nothing is impossible!\"", "Luke 1:37", PP, "#Advent #BibleStoriesForKids #SundaySchool"),
 28: ("Jumping for Joy", "SzoJw82j1PY", "The Christmas play cast list is up! Ezra is a shepherd… and Hana is \"angel number six, at the back\". So Nana opens window three and tells how Mary hurried to see Elizabeth, and baby John jumped for joy.", "We can be full of joy about Jesus, and happy for each other.", "\"Rejoice in the Lord always! Again I will say, 'Rejoice!'\"", "Philippians 4:4", W, "#Advent #BibleStoriesForKids #ChristianParenting"),
 29: ("God With Us", "B87Cl7wruOg", "The lights go out, the wind rattles the glass… is that a monster on the door? It's only Nana's winter coat. So Nana opens window four and tells how an angel came to Joseph in a dream.", "Jesus is God with us, so we're never really alone.", "\"They shall call his name Immanuel,\" which is, being interpreted, \"God with us.\"", "Matthew 1:23", P, "#Advent #BibleStoriesForKids #FaithAtHome"),
 3: ("Room for Everyone", "hM1EfAD66FM", "\"HANA'S DEN. NO ROOM.\" When Priya, the new girl, asks to come in, Hana says no. So Nana opens window five and tells how Mary and Joseph travelled to Bethlehem, where there was no room in the inn.", "There's room for everyone, just like baby Jesus was welcomed.", "\"For there is born to you today, in David's city, a Saviour, who is Christ the Lord.\"", "Luke 2:11", W, "#Nativity #BibleStoriesForKids #SundaySchool"),
 4: ("Don't Be Afraid!", "7PG6ECqGvps", "When the big stage light clicks on, Hana is too scared to sing in the Christmas play. So Nana opens window six and tells about some very scared shepherds, and what the angel said first.", "Jesus is good news for everyone, so we don't need to be afraid.", "\"Don't be afraid, for behold, I bring you good news of great joy which will be to all the people.\"", "Luke 2:10", P, "#Nativity #BibleStoriesForKids #SundaySchool"),
 30: ("The Light for Everyone", "a4DrwyRi4kU", "It's lantern-walk night, but Hana thinks Sami's grandad is \"too old to have any fun\". So Nana opens window seven and tells about Simeon and Anna, two very old people who met baby Jesus.", "Jesus is the light for everyone, young and old.", "\"I am the light of the world.\"", "John 8:12", P, "#Nativity #BibleStoriesForKids #Grandparents"),
 5: ("The Best Gift", "xLJMMFJ8KkU", "Ezra has counted his presents. Five! But he wishes he had more. So Nana opens the very last window and tells how some wise men followed a star a long, long way: not to get presents, but to give them.", "The best gift is Jesus, and we give because God gave first.", "\"Thank you, God, for your wonderful gift!\"", "2 Corinthians 9:15", PP, "#ChristmasDay #BibleStoriesForKids #WiseMen"),
 31: ("Safe in God's Hands", "1qckZPDImfg", "Thick fog on the bus home, and Hana can't see the road. Back in the Story Nook, Nana unrolls a big paper map and tells about a little family on a very long journey, and how God watched over them.", "Wherever we go, God watches over us.", "\"The LORD will keep your going out and your coming in.\"", "Psalm 121:8", P, "#BibleStoriesForKids #FaithAtHome #SundaySchool"),
}


def url(n):
    return f"https://youtu.be/{EP[n][1]}"


def frm(n):
    return f"From {'Christmas on ' if n != 31 else ''}Sparrow Street, Episode {n}: \"{EP[n][0]}\""


def release(n, day):
    t, _, hook, big, *_, tags = EP[n]
    first = "Happy Christmas! 🎄 Today's story is" if n == 5 else "New episode today! " + ("🐦" if n == 31 else "🎄")
    body = f"{first} Episode {n} · \"{t}\"\n\n{hook}\n\n✨ {big}"
    return [dict(id=f"{day}-ep{n:03d}-release", when=f"{day} 14:15", title=f"Episode {n} release post", type="image", platforms=["instagram", "facebook"], media=[f"{M}ep{n:03d}-thumbnail.jpg"],
                 caption_instagram=f"{body}\n\nWatch free on YouTube (link in bio).\n\n{tags}", caption_facebook=f"{body}\n\nWatch free on YouTube: {url(n)}"),
            dict(id=f"{day}-ep{n:03d}-story", when=f"{day} 14:20", title=f"Episode {n} 'new episode' story", type="story", platforms=["instagram", "facebook"], media=[f"{M}ep{n:03d}-newepisode.jpg"])]


def song(n, day, opener):
    _, _, _, _, verse, ref, src, _ = EP[n]
    tags = "#ChristmasSongsForKids #MemoryVerse #KidsWorship" if n != 31 else "#KidsWorship #MemoryVerse #SundaySchool"
    note = " The song sings \"which means\" so little ones can manage it." if n == 29 else ""
    cap = f"{opener}\n\nSing it with your little one: {verse} {ref} ({src}).{note}\n\n{frm(n)}\n\n{AI}"
    return [dict(id=f"{day}-ep{n:03d}-song", when=f"{day} 16:30", title=f"Episode {n} song Reel", type="reel", platforms=["instagram", "facebook"], media=[f"{M}ep{n:03d}-song.mp4"],
                 caption_instagram=f"{cap}\n\n{tags}", caption_facebook=f"{cap}\n\n{tags}\n\nThe full episode: {url(n)}"),
            dict(id=f"{day}-ep{n:03d}-versestory", when=f"{day} 16:35", title=f"Episode {n} memory-verse story", type="story", platforms=["instagram", "facebook"], media=[f"{M}ep{n:03d}-verse.jpg"])]


def reel(n, when, short, text):
    tags = EP[n][-1]
    cap = f"{text}\n\n{frm(n)}, gentle Bible-story cartoons for ages 3–6.\n\n{tags}"
    return [dict(id=f"{when[:10]}-ep{n:03d}-{short}", when=when, title=f"Episode {n} Reel: {short}", type="reel", platforms=["instagram", "facebook"], media=[f"{M}ep{n:03d}-{short}.mp4"],
                 caption_instagram=cap, caption_facebook=f"{cap}\n\nWatch the full episode free: {url(n)}")]


D = "2026-12-"
POSTS = (
 release(27, D+"01") + song(27, D+"02", "Wait… wait… wait… CLAP! 🎄")
 + release(2, D+"04") + reel(27, D+"05 10:30", "lights", "3… 2… 1… ✨ The Sparrow Street lights switch-on! Ezra and Hana folded paper stars while they waited, with no talking, just like Zechariah.")
 + song(2, D+"06", "Can God do it? YES, HE CAN! Crouch down low… and jump! 🎄")
 + reel(27, D+"07 16:30", "story", "An old couple who waited years for a baby, an angel in the temple, and a dad who couldn't talk… until he wrote, \"His name is John.\" (Luke 1) 🎄")
 + release(28, D+"08") + song(28, D+"09", "Bend your knees… and JUMP on every \"Rejoice!\" 🎄")
 + reel(2, D+"10 16:30", "snowshark", "No trip to the aquarium? Build a SNOW SHARK! 🦈❄️ Snow cancelled Ezra's birthday trip, so everyone on Sparrow Street helped.")
 + release(29, D+"11") + reel(28, D+"12 10:30", "crook", "\"Well done, Ezra!\" 🎁 Hana felt jealous about the Christmas play, so she made Ezra a paper shepherd's crook. Try it together: who could you say \"well done\" to today?")
 + reel(2, D+"13 10:30", "story", "Mary and the angel 🎄 Wonderful news in Nazareth, and Mary trusts God and says yes (Luke 1:26–38).")
 + song(29, D+"13", "A big hug on every \"God with us!\" 💛")
 + reel(28, D+"14 16:30", "story", "Mary hurries over the hills to Elizabeth, and baby John jumps for joy! 🎄 (Luke 1:39–56)")
 + release(3, D+"15") + song(3, D+"16", "Step to Bethlehem, rock the baby, and scooch along to make room for one more! 🎄")
 + reel(29, D+"17 16:30", "monster", "Is that a monster on the door?! 👀 Nana's torch has the answer… and her winter coat has a button missing 🧥")
 + release(4, D+"18") + reel(3, D+"19 10:30", "den", "\"There's no room!\"… or is there? 🏕️ Ask your little one: how could we make someone new feel welcome?")
 + song(4, D+"19", "Crouch down small… then jump up with sparkly hands! ✨")
 + reel(29, D+"20 10:30", "story", "Joseph was worried, until an angel came to him in a dream 🎄 (Matthew 1:18–25)")
 + reel(3, D+"21 16:30", "story", "The long road to Bethlehem, no room in the inn, and baby Jesus laid in a feeding trough 🎄 (Luke 2:1–7)")
 + reel(4, D+"22 10:30", "brave", "Too scared to sing? 😇 Hana's tummy feels wobbly at the Christmas play, until Ezra the shepherd holds her hand.")
 + release(30, D+"22") + reel(4, D+"23 16:30", "story", "Shepherds at night, a warm gold light, \"Don't be afraid!\"… and baby Jesus in the manger 🎄 (Luke 2:8–16)")
 + song(30, D+"24", "Lanterns up! 🏮 Do the \"lantern flick\" on every chorus: two little fists, then fingers spring open.")
 + release(5, D+"25")
 + reel(30, D+"27 10:30", "lantern", "\"Too old for fun?\" 🏮 Hana's lantern goes out on the walk… and Sami's grandad has one big enough for two.")
 + song(5, D+"28", "Do the \"present pop\": make a little box with your hands, pull the ribbon, then POP! 🎁")
 + release(31, D+"29") + reel(30, D+"29 16:30", "story", "Old Simeon waited his whole life to see God's promised Saviour, and very old Anna couldn't stop telling everyone 🎄 (Luke 2:25–38)")
 + reel(5, D+"30 16:30", "coins", "Sami's treasure box is empty, and Ezra has a whole bag of chocolate gold coins… 🎁 What will he do?")
 + song(31, D+"31", "March out, turn round, march back home! 🚶")
)

if __name__ == "__main__":
    body = json.dumps(sorted(POSTS, key=lambda p: p["when"]), indent=1, ensure_ascii=False) + "\n"
    if "approve" in sys.argv:
        (ROOT / "queue" / "2026-12.json").write_text(body)
        (ROOT / "queue" / "pending" / "2026-12.json").unlink(missing_ok=True)
    else:
        (ROOT / "queue" / "pending").mkdir(exist_ok=True)
        (ROOT / "queue" / "pending" / "2026-12.json").write_text(body)
    state = "✅ approved by Peter" if "approve" in sys.argv else "for Peter's approval"
    out = ROOT.parent / "business" / "social-posts" / "2026-12 (for approval).md"
    out.write_text(sheet(POSTS, f"# Posts for 1–31 December 2026 · {state}\n\n{len(POSTS)} posts for Instagram and Facebook, in date order. Reels go up 30 minutes after the same Short on YouTube. Pinterest stays off. Nothing is online until Peter approves."))
    print(len(POSTS), "posts", state)
