"""The posting calendar. Edit this file to change what posts when; no workflow changes needed.

Times are US Pacific. Days: 0=Mon … 6=Sun.
live=False means PREVIEW: the post is built, checked and saved to GitHub for review,
but not published. Flip to True once approved.
A job that can't run (no games today, data not ready, checks failed) is retried
hourly for WINDOW_HOURS, then skipped for the day.
"""
from dataclasses import dataclass

WINDOW_HOURS = 12
MAX_POSTS_PER_DAY = 3      # feed posts + Reels per day (Stories don't count); earliest jobs win
BIG_DAY_MAX = 3            # Nov 20: "big" jobs may go past the cap. Dec 14 (Jarvis): back to 3. Selection Sunday's 4 Reels
                           # decayed 18K -> 3K -> 864 -> 665 views and every post since sits at ~130-500 reach.
MIN_GAP_MINUTES = 120     # Dec 5: posts (not Stories) at least this far apart (40 min). Dec 14 (Jarvis): 2 hours, so a
                          # big day can't stack Reels on the same audience (Dec 6: 4 Reels in 2.5 h).

MON, TUE, WED, THU, FRI, SAT, SUN = range(7)
EVERY_DAY = (MON, TUE, WED, THU, FRI, SAT, SUN)


@dataclass(frozen=True)
class Job:
    name: str          # unique job id
    builder: str       # key in posts.BUILDERS / sports.BUILDERS, or "archive"
    days: tuple
    time: str          # "HH:MM" Pacific
    live: bool = False
    note: str = ""
    trial: bool = False   # Reels only: post as a Trial Reel (non-followers first)
    start: str = ""       # "YYYY-MM-DD": don't run before this date (lets a replacement job start the next day)
    end: str = ""         # "YYYY-MM-DD": last day it runs (lets a job hand over to its replacement)
    big: bool = False     # a big moment: allowed past MAX_POSTS_PER_DAY, up to BIG_DAY_MAX


JOBS = [
    # ---- Oct 31: SharpCharts is a STATS page now (owner: "just raw data... like a stat page"). No betting framing,
    # fewer but better Reels. Every Reel opens on a bold claim (the #1 number), then counts down to who it is.
    # NFL: fantasy + usage (our best performers) and team scoring; NBA: nightly top scorers + weekly team stats.
    # Jarvis Nov 2: Tuesday, not Monday. On Mondays the week isn't over (MNF), so the Reel showed the week before.
    # Nov 14 (owner + Claude, 28 days: 78 posts, ~110-140 reach each, 10 followers): "sports debates, settled with data".
    # Half the volume. Kept only what sparked reactions: NBA big-scorer nights (up to 949 reach), the logo scatters
    # (10.8 s watch, 6 comments), CFP rankings (440 avg + comments), Champions League giants (1,076). Everything else
    # (fantasy usage, margins, offense bars, Find Your Team boards: ~60-140 reach, no shares) retired.
    # Dec 7 (Jarvis weekly review): trimmed from daily to Mon/Sat/Sun. 25 posts in 30 days averaged 428 reach, 4.4 s
    # watch, ~0 shares, vs 1.5K-18.6K reach for the every-team charts; it was filling the 3-a-day cap on Tue/Wed/Thu.
    # It stays on the days nothing else regularly posts so the page still shows up every day.
    # Job("nba_scorers", "nba_scorers", (MON, SAT, SUN), "09:30", live=True, start="2026-11-01", note="Reel: last night's top NBA scorers"),
    # RETIRED Dec 14 (Jarvis weekly review): nba_scorers is the page's weakest format by 2-3x for 6 weeks (avg ~280-430
    # reach, 4.4 s watch, ~0 shares; this week 263 and 295 views vs 577-1,067 for every chart). Builder kept in stats.py.
    # Dec 29 (owner: "still struggling to convert views"; "Yes, build both"): the five charts commented out below ran every
    # week and faded (NBA home/road: 15.8K, 31K, then about 1,100, 700, 700). They now share four rotating slots with four new
    # questions (sharpcharts/weekly.py): never-run first, then longest ago, no repeat within 13 days.
    # Dec 29 (owner: "a lot of chatter about penalties... everyone thinks the chiefs have the refs on their side, maybe we can make a
    # post today"): one-off this morning, noon ET, clear of cfp_byes (12:00) and nba_question (15:00). Then it joins the rotation.
    # RETIRED Dec 31 (Jarvis check-in): posted Dec 29, and it's in the NFL rotation now; the one-off only woke up to skip.
    # Job("nfl_penalties", "nfl_penalties", (TUE,), "09:00", live=True, start="2026-12-29", note="Reel: do the refs help the Chiefs? All 32 teams by penalty yard gap"),
    # RETIRED Jan 1 (radar): posted Dec 31, one day only.
    # Job("pro_bowl", "pro_bowl", (THU,), "09:00", live=True, start="2026-12-31", note="Reel: Pro Bowl picks per team, winning teams with none"),
    # Jan 1 (radar): one-off, the morning after the last bowl before the semifinals. Waits until every bowl is final; Monday is the
    # backup. Refuses after Jan 4: delete the job then.
    Job("bowl_conf", "bowl_conf", (SUN, MON), "09:00", live=True, start="2027-01-03", note="Reel: every conference's bowl record, playoff games included"),
    # Jan 1, 2027 (owner: "Does it need to be more niche... have more of a theme?"; "Yes, build it"): the page's weekly series, "Is your team for
    # real?" (sharpcharts/forreal.py): every team by how many of five simple tests it passes. NFL Tuesdays (power-rankings day, MNF is final),
    # NBA Fridays. It takes two of the four rotation slots, so the page posts as often as before: a clearer theme, not more posts.
    # KEEP WEEKLY through Jan 22, then judge by followers per 10,000 reached (baseline 2-3) as well as reach: our repeats have faded before.
    Job("nfl_real",     "nfl_real",     (TUE,), "12:00", live=True, start="2027-01-05", note="Reel: Is Your NFL Team For Real? 32 teams, five tests"),
    Job("nba_real",     "nba_real",     (FRI,), "15:00", live=True, start="2027-01-08", note="Reel: Is Your NBA Team For Real? 30 teams, five tests"),
    Job("nba_question", "nba_question", (FRI,), "15:00", live=True, end="2027-01-01", note="Reel: this week's NBA question, every team as a logo"),
    Job("nba_wed",      "nba_question", (WED,), "12:00", live=True, start="2027-01-06", note="Reel: this week's NBA question, every team as a logo"),
    Job("nfl_sat",      "nfl_question", (SAT,), "10:00", live=True, start="2026-12-30", note="Reel: this week's NFL question, every team as a logo"),
    # Job("st_scatter",  "st_scatter",  (WED,), "12:00", live=True, note="Reel: NFL offense vs defense, every team as a logo"),
    # Nov 29 roundtable: NFL home vs road margin chart, Saturdays (the NBA version got 15.8K views on Nov 24).
    # Job("st_homeroad", "st_homeroad", (SAT,), "10:00", live=True, start="2026-12-05",
    #     note="Reel: NFL home vs road point margin, every team as a logo"),
    # Job("nba_scatter", "nba_scatter", (FRI,), "15:00", live=True, start="2026-11-07", note="Reel: NBA offense vs defense, every team as a logo"),
    # Jarvis Nov 24 (roundtable, owner: "Apply all"): the NBA scatter broke out (4,741 views, 16 shares, Nov 20), so a
    # second everyone-on-one-chart NBA Reel on Tuesdays: home vs road point margin ("who's only good at home?").
    # Dec 21 (Jarvis): Christmas morning (7am PT / 10am ET, two hours before the first tip), only the 10 teams playing. Same
    # key as nba_scatter, so that afternoon's regular one skips. One-off: delete after Dec 25.
    # RETIRED Dec 29 (Jarvis): posted Dec 25.
    # Job("nba_xmas",    "nba_xmas",    (FRI,), "07:00", live=True, start="2026-12-25", note="Reel: NBA Christmas teams, offense vs defense"),
    # Job("nba_homeroad", "nba_homeroad", (TUE,), "15:00", live=True, start="2026-11-24",
    #     note="Reel: NBA home vs road point margin, every team as a logo"),
    # CFP committee ranking (Tuesdays, final one a Sunday): checks every morning, posts once per new ranking.
    # Nov 20 (owner): the Top 10 ladder is retired (234 views on Nov 18; ESPN already shows everyone the Top 10). The
    # scatter is our take nobody else has, so it gets the slot.
    # ---- Nov 20, the playoff calendar (owner: "Selection Sunday, huge. We need multiple posts"; "each playoff game day,
    # a head-to-head card"). Each job waits until its data exists (bracket announced, game on today) and posts once.
    # RETIRED Dec 14 (Jarvis): the Selection Sunday, strength-of-schedule, CFP résumé and CFP scatter jobs (commented
    # out here and below) have all posted for this season, and the season's last ranking is out, so they only woke up
    # to skip. Builders kept; turn them back on next season.
    # Job("sel_field",   "sel_field",   (SUN, MON), "09:30", live=True, start="2026-12-06", big=True,
    # note="Reel: Selection Sunday, the 12-team field on the total offense vs defense scatter"),
    # Job("sel_snub",    "sel_snub",    (SUN, MON), "11:30", live=True, start="2026-12-06", big=True,
    # note="Reel: Selection Sunday, first team OUT vs last team IN, head to head"),
    # Dec 5 (owner: "be creative... what can we throw out there that's new that would garner some attention tomorrow
    # during the playoff bracket release?"): every game of all 12 playoff teams' seasons as squares, margin in each,
    # one-score games in gold, record in close games on the right. Sunday's 5th post (the big-day max).
    # Job("sel_grid",    "sel_grid",    (SUN, MON), "13:00", live=True, start="2026-12-06", big=True,
    # note="Reel: Dominant or Lucky? Every game of all 12 playoff teams' seasons, close games in gold"),
    # Dec 5 (owner: "focus on strength of schedule... more fair... a combination of those... algorithms"; "both";
    # "spread them out... Monday, Tuesday"; "throw one story on there or two"). Schedule = ESPN FPI, TeamRankings and
    # SRS schedule ranks averaged. Each Story waits for its post, then shows its chart with a "NEW on our page" pill.
    # A day of slack each (MON, TUE / TUE, WED): every job posts once, then stops at already_posted.
    # Job("sos_scatter", "sos_scatter", (MON, TUE), "10:00", live=True, start="2026-12-07", big=True,
    # note="Reel: Who's played anybody? Playoff field, schedule rank (3 computer ratings) vs margin"),
    # Job("sos_scatter_story", "sos_scatter_story", (MON, TUE), "10:20", live=True, start="2026-12-07",
    # note="Story: the schedule scatter, after it posts"),
    # Job("sos_conf",    "sos_conf",    (TUE, WED), "10:00", live=True, start="2026-12-08", big=True,
    # note="Reel: Which conference is actually weak? Non-conference record vs Power 4 teams"),
    # Job("sos_conf_story", "sos_conf_story", (TUE, WED), "10:20", live=True, start="2026-12-08",
    # note="Story: the conference card, after it posts"),
    # Job("sel_bracket", "sel_bracket", (SUN, MON), "15:00", live=True, start="2026-12-06", big=True,
    # note="Reel: Selection Sunday, all four first-round games on paper + upset alerts + byes"),
    # Nov 29 roundtable (owner: "Apply all"): one chart per playoff game day instead of a card per game (single-game
    # cards: 240-740 views; everyone-on-one-chart scatters: 8-32K). Title game day: no post (Dec 7, owner dropped the head-to-head card).
    # Dec 7 (owner: "a historical trend analysis of what seeds win what games"; "Build both"): every game of every
    # completed 12-team playoff, seeds and scores checked ESPN vs Wikipedia. Each refuses once its round has started.
    # RETIRED Dec 31 (Jarvis check-in): posted Dec 17, once a season; it only woke up to skip.
    # Job("cfp_upsets",  "cfp_upsets",  (THU, FRI), "12:00", live=True, start="2026-12-17", big=True,
    #     note="Reel: Favorites win round one, then it's chaos: how often the higher-numbered seed wins, by round"),
    # RETIRED Dec 31 (Jarvis check-in): posted Dec 29, once a season; it only woke up to skip.
    # Job("cfp_byes",    "cfp_byes",    (TUE, WED), "12:00", live=True, start="2026-12-29", big=True,
    #     note="Reel: Teams with a bye are 1-7 in their first playoff game, plus this year's byes"),
    Job("cfp_day",     "cfp_day",     EVERY_DAY, "08:00", live=True, start="2026-12-18", big=True,
        note="Reel: playoff game day, every team still alive on the offense vs defense scatter + today's games"),
    # Nov 25 (owner: "a post about USC versus UCLA and show the odds... with and without Ty Dieffenbach"; "post it at
    # 9am PST thanksgiving day"). One-off, owner approved the preview. The builder refuses within 2 hours of kickoff.
    # Nov 25 (owner: "post about this wednesday night game (rams vs packers)... a post out tmrw morning about the
    # thanksgiving games... take advantage of these holiday games"). Stats only; each refuses after kickoff.
    # RETIRED Dec 3 (Jarvis check-in): the Nov 25-27 one-offs below had no end date, so they kept waking up every week;
    # usc_ucla errored on Dec 3 (ESPN drops its matchup predictor after the game). Their games are over and every one
    # has posted or skipped. Builders kept in sharpcharts/ (rivalry.py etc.).
    # Job("rams_packers", "rams_packers", (WED,), "16:15", live=True, start="2026-11-25", big=True,
    #     note="Reel: Packers at Rams tale of the tape (Wed night, Netflix)"),
    # Nov 25 breaking news (owner: "potential suitors for aaron rodgers now that he just got cut... major hot topic";
    # "a funny one about mike mccarthy... over or under 5 meetings"). One-offs; Wednesday tops out at the 5-post max.
    # Job("rodgers_waivers", "rodgers_waivers", (WED,), "16:45", live=True, start="2026-11-25", big=True,
    #     note="Reel: Rodgers on waivers, who claims him? (his 2026, teams that need a QB)"),
    # Job("mccarthy_ou", "mccarthy_ou", (WED,), "19:00", live=True, start="2026-11-25", big=True,
    #     note="Reel: over/under 5.5 meetings McCarthy slept through (joke poll, all claims attributed)"),
    # Job("thanksgiving", "thanksgiving", (THU,), "07:00", live=True, start="2026-11-26", big=True,
    #     note="Reel: all three Thanksgiving games on one board"),
    # Job("usc_ucla",    "usc_ucla",    (THU,), "09:00", live=True, start="2026-11-26", big=True,
    #     note="Reel: USC at UCLA, 'UCLA's QB is hurt. Vegas noticed.' (line vs injury news, model vs market, with/without Ty)"),
    # Owner: "Maybe another on friday night." Season side by side vs the line; refuses within 2 hours of kickoff.
    # Job("usc_ucla_fri", "usc_ucla_tape", (FRI,), "18:00", live=True, start="2026-11-27", big=True,
    #     note="Reel: USC vs UCLA tale of the tape vs the latest line, split-color card"),
    # Jarvis Nov 16: the CFP Top 25 as an offense-vs-defense logo scatter, Thursdays after each new ranking (the CFP
    # Reel and the NFL scatter are this page's best formats). Every team's points match ESPN vs NCAA.com or it blocks.
    # big=True (Nov 25): Thanksgiving has 4 posts; the page's best format must never be the one the daily cap drops.
    # Dec 1 (owner: "something similar but for college football", after an NFL "record vs winning teams" chart did 8.3K
    # likes): every CFP Top 25 team's record vs the rest of the Top 25. Wed after Tuesday's ranking; Mon after the final
    # (Selection Sunday) ranking. One post per ranking; idles after the season's last ranking.
    # Job("cfp_resume",  "cfp_resume",  (WED, MON), "15:00", live=True, start="2026-12-02", big=True,
    # note="Reel: who's beaten anybody good? CFP Top 25 record vs the rest of the Top 25"),
    # Dec 7 (Jarvis weekly review): the NFL version of "who's beaten anybody good?" (college: 43K views, 33 comments;
    # the owner's inspiration was an NFL chart with 8.3K likes). Contenders (.500+) by record vs teams with a winning
    # record now. Thursday afternoon, before Thursday Night Football, once the week is complete through Monday night.
    # Job("st_resume",   "st_resume",   (THU,), "15:00", live=True, start="2026-12-10",
    #     note="Reel: NFL who's beaten anybody good? Contenders' record vs teams with a winning record"),
    # Job("cfp_scatter", "cfp_scatter", (THU,), "12:00", live=True, start="2026-11-19", big=True,
    # note="Reel: CFP Top 25 national rank in total offense vs total defense, logo scatter (NCAA.com, checked vs "
    # "ESPN box scores; falls back to points per game if the yards sources disagree)"),
    # Nov 6 (owner: "throw in some soccer... Champions League... the big names only"): the giants' table the morning
    # after each matchday finishes, the superstar scorers race the following Monday. Both idle between matchdays.
    # RETIRED Nov 29 (roundtable, owner: "Apply all"): the Matchday 5 table got 41 views. Builder kept in ucl.py.
    # Job("ucl_giants",  "ucl_giants",  EVERY_DAY, "07:00", live=True, start="2026-11-08",
    # note="Reel: Champions League table, biggest clubs only (ESPN, checked vs UEFA)"),
    # RETIRED Dec 1 (owner: "apply both"): Matchday 5 scorers got 152 views, 2.5 s watch. Builder kept in ucl.py.
    # Job("ucl_scorers", "ucl_scorers", (MON,), "12:00", live=True, start="2026-11-09",
    # note="Reel: Champions League goals, stars at the biggest clubs (UEFA, checked vs ESPN)"),
    # ---- Background: multi-sport line archive (never posts)
    Job("archive_am",   "archive",  EVERY_DAY, "06:00", live=True, note="Save lines + results"),
    Job("archive_pm",   "archive",  EVERY_DAY, "14:00", live=True, note="Save lines closer to game time"),
]
# Retired Nov 14 (the debates reset): st_fantasy, v2_waiver, v2_rb, v2_wr, st_margin, st_board, nba_board, nba_offense.
# Builders still exist. Judge the reset on Dec 5: if reach and followers are still flat, pause the page.
# Retired Oct 31 (stats page, no betting framing): v2_angles/best/worst/overs/upsets/all32/sunday, the Sunday
# game-day Story (betting lines), nba_night/best/worst/all30. Their builders still exist.
# Retired Oct 24 (reached ~5 people each or replaced by v2): NFL slate/recap/MNF images, primetime Stories,
# college football board, MLB Stories, old dark Reels. Their builders still exist if we want them back.
