#!/usr/bin/env python3
"""Build casinos/tm.json: upcoming Ticketmaster events at each casino's own venues (next 180 days).

Runs daily from .github/workflows/casino-tm.yml. No AI, no logins. The key is the same public Discovery API key the
WGL live music pages already use in the browser. The casino pages merge this with events.json (hand-checked) and
offers/<slug>.json (the per-casino offer bots).
"""
import json, os, time, datetime, urllib.request, urllib.parse

KEY = os.environ.get('TM_KEY') or 'fSM4klUZXqi40XbMvMuN8DUkhn4nFUuo'  # public browser key, same as the live-music pages
HERE = os.path.dirname(os.path.abspath(__file__))
# casino slug (same as events.json) -> Ticketmaster venue ids at that property
VENUES = {
    'hard-rock':         {'Hard Rock Live': 'KovZpZA6taaA'},
    'beau-rivage':       {'Beau Rivage Theatre': 'KovZpZAdI16A'},
    'ip':                {'IP Casino Resort Spa': 'KovZpaK6Ge'},
    'golden-nugget':     {'Golden Nugget Biloxi': 'KovZpZAJe6JA'},
    'boomtown':          {'Boomtown Casino Biloxi': 'KovZ917ARIw'},
    'wind-creek-atmore': {'Wind Creek Casino & Hotel': 'KovZpZAE6evA'},
}
DAYS = 180

def get(url):
    for i in range(3):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                return json.load(r)
        except Exception as e:
            err = e; time.sleep(2 + 3 * i)
    raise err

def main():
    now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0, tzinfo=None)
    end = now + datetime.timedelta(days=DAYS)
    out, errors = [], []
    for casino, venues in VENUES.items():
        for vname, vid in venues.items():
            q = urllib.parse.urlencode({'venueId': vid, 'size': 100, 'sort': 'date,asc', 'apikey': KEY,
                                        'startDateTime': now.isoformat() + 'Z', 'endDateTime': end.isoformat() + 'Z'})
            try:
                d = get('https://app.ticketmaster.com/discovery/v2/events.json?' + q)
            except Exception as e:
                errors.append('%s: %s' % (vid, e)); continue
            for ev in d.get('_embedded', {}).get('events', []):
                st = ev.get('dates', {}).get('status', {}).get('code', '')
                if st in ('cancelled', 'canceled', 'postponed', 'rescheduled', 'offsale'):
                    continue
                ds = ev.get('dates', {}).get('start', {})
                if not ds.get('localDate'):
                    continue
                cls = (ev.get('classifications') or [{}])[0]
                seg = (cls.get('segment') or {}).get('name', '')
                genre = (cls.get('genre') or {}).get('name', '')
                kind = {'Music': 'Concert', 'Sports': 'Fight'}.get(seg, 'Show')
                if 'comedy' in (genre or '').lower():
                    kind = 'Comedy'
                imgs = sorted([i for i in ev.get('images', []) if i.get('ratio') == '16_9'], key=lambda i: -i.get('width', 0))
                pr = (ev.get('priceRanges') or [{}])[0]
                out.append({
                    'casino': casino, 'kind': kind, 'event': ev.get('name', '').strip(),
                    'venue': (ev.get('_embedded', {}).get('venues') or [{}])[0].get('name', vname),
                    'start_date': ds['localDate'], 'end_date': ds['localDate'],
                    'time': (datetime.datetime.strptime(ds['localTime'][:5], '%H:%M').strftime('%-I:%M %p').replace(':00 ', ' ')
                             if ds.get('localTime') else ''),
                    'start': ds['localDate'] + 'T' + ds['localTime'][:5] if ds.get('localTime') else '',
                    'genre': genre if genre and genre != 'Undefined' else '',
                    'price_from': pr.get('min') or None,
                    'img': imgs[0]['url'] if imgs else '',
                    'tickets': ev.get('url', ''), 'source': ev.get('url', ''), 'tm_id': ev.get('id', ''),
                })
            time.sleep(0.3)
    out.sort(key=lambda e: (e['start_date'], e['start'], e['casino']))
    seen, uniq = set(), []
    for e in out:
        k = (e['casino'], e['event'].lower(), e['start_date'])
        if k not in seen:
            seen.add(k); uniq.append(e)
    doc = {'_readme': "Ticketmaster events at the casinos WGL covers. Built daily by .github/workflows/casino-tm.yml "
                      "(casinos/tm_build.py). Do not edit by hand.",
           'updated': datetime.date.today().isoformat(), 'days': DAYS,
           'counts': {c: sum(1 for e in uniq if e['casino'] == c) for c in VENUES},
           'errors': errors, 'events': uniq}
    if errors and not uniq:
        raise SystemExit('Ticketmaster unreachable: %s' % errors)
    json.dump(doc, open(os.path.join(HERE, 'tm.json'), 'w'), indent=1, ensure_ascii=False)
    print(doc['counts'], 'errors:', errors)

if __name__ == '__main__':
    main()
