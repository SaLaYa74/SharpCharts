# SharpCharts tuning log

Plain-English record of what Jarvis (the weekly review) changed, why, and what to watch.

## 2026-11-02 (Mon, full review)

**Numbers (last 7 days):** 8 followers. 17 Reels, almost all reaching 85-150 people (the old betting-style
formats, retired Oct 31). The first new-style stats Reel, "last night's top NBA scorers" (Sun 11/01), reached
**318** with 428 views, about 2.5x the usual. Today's is too new to judge. Saves, shares and follows: still 0.
Average watch 2-5 s. Midday (123 avg reach) vs. evening (103): no real difference.

**Changed:**
1. **Weekly fantasy top-scorers Reel moves from Monday noon to Tuesday 8am.** On Monday the NFL week isn't over
   (Monday Night Football), so the Reel would have shown the week before: today's test build was Week 7, already
   8 days old. Tuesday morning it shows the week that just ended. If the nflverse stats aren't updated yet, the
   "250+ player rows" check blocks it and it retries later that day. Test build passed every check; hand-checked
   Burrow 28.9 (292 pass yds, 4 TD, 12 rush yds) and Smith-Njigba 31.3 (9 catches, 150 yds, 1 TD, 13 rush yds).
   Tuesday now has 3 Reels (fantasy, NBA scorers, waiver risers), the daily max.

**Not changed:** the new stats calendar has posted 3 Reels so far, not enough to judge any format.
The NBA "Find Your Team" board (today 3pm) test-built clean; one render timed out on the first try and finished
in 18 s on the retry, so it looks like a one-off.

**Watch next time:** do the NBA scorers Reels keep beating ~120 reach? If 3+ do, give NBA more slots.
First runs of the NFL/NBA team boards, offense and margin Reels. Any shares or saves at all.

## 2026-11-05 (Thu, check-in)

**Numbers (last 4 days):** 8 followers (no change). 8 Reels, no errors or blocked posts in the run log. NBA top-scorers
Reels: 333, 150, 135 reach (avg 206). NBA offense 162, NBA board 114. NFL/fantasy Reels: fantasy top scorers 124,
NFL offense 115, waiver risers 107. Average watch 2.3-5.1 s on ~7.6 s Reels (waiver risers lowest at 2.3 s).
Midday 161 avg reach vs evening 138: no real difference. Saves, shares, follows: still 0.
Wed's NBA scorers skipped because there were no NBA games on Election Day (Tue 11/3): correct, not a bug.

**Changed:** nothing. NBA looks a bit stronger than NFL (~140 vs ~115 if the 333 outlier is left out, ~1.2x), short of
the 1.5x bar, and each format has only 1-3 posts.

**Watch Monday Nov 9:** if NBA keeps beating NFL by 1.5x+ over 7 days, move an NFL slot to NBA. Waiver risers
(2.3 s watch) is the weakest hook so far: check its 2nd post on Tue 11/10. First runs of v2_rb (Thu), the margin Reels (Fri)
and the NFL Find Your Team board (Sat).

## 2026-11-06 (Claude, with the owner): more variety + College Football Playoff

**Owner:** "the posts all look exactly the same", likes the bar charts, wants horizontal bars, a scatter plot with team
logos (offense vs defense), and to jump on trending topics: the first College Football Playoff rankings just came out.

**Changed:**
1. **CFP rankings Reel** (sharpcharts/cfp.py, new "ladder" look): counts down the committee's Top 10, #10 → #1, with
   logos and an UNBEATEN tag; the caption lists all 25. ESPN's rankings feed must match collegefootballplayoff.com on
   every rank, school, record and the release date, or nothing posts (Nov 3 ranking: 68 checks passed). Job runs daily
   at 8am and posts once per new ranking; first one Sat Nov 7 (Miami #1 at 8-0; Utah and UCLA also unbeaten).
2. **Offense vs defense scatter** (new look): every team as a logo, points scored per game (x) vs allowed (y, flipped so
   better defense is higher), green "good at both" corner, red "struggling" corner. NFL replaces the NFL offense bars on
   Wednesday; NBA replaces the NBA margin bars on Friday (from Nov 13). New check: league-wide points scored must equal
   points allowed. Hand-checked from raw nflverse scores: Bills 33.3 scored/game, Vikings 13.3 allowed/game.
3. **Horizontal bars** for the NFL margin Reel (Fri) and NBA offense Reel (moved Wed → Thu so Wednesday stays at 3 posts).

**Watch:** does the CFP Reel beat the ~120-200 reach of the NBA scorers Reels? Do the scatter plots get shares
(they're built for "find your team")? Saturday is now CFP + NFL board + NBA scorers (3, the max).

## 2026-11-06 (later, Claude with the owner): Champions League + a daily cap

**Owner:** keep the big hooks and tags ("big gold UNBEATEN"), the first 2 seconds are everything; add some Champions
League posts about the big clubs only (Real Madrid, Man City, Barcelona, Bayern, Chelsea, PSG...).

**Changed:**
1. **Giants table** (sharpcharts/ucl.py, ladder look): the 10 most famous clubs in this season's Champions League, in
   table order, with PERFECT / TOP 8 / PLAYOFFS / DANGER tags. Hook picks itself from the data: a giant in the bottom 12
   ("___ Would Be Out Today"), else "Only N Giants Are Still Perfect" (now: PSG and Real Madrid). Posts the morning after
   each matchday finishes (first: Sun Nov 8, Matchday 4). 66 checks: every giant's position, points and W-D-L match
   UEFA's own table, points add up (3 per win, 1 per draw), and ESPN's zone notes match the top 8 / 9-24 / 25-36 rules.
2. **Superstar scorers** (hbars): goals by players at those clubs, ties for the last spot included (so Kane makes it).
   "5 Goals in 3 Games. Who?" → Haaland. Goals and games match between UEFA's player stats and ESPN for every player;
   the caption also names the overall leader if he isn't at a giant (Como's Douvikas, 6). Mondays after a matchday
   (first: Mon Nov 9).
3. **3 posts a day, enforced** in autopost.py (MAX_POSTS_PER_DAY). Earliest jobs win; later ones wait and then skip.
   Next squeeze: Thanksgiving Thu Nov 26 (Matchday 5 table at 7am) will push out the 3pm NBA offense Reel.
4. Daily once-per-event jobs (CFP, Champions League) now stop before rendering when that event already posted.

**Watch:** do soccer Reels reach a different audience (non-follower reach, shares) than NFL/NBA? If the giants table
beats ~150 reach, add a "giant vs giant" matchday preview next.

## 2026-11-08 (Sun, Claude): fix for failing runs

**What happened:** the Champions League jobs added Nov 6 were scheduled but never wired into autopost.py's builder
dispatch. From 7am PT today the ucl_giants job crashed (KeyError) on every 15-minute run, so each run failed and GitHub
emailed the owner. Nothing else was affected: the CFP Reel (Sat), NFL board, NBA scorers and today's WR Reel all posted.

**Fixed:** ucl builders wired in; both build cleanly through the runner (66 and 86 checks, 0 blocking). New guard:
`python3 autopost.py --list` now exits with an error if any scheduled job has no builder (Jarvis already runs it after
every calendar change). The Matchday 4 giants table posts on the next run today instead of 7am.

## 2026-11-09 (Mon, Jarvis full review)

**Numbers (7 days, 17 Reels):** 8 followers. **Champions League giants table: 1,070 reach / 1,404 views** (Sun 11/8),
the page's best ever, ~9x the usual. CFP Top 10: 295. NBA top scorers: 226 avg over 7 posts (607 best). Every NFL
format: 107-125 (offense, margin, board, RB/WR share, waiver). Watch time 3.4-7.2 s; the boards hold best (7.2 s NFL).
Saves, shares, comments: still 0 on all 62 posts. Midday 234 avg reach vs evening 130, but that gap is the formats
(the winners all post midday), not the clock. No errors in the run log. Today's 8am CFP skip is expected: ESPN's feed
shows the CFP poll only after the committee releases it (Tue Nov 10).

**Changed:**
1. **"Comment your team" on both Find Your Team boards** (NFL Sat, NBA Mon), plus a follow reason ("New NFL board every
   Saturday. Follow to track your team all season."). Same conversion test as Paycheck Math. 0 comments in 62 posts
   so far. Test builds: NBA 771 checks, NFL 474, 0 blocking; hand-checked Wolves +122 (1,299-1,177, 8-3) and
   Bulls -150 (1,014-1,164, 1-8) against ESPN standings.

**Not changed:** NBA vs NFL. NBA scorers is the only NBA format beating NFL. Other NBA formats sit at 109-167, so
"more NBA" isn't the answer. Event-driven formats (Champions League, CFP, last night's scorers) are what break out.
Soccer gets one post so far (n=1). Waiting for today's first Champions League scorers Reel before building a spin-off.

**Watch Thu Nov 12:** Champions League scorers (Mon noon) reach. If it also tops ~500, build a "giant vs giant" or
Mbappé-vs-Haaland Reel at the Nov 16 review, ahead of Matchday 5 (Nov 24-25). Comments on the NBA board (today 3pm).
Waiver risers' 3rd post (Tue): retire it if it stays under ~3 s watch (now 2.3 and 2.7 s). First CFP ranking
week 2 (Tue).

## 2026-11-11 (Wed, Claude): CFP Reel held back by a date-check bug; new "fallen #1" hook

**What happened:** the Nov 10 CFP rankings matched rank-for-rank and record-for-record between ESPN and
collegefootballplayoff.com, but the post kept waiting: the date check read the official site's week menu
("Nov. 10 Nov. 3", newest first) from the wrong end and compared ESPN's Nov 10 with "Nov. 3". By tonight that would have
become a failed run (and a failure email). Fixed: compare with the newest week in the menu (68 checks pass).
**Hook:** when last week's #1 has fallen, the Reel leads with it: "Last Week's #1 Is Now #7" (Miami, #1 → #7). ESPN's
previous-rank field must agree with the #1 in our own posted Reel from last week, or the hook isn't used.
Today's 6 "startup failure" emails (12:30 and 12:45 PT) were a GitHub outage, not this.

## 2026-11-14 (Sat, Claude with the owner): the "debates" reset

**Numbers (28 days):** 78 posts, most at ~110-140 reach, 10 followers, ~0 shares/saves. What broke out: Champions League
giants table 1,076 reach; CFP rankings 440 avg + comments; NFL scatter 10.8 s watch + 6 comments; NBA scorers 306 avg
(best 949).

**Changed:** half the volume, only formats that sparked reactions: nba_scorers (daily), st_scatter (Wed), nba_scatter
(Fri), cfp_rankings (weekly), Champions League giants + scorers (after matchdays). Retired: fantasy top scorers, waiver,
RB/WR usage, NFL/NBA margin, NBA offense bars, NFL/NBA Find Your Team boards. Owner asked about switching to general
data trends; decided against it (it would compete with Paycheck Math and Liftoff Daily).

**Checkpoint Fri Dec 5:** if reach and followers are still flat vs this baseline, recommend pausing the page.

## 2026-11-16 (Mon, Jarvis full review)

**Numbers (7 days, 18 Reels):** 10 followers (flat). NBA scorers: 440 avg (Sat 1,027, Mon 949, Tue 547; others ~115-210).
CFP Top 10: 583 reach, 5 comments. NFL scatter 123 reach but **10.8 s watch, 6 comments**. NBA scatter 116, 6.8 s.
Retired formats 6-119. No errors in the run log. Today's 8am CFP skip is expected (ESPN drops the poll on Mondays).

**New format: CFP Top 25 offense vs defense (cfp_scatter, Thu 12:00 PT, from Nov 19).** Combines the two formats that
spark reactions (CFP + logo scatter). The ranking is the same two-source check as cfp_rankings; every team's games,
points scored and points allowed must match exactly between ESPN's game-by-game schedule and NCAA.com's official FBS
scoring tables, or it blocks. Quadrants are vs the Top 25 average ("ELITE AT BOTH" ... "BELOW AVG"), said in the
title and caption. Key starts "cfp-". Test build on this week's Coaches Poll (CFP feed is empty on Mondays): 92
checks, 0 blocking, all 25 matched. Hand-checked: Miami 441 pts / 10 g = 44.1; Iowa 117 allowed / 10 g = 11.7.
**Runner fix (autopost.py):** overlapping-run duplicate guard (see LiftoffDaily log, Nov 16).

**Watch Thu Nov 19:** first CFP scatter (reach, comments vs CFP 583 / NFL scatter 10.8 s). Tue CFP ranking posts.
Champions League Matchday 5 (Nov 24-26). Checkpoint Fri Dec 5.

## 2026-11-19 (Thu, Jarvis check-in)

**Numbers (4 days, 6 Reels):** 10 followers (flat). NBA scorers 425 avg reach (Mon **900**, Tue 564; Sun/Wed ~115-120),
4.9 s watch. CFP Top 10 (Wed) 182 reach. NFL scatter 125 reach but **13.5 s watch, 2 comments**: still the best at
holding people. No errors or blocks in the run log.

**Pre-flight of today's first CFP scatter (noon)** found three things, all fixed before it posts:
1. **Bug (sharpcharts/data.py):** a cut-off download from collegefootballplayoff.com ("IncompleteRead") was not retried,
   so one network blip could kill a post. It now retries like any other network error. No check touched.
2. **Accuracy (cfp.py):** Miami allowed 19.80 a game vs a 19.81 Top 25 average, so the caption would have read
   "average 19.8 allowed" and still listed Miami as better. "Elite at both" is now judged at the one decimal we print;
   a tie isn't elite. Headline went 7 → 6.
3. **Layout (light.py scatter, all scatter Reels):** Iowa's logo covered "DEFENSE FIRST" and Boise State covered
   "ALL OFFENSE". The plot now keeps a 100 px strip clear at top and bottom.
Test build: 145 checks, 0 blocking (1 warning: 13 hashtags). Hand-checked from ESPN: Wake Forest 439 pts / 10 g = 43.9
scored, 150 / 10 = 15.0 allowed; Iowa 117 / 10 = 11.7 allowed. All 25 teams matched NCAA.com.

**Watch Mon Nov 23:** CFP scatter reach/comments vs NFL scatter; Champions League Matchday 5 (Nov 24-26); trim CFP
hashtags to 5 if the scatter does well. Checkpoint Fri Dec 5.

## 2026-11-20 — CFP scatter breaks out; yards-rank version next
- Nov 19 CFP Top 25 points scatter: 30,550 views, 12,456 reach, 19 shares, 12.5s avg watch. Page's best ever (old best 1.4k). Followers 10 → 15.
- Owner: make the next one national rank in total offense vs total defense. Built; Thursday job uses it from Nov 26 with points as the fallback.

## 2026-11-23 (Mon, Jarvis full review)

**Numbers (7 days, 11 Reels):** followers 15 → **18** (10 on Nov 14). Account reach 31.5K in 28 days. CFP Top 25 scatter
(Nov 19): **45,675 views, 17,622 reach, 26 shares, 10 comments, 12.7 s watch**. NBA scatter (Fri) **2,254 reach, 16
shares, 11.4 s** (last one: 116). NBA scorers 489 avg reach, 4.5 s, ~0 shares. NFL scatter 140 reach but 13 s watch.
No errors or blocks in the run log.
**Read:** the logo scatter is the format that travels when the topic is hot (CFP, then NBA the next day). Dec 5
checkpoint is no longer "flat": reach is ~10x the Nov 14 baseline and followers almost doubled.

**Fixed (insights.py, all three pages):** the 30-day report died on a Graph API read timeout. Network blips are now
retried 3 times. No posting code touched.

**Pre-flight of Thursday's CFP scatter (Thanksgiving):** tested on this week's Coaches Poll (the committee feed is
empty on Mondays). The yards version blocks on **Ole Miss** (ESPN box scores 4,864 gained / 4,096 allowed vs NCAA.com
4,852 / 4,058), and the points fallback blocks on **Missouri** (243 allowed on ESPN vs 237 on NCAA.com). Both are
real disagreements between the sources, so the checks stay as they are. Both teams are ranked (Coaches #19 / #23).
If NCAA.com hasn't fixed its tables by Thursday, the Reel won't post that week. Nothing else to change: no
unverified numbers go out.

**Not changed:** calendar. nba_scorers stays as the daily volume; the scatters are the reach drivers.

**Watch Thu Nov 26:** did the CFP scatter post (or block)? Champions League Matchday 5 giants table (Nov 26-27 mornings).
Dec 5 checkpoint: recommend keeping the page (scatter-led), not pausing it.

## 2026-11-24: roundtable (owner: "Apply all")

**Numbers (28 days):** 32,063 reach, 18 followers (15 a week ago). CFP scatter (Nov 19) 46.5K views, 26 shares. NBA
scatter (Fri Nov 20) 4,741 views, 16 shares (previous ~231).

**Added (3e2e29d):** `nba_homeroad`, Tuesdays 3pm PT: every team's average point margin at home vs on the road
("7 Teams Are Only Good at Home" on its first build). Same verified finals as the scatter, plus: league-wide home
margins must cancel road margins exactly; neutral-site games count for records only. `light.scatter` gained `flip_y`.

**Watch:** two runs (Nov 24, Dec 1). Both under ~500 views → retire it. Beats the Friday scatter → keep both.

## 2026-11-29: weekly review (owner: "Apply all")

**Numbers (7 days):** followers 18 → 28. Scatters carried the week: CFP yards 32.3K, NBA home/road 15.8K (new),
NFL scatter 8.6K (381 the week before), NBA scatter 7.4K with 66 shares. Single-game cards flopped over the holiday:
Thanksgiving board 1,466, USC-UCLA 737 / 247, Packers-Rams 242, McCarthy joke 151 (2.4 s watch). Rodgers waivers 4,770.

**Changed (1837c52):** `st_homeroad` (NFL home vs road, Saturdays 10:00 from Dec 5); `cfp_day` replaces cfp_game1-4
(one scatter of every team still alive per playoff game day, title game falls back to the head-to-head card; tested
by replaying the 2025 first round); `ucl_giants` retired (41 views). Owner style rule: less text on cards.

**Watch:** st_homeroad vs st_scatter; Selection Sunday Dec 6 (sel_field is the anchor).

## 2026-12-01: two quick fixes (owner: "apply both")
- Follow prompt on every card (yellow pill under the chart): ~100K views/week but followers flat at 28. Measure
  followers per 1K reach before vs after (first card with it: nba_homeroad, Dec 1).
- ucl_scorers retired (152 views, 2.5 s watch), like the UCL table before it.

## 2026-12-03: Thursday check-in (Jarvis)

**Numbers (4 days):** followers 33 (28 on Nov 29, 10 at the Nov 14 reset). NBA home/road (Tue) 31.0K views / 14.3K reach /
116 shares; cfp_resume, the first "who's beaten anybody good?" (Wed) 26.5K views / 11.8K reach / 21 comments / 15.7 s watch;
NFL scatter 5.4K; nba_scorers avg 532 views, 4.3 s watch; last UCL scorers 165.

**Fixed:** the Nov 25-27 one-offs (rams_packers, rodgers_waivers, mccarthy_ou, thanksgiving, usc_ucla, usc_ucla_fri) had
no end date and kept waking up every week. usc_ucla errored today (`KeyError: 'predictor'`: ESPN drops its matchup
predictor once the game is over). All six are commented out in schedule.py with a dated note; builders kept.
`autopost.py --list` shows only the live formats.

**Not changed:** formats. Wed and Thu are already at their 3-post max, and the Dec 5 checkpoint is Friday.

**Watch:** today's cfp_scatter (Dec 3) vs Nov 19's 30.5K; Dec 5 checkpoint (followers 10 → 33 so far, recommend keeping
the page); first st_homeroad Sat Dec 5; Selection Sunday Dec 6. nba_scorers is now the page's weakest daily slot
(~400 reach): candidate for trimming at the Monday review if the scatters keep carrying the page.

## 2026-12-07 (Mon, Jarvis full review) + Dec 5 checkpoint

**Numbers:** followers **41** (10 at the Nov 14 reset, 28 on Nov 29). Account reach 103K in 28 days (56.8K in the last 7).
Last 7 days: cfp_resume 43.1K views / 18.6K reach / 33 comments / 16.8 s watch (page best); st_homeroad (first run, Sat)
31.8K / 13.8K / 33 shares; nba_homeroad 31.1K / 14.3K / 116 shares; cfp_scatter 17.9K; sel_field 12.3K / 17 shares;
st_scatter 5.6K; sel_snub 2.6K; sel_grid 775; sel_bracket 630; nba_scatter 315 (4-week avg 3.2K); nba_scorers avg 524
views, 5 s watch, 0 shares. Followers per 1K reach this week: ~0.23 (13 new on 56.8K).
**Dec 5 checkpoint verdict:** not flat. Reach per post is ~10-100x the Nov 14 baseline (110-140) and followers went
10 → 41. Recommendation: keep the page, scatter/"every team on one chart" led. No pause.
**Health:** no errors or blocks since the Dec 3 usc_ucla fix. sel_grid retried 4 times on Sunday (media re-committed
13:00-14:00) and posted once at 14:03; no duplicate on Instagram.

**Changed:**
1. New `st_resume` (Thu 3pm PT from Dec 10): NFL "Who's Beaten Anybody Good?" Every team at .500 or better by its
   record vs teams with a winning record now (the college version is the page's best post; the owner's Dec 1
   inspiration was an NFL chart like this). Bars = win % vs winning teams, green winning / blue even / red losing; the
   left column is each team's overall record. Checks: nflverse finals verified vs ESPN; each team's split adds up to its
   record; league-wide wins over winning teams = losses by winning teams (and the reverse). Test build (thru Week 12):
   687 checks, 0 blocking. Hand-checked 49ers 5-0 (beat LAR, DEN, SEA twice, MIN; lost only at ATL, a losing team) and
   Broncos 5-3 (beat JAX, LAR, SEA, KC, CAR; lost to KC, SF, PIT). resume.chart gained kw / pct / rh options; the college
   chart's defaults are unchanged.
2. `nba_scorers` trimmed from daily to Mon/Sat/Sun: 25 posts in 30 days, 428 avg reach, 4.4 s watch, 0.2 shares vs
   1.5K-18.6K reach for every other live format. It was taking one of the 3 daily slots on Tue/Wed/Thu.

**Watch Thu Dec 10:** first st_resume vs the college résumé (43K) and st_homeroad (31.8K); last cfp_scatter on the final
ranking; sos_scatter (today) finishing inside its Actions run (took ~15 min locally); nba_scatter (Fri) after its 315.

## 2026-12-14 (Mon, Jarvis weekly review)

**Numbers:** followers **40** (41 a week ago). Reach fell off a cliff after Selection Sunday: every post since Dec 7 sits
at 130-510 reach (260-1,067 views), the same formats that did 10-30K the week before (nba_homeroad 31.1K -> 1,067;
st_homeroad 31.8K -> 738; cfp_resume 43.1K -> 843, though that one still drew 28 shares on 404 reach). Watch time
held at 8.4-10.8 s, so the posts aren't worse; Instagram stopped pushing them to non-followers. 30 days: cfp_scatter
33.3K avg, cfp_resume 22.1K, sel_field 18K, st_homeroad 16.3K, nba_homeroad 16K; nba_scorers avg ~280-430 reach.
The one pattern that changed: Dec 6 stacked 4 Reels in 2.5 hours (18K -> 3K -> 864 -> 665 views, each worse) and
Dec 7 three more. Not proof, but it's the only cause we control.
**Health:** no errors or blocks this week; skips are expected (NBA Cup week had 1-game nights; sel_* re-skipping).

**Changed (all in schedule.py, reversible):**
1. `nba_scorers` retired: weakest format by 2-3x for 6 weeks (this week 263 and 295 views vs 577-1,067 for charts).
2. Season-finished jobs commented out (sel_field/snub/grid/bracket, sos_scatter + story, sos_conf + story,
   cfp_resume, cfp_scatter): all posted or past the final ranking; they only woke up to skip. Builders kept.
3. Slower big days: BIG_DAY_MAX 5 -> 3 and MIN_GAP_MINUTES 40 -> 120, so no day can stack Reels on the same audience
   again. Nothing planned is dropped (cfp_upsets Thu Dec 17 + st_resume; cfp_day from Dec 18 is one a day).
`autopost.py --list` shows 7 posting jobs: Tue nba_homeroad, Wed st_scatter, Thu cfp_upsets + st_resume, Fri cfp_upsets
backup + nba_scatter, Sat st_homeroad, daily cfp_day from Dec 18, cfp_byes from Dec 29.

**Watch Thu Dec 17:** does reach recover with fewer, spaced posts? If the next 3 charts are still under ~1,000 views,
it's an account-level slump, not a format problem: tell the owner plainly. cfp_upsets (Thu) is the first CFP post since.

## 2026-12-21 (Mon, Jarvis weekly review)

**Numbers:** followers **41** (40 a week ago). Partial recovery from the Dec 7-14 slump: cfp_day (Fri, first playoff game day)
16.3K views / 7,051 reach, the Saturday one 2.5K, st_scatter 3.6K / 8 comments. The rest are still small: st_homeroad 752,
nba_homeroad 700, st_resume 376 (10 shares), cfp_upsets 319, nba_scatter 304 (three Fridays in a row near 300).
**Health:** no errors or blocks. cfp_byes test-built for Tue Dec 29: 118 checks, 0 blocking (byes are 1-7).
**Read:** fresh moments are what travel (playoff game day 16.3K vs the evergreen weekly charts at 300-750). Two game-day posts
is thin evidence, so no format was cut.

**Changed (1):** `nba_xmas`, one-off, Fri Dec 25 at 7am PT, two hours before the first tip: the weekly NBA scatter with only the
10 teams playing that day, plus the five games in the caption. It shares the weekly scatter's key, so the 3pm one skips.
ESPN's scoreboard must show exactly the five announced games or it blocks. Test build: 2,164 checks, 0 blocking.
Hand-checked with ESPN's standings: Celtics 104.5 allowed, Heat 118.5 scored.

**Watch:** nba_xmas vs the ~300-view Friday scatters. If a game-day version wins again, tie the weekly NBA charts to big slates.
nba_scatter is the retirement candidate if January's stay near 300. Delete the nba_xmas job after Dec 25.

## 2026-12-29 (Tue; Monday's Jarvis weekly review, run a day late)

**Numbers (7 days):** followers **44** (41 a week ago), account reach 9.3K, about 0.3 new followers per 1K reach. st_homeroad (Sat)
17.7K views / 7.9K reach / 10.6 s watch, after 759 the week before with the same format. Everything else is still small: nba_xmas
993, st_scatter 805, nba_homeroad 724 (2 shares), st_resume 672.
**Health:** no errors or blocks. The radar dry-built today's and tomorrow's posts and retired nba_xmas.
**nba_xmas:** 993 views vs 310 / 268 / 318 for the three Friday scatters before it. Second sign that game-day versions travel further.

**Fixed (light.py, used by every logo scatter):**
1. Logos nudged apart to avoid overlaps could drift up to 26 px over a dashed average line, so a team just below average could be
   drawn in the "good at both" corner. Captions and counts were always right (they come from the data, not the drawing). A logo's
   center now can't cross a line, and the build stops if one does. Found on Paycheck Math's state scatter; past SharpCharts
   posts were not re-checked one by one.
2. Axis labels like "17.5" ran into the axis title on tomorrow's NFL scatter; the chart now leaves room for them.
Tested: nba_homeroad, st_scatter and st_homeroad rebuilt with 0 blocking; 300 random charts with no crossing. Hand-counted from raw scores:
Bills 29.9 scored, Vikings 16.3 allowed, Jaguars +24.6 home / +3.4 road.

**Not changed:** the format mix. nba_scatter stays the retirement candidate if January's posts are near 300.
**Watch Thu Dec 31:** cfp_byes (today), cfp_day on quarterfinal days (Dec 30, Jan 1). For Mon Jan 4: plan an NFL playoff-field scatter for when
the bracket is set (the college version, sel_field, got 18K).

## 2026-12-29 (Tue, with the owner): a new question every time

**Owner:** views aren't converting; "Yes, build both". The same charts ran every week and faded (NBA home/road: 15.8K, 31K, then ~1,100, 700, 700).
Weekly slots now rotate (sharpcharts/weekly.py): NBA Tue + Fri 15:00, NFL Wed 12:00 + Sat 10:00. Never-run charts go first, then longest ago, nothing
repeats within 13 days. The Thursday st_resume slot is gone (it's in the rotation).
**New:** nba_fourth (Tue Dec 29), nfl_record (Wed Dec 30), nba_form (Fri Jan 1), nfl_form (Sat Jan 2). Same verified finals; quarter scores are ESPN only
(NBA.com refuses automated requests), checked by quarters adding up to finals. The headline's corner is shaded, and teams within half a point of a
line are faded and never counted.
**To do in weekly reviews:** add one or two new questions a week to weekly.NBA / weekly.NFL. The NFL list needs playoff versions after Week 18.
**Baseline to beat** (posts with 1,000+ reach, through Dec 29): 6.6 likes and 2.6 shares per 1K reach; about 0.2 new followers per 1K reach.

**Same day, breaking chatter:** nfl_penalties (Tue Dec 29, 9:00 PT). Owner: "everyone thinks the chiefs have the refs on their side... lets show what the data
shows." Chiefs 98 flags / 880 yards, opponents 99 / 727 = 29th of 32 in penalty yard gap, right after an 11-to-2 flag count vs. the 49ers. ESPN and nflverse
agree on 479 of 480 team-games. It also joins the NFL rotation. Watch: does a news-driven, every-team board beat the rotation charts?

## 2026-12-31 (Thu, Jarvis check-in)

**Numbers:** followers **44** (same as Tuesday). The five posts since Tuesday are all small: cfp_day 917 views / 470 reach, nfl_penalties 624 / 363
(5 comments, 2 shares), nfl_wed 608 / 350 (3 comments), nba_question 557 / 320, cfp_byes 524 / 333; 7-8 s watch. They are 1-2 days old. Best of the
week is still st_homeroad (Sat Dec 26): 17.7K views / 7.9K reach / 10.6 s.
**Read:** the new-question rotation has only 2 posts, so nothing about the mix changed. The news-driven penalties chart did about the same as they did.
**Health:** no errors or blocks this week.

**Fixed:**
- The yellow Follow button showed an empty box instead of a plus sign on published cards (since Dec 1: the posting server has no font with
  the wide plus). Now a normal "+", which the page's own font has.
- Fonts: every frame fetched its fonts from Google again, and a test build of Friday's playoff chart came out in Arial and Times with nothing
  noticing. render.py (all three repos) now downloads them once per run, with retries, and builds them into the page; if they can't load, the build stops and the
  next run tries again. The covers posted Dec 18-30 all had the right fonts.
- The playoff game-day subtitle wrapped and left "teams" alone on a second line. Now "National rank in total yards, all 138 FBS teams".
**Changed:**
1. cfp_upsets, cfp_byes and the Dec 29 nfl_penalties one-off are commented out: all posted, they only woke up to skip. Builders kept, and
   penalties stays in the NFL rotation.
2. Captions of the rotating team charts now say overlapping logos are nudged slightly apart, as Paycheck Math's already do.
Also insights.py (all three repos) asks for six numbers at once instead of one. Same requests; 7 days took 3-7 seconds.

**Checked:** today's pro_bowl, Friday's cfp_day and nba_form and Saturday's nfl_form built with 0 blocking, covers viewed. Recomputed from ESPN's raw scores: Bengals
+8.3 then -0.8, Rams +6.1 then -1.8, Blazers +5.5 then -5.4, all matching (the NBA Cup final is correctly left out for Boston and San Antonio).

**Watch Mon Jan 4:** nba_form (Fri) and nfl_form (Sat) against the ~550-600 views of the first two rotation charts. If all four stay under ~1,000,
new questions alone aren't fixing reach. Plan the NFL playoff-field scatter for when the bracket is set. The radar should delete the pro_bowl job.

## 2027-01-01: Saturday's nfl_form rebuilt as a ladder (owner: "Yes, rebuild it")
**Why:** over the last 32 SharpCharts and PaycheckMath posts, all 6 that reached 7,000+ people averaged 10.6+ s watched; none of the 23 under 10 s passed 1,400. pro_bowl
(rows of logos by one count): 12.8 s, 35% skipped, 16K reach in under a day. nfl_penalties (32 rows of numbers): 7.9 s, 53% skipped, 365 reach.
**Changed:** nfl_form is now L.ladder(): wins in the last 5 games, headline teams boxed. "5 Winning Teams Are Losing Lately" (Chiefs, Giants, Browns, Packers,
Rams). The Steelers (2-2-1) get an asterisk and a note. The caption adds a headline team's game that day (Chiefs at Chargers on Sat).
**Checked:** all 32 last-5 and season records match ESPN's own team schedules; full runner build 871 passed, 0 blocked; a stress layout with 13 in a row fits.
**Test:** Friday's nba_form is still a scatter on the same idea (recent form). Compare skip rate and watch time with Saturday's ladder on Mon Jan 4. If the ladder
holds people 10+ s, rebuild nba_form and nfl_record the same way; if not, the Pro Bowl news did the work, not the layout.

## 2027-01-01: one clear theme, "Is your team for real?" (owner asked whether the page needs more of a theme; "Yes, build it")
**Why:** nearly every hit since November brought 1.5-3.5 followers per 10,000 reached, whatever the sport or chart type, and only about 1 in 1,000 people reached opens
the profile. New topics alone don't change that, so this tests the page itself: one promise, a weekly series, a specific reason to follow.
**New:** sharpcharts/forreal.py, in the Pro Bowl rows. Every team by how many of five tests it passes: season record, total points, vs winning teams, on the road, last 5
(NBA 10). Red box = winning record but only 1 or 2 passed. Captions list who moved since a week ago. Jobs: nfl_real Tue 12:00 (Jan 5 and Jan 12, then the regular season is
over), nba_real Fri 15:00 (from Jan 8). They replace nfl_wed and one NBA slot; nba_question is now Wed 12:00 (nba_wed). Same number of posts a week.
**Replies:** comment your team, get its five results. A comment naming two teams gets both in full.
**Follow line:** "+ Follow to see if your team's for real" on every card (the series: "...to see who moves next week"). Was "Follow for a new chart every week".
**Covers:** the profile grid only shows rows 240-1680 of a cover, so the first headline line was cut off on every post. Covers are now drawn separately to fit
(render.cover_jpg); the video is unchanged. A check warns if text lands outside. Same fix on PaycheckMath; LiftoffDaily's covers already fit.
**Checked:** rebuilt from ESPN's team schedule pages: NFL 32 of 32 match on all five tests; NBA 28 of 30, and the other two (Celtics, Spurs) differ only by the NBA Cup
final, which doesn't count in the standings. Each build also compares itself with ESPN's standings. Full builds of nfl_real, nba_real, cfp_day, nba_question: 0 blocked.
**Judge Fri Jan 22** (3 weeks): followers per 10,000 reached, baseline 2-3, goal 5. RISK: our weekly repeats have faded before (NBA home/road 31K to 700 views). If a
league's second and third boards both stay under about 1,000 reach, move that league to every other week instead of adding posts.
**Open:** after Jan 12 the NFL series has no new regular-season games; decide on a playoff version then.
