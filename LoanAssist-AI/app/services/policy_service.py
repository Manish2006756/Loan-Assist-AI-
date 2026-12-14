import json
import re
from functools import lru_cache
from pathlib import Path


@lru_cache
def policies():
    path = Path(__file__).resolve().parents[2] / "data" / "policies.json"
    return json.loads(path.read_text(encoding="utf-8"))


def search(query):
    terms = set(re.findall(r"[a-z]+", query.casefold()))
    ranked = sorted(policies(), key=lambda p: -len(terms.intersection(p["keywords"])))
    return [{k: policy[k] for k in ("id", "title", "content")} for policy in ranked
            if terms.intersection(policy["keywords"])]
