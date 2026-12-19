"""Check citations, claim links and numbers in paper/*.tex before human review."""
import argparse
import difflib
import json
import re
import sys
from urllib.parse import quote

if __package__:
    from .search import ROOT, get
else:
    from search import ROOT, get


def strip_comments(tex):
    return re.sub(r"(?<!\\)%.*", "", tex)


def entries(bib):
    """Citation key, DOI and title for each BibTeX entry."""
    result = {}
    for part in re.split(r"(?m)^\s*@", bib)[1:]:
        key = re.match(r"\w+\s*[{(]\s*([^,\s]+)\s*,", part)
        if key:
            doi = re.search(r'\bdoi\s*=\s*[{"]\s*([^}"]+)', part, re.I)
            title = re.search(r'(?<!book)\btitle\s*=\s*[{"]+(.+?)[}"]+\s*,?\s*$', part, re.I | re.M)
            result[key[1]] = dict(doi=doi[1].strip() if doi else None, title=title[1] if title else "")
    return result


def check(tex, bib, nodes):
    """Return (errors, warnings)."""
    body = strip_comments(tex)
    cited = {k.strip() for group in re.findall(r"\\[A-Za-z]*cite[A-Za-z]*\*?(?:\[[^\]]*\])*\{([^}]+)\}", body)
             for k in group.split(",") if k.strip()} - {"*"}
    known = entries(bib)
    claims = {n["id"] for n in nodes if n["type"] == "claim"}
    marked = set(re.findall(r"%\s*CLAIM:\s*([\w-]+)", tex))
    errors = [f"Cited but not in references.bib: {k}" for k in sorted(cited - known.keys())]
    errors += [f"CLAIM marker not in evidence.json: {c}" for c in sorted(marked - claims)]
    warnings = [f"In references.bib but never cited: {k}" for k in sorted(known.keys() - cited)]
    warnings += [f"No DOI, check by hand: {k}" for k in sorted(cited & known.keys()) if not known[k]["doi"]]
    warnings += [f"Claim has no marker in the paper: {c}" for c in sorted(claims - marked)]
    return errors, warnings


def result_values(root=ROOT):
    """Numbers stored in results/: run metrics, summary.json and compare-*.json. Demo results are left out."""
    values = []

    def collect(item):
        if isinstance(item, dict):
            for key, value in item.items():
                if key != "per_item":
                    collect(value)
        elif isinstance(item, list):
            for value in item:
                collect(value)
        elif isinstance(item, (int, float)) and not isinstance(item, bool):
            values.append(float(item))

    base = root / "results"
    for path in [*base.glob("runs/*/*/metrics.json"), *base.glob("*.json")]:
        try:
            collect(json.loads(path.read_text(encoding="utf-8")))
        except ValueError:
            continue
    return values


COMMON = {"0.05", "0.01", "0.001", "0.95", "0.5", "95%"}


def unmatched_numbers(text, values):
    """Decimals and percentages that match no stored result after rounding."""
    text = re.sub(r"\\(?:[A-Za-z]*cite[A-Za-z]*|ref|label|includegraphics|vspace|hspace|url|href|usepackage|documentclass)"
                  r"\*?(?:\[[^\]]*\])*\{[^}]*\}", " ", text)
    text = re.sub(r"[\d.]+\s*\\?(?:textwidth|linewidth|columnwidth|cm|mm|pt|em|ex)\b", " ", text).replace("\\%", "%")
    missing = []
    for match in re.finditer(r"(?<![\w.@/])(\d+\.\d+|\d+(?=\s?%))(?![\w.]*\.\d)(\s?%)?", text):
        number, percent = match[1], bool(match[2])
        shown = number + ("%" if percent else "")
        half = .5 * 10 ** -len(number.partition(".")[2]) + 1e-9
        scales = (1, 100)
        if shown not in COMMON and shown not in missing and \
                not any(abs(abs(v) * s - float(number)) <= half for v in values for s in scales):
            missing.append(shown)
    return missing


def plain(title):
    return " ".join(re.sub(r"\\[A-Za-z]+|[^\w\s]", " ", title.lower()).split())


def check_online(bib):
    """Compare each DOI's Crossref title with the BibTeX title."""
    problems = []
    for key, item in entries(bib).items():
        if not item["doi"]:
            continue
        doi = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", item["doi"], flags=re.I)
        try:
            found = (get("https://api.crossref.org/works/" + quote(doi, safe=""))["message"].get("title") or [""])[0]
        except Exception as error:
            problems.append(f"{key}: could not check DOI ({type(error).__name__})")
            continue
        if difflib.SequenceMatcher(None, plain(found), plain(item["title"])).ratio() < .85:
            problems.append(f"{key}: DOI points to a different title: {found}")
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--online", action="store_true", help="also compare DOI titles with Crossref")
    args = parser.parse_args()
    tex = "\n".join(p.read_text(encoding="utf-8") for p in sorted((ROOT / "paper").glob("**/*.tex")))
    bib = (ROOT / "literature/references.bib").read_text(encoding="utf-8")
    nodes = json.loads((ROOT / "research/evidence.json").read_text(encoding="utf-8"))["nodes"]
    errors, warnings = check(tex, bib, nodes)
    warnings += [f"Number not found in results/: {n}. Trace it to a source or remove it."
                 for n in unmatched_numbers(strip_comments(tex), result_values())]
    if args.online:
        errors += check_online(bib)
    for line in errors:
        print("ERROR", line)
    for line in warnings:
        print("CHECK", line)
    print(f"{len(errors)} errors, {len(warnings)} items to check. "
          "A person must still confirm that each source supports its claim.")
    sys.exit(bool(errors))


if __name__ == "__main__":
    main()
