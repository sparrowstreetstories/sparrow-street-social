"""The Monday report. Opens a GitHub "issue" titled "Weekly report", which GitHub emails to hello.sparrowstreet@gmail.com,
and closes last week's. It says what went out in the last 7 days, anything missed or failed, how many comments were hidden,
what's coming in the next 7 days, and whether the queue is running low.
"""
import json
import os
import sys
import urllib.request
from collections import Counter

from common import GRAPH, UK, ApiError, bearer, http, load_log, load_queue, now_utc, parse_uk, setting, timedelta

REPO = os.environ.get("GITHUB_REPOSITORY", "sparrowstreetstories/sparrow-street-social")
API = f"https://api.github.com/repos/{REPO}"


def gh(method, path, body=None):
    req = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body else None,
                                 headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read() or b"{}")


def engagement(plat, rec):
    """How a post did, from what the robot's key may read. Saves, shares and reach need Meta's insights permissions;
    without them those come back as None (the report says so) and only likes and comments are shown."""
    pid, out = rec.get("id"), {}
    if not pid:
        return out
    try:
        if plat == "instagram":
            r = http("GET", f"{GRAPH}/{pid}", params={"fields": "like_count,comments_count"}, headers=bearer(setting("META_TOKEN")))
            out = {"likes": r.get("like_count"), "comments": r.get("comments_count")}
            try:
                ins = http("GET", f"{GRAPH}/{pid}/insights", params={"metric": "saved,shares,reach"}, headers=bearer(setting("META_TOKEN")))
                for m in ins.get("data", []):
                    out[{"saved": "saves"}.get(m["name"], m["name"])] = (m.get("values") or [{}])[0].get("value")
            except ApiError:
                out["insights"] = "no permission"
        elif plat == "facebook":
            from meta import page_token
            try:
                r = http("GET", f"{GRAPH}/{pid}", params={"fields": "reactions.summary(total_count).limit(0),comments.summary(total_count).limit(0),shares"}, headers=bearer(page_token()))
            except ApiError:  # videos and Reels have no "shares" field
                r = http("GET", f"{GRAPH}/{pid}", params={"fields": "likes.summary(total_count).limit(0),comments.summary(total_count).limit(0)"}, headers=bearer(page_token()))
                r["reactions"] = r.get("likes")
            out = {"likes": (r.get("reactions") or {}).get("summary", {}).get("total_count"), "comments": (r.get("comments") or {}).get("summary", {}).get("total_count"),
                   "shares": (r.get("shares") or {}).get("count", 0)}
    except ApiError as e:
        out = {"error": str(e)[:80]}
    return out


def main():
    now = now_utc()
    week_ago, week_ahead = now - timedelta(days=7), now + timedelta(days=7)
    queue = {p["id"]: p for p in load_queue()}
    posted = load_log("posted.json")
    lines_done, problems, counts = [], [], Counter()
    for pid, plats in sorted(posted.items()):
        p = queue.get(pid)
        if not p or not (week_ago <= parse_uk(p["when"]) <= now):
            continue
        for plat, rec in plats.items():
            st = rec.get("status")
            if st == "posted":
                counts[plat] += 1
                lines_done.append(f"- {p['when']} · {plat} · {p.get('title', pid)} · [view]({rec.get('link', '')})")
            elif st in ("missed", "failed", "retry"):
                problems.append(f"- **{st}** · {p['when']} · {plat} · {p.get('title', pid)}: {rec.get('error') or rec.get('note', '')}")
    perf = []
    for pid, plats in sorted(posted.items()):
        p = queue.get(pid)
        if not p or not (week_ago - timedelta(days=7) <= parse_uk(p["when"]) <= now) or p.get("type") == "story":
            continue  # posts from the last 14 days (stories vanish after a day)
        for plat, rec in plats.items():
            if rec.get("status") == "posted" and plat in ("instagram", "facebook"):
                perf.append((p, plat, rec, engagement(plat, rec)))
    no_insights = any(e.get("insights") == "no permission" for *_, e in perf)
    score = lambda e: (e.get("saves") or 0) * 3 + (e.get("shares") or 0) * 3 + (e.get("comments") or 0) * 2 + (e.get("likes") or 0)
    perf.sort(key=lambda x: score(x[3]), reverse=True)
    hidden = load_log("hidden.json")
    recent_hidden = Counter(v["platform"] for v in hidden.values() if v["at"] >= (week_ago.astimezone(UK).strftime("%Y-%m-%d %H:%M")))
    upcoming = sorted((p for p in queue.values() if now < parse_uk(p["when"]) <= week_ahead), key=lambda p: p["when"])
    last = max((parse_uk(p["when"]) for p in queue.values()), default=now)
    days_left = (last - now).days
    body = [f"**Sparrow Street · weekly report · {now.astimezone(UK).strftime('%A %-d %B %Y')}**", ""]
    body.append(f"**Posted in the last 7 days:** Instagram {counts['instagram']}, Facebook {counts['facebook']}, Pinterest {counts['pinterest']}")
    body += lines_done or ["- (nothing this week)"]
    body += ["", "**How posts did (last 14 days, best first; saves and shares count most):**"]
    fmt = lambda e: " · ".join(f"{k} {v}" for k, v in e.items() if k in ("saves", "shares", "comments", "likes", "reach") and v is not None) or e.get("error", "no figures yet")
    body += [f"- {p['when'][:10]} · {plat} · {p.get('title', p['id'])} · {fmt(e)}" for p, plat, rec, e in perf[:10]] or ["- (no posts yet)"]
    if no_insights:
        body += ["- _Instagram saves, shares and reach aren't shown yet: the robot's Meta key needs the `instagram_manage_insights` permission (Peter, in Meta Business settings)._"]
    body += ["", "**Needs a look:**"] + (problems or ["- Nothing. Everything went out as planned. ✅"])
    body += ["", f"**Comments hidden this week:** Instagram {recent_hidden['instagram']}, Facebook {recent_hidden['facebook']} (spam, links or unsafe words; hidden, not deleted)"]
    body += ["", f"**Coming up in the next 7 days:** {len(upcoming)} post(s)"] + [f"- {p['when']} · {', '.join(p['platforms'])} · {p.get('title', p['id'])}" for p in upcoming]
    body += ["", f"**Queue:** planned until {last.astimezone(UK).strftime('%a %-d %b')}" + (" ⚠️ running low: ask Claude for the next batch of posts." if days_left < 10 else " ✅")]
    body += ["", "_Nothing to do unless something above says it needs a look. To pause the robot, tell Claude, or set the ROBOT_PAUSED variable to yes in the repository settings._"]
    if "--dry-run" in sys.argv:
        print("\n".join(body)); return 0
    for issue in gh("GET", "/issues?state=open&labels=weekly-report"):
        gh("PATCH", f"/issues/{issue['number']}", {"state": "closed"})
    gh("POST", "/issues", {"title": f"Weekly report · {now.astimezone(UK).strftime('%-d %b %Y')}", "body": "\n".join(body), "labels": ["weekly-report"]})
    print("\n".join(body))
    return 0


if __name__ == "__main__":
    sys.exit(main())
