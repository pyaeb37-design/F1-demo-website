"""
Simple generator to create driver and team pages from JSON data files.
Run: python scripts/generate_site.py
This will regenerate files under drivers/ and teams/ and the drivers index.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / 'data'
DRIVERS_JSON = DATA_DIR / 'drivers.json'
TEAMS_JSON = DATA_DIR / 'teams.json'
DRIVERS_DIR = ROOT / 'drivers'
TEAMS_DIR = ROOT / 'teams'

TEMPLATE_DRIVER = '''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{name} — Driver Profile</title>
  <link rel="stylesheet" href="../style.css">
</head>
<body>
  <header class="site-header"><div class="container header-inner"><a class="brand" href="../Index.html">F1<span class="dot">.</span></a></div></header>
  <main class="container" style="padding:2rem 0">
    <a class="btn" href="../drivers.html">← Back to Drivers</a>
    <section style="margin-top:1rem">
      <div style="display:flex;gap:1.25rem;align-items:flex-start;flex-wrap:wrap">
        <img src="{image}" alt="{name}" style="width:320px;max-width:100%;border-radius:8px;border:1px solid rgba(255,255,255,0.03)" />
        <div style="flex:1;min-width:220px">
          <h1>{name}</h1>
          <p class="lead">Team: <a href="../teams/{team}.html">{team_name}</a> | Nationality: {nationality}</p>
          <h3>Career highlights</h3>
          <ul>
            <li>Wins: {wins}</li>
            <li>Pole positions: {poles}</li>
            <li>Podiums: {podiums}</li>
            <li>Championships: {championships}</li>
            <li>Races: {races}</li>
          </ul>
        </div>
      </div>
      <section style="margin-top:1rem">
        <h3>Notes</h3>
        <p>{bio}</p>
      </section>
    </section>
  </main>
  <footer class="site-footer"><div class="container footer-inner"><p>© <span id="year"></span> F1 Theme Demo</p></div></footer>
  <script>document.getElementById('year').textContent=new Date().getFullYear();</script>
</body>
</html>'''

TEMPLATE_TEAM = '''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{name} — Team Profile</title>
  <link rel="stylesheet" href="../style.css">
</head>
<body>
  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="../Index.html">F1<span class="dot">.</span></a>
      <nav class="site-nav">
        <ul>
          <li><a href="../Index.html">Home</a></li>
          <li><a href="../drivers.html">Drivers</a></li>
          <li><a href="../calendar.html">Calendar</a></li>
          <li><a href="../about.html">About</a></li>
        </ul>
      </nav>
    </div>
  </header>

  <main class="container" style="padding:2rem 0">
    <a class="btn" href="../Index.html">← Back to Home</a>

    <section style="margin-top:1rem;display:grid;grid-template-columns:260px 1fr;gap:1.25rem;align-items:start">
      <div>
        <img src="{logo}" alt="{name} logo" style="width:240px;border-radius:8px;border:1px solid rgba(255,255,255,0.03)" />
      </div>

      <div>
        <h1>{name}</h1>
        <p class="lead">Base: {base} · Team principal: {principal} · Founded: {founded}</p>

        <h3>Summary</h3>
        <p>{summary}</p>

        <h3>Season stats (all-time)</h3>
        <ul>
          <li>Championships: {championships}</li>
          <li>Race wins: {wins}</li>
          <li>Pole positions: {poles}</li>
          <li>Podiums: {podiums}</li>
          <li>Constructors' points (approx): {points}</li>
        </ul>

        <h3>Current lineup</h3>
        {drivers_html}

        <h3>Notable former drivers</h3>
        <p>{former}</p>

        <h3>Notes</h3>
        <p>{notes}</p>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="container footer-inner">
      <p>© <span id="year"></span> F1 Theme Demo — {name}</p>
    </div>
  </footer>

  <script>document.getElementById('year').textContent=new Date().getFullYear();</script>
</body>
</html>'''


def load_json(path):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def main():
    drivers = load_json(DRIVERS_JSON)
    teams = load_json(TEAMS_JSON)

    # index of teams by id
    team_map = {t['id']: t for t in teams}
    driver_map = {d['id']: d for d in drivers}

    # Ensure output dirs exist
    DRIVERS_DIR.mkdir(parents=True, exist_ok=True)
    TEAMS_DIR.mkdir(parents=True, exist_ok=True)

    # Generate individual driver pages
    for d in drivers:
        team = team_map.get(d['team'], {})
        team_name = team.get('name', 'Unknown')
        html = TEMPLATE_DRIVER.format(
            name=d['name'],
            image=d.get('image','assets/driver-placeholder.svg'),
            team=d['team'],
            team_name=team_name,
            nationality=d.get('nationality',''),
            wins=d.get('wins',0),
            poles=d.get('poles',0),
            podiums=d.get('podiums',0),
            championships=d.get('championships',0),
            races=d.get('races',0),
            bio=d.get('bio','')
        )
        out = DRIVERS_DIR / f"{d['id']}.html"
        out.write_text(html, encoding='utf-8')
        print('Wrote', out)

    # Generate individual team pages
    for t in teams:
        drivers_html = ''
        if t.get('drivers'):
            drivers_html = '<ul>\n'
            for did in t['drivers']:
                dr = driver_map.get(did)
                if dr:
                    drivers_html += f'<li><a href="../drivers/{dr["id"]}.html">{dr["name"]}</a> — {dr.get("wins",0)} wins</li>\n'
            drivers_html += '</ul>\n'
        else:
            drivers_html = '<p style="color:var(--muted)">No full-time race drivers assigned in this demo.</p>'

        html = TEMPLATE_TEAM.format(
            name=t['name'],
            logo=t.get('logo','assets/team-01.svg'),
            base=t.get('base',''),
            principal=t.get('principal',''),
            founded=t.get('founded',''),
            summary=t.get('summary', 'Team profile.'),
            championships=t.get('championships',0),
            wins=t.get('wins',0),
            poles=t.get('poles',0),
            podiums=t.get('podiums',0),
            points=t.get('points',0),
            drivers_html=drivers_html,
            former=t.get('former',''),
            notes=t.get('notes','')
        )
        out = TEAMS_DIR / f"{t['id']}.html"
        out.write_text(html, encoding='utf-8')
        print('Wrote', out)

    # Generate drivers index page
    drivers_list_html = ''
    for d in drivers:
        drivers_list_html += f'<article class="card"><a href="drivers/{d["id"]}.html"><img src="{d.get("image","assets/driver-placeholder.svg")}" alt="{d["name"]}" /><h3>{d["name"]}</h3><p style="color:var(--muted)">Team: {team_map.get(d["team"],{}).get("name","")}</p></a></article>\n'

    drivers_index = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>Drivers — F1 Theme</title>
  <link href="https://fonts.googleapis.com/css2?family=Roboto+Condensed:wght@300;400;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <header class="site-header">
    <div class="container header-inner">
      <a class="brand" href="Index.html">F1<span class="dot">.</span></a>
      <nav class="site-nav">
        <ul>
          <li><a href="Index.html">Home</a></li>
          <li><a href="Index.html#teams">Teams</a></li>
          <li><a href="drivers.html" aria-current="page">Drivers</a></li>
          <li><a href="calendar.html">Calendar</a></li>
          <li><a href="about.html">About</a></li>
        </ul>
      </nav>
    </div>
  </header>

  <main>
    <section class="section container">
      <h1>Drivers</h1>
      <p class="lead">Profiles for the full driver lineup. Click a card to see career stats, wins, pole positions and more.</p>

      <div class="grid" style="margin-top:1rem">
        {drivers_list_html}
      </div>

      <div style="margin-top:1.5rem">
        <a class="btn" href="Index.html">← Back to Home</a>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="container footer-inner">
      <p>© <span id="year"></span> F1 Theme Demo — Drivers</p>
    </div>
  </footer>

  <script>document.getElementById('year').textContent=new Date().getFullYear();</script>
</body>
</html>'''

    (ROOT / 'drivers.html').write_text(drivers_index, encoding='utf-8')
    print('Wrote drivers.html')

    print('Generation complete.')

if __name__ == '__main__':
    main()
