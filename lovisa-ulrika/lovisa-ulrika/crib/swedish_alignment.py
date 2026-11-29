"""Check an opening Swedish crib against independent held-out portions."""

import argparse
import json
import math
import random
import re
import unicodedata

from compare_clear import BASE, group_order_fit, tokens
from offset_audit import UPDATES


def normalize(text):
    text = text.replace('æ', 'ae').replace('œ', 'oe')
    return re.sub('[^a-z]', '', unicodedata.normalize('NFKD', text.casefold()))


def best_trace(groups, ref, key, start):
    states = ({start: (0, ())} if start is not None else
              {position: (0, ()) for position in range(len(ref) + 1)})
    for g in groups:
        target = key.get(g)
        alternate = {}
        for position, (prior, trace) in states.items():
            if target is not None and ref.startswith(target, position):
                end = position + len(target)
                proposal = prior + len(target) * 3
                if proposal > alternate.get(end, (-math.inf, ()))[0]:
                    alternate[end] = (proposal, (*trace, (g, target, target, True)))
            for width in range(5):
                end = position + width
                if end > len(ref):
                    continue
                loss = int(width not in (1, 2)) + int(bool(target)) * (2 + abs(len(target or '') - width))
                proposal = prior - loss
                if proposal > alternate.get(end, (-math.inf, ()))[0]:
                    alternate[end] = (proposal, (*trace, (g, target, ref[position:end], False)))
        states = alternate
    end, (score, trace) = max(states.items(), key=lambda pair: pair[1][0])
    return end, score, trace


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--controls', type=int, default=0, help='Number of seeded key permutations per sample')
    parser.add_argument('--interior-trace', action='store_true', help='Show the best full window fits')
    options = parser.parse_args()
    swedish = normalize((BASE / 'finland-clear.txt').read_text(encoding='utf-8'))
    january = normalize((BASE / 'january30.txt').read_text(encoding='utf-8'))
    june = normalize(''.join(line.split(' ', 1)[1] for line in (BASE / 'june-plain.txt')
                            .read_text(encoding='utf-8').splitlines() if line and not line.startswith('#')))
    frozen_key = {code: normalize(values[0]) for code, values in
                  json.loads((BASE.parent / 'key-c01-reference.json').read_text(encoding='utf-8')).items()}
    key = frozen_key | UPDATES
    names = ['87L opening', '87R interior', '88L interior', '88R interior', '89R ending']
    beginning = list(tokens(BASE.parent / '87-opening.txt'))
    beginning[6] = '608'  # The original enlarged image reads 608, not 603?.
    interior = (BASE / 'inner-samples.txt').read_text(encoding='utf-8').strip().split('\n\n')
    all_groups = [beginning, *(part.split() for part in interior), list(tokens(BASE.parent / '89-end.txt'))]
    rng = random.Random(17640105)
    for name, groups in zip(names, all_groups, strict=True):
        print(name, len(groups), 'groups:',
              ', '.join(f'{clear} {group_order_fit(groups, key, text)}'
                        for clear, text in [('Swedish', swedish), ('January', january), ('June', june)]), flush=True)
        frozen_score = group_order_fit(groups, frozen_key, swedish)
        if options.controls:
            ordered = sorted(g for g, text in frozen_key.items() if text)
            values = [frozen_key[g] for g in ordered]
            controls = []
            for _ in range(options.controls):
                rng.shuffle(values)
                permuted = frozen_key | dict(zip(ordered, values, strict=True))
                controls.append(group_order_fit(groups, permuted, swedish))
            print(f'  Original key {frozen_score}, best of {len(controls)} permutations {max(controls)}', flush=True)
        else:
            print(f'  Original key {frozen_score}', flush=True)
        if options.interior_trace:
            end, _, trace = best_trace(groups, swedish, key, None)
            length = sum(len(value) for _, _, value, _ in trace)
            print(f'  Candidate source span: {swedish[end - length:end]}', flush=True)
    anchor = swedish.index('attmanintetsattsokeratthielpa')
    for count in (17, 22, 34, 51, len(beginning)):
        end, score, trace = best_trace(beginning[:count], swedish, key, anchor)
        print(f'\nFirst {count}, Swedish anchor score {score}:', swedish[anchor:end])
        print(' '.join(f'{g}:{got}≠{known}' if not matched else f'{g}:{got}'
                       for g, known, got, matched in trace))


if __name__ == '__main__':
    main()
