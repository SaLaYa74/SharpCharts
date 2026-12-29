"""Who do the flags help? (owner, Dec 29: "theres a lot of chatter about penalties lately. everyone thinks the chiefs have the refs
on their side... lets show what the data shows")

Every team ranked by one number: penalty yards called on its opponents minus penalty yards called on it (+ = the flags have
helped). Accepted penalties only, regular season.
Checks: every team-game's flags and yards come from ESPN's box score and must match nflverse's team stats (at most 1% of team-games
may differ, and then only by one flag and 15 yards); every team has played the same number of games; the league's gaps cancel to
zero. The late-game count comes from nflverse play-by-play, used only if its season total for the Chiefs equals the box scores'.
The card says what the number is; the caption says what it can't show (missed or bad calls, timing)."""
import csv
import gzip
import io
import json
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from html import escape

from . import checks as C
from . import data as D
from . import light as L
from .data import _get
from .posts import DataError, NoContent
from .v2 import _post

SUMMARY = "https://site.api.espn.com/apis/site/v2/sports/football/nfl/summary?event={}"
NFLVERSE = "https://github.com/nflverse/nflverse-data/releases/download/"
FOCUS = "KC"
GREEN, RED = "#15803D", "#DC2626"


def _box(g):
    d = json.loads(_get(SUMMARY.format(g["espn"])))
    out = {}
    for t in d["boxscore"]["teams"]:
        v = {s["name"]: s.get("displayValue") for s in t["statistics"]}.get("totalPenaltiesYards")
        out[t["homeAway"]] = tuple(map(int, v.split("-"))) if v else None
    return g, out


def totals(ctx, rep):
    """{team: dict(g, n, y, on, oy, log)}: own flags / yards, opponents' flags / yards, and each game."""
    with ThreadPoolExecutor(8) as ex:
        games = list(ex.map(_box, ctx.finals))
    rows = csv.DictReader(io.StringIO(_get(f"{NFLVERSE}stats_team/stats_team_week_{ctx.season}.csv", timeout=60).decode()))
    nv = {(int(r["week"]), r["team"]): (int(float(r["penalties"])), int(float(r["penalty_yards"]))) for r in rows if r["season_type"] == "REG"}
    t, diff = defaultdict(lambda: {"g": 0, "n": 0, "y": 0, "on": 0, "oy": 0, "log": []}), []
    for g, p in games:
        if not rep.require(p.get("home") and p.get("away"), f"penalties: {g['game_id']} has both teams' flags", str(p)):
            continue
        for k, o in (("home", "away"), ("away", "home")):
            a, second = g[f"{k}_team"], nv.get((int(g["week"]), g[f"{k}_team"]))
            if second != p[k]:
                diff.append(f"{g['game_id']} {a}: ESPN {p[k]} vs nflverse {second}")
                rep.require(second and abs(second[0] - p[k][0]) <= 1 and abs(second[1] - p[k][1]) <= 15,
                            f"penalties: {g['game_id']} {a} sources within one flag", diff[-1])
            r = t[a]
            r["g"] += 1
            r["n"], r["y"], r["on"], r["oy"] = r["n"] + p[k][0], r["y"] + p[k][1], r["on"] + p[o][0], r["oy"] + p[o][1]
            r["log"].append((int(g["week"]), g[f"{o}_team"], p[k], p[o]))
    n = 2 * len(games)
    rep.require(len(diff) <= 0.01 * n, "penalties: ESPN and nflverse agree on at least 99% of team-games", f"{len(diff)} of {n} differ")
    rep.expect(not diff, "penalties: every team-game matches exactly", "; ".join(diff[:3]))
    rep.require(len(t) == 32, "penalties: all 32 teams", f"{len(t)}")
    rep.require(len({r["g"] for r in t.values()}) == 1, "penalties: every team has played the same number of games", str({a: r["g"] for a, r in t.items()}))
    rep.require(sum(r["oy"] - r["y"] for r in t.values()) == 0, "penalties: the league's gaps cancel out", "a game is counted wrong")
    return dict(t)


def late(ctx, team, want):
    """(flags on team, flags on opponents) in the 4th quarter or overtime with the score within 8 at the snap, or None if the
    play-by-play's season totals for the team don't equal the box scores' (want)."""
    try:
        raw = _get(f"{NFLVERSE}pbp/play_by_play_{ctx.season}.csv.gz", timeout=90)
        done, tot, lt = {g["game_id"] for g in ctx.finals}, [0, 0], [0, 0]
        for r in csv.DictReader(io.TextIOWrapper(gzip.GzipFile(fileobj=io.BytesIO(raw)))):
            if r["penalty"] not in ("1", "1.0") or not r["penalty_team"] or r["game_id"] not in done or team not in (r["home_team"], r["away_team"]):
                continue
            k = 0 if r["penalty_team"] == team else 1
            tot[k] += 1
            sd = r["score_differential"]
            if int(float(r["qtr"])) >= 4 and sd not in ("", "NA") and abs(float(sd)) <= 8:
                lt[k] += 1
        return tuple(lt) if tuple(tot) == want else None
    except Exception as e:                        # a bonus line: the chart stands without it
        print(f"  ! late-game flags skipped: {type(e).__name__}: {e}")
        return None


def board(title, hl, sub, note, rows, callout, source, p=1.0):
    """Two columns, 1-16 and 17-32. rows: [dict(rank, name, logo, value, focus)]."""
    n, half = len(rows), (len(rows) + 1) // 2
    big = max(abs(r["value"]) for r in rows)
    css = """<style>.pg{flex:1;display:flex;gap:20px;margin-top:18px;min-height:0}.pc{flex:1;display:flex;flex-direction:column;justify-content:space-between}
.pr{position:relative;display:flex;align-items:center;gap:12px;height:5.55%;border-radius:13px;padding:0 16px 0 10px;overflow:hidden;background:#fff;box-shadow:0 2px 0 rgba(0,0,0,.06)}
.pr .bg{position:absolute;left:0;top:0;bottom:0;opacity:.17}.pr>*{position:relative}.pr .k{width:36px;text-align:right;font-family:"Baloo 2";font-weight:800;font-size:25px;color:#9CA3AF}
.pr .g{width:44px;height:44px;display:flex;align-items:center;justify-content:center}.pr .m{flex:1;font-weight:800;font-size:29px;white-space:nowrap}
.pr .v{font-family:"Baloo 2";font-weight:800;font-size:33px}
.pr.hit{background:#FDE047;outline:5px solid #1F2937;outline-offset:-1px;z-index:2}.pr.hit .k{color:#1F2937}
.pk{align-self:center;background:#1F2937;color:#fff;font-family:"Baloo 2";font-weight:800;font-size:37px;border-radius:999px;padding:7px 34px;margin-top:18px}.pk em{font-style:normal;color:#FDE047}</style>"""
    cols = []
    for part in (rows[:half], rows[half:]):
        cells = []
        for r in part:
            op = max(0.0, min(1.0, (p - (r["rank"] - 1) / n * .6) / .4))
            c = GREEN if r["value"] > 0 else RED if r["value"] < 0 else "#6B7280"
            bar = "" if r["focus"] else f'<div class="bg" style="position:absolute;width:{100 * abs(r["value"]) / big * op:.0f}%;background:{c}"></div>'
            cells.append(f'<div class="pr{" hit" if r["focus"] else ""}" style="opacity:{op:.2f}">{bar}<div class="k">{r["rank"]}</div>'
                         f'<div class="g">{L._logo(r["logo"], r["name"], 44, 100)}</div><div class="m">{escape(r["name"])}</div>'
                         f'<div class="v" style="color:{c}">{"+" if r["value"] > 0 else "−" if r["value"] < 0 else ""}{abs(r["value"])}</div></div>')
        cols.append(f'<div class="pc">{"".join(cells)}</div>')
    fs, t = L._title(title, hl, size=92)
    return L._page(f'''{css}<div class="t" style="--hl:{RED};font-size:{fs}px">{t}</div><div class="s" style="color:#1F2937">{escape(sub)}</div>
<div style="text-align:center;font-size:26px;font-weight:800;color:#6B7280;margin-top:6px">{escape(note)}</div>
<div class="pg">{"".join(cols)}</div><div class="pk">{callout}</div>''', True, source)


def nfl_penalties(ctx, out_dir):
    from . import teamreply as TR
    from .logos import logo_uri
    rep = C.Report("nfl penalties").extend(ctx.report)
    if ctx.thru_week < 4:
        raise NoContent("Too early for a penalty ranking.")
    t = totals(ctx, rep)
    if not rep.ok:
        raise DataError("Penalty checks failed: " + "; ".join(i["detail"] for i in rep.blocked)[:300])
    nm, wk = (lambda a: D.TEAMS[a][0]), ctx.thru_week
    gap = {a: r["oy"] - r["y"] for a, r in t.items()}
    order = sorted(t, key=lambda a: (-gap[a], nm(a)))
    rank = {a: 1 + sum(gap[b] > gap[a] for b in t) for a in t}
    k, r = FOCUS, t[FOCUS]
    sg = lambda v: f"{'+' if v > 0 else '−' if v < 0 else ''}{abs(v)}"
    th = lambda n: TR.ordinal(n)
    hurt = rank[k] >= 17
    title, hl = ("Refs Help the Chiefs?\n{hl}", f"They Rank {th(rank[k])} of 32")
    rows = [{"rank": rank[a], "name": nm(a), "logo": logo_uri(a), "value": gap[a], "focus": a == k} for a in order]
    lt = late(ctx, k, (r["n"], r["on"]))
    last = max(r["log"])
    lines = [
        (f"A lot of fans say the refs help the {nm(k)}. The penalty yards say otherwise: they rank {th(rank[k])} of 32. 🚩👀" if hurt else
         f"Do the flags help the {nm(k)}? They rank {th(rank[k])} of 32 in penalty yard gap. 🚩👀"), "",
        f"{nm(k)}: {r['n']} penalties, {r['y']} yards.", f"Their opponents: {r['on']} penalties, {r['oy']} yards.",
        f"That's {abs(gap[k])} {'more' if gap[k] < 0 else 'fewer'} yards against Kansas City.", "",
        f"Week {last[0]} vs. the {nm(last[1])}: {last[2][0]} flags on the {nm(k)}, {last[3][0]} on the {nm(last[1])}."]
    if lt:
        lines.append(f"4th quarter and overtime of one-score games, all season: {lt[0]} on the {nm(k)}, {lt[1]} on opponents.")
    lines += ["", "🟢 Helped most: " + ", ".join(f"{nm(a)} {sg(gap[a])}" for a in order[:3]),
              "🔴 Hurt most: " + ", ".join(f"{nm(a)} {sg(gap[a])}" for a in order[:-4:-1]), "",
              "What this can't show: missed calls, bad calls or timing. Does it change your mind? 👇",
              "📤 Send this to the friend who blames the refs every week.", "",
              f"Accepted penalties, thru Week {wk}. The number is penalty yards on a team's opponents minus penalty yards on that team.",
              "Data: ESPN box scores, checked game by game against nflverse.", "#nfl #chiefs #chiefskingdom #nflrefs #nflstats"]
    cap = "\n".join(lines)
    C.caption(rep, cap)
    TR.save(out_dir, "nfl", [(a, nm(a), f"{nm(a)}: {th(rank[a])} of 32. {t[a]['n']} penalties for {t[a]['y']} yards, opponents {t[a]['on']} for "
                              f"{t[a]['oy']} (thru Week {wk}).") for a in t], what="penalty yard gap")
    return _post(out_dir, f"{ctx.season}-wk{wk:02d}-st-penalties", "nfl_penalties", lambda p: board(
        title, hl, "Opponents' penalty yards minus the team's own", f"Plus = flags helped · Minus = flags hurt · thru Week {wk}", rows,
        f"Flags: {nm(k)} <em>{r['n']}</em>, opponents <em>{r['on']}</em>", "ESPN · checked vs nflverse", p=p), cap, rep, hold=7.0)
