"""Measure alphabetical clustering in the published French cipher key."""

import itertools
import random
import statistics
import unicodedata

from dispatch import read_key


def initial(word):
    normalized = unicodedata.normalize('NFKD', word.lower())
    return next((char for char in normalized if 'a' <= char <= 'z'), None)


def concordance(initials):
    outcomes = [left < right for left, right in itertools.combinations(initials, 2) if left != right]
    return sum(outcomes) / len(outcomes)


def main():
    frozen = read_key('key-c01-reference.json')
    labels = []
    for group, words in sorted(frozen.items(), key=lambda item: int(item[0])):
        label = initial(words[0])
        if 101 <= int(group) <= 704 and label:
            labels.append(label)

    correct = 0
    predictions = 0
    for offset, (left, right) in enumerate(zip(labels, labels[2:]), 1):
        if left == right:
            predictions += 1
            correct += labels[offset] == left

    generator = random.Random(90)
    controls = []
    for _ in range(200):
        shuffled = labels.copy()
        generator.shuffle(shuffled)
        controls.append(concordance(shuffled))

    print(f'{len(labels)} published numeric value initials, groups 101–704 only')
    print(f'Alphabetical order agreement on pairs with different initials: {concordance(labels):.3%}')
    print(f'200 shuffled controls: median {statistics.median(controls):.3%}, maximum {max(controls):.3%}')
    print(f'Held-out initials when the neighboring published values share an initial: {correct}/{predictions}')


if __name__ == '__main__':
    main()
