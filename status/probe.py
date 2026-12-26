import base64, datetime, json, os, sys, time, urllib.request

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

def publish(data):
    repo = os.environ.get('GITHUB_REPOSITORY')
    tok = os.environ.get('GH_RENEW_TOKEN')
    if not repo or not tok:
        return False
    url = 'https://api.github.com/repos/%s/contents/%s' % (repo, DATA)
    hdr = {'Authorization': 'Bearer ' + tok, 'Accept': 'application/vnd.github+json'}
    payload = json.dumps(data, ensure_ascii=False, indent=1).encode()
    for attempt in range(3):
        try:
            req = urllib.request.Request(url + '?ref=main', headers=hdr)
            sha = json.load(urllib.request.urlopen(req, timeout=20)).get('sha')
            body = json.dumps({'message': 'status: ' + data['updated'],
                               'content': base64.b64encode(payload).decode(),
                               'sha': sha, 'branch': 'main'}).encode()
            req = urllib.request.Request(url, data=body, method='PUT',
                                         headers=dict(hdr, **{'Content-Type': 'application/json'}))
            urllib.request.urlopen(req, timeout=20).read()
            print('published data.json', flush=True)
            return True
        except Exception as e:
            print('publish error:', e, flush=True)
            time.sleep(3)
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
    print(json.dumps(entry), flush=True)
    publish(data)

if __name__ == '__main__':
    main()
