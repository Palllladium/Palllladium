"""Render the last 52 full Sunday–Saturday weeks from GitHub GraphQL or local JSON."""
import datetime as dt
import json, os, sys, urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / 'assets'

def calendar():
    if len(sys.argv) > 1:
        return json.loads(Path(sys.argv[1]).read_text())
    query = '''{user(login:"Palllladium"){contributionsCollection{
      contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'''
    req = urllib.request.Request('https://api.github.com/graphql', json.dumps({'query':query}).encode(),
        {'Authorization':'Bearer '+os.environ['GH_TOKEN'], 'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=30) as f:
        weeks = json.load(f)['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
    return {day['date']:day['contributionCount'] for week in weeks for day in week['contributionDays']}

def render(days):
    last = dt.date.fromisoformat(max(days))
    end = last - dt.timedelta(days=(last.weekday()-5)%7)
    dates = [end-dt.timedelta(days=i) for i in reversed(range(364))]
    counts = [days[d.isoformat()] for d in dates]
    weeks = [sum(counts[i:i+7]) for i in range(0,364,7)]
    import math
    peak = max(weeks)
    label = f'{sum(weeks)} contributions · {sum(n>0 for n in counts)} active days'
    print(dates[0],end,label)
    def x(i): return 12+876*i/51
    def point(i,j):
        h = 88*weeks[i]/max(1,peak)*math.exp(-(j-1)**2/52)
        return f'{x(i):.1f},{137+3.4*j-h:.1f}'
    def line(coords, color, opacity, title=''):
        # Same vertex count in both paths lets the browser morph a flat grid.
        flat = 'M' + ' '.join(f'{x(i):.1f},{137+3.4*j:.1f}' for i,j in coords)
        final = 'M' + ' '.join(point(i,j) for i,j in coords)
        return (f'<path d="{final}" style="--flat:path(\'{flat}\')" '
                f'stroke="{color}" opacity="{opacity}">{title}</path>')

    for theme,muted,blue,accent in [('dark','#9aaaba','#70a7ff','#64e7cd'),('light','#536779','#386cc2','#007969')]:
        s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 9 900 219" font-family="Arial,sans-serif" font-size="14" fill="{muted}">',
             f'<g class="summary"><text x="0" y="22">{label}</text><text x="900" y="22" text-anchor="end">52 weeks · peak {peak}</text></g>']
        s.append("""<style>
@media (max-width: 600px) { text { font-size: 19px; } .summary { transform: translateY(4px); } }
@media (max-width: 400px) { text { font-size: 23px; } .summary { transform: translateY(7px); } }
@media (prefers-reduced-motion:no-preference) {
  @supports (d:path('M0 0L1 1')) {
    .mesh path { animation: rise 1.8s cubic-bezier(.33,0,.2,1) both; }
    @keyframes rise { 0%, 12% { d:var(--flat); } }
  }
}
</style><g class="mesh" fill="none" stroke-linejoin="round">""")
        for j in range(13):
            s.append(line([(i,j) for i in range(52)], accent, '.8'))
        for i in range(52):
            title = f'<title>Week of {dates[i*7]:%d %b %Y}: {weeks[i]}</title>'
            s.append(line([(i,j) for j in range(13)], blue, '.6', title))
        s.append('</g>')
        s.append(f'<path d="M12 188H888" stroke="{muted}" opacity=".6"/>')
        for i in [0,13,26,39,51]:
            anchor = 'start' if i==0 else 'end' if i==51 else 'middle'
            fmt = '%d %b %Y' if i in (0,51) else '%d %b'
            s.append(f'<path d="M{x(i):.1f} 188v7" stroke="{muted}"/><text x="{x(i):.1f}" y="218" text-anchor="{anchor}">{dates[i*7]:{fmt}}</text>')
        (OUT/f'weeks-{theme}.svg').write_text('\n'.join(s+['</svg>']))

if __name__ == '__main__':
    render(calendar())
