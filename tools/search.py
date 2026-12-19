import argparse, csv, json, os, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
def get(url, headers=None):
    req = urllib.request.Request(url, headers={'User-Agent':'SEALABResearchAgent/0.3', **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)
def search(query, limit):
    rows, errors = [], []
    params = {'search':query,'per-page':limit}
    if os.getenv('OPENALEX_API_KEY'): params['api_key']=os.environ['OPENALEX_API_KEY']
    try:
        for x in get('https://api.openalex.org/works?'+urllib.parse.urlencode(params))['results']:
            rows.append(dict(source='openalex', title=x.get('display_name'), doi=x.get('doi'), year=x.get('publication_year'), url=x.get('id')))
    except Exception as e: errors.append('OpenAlex: '+type(e).__name__)
    try:
        headers = {'x-api-key':os.environ['SEMANTIC_SCHOLAR_API_KEY']} if os.getenv('SEMANTIC_SCHOLAR_API_KEY') else {}
        params = dict(query=query,limit=limit,fields='title,year,externalIds,url')
        for x in get('https://api.semanticscholar.org/graph/v1/paper/search?'+urllib.parse.urlencode(params),headers)['data']:
            rows.append(dict(source='semantic_scholar',title=x.get('title'),doi=(x.get('externalIds') or {}).get('DOI'),year=x.get('year'),url=x.get('url')))
    except Exception as e: errors.append('Semantic Scholar: '+type(e).__name__)
    unique = {}
    for x in rows:
        key = (x.get('doi') or x.get('title') or x.get('url') or '').lower().removeprefix('https://doi.org/')
        unique.setdefault(key,x)
    return {'query':query,'candidates':list(unique.values()),'errors':errors}
def log_search(result, limit, path):
    # Keep every query so the review can report how papers were found.
    new = not path.is_file()
    with path.open('a', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        if new: writer.writerow(['date_utc','query','limit','candidates','errors'])
        writer.writerow([datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M'), result['query'], limit, len(result['candidates']), '; '.join(result['errors'])])
if __name__ == '__main__':
    p=argparse.ArgumentParser(); p.add_argument('query'); p.add_argument('--limit',type=int,default=10); a=p.parse_args()
    if not 1<=a.limit<=100: p.error('limit must be 1–100')
    result=search(a.query,a.limit); (ROOT/'literature/search.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8'); log_search(result,a.limit,ROOT/'literature/search-log.csv'); print(json.dumps(result,indent=2,ensure_ascii=False)); raise SystemExit(1 if not result['candidates'] and result['errors'] else 0)
