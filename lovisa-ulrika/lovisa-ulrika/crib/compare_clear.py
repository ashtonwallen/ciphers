"""Compare unchanged published keys with the clear letter of 30 January."""

import json
import random
import re
import unicodedata
from pathlib import Path


BASE = Path(__file__).resolve().parent


def normalize(value):
    decomposed = unicodedata.normalize('NFD', value.lower())
    return ''.join(c for c in decomposed if 'a' <= c <= 'z')


def tokens(filename, public=False):
    for line in filename.read_text(encoding='utf-8-sig').splitlines():
        if not line or line.startswith('#'):
            continue
        fields = line.split()[int(public):]
        for field in fields:
            if field != '|':
                yield field


def longest_match_in_clear(groups, key, plain):
    runs = [[]]
    for token in groups:
        value = key.get(token)
        if value is None:
            runs.append([])
        elif value:
            runs[-1].append(value)

    substrings = set()
    for run in runs:
        for start in range(len(run)):
            for end in range(start + 1, len(run) + 1):
                segment = ''.join(run[start:end])
                if len(segment) > 3 and segment in plain:
                    substrings.add(segment)
    return sorted(substrings, key=lambda value: (-len(value), value))


def group_order_fit(groups, key, plain):
    """Fit in order anywhere, retaining highest score for each passage end."""
    states = [0] * (len(plain) + 1)
    for token in groups:
        value = key.get(token)
        scores = [-10000] * (len(plain) + 1)
        for head, previous in enumerate(states):
            if value is not None and plain.startswith(value, head):
                at = head + len(value)
                scores[at] = max(scores[at], previous + 3 * len(value))
            for width in range(5):
                at = head + width
                if at >= len(scores):
                    break
                penalty = int(width not in (1, 2)) + int(bool(value)) * (2 + abs(len(value or '') - width))
                scores[at] = max(scores[at], previous - penalty)
        states = scores
    return max(states)


def main():
    january = normalize((BASE / 'january30.txt').read_text(encoding='utf-8'))
    june_lines = (BASE / 'june-plain.txt').read_text(encoding='utf-8').splitlines()
    june = normalize(''.join(line.split(' ', 1)[1] for line in june_lines if line and not line.startswith('#')))
    data = {
        '87 opening': list(tokens(BASE.parent / '87-opening.txt')),
        '89 closing': list(tokens(BASE.parent / '89-end.txt')),
        '90 opening': list(tokens(BASE.parent / '90-opening.txt'))[:86],
        'June opening': list(tokens(BASE / 'june-cipher.txt', public=True))[:86],
    }
    interior = (BASE / 'inner-samples.txt').read_text(encoding='utf-8').strip().split('\n\n')
    data.update((name, part.split()) for name, part in zip(('87R interior', '88L interior', '88R interior'),
                                                           interior, strict=True))
    key_a = {code: value[0] for code, value in json.loads((BASE.parent / 'key-c01-reference.json')
                                                        .read_text(encoding='utf-8')).items()}
    key_b = json.loads((BASE / 'key-system-b.json').read_text(encoding='utf-8'))
    rng = random.Random(178)
    for sample, groups in data.items():
        for plaintext, plain in [('January', january), ('June', june)]:
            for version, key in [('A', key_a), ('B', key_b)]:
                code_order = [code for code, value in key.items() if bool(value)]
                values = [key[code] for code in code_order]
                matches = longest_match_in_clear(groups, key, plain)
                score = group_order_fit(groups, key, plain)
                shuffled = []
                for _ in range(4):
                    rng.shuffle(values)
                    alternate = {**key, **dict(zip(code_order, values, strict=True))}
                    shuffled.append(group_order_fit(groups, alternate, plain))
                print(sample, '|', plaintext, '|', version, '|', score, max(shuffled),
                      '|', ', '.join(matches[:8]), flush=True)


if __name__ == '__main__':
    main()
