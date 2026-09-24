"""Read-only SHA-256/size verification of an extracted archival candidate."""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
from pathlib import Path, PurePosixPath

EXCLUDED_PARTS = {'.git', '__pycache__', '.venv'}


def verify(root):
    manifest = root/'MANIFEST.csv'
    with manifest.open(encoding='utf-8', newline='') as stream:
        rows = list(csv.DictReader(stream))
    errors, expected = [], set()
    for row in rows:
        rel = row['path']
        key = PurePosixPath(rel)
        if key.is_absolute() or '..' in key.parts or '\\' in rel or ':' in rel:
            errors.append('Unsafe manifest path: ' + rel)
            continue
        if rel in expected:
            errors.append('Duplicate manifest path: ' + rel)
        expected.add(rel)
        path = root.joinpath(*key.parts)
        if not path.resolve().is_relative_to(root.resolve()) or path.is_symlink():
            errors.append('Unsafe payload path: ' + rel)
            continue
        if not path.is_file():
            errors.append('Missing file: ' + rel)
            continue
        with path.open('rb') as stream:
            digest = hashlib.file_digest(stream, 'sha256').hexdigest()
        if digest != row['sha256'] or path.stat().st_size != int(row['bytes']):
            errors.append('Integrity mismatch: ' + rel)
    actual = {p.relative_to(root).as_posix() for p in root.rglob('*')
              if p.is_file() and not EXCLUDED_PARTS.intersection(p.relative_to(root).parts)}
    for name in sorted(actual - expected - {'MANIFEST.csv'}):
        errors.append('Unmanifested file: ' + name)
    return {'files_checked':len(rows), 'passed':not errors, 'errors':errors,
            'note':'MANIFEST.csv cannot hash itself; verify the downloaded ZIP checksum separately.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    result = verify(args.root)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['passed'] else 1)


if __name__ == '__main__':
    main()
