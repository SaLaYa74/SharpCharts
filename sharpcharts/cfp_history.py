"""Playoff upset history (owner, Dec 7: "a historical trend analysis of what seeds win what games... traditionally,
there's at least one... underdog that wins"; "Build both").

Every game of every completed 12-team College Football Playoff (it began in the 2024 season). "Underdog" = the
higher-numbered seed. Two posts, each timed to the games:
  cfp_upsets  the day before the first round: how often the underdog wins, round by round
  cfp_byes    before the quarterfinals: top-4 seeds (the bye teams) in their first playoff game, plus this year's byes

Checks (any failure blocks the post): each season's bracket from Wikipedia (seeds, teams, scores) must match ESPN game
by game: same two teams in the same round, the same score, and ESPN's seed for each team (its playoff summary lists the
seed as the team's rank: 2024 Boise State is 3 there, though it was ranked 9th). Each season has 11 games (4/4/2/1),
seeds 1-12 once each, byes (1-4) only from the quarterfinals, and every later-round team won its previous game.
"""
import json
import re
import urllib.parse
from collections import defaultdict
from datetime import date, datetime, timedelta
from html import escape

from . import cfp as X
from . import cfp_playoff as CP
from . import checks as C
from . import light as L
from .data import _get
from .logos import logo_uri
from .posts import DataError, NoContent, already_posted
from .v2 import _post

FIRST_SEASON = 2024
WIKI = "https://en.wikipedia.org/w/api.php?"
ROUNDS = {1: "First round", 2: "Quarterfinals", 3: "Semifinals", 4: "Title game"}
ESPN_ROUND = (("First Round", 1), ("Quarterfinal", 2), ("Semifinal", 3), ("National Championship", 4))
GREEN, RED, ORANGE, INK, GRAY = "#16A34A", "#DC2626", "#F97316", "#1F2937", "#9CA3AF"
_HIST = {}


def _clean(v):
    while re.search(r"\{\{[^{}]*\}\}", v):
        v = re.sub(r"\{\{[^{}]*\}\}", "", v)                       # {{small|(2OT)}} and friends
    v = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", v)          # [[2024 Texas Longhorns football team|Texas]]
    return re.sub(r"<[^>]+>|'''|''", "", v).strip()


def wiki_bracket(season):
    """[(round, (seed, team, score), (seed, team, score))] from Wikipedia's bracket template for that playoff."""
    page = f"Template:{season + 1} College Football Playoff"
    d = json.loads(_get(WIKI + urllib.parse.urlencode({"action": "parse", "page": page, "prop": "wikitext",
                                                        "format": "json", "redirects": 1})))
    t = d["parse"]["wikitext"]["*"]
    # Peel templates from the inside out ({{small|({{Tooltip|2OT|Double overtime}})}}), never the bracket itself.
    while True:
        t2 = re.sub(r"\{\{[^{}]*\}\}", lambda m: m.group(0) if "RD1-" in m.group(0) else "", t)
        if t2 == t:
            break
        t = t2
    p = {k: _clean(v) for k, v in re.findall(r"\|\s*(RD\d-(?:seed|team|score)\d+)\s*=\s*((?:\[\[[^\]]*\]\]|[^|\n])*)", t)}
    out = []
    for rd in (1, 2, 3, 4):
        k = 1
        while f"RD{rd}-team{k}" in p:
            a = (int(p[f"RD{rd}-seed{k}"]), p[f"RD{rd}-team{k}"], int(p[f"RD{rd}-score{k}"]))
            b = (int(p[f"RD{rd}-seed{k + 1}"]), p[f"RD{rd}-team{k + 1}"], int(p[f"RD{rd}-score{k + 1}"]))
            out.append((rd, a, b))
            k += 2
    return out


def espn_games(season):
    """{frozenset(normalized names): dict(round, date, teams={norm: dict(id, name, seed, score, won)})} from ESPN."""
    out, d = {}, date(season, 12, 10)
    while d <= date(season + 1, 1, 26):
        for e in CP._events(d):
            note = CP._notes(e)
            if "College Football Playoff" not in note or not e["competitions"][0]["status"]["type"].get("completed"):
                continue
            rd = next((r for k, r in ESPN_ROUND if k in note), None)
            h = json.loads(_get(X.ESPN_SUMMARY.format(e["id"])))["header"]["competitions"][0]["competitors"]
            teams = {X._norm(c["team"]["location"]): {"id": c["team"]["id"], "name": c["team"]["location"],
                                                      "seed": c.get("rank"), "score": int(c["score"]), "won": bool(c.get("winner"))}
                     for c in h}
            out[frozenset(teams)] = {"round": rd, "date": e["date"], "teams": teams}
        d += timedelta(days=1)
    return out


def history(rep, before):
    """Every checked game of every completed 12-team playoff (seasons FIRST_SEASON .. before - 1): list of dicts
    season, round, date, fav/dog (dict id, name, seed, score), dog_won."""
    if before in _HIST:
        return _HIST[before]
    games = []
    for season in range(FIRST_SEASON, before):
        W, E = wiki_bracket(season), espn_games(season)
        rounds = [rd for rd, _, _ in W]
        rep.require([rounds.count(r) for r in (1, 2, 3, 4)] == [4, 4, 2, 1], f"history {season}: Wikipedia bracket has 11 games (4/4/2/1)", f"{rounds}")
        rep.require(len(E) == 11, f"history {season}: ESPN lists 11 playoff games", f"{len(E)}")
        seeds = {}
        for rd, a, b in W:
            key = frozenset((X._norm(a[1]), X._norm(b[1])))
            e = E.get(key)
            if not rep.require(e is not None, f"history {season}: {a[1]} vs {b[1]} found on ESPN", f"round {rd}"):
                continue
            ok = e["round"] == rd and all(e["teams"][X._norm(n)]["seed"] == s and e["teams"][X._norm(n)]["score"] == sc
                                          for s, n, sc in (a, b))
            rep.require(ok, f"history {season}: ({a[0]}) {a[1]} {a[2]}, ({b[0]}) {b[1]} {b[2]} matches ESPN (round, seeds, score)",
                        json.dumps({k: (v["seed"], v["score"]) for k, v in e["teams"].items()}) + f" round {e['round']}")
            rep.require(a[2] != b[2] and sum(t["won"] for t in e["teams"].values()) == 1,
                        f"history {season}: {a[1]} vs {b[1]} has one winner", "")
            for s, n, _ in (a, b):
                seeds.setdefault(X._norm(n), set()).add(s)
            fav, dog = sorted((a, b), key=lambda t: t[0])
            T = lambda t: dict(e["teams"][X._norm(t[1])], seed=t[0])
            games.append({"season": season, "round": rd, "date": e["date"], "fav": T(fav), "dog": T(dog), "dog_won": dog[2] > fav[2]})
        flat = sorted(s for v in seeds.values() for s in v)
        rep.require(all(len(v) == 1 for v in seeds.values()) and flat == list(range(1, 13)),
                    f"history {season}: seeds 1-12, one team each", f"{flat}")
        mine = [g for g in games if g["season"] == season]
        rep.require(all(g["fav"]["seed"] > 4 for g in mine if g["round"] == 1), f"history {season}: byes skip the first round", "")
        for g in mine:
            if g["round"] == 1:
                continue
            for side in ("fav", "dog"):
                t = g[side]
                if g["round"] == 2 and t["seed"] <= 4:
                    continue
                prev = [h for h in mine if h["round"] == g["round"] - 1 and t["id"] in (h["fav"]["id"], h["dog"]["id"])]
                won = bool(prev) and (prev[0]["dog"]["id"] == t["id"]) == prev[0]["dog_won"]
                rep.require(won, f"history {season}: {t['name']} won its previous game to reach round {g['round']}", "")
    if not rep.ok:
        raise DataError("Playoff history checks failed: " + "; ".join(i["detail"] for i in rep.blocked)[:300])
    _HIST[before] = games
    return games


def by_round(games):
    out = {}
    for rd in ROUNDS:
        g = [x for x in games if x["round"] == rd]
        out[rd] = (sum(x["dog_won"] for x in g), len(g))
    return out


def seasons_label(games):
    ys = sorted({g["season"] for g in games})
    return f"{ys[0]}" if len(ys) == 1 else (f"{ys[0]} & {ys[1]}" if len(ys) == 2 else f"{ys[0]}-{ys[-1]}")


# ------------------------------------------------------------------ post 1: underdogs by round
def upsets_card(title, hl, sub, note, rows, callout, now, source, p=1.0):
    """rows: [dict(label, small, w, n, winners=[dict(seed, logo, name)])]: w upsets in n games, with the logos of the
    teams that pulled them. now: this year's matchups [dict(a=dict(seed, logo, name), b=...)].
    Dec 7 (owner): "I want to know immediately this is college football playoff talk" -> the CFP pill, logos on every
    round, and this year's first round along the bottom (like the bye card's "This year's byes")."""
    css = f"""<style>
.upill{{align-self:center;background:{INK};color:#FDE047;font-family:"Baloo 2";font-weight:800;font-size:30px;
        letter-spacing:2px;border-radius:999px;padding:6px 28px;margin-bottom:16px}}
.ud{{flex:1;display:flex;flex-direction:column;justify-content:center;gap:30px;margin-top:8px;min-height:0}}
.un{{font-size:24px;font-weight:800;color:#6B7280;text-align:center;margin-top:10px}}
.ur{{display:grid;grid-template-columns:300px 1fr 150px;grid-template-rows:auto auto;align-items:center;column-gap:18px;row-gap:8px}}
.ul{{grid-row:span 2;font-family:"Baloo 2";font-weight:800;font-size:46px;line-height:1}}
.ul small{{display:block;font-family:Nunito;font-size:22px;color:#6B7280;margin-top:6px;font-weight:800}}
.ut{{height:78px;background:#EEF0F4;border-radius:16px;overflow:hidden}}
.ub{{height:100%;border-radius:14px;display:flex;align-items:center;justify-content:flex-end;padding-right:16px;
     font-family:"Baloo 2";font-weight:800;font-size:32px;color:#fff}}
.uv{{font-family:"Baloo 2";font-weight:800;font-size:50px;text-align:right;line-height:1}}
.uv small{{display:block;font-family:Nunito;font-size:20px;color:#6B7280;margin-top:4px}}
.uw{{grid-column:2 / 4;display:flex;align-items:center;gap:12px;min-height:50px}}
.uw span{{position:relative;width:50px;height:50px;display:flex;align-items:center;justify-content:center}}
.uw b{{position:absolute;right:-8px;bottom:-6px;background:{ORANGE};color:#fff;font-family:"Baloo 2";font-size:17px;
       line-height:1;border-radius:999px;padding:3px 7px}}
.uw em{{font-style:normal;font-size:20px;font-weight:800;color:#6B7280;margin-right:2px}}
.uc{{align-self:center;background:{INK};color:#fff;font-family:"Baloo 2";font-weight:800;font-size:40px;
     border-radius:999px;padding:8px 36px;margin-top:8px}}
.uc em{{font-style:normal;color:#FDE047}}
.unl{{text-align:center;font-family:"Baloo 2";font-weight:800;font-size:30px;color:{INK};margin-top:22px}}
.unow{{display:flex;justify-content:center;gap:14px;margin-top:10px}}
.unow div{{display:flex;align-items:center;gap:6px;background:#fff;border-radius:16px;padding:8px 12px;
           box-shadow:0 2px 10px rgba(31,41,55,.08);font-family:"Baloo 2";font-weight:800;font-size:24px;color:#6B7280}}
.unow i{{width:54px;height:54px;display:flex;align-items:center;justify-content:center}}
</style>"""
    out = []
    for k, r in enumerate(rows):
        pct = r["w"] / r["n"] if r["n"] else 0
        q = max(0.0, min(1.0, (p - 0.1 * k) / 0.5))
        col = ORANGE if pct > .5 else "#94A3B8"
        bar = (f'<div class="ub" style="width:{max(8, 100 * pct) * q:.1f}%;background:{col}">'
               f'{round(100 * pct) if pct >= .2 and q > .9 else ""}{"%" if pct >= .2 and q > .9 else ""}</div>')
        logos = "".join(f'<span title="{escape(t["name"])}">{L._logo(t["logo"], t["name"], 50, 100)}<b>{t["seed"]}</b></span>'
                        for t in r["winners"])
        win = (f'<div class="uw" style="opacity:{min(1, q * 1.4):.2f}"><em>Upsets by:</em>{logos}</div>' if r["winners"] else
               '<div class="uw"><em>No upsets yet</em></div>')
        out.append(f'<div class="ur"><div class="ul">{escape(r["label"])}<small>{escape(r["small"])}</small></div>'
                   f'<div class="ut">{bar}</div><div class="uv" style="color:{col if pct > .5 else INK}">{r["w"]} of {r["n"]}'
                   f'<small>upsets</small></div>{win}</div>')
    chips = "".join(f'<div><i>{L._logo(m["a"]["logo"], m["a"]["name"], 54, 100)}</i>{m["a"]["seed"]} v {m["b"]["seed"]}'
                    f'<i>{L._logo(m["b"]["logo"], m["b"]["name"], 54, 100)}</i></div>' for m in now)
    fs, t = L._title(title, hl, size=88)
    shown = 1 if p >= .97 else 0
    body = (f'{css}<div class="upill">COLLEGE FOOTBALL PLAYOFF</div>'
            f'<div class="t" style="--hl:{ORANGE};font-size:{fs}px">{t}</div><div class="s">{escape(sub)}</div>'
            f'<div class="un">{escape(note)}</div><div class="ud">{"".join(out)}</div>'
            f'<div class="uc" style="opacity:{shown}">{callout}</div>'
            f'<div class="unl" style="opacity:{shown}">This year\'s first round:</div><div class="unow" style="opacity:{shown}">{chips}</div>')
    return L._page(body, True, source)


def cfp_upsets(out_dir, today=None):
    today = today or CP._today()
    season = CP._season(today)
    key = f"cfp-upsets-{season}"
    already_posted(key)
    fr = sorted((e for d in CP._days(date(season, 12, 10), date(season, 12, 26)) for e in CP.cfp_games(d, "First Round")),
                key=lambda e: e["date"])
    if len(fr) != 4 or not all(CP._known(e) for e in fr):
        raise DataError("This year's first round isn't set on ESPN yet.")
    if any(e["competitions"][0]["status"]["type"].get("state") != "pre" for e in fr):
        raise NoContent("The first round has started; the upset-history post is a preview.")
    F = CP.saved_field(season)
    if not F or not F.get("seeds"):
        raise DataError("No saved Selection Sunday field with seeds.")
    rep = C.Report("cfp upsets")
    games = history(rep, season)
    br = by_round(games)
    later_w = sum(br[r][0] for r in (2, 3, 4))
    later_n = sum(br[r][1] for r in (2, 3, 4))
    fr_w, fr_n = br[1]
    total_w, total_n = sum(w for w, _ in br.values()), sum(n for _, n in br.values())
    yrs = seasons_label(games)
    champs = sorted((g for g in games if g["round"] == 4), key=lambda g: g["season"])
    champ_txt = "; ".join(f"{g['season']}: ({(g['dog'] if g['dog_won'] else g['fav'])['seed']}) "
                          f"{(g['dog'] if g['dog_won'] else g['fav'])['name']} won it all" for g in champs)
    # this year's first round, with each matchup's seed history
    S = {i: s for i, s in F["seeds"].items()}
    pair_lines, replies, now = [], [], []
    for e in fr:
        a, b = sorted((c["team"]["id"] for c in CP._sides(e)), key=lambda i: S.get(i, 99))
        sa, sb = S.get(a), S.get(b)
        now.append({"a": {"seed": sa, "name": F["names"].get(a, a), "logo": logo_uri(a, "ncaa")},
                    "b": {"seed": sb, "name": F["names"].get(b, b), "logo": logo_uri(b, "ncaa")}})
        if not rep.require(sa and sb and sa + sb == 17, f"upsets: {F['names'].get(a)} vs {F['names'].get(b)} is a 5-12/6-11/7-10/8-9 game", f"{sa} vs {sb}"):
            continue
        same = [g for g in games if g["round"] == 1 and (g["fav"]["seed"], g["dog"]["seed"]) == (sa, sb)]
        fw = sum(not g["dog_won"] for g in same)
        kick = datetime.fromisoformat(e["date"].replace("Z", "+00:00")).astimezone(CP.PT)
        hist = f"{sa} seeds are {fw}-{len(same) - fw} vs {sb} seeds"
        pair_lines.append(f"🏈 ({sa}) {F['names'][a]} vs ({sb}) {F['names'][b]}, {kick:%a} {kick:%-I:%M %p} PT ({hist})".replace(":00 ", " "))
        for i, s, o, so_ in ((a, sa, b, sb), (b, sb, a, sa)):
            replies.append((i, F["names"][i], f"({s}) {F['names'][i]} vs ({so_}) {F['names'][o]} in the first round: since "
                            f"2024, {hist}. Upsets: {fr_w} of {fr_n} first-round games, {later_w} of {later_n} after that."))
    win = lambda rd: [{"seed": g["dog"]["seed"], "name": g["dog"]["name"], "logo": logo_uri(g["dog"]["id"], "ncaa")}
                      for g in sorted(games, key=lambda g: (g["season"], g["date"])) if g["round"] == rd and g["dog_won"]]
    rows = [{"label": ROUNDS[1], "small": "5v12 · 6v11 · 7v10 · 8v9", "w": fr_w, "n": fr_n, "winners": win(1)},
            {"label": ROUNDS[2], "small": "bye teams (1-4) play", "w": br[2][0], "n": br[2][1], "winners": win(2)},
            {"label": ROUNDS[3], "small": "", "w": br[3][0], "n": br[3][1], "winners": win(3)},
            {"label": ROUNDS[4], "small": "", "w": br[4][0], "n": br[4][1], "winners": win(4)}]
    for r in rows:
        rep.require(len(r["winners"]) == r["w"], f"upsets: {r['label']} logos match its upset count", f"{len(r['winners'])} vs {r['w']}")
    if not rep.ok:
        raise DataError("Upset history checks failed: " + "; ".join(i["detail"] for i in rep.blocked)[:300])
    cap = "\n".join([
        f"Favorites have won {fr_n - fr_w} of {fr_n} first-round games in the 12-team playoff. After that, the higher-"
        f"numbered seed has won {later_w} of {later_n}. 👀", "",
        *[f"{ROUNDS[r]}: {br[r][0]} upset{'s' if br[r][0] != 1 else ''} in {br[r][1]} games" for r in ROUNDS],
        f"All games: {total_w} upsets in {total_n}.", "",
        champ_txt + ".", "",
        "This year's first round:", *pair_lines, "",
        "Who pulls the upset this year? 👇",
        "📤 Send this to the fan whose team has a bye.", "",
        f"Upset = the higher-numbered seed wins. Every game of the {yrs} College Football Playoffs (the 12-team format began "
        f"in 2024). Data: seeds and scores from ESPN, checked game by game against Wikipedia's brackets.",
        X.TAGS + " #cfbplayoff"])
    C.caption(rep, cap)
    from . import teamreply as TR
    TR.save(out_dir, "cfb", replies, what="first-round seed history")
    callout = f"After round one: <em>{later_w} upsets in {later_n} games</em>"
    return _post(out_dir, key, "cfp_upsets", lambda p: upsets_card(
        "Favorites Win Round One.\n{hl}", "Then It's Chaos.", f"How often the upset happens · {yrs} playoffs",
        "Upset = the higher-numbered seed wins (a 9 over an 8, a 12 over a 5)", rows, callout,
        sorted(now, key=lambda m: m["a"]["seed"]), "ESPN · checked vs Wikipedia brackets",
        p=p), cap, rep, hold=6.0)


# ------------------------------------------------------------------ post 2: the bye curse
def byes_card(title, hl, sub, rows, now, source, p=1.0):
    """rows: [dict(season, bye(id,name,seed,score,logo), opp(...), won)] ; now: [dict(seed, name, logo)] this year's byes."""
    css = f"""<style>
.bz{{flex:1;display:flex;flex-direction:column;justify-content:center;gap:14px;margin-top:16px;min-height:0}}
.br{{display:grid;grid-template-columns:78px 60px 1fr 168px 60px 1fr;align-items:center;gap:12px;height:76px;
     background:#fff;border-radius:16px;padding:0 16px;box-shadow:0 2px 10px rgba(31,41,55,.06)}}
.by{{font-family:"Baloo 2";font-weight:800;font-size:26px;color:#6B7280}}
.bl{{width:60px;height:60px;display:flex;align-items:center;justify-content:center}}
.bn{{font-weight:800;font-size:26px;white-space:nowrap;overflow:hidden;line-height:1.05}}
.bn small{{display:block;font-size:19px;color:#6B7280}}
.bc{{font-family:"Baloo 2";font-weight:800;font-size:28px;color:#fff;border-radius:12px;text-align:center;padding:6px 0;line-height:1.1}}
.bc small{{display:block;font-size:18px;opacity:.9}}
.bnow{{display:flex;align-items:center;justify-content:center;gap:22px;margin-top:22px}}
.bnow b{{font-family:"Baloo 2";font-size:32px;color:{INK}}}
.bnow span{{display:flex;flex-direction:column;align-items:center;font-family:"Baloo 2";font-weight:800;font-size:22px;color:#6B7280}}
.bnow i{{width:74px;height:74px;display:flex;align-items:center;justify-content:center}}
</style>"""
    out = []
    for k, r in enumerate(rows):
        q = max(0.0, min(1.0, (p - 0.07 * k) / 0.3))
        b, o = r["bye"], r["opp"]
        chip = (f'<div class="bc" style="background:{GREEN if r["won"] else RED}">{"WON" if r["won"] else "LOST"}'
                f'<small>{b["score"]}-{o["score"]}</small></div>')
        out.append(f'<div class="br" style="opacity:{min(1, q * 1.5):.2f};transform:translateX({(1 - q) * 60:.0f}px)">'
                   f'<div class="by">{r["season"]}</div><div class="bl">{L._logo(b["logo"], b["name"], 60, 100)}</div>'
                   f'<div class="bn">({b["seed"]}) {escape(b["name"])}<small>had a bye</small></div>{chip}'
                   f'<div class="bl">{L._logo(o["logo"], o["name"], 60, 100)}</div>'
                   f'<div class="bn">vs ({o["seed"]}) {escape(o["name"])}</div></div>')
    nows = "".join(f'<span><i>{L._logo(t["logo"], t["name"], 74, 100)}</i>({t["seed"]}) {escape(t["short"])}</span>' for t in now)
    fs, t = L._title(title, hl, size=96)
    body = (f'{css}<div class="t" style="--hl:{RED};font-size:{fs}px">{t}</div><div class="s">{escape(sub)}</div>'
            f'<div class="bz">{"".join(out)}</div><div class="bnow" style="opacity:{1 if p >= .95 else 0}"><b>This year\'s byes:</b>{nows}</div>')
    return L._page(body, True, source)


def cfp_byes(out_dir, today=None):
    today = today or CP._today()
    season = CP._season(today)
    key = f"cfp-byes-{season}"
    already_posted(key)
    qf = sorted((e for d in CP._days(date(season, 12, 26), date(season + 1, 1, 4)) for e in CP.cfp_games(d, "Quarterfinal")),
                key=lambda e: e["date"])
    if qf and any(e["competitions"][0]["status"]["type"].get("state") != "pre" for e in qf):
        raise NoContent("The quarterfinals have started; the bye-history post is a preview.")
    F = CP.saved_field(season)
    if not F or not F.get("seeds"):
        raise DataError("No saved Selection Sunday field with seeds.")
    rep = C.Report("cfp byes")
    games = history(rep, season)
    qg = sorted((g for g in games if g["round"] == 2), key=lambda g: (g["season"], g["fav"]["seed"]))
    rows = []
    for g in qg:
        rep.require(g["fav"]["seed"] <= 4, f"byes: {g['fav']['name']} ({g['season']}) is a top-4 seed in its quarterfinal", "")
        rows.append({"season": g["season"], "won": not g["dog_won"],
                     "bye": dict(g["fav"], logo=logo_uri(g["fav"]["id"], "ncaa")), "opp": dict(g["dog"], logo=logo_uri(g["dog"]["id"], "ncaa"))})
    w = sum(r["won"] for r in rows)
    l_ = len(rows) - w
    byes_now = sorted(F["byes"], key=lambda i: F["seeds"][i])
    rep.require(len(byes_now) == 4 and [F["seeds"][i] for i in byes_now] == [1, 2, 3, 4], "byes: this year's byes are seeds 1-4",
                f"{[(F['names'][i], F['seeds'][i]) for i in byes_now]}")
    if not rep.ok:
        raise DataError("Bye history checks failed: " + "; ".join(i["detail"] for i in rep.blocked)[:300])
    from .resume import SHORT
    now = [{"seed": F["seeds"][i], "name": F["names"][i], "short": SHORT.get(F["names"][i], F["names"][i]),
            "logo": logo_uri(i, "ncaa")} for i in byes_now]
    winners = [r for r in rows if r["won"]]
    # this year's quarterfinal matchups, if the first round is done
    S = F["seeds"]
    qlines = []
    for e in qf:
        if not CP._known(e):
            continue
        a, b = sorted((c["team"]["id"] for c in CP._sides(e)), key=lambda i: S.get(i, 99))
        kick = datetime.fromisoformat(e["date"].replace("Z", "+00:00")).astimezone(CP.PT)
        qlines.append(f"🏈 ({S.get(a, '?')}) {F['names'].get(a, a)} vs ({S.get(b, '?')}) {F['names'].get(b, b)}, "
                      f"{kick:%a %b} {kick.day}")
    yrs = seasons_label(games)
    win_txt = (f"The only one to win: {winners[0]['season']} ({winners[0]['bye']['seed']}) {winners[0]['bye']['name']}"
               + (", and it went on to win the title." if any(g["round"] == 4 and g["season"] == winners[0]["season"] and
                                                             ((g["dog"] if g["dog_won"] else g["fav"])["id"] == winners[0]["bye"]["id"])
                                                             for g in games) else ".")) if len(winners) == 1 else ""
    cap = "\n".join([
        f"Teams with a first-round bye are {w}-{l_} in their first playoff game since the 12-team playoff began. 😬",
        win_txt, "",
        *[f"{r['season']}: ({r['bye']['seed']}) {r['bye']['name']} {'beat' if r['won'] else 'lost to'} ({r['opp']['seed']}) "
          f"{r['opp']['name']}, {r['bye']['score']}-{r['opp']['score']}" for r in rows], "",
        "This year's byes: " + ", ".join(f"({t['seed']}) {t['name']}" for t in now) + ".",
        *(["", "This year's quarterfinals:", *qlines] if qlines else []), "",
        "Rest or rust? Who breaks the curse? 👇",
        "📤 Send this to a fan of a team with a bye.", "",
        f"Top-4 seeds skip the first round, so the quarterfinal is their first playoff game. Every quarterfinal of the {yrs} "
        f"College Football Playoffs. Data: seeds and scores from ESPN, checked game by game against Wikipedia's brackets.",
        X.TAGS + " #cfbplayoff"])
    cap = re.sub(r"\n\n\n+", "\n\n", cap.replace("\n\n\n", "\n\n"))
    C.caption(rep, cap)
    from . import teamreply as TR
    lines = []
    for t, i in zip(now, byes_now):
        lines.append((i, t["name"], f"({t['seed']}) {t['name']} has a bye. Since 2024, bye teams are {w}-{l_} in their first "
                                     f"playoff game (the quarterfinal)."))
    TR.save(out_dir, "cfb", lines, what="bye history")
    return _post(out_dir, key, "cfp_byes", lambda p: byes_card(
        "Teams With a Bye\nAre {hl}", f"{w}-{l_}", f"Top-4 seeds in their first playoff game · {yrs}",
        rows, now, "ESPN · checked vs Wikipedia brackets", p=p), cap, rep, hold=7.0)


X.BUILDERS.update({"cfp_upsets": cfp_upsets, "cfp_byes": cfp_byes})
