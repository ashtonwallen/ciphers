"""Try phonetic syllables and letter pairs against Thomas Moore's English verse."""

import json
import re
from functools import lru_cache

import cmudict
import numpy as np

from search_poetree import HOLDOUT, REFERENCE, ROOT, encode, manuscript_lines, plant, score


def pronunciation(word, pronunciations):
    if word in pronunciations:
        return pronunciations[word][0]
    if word.endswith("'d") and word[:-2] + 'ed' in pronunciations:
        return pronunciations[word[:-2] + 'ed'][0]
    alternatives = {"o'er": 'ore', "ne'er": 'nair', "e'er": 'air', "ev'n": 'even'}
    return pronunciations.get(alternatives.get(word, ''), [[f'!{word}']])[0]


def syllabify(phones):
    output = []
    syllable = []
    for phone in phones:
        syllable.append(phone)
        if phone[-1] in '012':
            output.append('-'.join(p.rstrip('012') for p in syllable))
            syllable = []
    if syllable and output:
        output[-1] += '-' + '-'.join(syllable)
    return output or ['-'.join(syllable)]


def main():
    pronunciations = cmudict.dict()
    source = (REFERENCE / '8187-8.txt').read_text(encoding='latin-1')
    block = source.split('*** START OF')[1].split('*** END OF')[0]
    text = [line.strip() for line in block.splitlines() if line.strip()]
    candidates = []

    @lru_cache(maxsize=None)
    def encode_line(line):
        words = re.findall(r"[a-z]+(?:'[a-z]+)?", line.lower())
        if len(words) < 3 or len(words) > 16 or line.startswith(('[', '_')):
            return None
        word_phones = [pronunciation(word, pronunciations) for word in words]
        last = word_phones[-1]
        emphasized = [i for i, sound in enumerate(last) if sound[-1] in '12']
        if not emphasized:
            emphasized = [i for i, sound in enumerate(last) if sound[-1] == '0']
        if not emphasized:
            return None
        rhyme = tuple(p.rstrip('012') for p in last[emphasized[-1]:])
        sounds = [syllable for word in word_phones for syllable in syllabify(word)]
        letters = ''.join(word.replace("'", '') for word in words)
        letter_pairs = [letters[i:i+2] for i in range(0, len(letters), 2)]
        return rhyme, sounds, letter_pairs

    tokenized = [encode_line(line) for line in text]
    for start in range(len(text) - 19):
        tokens = tokenized[start:start+20]
        if any(line is None for line in tokens):
            continue
        rhymes = sum(tokens[i][0] == tokens[i + 1][0] for i in range(0, 20, 2))
        if rhymes >= 5:
            candidates.append((start, rhymes, [item[1] for item in tokens], [item[2] for item in tokens]))
    print(f'{len(text)} lines; {len(candidates)} windows', flush=True)
    mask = np.array([index in HOLDOUT for index in range(20)])
    glyphs = manuscript_lines()
    planted = max(range(len(candidates)), key=lambda index: (candidates[index][1],
                  -abs(240 - sum(map(len, candidates[index][2])))))
    reports = []
    for column, scheme in ((2, 'spoken_syllables'), (3, 'letter_pairs')):
        for kind, query in (('real', glyphs), ('control', plant(candidates[planted][column], 17))):
            cipher, cipher_len, size = encode(query)
            scores = []
            for index, entry in enumerate(candidates):
                target, target_len, target_size = encode(entry[column])
                validation = score(cipher, cipher_len, target, target_len, (size, target_size), mask)
                scores.append((*validation, index))
            scores.sort(reverse=True)
            correct, known, repeated, best = scores[0]
            start, rhymes, *_ = candidates[best]
            rank = None if kind == 'real' else next(i for i, row in enumerate(scores, 1) if row[-1] == planted)
            print(scheme, kind, (correct, known, repeated), 'control_rank', rank, flush=True)
            reports.append({'scheme': scheme, 'query': kind, 'control_rank': rank,
                            'held_out_matches': correct, 'held_out_known_glyphs': known,
                            'training_repeats': repeated, 'matching_rhyme_pairs': rhymes,
                            'lines': text[start:start+20]})
    data = {'source': 'Project Gutenberg 8187 via GITenberg', 'lines': len(text),
            'windows': len(candidates), 'reports': reports}
    (ROOT / 'moore-results.json').write_text(json.dumps(data, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
