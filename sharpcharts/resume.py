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


def chart(title, hl, sub, rows, source, p=1.0):
    css = """<style>
.rz{display:flex;flex-direction:column;gap:5px;margin-top:22px}
.rr{display:grid;grid-template-columns:40px 42px 200px 1fr 84px;align-items:center;gap:10px;height:37px}
.rr .k{font-family:"Baloo 2";font-weight:800;font-size:24px;color:#9CA3AF;text-align:right}
.rr .lg{width:40px;height:40px;display:flex;align-items:center;justify-content:center}
.rr .nm{font-weight:800;font-size:25px;white-space:nowrap;overflow:hidden}
.rr .tr{height:26px;background:#EEF0F4;border-radius:7px;overflow:hidden}
.rr .br{height:100%;border-radius:7px}
.rr .v{font-family:"Baloo 2";font-weight:800;font-size:30px;text-align:right;line-height:1}
.rr .none{font-size:20px;color:#9CA3AF;font-weight:800;padding-left:10px;line-height:26px}
</style>"""
    top = max((r["w"] for r in rows), default=1) or 1
    out = []
    for k, r in enumerate(rows):
        op = max(0.0, min(1.0, (p - 0.5 * k / len(rows)) / 0.25))
        played = r["w"] + r["l"]
        color = GREEN if played and not r["l"] else (RED if played and not r["w"] else BLUE)
        bar = (f'<div class="br" style="width:{max(4, 100 * r["w"] / top):.0f}%;background:{color}"></div>' if r["w"] else
               f'<div class="none">{"no wins" if played else "hasn’t played one"}</div>')
        out.append(f'<div class="rr" style="opacity:{op:.2f}"><div class="k">{r["rank"]}</div>'
                   f'<div class="lg">{L._logo(r["logo"], r["name"], 40, 100)}</div><div class="nm">{escape(_short(r))}</div>'
                   f'<div class="tr">{bar}</div><div class="v" style="color:{color if played else GRAY}">{r["w"]}-{r["l"]}</div></div>')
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


BUILDERS = {"cfp_resume": cfp_resume}
