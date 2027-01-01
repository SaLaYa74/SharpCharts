"""A new question every time (Dec 29).

Owner, Dec 29: "some of our posts did really well (view wise) but still struggling to convert"; "Yes, build both". The same four
charts ran every week and faded: NBA home/road got 15.8K and 31K views, then about 1,100, 700 and 700. Paycheck Math asks a new
question each time and keeps climbing. So the weekly slots now draw from a rotation: a chart that has never run goes first, then
the one that ran longest ago, and nothing repeats within MIN_REPEAT_DAYS. To add a question, write a builder and list it in NFL or
NBA below.

New questions, all from finals we already verify (no new sources):
  nba_fourth  margin through three quarters vs margin in the 4th: who leads, then fades?
  nba_form    margin in the last 10 games vs every game before them: who's hot, who's cold?
  nfl_record  point margin vs winning percentage: whose record lies?
  nfl_form    wins in the last 5 games, in rows like the Pro Bowl chart: whose record hides a slump?
A team within EVEN points a game of zero on either number is "about even" and is never counted in a headline.
"""
import json
import os
from collections import defaultdict
from datetime import date, datetime

from . import checks as C
from . import data as D
from . import light as L
from . import nba as N
from . import penalties as PEN
from . import resume as RZ
from . import stats as ST
from .posts import DataError, NoContent
from .v2 import _post

EVEN = 0.5
MIN_REPEAT_DAYS = 13          # two slots a week and four or five questions each: about two weeks between repeats
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GREEN, RED = "#16A34A", "#DC2626"
avg = lambda xs: sum(xs) / len(xs)


def _chart(out_dir, rep, league, key, reel, vals, title, hl, color, sub, xlab, ylab, corners, caption, line, source, tags,
           center=(0.0, 0.0), what="", focus="br", even=()):
    """Shared logo scatter. vals: {team: (x, y)}; corners: labels (top-right, top-left, bottom-right, bottom-left)."""
    from . import teamreply as TR
    from .logos import logo_uri
    want = 30 if league == "nba" else 32
    rep.require(len(vals) == want, f"{league}: all {want} teams on the chart", f"{len(vals)}")
    if not rep.ok:
        raise DataError(f"{key} checks failed: " + "; ".join(i["detail"] for i in rep.blocked)[:300])
    nm = N.name if league == "nba" else (lambda a: D.TEAMS[a][0])
    col = (lambda a: N.teams().get(a, {}).get("color", "#3A4A6B")) if league == "nba" else (lambda a: D.TEAMS[a][1])
    caption += "\nLogos that would overlap are nudged slightly apart."      # Dec 31 (Jarvis): say so, like Paycheck Math does
    TR.save(out_dir, league, [(a, nm(a), line(a)) for a in vals], what=what)
    C.caption(rep, caption + "\n" + tags)
    pts = [{"x": x, "y": y, "abbr": a, "logo": logo_uri(a, league), "color": col(a), "dim": a in even}
           for a, (x, y) in vals.items()]
    if even:
        source += " · faded = about even"
    return _post(out_dir, key, reel, lambda p: L.scatter(title, hl, sub, pts, xlab, ylab, source, center, corners, p=p, hl_color=color,
                                                         flip_y=False, focus=focus), caption + "\n" + tags, rep, hold=6.0)


def _sides(vals, cx=0.0, cy=0.0, ex=EVEN, ey=EVEN):
    """{(x sign, y sign): teams} for teams clear of the lines, plus the 'about even' ones."""
    out, even = defaultdict(list), []
    for a, (x, y) in vals.items():
        if abs(x - cx) < ex or abs(y - cy) < ey:
            even.append(a)
        else:
            out[(x > cx, y > cy)].append(a)
    return out, even


def _groups(rows, nm, even, why):
    lines = [f"{dot} {label}: {', '.join(nm(a) for a in xs)}" for dot, label, xs in rows if xs]
    return "\n".join(lines + ([f"⚪ About even ({why}): {', '.join(sorted(nm(a) for a in even))}"] if even else []))


# ------------------------------------------------------------------ NBA
def _nba(rep):
    finals, thru = N.season(rep, lines=False)
    t = defaultdict(list)
    for g in sorted(finals, key=lambda g: g["tip"]):
        for k, o in (("home", "away"), ("away", "home")):
            a, b = g[f"{k}_periods"], g[f"{o}_periods"]
            t[g[k]].append({"m": g[f"{k}_score"] - g[f"{o}_score"], "q3": sum(a[:3]) - sum(b[:3]), "q4": a[3] - b[3]})
    rep.require(sum(x["m"] for v in t.values() for x in v) == 0, "nba: league-wide margins cancel", "a margin is counted wrong")
    if min(len(v) for v in t.values()) < 15:
        raise NoContent("Too early: some NBA teams have fewer than 15 games.")
    return t, thru


def nba_fourth(out_dir):
    rep = C.Report("weekly nba fourth")
    t, thru = _nba(rep)
    rep.require(sum(x["q3"] for v in t.values() for x in v) == 0 == sum(x["q4"] for v in t.values() for x in v),
                "nba: quarter margins cancel league-wide", "a quarter is counted wrong")
    vals = {a: (avg([x["q3"] for x in v]), avg([x["q4"] for x in v])) for a, v in t.items()}
    s, even = _sides(vals)
    fade = sorted(s[(True, False)], key=lambda a: vals[a][1])
    rally = sorted(s[(False, True)], key=lambda a: -vals[a][1])
    if len(fade) < 2:
        raise NoContent("Fewer than two NBA teams lead through three quarters and lose the 4th.")
    nm, tl = N.name, N._thru(thru)
    f = lambda a: f"{vals[a][0]:+.1f} through three quarters, {vals[a][1]:+.1f} in the 4th"
    cap = "\n".join([
        f"{len(fade)} NBA teams outscore opponents through three quarters, then get outscored in the 4th 😬", "",
        _groups((("🔴", "Lead, then fade", fade), ("🔵", "Trail, then rally", rally),
                 ("🟢", "Ahead early AND late", sorted(s[(True, True)], key=lambda a: -vals[a][1])),
                 ("⚫", "Behind early AND late", sorted(s[(False, False)], key=lambda a: vals[a][1]))), nm, even, "within half a point"), "",
        f"Biggest 4th-quarter fade: {nm(fade[0])}, {f(fade[0])}.", "",
        "Tired legs, bad coaching, or resting the starters? Where's your team? 👇",
        "📤 Send this to the fan who turns the game off after three quarters.", "",
        f"Average point margin per game, {tl}. Overtime isn't counted in either number.",
        "Data: ESPN; every team's quarters add up to its final score."])
    return _chart(out_dir, rep, "nba", N._week_key(thru, "fourth"), "nba_fourth", vals,
                  "{hl} Teams Lead for 3 Quarters, Then Fade", str(len(fade)), RED, f"Average point margin per game · {tl}",
                  "Point margin through 3 quarters →", "Point margin in the 4th quarter →",
                  ("AHEAD ALL NIGHT", "TRAIL, THEN RALLY", "LEAD, THEN FADE", "BEHIND ALL NIGHT"), cap,
                  lambda a: f"{nm(a)}: {f(a)} ({tl}).", "ESPN", ST.NBA_TAGS, what="first three quarters vs the 4th", even=even)


def _form(vals, nm, n, league_word):
    """Headline pieces shared by the two 'recent form' charts."""
    s, even = _sides(vals)
    cold = sorted(s[(True, False)], key=lambda a: vals[a][1] - vals[a][0])
    hot = sorted(s[(False, True)], key=lambda a: vals[a][0] - vals[a][1])
    if len(cold) + len(hot) < 3:
        raise NoContent("Too few teams have flipped for this chart.")
    body = _groups((("🔴", "Was good, now cold", cold), ("🔵", "Was bad, now hot", hot),
                    ("🟢", "Good all season", sorted(s[(True, True)], key=lambda a: -vals[a][1])),
                    ("⚫", "Struggling all season", sorted(s[(False, False)], key=lambda a: vals[a][1]))), nm, even, "within half a point")
    return cold, hot, body, even


def nba_form(out_dir, n=10):
    rep = C.Report("weekly nba form")
    t, thru = _nba(rep)
    if min(len(v) for v in t.values()) < 2 * n:
        raise NoContent(f"Too early for a last-{n} chart.")
    vals = {a: (avg([x["m"] for x in v[:-n]]), avg([x["m"] for x in v[-n:]])) for a, v in t.items()}
    for a, v in t.items():
        whole = (vals[a][0] * (len(v) - n) + vals[a][1] * n) / len(v)
        rep.require(abs(whole - avg([x["m"] for x in v])) < 1e-9, f"nba: {a} last {n} + the rest = the season", f"{whole}")
    nm, tl = N.name, N._thru(thru)
    cold, hot, body, even = _form(vals, nm, n, "NBA")
    lead_cold = len(cold) >= len(hot)
    xs = cold if lead_cold else hot
    f = lambda a: f"{vals[a][1]:+.1f} a game in the last {n}, {vals[a][0]:+.1f} before that"
    rec = lambda a: f"{sum(x['m'] > 0 for x in t[a][-n:])}-{sum(x['m'] < 0 for x in t[a][-n:])}"
    cap = "\n".join([
        (f"{len(xs)} NBA teams were outscoring opponents, then went cold over their last {n} games 🥶" if lead_cold else
         f"{len(xs)} NBA teams were getting outscored, then got hot over their last {n} games 🔥"), "", body, "",
        f"Biggest {'drop' if lead_cold else 'jump'}: {nm(xs[0])}, {f(xs[0])} ({rec(xs[0])} in the last {n}).", "",
        "Real slump or just a rough stretch? Where's your team? 👇", "📤 Send this to a fan who needs to see it.", "",
        f"Average point margin per game, {tl}. Each team's last {n} games vs. all its games before them.", ST.NBA_DATA])
    return _chart(out_dir, rep, "nba", N._week_key(thru, "form"), "nba_form", vals,
                  "{hl} NBA Teams Have Gone " + ("Cold" if lead_cold else "Red Hot"), str(len(xs)), RED if lead_cold else GREEN,
                  f"Point margin per game: last {n} games vs before · {tl}", f"Before the last {n} games →", f"Last {n} games →",
                  ("GOOD ALL SEASON", "HEATING UP", "GONE COLD", "STRUGGLING"), cap,
                  lambda a: f"{nm(a)}: {f(a)} ({rec(a)} in the last {n}, {tl}).", "ESPN", ST.NBA_TAGS, what="recent form",
                  focus="br" if lead_cold else "tl", even=even)


# ------------------------------------------------------------------ NFL
def _nfl(ctx, rep):
    season = ST.nfl_teams(ctx, rep)                 # records must match the season records
    t = defaultdict(list)
    for g in sorted(ctx.finals, key=lambda g: (int(g["week"]), str(g["gameday"]))):
        m = int(g["home_score"]) - int(g["away_score"])
        t[g["home_team"]].append(m)
        t[g["away_team"]].append(-m)
    rep.require(sum(map(sum, t.values())) == 0, "nfl: league-wide margins cancel", "a margin is counted wrong")
    for a, v in t.items():
        w, l_ = sum(m > 0 for m in v), sum(m < 0 for m in v)
        rep.require((w, l_, v.count(0)) == (season[a]["w"], season[a]["l"], season[a].get("t", 0)), f"nfl: {a} record matches", f"{w}-{l_}-{v.count(0)}")
    return t


def nfl_record(ctx, out_dir):
    rep = C.Report("weekly nfl record").extend(ctx.report)
    t = _nfl(ctx, rep)
    if min(map(len, t.values())) < 6:
        raise NoContent("Too early for a record-vs-margin chart.")
    pct = lambda v: 100 * (sum(m > 0 for m in v) + v.count(0) / 2) / len(v)
    vals = {a: (avg(v), pct(v)) for a, v in t.items()}
    s, even = _sides(vals, cy=50.0, ex=0.25, ey=0.01)
    lucky = sorted(s[(False, True)], key=lambda a: vals[a][0])
    unlucky = sorted(s[(True, False)], key=lambda a: -vals[a][0])
    if not lucky and not unlucky:
        raise NoContent("Every NFL record matches its point margin right now.")
    nm, wk = (lambda a: D.TEAMS[a][0]), ctx.thru_week
    r = lambda a: ST._rec(sum(m > 0 for m in t[a]), sum(m < 0 for m in t[a]), t[a].count(0))
    f = lambda a: f"{r(a)}, {vals[a][0]:+.1f} points a game"
    lead = lucky if len(lucky) >= 1 else unlucky
    n = len(lead)
    title = (("{hl} NFL Team" + ("s Have" if n > 1 else " Has") + " a Winning Record but Get" + ("" if n > 1 else "s") + " Outscored") if lucky else
             "{hl} NFL Team" + ("s Outscore" if n > 1 else " Outscores") + " Opponents With a Losing Record")
    cap = "\n".join([
        (f"{n} NFL team{'s have' if n > 1 else ' has'} a winning record even though opponents have outscored {'them' if n > 1 else 'it'} this season 🤨"
         if lucky else f"{n} NFL team{'s have' if n > 1 else ' has'} outscored opponents and still {'have' if n > 1 else 'has'} a losing record 😤"), "",
        *([f"🔴 Winning record, outscored: {', '.join(f'{nm(a)} ({f(a)})' for a in lucky)}"] if lucky else []),
        *([f"🔵 Losing record, outscoring opponents: {', '.join(f'{nm(a)} ({f(a)})' for a in unlucky)}"] if unlucky else []), "",
        "Clutch, or just lucky? Is your team's record telling the truth? 👇", "📤 Send this to the fan who only looks at the standings.", "",
        f"Average point margin per game vs. winning percentage, thru Week {wk}. A tie counts as half a win.", ST.NFL_DATA])
    return _chart(out_dir, rep, "nfl", f"{ctx.season}-wk{wk:02d}-st-record", "nfl_record", vals, title, str(n), RED if lucky else GREEN,
                  f"Point margin vs winning percentage · thru Week {wk}", "Point margin per game →", "Winning percentage →",
                  ("WINNING", "LUCKY?", "UNLUCKY?", "LOSING"), cap,
                  lambda a: f"{nm(a)}: {f(a)} (thru Week {wk}).", "nflverse, ESPN", ST.NFL_TAGS, center=(0.0, 50.0),
                  what="record vs point margin", focus="tl" if lucky else "br", even=even)


def nfl_form(ctx, out_dir, n=5, today=None):
    """Wins in the last n games, every team in rows like the Pro Bowl chart (owner, Jan 1: "Yes, rebuild it"). Headline: teams whose
    season record and last-n record disagree. A team that split its last n (a tie) is neither hot nor cold."""
    from zoneinfo import ZoneInfo
    from . import teamreply as TR
    from .logos import logo_uri
    rep = C.Report("weekly nfl form").extend(ctx.report)
    t = _nfl(ctx, rep)
    if min(map(len, t.values())) < 2 * n:
        raise NoContent(f"Too early for a last-{n} chart.")
    nm, wk = (lambda a: D.TEAMS[a][0]), ctx.thru_week
    wlt = lambda v: (sum(m > 0 for m in v), sum(m < 0 for m in v), v.count(0))
    full, last = {a: wlt(v) for a, v in t.items()}, {a: wlt(v[-n:]) for a, v in t.items()}
    rep.require(all(sum(x) == n for x in last.values()), f"nfl: every team's last {n} adds up to {n} games", str(last))
    R, Ln = (lambda a: ST._rec(*full[a])), (lambda a: ST._rec(*last[a]))
    best = lambda a: (-full[a][0] - full[a][2] / 2, full[a][1], nm(a))
    cold = sorted((a for a in t if full[a][0] > full[a][1] and last[a][0] < last[a][1]), key=best)
    hot = sorted((a for a in t if full[a][0] < full[a][1] and last[a][0] > last[a][1]), key=lambda a: (-last[a][0], best(a)))
    down = len(cold) >= max(2, len(hot))
    xs = cold if down else hot
    if len(xs) < 2:
        raise NoContent("Too few teams have flipped for this chart.")
    even = [a for a in sorted(t, key=best) if last[a][0] == last[a][1] and ((full[a][0] > full[a][1]) if down else (full[a][0] < full[a][1]))]
    groups = defaultdict(list)
    for a in sorted(t, key=best):
        groups[last[a][0]].append({"logo": logo_uri(a), "name": nm(a), "rec": R(a) + ("*" if a in even else ""), "hit": a in xs})
    rows = sorted(groups.items(), reverse=True)
    rep.require(sum(len(v) for _, v in rows) == 32, "nfl: all 32 teams on the chart", "a team is missing")
    if not rep.ok:
        raise DataError("NFL form checks failed: " + "; ".join(i["detail"] for i in rep.blocked)[:300])
    rec, top = (lambda a: f"{nm(a)} ({R(a)})"), max(x[0] for x in last.values())
    lines = [(f"{len(xs)} NFL teams have a winning record but a losing one in their last {n} games: {', '.join(map(rec, xs))} 🥶" if down else
              f"{len(xs)} NFL teams have a losing record but a winning one in their last {n} games: {', '.join(map(rec, xs))} 🔥"), ""]
    other = (hot if down else cold)[:1]
    for a in other:
        lines += [f"Meanwhile the {rec(a)} are {Ln(a)} in their last {n}." + (" No team has more wins in that stretch." if last[a][0] == top else ""), ""]
    today = today or datetime.now(ZoneInfo("America/Los_Angeles")).date()
    for g in ctx.games:                          # a headline team plays today: say so
        h, v = g["home_team"], g["away_team"]
        if g["gameday"] == today.isoformat() and not g["final"] and (h in xs or v in xs):
            same = f"Both are {Ln(h)} in their last {n}." if Ln(h) == Ln(v) else f"Last {n}: {nm(v)} {Ln(v)}, {nm(h)} {Ln(h)}."
            lines += [f"🏈 Today: {rec(v)} at {rec(h)}. {same}", ""]
    later = any(g["final"] and g["week"] > wk for g in ctx.games)
    lines += ["Who's in trouble, and who turns it around? 👇" if down else "Too late, or dangerous? 👇", "📤 Send this to a fan who needs to see it.", "",
              f"Rows: wins in each team's last {n} games. Under each logo: season record. Both thru Week {wk}"
              + (f"; Week {wk + 1} games aren't counted yet." if later else "."),
              *([f"Not counted: {', '.join(f'{nm(a)} ({Ln(a)}, an even split)' for a in even)}."] if even else []), ST.NFL_DATA]
    cap = "\n".join(lines) + "\n" + ST.NFL_TAGS
    C.caption(rep, cap)
    TR.save(out_dir, "nfl", [(a, nm(a), f"{nm(a)}: {Ln(a)} in their last {n}, {R(a)} on the season (thru Week {wk}).") for a in t], what="recent form")
    return _post(out_dir, f"{ctx.season}-wk{wk:02d}-st-form", "nfl_form", lambda p: L.ladder(
        "{hl} Winning Teams\nAre Losing Lately" if down else "{hl} Losing Teams\nAre Winning Lately", str(len(xs)),
        f"Wins in last {n} games · season records thru Week {wk}", rows, "nflverse, ESPN", p=p, hl_color=RED if down else GREEN, unit="WINS",
        note="* " + ", ".join(f"{nm(a)} went {Ln(a)}" for a in even) + ": an even split, not counted" if even else ""),
        cap, rep, hold=7.0)


# ------------------------------------------------------------------ the rotation
# (key ending in posted.json, builder)
NBA = [("-fourth", nba_fourth), ("-form", nba_form), ("-homeroad", ST.nba_homeroad), ("-scatter", ST.nba_scatter)]
NFL = [("-st-record", nfl_record), ("-st-form", nfl_form), ("-st-scatter", ST.nfl_scatter), ("-st-homeroad", ST.nfl_homeroad),
       ("-st-resume", RZ.nfl_resume), ("-st-penalties", PEN.nfl_penalties)]


def order(questions, prefix, today=None, posted=None):
    """[(last day it ran or None, ending, builder)]: never-run first, then longest ago; anything run too recently is left out."""
    from zoneinfo import ZoneInfo
    pt = ZoneInfo("America/Los_Angeles")
    today = today or datetime.now(pt).date()
    if posted is None:
        try:
            with open(os.path.join(ROOT, "posted.json")) as fh:
                posted = json.load(fh)
        except (OSError, ValueError):
            posted = {}
    out = []
    for k, (end, fn) in enumerate(questions):
        days = [datetime.fromisoformat(v["posted_at"]).astimezone(pt).date() for key, v in posted.items()
                if v.get("posted_at") and key.endswith(end) and key.startswith(prefix)]
        last = max(days) if days else None
        if last is None or (today - last).days >= MIN_REPEAT_DAYS:
            out.append((last or date.min, k, end, fn))
    return [(None if d == date.min else d, end, fn) for d, _, end, fn in sorted(out, key=lambda q: q[:2])]


def _run(questions, prefix, call):
    why = []
    for _, end, fn in order(questions, prefix):
        try:
            return call(fn)
        except NoContent as e:
            why.append(f"{end.strip('-')}: {e}")
    raise NoContent("No question is ready: " + ("; ".join(why) or f"all of them ran in the last {MIN_REPEAT_DAYS} days"))


def nba_question(out_dir):
    return _run(NBA, "nba-", lambda fn: fn(out_dir))


def nfl_question(ctx, out_dir):
    return _run(NFL, f"{ctx.season}-wk", lambda fn: fn(ctx, out_dir))


def nfl_penalties_today(ctx, out_dir):
    """Dec 29 one-off (owner: "maybe we can make a post today to take advantage of this chatter"). Afterwards it only runs in the rotation."""
    if datetime.now().astimezone().date() > date(2026, 12, 30):
        raise NoContent("The Dec 29 penalties one-off is over; it's in the NFL rotation now.")
    return PEN.nfl_penalties(ctx, out_dir)


BUILDERS = {"nba_question": nba_question}
BUILDERS_CTX = {"nfl_question": nfl_question, "nfl_penalties": nfl_penalties_today}
