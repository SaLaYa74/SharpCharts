"""One-off, Sunday Jan 3, 2027 (radar, Jan 1): every conference's bowl record, the morning after the last regular bowl.

Everyone finds their conference on one card. Playoff games are included (first round and quarterfinals); the semifinals
and the title game come later in January, so the card says what it is through.

Checks (any failure blocks): every game's score on ESPN must be on Wikipedia's bowl page; each conference's wins and
losses, added up here, must equal Wikipedia's own conference tally; conferences must match ESPN's standings; every bowl
scheduled before the semifinals must be finished (until then it waits and retries).
"""
import json
import re
import urllib.parse
from collections import defaultdict
from datetime import date, datetime, timedelta

from . import cfp as X
from . import cfp_playoff as CP
from . import checks as C
from . import light as L
from . import sos as SOS
from .data import _get
from .logos import logo_uri
from .posts import DataError, NoContent, already_posted
from .v2 import _post

FIRST, LAST_DAY = date(2026, 12, 12), date(2027, 1, 4)
PAGE = "2026–27 NCAA football bowl games"
WIKI_CONF = {"C-USA": "Conference USA"}
WIKI_TEAM = {"UConn": ("UConn", "Connecticut"), "App State": ("Appalachian State", "App State"), "Miami": ("Miami", "Miami (FL)"),
             "Hawai'i": ("Hawaii", "Hawai'i")}
POWER = ("SEC", "Big Ten", "Big 12", "ACC")


def espn_games(rep, today):
    """[(date, name, winner side, loser side)] for every finished bowl and playoff game before the semifinals."""
    out, waiting = {}, []
    for d in CP._days(FIRST, today + timedelta(days=1)):
        for e in CP._events(d):
            if e["season"]["type"] != 3 or re.search("Semifinal|National Championship", CP._notes(e)):
                continue
            st = e["competitions"][0]["status"]["type"]
            if st["name"] == "STATUS_CANCELED":
                continue
            if not st.get("completed"):
                waiting.append(CP._notes(e))
                continue
            a, b = sorted(CP._sides(e), key=lambda s: -int(s["score"]))
            rep.require(int(a["score"]) > int(b["score"]) and a.get("winner") is True, f"bowls: {CP._notes(e)} has one winner", "")
            out[e["id"]] = (X.et_day(e["date"]), CP._notes(e), a, b)
    if waiting:
        raise DataError(f"{len(waiting)} bowls not finished yet: " + "; ".join(waiting)[:200])
    return sorted(out.values(), key=lambda g: g[0])


def wiki():
    """(page text without markup, {conference: (wins, losses)}) from Wikipedia's bowl page."""
    d = json.loads(_get("https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode(
        {"action": "parse", "page": PAGE, "prop": "wikitext", "format": "json", "redirects": 1})))
    t = re.sub(r"<!--.*?-->", "", d["parse"]["wikitext"]["*"], flags=re.S)
    tally = {}
    for n, v in re.findall(r"\|\s*conference(\d+)\s*=\s*\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", t):
        w, l_ = (re.search(rf"\|\s*conference{n}_{k}\s*=\s*(\d+)", t) for k in ("wins", "losses"))
        v = v.replace("–", "-").strip()
        if w and l_:
            tally[WIKI_CONF.get(v, v)] = (int(w.group(1)), int(l_.group(1)))
    t = t.replace("{{break}}", " ").replace("{{nowrap|", "").replace("'''", "").replace("}}", " ").replace("&nbsp;", " ")
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", t)), tally


def _on_wiki(text, a, b):
    n = lambda s: "|".join(re.escape(x) for x in WIKI_TEAM.get(s["team"]["location"], (s["team"]["location"],)))
    return re.search(rf"(?:{n(a)}) {a['score']} (?:{n(b)}) {b['score']}(?!\d)", text) is not None


def bowl_conf(out_dir, today=None):
    today = today or CP._today()
    key = "cfb-bowl-conf-2026"
    if today > LAST_DAY:
        raise NoContent("The bowl-season one-off is over.")
    already_posted(key)
    rep = C.Report("bowl record by conference")
    games = espn_games(rep, today)
    text, tally = wiki()
    member = SOS.membership(2026)
    rec, teams = defaultdict(lambda: [0, 0]), defaultdict(list)
    for day, name, a, b in games:
        rep.require(_on_wiki(text, a, b), f"bowls: {name} score matches Wikipedia",
                    f"{a['team']['location']} {a['score']}, {b['team']['location']} {b['score']}")
        for k, (s, o) in enumerate(((a, b), (b, a))):
            t, cid = s["team"], s["team"].get("conferenceId")
            rep.require(cid in SOS.FBS and member.get(t["id"]) == cid, f"bowls: {t['location']} conference matches ESPN's standings",
                        f"{cid} vs {member.get(t['id'])}")
            c = SOS.FBS.get(cid, "?")
            rec[c][k] += 1
            teams[t["id"]].append((t["location"], c, f"{'beat' if k == 0 else 'lost to'} {o['team']['location']} {a['score']}-{b['score']}"))
    for c in sorted(set(rec) | set(tally)):
        rep.require(tuple(rec.get(c, (0, 0))) == tally.get(c), f"bowls: {c} record matches Wikipedia's tally", f"{rec.get(c)} vs {tally.get(c)}")
    rep.require(set(rec) - {"Independent"} == set(SOS.FBS.values()) - {"Independent"}, "bowls: all 10 conferences on the card", f"{sorted(rec)}")
    if not rep.ok:
        raise DataError("Bowl record checks failed: " + "; ".join(i["detail"] for i in rep.blocked)[:300])
    cid = {v: k for k, v in SOS.FBS.items()}
    rows = sorted(({"name": SOS.SHORT_CONF.get(c, c), "full": c, "logo": logo_uri(cid[c], "ncaa_conf"), "w": w, "l": l_}
                   for c, (w, l_) in rec.items() if c != "Independent"), key=lambda r: (-r["w"] / (r["w"] + r["l"]), -r["w"], r["l"]))
    worst = [r for r in rows if r["full"] in POWER][-1]
    wl = lambda r: f"{r['w']}-{r['l']}"
    thru = f"{max(g[0] for g in games):%b} {max(g[0] for g in games).day}"
    ind = rec.get("Independent")
    same = any(a["team"]["conferenceId"] == b["team"]["conferenceId"] for _, _, a, b in games)
    cap = "\n".join([
        f"The {worst['name']} went {wl(worst)} this bowl season. 😳", "",
        *[f"{r['name']}: {wl(r)}" for r in rows], "",
        "Do bowl games tell you who's good, or just who showed up? 👇",
        "📤 Send this to the fan who won't stop talking about their conference.", "",
        f"Counts all {len(games)} FBS bowl and playoff games thru {thru} (first round and quarterfinals included, semifinals still to come)."
        + (" A game between two teams from one conference counts as a win and a loss." if same else "")
        + (f" Independents (not in a conference) went {ind[0]}-{ind[1]}." if ind else ""),
        "Data: ESPN scores, every game and every conference total matched against Wikipedia.",
        "#collegefootball #cfb #bowlseason #sec #bigten"])
    C.caption(rep, cap)
    from . import teamreply as TR
    by = {r["full"]: r for r in rows}
    TR.save(out_dir, "cfb", [(i, g[0][0], f"{g[0][0]} {' and '.join(x[2] for x in g)}." + (
        f" The {by[g[0][1]]['name']} went {wl(by[g[0][1]])} this bowl season." if g[0][1] in by else "")) for i, g in teams.items()],
        what="bowl record by conference")
    return _post(out_dir, key, "bowl_conf", lambda p: SOS.conf_card(
        "The {name} Went\n{{hl}}".format(name=worst["name"]), f"{wl(worst)} in Bowls", f"Bowl + playoff records thru {thru}", rows,
        "ESPN · checked vs Wikipedia", p=p), cap, rep, hold=6.0)


X.BUILDERS["bowl_conf"] = bowl_conf
