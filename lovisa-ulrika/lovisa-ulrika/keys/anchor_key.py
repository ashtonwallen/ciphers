"""Infer a code value only from two exact, independently located text anchors."""

import argparse
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import re
import unicodedata


ROOT = Path(__file__).resolve().parent.parent
LABELED_ROW = re.compile(r"^(\d{3}[LR]\.\d{2}):?\s+(.*)$")
TOKEN = re.compile(r"\d{1,3}\??|\?+")
WORD = re.compile(r"[^a-z]")
MIN_ANCHOR = 3
MAX_ANCHOR = 26
MAX_GAP = 15


@dataclass(frozen=True)
class AnchorObservation:
    corpus: str
    line: str
    group: int
    code: str
    value: str
    left: str
    right: str
    offset: int


def text_file(name):
    return (ROOT / name).read_text(encoding="utf-8-sig")


def letters(text):
    expanded = text.lower().replace("œ", "oe").replace("æ", "ae")
    return WORD.sub("", unicodedata.normalize("NFKD", expanded))


def read_key(name):
    return json.loads(text_file(name))


def extract_clear(text):
    text = re.sub(r"\[del:[^\]]+\]", "", text)
    text = re.sub(r"\[ins:([^\]]+)\]", r"\1", text)
    return letters(text)


def labeled(name):
    result = {}
    for row in text_file(name).splitlines():
        match = LABELED_ROW.match(row)
        if match:
            label, body = match.groups()
            result[label] = body
    return result


def march():
    rows = {}
    for leaf, name in [("104R", "104-right-full"), ("105L", "105-left-full")]:
        for number, row in enumerate(text_file(f"keys/{name}.txt").splitlines(), 1):
            rows[f"{leaf}.{number:02}"] = row
    remainder = text_file("reference/march-verified.txt").split("Il reitera a cet ocasion ", 1)[1]
    return rows, letters("cet ocasion " + remainder.split("## Strict count", 1)[0])


def may():
    rows = labeled("may/prior-cipher.txt")
    rows.update(labeled("may/105R-opening-checked.txt"))
    rows.update(labeled("may/108L-final-cipher-checked.txt"))
    draft = labeled("may/clear-106R-107L.txt")
    return rows, extract_clear(" ".join(draft.values()))


def june():
    rows = labeled("reference/june-cipher.txt")
    clear = labeled("reference/june-clear.txt")
    return rows, extract_clear(" ".join(clear.values()))


def early():
    rows = {}
    for leaf, name in [("096R", "early-1"), ("097L", "early-2")]:
        for row in text_file(f"reference/{name}.txt").splitlines():
            if row.startswith("L"):
                label, body = row.split(" ", 1)
                rows[f"{leaf}.{label[1:]}"] = body
    prose = " ".join(row for row in text_file("reference/early-clear.txt").splitlines() if not row.startswith("#"))
    return rows, letters(prose)


def flatten(rows):
    groups = []
    for label, row in rows.items():
        for index, code in enumerate(TOKEN.findall(row), 1):
            groups.append((label, index, code))
    return groups


def section(groups, index, direction, key):
    current = groups[index][2]
    extracted = ""
    neighbor = index + direction
    while 0 <= neighbor < len(groups):
        code = groups[neighbor][2]
        if code == current or code not in key:
            break
        value = key[code]
        if direction < 0:
            extracted = value + extracted
        else:
            extracted += value
        if len(extracted) >= MAX_ANCHOR:
            break
        neighbor += direction
    return extracted[-MAX_ANCHOR:] if direction < 0 else extracted[:MAX_ANCHOR]


def candidate_observations(corpus, rows, clear, key):
    groups = flatten(rows)
    for index, (label, position, code) in enumerate(groups):
        if not code.isdigit():
            continue
        before = section(groups, index, -1, key)
        after = section(groups, index, 1, key)
        if len(before) < MIN_ANCHOR or len(after) < MIN_ANCHOR:
            continue
        hits = {}
        for size in range(MIN_ANCHOR, len(before) + 1):
            left = before[-size:]
            at = clear.find(left)
            while at >= 0:
                boundary = at + size
                for gap in range(MAX_GAP + 1):
                    offset = boundary + gap
                    if not clear.startswith(after[:MIN_ANCHOR], offset):
                        continue
                    matched = MIN_ANCHOR
                    while matched < len(after) and clear[offset + matched:offset + matched + 1] == after[matched]:
                        matched += 1
                    support = (size + matched, min(size, matched))
                    if support > hits.get((boundary, offset), ((0, 0), None, None))[0]:
                        hits[(boundary, offset)] = (support, left, after[:matched])
                at = clear.find(left, at + 1)
        if not hits:
            continue
        ordered = sorted(hits.items(), key=lambda item: item[1][0], reverse=True)
        (boundary, offset), (support, left, right) = ordered[0]
        if support[0] < 11 or len(ordered) > 1 and support[0] - ordered[1][1][0][0] < 3:
            continue
        yield AnchorObservation(corpus, label, position, code, clear[boundary:offset], left, right, boundary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    initial = {code: letters(values[0]) for code, values in read_key("key-c01-reference.json").items()}
    existing = read_key("key-evidence.json")
    # The inference uses no evidence from the candidate-test letters.
    isolated = initial | {
        code: letters(item["value"])
        for code, item in existing.items()
        if item["support"].startswith("March ") and not re.search(r"June|Early", item["support"])
    }
    corpora = {"March": march(), "May": may(), "June": june(), "Early": early()}
    evidence = defaultdict(list)
    for name, (rows, clear) in corpora.items():
        for item in candidate_observations(name, rows, clear, isolated):
            evidence[item.code].append(item)
    result = []
    for code, items in evidence.items():
        training = [item for item in items if item.corpus in {"March", "May"}]
        heldout = [item for item in items if item.corpus in {"June", "Early"}]
        targets = Counter(item.value for item in training)
        if not targets:
            continue
        value, count = targets.most_common(1)[0]
        if isolated.get(code) == value or value == "":
            continue
        if count < 2 and not any(item.value == value for item in heldout):
            continue
        result.append(
            {
                "code": code,
                "value": value,
                "published": initial.get(code),
                "training": [asdict(item) for item in training],
                "heldout": [asdict(item) for item in heldout],
                "agreement": sum(item.value == value for item in heldout),
            }
        )
    result.sort(key=lambda row: (-row["agreement"], -len(row["training"]), int(row["code"])))
    if args.json:
        print(json.dumps(result, indent=2))
        return
    for row in result:
        print(f'{row["code"]}: {row["published"]!s} -> {row["value"]} '
              f'train {[(item["line"], item["value"]) for item in row["training"]]} '
              f'test {[(item["line"], item["value"]) for item in row["heldout"]]}')


if __name__ == "__main__":
    main()
