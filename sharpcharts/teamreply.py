"""Comment-your-team replies, part 1: each chart saves what it showed for every team (owner, Dec 4: "I want you to be
able to auto reply on sharp charts too").

When a chart is built, save(out_dir, league, entries) writes teams.json next to its video: for each team, the names a
fan might type ("Texas", "Longhorns", "Hook em") and the one-line answer, made from the exact verified numbers on the
chart. sharpcharts/comments.py reads it and replies. A name that could mean two teams on the same chart is dropped.
"""
import json
import os
from functools import lru_cache

from .data import _get

ESPN_LIST = {"nfl": "https://site.api.espn.com/apis/site/v2/sports/football/nfl/teams",
             "nba": "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams"}
CFB_TEAM = "https://site.api.espn.com/apis/site/v2/sports/football/college-football/teams/{}"
NFL_TO_ESPN = {"LA": "LAR", "WAS": "WSH"}
# What fans actually type, beyond the school and mascot names ESPN gives us. Only unambiguous ones.
CFB_EXTRA = {"Alabama": ["bama", "roll tide"], "Georgia": ["uga", "dawgs", "go dawgs"], "Texas": ["hook em", "hook 'em"],
             "Michigan": ["go blue"], "Tennessee": ["vols", "go vols"], "Oklahoma": ["boomer sooner"],
             "LSU": ["geaux tigers"], "Notre Dame": ["irish"], "USC": ["fight on", "southern cal"],
             "Southern California": ["usc", "fight on"], "Miami": ["the u"], "Ole Miss": ["hotty toddy"],
             "Texas A&M": ["aggies", "gig em", "gig 'em"], "Florida": ["gators", "go gators"], "Oregon": ["ducks"],
             "Penn State": ["we are"], "Ohio State": ["buckeyes", "go bucks"], "Auburn": ["war eagle"],
             "Wake Forest": ["wake", "deacs"], "Texas Tech": ["wreck em", "wreck 'em"], "Utah": ["utes"]}
# Jan 1: the weekly scoreboard asks fans to comment their team, and they type these.
NFL_EXTRA = {"SF": ["niners"], "NE": ["pats"], "TB": ["bucs"], "JAX": ["jags", "duval"], "MIA": ["phins", "fins up"], "CIN": ["who dey"],
             "PHI": ["go birds", "fly eagles fly"], "GB": ["go pack", "go pack go"], "MIN": ["vikes", "skol"], "SEA": ["hawks"],
             "LAC": ["bolts", "bolt up"], "NYG": ["nyg", "big blue", "g men", "gmen"], "NYJ": ["nyj", "gang green"], "ARI": ["cards"],
             "BUF": ["bills mafia"], "CHI": ["bear down", "da bears"], "NO": ["who dat"], "KC": ["chiefs kingdom"], "PIT": ["stillers"],
             "DAL": ["dem boyz", "dem boys"], "LV": ["raider nation"], "WAS": ["httc"]}
NBA_EXTRA = {"PHI": ["sixers"], "MIN": ["wolves"], "POR": ["blazers"], "GS": ["dubs"], "OKC": ["okc"], "LAL": ["lal"]}


@lru_cache(maxsize=None)
def _league(league):
    d = json.loads(_get(ESPN_LIST[league]))
    out = {}
    for t in d["sports"][0]["leagues"][0]["teams"]:
        t = t["team"]
        out[t["abbreviation"]] = t
    return out


@lru_cache(maxsize=None)
def _cfb(team_id):
    try:
        return json.loads(_get(CFB_TEAM.format(team_id))).get("team", {})
    except Exception:
        return {}


def aliases(league, key, label):
    names = {label}
    if league == "cfb":
        t = _cfb(str(key))
        names |= {t.get("location", ""), t.get("name", ""), t.get("displayName", ""), t.get("shortDisplayName", "")}
        names |= set(CFB_EXTRA.get(label, [])) | set(CFB_EXTRA.get(t.get("location", ""), []))
    else:
        t = _league(league).get(NFL_TO_ESPN.get(key, key) if league == "nfl" else key, {})
        names |= {t.get("location", ""), t.get("name", ""), t.get("displayName", ""), t.get("shortDisplayName", "")}
        if league == "nba":
            names |= set(NBA_EXTRA.get(key, []))
        if league == "nfl":
            names |= set(NFL_EXTRA.get(key, []))
    return {n.strip().lower() for n in names if n and len(n.strip()) >= 3}


def save(out_dir, league, entries, what="", whole=False):
    """entries: [(team key, label, line)]. Writes teams.json; never fails the build. whole=True: a comment naming two teams gets both
    lines in full (comments.reply_text shortens lines that end the same way)."""
    try:
        teams = [{"label": label, "names": sorted(aliases(league, key, label)), "line": line,
                  **({"whole": True} if whole else {})} for key, label, line in entries]
        seen = {}
        for t in teams:
            for n in t["names"]:
                seen[n] = seen.get(n, 0) + 1
        for t in teams:
            t["names"] = [n for n in t["names"] if seen[n] == 1]
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "teams.json"), "w") as fh:
            json.dump({"league": league, "what": what, "teams": teams}, fh, indent=1)
    except Exception as e:                                  # replies are a bonus; a chart must still post
        print(f"  ! teams.json not saved: {type(e).__name__}: {e}")


def ordinal(k):
    return f"{k}{'th' if 10 <= k % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(k % 10, 'th')}"
