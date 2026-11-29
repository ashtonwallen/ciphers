"""Print the full body transcription with the published and extended key output."""

import argparse
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PAGES = (
    ('90R', 17, ('90-opening.txt',)),
    ('91L', 17, ('keys/91-left-full.txt',)),
    ('91R', 17, ('keys/91-right-numbers.txt',)),
    ('92L', 17, ('keys/92-left-numbers.txt',)),
    ('92R', 17, ('92-right-top.txt', '92-right-end.txt')),
    ('93L', 2, ('93-end.txt',)),
)
MARK = re.compile(r'(?:[0-9]{1,3}\??|\?|\|)')


def read_key(filename):
    return json.loads((ROOT / filename).read_text(encoding='utf-8-sig'))


def transcribe():
    for page, expected, files in PAGES:
        rows = []
        for file in files:
            rows.extend((ROOT / file).read_text(encoding='utf-8-sig').splitlines())
        if len(rows) != expected:
            raise ValueError(f'{page}: expected {expected} manuscript lines, found {len(rows)}')
        for number, row in enumerate(rows, 1):
            groups = row.split()
            if not groups or not all(MARK.fullmatch(group) for group in groups):
                raise ValueError(f'Invalid manuscript transcription on {page}.{number:02d}')
            yield f'{page}.{number:02d}', groups


def decode(groups, key):
    return ''.join(' | ' if group == '|' else key.get(group, f'[{group}]') for group in groups)


def counts(groups, key):
    positions = [group for group in groups if group != '|']
    return {
        'groups': len(positions),
        'uncertain_transcription': sum(group.endswith('?') for group in positions),
        'produces_text': sum(bool(key.get(group)) for group in positions),
        'null': sum(key.get(group) == '' for group in positions),
        'unresolved': sum(group not in key for group in positions),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', action='store_true', help='Print complete line-level data as JSON')
    parser.add_argument('--cross-checked', action='store_true',
                        help='Include values checked against the newly matched witnesses')
    args = parser.parse_args()
    frozen = {group: values[0] for group, values in read_key('key-c01-reference.json').items()}
    evidence = read_key('key-evidence.json')
    extended = frozen | {group: item['value'] for group, item in evidence.items()}
    cross_checked = read_key('cross-checked-key.json') if args.cross_checked else {}
    latest = extended | {group: item['value'] for group, item in cross_checked.items()}
    lines = []
    sequence = []
    for label, groups in transcribe():
        sequence.extend(groups)
        line = {
            'line': label,
            'cipher': ' '.join(groups),
            'reference_output': decode(groups, frozen),
            'extended_output': decode(groups, extended),
        }
        if cross_checked:
            line['cross_checked_output'] = decode(groups, latest)
        lines.append(line)
    summary = {'lines': len(lines), 'reference': counts(sequence, frozen), 'extended': counts(sequence, extended)}
    if cross_checked:
        summary['cross_checked'] = counts(sequence, latest)
    if args.json:
        result = {'summary': summary, 'extension': evidence, 'lines': lines}
        if cross_checked:
            result['cross_checked_extension'] = cross_checked
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    print('Riksarkivet K 259, A0073297. Manuscript lines with frozen and extended key output.')
    print('Brackets retain unassigned numbers or uncertain manuscript readings. | marks a stroke.')
    print(f'{summary}\n')
    for item in lines:
        print(item['line'], item['cipher'])
        print('  reference', item['reference_output'])
        print('  extended ', item['extended_output'])
        if cross_checked:
            print('  checked  ', item['cross_checked_output'])


if __name__ == '__main__':
    main()
