"""Build a screened dataset from a local copy of the documented public aggregate.

Input is intentionally not redistributed. Download the provenance URL explicitly
when refreshing. The source snapshot digest is recorded for reproducibility.
"""

import argparse
import hashlib
import json
import unicodedata
from collections import Counter
from importlib.metadata import version
from pathlib import Path

from better_profanity import profanity

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "src/faker_pet_names/data"
PLACEHOLDERS = {"unknown", "unnamed", "none", "null", "n/a", "no name", "noname", "name", "tbd"}


def screened(name: str) -> bool:
    """Check original and accent-folded forms with the pinned English filter."""
    folded = "".join(c for c in unicodedata.normalize("NFKD", name) if not unicodedata.combining(c))
    return not profanity.contains_profanity(name) and not profanity.contains_profanity(folded)


def normalize(value: str) -> str | None:
    if any(unicodedata.category(c).startswith("C") for c in value):
        return None
    name = " ".join(unicodedata.normalize("NFC", value).split())
    if not 1 <= len(name) <= 80 or name.casefold() in PLACEHOLDERS or not any(c.isalpha() for c in name):
        return None
    return name


def build(raw: bytes) -> tuple[bytes, dict]:
    if version("better-profanity") != "0.7.0":
        raise RuntimeError("Data screening requires better-profanity==0.7.0")
    groups = {"dog": {}, "cat": {}}
    rejected = Counter()
    source_count = 0
    rows = json.loads(raw)
    for row in rows:
        species = row["species"].lower()
        if species not in groups:
            raise ValueError("unsupported species")
        count = int(row["frequency"])
        if count < 1:
            raise ValueError("non-positive frequency")
        source_count += count
        name = normalize(row["animal_s_name"])
        if name is None:
            rejected["invalid_observations"] += count
            continue
        variants = groups[species].setdefault(name.casefold(), Counter())
        variants[name] += count
    result = {}
    for species, groups_by_name in groups.items():
        names = {}
        for variants in groups_by_name.values():
            # Exclude the entire casefolded group if any variant is flagged.
            if not all(screened(n) for n in variants):
                rejected["screened_groups"] += 1
                rejected["screened_observations"] += sum(variants.values())
                continue
            label = min(variants, key=lambda n: (-variants[n], n))
            names[label] = sum(variants.values())
        result[species] = dict(sorted(names.items(), key=lambda pair: (pair[0].casefold(), pair[0])))
    encoded = (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode()
    summary = {
        "input_sha256": hashlib.sha256(raw).hexdigest(),
        "names_sha256": hashlib.sha256(encoded).hexdigest(),
        "source_groups": len(rows),
        "source_observations": source_count,
        "retained_names": {s: len(names) for s, names in result.items()},
        "retained_observations": sum(sum(names.values()) for names in result.values()),
        "excluded": dict(rejected),
        "screening": {"library": "better-profanity", "version": "0.7.0", "language": "English"},
    }
    return encoded, summary


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("aggregate", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    names, summary = build(args.aggregate.read_bytes())
    outputs = {"names.json": names, "statistics.json": (json.dumps(summary, indent=2) + "\n").encode()}
    for filename, raw in outputs.items():
        path = DEST / filename
        if args.check:
            if path.read_bytes() != raw:
                raise SystemExit("Data drift: " + filename)
        else:
            path.write_bytes(raw)
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
