"""Find new values bracketed by fixed-key matches in dated clear copies."""

import collections
import json
import re
import unicodedata
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SOURCES = {
    'March 6, 1764': (['march-cipher-clean.txt'], 'march-clear.txt'),
    'June 15, 1764': (['june-cipher.txt'], 'june-clear.txt'),
    'Early 1764 (reference-key training letter)': (['early-1.txt', 'early-2.txt'], 'early-clear.txt'),
}
LINE_ID = re.compile(r'^\s*(?:L\d+|\d{3}[LR]\.\d+)\s+')
GROUP = re.compile(r'(?:\d{1,3}[?\']*|\?{1,3})')


def clean_letters(value):
    value = value.replace('œ', 'oe').replace('æ', 'ae')
    return re.sub(r'[^a-z]', '', unicodedata.normalize('NFKD', value.lower()))


def read_source(name):
    return (ROOT / 'reference' / name).read_text(encoding='utf-8-sig')


def cipher_tokens(files):
    tokens = []
    for name in files:
        for line in read_source(name).splitlines():
            line_id = LINE_ID.match(line)
            if line_id:
                tokens.extend((token, line_id[0].strip()) for token in GROUP.findall(line[line_id.end():]))
    return tokens


def clear_letters(name):
    lines = []
    for line in read_source(name).splitlines():
        if line.startswith('#'):
            continue
        line = LINE_ID.sub('', line)
        line = re.sub(r'\[del:[^\]]+\]', '', line)
        line = re.sub(r'\[ins:([^\]]+)\]', r'\1', line)
        lines.append(line)
    return clean_letters(' '.join(lines))


def bracketed_values(tokens, clear, key):
    parts = []
    at = 0
    spans = []
    for token, row in tokens:
        part = key.get(token, '#')
        parts.append(part)
        if token.isdecimal():
            spans.append((token, row, at, at + len(part), part))
        at += len(part)
    decoded = ''.join(parts)
    for token, row, start, end, original in spans:
        if not original:
            continue
        left = decoded[max(0, start - 11):start].rsplit('#', 1)[-1]
        right = decoded[end:end + 11].split('#', 1)[0]
        if min(len(left), len(right)) < 5 or len(left) + len(right) < 15:
            continue
        pattern = f'{left}([a-z]{{0,12}}?)(?={right})'
        matches = list(re.finditer(pattern, clear))
        if len(matches) == 1:
            match = matches[0]
            yield token, match[1], row, clear[match.start():match.end() + len(right)]


def main():
    source_key = json.loads((ROOT / 'key-c01-reference.json').read_text(encoding='utf-8'))
    key = {token: clean_letters(values[0]) for token, values in source_key.items()}
    hits = collections.defaultdict(list)
    for source, (cipher_files, clear_file) in SOURCES.items():
        for token, value, row, context in bracketed_values(cipher_tokens(cipher_files), clear_letters(clear_file), key):
            hits[token].append({'source': source, 'row': row, 'value': value, 'context': context})
    print(json.dumps(dict(sorted(hits.items(), key=lambda item: int(item[0]))), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
