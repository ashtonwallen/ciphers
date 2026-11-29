"""Show the raw and cautiously expanded readings of the Swedish continuation."""

import json
from pathlib import Path

from offset_audit import UPDATES


BASE = Path(__file__).resolve().parent

# Each entry is supported by repeated words, a matching contemporary clear,
# or an independent French witness. Keep spelling and diacritics in the notes.
REPEATED = {
    '112': 'af', '118': 'al', '145': 'ba', '212': 'd', '234': 'dri',
    '303': 'g', '311': 'gen', '328': 'h', '330': 'ha', '332': 'hi', '346': 'ja',
    '378': 'h', '380': 'ka', '389': 'ke', '391': 'ko', '396': 'l', '398': 'l',
    '418': 'm', '423': 'me', '435': 'mi', '448': 'n', '455': 'nu', '478': 'oc',
    '490': 'or', '617': 'ti', '630': 'tro', '699': 'y',
}

# These values aid the reading, but their application here is provisional.
LOCAL = {
    '30': '', '70': '',
    '108': 'ab', '130': 'ar', '144': 'be', '148': 'be', '149': 'bj', '164': 'bru',
    '167': 'c', '248': 'ej', '272': 'fa', '276': 'f', '306': 'g', '307': 'go',
    '313': 'ger', '379': 'k', '387': 'ke', '397': 'l', '400': 'la', '412': 'm',
    '442': 'in', '442?': 'n', '445': 'nu', '457': 'na', '476': 'o', '497': 'p',
    '498': 'p', '562': 'ren', '570': 's', '602': 't', '604': 'sto', '647': 'un', '724': '5',
}


def decode(tokens, key):
    return ''.join(' | ' if token == '|' else key.get(token, f'[{token}]') for token in tokens)


def main():
    raw = json.loads((BASE.parent / 'key-c01-reference.json').read_text(encoding='utf-8'))
    original = {number: values[0] for number, values in raw.items()}
    for line in (BASE / 'swedish-bridge-numbers.txt').read_text(encoding='utf-8').splitlines():
        if line.startswith('#'):
            continue
        identifier, *tokens = line.split()
        print(identifier)
        print(' ', decode(tokens, original | UPDATES | REPEATED))
        print(' ', decode(tokens, original | UPDATES | REPEATED | LOCAL))


if __name__ == '__main__':
    main()
