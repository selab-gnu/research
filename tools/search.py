"""Search OpenAlex and Semantic Scholar, or follow the citations of one paper."""
import argparse
import csv
import json
import os
import re
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def get(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": "SEALABResearchAgent/0.4", **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.load(response)


def abstract(index):
    """OpenAlex stores an abstract as {word: [positions]}."""
    words = sorted((place, word) for word, places in (index or {}).items() for place in places)
    return " ".join(word for _, word in words) or None


def openalex(params):
    if os.getenv("OPENALEX_API_KEY"):
        params = {**params, "api_key": os.environ["OPENALEX_API_KEY"]}
    rows = []
    for x in get("https://api.openalex.org/works?" + urllib.parse.urlencode(params))["results"]:
        rows.append(dict(source="openalex", title=x.get("display_name"), doi=x.get("doi"),
                         year=x.get("publication_year"), url=x.get("id"), citations=x.get("cited_by_count"),
                         pdf=(x.get("best_oa_location") or {}).get("pdf_url"),
                         abstract=abstract(x.get("abstract_inverted_index"))))
    return rows


def semantic_scholar(query, limit):
    key = os.getenv("SEMANTIC_SCHOLAR_API_KEY")
    params = dict(query=query, limit=limit, fields="title,year,externalIds,url,abstract,citationCount,openAccessPdf")
    found = get("https://api.semanticscholar.org/graph/v1/paper/search?" + urllib.parse.urlencode(params),
                {"x-api-key": key} if key else {})
    return [dict(source="semantic_scholar", title=x.get("title"), doi=(x.get("externalIds") or {}).get("DOI"),
                 year=x.get("year"), url=x.get("url"), citations=x.get("citationCount"),
                 pdf=(x.get("openAccessPdf") or {}).get("url") or None, abstract=x.get("abstract"))
            for x in found.get("data", [])]


def merge(rows):
    """One row per paper. Empty fields are filled from the other source."""
    unique = {}
    for x in rows:
        key = (x.get("doi") or x.get("title") or x.get("url") or "").lower().removeprefix("https://doi.org/")
        kept = unique.setdefault(key, x)
        for field, value in x.items():
            if kept.get(field) is None:
                kept[field] = value
    return list(unique.values())


def collect(query, calls):
    rows, errors = [], []
    for name, call in calls:
        try:
            rows += call()
        except Exception as error:
            errors.append(f"{name}: {type(error).__name__}")
    return {"query": query, "candidates": merge(rows), "errors": errors}


def search(query, limit):
    return collect(query, [("OpenAlex", lambda: openalex({"search": query, "per-page": limit})),
                           ("Semantic Scholar", lambda: semantic_scholar(query, limit))])


def follow(paper, direction, limit):
    """Papers that cite an OpenAlex work (cites), or that it cites (cited_by)."""
    ident = paper.rstrip("/").rsplit("/", 1)[-1].upper()
    if not re.fullmatch(r"W\d+", ident):
        raise ValueError("Use the OpenAlex ID from the url field, for example W2741809807")
    params = {"filter": f"{direction}:{ident}", "per-page": limit, "sort": "cited_by_count:desc"}
    return collect(f"{direction}:{ident}", [("OpenAlex", lambda: openalex(params))])


def log_search(result, limit, path):
    # Keep every query so the review can report how papers were found.
    new = not path.is_file()
    with path.open("a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        if new:
            writer.writerow(["date_utc", "query", "limit", "candidates", "errors"])
        writer.writerow([datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"), result["query"], limit,
                         len(result["candidates"]), "; ".join(result["errors"])])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    what = parser.add_mutually_exclusive_group(required=True)
    what.add_argument("query", nargs="?")
    what.add_argument("--citing", metavar="OPENALEX_ID", help="newer papers that cite this one")
    what.add_argument("--references", metavar="OPENALEX_ID", help="papers this one cites")
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()
    if not 1 <= args.limit <= 100:
        parser.error("limit must be 1 to 100")
    try:
        if args.query:
            result = search(args.query, args.limit)
        else:
            result = follow(args.citing or args.references, "cites" if args.citing else "cited_by", args.limit)
    except ValueError as error:
        parser.error(str(error))
    (ROOT / "literature/search.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    log_search(result, args.limit, ROOT / "literature/search-log.csv")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    raise SystemExit(1 if not result["candidates"] and result["errors"] else 0)


if __name__ == "__main__":
    main()
