"""One-off, Dec 31, 2026: Pro Bowl picks by team (rosters came out Wednesday night, Dec 30).

All 32 teams grouped by number of picks, with records underneath: winning teams with nobody vs losing teams with several.
Rosters are final (no game, no replacements), so both lists are saved here, copied from NFL.com's position rosters and ESPN's
team-by-team list. The build stops unless they agree on every team. Records come from the usual verified finals.
"""
import re
from collections import defaultdict
from datetime import date, datetime
from html import escape
from zoneinfo import ZoneInfo

from . import checks as C
from . import data as D
from . import light as L
from . import news as NEWS
from . import stats as ST
from .posts import DataError, NoContent
from .v2 import _post

LAST_DAY = date(2026, 12, 31)
RED = "#DC2626"
# https://www.nfl.com/news/2027-pro-bowl-complete-afc-roster-revealed (and -nfc-)
NFL_COM = {
    "ARI": "Trey McBride|Budda Baker",
    "ATL": "Bijan Robinson|Chris Lindstrom",
    "BAL": "Zay Flowers|Kyle Hamilton",
    "BUF": "Josh Allen|James Cook|Dion Dawkins|O'Cyrus Torrence|Gregory Rousseau|Amani Hooker",
    "CHI": "Caleb Williams|Darnell Wright|Joe Thuney|Jeffery Simmons",
    "CIN": "Joe Burrow|Ja'Marr Chase|Tee Higgins|Amarius Mims|Boye Mafe|Dexter Lawrence|Evan McPherson",
    "CLE": "Harold Fannin Jr.|Carson Schwesinger|Denzel Ward",
    "DAL": "CeeDee Lamb|Cooper Beebe|Quinnen Williams",
    "DEN": "Garett Bolles|Quinn Meinerz|Zach Allen|Alex Singleton|Patrick Surtain II|Devon Key",
    "DET": "Jared Goff|Jahmyr Gibbs|Amon-Ra St. Brown|Penei Sewell|Aidan Hutchinson",
    "GB": "Xavier McKinney",
    "HOU": "Will Anderson Jr.|Derek Stingley Jr.",
    "IND": "Jonathan Taylor",
    "JAX": "Parker Washington|Travis Hunter|Jessie Bates|Ross Matiscik",
    "KC": "Patrick Mahomes|Kenneth Walker III|Trey Smith|Creed Humphrey|Chris Jones",
    "LA": "Myles Garrett|Nate Landman|Trent McDuffie",
    "LV": "Connor Heyward|Brock Bowers|Maxx Crosby|AJ Cole|Dylan Laube",
    "MIN": "Justin Jefferson|Dallas Turner|Andrew Van Ginkel|Byron Murphy|Myles Price",
    "NO": "Chase Young",
    "NYJ": "David Bailey",
    "PHI": "Jalen Carter|Quinyon Mitchell",
    "PIT": "Zach Frazier|T.J. Watt",
    "SEA": "Jaxon Smith-Njigba|Quenton Nelson|Devon Witherspoon|Nick Emmanwori|Michael Dickson",
    "SF": "Brock Purdy|Christian McCaffrey|Kyle Juszczyk|George Kittle|Trent Williams|Jake Brendel|Nick Bosa|Fred Warner|Siran Neal|Jon Weeks",
    "TB": "Chase McLaughlin",
}
# https://www.espn.com/nfl/story/_/id/50912722
ESPN = {
    "ARI": "Budda Baker|Trey McBride",
    "ATL": "Chris Lindstrom|Bijan Robinson",
    "BAL": "Zay Flowers|Kyle Hamilton",
    "BUF": "Josh Allen|James Cook III|Dion Dawkins|Amani Hooker|Greg Rousseau|O'Cyrus Torrence",
    "CHI": "Jeffery Simmons|Joe Thuney|Caleb Williams|Darnell Wright",
    "CIN": "Joe Burrow|Ja'Marr Chase|Tee Higgins|Dexter Lawrence II|Boye Mafe|Evan McPherson|Amarius Mims",
    "CLE": "Harold Fannin Jr.|Carson Schwesinger|Denzel Ward",
    "DAL": "Cooper Beebe|CeeDee Lamb|Quinnen Williams",
    "DEN": "Zach Allen|Garett Bolles|Devon Key|Quinn Meinerz|Alex Singleton|Pat Surtain II",
    "DET": "Jahmyr Gibbs|Jared Goff|Aidan Hutchinson|Penei Sewell|Amon-Ra St. Brown",
    "GB": "Xavier McKinney",
    "HOU": "Will Anderson Jr.|Derek Stingley Jr.",
    "IND": "Jonathan Taylor",
    "JAX": "Jessie Bates III|Travis Hunter|Ross Matiscik|Parker Washington",
    "KC": "Creed Humphrey|Chris Jones|Patrick Mahomes|Trey Smith|Kenneth Walker III",
    "LA": "Myles Garrett|Nate Landman|Trent McDuffie",
    "LV": "Brock Bowers|AJ Cole|Maxx Crosby|Connor Heyward|Dylan Laube",
    "MIN": "Justin Jefferson|Byron Murphy Jr.|Myles Price|Dallas Turner|Andrew Van Ginkel",
    "NO": "Chase Young",
    "NYJ": "David Bailey",
    "PHI": "Jalen Carter|Quinyon Mitchell",
    "PIT": "Zach Frazier|T.J. Watt",
    "SEA": "Michael Dickson|Nick Emmanwori|Quenton Nelson|Jaxon Smith-Njigba|Devon Witherspoon",
    "SF": "Nick Bosa|Jake Brendel|Kyle Juszczyk|George Kittle|Christian McCaffrey|Siran Neal|Brock Purdy|Fred Warner|Jon Weeks|Trent Williams",
    "TB": "Chase McLaughlin",
}
SAME = {"greg rousseau": "gregory rousseau", "pat surtain": "patrick surtain"}


def _norm(name):
    n = re.sub(r"\s+(Jr\.?|II|III|IV)$", "", name.strip()).lower()
    return SAME.get(n, n)


def picks(rep):
    a = {t: NFL_COM.get(t, "").split("|") if t in NFL_COM else [] for t in D.TEAMS}
    b = {t: ESPN.get(t, "").split("|") if t in ESPN else [] for t in D.TEAMS}
    for t in D.TEAMS:
        rep.require(sorted(map(_norm, a[t])) == sorted(map(_norm, b[t])), f"pro bowl: {t} players match, NFL.com vs ESPN", f"{a[t]} vs {b[t]}")
    rep.require(sum(map(len, a.values())) == 88, "pro bowl: 88 players, the number the NFL announced", str(sum(map(len, a.values()))))
    rep.require(set(NFL_COM) | set(ESPN) <= set(D.TEAMS), "pro bowl: known teams only", "unknown team")
    return a


def board(title, hl, sub, rows, source, p=1.0):
    """rows: [(picks, [dict(logo, name, rec, hit)])], most picks first."""
    css = """<style>.bd{flex:1;display:flex;flex-direction:column;gap:9px;margin-top:20px;min-height:0}
.br{flex:1;display:flex;align-items:center;background:#fff;border-radius:18px;box-shadow:0 3px 0 rgba(0,0,0,.06);min-height:0}
.br .n{width:112px;text-align:center;font-family:"Baloo 2";font-weight:800;font-size:66px;line-height:1}
.br .c{width:114px;text-align:center;border-radius:14px;padding:5px 0}.br .g{height:66px;display:flex;align-items:center;justify-content:center}
.br .r{font-weight:800;font-size:25px;line-height:1.1;color:#4B5563}.br .hit{outline:5px solid #DC2626;outline-offset:-2px;background:#fff}
.br .hit .r{color:#DC2626}</style>"""
    out = []
    for i, (n, teams) in enumerate(rows):
        op = max(0.0, min(1.0, (p - i / len(rows) * .65) / .35))
        cells = "".join(f'<div class="c{" hit" if t["hit"] else ""}"><div class="g">{L._logo(t["logo"], t["name"], 66, 100)}</div>'
                        f'<div class="r">{escape(t["rec"])}</div></div>' for t in teams)
        out.append(f'<div class="br" style="{"background:#FEF3C7;" if n == 0 else ""}"><div class="n" style="color:{RED if n == 0 else "#1F2937"}">{n}</div>'
                   f'<div style="display:flex;gap:2px;opacity:{op:.2f}">{cells}</div></div>')
    fs, t = L._title(title, hl, size=96)
    return L._page(f'''{css}<div class="t" style="--hl:{RED};font-size:{fs}px">{t}</div><div class="s" style="color:#1F2937">{escape(sub)}</div>
<div class="bd">{"".join(out)}</div>''', True, source)


def pro_bowl(ctx, out_dir):
    from . import teamreply as TR
    from .logos import logo_uri
    if datetime.now(ZoneInfo("America/Los_Angeles")).date() > LAST_DAY:
        raise NoContent("The Dec 31 Pro Bowl one-off is over.")
    rep = C.Report("pro bowl picks").extend(ctx.report)
    t, pb = ST.nfl_teams(ctx, rep), picks(rep)
    rep.require(len({r["g"] for r in t.values()}) == 1, "pro bowl: every team has played the same number of games", str({a: r["g"] for a, r in t.items()}))
    if not rep.ok:
        raise DataError("Pro Bowl checks failed: " + "; ".join(i["detail"] for i in rep.blocked)[:300])
    nm, wk, n = (lambda a: D.TEAMS[a][0]), ctx.thru_week, {a: len(v) for a, v in pb.items()}
    best = lambda a: (-t[a]["w"] - t[a]["t"] / 2, nm(a))
    rob = sorted((a for a in t if n[a] == 0 and t[a]["w"] > t[a]["l"]), key=best)
    if len(rob) < 2:
        raise NoContent("Fewer than two winning teams were shut out.")
    groups = defaultdict(list)
    for a in sorted(t, key=best):
        groups[n[a]].append({"logo": logo_uri(a), "name": nm(a), "rec": t[a]["record"], "hit": a in rob})
    rows = sorted(groups.items(), reverse=True)
    rec = lambda a: f"{nm(a)} ({t[a]['record']})"
    lose = sorted((a for a in t if t[a]["w"] < t[a]["l"]), key=lambda a: (-n[a], nm(a)))[0]
    top = max(n, key=n.get)
    cap = "\n".join([
        f"{len(rob)} NFL teams have a winning record and zero Pro Bowlers: {', '.join(map(rec, rob))} 😳", "",
        f"Meanwhile the {rec(lose)} got {n[lose]}.", "",
        f"Most picks: {rec(top)} with {n[top]}.",
        f"Shut out: {', '.join(rec(a) for a in sorted((a for a in t if n[a] == 0), key=best))}.", "",
        "Who got robbed? Name the player 👇", "📤 Send this to the fan whose team got snubbed.", "",
        f"2027 Pro Bowl rosters: 88 players picked by fans, players and coaches. Records thru Week {wk}.",
        "Data: NFL.com and ESPN rosters, matched player by player.", "#nfl #probowl #nflstats #panthers #patriots"])
    C.caption(rep, cap)
    TR.save(out_dir, "nfl", [(a, nm(a), f"{rec(a)}: " + (f"{n[a]} Pro Bowl pick{'s' * (n[a] > 1)}: {', '.join(pb[a])}." if n[a] else "no Pro Bowl picks this year."))
                             for a in t], what="Pro Bowl picks")
    return _post(out_dir, "news-2026-12-31-pro-bowl", "pro_bowl", lambda p: board(
        "{hl} Winning Teams,\nZero Pro Bowlers", str(len(rob)), f"Pro Bowl picks per team · records thru Week {wk}", rows, "NFL.com, ESPN", p=p),
        cap, rep, hold=7.0)


NEWS.BUILDERS_CTX["pro_bowl"] = pro_bowl
