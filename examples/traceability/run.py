"""Practice experiment: link requirements to code files in a tiny invented dataset."""
import argparse
import json
import math
import random
import re
from collections import Counter
from pathlib import Path

DATA = Path(__file__).parent / "data/dataset.json"


def words(text):
    return re.findall(r"[a-z]+", re.sub(r"([a-z])([A-Z])", r"\1 \2", text).lower())


def bm25(query, documents, k1=1.2, b=.75):
    lengths = {k: len(v) for k, v in documents.items()}
    average = sum(lengths.values()) / len(lengths)
    frequency = Counter(w for d in documents.values() for w in set(d))
    scores = {}
    for name, document in documents.items():
        counts = Counter(document)
        scores[name] = sum(
            math.log(1 + (len(documents) - frequency[w] + .5) / (frequency[w] + .5)) * counts[w] * (k1 + 1)
            / (counts[w] + k1 * (1 - b + b * lengths[name] / average)) for w in query)
    return scores


def average_precision(ranking, relevant):
    hits, total = 0, 0
    for position, name in enumerate(ranking, 1):
        if name in relevant:
            hits += 1
            total += hits / position
    return total / len(relevant)


def evaluate(method, seed, top=2):
    data = json.loads(DATA.read_text(encoding="utf-8"))
    documents = {k: words(v) for k, v in data["code"].items()}
    rng = random.Random(seed)
    per_item = {}
    for item, text in data["requirements"].items():
        if method == "random":
            ranking = sorted(documents)
            rng.shuffle(ranking)
        else:
            scores = bm25(words(text), documents)
            ranking = sorted(documents, key=lambda name: (-scores[name], name))
        relevant = set(data["links"][item])
        hits = len(relevant & set(ranking[:top]))
        precision, recall = hits / top, hits / len(relevant)
        per_item[item] = dict(map=average_precision(ranking, relevant), precision=precision, recall=recall,
                              f1=2 * precision * recall / (precision + recall) if hits else 0)
    return dict(synthetic=True, per_item=per_item,
                metrics={m: sum(v[m] for v in per_item.values()) / len(per_item)
                         for m in ("map", "precision", "recall", "f1")})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--method", choices=["random", "bm25"], required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    result = evaluate(args.method, args.seed)
    (args.out / "metrics.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(result["metrics"])
