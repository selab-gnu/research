import argparse, json, urllib.parse
from search import get
if __name__ == '__main__':
    p=argparse.ArgumentParser(); p.add_argument('doi'); a=p.parse_args()
    doi=a.doi.removeprefix('https://doi.org/')
    print(json.dumps(get('https://api.crossref.org/works/'+urllib.parse.quote(doi,safe=''))['message'],indent=2,ensure_ascii=False))
