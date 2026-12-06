"""Dominant or Lucky? (owner, Dec 5: "focus on college football this weekend because the committee selection comes out
tomorrow... be creative... what can we throw out there that's new that would garner some attention tomorrow during the
playoff bracket release?")

Selection Sunday: all 12 playoff teams, one row each in seed order, every game of their season as a square in date
order. The number is the final point margin (+ won, - lost); darker = bigger margin; a gold box is a one-score game
(decided by 8 points or fewer). On the right, each team's record in one-score games: who's been crushing people and
who's been living on the edge. A format nobody else posts, made only from final scores.

Checks (any failure blocks the post):
  - the field, seeds and final ranking come from cfp_playoff.playoff_field (ESPN bracket + collegefootballplayoff.com)
  - each team's W-L, counted from its ESPN schedule, equals its record on the final CFP ranking
  - each team's games and total points for and against equal NCAA.com's official FBS scoring tables exactly
  - every game between two playoff teams appears in both schedules with the same score, mirrored
"""
from datetime import date, datetime
from html import escape

from . import cfp as X
from . import cfp_playoff as CP
from . import checks as C
from . import light as L
from .logos import logo_uri
from .posts import DataError, already_posted
from .resume import SHORT
from .v2 import _post

ONE_SCORE = 8                      # a one-score game: decided by 8 points or fewer (a TD + 2-point try)
GOLD, INK, GRAY = "#F59E0B", "#1F2937", "#9CA3AF"
WIN = ("#BBF7D0", "#22C55E", "#15803D")      # by 1-8, 9-20, 21+
LOSS = ("#FECACA", "#EF4444", "#B91C1C")


def _shade(m):
    pal = WIN if m > 0 else LOSS
    a = abs(m)
    return pal[0 if a <= ONE_SCORE else 1 if a <= 20 else 2]


def _ink(m):
    return INK if abs(m) <= ONE_SCORE else "#fff"


def games(team_id, released):
    """[{ev, date, opp, pf, pa, m}] for every game completed before the final ranking, in date order. Game days are
    compared in Eastern time: a Saturday-night title game is already Sunday in UTC."""
    events, team = X._team_events(team_id)
    out = []
    for e in events:
        c = e["competitions"][0]
        if not c["status"]["type"].get("completed"):
            continue
        day = datetime.fromisoformat(e["date"].replace("Z", "+00:00")).astimezone(CP.ET).date()
        if day >= released:
            continue
        us = next(x for x in c["competitors"] if x["team"]["id"] == str(team_id))
        them = next(x for x in c["competitors"] if x["team"]["id"] != str(team_id))
        a, b = int(us["score"]["value"]), int(them["score"]["value"])
        out.append({"ev": e["id"], "date": e["date"], "opp": them["team"]["id"], "pf": a, "pa": b, "m": a - b})
    out.sort(key=lambda g: g["date"])
    return out, team


def chart(title, hl, sub, rows, source, p=1.0):
    n = max(len(r["games"]) for r in rows)
    sq = min(50, int((718 - 4 * (n - 1)) / n))
    fsq = 25 if sq >= 46 else 21
    css = f"""<style>
.gl{{display:flex;justify-content:center;gap:22px;margin-top:16px;font-size:24px;font-weight:800;color:#6B7280}}
.gl span{{display:inline-flex;align-items:center;gap:8px}}
.gl b{{display:inline-flex;align-items:center;justify-content:center;width:44px;height:34px;border-radius:7px;
       font-family:"Baloo 2";font-size:21px;line-height:1}}
.gz{{flex:1;display:flex;flex-direction:column;justify-content:center;gap:12px;margin-top:22px;min-height:0}}
.gh{{display:grid;grid-template-columns:44px 62px 1fr 92px;gap:12px;font-size:20px;font-weight:800;color:#6B7280;
     text-transform:uppercase;letter-spacing:.5px}}
.gr{{display:grid;grid-template-columns:44px 62px 1fr 92px;gap:12px;align-items:center}}
.gs{{width:44px;height:44px;border-radius:50%;background:{INK};color:#fff;font-family:"Baloo 2";font-weight:800;
     font-size:26px;display:flex;align-items:center;justify-content:center;line-height:1}}
.gs.r{{font-size:20px}}
.glg{{width:62px;height:62px;display:flex;align-items:center;justify-content:center}}
.gn{{font-weight:800;font-size:25px;line-height:1;margin-bottom:6px;white-space:nowrap}}
.gn small{{color:#6B7280;font-size:21px;margin-left:8px}}
.gq{{display:flex;gap:4px}}
.gq i{{font-style:normal;width:{sq}px;height:{sq - 5}px;border-radius:7px;display:flex;align-items:center;
       justify-content:center;font-family:"Baloo 2";font-weight:800;font-size:{fsq}px;line-height:1;letter-spacing:-.5px}}
.gq i.c{{box-shadow:inset 0 0 0 4px {GOLD}}}
.gc{{font-family:"Baloo 2";font-weight:800;font-size:36px;text-align:center;line-height:1}}
</style>"""
    out = [f'<div class="gh"><div></div><div></div><div>Every game, in order</div><div style="text-align:center">Close</div></div>']
    for r in rows:
        cells = []
        for j, g in enumerate(r["games"]):
            op = max(0.0, min(1.0, (p - 0.05 - 0.8 * j / n) / 0.12))
            m = g["m"]
            cls = ' class="c"' if abs(m) <= ONE_SCORE else ""
            cells.append(f'<i{cls} style="background:{_shade(m)};color:{_ink(m)};opacity:{op:.2f}">{"+" if m > 0 else "−"}{abs(m)}</i>')
        cw, cl = r["close"]
        ccol = GRAY if not cw + cl else ("#15803D" if cw > cl else "#B91C1C" if cl > cw else INK)
        seed = (f'<div class="gs">{r["seed"]}</div>' if r["seeded"] else f'<div class="gs r">#{r["seed"]}</div>')
        out.append(f'<div class="gr">{seed}<div class="glg">{L._logo(r["logo"], r["name"], 62, 100)}</div>'
                   f'<div><div class="gn">{escape(r["short"])}<small>{r["record"]}</small></div><div class="gq">{"".join(cells)}</div></div>'
                   f'<div class="gc" style="color:{ccol}">{cw}-{cl}</div></div>')
    legend = (f'<div class="gl"><span><b style="background:{WIN[2]};color:#fff">+24</b>won by 24</span>'
              f'<span><b style="background:{LOSS[1]};color:#fff">−10</b>lost by 10</span>'
              f'<span><b style="background:{WIN[0]};box-shadow:inset 0 0 0 4px {GOLD}">+3</b>close game: 8 pts or less</span></div>')
    fs, t = L._title(title, hl, size=104)
    body = (f'{css}<div class="t" style="--hl:{GOLD};font-size:{fs}px">{t}</div><div class="s">{escape(sub)}</div>'
            f'{legend}<div class="gz">{"".join(out)}</div>')
    return L._page(body, True, source)


def build_rows(F, rep, ranking_records):
    """One row per playoff team (seed order), checked. ranking_records: {team id: 'W-L'} from the final ranking."""
    released = date.fromisoformat(F["released"])
    so, sd = X._ncaa_table(27), X._ncaa_table(28)
    seeds = F.get("seeds")
    rows, by_team = [], {}
    for k, tid in enumerate(F["field"]):
        gs, team = games(tid, released)
        by_team[tid] = gs
        name = F["names"][tid]
        w, l_ = sum(g["m"] > 0 for g in gs), sum(g["m"] < 0 for g in gs)
        rep.require(w + l_ == len(gs), f"grid: {name} has no tied games", f"{len(gs) - w - l_} ties")
        if tid in ranking_records:
            rep.require(f"{w}-{l_}" == ranking_records[tid], f"grid: {name} schedule adds up to its CFP record",
                        f"schedule {w}-{l_} vs ranking {ranking_records[tid]}")
        else:
            rep.expect(False, f"grid: {name} isn't in the Top 25, record not on the ranking", f"schedule {w}-{l_}")
        key = X._ncaa_norm(name)
        thru = X.ncaa_through()                        # Dec 5: NCAA.com can be a day behind ESPN; compare through its date
        upto = [g for g in gs if X.et_day(g["date"]) <= thru]
        X.lag_check(rep, name, len(gs) - len(upto), thru)
        pf, pa = sum(g["pf"] for g in upto), sum(g["pa"] for g in upto)
        ok = key in so and key in sd
        rep.require(ok and so[key] == (len(upto), pf) and sd[key] == (len(upto), pa),
                    f"grid: {name} games and points match NCAA.com",
                    f"ESPN {len(upto)} g {pf}-{pa} (through {thru}) vs NCAA.com {so.get(key)} / {sd.get(key)}")
        close = [g for g in gs if abs(g["m"]) <= ONE_SCORE]
        short = SHORT.get(name) or team.get("shortDisplayName") or name
        rows.append({"id": tid, "name": name, "short": short, "seed": seeds[tid] if seeds else F["rank"][tid] or k + 1,
                     "seeded": bool(seeds), "record": f"{w}-{l_}", "games": gs, "logo": logo_uri(tid, "ncaa"),
                     "close": (sum(g["m"] > 0 for g in close), sum(g["m"] < 0 for g in close)),
                     "margin": (pf - pa) / len(gs) if gs else 0.0})
    # every game between two playoff teams, seen from both sides
    field = set(F["field"])
    for a in F["field"]:
        for g in by_team[a]:
            if g["opp"] in field:
                twin = [h for h in by_team[g["opp"]] if h["ev"] == g["ev"]]
                rep.require(len(twin) == 1 and twin[0]["pf"] == g["pa"] and twin[0]["pa"] == g["pf"],
                            f"grid: game {g['ev']} matches in both playoff teams' schedules", f"{g} vs {twin}")
    rep.require(all(1 <= len(r["games"]) <= 15 for r in rows), "grid: every team has 1-15 games",
                f"{[len(r['games']) for r in rows]}")
    return rows


def _caption(rows, F, lag_thru=None):
    released = date.fromisoformat(F["released"])
    match = (f"every team's games and points through {lag_thru:%b} {lag_thru.day} match NCAA.com's official FBS scoring "
             f"tables (NCAA.com hadn't added the games since; those are checked against the final ranking's records)"
             if lag_thru else "every team's games and points match NCAA.com's official FBS scoring tables")
    sd = lambda r: f"({r['seed']}) " if r["seeded"] else f"No. {r['seed']} "
    dom = max(rows, key=lambda r: r["margin"])
    edge = max(rows, key=lambda r: (r["close"][0], -r["close"][1], -r["margin"]))
    never = [r for r in rows if not sum(r["close"])]
    most_close = max(sum(r["close"]) for r in rows)
    if never:
        hook = (f"{len(never)} of the 12 playoff teams didn't play a single one-score game all season. "
                f"{edge['short']} won {edge['close'][0]}. 👀" if len(never) > 1 else
                f"{never[0]['short']} didn't play a single one-score game all season. {edge['short']} won {edge['close'][0]}. 👀")
    else:
        hook = f"Every playoff team, every game. {edge['short']} won {edge['close'][0]} one-score games 👀"
    lines = [hook, "",
             f"💪 Most dominant: {sd(dom)}{dom['name']}, outscoring teams by {dom['margin']:.1f} points a game",
             f"🍀 Most close wins: {sd(edge)}{edge['name']}, {edge['close'][0]}-{edge['close'][1]} in one-score games"]
    if never:
        lines.append("🧱 Never in a close one: " + ", ".join(f"{sd(r)}{r['short']}" for r in never))
    lines += ["", "Each square is one game, in order: the number is the final margin (+ won by, − lost by). Gold box = "
              f"a one-score game, decided by {ONE_SCORE} points or fewer. \"Close\" = record in those games.", "",
              "Who's for real, and who's been getting lucky? 👇",
              "📤 Send this to the fan whose team keeps winning by a field goal.", "",
              f"All 12 teams in the College Football Playoff field ({released:%B} {released.day} final ranking), "
              f"{'in seed order' if rows[0]['seeded'] else 'in ranking order'}. Data: ESPN game-by-game scores; "
              f"{match}, every record matches the final CFP ranking, and every game between two playoff teams is checked "
              "in both schedules.",
              X.TAGS + " #selectionsunday #cfbplayoff"]
    return "\n".join(lines), most_close


def sel_grid(out_dir):
    rep = C.Report("selection grid")
    today = CP._today()
    key = f"cfp-sel-grid-{CP._season(today)}"
    already_posted(key)
    F = CP.playoff_field(rep, today)
    CP._save(out_dir, F)
    rows = build_rows(F, rep, F["records"])
    if not rep.ok:
        raise DataError("Season grid checks failed: " + "; ".join(i["detail"] for i in rep.blocked)[:300])
    thru = X.ncaa_through()
    lag = any(X.et_day(g["date"]) > thru for r in rows for g in r["games"])
    cap, _ = _caption(rows, F, thru if lag else None)
    C.caption(rep, cap)
    from . import teamreply as TR
    TR.save(out_dir, "cfb", [(r["id"], r["name"],
                              f"{'(' + str(r['seed']) + ') ' if r['seeded'] else ''}{r['name']}: {r['record']}, "
                              f"{'outscoring' if r['margin'] >= 0 else 'outscored by'} teams by {abs(r['margin']):.1f} a game, "
                              f"{r['close'][0]}-{r['close'][1]} in one-score games "
                              f"(8 points or fewer).") for r in rows], what="season grid")
    sub = "All 12 playoff teams, every game this season"
    return _post(out_dir, key, "sel_grid", lambda p: chart("Dominant or {hl}?", "Lucky", sub, rows,
                                                           "ESPN scores · checked vs NCAA.com", p=p), cap, rep, hold=8.0)


X.BUILDERS.update({"sel_grid": sel_grid})
