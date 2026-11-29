"""Show the frozen-key output and proposed readings for selected cipher passages."""

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent

# 185, 204 and 445 are checked in contemporary plaintext copies of other letters.
# 352 is also bracketed in the clear of the early letter by reference_cribs.py.
# 305, 507 and 581 recur in multiple words in the newly sampled pages.
WORKING_VALUES = {
    '185': 'comte', '204': 'cri', '305': 'ge', '352': 'je', '445': 'mon',
    '507': 'po', '581': 'sa',
}

PASSAGES = (
    ('90-opening.txt', 9, 'Conveying something to the empress', '347 507 552 618 107 396 17 362', {}),
    ('90-opening.txt', 12, 'Neglecting nothing', '17 556 257 452 302 406 305', {}),
    ('keys/91-right-numbers.txt', 4, 'He could not', '452 507 636 667 374', {'667': 'vo'}),
    ('keys/91-right-numbers.txt', 1, 'The engagements', '403 257 304 305 431 579', {'304': 'ga'}),
    ('keys/92-left-numbers.txt', 11, 'The envoy’s sacrifice', '347 581 204 280 242 445 555 507 579', {}),
    ('keys/92-left-numbers.txt', 12, 'His health and possessions',
     '421 581 449 619 265 402 505 606 540 352 507 579 583 218', {'619': 'te', '606': 'u'}),
    ('92-right-top.txt', 1, 'Address to the count', '445 196 552 185', {}),
    ('92-right-top.txt', 1, 'Request to plead his case', '511 117 222 421 169 650 242', {'511': 'pl'}),
)


def decode(tokens, key):
    return ''.join(key.get(token, f'[{token}]') for token in tokens)


def main():
    source_key = json.loads((ROOT / 'key-c01-reference.json').read_text(encoding='utf-8'))
    frozen = {token: values[0] for token, values in source_key.items()}
    for file, line, label, passage, proposed in PASSAGES:
        rows = (ROOT / file).read_text(encoding='utf-8').splitlines()
        row = rows[line - 1].replace(' | ', ' ')
        if label == 'He could not':
            following = rows[line].replace(' | ', ' ')
            row = f'{row} {following}'
        assert f' {passage} ' in f' {row} ', (file, line, passage)
        tokens = passage.split()
        print(f'{file}:{line} — {label}')
        print(f'  Numbers: {passage}')
        print(f'  Frozen key: {decode(tokens, frozen)}')
        print(f'  Working reading: {decode(tokens, frozen | WORKING_VALUES | proposed)}')
        if proposed:
            print(f'  Local restorations: {proposed}')


if __name__ == '__main__':
    main()
