"""Comment-your-team replies, part 2 (owner, Dec 4: "set up auto replies... short, friendly, facts from the data, never
touching politics, no insults or anything heated. If people are acting inappropriately, there's no need to respond").

Every live run: on charts from the last 14 days that saved a teams.json (sharpcharts/teamreply.py), find comments
that name a team on that chart and reply with that team's line, e.g. "Texas: 3-2 vs teams in this week's CFP Top 25
(No. 3). New chart every week 📊". One reply per comment, never to ourselves, never to a comment we already answered
(by hand or by bot), never to a comment with profanity or politics, at most MAX_PER_RUN a run. Errors are logged and
skipped: this never fails a run. Comments without a team name are left for the human-style desk (comment_desk.py).
"""
import hashlib
import json
import os
import re
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPLIED = os.path.join(ROOT, "state", "replies.json")
PT = ZoneInfo("America/Los_Angeles")
MAX_PER_RUN = 25
WINDOW_DAYS = 14
TAIL = ["", " New chart every week 📊", " Where should they be? 👀"]
# Skip, don't engage: profanity, slurs, politics. Matched as whole words (or word starts for the stems).
SKIP = re.compile(r"\b(fuck\w*|shit\w*|bitch\w*|asshole\w*|dick|cunt\w*|retard\w*|fag\w*|nigg\w*|whore\w*|slut\w*|kys|"
                  r"trump\w*|biden\w*|harris|democrat\w*|republican\w*|liberal\w*|conservative\w*|maga|woke|"
                  r"leftist\w*|libtard\w*|politic\w*|blue states?|red states?|dumb\w*|stupid\w*|idiot\w*|moron\w*)\b", re.I)
MAX_WORDS = 8          # longer comments are arguments: they go to the human-style desk (comment_desk.py), not the bot


def _words(text):
    return len(re.findall(r"[A-Za-z0-9&']+", re.sub(r"@\S+", " ", text)))


def _load(path, default):
    try:
        with open(path) as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return default


def teams_in(text, teams):
    """The chart's teams named in a comment, longest name first (so 'Texas Tech' isn't also 'Texas'), at most 2."""
    low = " " + re.sub(r"[^a-z0-9&' ]", " ", text.lower()) + " "
    names = sorted(((n, i) for i, t in enumerate(teams) for n in t["names"]), key=lambda ni: -len(ni[0]))
    taken, found = [], []
    for n, i in names:
        for m in re.finditer(r"(?<![a-z0-9])" + re.escape(n) + r"(?![a-z0-9])", low):
            if any(a < m.end() and m.start() < b for a, b in taken):
                continue
            taken.append((m.start(), m.end()))
            if i not in found:
                found.append(i)
    return found[:2]


def reply_text(teams, idx, comment_id):
    h = int(hashlib.sha256(comment_id.encode()).hexdigest(), 16)
    lines = [teams[i]["line"] for i in idx]
    if len(lines) == 2 and not any(teams[i].get("whole") for i in idx):   # "Miami: 1-1, Wake Forest: 0-1 vs teams in ..." instead of saying it twice
        a, b = lines
        k = 0
        while k < min(len(a), len(b)) and a[-1 - k] == b[-1 - k]:
            k += 1
        cut = a.find(" ", len(a) - k)          # end of the word where the two lines start to match
        if k >= 20 and cut > 0:
            return a[:cut].rstrip(" ,") + ", " + b + TAIL[h % len(TAIL)]
    return " ".join(lines) + TAIL[h % len(TAIL)]


def find_targets(posted, since):
    out = []
    for key, p in posted.items():
        if not p.get("media_id") or not p.get("posted_at") or datetime.fromisoformat(p["posted_at"]) < since:
            continue
        day = datetime.fromisoformat(p["posted_at"]).astimezone(PT).strftime("%Y-%m-%d")
        tj = _load(os.path.join(ROOT, "media", f"{day}_{p.get('job', '')}", "teams.json"), None)
        if tj and tj.get("teams"):
            out.append((key, p["media_id"], tj["teams"]))
    return out


def run(posted, log=print, dry=False):
    """Reply to team comments on recent charts. Returns the number of replies sent (or, with dry=True, a list of
    (key, comment, reply) it would send, posting nothing)."""
    from .instagram import Instagram, InstagramError
    replied = _load(REPLIED, {})
    targets = find_targets(posted, datetime.now(timezone.utc) - timedelta(days=WINDOW_DAYS))
    if not targets:
        return [] if dry else 0
    ig = Instagram()
    me = ig.me().get("username", "").lower()
    sent, would = 0, []
    for key, media_id, teams in targets:
        try:
            comments = ig._call("GET", f"{media_id}/comments",
                                {"fields": "id,text,username,timestamp,replies{username}", "limit": "100"}).get("data", [])
        except InstagramError as e:
            log(f"  ! comments for {key}: {e}")
            continue
        for c in comments:
            cid, text = c["id"], c.get("text", "")
            if sent >= MAX_PER_RUN or cid in replied or c.get("username", "").lower() == me or SKIP.search(text):
                continue
            if text.strip().startswith("@") or _words(text) > MAX_WORDS:      # fan-to-fan threads, long arguments
                continue
            if any(r.get("username", "").lower() == me for r in (c.get("replies") or {}).get("data", [])):
                replied[cid] = {"key": key, "at": "already replied"}
                continue
            idx = teams_in(text, teams)
            if not idx:
                continue
            msg = reply_text(teams, idx, cid)
            if dry:
                would.append((key, text, msg))
                continue
            try:
                ig._call("POST", f"{cid}/replies", {"message": msg})
                replied[cid] = {"key": key, "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                "teams": [teams[i]["label"] for i in idx]}
                sent += 1
            except InstagramError as e:
                log(f"  ! reply on {key}: {e}")
                replied[cid] = {"key": key, "at": "error", "error": str(e)[:200]}
    if dry:
        return would
    os.makedirs(os.path.dirname(REPLIED), exist_ok=True)
    with open(REPLIED, "w") as fh:
        json.dump(replied, fh, indent=1, sort_keys=True)
    return sent
