"""Check the 20/31 August joins using only earlier cipher keys."""

import json
import sys
from pathlib import Path


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'may'))
from reconcile import file_text, letters, score


WINDOWS = {
    '112L opening': (
        ('112L.01', '112L.02', '112L.03', '112L.04', '112L.05'),
        "Je n'ai jamais osé garantir la sincérité des dispositions de Sa Majesté "
        "l'Impératrice, j'ai seulement dit qu'elles paroissoient favorables, que "
        "Monsieur Panin m'avoit constaté leur réalité par les assurances les plus fortes "
        "et qu'il",
    ),
    '112L to 114R inside représentations': (
        ('112L.last', '114R.01', '114R.02', '114R.03'),
        "veut dépenser pour cet objet. Toutes les représentations que j'ai fait pour "
        "procurer quelque changement à cet égard ont été infructueuses, et je ne crois "
        "même pas qu'il sera prudent d'y insister davantage, parce que cela ne fera que",
    ),
    '115 to 112R before question': (
        ('115.end-3', '115.end-2', '115.last', '112R.01', '112R.02'),
        "que pour la mienne je ménage dorénavant ma correspondance, me réservant "
        "d'agir en toute occasion avec la même chaleur et le même zèle qui m'ont "
        "toujours animé quand il a été question de son service, lui témoigner mon "
        "respectueux attachement, ainsi que la reconnoissance éternelle que je dois",
    ),
}


def main():
    rows = {}
    for row in file_text(HERE / 'samples.txt').splitlines():
        label, *groups = row.split()
        rows[label] = groups

    data = json.loads(file_text(HERE.parent / 'key-c01-reference.json'))
    key = {group: letters(value[0]) for group, value in data.items()}
    earlier = json.loads(file_text(HERE.parent / 'key-evidence.json'))
    extended = key | {group: letters(item['value']) for group, item in earlier.items()}
    new = json.loads(file_text(HERE.parent / 'may' / 'extended-alignment.json'))
    proposed = extended | {group: letters(value) for group, value in new['promoted_before_june'].items()}
    result = {}
    for name, (labels, clear_text) in WINDOWS.items():
        clear = letters(clear_text)
        sequence = [group for label in labels for group in rows[label]]
        scan_order = [group for label in sorted(labels, key=lambda item: int(item[:3])) for group in rows[label]]
        result[name] = {
            'labels': labels,
            'cipher_groups': len(sequence),
            'published_key': score(sequence, clear, key),
            'earlier_extension': score(sequence, clear, extended),
            'earlier_extension_in_scan_order': score(scan_order, clear, extended),
            'automatic_march_may_extension': score(sequence, clear, proposed),
        }
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
