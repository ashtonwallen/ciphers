"""Compare the two cipher sequences with the March clear and the May draft."""

import difflib
import json
import random
import re
import statistics
import unicodedata
from pathlib import Path


ROOT = Path(__file__).resolve().parent
LINE = re.compile(r'^(\d{3}[LR]\.\d{2}):?\s+(.*)$')
CODE = re.compile(r'\d{1,3}\??|\?')


def letters(text):
    normalized = unicodedata.normalize('NFKD', text.lower().replace('œ', 'oe'))
    return re.sub(r'[^a-z]', '', normalized)


def file_text(path):
    return path.read_text(encoding='utf-8-sig')


def labeled_rows(path):
    return dict(match.groups() for row in file_text(path).splitlines() if (match := LINE.match(row)))


def may_cipher():
    rows = labeled_rows(ROOT / 'prior-cipher.txt')
    rows.update(labeled_rows(ROOT / '105R-opening-checked.txt'))
    rows.update(labeled_rows(ROOT / '108L-final-cipher-checked.txt'))
    return tuple(CODE.findall(' '.join(rows.values())))


def march_cipher():
    files = ['104-right-full.txt', '105-left-full.txt']
    rows = (row for name in files for row in file_text(ROOT.parent / 'keys' / name).splitlines())
    return tuple(CODE.findall(' '.join(rows)))


def may_clear(keep_deletions):
    draft = ' '.join(labeled_rows(ROOT / 'clear-106R-107L.txt').values())
    draft = re.sub(r'\[del:([^\]]+)\]', r'\1' if keep_deletions else '', draft)
    draft = re.sub(r'\[ins:([^\]]+)\]', r'\1', draft)
    return letters(draft)


def march_clear():
    document = file_text(ROOT.parent / 'reference' / 'march-verified.txt')
    remainder = document.split('Il reitera a cet ocasion ', 1)[1].split('## Strict count', 1)[0]
    return letters('cet ocasion ' + remainder)


def score(code, clear, key):
    output = ''.join(key.get(number, '#') for number in code)
    match = difflib.SequenceMatcher(None, output, clear, autojunk=False)
    blocks = [item for item in match.get_matching_blocks() if item.size >= 5]
    ordered_letters = sum(item.size for item in blocks)
    snippets = [clear[item.b:item.b + item.size] for item in sorted(blocks, key=lambda item: item.size, reverse=True)[:5]]
    return {'fraction': round(ordered_letters / len(clear), 6), 'letters': ordered_letters, 'blocks': snippets}


def controls(code, clear, key, seed):
    generator = random.Random(seed)
    named = [number for number, value in key.items() if value]
    values = [key[number] for number in named]
    measurements = []
    for _ in range(200):
        shuffled = values.copy()
        generator.shuffle(shuffled)
        permuted = key | dict(zip(named, shuffled, strict=True))
        measurements.append(score(code, clear, permuted)['fraction'])
    return {'trials': len(measurements), 'median': statistics.median(measurements), 'maximum': max(measurements)}


def main():
    raw_key = json.loads(file_text(ROOT.parent / 'key-c01-reference.json'))
    new_key = json.loads(file_text(ROOT.parent / 'key-evidence.json'))
    frozen = {number: letters(item[0]) for number, item in raw_key.items()}
    extended = frozen | {number: letters(item['value']) for number, item in new_key.items()}
    march = march_cipher()
    may = may_cipher()
    clears = {'March continuation': march_clear(), 'May final text': may_clear(False), 'May entries including deletions': may_clear(True)}
    ciphers = {'104R–105L': march, '105R–108L': may}
    evidence = {}
    for name, sequence in ciphers.items():
        matches = {}
        for title, clear in clears.items():
            matches[title] = {
                'clear_letters': len(clear),
                'published_key': score(sequence, clear, frozen),
                'extended_key': score(sequence, clear, extended),
            }
        best = 'March continuation' if name == '104R–105L' else 'May final text'
        evidence[name] = {'cipher_groups': len(sequence), 'matches': matches,
                          'permuted_extended_key': controls(sequence, clears[best], extended, 1764)}
    print(json.dumps(evidence, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
