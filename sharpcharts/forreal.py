"""Is your team for real? The page's weekly series (owner, Jan 1, 2027: "Does it need to be more niche, more specific, have more of a
theme?"; "Yes, build it").

Every team in the league by how many of five simple tests it passes, in the rows that worked for the Pro Bowl chart. Tuesdays NFL,
Fridays NBA. Boxed in red: a winning record, but only one or two tests passed (the argument). The same five tests every week, so
there's a reason to come back: teams move.

A pass means more wins than losses (an even split is not a pass):
  1. season record                     4. road record (as ESPN's standings count it: see road())
  2. total points, scored vs allowed   5. last 5 games (NBA: last 10)
  3. record vs teams that have a winning record right now

Checks: NFL scores are verified vs ESPN game by game (ctx.report) and NBA records match ESPN after every game (nba.season). On top of
that, each team's record, road record, point difference and (NBA) last ten must equal ESPN's own standings page, and wins over
winning teams must equal the losses those teams took, league-wide.
"""
from collections import defaultdict
from datetime import date, timedelta

from . import checks as C
from . import data as D
from . import light as L
from . import nba as N
from . import stats as ST
from .data import get_json
from .posts import DataError, NoContent
from .v2 import _post

STANDINGS = "https://site.api.espn.com/apis/v2/sports/{}/standings?season={}&seasontype=2"
RED, GREEN = "#DC2626", "#16A34A"
FEW = 2                              # a winning team with this many passes or fewer gets the red box
wlt = lambda v: (sum(m > 0 for m in v), sum(m < 0 for m in v), sum(m == 0 for m in v))
more = lambda r: r[0] > r[1]


def score(games, last):
    """games: [dict(when, home, away, m, road)], m = home margin, road = counts as a road game for the away team.
    Returns {team: dict(rec, diff, good, road, last, passed, n)}."""
    t = defaultdict(list)
    for g in sorted(games, key=lambda g: g["when"]):
        t[g["home"]].append((g["away"], g["m"], False))
        t[g["away"]].append((g["home"], -g["m"], g["road"]))
    rec = {a: wlt([m for _, m, _ in v]) for a, v in t.items()}
    good = {a for a, r in rec.items() if more(r)}
    out = {}
    for a, v in t.items():
        x = {"rec": rec[a], "diff": sum(m for _, m, _ in v), "good": wlt([m for o, m, _ in v if o in good]),
             "road": wlt([m for _, m, r in v if r]), "last": wlt([m for _, m, _ in v][-last:])}
        x["passed"] = (more(x["rec"]), x["diff"] > 0, more(x["good"]), more(x["road"]), more(x["last"]))
        x["n"] = sum(x["passed"])
        out[a] = x
    return out


def _entries(d):
    yield from d.get("standings", {}).get("entries", [])
    for c in d.get("children", []):
        yield from _entries(c)


def _split(s):
    p = [int(x) for x in s.split("-")]
    return tuple(p + [0] * (3 - len(p)))


def check_standings(rep, league, b, standings):
    """Every team we can compare must equal ESPN's standings. A team that has played since our cutoff is skipped, but most must match up."""
    same = 0
    for e in _entries(standings):
        ab = e["team"]["abbreviation"]
        a = D.ESPN_TO_NFLVERSE.get(ab, ab) if league == "nfl" else ab
        if not rep.require(a in b, f"standings: {ab} is a team we know", "unknown team"):
            continue
        s, x = {i["name"]: i.get("displayValue") or i.get("summary") for i in e["stats"]}, b[a]
        if sum(_split(s["overall"])) > sum(x["rec"]):
            continue                                        # played since (Thursday night, an early game today)
        same += 1
        ours = [x["rec"], x["road"], x["diff"]] + ([x["last"]] if league == "nba" else [])
        espn = [_split(s["overall"]), _split(s["Road"]), int(float(s["pointDifferential"].replace("+", "") or 0))] + (
            [_split(s["Last Ten Games"])] if league == "nba" else [])
        rep.require(ours == espn, f"standings: {a} matches ESPN", f"ours {ours} vs ESPN {espn}")
    rep.require(same >= len(b) * 2 / 3, "standings: most teams could be compared", f"only {same} of {len(b)}")


def _build(out_dir, rep, league, season, key, name, games, before, last, thru, day, source, data, tags):
    from . import teamreply as TR
    from .logos import logo_uri
    LG = league.upper()
    b, was = score(games, last), score(before, last)
    want = 30 if league == "nba" else 32
    rep.require(len(b) == want, f"{league}: all {want} teams", f"{len(b)}")
    good = {a for a, x in b.items() if more(x["rec"])}
    rep.require(sum(x["good"][0] for x in b.values()) == sum(b[a]["rec"][1] for a in good)
                and sum(x["good"][1] for x in b.values()) == sum(b[a]["rec"][0] for a in good),
                f"{league}: wins over winning teams = losses by winning teams", "league-wide totals differ")
    rep.require(sum(x["diff"] for x in b.values()) == 0, f"{league}: point differences cancel", "a score is counted wrong")
    rep.require(all(sum(x["last"]) == last for x in b.values()), f"{league}: last {last} adds up for every team", "a team is short")
    check_standings(rep, league, b, get_json(STANDINGS.format("football/nfl" if league == "nfl" else "basketball/nba", season)))
    if not rep.ok:
        raise DataError(f"{key} checks failed: " + "; ".join(i["detail"] for i in rep.blocked)[:300])

    nm = N.name if league == "nba" else (lambda a: D.TEAMS[a][0])
    R = lambda a, k="rec": ST._rec(*b[a][k])
    best = lambda a: (-(b[a]["rec"][0] + b[a]["rec"][2] / 2) / sum(b[a]["rec"]), -b[a]["diff"], nm(a))
    teams = sorted(b, key=best)
    boxed = [a for a in teams if more(b[a]["rec"]) and b[a]["n"] <= FEW]
    groups = defaultdict(list)
    for a in teams:
        groups[b[a]["n"]].append({"logo": logo_uri(a, league), "name": nm(a), "rec": R(a), "hit": a in boxed})
    rows = [(f"{n}/5", g) for n, g in sorted(groups.items(), reverse=True)]
    rep.require(sum(len(g) for _, g in rows) == want, f"{league}: every team is on the chart once", "a team is missing")
    all5 = [a for a in teams if b[a]["n"] == 5]
    k = len(all5)
    claim = (f"{'Only ' if k <= 10 else ''}{k} {LG} team{'s pass' if k != 1 else ' passes'} all 5 tests" if k else f"No {LG} team passes all 5 tests")

    tally = lambda a: f"{nm(a)} ({b[a]['n']})"
    lines = []
    if boxed:
        a = boxed[0]
        lines += [f"The {R(a)} {nm(a)} pass only {b[a]['n']} of our 5 tests 👀", ""]
    else:
        lines += [f"{claim} 👀", ""]
    if all5:
        lines += [f"🟢 All 5: {', '.join(map(nm, all5))}"]
    if boxed:
        lines += [f"🟥 Winning record, but only 1 or 2: {', '.join(tally(a) for a in boxed)}"]
    move = lambda a: b[a]["n"] - was[a]["n"]
    up = sorted((a for a in teams if move(a) > 0), key=lambda a: -move(a))[:3]
    down = sorted((a for a in teams if move(a) < 0), key=move)[:3]
    step = lambda a: f"{nm(a)} {was[a]['n']} → {b[a]['n']}"
    if up or down:
        lines += ["", *([f"📈 Up from a week ago: {', '.join(map(step, up))}"] if up else []),
                  *([f"📉 Down from a week ago: {', '.join(map(step, down))}"] if down else [])]
    lines += ["", "The 5 tests, more wins than losses:", "1. This season", "2. Total points: scored more than they allowed",
              "3. Against teams with a winning record right now", "4. On the road", f"5. In their last {last} games", "",
              "💬 Comment your team and we'll reply with its scorecard.", f"New scores every {day}. Follow to see who moves.",
              "📤 Send this to the fan who swears their team is for real.", "",
              f"{thru[0].upper() + thru[1:]}. An even split doesn't pass. Under each logo: season record."
              + (" Neutral-site games don't count as road games." if league == "nba" else ""), data]
    cap = "\n".join(lines) + "\n" + tags
    C.caption(rep, cap)

    def card(a):
        x = b[a]
        parts = [f"season ({R(a)})", f"total points ({x['diff']:+d})", f"vs winning teams ({R(a, 'good')})", f"road ({R(a, 'road')})",
                 f"last {last} ({R(a, 'last')})"]
        yes, no = [p for p, ok in zip(parts, x["passed"]) if ok], [p for p, ok in zip(parts, x["passed"]) if not ok]
        return f"{nm(a)}: {x['n']} of 5." + (f" ✅ {', '.join(yes)}." if yes else "") + (f" ❌ {', '.join(no)}." if no else "")
    TR.save(out_dir, league, [(a, nm(a), card(a)) for a in teams], what="is your team for real", whole=True)
    return _post(out_dir, key, name, lambda p: L.ladder(
        f"Is Your {LG} Team\n{{hl}}?", "For Real", f"{claim} · {thru}", rows, source, p=p, hl_color=RED,
        chips=("5 TESTS: ARE THEY WINNING…", ("this season", "in total points", "vs winning teams", "on the road", f"in their last {last}")),
        colors={"5/5": GREEN}, note="Red box = winning record, but passes only 1 or 2 tests" if boxed else "",
        follow="+ Follow to see who moves next week"), cap, rep, hold=8.0)


def nfl_real(ctx, out_dir):
    """Tuesdays, once Monday night is final. Regular season only: after Week 18 there are no new scores, so it stops by itself."""
    wk = ctx.thru_week
    if any(g["game_type"] != "REG" for g in ctx.finals):
        raise NoContent("The NFL regular season is over.")
    rep = C.Report("for real nfl").extend(ctx.report)
    ST.nfl_teams(ctx, rep)                          # records must match the season records
    # ESPN's standings count an international game as a road game for the listed visitor, so we do too.
    games = [{"when": (int(g["week"]), str(g["gameday"])), "home": g["home_team"], "away": g["away_team"],
              "m": int(g["home_score"]) - int(g["away_score"]), "road": True} for g in ctx.finals]
    before = [g for g in games if g["when"][0] < wk]
    if wk < 7:
        raise NoContent("Too early: the five tests need at least seven weeks.")
    return _build(out_dir, rep, "nfl", ctx.season, f"{ctx.season}-wk{wk:02d}-st-forreal", "nfl_real", games, before, 5, f"thru Week {wk}",
                  "Tuesday", "nflverse, ESPN", ST.NFL_DATA, ST.NFL_TAGS)


def nba_real(out_dir):
    """Fridays, every game through last night."""
    rep = C.Report("for real nba")
    finals, thru = N.season(rep, lines=False)
    # ESPN's standings leave neutral-site games out of road records, so we do too.
    games = [{"when": g["tip"], "day": g["day"], "home": g["home"], "away": g["away"], "m": g["home_score"] - g["away_score"],
              "road": not g["neutral"]} for g in finals]
    played = defaultdict(int)
    for g in games:
        played[g["home"]] += 1
        played[g["away"]] += 1
    if min(played.values(), default=0) < 20:
        raise NoContent("Too early: some NBA teams have fewer than 20 games.")
    day = lambda g: g["day"] if isinstance(g["day"], date) else date.fromisoformat(str(g["day"]))
    before = [g for g in games if day(g) <= thru - timedelta(days=7)]
    return _build(out_dir, rep, "nba", N.SEASON, N._week_key(thru, "forreal"), "nba_real", games, before, 10, N._thru(thru),
                  "Friday", "ESPN", ST.NBA_DATA, ST.NBA_TAGS)


BUILDERS = {"nba_real": nba_real}
BUILDERS_CTX = {"nfl_real": nfl_real}
