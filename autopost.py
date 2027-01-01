#!/usr/bin/env python3
"""SharpCharts runner: builds, checks and publishes posts on the calendar in sharpcharts/schedule.py.

    python3 autopost.py                    # run whatever is due now (what GitHub runs hourly)
    python3 autopost.py mlb_story          # run one job or builder now (dry run unless --live)
    python3 autopost.py --list             # show the calendar

Every post goes through the data-check gate (sharpcharts/checks.py). Any blocking
check means it is NOT published. Results are saved in media/<run>/checks.json.
Posting needs BOTH the job marked live in schedule.py AND the repo variable
POSTING_ENABLED=true (the global kill switch).
"""
import argparse
import json
import os
import subprocess
import sys
import time
import traceback
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from PIL import Image

from sharpcharts import archive
from sharpcharts import cfp as CFP
from sharpcharts import cfp_playoff  # noqa: F401  registers Selection Sunday + game-day builders in CFP.BUILDERS
from sharpcharts import season_grid  # noqa: F401  registers sel_grid (Dominant or Lucky?) in CFP.BUILDERS
from sharpcharts import sos  # noqa: F401  registers the strength-of-schedule posts + Stories in CFP.BUILDERS
from sharpcharts import cfp_history  # noqa: F401  registers cfp_upsets + cfp_byes (playoff upset history)
from sharpcharts import checks as C
from sharpcharts import nba as NBA
from sharpcharts import stats as ST
from sharpcharts import ucl as UCL
from sharpcharts import posts as P
from sharpcharts import rivalry as RIV
from sharpcharts import holiday as HOL
from sharpcharts import news as NEWS
from sharpcharts import probowl  # noqa: F401  registers the Dec 31 Pro Bowl one-off in NEWS.BUILDERS_CTX
from sharpcharts import bowls  # noqa: F401  registers the Jan 3 bowl record one-off in CFP.BUILDERS
from sharpcharts import resume as RZ
from sharpcharts import weekly as WK            # Dec 29: the weekly question rotation (no chart repeats within ~2 weeks)
from sharpcharts import forreal as FR           # Jan 1: the weekly series, "Is your team for real?"
from sharpcharts import reels as R
from sharpcharts import sports as S
from sharpcharts import v2 as V2
from sharpcharts.schedule import BIG_DAY_MAX, JOBS, MAX_POSTS_PER_DAY, MIN_GAP_MINUTES, WINDOW_HOURS, Job
from sharpcharts.voice import humanize

ROOT = os.path.dirname(os.path.abspath(__file__))
PT = ZoneInfo("America/Los_Angeles")
POSTED = os.path.join(ROOT, "posted.json")
RUNS = os.path.join(ROOT, "state", "runs.json")
DONE = ("posted", "previewed", "done", "duplicate", "skipped")


def sh(*cmd):
    return subprocess.run(cmd, cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()


def summary(text):
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a") as f:
            f.write(text + "\n")
    print(text)


def load(path):
    return json.load(open(path)) if os.path.exists(path) else {}


def save(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=2, sort_keys=True)


def git_push(message, paths):
    paths = [p for p in paths if os.path.exists(os.path.join(ROOT, p))]
    if not paths:
        return sh("git", "rev-parse", "HEAD")
    sh("git", "add", *paths)
    if sh("git", "diff", "--cached", "--name-only"):
        sh("git", "commit", "-m", message)
        sh("git", "pull", "--rebase", "--autostash", "--quiet")
        sh("git", "push", "--quiet")
    return sh("git", "rev-parse", "HEAD")


def wait_public(url, tries=24, video=False):
    for _ in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=20) as r:
                ctype = r.headers.get("Content-Type", "")
                if r.status == 200 and (not video or ctype.startswith("video/")):
                    return
        except Exception:
            pass
        time.sleep(5)
    raise RuntimeError(f"Media never became publicly available (or wrong content type): {url}")


def to_jpeg(png):
    jpg = png[:-4] + ".jpg"
    Image.open(png).convert("RGB").save(jpg, "JPEG", quality=95, subsampling=0, optimize=True)  # API requires JPEG
    os.remove(png)
    return jpg


class Runner:
    def __init__(self, live_allowed, in_ci, force=False):
        self.live_allowed, self.in_ci, self.force = live_allowed, in_ci, force
        self._ctx = None
        self.touched = set()

    @property
    def ctx(self):
        if self._ctx is None:
            self._ctx = P.Context(2026)
        return self._ctx

    def build(self, job, out_dir):
        if job.builder in CFP.BUILDERS:
            return CFP.BUILDERS[job.builder](out_dir)
        if job.builder in UCL.BUILDERS:
            return UCL.BUILDERS[job.builder](out_dir)
        if job.builder in S.BUILDERS:
            return S.BUILDERS[job.builder](out_dir)
        if job.builder in NBA.BUILDERS:
            return NBA.BUILDERS[job.builder](out_dir)
        if job.builder in ST.BUILDERS:
            return ST.BUILDERS[job.builder](out_dir)
        if job.builder in RIV.BUILDERS:
            return RIV.BUILDERS[job.builder](out_dir)
        if job.builder in RZ.BUILDERS:
            return RZ.BUILDERS[job.builder](out_dir)
        if job.builder in WK.BUILDERS:
            return WK.BUILDERS[job.builder](out_dir)
        if job.builder in FR.BUILDERS:
            return FR.BUILDERS[job.builder](out_dir)
        if job.builder in FR.BUILDERS_CTX:
            return FR.BUILDERS_CTX[job.builder](self.ctx, out_dir)
        if job.builder in WK.BUILDERS_CTX:
            return WK.BUILDERS_CTX[job.builder](self.ctx, out_dir)
        if job.builder in ST.BUILDERS_CTX:
            return ST.BUILDERS_CTX[job.builder](self.ctx, out_dir)
        if job.builder in RZ.BUILDERS_CTX:                      # Dec 7: NFL "who's beaten anybody good?"
            return RZ.BUILDERS_CTX[job.builder](self.ctx, out_dir)
        if job.builder in HOL.BUILDERS_CTX:
            return HOL.BUILDERS_CTX[job.builder](self.ctx, out_dir)
        if job.builder in NEWS.BUILDERS_CTX:
            return NEWS.BUILDERS_CTX[job.builder](self.ctx, out_dir)
        if job.builder in V2.BUILDERS:
            return V2.BUILDERS[job.builder](self.ctx, out_dir)
        if job.builder in R.BUILDERS:
            return R.BUILDERS[job.builder](self.ctx, out_dir)
        sizes = ("story",) if job.builder.endswith("_story") else ("feed",)
        return P.BUILDERS[job.builder](self.ctx, out_dir, sizes)

    def run(self, job, now):
        """Returns (status, detail)."""
        if job.builder == "archive":
            files = archive.snapshot(ROOT, now.date())
            self.touched.add("archive")
            return "done", f"{len(files)} snapshot files"

        out_dir = os.path.join(ROOT, "media", f"{now:%Y-%m-%d}_{job.name}")
        try:
            post = self.build(job, out_dir)
        except P.NoContent as e:
            return "skipped", str(e)
        except P.DataError as e:
            return "waiting", str(e)

        post.caption = humanize(post.key, post.caption)     # human opener/sign-off; data lines untouched
        posted = load(POSTED)
        if post.key in posted and not self.force:
            return "duplicate", f"{post.key} already posted"

        # Final gate: rendered images + caption, on top of the builder's data checks.
        if post.media == "reel":
            images = [post.images[0]["reel"]]          # video + cover were checked by the builder
            cover = post.images[0]["cover"]
        else:
            images = [to_jpeg(img[post.size]) for img in post.images][:P.MAX_CAROUSEL]
            cover = None
            for img in images:
                C.image(post.checks, img, post.size)
        if post.media in ("feed", "reel"):
            C.caption(post.checks, post.caption)
        post.checks.save(os.path.join(out_dir, "checks.json"))
        with open(os.path.join(out_dir, "caption.txt"), "w") as f:
            f.write(post.caption)
        self.touched.add(os.path.relpath(out_dir, ROOT))

        live = job.live and self.live_allowed
        mode = "🚀 LIVE" if live else "🧪 PREVIEW"
        summary(f"\n## {mode} · `{job.name}` → `{post.key}` ({post.media}, {len(images)} image{'s' * (len(images) > 1)})")
        summary(post.checks.markdown())
        if post.media in ("feed", "reel"):
            summary("```\n" + post.caption + "\n```")

        if not post.checks.ok:
            return "blocked", "; ".join(i["detail"] for i in post.checks.blocked)[:300]
        if not self.in_ci and not live:
            return "previewed", f"saved to {out_dir}"

        rel = [os.path.relpath(p, ROOT) for p in images]
        sha = git_push(f"{'Post' if live else 'Preview'} {post.key}", [os.path.relpath(out_dir, ROOT)])
        repo = os.environ.get("GITHUB_REPOSITORY") or "SaLaYa74/SharpCharts"
        raw = lambda r: f"https://raw.githubusercontent.com/{repo}/{sha}/{r}"
        if post.media == "reel":
            # Videos are served through jsDelivr (proper video/mp4 type); the cover through GitHub raw.
            urls = [f"https://cdn.jsdelivr.net/gh/{repo}@{sha}/{rel[0]}"]
            cover_url = raw(os.path.relpath(cover, ROOT))
            summary(f"\n![cover]({cover_url})\n\n🎬 [Watch the Reel]({urls[0]})")
        else:
            urls = [raw(r) for r in rel]
            cover_url = None
            summary("\n" + " ".join(f"![{i + 1}]({u})" for i, u in enumerate(urls)))
        if not live:
            for u in urls + ([cover_url] if cover_url else []):
                wait_public(u, video=u.endswith(".mp4"))   # proves Instagram will be able to fetch it
            return "previewed", "built, checked and hosting verified, not published"

        # Nov 6: soccer + CFP posts can land on a day that's already full; the earliest jobs win, later ones wait.
        today = datetime.now(PT).date()
        n_today = sum(1 for v in load(POSTED).values() if v.get("media") != "story" and v.get("posted_at")
                      and datetime.fromisoformat(v["posted_at"]).astimezone(PT).date() == today)
        cap = BIG_DAY_MAX if job.big else MAX_POSTS_PER_DAY
        if n_today >= cap:
            return "waiting", f"already {n_today} posts today (max {cap})"
        # Dec 5 (owner: "make sure the Selection Sunday posts go out... Big day"): if a data delay holds several posts and
        # then clears at once, space them out instead of posting them back to back. Stories don't count.
        if post.media != "story":
            last = max((datetime.fromisoformat(v["posted_at"]) for v in load(POSTED).values()
                        if v.get("media") != "story" and v.get("posted_at")), default=None)
            if last and datetime.now(timezone.utc) - last < timedelta(minutes=MIN_GAP_MINUTES):
                return "waiting", (f"spacing posts: the last one went out at {last.astimezone(PT):%H:%M} PT "
                                   f"(at least {MIN_GAP_MINUTES} minutes apart)")

        from sharpcharts.instagram import Instagram
        ig = Instagram()
        limit = ig.publishing_limit()
        if limit.get("quota_usage", 0) >= limit.get("config", {}).get("quota_total", 50):
            return "waiting", "Instagram daily publishing limit reached"
        for u in urls + ([cover_url] if cover_url else []):
            wait_public(u, video=u.endswith(".mp4"))
        # Nov 16: last look before publishing, against the latest pushed state (git_push above pulled it): never
        # publish a key that's already posted, or a second post for a job that already posted today.
        if post.key in load(POSTED) and not self.force:
            return "duplicate", f"{post.key} already posted (by an overlapping run)"
        prev = load(RUNS).get(f"{now:%Y-%m-%d}:{job.name}", {})
        if prev.get("status") == "posted" and not self.force:
            return "duplicate", f"{job.name} already posted today: {prev.get('detail', '')}"[:300]
        media_id = ig.publish(urls, post.caption, media=post.media, cover_url=cover_url, trial=job.trial)
        link = None if post.media == "story" else ig.permalink(media_id)
        posted = load(POSTED)
        posted[post.key] = {"media_id": media_id, "permalink": link, "media": post.media, "images": len(urls),
                            "trial": job.trial, "scheduled": job.time,
                            "job": job.name, "posted_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        save(POSTED, posted)
        self.touched.add("posted.json")
        summary(f"✅ Published {post.media}: {link or post.key}")
        return "posted", link or post.key


def has_builder(name):
    """True if Runner.build can find this builder (keep in step with Runner.build)."""
    return name == "archive" or any(name in m for m in (CFP.BUILDERS, UCL.BUILDERS, S.BUILDERS, NBA.BUILDERS, ST.BUILDERS, RIV.BUILDERS, RZ.BUILDERS, RZ.BUILDERS_CTX, HOL.BUILDERS_CTX, NEWS.BUILDERS_CTX,
                                                        WK.BUILDERS, WK.BUILDERS_CTX,
                                                        ST.BUILDERS_CTX, V2.BUILDERS, R.BUILDERS, P.BUILDERS))


def reply_to_comments(in_ci, live_allowed):
    """Dec 4: reply to "comment your team" comments on recent charts (live CI runs only, every run). Never fails the
    run. Returns replies sent."""
    if not (in_ci and live_allowed):
        return 0
    try:
        from sharpcharts import comments as M
        n = M.run(load(POSTED), log=print)
        if n:
            summary(f"💬 Replied to {n} team comment{'s' * (n > 1)}")
        return n
    except Exception as e:
        print(f"  ! comment replies skipped: {type(e).__name__}: {e}")
        return 0


def due_jobs(now, runs):
    out = []
    for job in JOBS:
        if now.weekday() not in job.days:
            continue
        if job.start and now.date().isoformat() < job.start or job.end and now.date().isoformat() > job.end:
            continue
        hh, mm = map(int, job.time.split(":"))
        start = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
        if not (start <= now < start + timedelta(hours=WINDOW_HOURS)):
            continue
        rec = runs.get(f"{now:%Y-%m-%d}:{job.name}", {})
        if rec.get("status") in DONE:
            continue
        final = now >= start + timedelta(hours=WINDOW_HOURS - 1)
        out.append((job, final))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target", nargs="?", default="scheduled")
    ap.add_argument("--live", action="store_true", help="allow publishing for live jobs when run locally")
    ap.add_argument("--force", action="store_true", help="ignore duplicate protection")
    ap.add_argument("--at", help="pretend it's this Pacific time, e.g. '2026-10-10 08:05' (testing)")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()

    if args.list:
        days = "Mon Tue Wed Thu Fri Sat Sun".split()
        missing = [j.name for j in JOBS if not has_builder(j.builder)]
        for j in sorted(JOBS, key=lambda j: (j.days[0], j.time)):
            flag = "  ⛔ NO BUILDER: wire it into Runner.build" if j.name in missing else ""
            print(f"{'LIVE   ' if j.live else 'preview'}  {j.time} PT  {','.join(days[d] for d in j.days):<28} {j.name:<15} {j.note}{flag}")
        if missing:      # Nov 8: ucl_giants was scheduled but never wired in, and failed every 15 minutes
            sys.exit(f"\n{len(missing)} job(s) have no builder: {', '.join(missing)}")
        return

    in_ci = os.environ.get("GITHUB_ACTIONS") == "true"
    live_allowed = args.live or (in_ci and os.environ.get("POSTING_ENABLED", "").strip().lower() == "true")
    now = datetime.strptime(args.at, "%Y-%m-%d %H:%M").replace(tzinfo=PT) if args.at else datetime.now(PT)
    if in_ci:
        # Nov 16: a queued run checks out the commit that was current when it was triggered, so it can miss a post
        # made by the run just before it (Liftoff Daily posted two Wow Reels on Nov 14 that way). Start from the latest.
        try:
            sh("git", "pull", "--rebase", "--autostash", "--quiet")
        except subprocess.CalledProcessError as e:
            print(f"  ! git pull failed, continuing with the checked-out state: {(e.stderr or '').strip()[:200]}")
    runs = load(RUNS)

    # Names used by the original workflow file keep working.
    args.target = {"auto": "scheduled", "recap": "nfl_recap", "slate": "nfl_slate",
                   "featured": "nfl_snf_story"}.get(args.target, args.target)
    preview_only = args.target.startswith("preview:")
    args.target = args.target.split(":", 1)[-1]
    if args.target == "scheduled":
        todo = due_jobs(now, runs)
        todo.sort(key=lambda jf: not jf[0].big)        # Dec 5: big-moment posts go first (and the spacing rule follows)
    else:
        match = [j for j in JOBS if j.name == args.target]
        job = match[0] if match else Job(args.target, args.target, tuple(range(7)), "00:00", live=False)
        if preview_only:
            job = Job(job.name, job.builder, job.days, job.time, live=False, note=job.note, trial=job.trial)
        todo = [(job, True)]
    if not todo:
        print(f"Nothing due at {now:%a %H:%M} PT.")
        if reply_to_comments(in_ci, live_allowed) and in_ci:     # most runs post nothing; replies still go out
            git_push(f"Replies {now:%Y-%m-%d %H:%M} PT", ["state"])
        return

    runner = Runner(live_allowed, in_ci, args.force)
    failed, mine = [], set()
    for job, final in todo:
        try:
            status, detail = runner.run(job, now)
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            # upstream outage (a data source or Instagram is temporarily down): retry quietly,
            # only report it as an error on the final attempt of the posting window
            status, detail = ("error" if final else "waiting"), f"Data source temporarily unavailable ({e}); will retry"
        except Exception as e:
            traceback.print_exc()
            status, detail = "error", f"{type(e).__name__}: {e}"
        if status in ("waiting", "blocked") and final:
            status = "skipped" if status == "waiting" else "blocked-final"
        mine.add(f"{now:%Y-%m-%d}:{job.name}")
        runs[f"{now:%Y-%m-%d}:{job.name}"] = {"status": status, "detail": detail[:300],
                                              "at": now.isoformat(timespec="minutes")}
        icon = {"posted": "✅", "previewed": "🧪", "done": "🗄️", "duplicate": "⏭️", "skipped": "⏭️",
                "waiting": "⏳", "blocked": "⛔", "blocked-final": "⛔", "error": "❌"}.get(status, "•")
        summary(f"{icon} **{job.name}**: {status}: {detail}")
        if status in ("blocked-final", "error"):
            failed.append(job.name)

    reply_to_comments(in_ci, live_allowed)

    # Nov 16: write only this run's jobs into the latest file (an overlapping run may have saved since we loaded it),
    # and never turn a "posted" record into anything else.
    latest = load(RUNS)
    for k in mine:
        if latest.get(k, {}).get("status") == "posted" and runs[k].get("status") != "posted":
            continue
        latest[k] = runs[k]
    save(RUNS, latest)
    runner.touched.add("state")
    if in_ci:
        git_push(f"Run {now:%Y-%m-%d %H:%M} PT", sorted(runner.touched))
    if failed:
        summary(f"\n❌ Needs attention: {', '.join(failed)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
