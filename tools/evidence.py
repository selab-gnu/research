"""Add a node to research/evidence.json and check the whole graph."""
import argparse
import hashlib
import json

if __package__:
    from .validate import ROOT, validate
else:
    from validate import ROOT, validate

TYPES = ["rq", "hypothesis", "experiment", "code", "data", "result", "claim"]


def add(nodes, ident, kind, text, depends_on=(), path=None, root=ROOT):
    """Return a new node list. Raises ValueError when the graph would be invalid."""
    node = dict(id=ident, type=kind, text=text, depends_on=list(depends_on))
    if path:
        target = (root / path).resolve()
        if not target.is_relative_to(root.resolve()) or not target.is_file():
            raise ValueError(f"Missing file: {path}")
        node.update(path=path, sha256=hashlib.sha256(target.read_bytes()).hexdigest())
    result = nodes + [node]
    errors = validate(result, root)
    if errors:
        raise ValueError("\n".join(errors))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("id", help="for example RQ1, H1, EXP1, CODE1, DATA1, RESULT1, CLAIM1")
    parser.add_argument("type", choices=TYPES)
    parser.add_argument("text", help="one sentence")
    parser.add_argument("--depends", nargs="*", default=[])
    parser.add_argument("--path", help="artifact file, required for code, data and result")
    args = parser.parse_args()
    store = ROOT / "research/evidence.json"
    nodes = json.loads(store.read_text(encoding="utf-8"))["nodes"]
    try:
        nodes = add(nodes, args.id, args.type, args.text, args.depends, args.path)
    except ValueError as error:
        parser.error(str(error))
    store.write_text(json.dumps({"nodes": nodes}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Added {args.id}. {len(nodes)} nodes, structure is valid.")


if __name__ == "__main__":
    main()
