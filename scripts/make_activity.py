"""Draw assets/activity.svg from the public GitHub contribution calendar (stdlib only)."""
import collections, datetime, pathlib, re, urllib.request

USER = "Tahmasebimh"
html = urllib.request.urlopen(f"https://github.com/users/{USER}/contributions", timeout=30).read().decode()
dates = dict((i, d) for d, i in re.findall(r'data-date="([\d-]+)"[^>]*id="([^"]+)"', html))
months = collections.OrderedDict((d[:7], 0) for d in sorted(dates.values()))
for cell, text in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', html):
    found = re.match(r"([\d,]+) contribution", text)
    if found and cell in dates:
        months[dates[cell][:7]] += int(found.group(1).replace(",", ""))
data = list(months.items())[-12:]
total = sum(months.values())
if not total:
    raise SystemExit("No contributions parsed; keeping the old chart.")

running, values = 0, []
for _, v in data:
    running += v
    values.append(running)
points = [(40 + n * 71, 225 - 160 * v / running) for n, v in enumerate(values)]
line = " ".join(f"{x:.0f},{y:.0f}" for x, y in points)
labels = "".join(
    f'<text x="{x:.0f}" y="248" class="m">{datetime.date.fromisoformat(m + "-01"):%b}</text>'
    for (x, _), (m, _v) in zip(points, data))

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="860" height="265" viewBox="0 0 860 265" role="img" aria-label="GitHub contributions, running total over the last year">
<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#22d3ee" stop-opacity=".7"/><stop offset="1" stop-color="#7c3aed" stop-opacity=".05"/></linearGradient></defs>
<style>text{{font-family:-apple-system,Segoe UI,Helvetica,Arial,sans-serif;fill:#e6edf3}}.m{{font-size:12px;text-anchor:middle;fill:#8b949e}}</style>
<rect width="860" height="265" rx="14" fill="#0d1117"/>
<text x="30" y="36" font-size="17" font-weight="600">{total:,} contributions in the last year</text>
<polygon points="40,225 {line} {points[-1][0]:.0f},225" fill="url(#g)"/>
<polyline points="{line}" fill="none" stroke="#22d3ee" stroke-width="3" stroke-linejoin="round" stroke-dasharray="1600" stroke-dashoffset="0"><animate attributeName="stroke-dashoffset" from="1600" to="0" dur="2s"/></polyline>
{labels}
</svg>'''
pathlib.Path(__file__).resolve().parent.parent.joinpath("assets/activity.svg").write_text(svg)
print(total, data)
