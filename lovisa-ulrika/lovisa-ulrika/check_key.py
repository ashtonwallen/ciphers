"""Apply the published fixed key to locally transcribed Riksarkivet lines."""

import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scans', nargs='+', help='Transcription stems, e.g. 90-opening')
    args = parser.parse_args()
    key = json.loads((ROOT / 'key-c01-reference.json').read_text(encoding='utf-8'))
    for scan in args.scans:
        matched = total = 0
        readings = []
        for row in (ROOT / f'{scan}.txt').read_text(encoding='utf-8').splitlines():
            values = []
            for token in row.split():
                if token == '|':
                    values.append(' | ')
                    continue
                total += 1
                value = key.get(token.rstrip('?'))
                if token.endswith('?'):
                    tentative = value[0] if value else token.rstrip('?')
                    values.append(f'[{tentative}?]')
                elif value:
                    matched += 1
                    values.append(value[0])
                else:
                    values.append(f'[{token}]')
            readings.append(''.join(values))
        print(f'{scan}: {matched}/{total} certain groups present in the reference key')
        for number, reading in enumerate(readings, start=1):
            print(f'{number:2} {reading}')


if __name__ == '__main__':
    main()
