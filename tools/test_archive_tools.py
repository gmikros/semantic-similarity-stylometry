"""Small integrity-tool tests; no research pipeline execution or external dependencies."""
import csv
import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest


def load(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(name+'.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


verify = load('verify_archive').verify
audit = load('audit_latin_sampling').audit


def manifest(path, rows):
    with path.open('w',encoding='utf-8',newline='') as f:
        out = csv.DictWriter(f,fieldnames=list(rows[0]))
        out.writeheader(); out.writerows(rows)


class IntegrityTests(unittest.TestCase):
    def test_integrity_missing_modified_and_extra(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            file = root/'data.csv'
            file.write_bytes(b'x\n1\n')
            manifest(root/'MANIFEST.csv',[{'path':'data.csv','bytes':4,
                'sha256':hashlib.sha256(file.read_bytes()).hexdigest()}])
            self.assertTrue(verify(root)['passed'])
            file.write_bytes(b'x\n2\n')
            self.assertFalse(verify(root)['passed'])
            file.unlink()
            self.assertFalse(verify(root)['passed'])
            file.write_bytes(b'x\n1\n')
            (root/'unexpected.txt').write_text('unexpected')
            self.assertFalse(verify(root)['passed'])

    def test_manifest_traversal_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            manifest(root/'MANIFEST.csv',[{'path':'../secret','bytes':0,'sha256':'none'}])
            result=verify(root)
            self.assertFalse(result['passed'])
            self.assertTrue(any('Unsafe manifest' in e for e in result['errors']))

    def test_latin_prefix_and_changed_input(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp); corpus=root/'corpus'; corpus.mkdir()
            words=['word'+str(i) for i in range(4048)]
            complete=root/'complete.txt'; complete.write_text(' '.join(words),encoding='utf-8')
            rows=[]
            for n in range(1,5):
                p=corpus/f'Hus_De_sacramento_{n:02d}.txt'
                p.write_text(' '.join(words[(n-1)*1000:n*1000]),encoding='utf-8')
                rows.append({'file':p.name,'whitespace_words':1000,
                             'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
            m=root/'manifest.csv'; manifest(m,rows)
            result=audit(corpus,m,complete)
            self.assertTrue(result['passed'])
            self.assertEqual(result['de_sacramento']['remainder_words'],48)
            p.write_text('changed',encoding='utf-8')
            self.assertFalse(audit(corpus,m,complete)['passed'])


if __name__ == '__main__':
    unittest.main()
