"""Who's beaten anybody good? (owner, Dec 1: "can you view this IG post? I was thinking we should make something
similar but for college football!" — an NFL chart of every team's record vs opponents above .500, 8.3K likes.)

College version: every team in the current CFP Top 25, by its record against the other teams in that same Top 25.
Checks:
  - the ranking itself: ESPN's CFP poll must match collegefootballplayoff.com team by team (cfp.checked_ranking)
  - each team's overall W-L, counted from its ESPN schedule, must equal the record on the official CFP ranking
  - every Top 25 vs Top 25 game must appear in BOTH teams' schedules with opposite results
"""
from datetime import datetime
from html import escape
from zoneinfo import ZoneInfo

from . import cfp as X
from . import checks as C
from . import light as L
from .logos import logo_uri
from .posts import DataError
from .v2 import _post

ET = ZoneInfo("America/New_York")
GREEN, BLUE, GRAY, RED = "#16A34A", "#2563EB", "#9CA3AF", "#DC2626"
SHORT = {"Southern California": "USC", "Louisiana State": "LSU", "Texas Christian": "TCU", "Brigham Young": "BYU",
         "Central Florida": "UCF", "Southern Methodist": "SMU", "Mississippi State": "Miss. State",
         "North Carolina State": "NC State", "Florida State": "Florida St.", "Oklahoma State": "Oklahoma St.",
         "South Carolina": "S. Carolina", "North Carolina": "N. Carolina", "James Madison": "JMU"}


def _short(r):
    n = r["name"]
    return SHORT.get(n) or (r.get("abbr") if len(n) > 13 and r.get("abbr") else n)


def _results(team_id, before):
    """[(opponent id, won?, event id)] for every game completed before the ranking came out (regular + postseason)."""
    events, _ = X._team_events(team_id)
    out = []
    for e in events:
        comp = e["competitions"][0]
        # Dec 5: game days in Eastern time. A Saturday-night title game is already Sunday in UTC, so comparing UTC
        # dates to the Selection Sunday ranking dropped it (and every title-game team's record would fail to match).
        day = datetime.fromisoformat(e["date"].replace("Z", "+00:00")).astimezone(ET).date()
        if not comp["status"]["type"].get("completed") or day >= before:
            continue
        me = next(c for c in comp["competitors"] if c["team"]["id"] == str(team_id))
        op = next(c for c in comp["competitors"] if c["team"]["id"] != str(team_id))
        out.append((op["team"]["id"], bool(me.get("winner")), e["id"]))
    return out


def chart(title, hl, sub, rows, source, p=1.0, kw=40, pct=False, rh=37):
    """kw: width of the left column (CFP rank; the NFL version shows each team's overall record there).
    pct=True (NFL): bar length = win % vs good teams, green if winning, red if losing, blue if even. rh: row height."""
    css = """<style>
.rz{display:flex;flex-direction:column;gap:5px;margin-top:22px}
.rr{display:grid;grid-template-columns:KWpx 42px 200px 1fr 84px;align-items:center;gap:10px;height:RHpx}
.rr .k{font-family:"Baloo 2";font-weight:800;font-size:24px;color:#9CA3AF;text-align:right}
.rr .lg{width:40px;height:40px;display:flex;align-items:center;justify-content:center}
.rr .nm{font-weight:800;font-size:25px;white-space:nowrap;overflow:hidden}
.rr .tr{height:26px;background:#EEF0F4;border-radius:7px;overflow:hidden}
.rr .br{height:100%;border-radius:7px}
.rr .v{font-family:"Baloo 2";font-weight:800;font-size:30px;text-align:right;line-height:1}
.rr .none{font-size:20px;color:#9CA3AF;font-weight:800;padding-left:10px;line-height:26px}
</style>""".replace("KW", str(kw)).replace("RH", str(rh))
    top = max((r["w"] for r in rows), default=1) or 1
    out = []
    for k, r in enumerate(rows):
        op = max(0.0, min(1.0, (p - 0.5 * k / len(rows)) / 0.25))
        played = r["w"] + r["l"]
        color = GREEN if played and not r["l"] else (RED if played and not r["w"] else BLUE)
        width = 100 * r["w"] / top
        if pct:
            played = played + r.get("t", 0)
            color = GREEN if r["w"] > r["l"] else (RED if r["w"] < r["l"] else BLUE)
            width = 100 * (r["w"] + r.get("t", 0) / 2) / max(1, played)
        bar = (f'<div class="br" style="width:{max(4, width):.0f}%;background:{color}"></div>' if r["w"] else
               f'<div class="none">{"no wins" if played else "hasn’t played one"}</div>')
        out.append(f'<div class="rr" style="opacity:{op:.2f}"><div class="k">{r["rank"]}</div>'
                   f'<div class="lg">{L._logo(r["logo"], r["name"], 40, 100)}</div><div class="nm">{escape(_short(r))}</div>'
                   f'<div class="tr">{bar}</div><div class="v" style="color:{color if played else GRAY}">{r["w"]}-{r["l"]}{"-" + str(r["t"]) if r.get("t") else ""}</div></div>')
    fs, t = L._title(title, hl, size=88)
    body = f'''{css}<div class="t" style="--hl:{RED};font-size:{fs}px">{t}</div><div class="s">{escape(sub)}</div>
<div class="rz">{"".join(out)}</div>'''
    return L._page(body, True, source)


def cfp_resume(out_dir):
    rep = C.Report("cfp resume")
    released, rank = X.checked_ranking(rep)
    key = f"cfp-resume-{released:%Y-%m-%d}"
    X.already_posted(key)
    ids = {r["id"] for r in rank}
    res = {r["id"]: _results(r["id"], released) for r in rank}
    for r in rank:
        w = sum(1 for _, won, _ in res[r["id"]] if won)
        l_ = len(res[r["id"]]) - w
        rep.require(f"{w}-{l_}" == r["record"], f"resume: {r['name']} schedule adds up to its CFP record",
                    f"schedule {w}-{l_} vs ranking {r['record']}")
    seen = {}
    for a in ids:
        for op, won, ev in res[a]:
            if op in ids:
                seen.setdefault(ev, {})[a] = won
    for ev, sides in seen.items():
        rep.require(len(sides) == 2 and sum(sides.values()) == 1, f"resume: game {ev} appears in both schedules, one winner",
                    f"{sides}")
    if not rep.ok:
        raise DataError("Résumé chart checks failed: " + "; ".join(i["detail"] for i in rep.blocked)[:300])
    rows = []
    for r in rank:
        w = sum(1 for op, won, _ in res[r["id"]] if op in ids and won)
        l_ = sum(1 for op, won, _ in res[r["id"]] if op in ids and not won)
        rows.append({"rank": r["rank"], "name": r["name"], "abbr": r.get("abbr", ""), "id": r["id"], "w": w, "l": l_, "record": r["record"],
                     "logo": logo_uri(r["id"], "ncaa")})
    rows.sort(key=lambda r: (-r["w"], r["l"], r["rank"]))
    none = [r for r in rows if r["w"] == 0]
    perfect = [r for r in rows if r["w"] and not r["l"]]
    best = rows[0]
    title, hl = "Who's Beaten\n{hl}?", "Anybody Good"
    # Dec 2 (owner: "make it extra obvious because people miss this sort of thing"): fans read "vs ranked teams" as
    # ranked WHEN THEY PLAYED (Texas 5-0) instead of ranked NOW (Texas 3-2). Say it on the card and in the caption.
    sub = f"Record vs teams ranked NOW ({released:%b} {released.day} CFP Top 25), not when they played"
    nm = lambda r: f"No. {r['rank']} {r['name']}"
    wl = lambda r: f"{nm(r)} ({r['w']}-{r['l']})"
    perfect_s = ", ".join(wl(r) for r in perfect) or "nobody"
    none_s = ", ".join(wl(r) for r in none) or "nobody"
    cap = "\n".join([
        f"{len(none)} of the CFP Top 25 haven't beaten a single other Top 25 team 👀" if len(none) >= 3 else
        f"Who's actually beaten anybody good? 👀",
        "",
        f"🏆 Most Top 25 wins: {nm(best)}, {best['w']}-{best['l']}",
        f"🟢 Perfect vs the Top 25: {perfect_s}",
        f"🔴 No wins vs the Top 25: {none_s}",
        "",
        "Heads up: this counts teams in THIS WEEK'S Top 25, not teams that were ranked when they played. A win over a "
        "team that's fallen out doesn't count; a loss to a team that's climbed in does.",
        "",
        "Whose résumé is the real deal, and whose is built on cupcakes? 👇",
        "📤 Send this to the fan who swears their team has a playoff résumé.",
        "",
        f"Every team's record against the other 24 teams in the College Football Playoff committee's ranking of "
        f"{released:%B} {released.day}. Data: ESPN schedules; each team's results add up to its record on the official "
        f"ranking, and every Top 25 game is checked in both teams' schedules.",
        X.TAGS + " #cfbplayoff",
    ])
    C.caption(rep, cap)
    from . import teamreply as TR
    TR.save(out_dir, "cfb", [(r["id"], r["name"], f"No. {r['rank']} {r['name']}: {r['w']}-{r['l']} vs teams in this week's "
                              f"CFP Top 25 (ranked now, not when they played).") for r in rows], what="record vs the Top 25")
    return _post(out_dir, key, "cfp_resume", lambda p: chart(
        title, hl, sub, rows, "CFP ranking · ESPN schedules", p=p), cap, rep, hold=7.0)


def nfl_resume(ctx, out_dir, sizes=None):
    """Dec 7 (Jarvis weekly review): the NFL version of the owner's Dec 1 idea (an NFL "record vs teams above .500"
    chart did 8.3K likes; our college version got 43K views and 33 comments). Every NFL team at .500 or better (the
    playoff race, same cut as the December offense/defense scatter), by its record against teams with a winning record
    right now. Data: nflverse finals, every score verified vs ESPN (ctx.report). Checks:
      - each team's games add up to its season record (stats.nfl_teams)
      - each team's record vs winning teams + vs everyone else = its overall record
      - league-wide, wins over winning teams = losses suffered by winning teams (and the reverse), game by game
    """
    from . import data as D
    from .logos import logo_uri
    from .stats import NFL_DATA, NFL_TAGS, nfl_teams
    rep = C.Report("stats nfl resume").extend(ctx.report)
    t = nfl_teams(ctx, rep)
    wk = ctx.thru_week
    good = {a for a, r in t.items() if r["w"] > r["l"]}                       # winning record now (ties don't count)
    vs = {a: {"w": 0, "l": 0, "t": 0, "rw": 0, "rl": 0, "rt": 0} for a in t}
    for g in ctx.finals:
        for k, o in (("home", "away"), ("away", "home")):
            a, b = g[f"{k}_team"], g[f"{o}_team"]
            d = g[f"{k}_score"] - g[f"{o}_score"]
            res = "w" if d > 0 else ("l" if d < 0 else "t")
            vs[a][res if b in good else "r" + res] += 1
    for a, r in t.items():
        v = vs[a]
        rep.require((v["w"] + v["rw"], v["l"] + v["rl"], v["t"] + v["rt"]) == (r["w"], r["l"], r["t"]),
                    f"nfl resume: {a} split adds up to its record", f"{v} vs {r['record']}")
    rep.require(sum(vs[a]["w"] for a in t) == sum(t[g_]["l"] for g_ in good)
                and sum(vs[a]["l"] for a in t) == sum(t[g_]["w"] for g_ in good),
                "nfl resume: wins over winning teams = losses by winning teams", "league-wide totals differ")
    race = [a for a, r in t.items() if r["w"] >= r["l"]]
    rep.require(6 <= len(race) <= 24, "nfl resume: playoff race has a sensible number of teams", f"{len(race)} at .500+")
    if not rep.ok:
        raise DataError("NFL résumé checks failed: " + "; ".join(i["detail"] for i in rep.blocked)[:300])
    nm = lambda a: D.TEAMS[a][0]
    rows = [{"rank": t[a]["record"], "name": nm(a), "id": a, "w": vs[a]["w"], "l": vs[a]["l"], "t": vs[a]["t"],
             "logo": logo_uri(a)} for a in race]
    rows.sort(key=lambda r: (-(r["w"] + r["t"] / 2) / max(1, r["w"] + r["l"] + r["t"]), -r["w"], r["l"], r["name"]))
    rec = lambda r: f"{r['w']}-{r['l']}" + (f"-{r['t']}" if r["t"] else "")
    winning = [r for r in rows if r["w"] > r["l"]]
    losing = [r for r in rows if r["w"] < r["l"]]
    even = [r for r in rows if r["w"] == r["l"]]
    none = [r for r in rows if r["w"] == 0 and r["l"] + r["t"] > 0]
    n = len(winning)
    title, hl = "Who's Beaten\n{hl}?", "Anybody Good"
    sub = f"Record vs teams with a WINNING record now · thru Wk {wk}"
    lst = lambda xs: ", ".join(f"{r['name']} ({rec(r)})" for r in xs) or "nobody"
    cap = "\n".join([
        f"Only {n} of the {len(rows)} NFL teams at .500 or better have a winning record against winning teams 👀"
        if n <= len(rows) // 2 else
        f"{n} of the {len(rows)} NFL teams at .500 or better have a winning record against winning teams 👀",
        "",
        f"🟢 Winning record vs winning teams: {lst(winning)}",
        *( [f"⚪ Even vs winning teams: {lst(even)}"] if even else [] ),
        f"🔴 Losing record vs winning teams: {lst(losing)}",
        *( [f"😬 Haven't beaten one yet: {', '.join(r['name'] for r in none)}"] if none else [] ),
        "",
        "Heads up: \"winning teams\" means teams with a winning record NOW, not when they played. The number on the "
        "left is each team's overall record.",
        "",
        "Who's a real contender, and who's padding the record against bad teams? 👇",
        "📤 Send this to the fan who says their team's record speaks for itself.",
        "",
        f"Every NFL team at .500 or better, by its record against teams currently above .500, thru Week {wk}.",
        NFL_DATA,
        NFL_TAGS + " #nflplayoffs",
    ])
    C.caption(rep, cap)
    from . import teamreply as TR
    TR.save(out_dir, "nfl", [(r["id"], r["name"], f"{r['name']}: {rec(r)} vs teams with a winning record right now "
                              f"({r['rank']} overall, thru Week {wk}).") for r in rows], what="record vs winning teams")
    return _post(out_dir, f"{ctx.season}-wk{wk:02d}-st-resume", "st_resume", lambda p: chart(
        title, hl, sub, rows, "nflverse · scores verified vs ESPN", p=p, kw=88, pct=True, rh=37 if len(rows) > 20 else 52), cap, rep, hold=7.0)


BUILDERS = {"cfp_resume": cfp_resume}
BUILDERS_CTX = {"st_resume": nfl_resume}
