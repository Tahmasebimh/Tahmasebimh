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
step = 764 / max(len(values) - 1, 1)
points = [(48 + n * step, 318 - 176 * v / running) for n, v in enumerate(values)]
line = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
grid = "".join(f'<path d="M48 {y}H812" stroke="#2b303d" stroke-dasharray="2 6"/>' for y in (142, 230))
labels = "".join(
    f'<text x="{x:.0f}" y="352" class="am">{datetime.date.fromisoformat(m + "-01"):%b}</text>'
    for (x, _), (m, _v) in zip(points, data))
end_x, end_y = points[-1]

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="860" height="375" viewBox="0 0 860 375" class="act" role="img" aria-label="GitHub contributions, running total over the last year">
<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c6f36b" stop-opacity=".34"/><stop offset="1" stop-color="#c6f36b" stop-opacity="0"/></linearGradient></defs>
<style>.act text{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif}}.am{{font-size:18px;text-anchor:middle;fill:#aab0be}}.al{{stroke-dasharray:100;animation:ad 2s ease-out}}@keyframes ad{{from{{stroke-dashoffset:100}}to{{stroke-dashoffset:0}}}}@media (prefers-reduced-motion:reduce){{.al{{animation:none}}}}</style>
<rect width="860" height="375" rx="24" fill="#0e1015"/>
<text x="36" y="78" font-size="54" font-weight="800" letter-spacing="-1" fill="#c6f36b">{total:,}</text>
<text x="38" y="112" font-size="22" fill="#aab0be">contributions in the last year</text>
{grid}
<path d="M48 318H812" stroke="#2b303d" stroke-width="1.5"/>
<polygon points="48,318 {line} {end_x:.1f},318" fill="url(#g)"/>
<polyline class="al" pathLength="100" points="{line}" fill="none" stroke="#c6f36b" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>
<circle cx="{end_x:.1f}" cy="{end_y:.1f}" r="14" fill="#c6f36b" fill-opacity=".2"/><circle cx="{end_x:.1f}" cy="{end_y:.1f}" r="6" fill="#c6f36b"/>
{labels}
</svg>'''
pathlib.Path(__file__).resolve().parent.parent.joinpath("assets/activity.svg").write_text(svg)
print(total, data)
