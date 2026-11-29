"""Learn candidate syllable values from the matched March and May witnesses.

The cipher under investigation on 90R–93L is never used as training text.
June is used only to check recurrent values and aggregate transfer.
"""

import collections
import json
import re

import numpy as np

from reconcile import ROOT, file_text, letters, march_cipher, march_clear, may_cipher, may_clear, score


MAX_WIDTH = 14


def emissions(group, known, plain):
    """Scores for assigning each candidate length at each plaintext position."""
    size = len(plain)
    width = max(MAX_WIDTH, len(known or ''))
    if known is None:
        costs = -1.6 - .45 * np.abs(np.arange(width + 1) - 2)
        costs -= .4 * np.maximum(np.arange(width + 1) - 6, 0)
        costs[0] = -.5 if group.isdigit() and int(group) < 101 else -3.1
        return np.broadcast_to(costs[:, None], (width + 1, size + 1))
    if not known:
        costs = -2.6 - np.arange(width + 1, dtype=float)
        costs[0] = .4
        return np.broadcast_to(costs[:, None], (width + 1, size + 1))

    # Vectorize Levenshtein distance: one element per possible starting offset.
    previous = np.broadcast_to(np.arange(width + 1, dtype=np.int16)[:, None], (width + 1, size + 1)).copy()
    padded = plain + '?' * (width + 1)
    chars = np.fromiter(map(ord, padded), dtype=np.int16)
    for index, char in enumerate(known, 1):
        current = np.zeros_like(previous)
        current[0] = index
        for length in range(1, width + 1):
            mismatch = chars[length - 1:length + size] != ord(char)
            current[length] = np.minimum(np.minimum(previous[length] + 1, current[length - 1] + 1),
                                         previous[length - 1] + mismatch)
        previous = current

    lengths = np.arange(width + 1)[:, None]
    choices = 1.9 * np.minimum(lengths, len(known)) - 2.7 * previous
    choices += .9 * (previous == 0)
    return choices


def align(cipher, plain, key, gap_penalty):
    size = len(plain)
    positions = np.arange(size + 1, dtype=np.int32)
    prior = -gap_penalty * positions.astype(float)
    paths = []
    cache = {}
    for group in cipher:
        known = key.get(group)
        # Uncertain groups are handled as unknown and never mined for values.
        if group not in cache:
            cache[group] = emissions(group, known, plain)
        table = cache[group]
        best = np.full(size + 1, -np.inf)
        starts = np.zeros(size + 1, dtype=np.int32)
        for width, row in enumerate(table):
            if width > size:
                break
            candidate = prior[:size + 1 - width] + row[:size + 1 - width]
            improved = candidate > best[width:]
            best[width:][improved] = candidate[improved]
            starts[width:][improved] = positions[:size + 1 - width][improved]
        # A plaintext insertion can account for editorial changes or a missed group.
        ranked = best + gap_penalty * positions
        top = np.maximum.accumulate(ranked)
        ends = np.maximum.accumulate(np.where(ranked == top, positions, -1))
        starts = starts[ends]
        paths.append((starts, ends))
        prior = top - gap_penalty * positions

    result = []
    end = size
    for group, (starts, ends) in reversed(list(zip(cipher, paths, strict=True))):
        left, right = int(starts[end]), int(ends[end])
        result.append((group, left, right, plain[left:right]))
        end = left
    return result[::-1]


def anchors(index, fitted, key, direction):
    """Count exact, contiguous known letters immediately beside one group."""
    total = 0
    next_index = index + direction
    current = fitted[index]
    while 0 <= next_index < len(fitted) and abs(next_index - index) <= 4:
        candidate = fitted[next_index]
        if direction == -1 and candidate[2] != current[1]:
            break
        if direction == 1 and candidate[1] != current[2]:
            break
        if candidate[3] != key.get(candidate[0]):
            break
        total += len(candidate[3])
        current = candidate
        next_index += direction
    return total


def candidates(source, fits, plain, key):
    for i, (group, start, end, value) in enumerate(fits[0]):
        if not group.isdecimal() or not 101 <= int(group) <= 704 or not 1 <= len(value) <= 10:
            continue
        if value == key.get(group) or any(row[i][1:] != (start, end, value) for row in fits[1:]):
            continue
        left = min(anchors(i, row, key, -1) for row in fits)
        right = min(anchors(i, row, key, 1) for row in fits)
        if min(left, right) < 2 or left + right < 9:
            continue
        yield group, {'value': value, 'source': source, 'group_index': i + 1,
                      'left_letters': left, 'right_letters': right,
                      'context': plain[max(start - 12, 0):start] + '[' + value + ']' + plain[end:end + 12]}


def june_pair():
    directory = ROOT.parent / 'reference'
    pattern = re.compile(r'^(\d{3}[LR]\.\d{2})\s+(.*)$')
    sources = []
    for name in ('june-cipher.txt', 'june-clear.txt'):
        rows = [match[2] for line in file_text(directory / name).splitlines() if (match := pattern.match(line))]
        sources.append(' '.join(rows))
    cipher, clear = sources
    clear = re.sub(r'\[del:[^\]]+\]', '', clear)
    clear = re.sub(r'\[ins:([^\]]+)\]', r'\1', clear)
    return tuple(re.findall(r'\d{1,3}\??|\?', cipher)), letters(clear)


def main():
    frozen = json.loads(file_text(ROOT.parent / 'key-c01-reference.json'))
    prior = json.loads(file_text(ROOT.parent / 'key-evidence.json'))
    key = {group: letters(value[0]) for group, value in frozen.items()}
    key.update({group: letters(item['value']) for group, item in prior.items()})
    training = {'March continuation': (march_cipher(), march_clear()), 'May draft': (may_cipher(), may_clear(False))}
    witnesses = collections.defaultdict(list)
    for name, (cipher, clear) in training.items():
        fits = [align(cipher, clear, key, penalty) for penalty in (1.75, 2.5, 3.25)]
        for group, hit in candidates(name, fits, clear, key):
            witnesses[group].append(hit)

    june = june_pair()
    june_fits = [align(*june, key, penalty) for penalty in (1.75, 2.5, 3.25)]
    transfer = collections.defaultdict(list)
    for group, hit in candidates('June holdout', june_fits, june[1], key):
        transfer[group].append(hit)

    promoted = {}
    for group, hits in witnesses.items():
        # Repeated compatible contexts before consulting the June evaluation.
        if len(hits) >= 2 and len({item['value'] for item in hits}) == 1:
            promoted[group] = hits[0]['value']

    extended = key | promoted
    result = {
        'induction': {group: witnesses[group] for group in sorted(witnesses, key=int)},
        'promoted_before_june': promoted,
        'june_value_checks': {group: hits for group, hits in transfer.items() if group in witnesses},
        'june_before': score(*june, key),
        'june_after': score(*june, extended),
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
