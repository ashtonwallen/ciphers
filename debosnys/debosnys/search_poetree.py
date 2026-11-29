"""Test fixed phonetic substitution against the public French PoeTree corpus."""

import csv
import argparse
import json
import random
import re
import sys
import zipfile
from collections import Counter
from functools import lru_cache
from pathlib import Path

import numpy as np
from numba import njit

ROOT = Path(__file__).resolve().parent
REFERENCE = ROOT / 'reference'
sys.path.insert(0, str(REFERENCE))
from verse_transcription import lines as manuscript_lines

VOWELS = set('aeEiouOyU@°1295§6')
WORD = re.compile(r"[a-zàâäæçéèêëîïôöœùûüÿ]+(?:'[a-zàâäæçéèêëîïôöœùûüÿ]+)?")
PUNCTUATION = re.compile(r"[\s\W_]+", re.UNICODE)
HOLDOUT = (2, 7, 14, 19)


def load_lexicon():
    lexical = {}
    with (REFERENCE / 'Lexique383.tsv').open(encoding='utf-8-sig', newline='') as source:
        for row in csv.DictReader(source, delimiter='\t'):
            syllables = tuple(row['syll'].split('-'))
            if not row['ortho'] or not all(syllables):
                continue
            strength = float(row['freqlivres'] or 0) + 0.1 * float(row['freqfilms2'] or 0)
            if strength > lexical.get(row['ortho'], (-1, ()))[0]:
                lexical[row['ortho']] = strength, syllables
    return {word: entry[1] for word, entry in lexical.items()}


def rhyme(syllables):
    ending = ''.join(syllables)
    for index in range(len(ending) - 1, -1, -1):
        if ending[index] in VOWELS:
            return ending[index:]
    return ending


def corpus_poems():
    with zipfile.ZipFile(REFERENCE / 'poetree-fr.zip') as archive:
        for item in archive.infolist():
            if not item.filename.endswith('.json'):
                continue
            with archive.open(item) as stream:
                yield json.load(stream)


def corpus_candidates(lexicon, minimum_rhymes=5):
    pronouns = {'c':'s', 'd':'d', 'j':'Z', 'l':'l', 'm':'m', 'n':'n', 'qu':'k',
                's':'s', 't':'t', 'jusqu':'Zysk', 'lorsqu':'lORsk', 'puisqu':'p8isk'}

    @lru_cache(maxsize=200_000)
    def units(line):
        words = WORD.findall(line.lower().replace('’', "'"))
        sounds = []
        for word in words:
            if word in lexicon:
                sounds.extend(lexicon[word]); continue
            prefix, apostrophe, rest = word.partition("'")
            if apostrophe and prefix in pronouns and rest in lexicon:
                following = lexicon[rest]
                sounds.extend((pronouns[prefix] + following[0], *following[1:])); continue
            if apostrophe and rest in lexicon:
                sounds.extend(lexicon.get(prefix, ('!' + prefix,)))
                sounds.extend(lexicon[rest]); continue
            # Retain an unknown word so it cannot create spurious sound matches.
            sounds.append('!' + word)
        return tuple(sounds), rhyme(sounds) if sounds and not sounds[-1].startswith('!') else ''

    coverage = Counter()
    signatures = set()
    candidates = []
    for poem in corpus_poems():
        metadata = {field: poem.get(field) for field in ('title', 'author', 'year_created', 'source')}
        year = metadata['year_created']
        if str(year).isdigit() and int(year) > 1883:
            coverage['later_composition'] += 1
            continue
        lines = [line['text'] for line in poem['body'] if line.get('text', '').strip()]
        if len(lines) < 20:
            coverage['under_20_lines'] += 1
            continue
        coverage['poems'] += 1
        coverage['lines'] += len(lines)
        tokens = [units(line) for line in lines]
        lengths = [len(sound) for sound, _ in tokens]
        for index in range(len(lines) - 19):
            coverage['windows'] += 1
            if sum(lengths[index:index + 20]) < 180:
                continue
            window = tokens[index:index + 20]
            pair_rhymes = sum(bool(window[k][1]) and window[k][1] == window[k + 1][1] for k in range(0, 20, 2))
            if pair_rhymes < minimum_rhymes:
                continue
            text = lines[index:index + 20]
            signature = tuple(PUNCTUATION.sub('', line.lower()) for line in text)
            if signature in signatures:
                continue
            signatures.add(signature)
            candidates.append((metadata, index, text, [sound for sound, _ in window], pair_rhymes))
    return coverage, candidates


def encode(lines):
    symbols = {}
    lengths = np.array([len(line) for line in lines], dtype=np.int64)
    values = np.zeros((20, max(lengths)), dtype=np.int64)
    for index, line in enumerate(lines):
        values[index, :len(line)] = [symbols.setdefault(unit, len(symbols)) for unit in line]
    return values, lengths, len(symbols)


@njit(cache=True)
def align_line(cipher, target, weights):
    n, m = len(cipher), len(target)
    scores = np.zeros((n + 1, m + 1))
    choices = np.zeros((n + 1, m + 1), dtype=np.int8)
    for i in range(1, n + 1):
        scores[i, 0] = -0.44 * i
    for j in range(1, m + 1):
        scores[0, j] = -0.44 * j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            best = scores[i - 1, j - 1] + weights[cipher[i - 1], target[j - 1]]
            direction = 1
            if scores[i - 1, j] - 0.44 > best:
                best = scores[i - 1, j] - 0.44
                direction = 2
            if scores[i, j - 1] - 0.44 > best:
                best = scores[i, j - 1] - 0.44
                direction = 3
            scores[i, j] = best
            choices[i, j] = direction
    pairs = []
    i, j = n, m
    while i > 0 and j > 0:
        direction = choices[i, j]
        if direction == 1:
            pairs.append((cipher[i - 1], target[j - 1]))
        i -= direction != 3
        j -= direction != 2
    return pairs


@njit(cache=True)
def score(cipher, cipher_len, target, target_len, sizes, holdout):
    counts = np.zeros(sizes, dtype=np.int64)
    for line in range(20):
        if not holdout[line]:
            for i in range(cipher_len[line]):
                j = min(target_len[line] - 1, int((i + 0.5) * target_len[line] / cipher_len[line]))
                counts[cipher[line, i], target[line, j]] += 1
    weights = np.zeros(sizes)
    for _ in range(4):
        row = counts.sum(axis=1)
        col = counts.sum(axis=0)
        for g in range(sizes[0]):
            for s in range(sizes[1]):
                weights[g, s] = 2 * counts[g, s] / (row[g] + col[s]) if counts[g, s] else 0.
        counts[:, :] = 0
        for line in range(20):
            if not holdout[line]:
                for g, s in align_line(cipher[line, :cipher_len[line]], target[line, :target_len[line]], weights):
                    counts[g, s] += 1
    key = np.zeros(sizes[0], dtype=np.int64)
    total = counts.sum(axis=1)
    frozen = np.zeros(sizes)
    for g in range(sizes[0]):
        key[g] = counts[g].argmax()
        support = counts[g, key[g]]
        if support >= 2 and 2 * support >= total[g]:
            frozen[g, :] = -0.65
            frozen[g, key[g]] = 1.0
    correct, known, training_repeats = 0, 0, 0
    for g in range(sizes[0]):
        if frozen[g, key[g]] > 0:
            training_repeats += counts[g, key[g]] - 1
    for line in range(20):
        if holdout[line]:
            for index in range(cipher_len[line]):
                known += frozen[cipher[line, index], key[cipher[line, index]]] > 0
            for g, s in align_line(cipher[line, :cipher_len[line]], target[line, :target_len[line]], frozen):
                correct += frozen[g, s] > 0
    return correct, known, training_repeats


def plant(sounds, seed):
    randomizer = random.Random(seed)
    alphabet = {}
    result = []
    for sounding in sounds:
        encoded = []
        for sound in sounding:
            if randomizer.random() < 0.09:
                encoded.append(f'R{randomizer.randrange(1_000_000)}')
            else:
                encoded.append(alphabet.setdefault(sound, f'K{len(alphabet)}'))
        if randomizer.random() < 0.40:
            encoded.insert(randomizer.randrange(len(encoded) + 1), 'NULL')
        if len(encoded) > 2 and randomizer.random() < 0.30:
            del encoded[randomizer.randrange(len(encoded))]
        result.append(encoded)
    return result


def shift_syllable_boundaries(line):
    """Attach each syllable's onset to the preceding syllable's rhyme."""
    onsets = []
    tails = []
    for syllable in line:
        boundary = next((i for i, sound in enumerate(syllable) if sound in VOWELS), 0)
        onsets.append(syllable[:boundary])
        tails.append(syllable[boundary:])
    shifted = (onsets[0], *(tail + onset for tail, onset in zip(tails, onsets[1:])), tails[-1])
    return tuple(part for part in shifted if part)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--shift-boundaries', action='store_true')
    options = parser.parse_args()
    lexicon = load_lexicon()
    coverage, candidates = corpus_candidates(lexicon, 7 if options.shift_boundaries else 5)
    candidates = [entry for entry in candidates if all(entry[3])]
    if options.shift_boundaries:
        candidates = [(meta, start, text, [shift_syllable_boundaries(line) for line in sound], rhymes)
                      for meta, start, text, sound, rhymes in candidates]
    print('Corpus:', dict(coverage), 'kept', len(candidates), flush=True)
    mask = np.array([line in HOLDOUT for line in range(20)])
    real = manuscript_lines()
    queries = {
        'all_glyphs': encode(real),
        'dotted_x_as_null': encode([[g for g in line if g != 'XD'] for line in real]),
    }
    randomizer = random.Random(183)
    plantable = [i for i, entry in enumerate(candidates) if entry[4] >= 8 and min(map(len, entry[3])) >= 10]
    planted_indexes = dict(zip(('control_a', 'control_b', 'control_c'), randomizer.sample(plantable, 3)))
    for q, i in planted_indexes.items():
        queries[q] = encode(plant(candidates[i][3], i))
    results = {q: [] for q in queries}
    for index, entry in enumerate(candidates):
        target, target_len, size = encode(entry[3])
        for query, (cipher, cipher_len, glyphs) in queries.items():
            correct, known, trained = score(cipher, cipher_len, target, target_len, (glyphs, size), mask)
            results[query].append((correct, trained, known, index))
        if index and index % 10_000 == 0:
            print('Scored', index, flush=True)
    report = {'coverage': dict(coverage), 'windows_scored': len(candidates),
              'shift_boundaries': options.shift_boundaries, 'query_results': {}}
    for query, rows in results.items():
        rows.sort(reverse=True)
        query_report = {'median': rows[len(rows)//2][0], 'top': []}
        for correct, trained, known, index in rows[:12]:
            meta, start, text, _, rhymes = candidates[index]
            query_report['top'].append({'held_out_matches': correct, 'held_out_known_glyphs': known,
                                        'training_repeats': trained, 'metadata': meta, 'start': start,
                                        'lines': text, 'matching_rhyme_pairs': rhymes})
        if query in planted_indexes:
            query_report['control_rank'] = next(i for i, row in enumerate(rows, 1) if row[3] == planted_indexes[query])
        report['query_results'][query] = query_report
        print(query, 'best/median', rows[0][:3], query_report['median'],
              'control rank', query_report.get('control_rank'), flush=True)
    output = 'poetree-shifted-results.json' if options.shift_boundaries else 'poetree-results.json'
    (ROOT / output).write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')


if __name__ == '__main__':
    main()
