"""Local paper inspection, checked candidate references and reviewed imports."""
import argparse
import hashlib
import io
import json
import re
import sys
import urllib.request
from pathlib import Path
from urllib.parse import quote

if __package__:
    from .search import ROOT, get
else:
    from search import ROOT, get

LIB = ROOT / "literature"
DOI = re.compile(r"10\.\d{4,9}/[-._;()/:A-Z0-9]+", re.I)
HEADING = re.compile(
    r"^\s*(?:[IVX\d.]+\s+)?(abstract|introduction|methods?|methodology|"
    r"results?|discussion|limitations|conclusions?|references|bibliography|"
    r"초록|서론|연구 방법|결과|결론|참고문헌)\s*$", re.I)


def normalize(value):
    value = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "",
                   value.strip(), flags=re.I).lower()
    if not DOI.fullmatch(value):
        raise ValueError("Unsupported DOI format")
    return value


def analyze(path):
    from pypdf import PdfReader  # only this command needs the package
    data = path.read_bytes()
    reader = PdfReader(io.BytesIO(data))
    if reader.is_encrypted and not reader.decrypt(""):
        raise ValueError("Password required")
    meta = reader.metadata
    pages, sections, candidates = [], [], {}
    bibliography = False
    for number, page in enumerate(reader.pages, 1):
        text = (page.extract_text() or "").strip()
        pages.append(dict(page=number, text=text))
        for line in text.splitlines():
            heading = HEADING.fullmatch(line)
            if heading:
                name = heading[1].lower()
                sections.append(dict(page=number, heading=name))
                bibliography |= name in {"references", "bibliography", "참고문헌"}
            for match in DOI.findall(line):
                doi = match.lower().rstrip(".;")
                while doi.endswith(")") and doi.count(")") > doi.count("("):
                    doi = doi[:-1]
                candidates.setdefault(doi, dict(page=number, in_references=bibliography))
    if not any(p["text"] for p in pages):
        raise ValueError("No extractable text. Check the PDF or run OCR first.")
    return dict(sha256=hashlib.sha256(data).hexdigest(),
                title=meta.title if meta else None, author=meta.author if meta else None,
                empty_pages=[p["page"] for p in pages if not p["text"]],
                sections=sections, doi_candidates=candidates, pages=pages)


def escape(value):
    replacements = {"\\": r"\textbackslash{}", "^": r"\textasciicircum{}",
                    "~": r"\textasciitilde{}"}
    return "".join(replacements.get(c, "\\" + c if c in "{}%&#_$" else c)
                   for c in " ".join(value.split()))


def bibtex(doi, item):
    if normalize(item["DOI"]) != doi:
        raise ValueError("Crossref DOI mismatch")
    title = item["title"][0].strip()
    year = str(item["issued"]["date-parts"][0][0])
    authors = []
    for author in item["author"]:
        if author.get("name"):
            authors.append("{" + escape(author["name"]) + "}")
        else:
            family = author["family"].strip()
            if not family:
                raise ValueError("Missing family name")
            authors.append(escape(", ".join(filter(None, [family, author.get("given")]))))
    if not title or not authors or not re.fullmatch(r"\d{4}", year):
        raise ValueError("Incomplete Crossref record")
    kind = {"journal-article": "article", "proceedings-article": "inproceedings"}.get(
        item.get("type"), "misc")
    fields = dict(title="{" + escape(title) + "}", author=" and ".join(authors),
                  year=year, doi=doi)
    if kind != "misc":
        venue = item["container-title"][0].strip()
        if not venue:
            raise ValueError("Missing venue")
        fields["journal" if kind == "article" else "booktitle"] = escape(venue)
    for field in ("volume", "issue", "page", "publisher"):
        if item.get(field):
            fields[{"issue": "number", "page": "pages"}.get(field, field)] = escape(str(item[field]))
    key = "doi" + hashlib.sha256(doi.encode()).hexdigest()[:12]
    body = ",\n".join(f"  {k} = {{{v}}}" for k, v in fields.items())
    return key, f"@{kind}{{{key},\n{body}\n}}\n"


def import_reference(value, path):
    doi = normalize(value)
    item = get("https://api.crossref.org/works/" + quote(doi, safe=""))["message"]
    key, entry = bibtex(doi, item)
    print(entry)
    if input("Verified against the paper? Type yes to append: ").strip() != "yes":
        return
    with path.open("a+", encoding="utf-8") as file:
        file.seek(0)
        old = file.read()
        existing = re.findall(r'\bdoi\s*=\s*[{"]([^}"]+)', old, re.I)
        if any(re.sub(r"^https?://(?:dx\.)?doi\.org/", "", d.strip().lower()) == doi
               for d in existing) or re.search(r"@\w+\s*[{(]\s*" + key + r"\s*,", old, re.I):
            raise ValueError("Duplicate DOI or citation key")
        file.write("\n" + entry)


MAX_PDF = 50 * 1024 * 1024


def fetch(url, folder=None):
    """Download one open-access PDF into literature/private, which Git ignores."""
    if not url.lower().startswith("https://"):
        raise ValueError("Use an https link from the pdf field of literature/search.json")
    request = urllib.request.Request(url, headers={"User-Agent": "SEALABResearchAgent/0.4"})
    with urllib.request.urlopen(request, timeout=60) as response:
        data = response.read(MAX_PDF + 1)
    if len(data) > MAX_PDF:
        raise ValueError("Larger than 50 MB")
    if b"%PDF-" not in data[:1024]:
        raise ValueError("Not a PDF. The publisher may ask for a login; the researcher can download it.")
    target = (folder or LIB / "private") / (hashlib.sha256(data).hexdigest()[:16] + ".pdf")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    return target


def dois(text):
    return {re.sub(r"^https?://(?:dx\.)?doi\.org/", "", d.strip().lower())
            for d in re.findall(r'\bdoi\s*=\s*[{"]([^}"]+)', text, re.I)}


def read(path):
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def add_candidate(value, folder=None):
    """Store a Crossref record for later review by a person. Returns the citation key and title."""
    folder = folder or LIB
    doi = normalize(value)
    item = get("https://api.crossref.org/works/" + quote(doi, safe=""))["message"]
    key, entry = bibtex(doi, item)
    path = folder / "candidates.bib"
    if doi not in dois(read(path)) | dois(read(folder / "references.bib")):
        if not path.is_file():
            path.write_text("% Found by the agent and matched with Crossref. Not yet accepted by a person.\n",
                            encoding="utf-8")
        with path.open("a", encoding="utf-8") as file:
            file.write("\n" + entry)
    return key, item["title"][0].strip()


def new_entries(folder=None):
    """Candidate entries that are not in references.bib yet."""
    folder = folder or LIB
    known = dois(read(folder / "references.bib"))
    parts = re.split(r"(?m)^(?=@)", read(folder / "candidates.bib"))[1:]
    return [p.strip() + "\n" for p in parts if not dois(p) & known]


def new_candidates(folder=None):
    result = []
    for entry in new_entries(folder):
        title = re.search(r"(?m)^\s*title = \{+(.*?)\}+,?$", entry)
        result.append((title[1] if title else "?", next(iter(dois(entry)), "no DOI")))
    return result


def accept(folder=None):
    """Copy reviewed candidates to references.bib. Called after a person typed yes."""
    folder = folder or LIB
    entries = new_entries(folder)
    with (folder / "references.bib").open("a", encoding="utf-8") as file:
        file.writelines("\n" + entry for entry in entries)
    return len(entries)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("analyze").add_argument("pdf", type=Path, nargs="+")
    commands.add_parser("add").add_argument("doi")
    commands.add_parser("candidate", help="check DOIs with Crossref and keep them for review") \
        .add_argument("doi", nargs="+")
    commands.add_parser("fetch", help="download open-access PDFs listed by tools/search.py") \
        .add_argument("url", nargs="+")
    commands.add_parser("accept", help="a person accepts the candidates")
    args = parser.parse_args()
    if args.command in {"candidate", "fetch"}:
        failed = False
        for value in args.doi if args.command == "candidate" else args.url:
            try:
                print(*(add_candidate(value) if args.command == "candidate" else [fetch(value)]), sep="  ")
            except Exception as error:
                failed = True
                print(f"FAILED {value}: {type(error).__name__}: {error}")
        raise SystemExit(int(failed))
    if args.command == "accept":
        if not sys.stdin.isatty():
            parser.error("A person accepts references. Run this command in your own terminal.")
        found = new_candidates()
        print(*(f"{title} ({doi})" for title, doi in found), sep="\n")
        if found and input("Accept these references? Type yes: ").strip() == "yes":
            print(f"Added {accept()} references to literature/references.bib")
        return
    if args.command == "add":
        if not sys.stdin.isatty():
            parser.error("A person must check the reference. Run this command in your own terminal.")
        try:
            import_reference(args.doi, LIB / "references.bib")
        except Exception as error:
            parser.error(f"Import failed: {error}")
        return
    failed = False
    for path in args.pdf:
        try:
            report = analyze(path)
            target = LIB / "private" / (report["sha256"] + ".json")
            target.parent.mkdir(exist_ok=True)
            target.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
            print(target, "empty pages:", report["empty_pages"], "DOIs:", list(report["doi_candidates"]))
        except Exception as error:
            failed = True
            print(f"{path}: {error}")
    raise SystemExit(int(failed))


if __name__ == "__main__":
    main()
