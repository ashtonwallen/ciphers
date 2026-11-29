"""Test simple renumberings of the known French key against 87–89."""

import collections
import itertools
import json
import math
import re
import unicodedata
from pathlib import Path


BASE = Path(__file__).resolve().parent
ROOT = BASE.parent
MIN_WIDTH = 3
MAX_WIDTH = 5
UPDATES = {
    '114': 'affaire', '141': 'aux', '185': 'comte', '204': 'cri', '221': 'du',
    '292': 'for', '304': 'ga', '305': 'ge', '352': 'je', '409': 'les',
    '413': 'lettre', '426': 'majeste', '445': 'mon', '507': 'po', '512': 'plus',
    '581': 'sa', '619': 'ti', '667': 'vo', '676': 'votre',
}


def read(path):
    return path.read_text(encoding='utf-8-sig')


def letters(text):
    return re.sub('[^a-z]', '', unicodedata.normalize('NFKD', text.casefold()))


def plaintext(path):
    return ' '.join(re.sub(r'^\d{3}[LR]\.\d+\s+', '', line) for line in read(path).splitlines()
                    if not line.startswith('#'))


def sample(path, labeled=False):
    seen = []
    for line in read(path).splitlines():
        if not line or line.startswith('#'):
            seen.append(None)
            continue
        groups = line.split()[int(labeled):]
        seen.extend(int(token) if token.isdecimal() else None for token in groups if token != '|')
    return [*seen, None]


def model(text):
    plain = letters(text)
    return {width: collections.Counter(plain[i:i + width] for i in range(len(plain) - width + 1))
            for width in range(MIN_WIDTH, MAX_WIDTH + 1)}


def decode(groups, mapped):
    return ''.join(mapped.get(group, '#') for group in groups)


def score(decoded, frequencies, total):
    coverage = 0
    language = 0.0
    counted = collections.Counter()
    for span in decoded.split('#'):
        coverage += len(span)
        for width, counts in frequencies.items():
            for i in range(len(span) - width + 1):
                gram = span[i:i + width]
                hits = counts[gram]
                if hits and counted[gram] < 2:
                    language += (width - MIN_WIDTH + 1) * math.log1p(hits)
                    counted[gram] += 1
    return round(language / total, 4), coverage


def maps(key, groups):
    yield 'fixed', key
    for shift in range(-749, 750):
        if shift:
            yield f'offset {shift:+}', {group: key[group + shift] for group in groups if group + shift in key}
    # Preserve nulls under shifts of the ordinary numeric entries.
    preserved = {group: key[group] for group in groups if group < 101 and group in key}
    for shift in range(-749, 750):
        if shift:
            yield f'offset {shift:+}, preserve 1–100', {
                **preserved, **{group: key[group + shift] for group in groups
                                if group > 100 and group + shift > 100 and group + shift in key}}
    for shift in range(1, 800):
        yield f'offset {shift:+}, wrap 800', {
            group: key[(group + shift) % 800] for group in groups if (group + shift) % 800 in key}
    for name, transform in (
        ('complement about 999', lambda n: 999 - n),
        ('complement about 800', lambda n: 800 - n),
    ):
        yield name, {group: key[transform(group)] for group in groups if transform(group) in key}

    # Test all rearrangements of decimal places, each paired with all
    # independent cyclic relabelings of the digits within those places.
    digits = {group: tuple(map(int, f'{group:03}')) for group in groups}
    for place in itertools.permutations(range(3)):
        arranged = {group: tuple(value[i] for i in place) for group, value in digits.items()}
        for shifts in itertools.product(range(10), repeat=3):
            if place == (0, 1, 2) and shifts == (0, 0, 0):
                continue
            a, b, c = shifts
            trans = {group: 100 * ((x + a) % 10) + 10 * ((y + b) % 10) + (z + c) % 10
                     for group, (x, y, z) in arranged.items()}
            yield f'place order {place}, digit shifts {shifts}', {
                group: key[number] for group, number in trans.items() if number in key}


def check(name, groups, key, french):
    visible = {group for group in groups if group is not None}
    total = sum(group is not None for group in groups)
    scored = []
    for label, mapped in maps(key, visible):
        value, coverage = score(decode(groups, mapped), french, total)
        scored.append((value, coverage, label))
    scored.sort(reverse=True)
    fixed = next(item for item in scored if item[2] == 'fixed')
    print(f'{name}: {total} certain groups, {len(visible)} distinct')
    print('  Fixed:', fixed)
    print('  Highest:', scored[:4])


def main():
    raw = json.loads(read(ROOT / 'key-c01-reference.json'))
    key = {int(number): letters(value) for number, value in ({n: v[0] for n, v in raw.items()} | UPDATES).items()}
    french = model(plaintext(ROOT / 'reference' / 'march-clear.txt') +
                   plaintext(ROOT / 'reference' / 'early-clear.txt') +
                   plaintext(BASE / 'january30.txt'))
    paths = (ROOT / '87-opening.txt', BASE / 'inner-samples.txt', ROOT / '89-end.txt')
    check('87–89 opening, interior, closing', sum((sample(path) for path in paths), []), key, french)
    check('90–93 (known match in adjacent letter)',
          sum((sample(ROOT / name) for name in
               ('90-opening.txt', '91-left.txt', '92-right-end.txt', '93-end.txt')), []), key, french)
    check('15 June (independent known match)', sample(ROOT / 'reference' / 'june-cipher.txt', True), key, french)


if __name__ == '__main__':
    main()
