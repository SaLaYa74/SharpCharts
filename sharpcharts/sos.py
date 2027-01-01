"""Strength of schedule (owner, Dec 5: "focus on strength of schedule. This has been a huge topic. Everyone is saying
certain teams don't play good teams, like ACC teams aren't playing good teams because the ACC is weak... Utah hasn't
really played anyone... this stirs up a lot of controversy").

Owner, same night, after the first preview used opponents' win %: "their opponents play in the ACC, so they inherently
have a weaker schedule... Is there another way... more fair... a combination of those... algorithms". So schedule
strength is the AVERAGE OF THREE COMPUTER RATINGS' schedule ranks (1 = toughest of the FBS teams), each of which rates an
opponent by how good it really is, not by its record:
  - ESPN FPI's strength-of-schedule rank (ESPN's power index)
  - TeamRankings' strength-of-schedule rank (its own predictive ratings)
  - SRS, the Simple Rating System, computed here from every FBS vs FBS score: rating = average margin + average opponent
    rating, solved together, so a conference that loses its non-conference games drags all its members down. A
    team's SRS schedule = the average rating of its opponents (an FCS opponent counts as the lowest-rated FBS team).

Two posts (Mon/Tue after Selection Sunday), each followed by a simple Story:
  sos_scatter  every playoff team: combined schedule rank (across) vs average margin vs FBS teams (up)
  sos_conf     each conference's non-conference record against Power 4 teams and Notre Dame
"""
import base64
import json
import os
import re
from collections import defaultdict
from datetime import date, datetime
from html import escape

from . import cfp as X
from . import cfp_playoff as CP
from . import checks as C
from . import light as L
from .data import _get
from .logos import logo_uri
from .posts import DataError, NoContent, Post, already_posted
from .render import html_to_png
from .v2 import _post

SB = ("https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard"
      "?seasontype={}&week={}&groups=80&limit=400")
CONF_LOGO = "https://a.espncdn.com/i/teamlogos/ncaa_conf/500/{}.png"
FBS = {"1": "ACC", "4": "Big 12", "5": "Big Ten", "8": "SEC", "9": "Pac-12", "12": "Conference USA", "15": "MAC",
       "17": "Mountain West", "18": "Independent", "37": "Sun Belt", "151": "American"}
P4 = {"1", "4", "5", "8"}
SHORT_CONF = {"Conference USA": "C-USA", "Mountain West": "Mountain West"}


def season_games():
    """{event id: competition} for every completed game with an FBS team, regular season + conference title games
    (playoff games left out)."""
    out = {}
    for st, weeks in ((2, range(1, 17)), (3, range(1, 2))):
        for w in weeks:
            for e in json.loads(_get(SB.format(st, w))).get("events", []):
                c = e["competitions"][0]
                if c["status"]["type"].get("completed") and "College Football Playoff" not in json.dumps(c.get("notes", [])):
                    out[e["id"]] = dict(c, date=e["date"])
    return out


def tables(evs):
    """(conf {team: conference id}, names {team: location}, record {team: [W, L]}, games {team: [(opp, won, margin)]})."""
    conf, names, rec, games = {}, {}, defaultdict(lambda: [0, 0]), defaultdict(list)
    for c in evs.values():
        a, b = c["competitors"]
        for x in (a, b):
            conf[x["team"]["id"]] = x["team"].get("conferenceId")
            names[x["team"]["id"]] = x["team"].get("location") or x["team"]["displayName"]
        for x, y in ((a, b), (b, a)):
            m = int(x["score"]) - int(y["score"])
            rec[x["team"]["id"]][0 if m > 0 else 1] += 1
            games[x["team"]["id"]].append((y["team"]["id"], m > 0, m))
    return conf, names, rec, games


def schedule(team, conf, rec, games):
    """Opponents' combined W-L (FBS opponents only, minus their games vs `team`), FCS games, winning-record opponents."""
    ow = ol = fcs = good = 0
    for o, won, _ in games[team]:
        if conf.get(o) not in FBS:
            fcs += 1
            continue
        good += rec[o][0] > rec[o][1]                  # finished with a winning record (games vs us included)
        w, l_ = rec[o]
        w, l_ = (w, l_ - 1) if won else (w - 1, l_)
        ow, ol = ow + w, ol + l_
    return {"ow": ow, "ol": ol, "pct": ow / (ow + ol) if ow + ol else 0.0, "fcs": fcs, "good": good,
            "fbs_games": sum(1 for o, _, _ in games[team] if conf.get(o) in FBS)}


def conference_vs_p4(evs, conf, nd_id):
    """{conference name: [W, L]} in non-conference games against Power 4 teams and Notre Dame (FBS vs FBS only)."""
    out = defaultdict(lambda: [0, 0])
    for c in evs.values():
        a, b = c["competitors"]
        ca, cb = conf[a["team"]["id"]], conf[b["team"]["id"]]
        if ca not in FBS or cb not in FBS or (ca == cb and ca != "18"):
            continue
        for x, y, cx, cy in ((a, b, ca, cb), (b, a, cb, ca)):
            if cx == "18":
                continue
            if cy in P4 or y["team"]["id"] == nd_id:
                out[FBS[cx]][0 if int(x["score"]) > int(y["score"]) else 1] += 1
    return out


def conf_card(title, hl, sub, rows, source, p=1.0):
    """rows: [dict(name, logo, w, l)] best first. One bar per conference: win % in those games, record on the right."""
    css = """<style>
.cz{flex:1;display:flex;flex-direction:column;justify-content:center;gap:16px;margin-top:20px;min-height:0}
.cr{display:grid;grid-template-columns:70px 230px 1fr 118px;align-items:center;gap:16px;height:74px}
.cl{width:70px;height:70px;display:flex;align-items:center;justify-content:center}
.cn{font-weight:800;font-size:31px;white-space:nowrap;line-height:1}
.cn small{display:block;font-size:22px;color:#6B7280;margin-top:5px}
.ct{height:44px;background:#EEF0F4;border-radius:10px;overflow:hidden}
.cb{height:100%;border-radius:10px;display:flex;align-items:center;justify-content:flex-end;
    font-family:"Baloo 2";font-weight:800;font-size:26px;color:#fff}
.cv{font-family:"Baloo 2";font-weight:800;font-size:40px;text-align:right;line-height:1}
</style>"""
    out = []
    for k, r in enumerate(rows):
        n = r["w"] + r["l"]
        pct = r["w"] / n if n else 0
        q = max(0.0, min(1.0, (p - 0.08 * k) / 0.35))
        col = "#16A34A" if pct >= .5 else "#F59E0B" if pct >= .25 else "#DC2626"
        bar = (f'<div class="cb" style="width:{(max(6, 100 * pct) if pct else 0) * q:.1f}%;background:{col};padding-right:{12 if pct else 0}px">'
               f'{round(100 * pct) if pct >= .12 else ""}{"%" if pct >= .12 else ""}</div>')
        out.append(f'<div class="cr" style="opacity:{min(1, q * 2):.2f}"><div class="cl">{L._logo(r["logo"], r["name"], 70, 100)}</div>'
                   f'<div class="cn">{escape(r["name"])}<small>{escape(r.get("sub", ""))}</small></div>'
                   f'<div class="ct">{bar}</div><div class="cv" style="color:{col}">{r["w"]}-{r["l"]}</div></div>')
    fs, t = L._title(title, hl, size=96)
    body = f'''{css}<div class="t" style="--hl:#DC2626;font-size:{fs}px">{t}</div><div class="s">{escape(sub)}</div>
<div class="cz">{"".join(out)}</div>'''
    return L._page(body, True, source)


# ---------------------------------------------------------------- the three computer ratings
FPI = ("https://site.web.api.espn.com/apis/fitt/v3/sports/football/college-football/powerindex"
       "?region=us&lang=en&season={}&limit=200")
TR = "https://www.teamrankings.com/college-football/ranking/schedule-strength-by-other"
STANDINGS = "https://site.api.espn.com/apis/v2/sports/football/college-football/standings?group=80&season={}"
TR_ALIAS = {"mississippi": "ole miss", "miami fl": "miami", "southern california": "usc", "s california": "usc",
            "fla atlantic": "florida atlantic", "fla international": "florida international", "fiu": "florida international",
            "app state": "appalachian state", "appalachian st": "appalachian state", "ul lafayette": "louisiana",
            "la lafayette": "louisiana", "ul monroe": "ul monroe", "u mass": "umass", "massachusetts": "umass",
            "central florida": "ucf", "brigham young": "byu", "texas christian": "tcu", "louisiana state": "lsu",
            "southern methodist": "smu", "n carolina": "north carolina", "nc state": "nc state", "n carolina st": "nc state",
            "connecticut": "uconn", "hawaii": "hawai'i", "san jose st": "san jose state", "sam houston st": "sam houston"}


def _key(name):
    k = name.lower().replace("(fl)", "fl").replace("(oh)", "oh").replace(".", "").replace("&amp;", "&").strip()
    k = re.sub(r"\s+", " ", k)
    k = re.sub(r"\bst$", "state", k)
    return TR_ALIAS.get(k, k)


def fpi_sos(season):
    """(last updated, {team id: ESPN FPI strength-of-schedule rank})."""
    d = json.loads(_get(FPI.format(season)))
    cats = {c["name"]: c["names"] for c in d["categories"]}
    out = {}
    for t in d["teams"]:
        cv = {c["name"]: dict(zip(cats[c["name"]], c.get("values", []))) for c in t["categories"]}
        v = cv.get("resume", {}).get("avgsosrank")
        if v:
            out[t["team"]["id"]] = int(v)
    return d.get("lastUpdated"), out


def tr_sos():
    """[(rank, team name, 'W-L')] from TeamRankings' strength-of-schedule table (the one with Rank/Team/Rating)."""
    s = _get(TR).decode("utf-8", "replace")
    for t in re.findall(r"<table[^>]*>(.*?)</table>", s, re.S):
        head = [re.sub(r"<[^>]+>", "", h).strip() for h in re.findall(r"<th[^>]*>(.*?)</th>", t, re.S)]
        if head[:3] != ["Rank", "Team", "Rating"]:
            continue
        out = []
        for r in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S):
            c = [re.sub(r"<[^>]+>", "", x).strip() for x in re.findall(r"<td[^>]*>(.*?)</td>", r, re.S)]
            m = re.match(r"(.+?)\s*\((\d+-\d+)\)$", c[1]) if len(c) >= 3 else None
            if m:
                out.append((int(c[0]), m.group(1), m.group(2)))
        return out
    raise DataError("TeamRankings: strength-of-schedule table not found (page changed?)")


def srs(evs, conf):
    """({FBS team: SRS rating}, max change on the last pass). FBS vs FBS games only, damped iteration, mean 0."""
    fbs = {t for t, c in conf.items() if c in FBS}
    g = defaultdict(list)
    for c in evs.values():
        a, b = c["competitors"]
        ia, ib = a["team"]["id"], b["team"]["id"]
        if ia in fbs and ib in fbs:
            m = int(a["score"]) - int(b["score"])
            g[ia].append((ib, m))
            g[ib].append((ia, -m))
    r, delta = {t: 0.0 for t in g}, 0.0
    for _ in range(2000):
        new = {t: 0.5 * r[t] + 0.5 * sum(m + r[o] for o, m in gs) / len(gs) for t, gs in g.items()}
        mean = sum(new.values()) / len(new)
        new = {t: v - mean for t, v in new.items()}
        delta = max(abs(new[t] - r[t]) for t in r)
        r = new
        if delta < 1e-6:
            break
    return r, delta


def srs_schedule_rank(ratings, conf, games):
    """{FBS team: rank of its opponents' average SRS (1 = toughest)}; an FCS opponent counts as the lowest FBS rating."""
    floor = min(ratings.values())
    avg = {t: sum(ratings.get(o, floor) if conf.get(o) in FBS else floor for o, _, _ in games[t]) / len(games[t])
           for t in ratings}
    order = sorted(avg, key=lambda t: -avg[t])
    return {t: k + 1 for k, t in enumerate(order)}


def _spearman(a, b):
    n = len(a)
    ra = {k: i for i, k in enumerate(sorted(a, key=a.get))}
    rb = {k: i for i, k in enumerate(sorted(b, key=b.get))}
    return 1 - 6 * sum((ra[k] - rb[k]) ** 2 for k in a) / (n * (n * n - 1)) if n > 2 else 1.0


def membership(season):
    """{team id: conference id} from ESPN's standings feed (a second ESPN source for who's in which conference)."""
    d = json.loads(_get(STANDINGS.format(season)))
    out = {}

    def walk(node, cid):
        for e in node.get("standings", {}).get("entries", []):
            out[e["team"]["id"]] = cid
        for ch in node.get("children", []):
            walk(ch, cid)
    for c in d.get("children", []):
        walk(c, str(c.get("id")))
    return out


def _ncaa_wl():
    """{normalized school: (W, L)} from NCAA.com's official FBS Winning Percentage table (stat 742), every page."""
    out, page = {}, ""
    for i in range(1, 6):
        s = _get(X.NCAA_STATS.format(742, page)).decode("utf-8", "replace")
        head = re.search(r"<thead>(.*?)</thead>", s, re.S)
        cols = [re.sub(r"<[^>]+>", "", c).strip() for c in re.findall(r"<th[^>]*>(.*?)</th>", head.group(1), re.S)] if head else []
        if not {"Team", "W", "L"} <= set(cols):
            raise DataError(f"NCAA.com winning percentage: table columns changed ({cols})")
        for r in re.findall(r"<tr>(.*?)</tr>", re.search(r"<tbody>(.*?)</tbody>", s, re.S).group(1), re.S):
            cells = [re.sub(r"<[^>]+>", "", c).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", r, re.S)]
            if len(cells) == len(cols):
                row = dict(zip(cols, cells))
                out[X._ncaa_norm(row["Team"])] = (int(row["W"]), int(row["L"]))
        if f"/team/742/p{i + 1}\"" not in s:
            break
        page = f"/p{i + 1}"
    return out


def _season_checks(rep, evs, conf, season):
    """Every FBS team's W-L from the scoreboard equals NCAA.com's official record (so every game's winner is right);
    games played match and points within a few (stat corrections can differ by a safety or a TD between the two sites
    without changing who won); conferences match ESPN's standings."""
    so, sd, wl = X._ncaa_table(27), X._ncaa_table(28), _ncaa_wl()
    agg = defaultdict(lambda: [0, 0, 0, 0])
    thru = X.ncaa_through()
    late = defaultdict(int)
    for c in evs.values():
        a, b = c["competitors"]
        if X.et_day(c["date"]) > thru:                 # NCAA.com hasn't added this game day yet
            for x in (a, b):
                late[x["team"]["id"]] += 1
            continue
        for x, y in ((a, b), (b, a)):
            s = agg[x["team"]["id"]]
            s[0], s[1], s[2] = s[0] + 1, s[1] + int(x["score"]), s[2] + int(y["score"])
            s[3] += int(x["score"]) > int(y["score"])
    fbs = [t for t in conf if conf[t] in FBS]
    names = {}
    for c in evs.values():
        for x in c["competitors"]:
            names[x["team"]["id"]] = x["team"].get("location") or x["team"]["displayName"]
    found = 0
    for t in fbs:
        k = X._ncaa_norm(names[t])
        if k not in so or k not in sd or k not in wl:
            continue
        found += 1
        X.lag_check(rep, names[t], late[t], thru)
        g, pf, pa, w = agg[t]
        rep.require(wl[k] == (w, g - w), f"sos: {names[t]} record matches NCAA.com", f"ESPN {w}-{g - w} vs NCAA.com {wl[k]}")
        rep.require(so[k][0] == g == sd[k][0] and abs(so[k][1] - pf) <= 8 and abs(sd[k][1] - pa) <= 8,
                    f"sos: {names[t]} games match NCAA.com, points within 8",
                    f"ESPN {g} g {pf}-{pa} vs NCAA.com {so[k]} / {sd[k]}")
        rep.expect(so[k] == (g, pf) and sd[k] == (g, pa), f"sos: {names[t]} points match NCAA.com exactly",
                   f"ESPN {pf}-{pa} vs NCAA.com {so[k][1]}-{sd[k][1]}")
    rep.require(found >= len(fbs) - 6, "sos: nearly every FBS team found on NCAA.com", f"{found} of {len(fbs)}")
    mem = membership(season)
    wrong = [names[t] for t in fbs if mem.get(t) != conf[t]]
    rep.require(not wrong, "sos: every team's conference matches ESPN's standings", ", ".join(wrong[:8]))
    rep.require(len(fbs) >= 130, "sos: a full FBS season", f"{len(fbs)} FBS teams")


# ---------------------------------------------------------------- post 1: the schedule scatter
QUADS = ("Tough & dominant", "Soft & dominant", "Tough & close", "Soft & close")


def sos_scatter(out_dir):
    rep = C.Report("sos scatter")
    today = CP._today()
    season = CP._season(today)
    key = f"cfp-sos-scatter-{season}"
    already_posted(key)
    F = CP.saved_field(season) or CP.playoff_field(rep, today)
    from . import season_grid as G
    rows = G.build_rows(F, rep, F["records"])                  # records vs the final ranking, points vs NCAA.com
    evs = season_games()
    conf, names, rec, games = tables(evs)
    updated, fpi = fpi_sos(season)
    last_game = max(c["date"] for c in evs.values())
    rep.require(updated and updated[:16] >= last_game[:16], "sos: ESPN FPI updated after the last game of the season",
                f"FPI {updated} vs last game {last_game}")
    tr = tr_sos()
    tr_by = defaultdict(list)
    for rank, nm, wl in tr:
        tr_by[_key(nm)].append((rank, wl))
    ratings, delta = srs(evs, conf)
    rep.require(delta < 1e-3, "sos: SRS ratings converged", f"last change {delta:.5f}")
    srank = srs_schedule_rank(ratings, conf, games)
    pts, info = [], []
    for r in rows:
        t = r["id"]
        w, l_ = rec[t]
        rep.require(len(games[t]) == len(r["games"]), f"sos: {r['name']} same games on ESPN's scoreboard and schedule",
                    f"{len(games[t])} vs {len(r['games'])}")
        cand = tr_by.get(_key(r["name"]), [])
        rep.require(len(cand) == 1, f"sos: {r['name']} found once on TeamRankings", f"{cand}")
        if len(cand) != 1:
            continue
        rep.require(cand[0][1] == f"{w}-{l_}", f"sos: {r['name']} record on TeamRankings is up to date",
                    f"TeamRankings {cand[0][1]} vs ESPN {w}-{l_}")
        if not rep.require(t in fpi and t in srank, f"sos: {r['name']} has ESPN FPI and SRS schedule ranks", ""):
            continue
        three = (fpi[t], cand[0][0], srank[t])
        fm = [m for o, _, m in games[t] if conf.get(o) in FBS]
        info.append(dict(r, three=three, avg=sum(three) / 3, fbs_margin=sum(fm) / len(fm)))
    if not rep.ok:
        raise DataError("Schedule scatter checks failed: " + "; ".join(i["detail"] for i in rep.blocked)[:300])
    a, b, c3 = ({i["id"]: i["three"][k] for i in info} for k in range(3))
    for (x, y), lab in (((a, b), "ESPN FPI vs TeamRankings"), ((a, c3), "ESPN FPI vs SRS"), ((b, c3), "TeamRankings vs SRS")):
        rho = _spearman(x, y)
        rep.expect(rho >= 0.4, f"sos: {lab} broadly agree on the field (rank correlation)", f"{rho:.2f}")
    n_fbs = sum(1 for t in conf if conf[t] in FBS)
    for i in info:
        pts.append({"x": i["avg"], "y": i["fbs_margin"], "abbr": i["short"][:4], "logo": i["logo"], "color": "#3A4A6B"})
    ax, ay = sum(q["x"] for q in pts) / len(pts), sum(q["y"] for q in pts) / len(pts)
    hard = sorted(info, key=lambda i: i["avg"])
    nthru = X.ncaa_through()
    lag_thru = nthru if any(X.et_day(g["date"]) > nthru for i in info for g in i["games"]) else None
    sd = lambda i: f"({i['seed']}) " if i["seeded"] else f"No. {i['seed']} "
    cap = "\n".join([
        f"Strength of schedule, settled by the computers 🤖 Toughest in the playoff field: {hard[0]['short']}. "
        f"Softest: {hard[-1]['short']}.", "",
        "Schedule rank of all 12 playoff teams (1 = toughest of " + str(n_fbs) + " FBS teams), ESPN FPI · TeamRankings · SRS:",
        *[f"{sd(i)}{i['short']}: {i['avg']:.0f} ({CP.th(i['three'][0])} · {CP.th(i['three'][1])} · {CP.th(i['three'][2])})"
          for i in hard], "",
        "Why not just opponents' records? A conference that beats up on itself pads everyone's record. These three "
        "computer ratings judge each opponent by how good it actually is, including how its conference did outside the "
        "league.", "",
        "Up = average margin vs FBS teams. Right = tougher schedule.", "",
        "Who's played somebody, and who hasn't? 👇",
        "📤 Send this to the fan who says their team's schedule was brutal.", "",
        f"Schedule ranks: ESPN's FPI, TeamRankings, and the Simple Rating System (SRS, computed from every FBS score: "
        f"margin adjusted for opponent). Margins: ESPN game-by-game scores; every team's points "
        f"{'through ' + format(lag_thru, '%b') + ' ' + str(lag_thru.day) + ' ' if lag_thru else ''}match NCAA.com and "
        f"every record matches the final CFP ranking.",
        X.TAGS + " #strengthofschedule"])
    C.caption(rep, cap)
    from . import teamreply as TR_
    TR_.save(out_dir, "cfb", [(i["id"], i["name"], f"{sd(i)}{i['name']}: schedule rank {i['avg']:.0f} of {n_fbs} (ESPN FPI "
                               f"{CP.th(i['three'][0])}, TeamRankings {CP.th(i['three'][1])}, SRS {CP.th(i['three'][2])}), "
                               f"{i['fbs_margin']:+.1f} a game vs FBS teams.") for i in info], what="strength of schedule")
    hi = max(q["x"] for q in pts)
    ticks = [v for v in (1, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100) if v <= hi + 10]
    return _post(out_dir, key, "sos_scatter", lambda p: L.scatter(
        "Who's Played\n{hl}?", "Anybody", f"Schedule rank of {n_fbs} FBS teams, 3 computer ratings averaged", pts,
        "Schedule rank  (1 = toughest) →", "Avg. margin vs FBS teams →", "ESPN FPI · TeamRankings · SRS",
        (ax, ay), QUADS, p=p, flip_x=True, flip_y=False, ticks=ticks), cap, rep, hold=6.0)


# ---------------------------------------------------------------- post 2: the conference card
def sos_conf(out_dir):
    rep = C.Report("sos conference")
    today = CP._today()
    season = CP._season(today)
    key = f"cfb-conf-vs-p4-{season}"
    already_posted(key)
    evs = season_games()
    conf, names, rec, games = tables(evs)
    if not any("Championship" in json.dumps(c.get("notes", [])) for c in evs.values()):
        raise DataError("No conference title games in the results yet.")
    _season_checks(rep, evs, conf, season)
    nd = [t for t in names if names[t] == "Notre Dame"]
    rep.require(len(nd) == 1 and conf.get(nd[0]) == "18", "sos: Notre Dame found (independent)", f"{nd}")
    if not rep.ok:
        raise DataError("Conference card checks failed: " + "; ".join(i["detail"] for i in rep.blocked)[:300])
    cv = conference_vs_p4(evs, conf, nd[0])
    cid = {v: k for k, v in FBS.items()}
    rows = sorted(({"name": SHORT_CONF.get(c, c), "full": c, "logo": logo_uri(cid[c], "ncaa_conf"), "w": w, "l": l_}
                   for c, (w, l_) in cv.items() if c != "Independent"), key=lambda r: (-r["w"] / max(1, r["w"] + r["l"]), -r["w"]))
    rep.require(len(rows) >= 10, "sos: every conference has games vs Power 4 teams", f"{len(rows)}")
    by = {r["full"]: r for r in rows}
    wl = lambda c: f"{by[c]['w']}-{by[c]['l']}"
    g5 = [r for r in rows if r["full"] not in ("SEC", "Big Ten", "Big 12", "ACC")]
    g5w, g5l = sum(r["w"] for r in g5), sum(r["l"] for r in g5)
    cap = "\n".join([
        f"Is the ACC actually weak? Against Power 4 teams outside its league, it went {wl('ACC')}. "
        f"The Big Ten went {wl('Big Ten')}. The SEC: {wl('SEC')}. 👀", "",
        *[f"{r['name']}: {r['w']}-{r['l']}" for r in rows], "",
        f"The six Group of 5 conferences combined: {g5w}-{g5l}.", "",
        "Every conference's non-conference games against SEC, Big Ten, Big 12 and ACC teams and Notre Dame, regular "
        "season, FBS only (conference games and FCS games left out). Head to head is the cleanest way to compare leagues "
        "that don't play each other much.", "",
        "Which conference is overrated? 👇",
        "📤 Send this to the fan who says their conference is the toughest in America.", "",
        "Data: ESPN scores; every FBS team's games and points match NCAA.com's official tables, and every team's "
        "conference matches ESPN's standings.",
        "#collegefootball #cfb #sec #bigten #acc"])
    C.caption(rep, cap)
    return _post(out_dir, key, "sos_conf", lambda p: conf_card(
        "Which Conference Is\n{hl}?", "Actually Weak", "Non-conference record vs. Power 4 teams (and Notre Dame)", rows,
        "ESPN scores · checked vs NCAA.com", p=p), cap, rep, hold=6.0)


# ---------------------------------------------------------------- the Stories (owner: "throw one story on there or two")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _story(out_dir, main_key, job):
    """A simple Story after the main post: its cover, full screen, with a 'new on our page' pill. Waits for the post."""
    posted = json.load(open(os.path.join(ROOT, "posted.json")))
    skey = f"{main_key}-story"
    if skey in posted:
        raise NoContent(f"{skey} already posted")
    p = posted.get(main_key)
    if not p or not p.get("posted_at"):
        raise DataError(f"{main_key} isn't posted yet; the Story waits for it.")
    day = datetime.fromisoformat(p["posted_at"]).astimezone(CP.PT).strftime("%Y-%m-%d")
    cover = os.path.join(ROOT, "media", f"{day}_{job}", f"{job}_cover.jpg")
    rep = C.Report(f"{job} story")
    if not rep.require(os.path.exists(cover), "story: the post's cover is saved", cover):
        raise DataError("Story: cover image missing.")
    path = os.path.join(out_dir, f"{job}_story.png")
    html_to_png(story_html(cover), path, "story")
    C.image(rep, path, "story")
    return Post(key=skey, caption=f"Story for {main_key}", images=[{"story": path}], media="story", checks=rep)


def story_html(cover):
    """The post's chart (its cover, trimmed to the chart and scaled to 92%) under a 'NEW on our page' pill, all inside
    Instagram's Story safe zone (clear of the name bar at the top and the reply bar at the bottom)."""
    mime = "image/png" if cover.endswith(".png") else "image/jpeg"
    uri = f"data:{mime};base64," + base64.b64encode(open(cover, "rb").read()).decode()
    return f'''<!doctype html><html><head><meta charset="utf-8">{L.FONTS}<style>
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:1080px;height:1920px;overflow:hidden;background:#FBFCFF}}
.crop{{position:absolute;top:290px;left:43px;width:994px;height:1417px;overflow:hidden;border-radius:28px;
      box-shadow:0 6px 30px rgba(31,41,55,.12)}}
.crop img{{position:absolute;top:-147px;left:0;width:994px;height:1766px}}
.pill{{position:absolute;top:190px;left:50%;transform:translateX(-50%);background:#1F2937;color:#fff;
      font-family:"Baloo 2",Arial,sans-serif;font-weight:800;font-size:40px;padding:8px 32px;border-radius:999px;white-space:nowrap}}
.pill b{{color:#FDE047}}</style></head><body><div class="pill"><b>NEW</b> on our page · tap @sharp_charts</div>
<div class="crop"><img src="{uri}"></div></body></html>'''


def sos_scatter_story(out_dir):
    return _story(out_dir, f"cfp-sos-scatter-{CP._season(CP._today())}", "sos_scatter")


def sos_conf_story(out_dir):
    return _story(out_dir, f"cfb-conf-vs-p4-{CP._season(CP._today())}", "sos_conf")


X.BUILDERS.update({"sos_scatter": sos_scatter, "sos_conf": sos_conf, "sos_scatter_story": sos_scatter_story,
                   "sos_conf_story": sos_conf_story})
