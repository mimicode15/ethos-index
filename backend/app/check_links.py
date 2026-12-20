import csv
from pathlib import Path

import httpx

SOURCES = Path(__file__).resolve().parent.parent / 'data' / 'sources.csv'


def main():
    with SOURCES.open(newline='', encoding='utf-8-sig') as f:
        rows = [r for r in csv.DictReader(f) if not (r.get('brand') or '').upper().startswith('EXAMPLE')]
    bad = 0
    headers = {'User-Agent': 'Mozilla/5.0 (Ethos Index link check)'}
    with httpx.Client(follow_redirects=True, timeout=15, headers=headers) as client:
        for r in rows:
            url = (r.get('source_url') or '').strip()
            if not url:
                continue
            try:
                code = client.get(url).status_code
            except httpx.HTTPError as e:
                code = type(e).__name__
            if code != 200:
                bad += 1
                print('CHECK', code, r.get('brand'), url)
    print(str(len(rows)) + ' links checked, ' + str(bad) + ' need a manual look.')


if __name__ == '__main__':
    main()