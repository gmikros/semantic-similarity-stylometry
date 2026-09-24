"""Read-only input identity and optional De sacramento sampling check. Emits no text."""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha256(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def audit(corpus_dir, manifest, complete=None):
    with manifest.open(encoding='utf-8', newline='') as stream:
        expected = list(csv.DictReader(stream))
    actual = {p.name: p for p in corpus_dir.glob('*.txt')}
    wanted = {r['file'] for r in expected}
    errors = []
    if set(actual) != wanted:
        errors.append('Input file inventory differs from the archived sample manifest')
    for row in expected:
        path = actual.get(row['file'])
        if path is None:
            continue
        if sha256(path) != row['sha256']:
            errors.append('Checksum mismatch: ' + path.name)
        if len(path.read_text(encoding='utf-8-sig').split()) != int(row['whitespace_words']):
            errors.append('Word-count mismatch: ' + path.name)
    result = {'sample_files': len(actual), 'expected_files': len(expected),
              'inputs_match': not errors, 'errors': errors}
    if complete is not None:
        full = complete.read_text(encoding='utf-8-sig').split()
        names = [f'Hus_De_sacramento_{n:02d}.txt' for n in range(1, 5)]
        chunks = [actual[n].read_text(encoding='utf-8-sig').split()
                  for n in names if n in actual]
        combined = [word for chunk in chunks for word in chunk]
        matches = len(chunks) == 4 and combined == full[:4000]
        result['de_sacramento'] = {'complete_sha256': sha256(complete),
            'complete_words': len(full), 'segment_words': [len(c) for c in chunks],
            'retained_words': len(combined), 'remainder_words': len(full)-len(combined),
            'consecutive_prefix_match': matches}
        if not (matches and len(full) == 4048 and all(len(c) == 1000 for c in chunks)):
            errors.append('De sacramento does not match the observed 4000+48 sampling rule')
    result['passed'] = not errors
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--corpus-dir', type=Path, required=True)
    parser.add_argument('--complete-de-sacramento', type=Path)
    args = parser.parse_args()
    if not args.corpus_dir.is_dir():
        parser.error('An authorized local Latin sample directory is required')
    if args.complete_de_sacramento and not args.complete_de_sacramento.is_file():
        parser.error('Complete De sacramento file not found')
    result = audit(args.corpus_dir, ROOT/'latin/metadata/input_manifest.csv',
                   args.complete_de_sacramento)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['passed'] else 1)


if __name__ == '__main__':
    main()
