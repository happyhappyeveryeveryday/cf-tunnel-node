import json, os, sys, time, urllib.request, datetime

TARGETS = {
    'x': 'https://x.com',
    'google': 'https://www.google.com',
    'openai': 'https://chatgpt.com',
    'youtube': 'https://www.youtube.com',
}
DATA = 'docs/data.json'
KEEP = 288

def probe(url):
    for attempt in range(2):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
            with urllib.request.urlopen(req, timeout=20) as r:
                return 200 <= r.status < 500
        except Exception:
            time.sleep(2)
    return False

def main():
    now = datetime.datetime.now(datetime.timezone.utc)
    entry = {'t': now.strftime('%Y-%m-%dT%H:%M:%SZ')}
    for k, url in TARGETS.items():
        entry[k] = probe(url)
    data = {'updated': entry['t'], 'history': []}
    if os.path.exists(DATA):
        try:
            data = json.load(open(DATA, encoding='utf-8'))
        except Exception:
            pass
    data.setdefault('history', [])
    data['history'].append(entry)
    data['history'] = data['history'][-KEEP:]
    data['updated'] = entry['t']

    renew_at = os.environ.get('RENEW_AT', '').strip()
    if renew_at:
        data['renew_at'] = renew_at

    os.makedirs(os.path.dirname(DATA), exist_ok=True)
    json.dump(data, open(DATA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps({k: entry[k] for k in entry}))

if __name__ == '__main__':
    main()
