"""SharpCharts 'light' look (v2): warm white, big friendly type, chunky bright bars, an icon above each bar.
One idea per graphic. All artwork (icons, Penny) is original."""
from html import escape

from .templates import mascot_svg
from .helmets import badge, H as TEAM_COLORS

HANDLE = "@sharp_charts"
PALETTE = ["#EF4444", "#F97316", "#22C55E", "#3B82F6", "#A855F7", "#EAB308", "#14B8A6"]
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link href="https://fonts.googleapis.com/css2?family=Baloo+2:wght@600;700;800&family=Nunito:wght@600;700;800&display=block" rel="stylesheet">')

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:100%;height:100%}
body{background:#FBFCFF;color:#1F2937;font-family:Nunito,Arial,sans-serif;overflow:hidden;-webkit-font-smoothing:antialiased}
.f{width:100%;height:100%;display:flex;flex-direction:column;padding:70px 64px 60px;
   background:radial-gradient(1100px 700px at 50% 0%,#E8F1FF 0%,#FBFCFF 60%)}
.f.tall{padding:190px 60px 250px}
.t{font-family:"Baloo 2",Arial,sans-serif;font-weight:800;font-size:104px;line-height:.95;text-align:center;letter-spacing:-1px}
.t em{font-style:normal;color:var(--hl)}
.s{font-size:32px;font-weight:700;color:#6B7280;text-align:center;margin-top:16px}
.chart{flex:1;display:flex;align-items:flex-end;gap:22px;padding:0 6px;margin-top:20px;min-height:0;border-bottom:5px solid #1F2937}
.col{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%;min-width:0}
.bar{width:100%;border-radius:22px 22px 6px 6px;position:relative;display:flex;justify-content:center;
     box-shadow:inset 0 -14px 0 rgba(0,0,0,.08)}
.val{font-family:"Baloo 2";font-weight:800;color:#fff;font-size:54px;margin-top:10px;text-shadow:0 2px 0 rgba(0,0,0,.15);white-space:nowrap}
.val[data-n="6"],.val[data-n="7"]{font-size:38px}
.val.out{position:absolute;bottom:100%;margin:0 0 6px;color:#1F2937;text-shadow:none}
.icon{width:126px;height:126px;border-radius:50%;display:flex;align-items:center;justify-content:center;margin-bottom:12px;
      filter:drop-shadow(0 6px 0 rgba(0,0,0,.10))}
.labels{display:flex;gap:22px;padding:14px 6px 0}
.lab{flex:1;text-align:center;font-weight:800;font-size:30px;line-height:1.1;min-width:0}
.lab small{display:block;font-size:22px;color:#6B7280;font-weight:700;margin-top:4px}
.foot{display:flex;justify-content:space-between;align-items:center;margin-top:26px;font-size:24px;color:#6B7280;font-weight:700}
.qm{width:126px;height:126px;border-radius:50%;background:#F3F4F6;border:5px dashed #9CA3AF;display:flex;align-items:center;
    justify-content:center;font-family:"Baloo 2";font-weight:800;font-size:80px;color:#9CA3AF}
.tease{align-self:center;background:#1F2937;color:#fff;font-family:"Baloo 2";font-weight:800;font-size:40px;
       padding:6px 30px;border-radius:999px;margin:-60px 0 22px}
.brand{display:flex;align-items:center;gap:12px;font-family:"Baloo 2";font-weight:800;color:#1F2937;font-size:30px;letter-spacing:1px}
"""

# Simple original icons (viewBox 0 0 64 64)
ICONS = {
    "dog": '<path d="M14 26l6-12 8 8h8l8-8 6 12v14a14 14 0 0 1-14 14h-8A14 14 0 0 1 14 40z" fill="#FDBA74" stroke="#1F2937" stroke-width="3.5" stroke-linejoin="round"/><circle cx="25" cy="34" r="3" fill="#1F2937"/><circle cx="39" cy="34" r="3" fill="#1F2937"/><ellipse cx="32" cy="43" rx="5" ry="3.5" fill="#1F2937"/>',
    "crown": '<path d="M10 44l4-24 12 12 6-16 6 16 12-12 4 24z" fill="#FDE047" stroke="#1F2937" stroke-width="3.5" stroke-linejoin="round"/><rect x="10" y="44" width="44" height="8" rx="2" fill="#FBBF24" stroke="#1F2937" stroke-width="3.5"/>',
    "home": '<path d="M10 32L32 12l22 20" fill="none" stroke="#1F2937" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"/><path d="M16 30v22h32V30" fill="#93C5FD" stroke="#1F2937" stroke-width="3.5"/><rect x="27" y="38" width="10" height="14" fill="#1F2937"/>',
    "plane": '<path d="M8 36l20-4 10-20 6 2-4 18 16 4v6l-18-2-6 14-6-2 2-12-20-2z" fill="#C4B5FD" stroke="#1F2937" stroke-width="3" stroke-linejoin="round"/>',
    "up": '<path d="M32 10l18 20H38v24H26V30H14z" fill="#86EFAC" stroke="#1F2937" stroke-width="3.5" stroke-linejoin="round"/>',
    "down": '<path d="M32 54L14 34h12V10h12v24h12z" fill="#FCA5A5" stroke="#1F2937" stroke-width="3.5" stroke-linejoin="round"/>',
    "egg": '<ellipse cx="32" cy="35" rx="17" ry="22" fill="#FFF7E6" stroke="#1F2937" stroke-width="3.5"/><ellipse cx="26" cy="27" rx="4" ry="6" fill="#fff"/>',
    "milk": '<path d="M22 14h20v8l6 8v24H16V30l6-8z" fill="#fff" stroke="#1F2937" stroke-width="3.5" stroke-linejoin="round"/><path d="M16 38h32v10H16z" fill="#60A5FA"/>',
    "beef": '<path d="M14 34c0-12 12-20 24-18s14 12 12 20-12 14-22 12-14-6-14-14z" fill="#F87171" stroke="#1F2937" stroke-width="3.5"/><ellipse cx="38" cy="30" rx="5" ry="4" fill="#fff"/>',
    "bread": '<path d="M12 30c0-10 10-14 20-14s20 4 20 14c0 4-3 5-5 5v15H17V35c-2 0-5-1-5-5z" fill="#F4B860" stroke="#1F2937" stroke-width="3.5" stroke-linejoin="round"/>',
    "coffee": '<path d="M14 24h30v16a12 12 0 0 1-12 12h-6a12 12 0 0 1-12-12z" fill="#fff" stroke="#1F2937" stroke-width="3.5"/><path d="M44 28h4a6 6 0 0 1 0 12h-4" fill="none" stroke="#1F2937" stroke-width="3.5"/><path d="M24 10c-3 4 3 6 0 10M32 10c-3 4 3 6 0 10" stroke="#9CA3AF" stroke-width="3" fill="none" stroke-linecap="round"/>',
    "bulb": '<path d="M32 10a16 16 0 0 0-9 29v7h18v-7a16 16 0 0 0-9-29z" fill="#FDE047" stroke="#1F2937" stroke-width="3.5"/><path d="M24 52h16" stroke="#1F2937" stroke-width="3.5" stroke-linecap="round"/>',
    "gas": '<rect x="14" y="12" width="24" height="40" rx="4" fill="#F87171" stroke="#1F2937" stroke-width="3.5"/><rect x="19" y="18" width="14" height="10" fill="#fff"/><path d="M38 24l8 6v16a4 4 0 0 1-8 0V36" fill="none" stroke="#1F2937" stroke-width="3.5" stroke-linecap="round"/>',
    "house": '<path d="M10 32L32 12l22 20" fill="none" stroke="#1F2937" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"/><path d="M16 30v22h32V30" fill="#FDBA74" stroke="#1F2937" stroke-width="3.5"/><rect x="27" y="38" width="10" height="14" fill="#1F2937"/>',
    "pay": '<rect x="8" y="18" width="48" height="28" rx="5" fill="#86EFAC" stroke="#1F2937" stroke-width="3.5"/><circle cx="32" cy="32" r="7" fill="#fff" stroke="#1F2937" stroke-width="3"/><text x="32" y="36" text-anchor="middle" font-family="Arial" font-weight="900" font-size="11" fill="#1F2937">$</text>',
    "prices": '<path d="M12 14h22l18 18-20 20-20-18z" fill="#C4B5FD" stroke="#1F2937" stroke-width="3.5" stroke-linejoin="round"/><circle cx="22" cy="24" r="4" fill="#fff" stroke="#1F2937" stroke-width="3"/>',
    "rent": '<rect x="14" y="10" width="36" height="44" rx="3" fill="#93C5FD" stroke="#1F2937" stroke-width="3.5"/><g fill="#fff"><rect x="20" y="16" width="8" height="8"/><rect x="36" y="16" width="8" height="8"/><rect x="20" y="30" width="8" height="8"/><rect x="36" y="30" width="8" height="8"/></g><rect x="28" y="42" width="8" height="12" fill="#1F2937"/>',
    "cart": '<path d="M8 14h8l6 26h26l6-18H20" fill="none" stroke="#1F2937" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"/><circle cx="26" cy="48" r="4" fill="#1F2937"/><circle cx="44" cy="48" r="4" fill="#1F2937"/><path d="M22 22h28l-4 12H25z" fill="#FCD34D"/>',
    "clock": '<circle cx="32" cy="32" r="22" fill="#fff" stroke="#1F2937" stroke-width="3.5"/><path d="M32 18v14l10 6" fill="none" stroke="#1F2937" stroke-width="3.5" stroke-linecap="round"/>',
}


def icon(name, px=126):
    """Team badge for an NFL abbreviation ('nba:LAL' for NBA), otherwise one of the simple icons."""
    if name and name.startswith("data:"):          # a club logo (soccer): round white badge
        return (f'<div style="width:{px}px;height:{px}px;border-radius:50%;background:#fff;border:5px solid #1F2937;display:flex;'
                f'align-items:center;justify-content:center"><img src="{name}" style="width:72%;height:72%;object-fit:contain"></div>')
    if name and name.startswith("nba:"):
        from .nba import badge
        return badge(name[4:], px)
    if name in TEAM_COLORS:
        from .helmet_art import helmet_img
        return f'<div style="width:{int(px * 1.38)}px;margin:0 -16px;display:flex;justify-content:center">{helmet_img(name, int(px * 1.38))}</div>'
    return f'<div style="width:{px}px;height:{px}px;border-radius:50%;background:#fff;border:5px solid #1F2937;display:flex;align-items:center;justify-content:center">' \
           f'<svg width="{int(px * .62)}" height="{int(px * .62)}" viewBox="0 0 64 64">{ICONS.get(name, ICONS["prices"])}</svg></div>'

GOOD_TO_BAD = ("#16A34A", "#65A30D", "#CA8A04", "#EA580C", "#DC2626")


def ramp(k, n, stops=GOOD_TO_BAD):
    """Color k of n along a gradient (default green → red), for coloring ranked rows."""
    t = k / max(1, n - 1) * (len(stops) - 1)
    i = min(int(t), len(stops) - 2)
    f = t - i
    a, b = (tuple(int(c[j:j + 2], 16) for j in (1, 3, 5)) for c in (stops[i], stops[i + 1]))
    return "#" + "".join(f"{round(x + (y - x) * f):02X}" for x, y in zip(a, b))


FOLLOW = "+ Follow to see if your team’s for real"      # Jan 1 (owner: "Yes, build it"): a reason to follow, not "a new chart every week"


def _page(body, tall, source, follow=None):
    betting = any(w in source.lower() for w in ("line", "odds", "draftkings"))   # betting data keeps the 21+ line
    note = "21+ · Gamble responsibly · 1-800-GAMBLER" if betting else "Real stats · no picks"
    # Dec 1 (owner: "apply both"): ~100K views a week but few follows, so every card ends on a follow prompt.
    follow = ('<div style="background:#FDE047;color:#1F2937;font-family:\'Baloo 2\';font-weight:800;font-size:30px;'
              'border-radius:999px;padding:4px 22px;white-space:nowrap">' + escape(follow or FOLLOW) + '</div>')
    return f'''<!doctype html><html><head><meta charset="utf-8">{FONTS}<style>{CSS}</style></head>
<body><div class="f{' tall' if tall else ''}">{body}
<div class="foot"><div class="brand">{mascot_svg(54)}SHARP CHARTS</div>{follow}</div>
<div style="text-align:right;font-size:22px;color:#6B7280;font-weight:700;margin-top:10px">Source: {escape(source)} · {note}</div></div></body></html>'''


def bars(title, highlight, subtitle, items, source, tall=True, p=1.0, hl_color="#F97316", fmt=None,
         reveal=None, tease=None):
    """Big vertical bar chart. title may contain {hl} where the highlighted word goes.
    items: [dict(label, sub, value, icon, value_label?, color?)] — values must be >= 0.
    reveal: optional per-item progress (0 = still hidden behind a '?', 1 = fully grown) for countdown Reels.
    tease: optional pill above the title (e.g. 'Guess #1 before it shows')."""
    n = len(items)
    hi = max(i["value"] for i in items) or 1
    cols, labs = [], []
    for k, it in enumerate(items):
        color = it.get("color") or PALETTE[k % len(PALETTE)]
        if reveal is not None:
            p = reveal[k]
            if p <= 0:
                cols.append(f'''<div class="col"><div class="icon"><div class="qm">?</div></div>
  <div class="bar" style="height:7%;background:#E5E7EB;box-shadow:none"></div></div>''')
                labs.append(f'<div class="lab" style="color:#9CA3AF">#{k + 1}<small>&nbsp;</small></div>')
                continue
        h = max(3.0, it["value"] / hi * 100 * p)
        short = h < 16
        vl = it.get("value_label") or (fmt(it["value"]) if fmt else f'{it["value"]:g}')
        op = f"opacity:{min(1, p * 1.3):.2f}"
        above = f'<div class="val" style="color:#1F2937;text-shadow:none;margin:0 0 8px;{op}">{escape(vl)}</div>' if short else ""
        inside = "" if short else f'<div class="val" style="{op}">{escape(vl)}</div>'
        cols.append(f'''<div class="col"><div class="icon" style="opacity:{min(1, p * 1.6):.2f}">{icon(it.get("icon"))}</div>
  {above}<div class="bar" style="height:{h:.1f}%;background:{color}">{inside}</div></div>'''.replace('class="val"', f'class="val" data-n="{n}"'))
        sub = f'<small>{escape(it["sub"])}</small>' if it.get("sub") else ""
        labs.append(f'<div class="lab">{escape(it["label"])}{sub}</div>')
    t = escape(title).replace("{hl}", f"<em>{escape(highlight)}</em>")
    pill = (f'<div class="tease">{escape(tease)}</div>' if tease else
            '<div class="tease" style="visibility:hidden">&nbsp;</div>' if reveal is not None else "")   # no layout jump
    body = f'''{pill}<div class="t" style="--hl:{hl_color}">{t}</div><div class="s">{escape(subtitle)}</div>
<div class="chart" style="gap:{22 if n > 3 else 60}px">{''.join(cols)}</div><div class="labels" style="gap:{22 if n > 3 else 60}px">{''.join(labs)}</div>'''
    return _page(body, tall, source)


def line(title, highlight, subtitle, pts, fmt, source, color="#3B82F6", marker=None, tall=True, p=1.0, hl_color="#3B82F6"):
    """Light-theme trend line, drawn left→right; optional labeled reference point (e.g. 'a year ago')."""
    W, H, pl, pr, pt, pb = 900, 900, 30, 170, 90, 70
    vals = [v for _, v in pts]
    lo, hi = min(vals), max(vals)
    sp = (hi - lo) or 1
    lo, hi = lo - sp * .15, hi + sp * .2
    xs = [pl + i * (W - pl - pr) / (len(pts) - 1) for i in range(len(pts))]
    ys = [pt + (hi - v) / (hi - lo) * (H - pt - pb) for v in vals]
    n = max(2, int(round(p * (len(pts) - 1))) + 1)
    path = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs[:n], ys[:n]))
    area = f"{xs[0]:.1f},{H - pb} " + path + f" {xs[n - 1]:.1f},{H - pb}"
    ticks, seen = "", set()
    for i, (d, _) in enumerate(pts):
        if d.month == 1 and d.year not in seen:
            seen.add(d.year)
            ticks += f'<text x="{xs[i]:.0f}" y="{H - 20}" text-anchor="middle" font-family="Nunito" font-weight="800" font-size="30" fill="#6B7280">{d.year}</text>'
    mk = ""
    if marker and marker[0] < n:
        i, text = marker
        mk = (f'<line x1="{xs[i]:.1f}" y1="{ys[i]:.1f}" x2="{xs[i]:.1f}" y2="{H - pb}" stroke="#9CA3AF" stroke-width="3" stroke-dasharray="8 8"/>'
              f'<circle cx="{xs[i]:.1f}" cy="{ys[i]:.1f}" r="14" fill="#fff" stroke="#1F2937" stroke-width="5"/>'
              f'<text x="{xs[i]:.1f}" y="{ys[i] - 30:.1f}" text-anchor="middle" font-family="Baloo 2" font-weight="800" font-size="40" fill="#1F2937">{escape(text)}</text>')
    end = (f'<circle cx="{xs[n-1]:.1f}" cy="{ys[n-1]:.1f}" r="18" fill="{color}" stroke="#fff" stroke-width="5"/>'
           f'<text x="{xs[n-1] + 26:.1f}" y="{ys[n-1] + 20:.1f}" font-family="Baloo 2" font-weight="800" font-size="70" fill="{color}" opacity="{min(1, p * 1.3):.2f}">{escape(fmt(vals[n-1]))}</text>')
    svg = f'''<svg width="100%" viewBox="0 0 {W} {H}" style="overflow:visible">
 <polygon points="{area}" fill="{color}" opacity=".12"/>
 <line x1="{pl}" y1="{H - pb}" x2="{W - pr}" y2="{H - pb}" stroke="#1F2937" stroke-width="5"/>
 <polyline points="{path}" fill="none" stroke="{color}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>{mk}{end}{ticks}</svg>'''
    t = escape(title).replace("{hl}", f"<em>{escape(highlight)}</em>")
    body = f'''<div class="t" style="--hl:{hl_color}">{t}</div><div class="s">{escape(subtitle)}</div>
<div style="flex:1;display:flex;align-items:center;margin-top:20px">{svg}</div>'''
    return _page(body, tall, source)


def board(title, highlight, subtitle, rows, source, tall=True, p=1.0, hl_color="#3B82F6"):
    """'Find your team' board: every team on one screen, two columns, best → worst.
    rows: [dict(icon, label, sub, value_label, color)] in display order. Rows fade in top-down with p."""
    from .helmet_art import helmet_img
    n = len(rows)
    half = (n + 1) // 2
    cols = [rows[:half], rows[half:]]
    html_cols = []
    for c, part in enumerate(cols):
        cells = []
        for j, r in enumerate(part):
            k = c * half + j
            op = max(0.0, min(1.0, (p - k / n * 0.6) / 0.4))
            sub = f'<small>{escape(r["sub"])}</small>' if r.get("sub") else ""
            tint = ramp(k, n)
            cells.append(f'''<div class="row" style="opacity:{op:.2f};background:{tint}1A;box-shadow:inset 8px 0 0 {tint}"><div class="rk" style="background:{tint}">{k + 1}</div>
  <div class="hm">{icon(r["icon"], 62) if r["icon"].startswith("nba:") else helmet_img(r["icon"], 78)}</div><div class="nm">{escape(r["label"])}{sub}</div>
  <div class="vl" style="color:{r.get("color", "#1F2937")}">{escape(r["value_label"])}</div></div>''')
        html_cols.append(f'<div class="bcol">{"".join(cells)}</div>')
    t = escape(title).replace("{hl}", f"<em>{escape(highlight)}</em>")
    css = """<style>.board{flex:1;display:flex;gap:26px;margin-top:26px;min-height:0}
.bcol{flex:1;display:flex;flex-direction:column;justify-content:space-between;min-width:0}
.row{display:flex;align-items:center;gap:8px;background:#fff;border-radius:16px;padding:2px 14px 2px 8px;
     box-shadow:0 3px 0 rgba(0,0,0,.06);height:6.05%}
.rk{width:40px;height:40px;border-radius:50%;flex:none;margin-left:6px;font-family:"Baloo 2";font-weight:800;font-size:22px;
    color:#fff;display:flex;align-items:center;justify-content:center;line-height:1}
.hm{width:78px;display:flex;justify-content:center}
.nm{flex:1;font-weight:800;font-size:29px;line-height:1;white-space:nowrap;overflow:hidden;min-width:0}
.nm small{display:block;font-size:19px;color:#6B7280;font-weight:700;margin-top:3px}
.vl{font-family:"Baloo 2";font-weight:800;font-size:38px;white-space:nowrap}</style>"""
    body = f'''{css}<div class="t" style="--hl:{hl_color}">{t}</div><div class="s">{escape(subtitle)}</div>
<div class="board">{"".join(html_cols)}</div>'''
    return _page(body, tall, source)


# ---------------------------------------------------------------- Nov 6 (owner: "the posts all look the same")
# Three more looks so the feed has variety: horizontal bars, an offense-vs-defense logo scatter, a rankings ladder.

def _qm(px):
    return (f'<div class="qm" style="width:{px}px;height:{px}px;font-size:{int(px * .62)}px">?</div>')


HCSS = """<style>.hchart{flex:1;display:flex;flex-direction:column;justify-content:center;gap:26px;margin-top:30px;min-height:0}
.hr{display:flex;align-items:center;gap:16px;height:150px}
.hk{width:56px;height:56px;border-radius:50%;flex:none;color:#fff;font-family:"Baloo 2";font-weight:800;font-size:30px;
    display:flex;align-items:center;justify-content:center;line-height:1}
.hi{width:132px;flex:none;display:flex;justify-content:center}
.hn{width:230px;flex:none;font-weight:800;font-size:34px;line-height:1.05;min-width:0}
.hn small{display:block;font-size:24px;color:#6B7280;margin-top:4px}
.ht{flex:1;height:96px;display:flex;align-items:center;min-width:0}
.hb{height:100%;border-radius:8px 24px 24px 8px;display:flex;align-items:center;justify-content:flex-end;padding-right:18px;
    box-shadow:inset 0 -12px 0 rgba(0,0,0,.08)}
.hv{font-family:"Baloo 2";font-weight:800;color:#fff;font-size:50px;white-space:nowrap;text-shadow:0 2px 0 rgba(0,0,0,.15)}
.hv.out{color:#1F2937;text-shadow:none;margin-left:14px}</style>"""


def hbars(title, highlight, subtitle, items, source, tall=True, hl_color="#F97316", reveal=None, tease=None):
    """Horizontal bar chart, #1 on top. Same items and countdown reveal as bars()."""
    hi = max(i["value"] for i in items) or 1
    rows = []
    for k, it in enumerate(items):
        color = it.get("color") or PALETTE[k % len(PALETTE)]
        p = 1.0 if reveal is None else reveal[k]
        if p <= 0:
            rows.append(f'<div class="hr"><div class="hk" style="background:#D1D5DB">{k + 1}</div><div class="hi">{_qm(96)}</div>'
                        f'<div class="hn" style="color:#9CA3AF">?</div><div class="ht"><div class="hb" style="width:6%;'
                        f'background:#E5E7EB;box-shadow:none"></div></div></div>')
            continue
        w = max(4.0, it["value"] / hi * 100 * p)
        vl = it.get("value_label") or f'{it["value"]:g}'
        inside = w >= 30
        val = f'<div class="hv{"" if inside else " out"}" style="opacity:{min(1, p * 1.3):.2f}">{escape(vl)}</div>'
        sub = f'<small>{escape(it["sub"])}</small>' if it.get("sub") else ""
        rows.append(f'<div class="hr"><div class="hk" style="background:{color}">{k + 1}</div>'
                    f'<div class="hi" style="opacity:{min(1, p * 1.6):.2f}">{icon(it.get("icon"), 96)}</div>'
                    f'<div class="hn">{escape(it["label"])}{sub}</div><div class="ht"><div class="hb" style="width:{w:.1f}%;'
                    f'background:{color}">{val if inside else ""}</div>{"" if inside else val}</div></div>')
    t = escape(title).replace("{hl}", f"<em>{escape(highlight)}</em>")
    pill = (f'<div class="tease">{escape(tease)}</div>' if tease else
            '<div class="tease" style="visibility:hidden">&nbsp;</div>' if reveal is not None else "")
    body = f'''{HCSS}{pill}<div class="t" style="--hl:{hl_color}">{t}</div><div class="s">{escape(subtitle)}</div>
<div class="hchart">{"".join(rows)}</div>'''
    return _page(body, tall, source)


def _ticks(lo, hi, n=5):
    step = (hi - lo) / n
    mag = 10 ** len(str(int(step))) / 10 if step >= 1 else 1
    step = next(s * mag for s in (1, 2, 2.5, 5, 10) if s * mag >= step)
    first = -(-lo // step) * step
    out, v = [], first
    while v <= hi + 1e-9:
        out.append(round(v, 2))
        v += step
    return out


def _spread(xs, ys, gap=66, limit=26, rounds=80, lines=None):
    """Nudge logo centers apart so no two overlap more than a sliver, moving none more than `limit` px from its
    true spot (Nov 20: Georgia was hidden under Ohio State and Notre Dame). Pure layout; the data is untouched.
    lines=(ax, ay), Dec 29 (Jarvis): no logo's center may cross a dashed average line, so a team just below average is
    never drawn in the "good at both" corner (found on Paycheck Math's state scatter)."""
    side = lambda v, true, line: max(v, line + min(true - line, 8)) if true >= line else min(v, line - min(line - true, 8))
    ox, oy, xs, ys = list(xs), list(ys), list(xs), list(ys)
    for _ in range(rounds):
        moved = False
        for i in range(len(xs)):
            for j in range(i + 1, len(xs)):
                dx, dy = xs[j] - xs[i], ys[j] - ys[i]
                dist = (dx * dx + dy * dy) ** .5
                if dist >= gap:
                    continue
                if dist < 1e-6:
                    dx, dy, dist = 1.0, 0.0, 1.0
                push = (gap - dist) / 2 / dist
                xs[i] -= dx * push; ys[i] -= dy * push; xs[j] += dx * push; ys[j] += dy * push
                moved = True
        for i in range(len(xs)):          # never drift far from the real value
            if lines:
                xs[i], ys[i] = side(xs[i], ox[i], lines[0]), side(ys[i], oy[i], lines[1])
            ddx, ddy = xs[i] - ox[i], ys[i] - oy[i]
            dd = (ddx * ddx + ddy * ddy) ** .5
            if dd > limit:
                xs[i], ys[i] = ox[i] + ddx * limit / dd, oy[i] + ddy * limit / dd
        if not moved:
            break
    return xs, ys


def scatter(title, highlight, subtitle, points, xlab, ylab, source, avg, quads, tall=True, p=1.0, hl_color="#16A34A",
            flip_x=False, ticks=None, tf=None, flip_y=True, focus=None):
    """Logo scatter: every team is a dot. points: [dict(x, y, logo (data URI or None), abbr, color)].
    The y axis is flipped so fewer points allowed sits higher (up and right = good at both).
    avg: (x_avg, y_avg) dashed lines; quads: labels (top-right, top-left, bottom-right, bottom-left).
    flip_x: low x values on the right (for ranks, where #1 is best), so up and right still = good at both.
    ticks: fixed tick values for both axes (e.g. ranks 1, 5, 10, 25, 50, 100) instead of round-number ticks.
    tf: axis transform applied to every value, ticks and averages included (math.sqrt spreads out the top ranks,
    where the Top 25 crowds together; the printed tick labels stay in real units).
    flip_y=False: high y values on top (e.g. road point margin, where more is better).
    focus (Dec 29): 'tr'/'tl'/'br'/'bl', the corner the headline is about: it alone is shaded, in yellow, with a red label.
    A point with dim=True is drawn faded (a team too close to a line to count in the headline)."""
    W, H, L0, R0, T0, B0 = 960, 1060, 96, 24, 24, 96
    tf = tf or (lambda v: v)
    points = [dict(q, x=tf(q["x"]), y=tf(q["y"])) for q in points]
    avg = (tf(avg[0]), tf(avg[1]))
    xs, ys = [q["x"] for q in points], [q["y"] for q in points]
    padx = (max(xs) - min(xs)) * .08 or 1
    # Keep every logo clear of the corner labels: the highest and lowest dot centers sit 100 px inside the frame
    # (labels take the top ~55 px and bottom ~50 px; a logo is 35 px in radius). Nov 19: Iowa sat on DEFENSE FIRST.
    dpp = (max(ys) - min(ys)) / (H - T0 - B0 - 200) or .01
    x0, x1, y0, y1 = min(xs) - padx, max(xs) + padx, min(ys) - 100 * dpp, max(ys) + 100 * dpp
    if not ticks and any(len(f"{v + 0:g}") > 3 for v in _ticks(y0, y1)):
        L0 += 34           # Dec 29 (Jarvis): labels like "17.5" ran into the axis title
    X = lambda v: L0 + ((x1 - v) if flip_x else (v - x0)) / (x1 - x0) * (W - L0 - R0)
    Y = lambda v: T0 + ((v - y0) if flip_y else (y1 - v)) / (y1 - y0) * (H - T0 - B0)   # flip_y: low values on top
    ax, ay = X(avg[0]), Y(avg[1])
    g = [f'<rect x="{ax:.0f}" y="{T0}" width="{W - R0 - ax:.0f}" height="{ay - T0:.0f}" fill="#16A34A" opacity=".09"/>',
         f'<rect x="{L0}" y="{ay:.0f}" width="{ax - L0:.0f}" height="{H - B0 - ay:.0f}" fill="#DC2626" opacity=".08"/>']
    tx_ = [(tf(v), v) for v in ticks if x0 <= tf(v) <= x1] if ticks else [(v, v) for v in _ticks(x0, x1)]
    ty_ = [(tf(v), v) for v in ticks if y0 <= tf(v) <= y1] if ticks else [(v, v) for v in _ticks(y0, y1)]
    for v, lab in tx_:
        g.append(f'<line x1="{X(v):.0f}" y1="{T0}" x2="{X(v):.0f}" y2="{H - B0}" stroke="#E5E7EB" stroke-width="2"/>'
                 f'<text x="{X(v):.0f}" y="{H - B0 + 40}" text-anchor="middle" font-size="28" font-weight="800" fill="#6B7280">{lab + 0:g}</text>')
    for v, lab in ty_:
        g.append(f'<line x1="{L0}" y1="{Y(v):.0f}" x2="{W - R0}" y2="{Y(v):.0f}" stroke="#E5E7EB" stroke-width="2"/>'
                 f'<text x="{L0 - 14}" y="{Y(v) + 10:.0f}" text-anchor="end" font-size="28" font-weight="800" fill="#6B7280">{lab + 0:g}</text>')
    g.append(f'<rect x="{L0}" y="{T0}" width="{W - L0 - R0}" height="{H - T0 - B0}" fill="none" stroke="#1F2937" stroke-width="4"/>')
    g.append(f'<line x1="{ax:.0f}" y1="{T0}" x2="{ax:.0f}" y2="{H - B0}" stroke="#1F2937" stroke-width="3" stroke-dasharray="12 10" opacity=".5"/>'
             f'<line x1="{L0}" y1="{ay:.0f}" x2="{W - R0}" y2="{ay:.0f}" stroke="#1F2937" stroke-width="3" stroke-dasharray="12 10" opacity=".5"/>')
    qc = ("#15803D", "#6B7280", "#6B7280", "#DC2626")
    if focus:
        bx = {"tr": (ax, T0, W - R0 - ax, ay - T0), "tl": (L0, T0, ax - L0, ay - T0),
              "br": (ax, ay, W - R0 - ax, H - B0 - ay), "bl": (L0, ay, ax - L0, H - B0 - ay)}[focus]
        g[0:2] = ['<rect x="{:.0f}" y="{:.0f}" width="{:.0f}" height="{:.0f}" fill="#FDE047" opacity=".32"/>'.format(*bx)]
        qc = tuple("#DC2626" if c == focus else "#6B7280" for c in ("tr", "tl", "br", "bl"))
    for (tx, ty, anchor), text, col in zip(((W - R0 - 16, T0 + 44, "end"), (L0 + 16, T0 + 44, "start"),
                                            (W - R0 - 16, H - B0 - 20, "end"), (L0 + 16, H - B0 - 20, "start")), quads, qc):
        g.append(f'<text x="{tx}" y="{ty}" text-anchor="{anchor}" font-family="Baloo 2" font-size="34" font-weight="800" '
                 f'fill="{col}">{escape(text)}</text>')
    g.append(f'<text x="{(L0 + W - R0) / 2:.0f}" y="{H - 8}" text-anchor="middle" font-size="32" font-weight="800" fill="#1F2937">{escape(xlab)}</text>'
             f'<text transform="translate(30 {(T0 + H - B0) / 2:.0f}) rotate(-90)" text-anchor="middle" font-size="32" font-weight="800" '
             f'fill="#1F2937">{escape(ylab)}</text>')
    cx, cy = (L0 + W - R0) / 2, (T0 + H - B0) / 2
    n = len(points)
    pts = sorted(points, key=lambda q: q["abbr"])
    rx, ry = [X(q["x"]) for q in pts], [Y(q["y"]) for q in pts]
    fx, fy = _spread(rx, ry, lines=(ax, ay))
    crossed = [q["abbr"] for q, a, b, c, d in zip(pts, rx, fx, ry, fy) if (a >= ax) != (b >= ax) or (c >= ay) != (d >= ay)]
    if crossed:            # a logo on the wrong side of an average line is a wrong chart: never publish it
        raise ValueError(f"scatter: logos drawn on the wrong side of an average line: {crossed}")
    for i, q in enumerate(pts):
        d = i / n * .45
        k = max(0.0, min(1.0, (p - d) / .55))
        e = 1 - (1 - k) ** 3
        px, py = cx + (fx[i] - cx) * e, cy + (fy[i] - cy) * e
        op = min(1, k * 1.8) * (.38 if q.get("dim") else 1)
        if q.get("logo"):
            dot = (f'<circle cx="{px:.1f}" cy="{py:.1f}" r="35" fill="#fff" stroke="#1F2937" stroke-width="3"/>'
                   f'<image href="{q["logo"]}" x="{px - 27:.1f}" y="{py - 27:.1f}" width="54" height="54"/>')
        else:
            dot = (f'<circle cx="{px:.1f}" cy="{py:.1f}" r="35" fill="{q.get("color", "#3B82F6")}" stroke="#1F2937" stroke-width="3"/>'
                   f'<text x="{px:.1f}" y="{py + 9:.1f}" text-anchor="middle" font-family="Baloo 2" font-size="26" font-weight="800" fill="#fff">{escape(q["abbr"])}</text>')
        g.append(f'<g opacity="{op:.2f}">{dot}</g>')
    t = escape(title).replace("{hl}", f"<em>{escape(highlight)}</em>")
    body = f'''<div class="t" style="--hl:{hl_color};font-size:92px;text-wrap:balance">{t}</div><div class="s">{escape(subtitle)}</div>
<div style="flex:1;display:flex;align-items:center;justify-content:center;margin-top:18px;min-height:0">
<svg viewBox="0 0 {W} {H}" style="width:100%;height:100%" font-family="Nunito, Arial, sans-serif">{"".join(g)}</svg></div>'''
    return _page(body, tall, source)


LCSS = """<style>.lad{flex:1;display:flex;flex-direction:column;justify-content:center;gap:12px;margin-top:26px;min-height:0}
.lr{display:flex;align-items:center;gap:18px;height:96px;background:#fff;border-radius:20px;padding:0 22px 0 14px;
    box-shadow:0 4px 0 rgba(0,0,0,.06)}
.lk{width:74px;flex:none;font-family:"Baloo 2";font-weight:800;font-size:56px;text-align:center;line-height:1}
.ll{width:84px;height:84px;flex:none;border-radius:50%;background:#fff;border:4px solid #1F2937;display:flex;
    align-items:center;justify-content:center;overflow:hidden}
.ln{flex:1;font-weight:800;font-size:40px;white-space:nowrap;overflow:hidden;min-width:0}
.lt{font-family:"Baloo 2";font-weight:800;font-size:26px;color:#1F2937;background:#FDE047;border-radius:999px;padding:4px 16px;
    letter-spacing:1px}
.lrec{font-family:"Baloo 2";font-weight:800;font-size:44px;min-width:96px;text-align:right}</style>"""


def ladder(title, highlight, subtitle, rows, source, tall=True, hl_color="#F97316", reveal=None, tease=None):
    """Rankings ladder, #1 on top: rank, logo, name, an optional tag (e.g. UNBEATEN), record.
    rows: [dict(rank, logo, name, record, tag, color)]. reveal works like bars() for countdown Reels."""
    out = []
    n = len(rows)
    for k, r in enumerate(rows):
        p = 1.0 if reveal is None else reveal[k]
        tint = ramp(k, n, ("#16A34A", "#2563EB", "#7C3AED"))
        if p <= 0:
            out.append(f'<div class="lr" style="background:#F3F4F6;box-shadow:none"><div class="lk" style="color:#9CA3AF">{r["rank"]}</div>'
                       f'{_qm(84)}<div class="ln" style="color:#9CA3AF">?</div></div>')
            continue
        op = min(1.0, p * 1.4)
        logo = (f'<img src="{r["logo"]}" style="width:80%;height:80%;object-fit:contain">' if r.get("logo") else
                f'<span style="font-family:\'Baloo 2\';font-weight:800;font-size:26px">{escape(r["name"][:4].upper())}</span>')
        tag = (f'<div class="lt" style="background:{r.get("tag_bg", "#FDE047")};color:{r.get("tag_fg", "#1F2937")}">'
               f'{escape(r["tag"])}</div>' if r.get("tag") else "")
        out.append(f'<div class="lr" style="opacity:{op:.2f};box-shadow:inset 10px 0 0 {tint},0 4px 0 rgba(0,0,0,.06);'
                   f'transform:translateX({(1 - p) * 60:.0f}px)"><div class="lk" style="color:{tint}">{r["rank"]}</div>'
                   f'<div class="ll">{logo}</div><div class="ln">{escape(r["name"])}</div>{tag}'
                   f'<div class="lrec">{escape(r["record"])}</div></div>')
    t = escape(title).replace("{hl}", f"<em>{escape(highlight)}</em>").replace("\n", "<br>")
    pill = (f'<div class="tease">{escape(tease)}</div>' if tease else
            '<div class="tease" style="visibility:hidden">&nbsp;</div>' if reveal is not None else "")
    body = f'''{LCSS}{pill}<div class="t" style="--hl:{hl_color}">{t}</div><div class="s">{escape(subtitle)}</div>
<div class="lad">{"".join(out)}</div>'''
    return _page(body, tall, source)


# ---- Nov 20 (owner: "each playoff game day, a head-to-head card"; "Selection Sunday, huge"): playoff cards ----
HCSS = """<style>
.hh{flex:1;display:flex;flex-direction:column;justify-content:center;gap:14px;margin-top:18px;min-height:0}
.hteams{display:flex;align-items:flex-start;justify-content:space-between;gap:10px;margin-bottom:8px}
.hteam{flex:1;display:flex;flex-direction:column;align-items:center;min-width:0}
.hlogo{width:250px;height:250px;display:flex;align-items:center;justify-content:center}
.hlogo img,.mlogo img{filter:drop-shadow(0 6px 8px rgba(0,0,0,.20))}
.hname{font-family:"Baloo 2";font-weight:800;font-size:46px;line-height:1;margin-top:14px;text-align:center;white-space:nowrap}
.hsub{font-size:28px;font-weight:800;color:#6B7280;margin-top:6px;white-space:nowrap}
.htag{font-family:"Baloo 2";font-weight:800;font-size:30px;border-radius:999px;padding:2px 22px;margin-top:10px;letter-spacing:1px}
.hvs{font-family:"Baloo 2";font-weight:800;font-size:64px;color:#9CA3AF;align-self:center;margin-top:-80px}
.hrow{display:grid;grid-template-columns:1fr 240px 1fr;align-items:center;gap:12px;height:98px}
.hv{height:100%;border-radius:20px;display:flex;flex-direction:column;align-items:center;justify-content:center;background:#fff;
    box-shadow:0 4px 0 rgba(0,0,0,.06);font-family:"Baloo 2";font-weight:800;font-size:50px;line-height:1}
.hv small{font-family:Nunito;font-size:22px;font-weight:800;color:#6B7280;margin-top:4px}
.hv.win{background:#16A34A;color:#fff}
.hv.win small{color:#DCFCE7}
.hl{text-align:center;font-weight:800;font-size:28px;color:#1F2937;line-height:1.05}
.htally{align-self:center;margin-top:14px;color:#fff;font-family:"Baloo 2";font-weight:800;font-size:44px;padding:8px 36px;
        border-radius:999px;white-space:nowrap}
.mg{background:#fff;border-radius:24px;box-shadow:0 4px 0 rgba(0,0,0,.06);padding:16px 18px 14px;display:flex;flex-direction:column;gap:10px}
.mrow{display:grid;grid-template-columns:1fr 70px 1fr;align-items:center}
.mt{display:flex;align-items:center;gap:14px;min-width:0}
.mt.r{flex-direction:row-reverse;text-align:right}
.ms{font-family:"Baloo 2";font-weight:800;font-size:40px;color:#9CA3AF;width:44px;text-align:center;flex:none}
.mlogo{width:112px;height:112px;flex:none;display:flex;align-items:center;justify-content:center}
.mn{font-weight:800;font-size:34px;line-height:1.05;white-space:nowrap;overflow:hidden;min-width:0}
.mn small{display:block;font-size:24px;color:#6B7280}
.mv{text-align:center;font-family:"Baloo 2";font-weight:800;font-size:36px;color:#9CA3AF}
.mtag{align-self:center;font-family:"Baloo 2";font-weight:800;font-size:28px;border-radius:999px;padding:2px 22px;letter-spacing:1px}
.byes{display:flex;align-items:center;justify-content:center;gap:18px;margin-top:6px}
.byes b{font-family:"Baloo 2";font-weight:800;font-size:34px;color:#6B7280;margin-right:6px}
</style>"""


def _logo(src, name, px, fill=80):
    """Nov 20 (owner): head-to-head and bracket logos are bigger with no circle (fill=100); the scatter keeps circles."""
    return (f'<img src="{src}" style="width:{fill}%;height:{fill}%;object-fit:contain">' if src else
            f'<span style="font-family:\'Baloo 2\';font-weight:800;font-size:{px // 4}px">{escape(name[:4].upper())}</span>')


def _title(title, highlight, size=104, width=930):
    """Title HTML with the highlight, shrunk so the longest line fits (Baloo 2 averages ~0.5 em per character)."""
    lines = title.replace("{hl}", highlight).split("\n")
    fs = min(size, int(width / (0.5 * max(len(x) for x in lines))))
    return fs, escape(title).replace("{hl}", f"<em>{escape(highlight)}</em>").replace("\n", "<br>")


def ladder(title, highlight, subtitle, rows, source, p=1.0, hl_color="#DC2626", unit="", per_line=8, note="", chips=None, colors=None,
           follow=None):
    """Every team as a logo, in rows by one simple count (Jan 1: the Pro Bowl version held people 12.8 seconds and reached 16K in a
    day, while dense boards and scatters were skipped; owner: "Yes, rebuild it").
    rows: [(count, [dict(logo, name, rec, hit)])], best row first. hit = a headline team: boxed, first in its row, row shaded.
    A row with more than per_line teams wraps: headline teams on their own line when that fits. note: one small line under the rows,
    for a team people would expect in the headline. chips: (label, [short phrases]) spelled out above the rows. colors: {count: color}."""
    laid = []
    for n, teams in rows:
        hit, rest = [t for t in teams if t["hit"]], [t for t in teams if not t["hit"]]
        if len(teams) <= per_line:
            lines = [hit + rest]
        elif hit and max(len(hit), len(rest)) <= per_line:
            lines = [hit, rest]
        else:
            k = -(-len(teams) // per_line)
            size = -(-len(teams) // k)
            lines = [(hit + rest)[i:i + size] for i in range(0, len(teams), size)]
        laid.append((n, lines, bool(hit)))
    total = sum(len(lines) for _, lines, _ in laid)
    w = min(118, 816 // max(len(x) for _, lines, _ in laid for x in lines) - 2)
    px = min(w - 18, int(895 / total) - 49 if chips else int((940 if note else 980) / total) - 62)
    css = f"""<style>.ld{{flex:1;display:flex;flex-direction:column;gap:11px;margin-top:22px;min-height:0}}
.lr{{display:flex;align-items:center;background:#fff;border-radius:20px;box-shadow:0 3px 0 rgba(0,0,0,.06);min-height:0}}
.lr .n{{width:128px;text-align:center;font-family:"Baloo 2";font-weight:800;font-size:76px;line-height:.85}}
.lr .u{{font-family:Nunito;font-size:23px;font-weight:800;letter-spacing:1px;color:#6B7280;margin-top:4px}}
.ll{{display:flex;gap:2px}}.ll .c{{width:{w}px;text-align:center;border-radius:16px;padding:6px 0 5px}}
.ll .g{{height:{px}px;display:flex;align-items:center;justify-content:center}}.ll .r{{font-weight:800;font-size:27px;line-height:1.15;color:#4B5563}}
.ll .hit{{outline:5px solid var(--hl);outline-offset:-3px;background:#fff}}.ll .hit .r{{color:var(--hl)}}</style>"""
    out = []
    for i, (n, lines, hot) in enumerate(laid):
        op = max(0.0, min(1.0, (p - i / len(laid) * .65) / .35))
        body = "".join('<div class="ll">' + "".join(
            f'<div class="c{" hit" if t["hit"] else ""}"><div class="g">{_logo(t["logo"], t["name"], px, 100)}</div>'
            f'<div class="r">{escape(t["rec"])}</div></div>' for t in line) + "</div>" for line in lines)
        u = f'<div class="u">{escape(unit if n != 1 else unit.rstrip("S"))}</div>' if unit else ""
        out.append(f'<div class="lr" style="flex:{len(lines)};{"background:#FEF3C7;" if hot else ""}"><div class="n" style="color:{(colors or {}).get(n) or (hl_color if hot else "#1F2937")}">{n}{u}</div>'
                   f'<div style="display:flex;flex-direction:column;gap:6px;opacity:{op:.2f}">{body}</div></div>')
    fs, t = _title(title, highlight, size=96)
    foot = f'<div style="text-align:center;font-size:26px;font-weight:800;color:#4B5563;margin-top:14px">{escape(note)}</div>' if note else ""
    chip = ('<div style="margin-top:16px;text-align:center"><div style="font-family:\'Baloo 2\';font-weight:800;font-size:28px;letter-spacing:1px;'
            f'line-height:1;color:#1F2937">{escape(chips[0])}</div><div style="display:flex;justify-content:center;gap:8px;margin-top:10px">' + "".join(
                f'<div style="background:#1F2937;color:#fff;font-weight:800;font-size:24px;border-radius:999px;padding:5px 15px;white-space:nowrap">{escape(c)}</div>'
                for c in chips[1]) + "</div></div>") if chips else ""
    return _page(f'''{css}<div style="--hl:{hl_color};display:flex;flex-direction:column;flex:1;min-height:0"><div class="t" style="font-size:{fs}px">{t}</div>
<div class="s" style="color:#1F2937">{escape(subtitle)}</div>{chip}<div class="ld">{"".join(out)}</div>{foot}</div>''', True, source, follow)


def h2h(title, highlight, subtitle, left, right, rows, tally, source, tall=True, p=1.0, hl_color="#16A34A",
        tally_bg="#1F2937"):
    """Head-to-head card. left/right: dict(logo, name, sub, tag, tag_bg, tag_fg).
    rows: [dict(label, l, r, lsub, rsub, win)] with win 'l', 'r' or None (tie). The better side of each row turns green;
    rows light up one by one as p goes 0 -> 1 and the tally lands last."""
    def team(t):
        tag = (f'<div class="htag" style="background:{t.get("tag_bg", "#FDE047")};color:{t.get("tag_fg", "#1F2937")}">'
               f'{escape(t["tag"])}</div>' if t.get("tag") else "")
        return (f'<div class="hteam"><div class="hlogo">{_logo(t.get("logo"), t["name"], 250, 100)}</div>'
                f'<div class="hname">{escape(t["name"])}</div><div class="hsub">{escape(t.get("sub", ""))}</div>{tag}</div>')
    n = len(rows)
    out = [f'<div class="hteams">{team(left)}<div class="hvs">VS</div>{team(right)}</div>']
    for k, r in enumerate(rows):
        d = 0.15 + 0.7 * k / max(n, 1)
        op = max(0.0, min(1.0, (p - d) / 0.12))
        lit = op >= 1
        def cell(side, r=r, lit=lit):
            sub = r.get(side + "sub") or ""
            small = f"<small>{escape(sub)}</small>" if sub else ""
            win = " win" if lit and r["win"] == side else ""
            return f'<div class="hv{win}">{escape(r[side])}{small}</div>'
        out.append(f'<div class="hrow" style="opacity:{op:.2f}">{cell("l")}<div class="hl">{escape(r["label"])}</div>{cell("r")}</div>')
    if tally:
        out.append(f'<div class="htally" style="background:{tally_bg};opacity:{1 if p >= 0.97 else 0}">{escape(tally)}</div>')
    fs, t = _title(title, highlight)
    body = f'''{HCSS}<div class="t" style="--hl:{hl_color};font-size:{fs}px">{t}</div><div class="s">{escape(subtitle)}</div>
<div class="hh">{"".join(out)}</div>'''
    return _page(body, tall, source)


def matchups(title, highlight, subtitle, games, byes, source, tall=True, p=1.0, hl_color="#DC2626"):
    """First-round board. games: [dict(l=dict(seed, logo, name, line), r=..., tag, tag_bg, tag_fg)];
    byes: [dict(seed, logo, name)]. Games slide in one after another."""
    out = []
    for k, g in enumerate(games):
        d = 0.1 + 0.6 * k / max(len(games), 1)
        q = max(0.0, min(1.0, (p - d) / 0.2))
        side = lambda t, cls: (f'<div class="mt{cls}"><div class="ms">{t["seed"]}</div><div class="mlogo">{_logo(t.get("logo"), t["name"], 112, 100)}</div>'
                               f'<div class="mn">{escape(t["name"])}<small>{escape(t.get("line", ""))}</small></div></div>')
        tag = (f'<div class="mtag" style="background:{g.get("tag_bg", "#F3F4F6")};color:{g.get("tag_fg", "#1F2937")}">'
               f'{escape(g["tag"])}</div>' if g.get("tag") else "")
        out.append(f'<div class="mg" style="opacity:{q:.2f};transform:translateX({(1 - q) * 80:.0f}px)">'
                   f'<div class="mrow">{side(g["l"], "")}<div class="mv">vs</div>{side(g["r"], " r")}</div>{tag}</div>')
    if byes:
        out.append('<div class="byes"><b>BYES</b>' + "".join(
            f'<div class="mt"><div class="ms" style="width:auto">{b["seed"]}</div><div class="mlogo" style="width:92px;height:92px">'
            f'{_logo(b.get("logo"), b["name"], 92, 100)}</div></div>' for b in byes) + "</div>")
    fs, t = _title(title, highlight)
    body = f'''{HCSS}<div class="t" style="--hl:{hl_color};font-size:{fs}px">{t}</div><div class="s">{escape(subtitle)}</div>
<div class="hh" style="gap:16px">{"".join(out)}</div>'''
    return _page(body, tall, source)
