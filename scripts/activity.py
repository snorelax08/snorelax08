"""Draws assets/activity.svg from your public GitHub contribution calendar."""
import datetime as dt, json, re, sys, urllib.request

USER = 'snorelax08'

def fetch():
    req = urllib.request.Request(f'https://github.com/users/{USER}/contributions',
                                 headers={'User-Agent': 'profile-readme', 'X-Requested-With': 'XMLHttpRequest'})
    page = urllib.request.urlopen(req, timeout=30).read().decode()
    dates = {}
    for tag in re.findall(r'<td[^>]*data-date="[^>]*>', page):
        d = re.search(r'data-date="([\d-]+)"', tag).group(1)
        i = re.search(r'\sid="([^"]+)"', tag)
        if i: dates[i.group(1)] = d
    days = {}
    for target, text in re.findall(r'<tool-tip[^>]*\sfor="([^"]+)"[^>]*>([^<]*)</tool-tip>', page):
        if target in dates:
            m = re.match(r'\s*(\d+) contribution', text)
            days[dates[target]] = int(m.group(1)) if m else 0
    if len(days) < 300:
        sys.exit(f'Only parsed {len(days)} days; GitHub page format may have changed. Keeping the old graphic.')
    return days

THEMES = {'activity.svg': ('#0d1117', '#30363d', '#9da7b3', '#3fb950', ['#1c232c', '#14365c', '#1f5799', '#388bdd', '#79c0ff'])}

def draw(days, name):
    bg, line, dim, good, colors = THEMES[name]
    keys = sorted(days)
    first = dt.date.fromisoformat(keys[0])
    start = first - dt.timedelta(days=(first.weekday() + 1) % 7)
    cells, months, last = '', '', None
    for k in keys:
        d = dt.date.fromisoformat(k); n = days[k]
        week, row = divmod((d - start).days, 7)
        level = 0 if n == 0 else 1 if n <= 2 else 2 if n <= 5 else 3 if n <= 9 else 4
        x, y = 36 + week * 15.6, 118 + row * 15.6
        cells += f'<rect class="d" style="animation-delay:{week * .05:.2f}s" x="{x:.1f}" y="{y:.1f}" width="12" height="12" rx="3" fill="{colors[level]}"><title>{n} on {k}</title></rect>'
        if d.month != last and d.day <= 7:
            months += f'<text x="{x:.1f}" y="108" class="m">{d:%b}</text>'; last = d.month
    total = sum(days.values()); active = sum(1 for n in days.values() if n)
    recent = sum(n for k, n in days.items() if k >= str(dt.date.fromisoformat(keys[-1]) - dt.timedelta(days=29)))
    stats = ''
    for i, (v, label) in enumerate([(total, 'contributions, last 12 months'), (active, 'active days'), (recent, 'in the last 30 days')]):
        x = 36 + i * 290
        stats += f'<text x="{x}" y="50" class="v">{v}</text><text x="{x}" y="72" class="m">{label}</text>'
    updated = dt.date.fromisoformat(keys[-1])
    open('assets/' + name, 'w').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="252" viewBox="0 0 900 252" role="img" aria-label="{total} contributions in the last 12 months">'
        '<style>text{font-family:ui-monospace,Menlo,Consolas,monospace}'
        f'.v{{font-size:30px;font-weight:700;fill:{good}}}.m{{font-size:11px;fill:{dim}}}'
        '.d{animation:w 6s ease-in-out infinite}@keyframes w{0%,12%,100%{opacity:1}6%{opacity:.35}}@media(prefers-reduced-motion:reduce){.d{animation:none}}</style>'
        f'<rect x=".5" y=".5" width="899" height="251" rx="14" fill="{bg}" stroke="{line}"/>'
        f'{stats}{months}{cells}<text x="864" y="240" text-anchor="end" class="m">updated {updated:%d %b %Y}</text></svg>')

if __name__ == '__main__':
    days = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else fetch()
    for name in THEMES:
        draw(days, name)
