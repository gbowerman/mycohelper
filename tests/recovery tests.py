"""Milestone 8.5c.4: isolated recovery tests. Run from the project root:
python -m unittest discover -s tests -p test_restore_recovery.py -v
"""
import importlib
from contextlib import closing
import json
import sqlite3
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.live = self.root / 'MycoHelper'
        self.previous = self.root / 'MycoHelper-before-restore-TEST001'
        self.journal = self.root / 'MycoHelperConfig' / 'restore_state.json'
        self.journal.parent.mkdir()
        self.state = dict(operation_id='TEST001', phase='original_moved',
                          live_root=str(self.live), previous_root=str(self.previous),
                          staging_root=str(self.root / 'staging'), recovery_zip=str(self.root / 'recovery.zip'))
        self.journal.write_text(json.dumps(self.state), encoding='utf-8')

        # Dependency injection keeps every operation inside this temporary directory.
        database = types.ModuleType('database')
        database.get_database_path = lambda: self.live / 'data' / 'myco.db'
        backup = types.ModuleType('backup')
        def validate(path):
            if not path.is_file():
                raise ValueError('Database missing')
            with closing(sqlite3.connect(f'file:{path}?mode=ro', uri=True)) as con:
                if con.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
                    raise ValueError('Integrity failure')
                con.execute('SELECT COUNT(*) FROM projects').fetchone()
            return {'photo_paths': []}
        backup.validate_database = validate
        photos = types.ModuleType('recovery_photos')
        photos.verify_recovery_photos = lambda root, paths: len(paths)
        journal = types.ModuleType('restore_journal')
        journal.read_restore_journal = lambda: json.loads(self.journal.read_text()) if self.journal.exists() else None
        def clear(operation):
            if json.loads(self.journal.read_text())['operation_id'] != operation:
                raise ValueError('Wrong operation')
            self.journal.unlink()
        journal.clear_restore_journal = clear
        with patch.dict(sys.modules, {'database': database, 'backup': backup, 'restore_journal': journal, 'recovery_photos': photos}):
            sys.modules.pop('recovery', None)
            self.recovery = importlib.import_module('recovery')
        self.addCleanup(lambda: sys.modules.pop('recovery', None))

    def make_db(self, folder, label):
        (folder / 'data').mkdir(parents=True)
        with closing(sqlite3.connect(folder / 'data' / 'myco.db')) as con:
            con.execute('CREATE TABLE projects (name TEXT)')
            con.execute('INSERT INTO projects VALUES (?)', (label,))
            con.commit()
        (folder / 'photos').mkdir()
        (folder / 'photos' / 'photo.txt').write_text(label)

    def label(self, folder):
        with closing(sqlite3.connect(folder / 'data' / 'myco.db')) as con:
            return con.execute('SELECT name FROM projects').fetchone()[0]

    def test_original_moved_live_missing(self):
        self.make_db(self.previous, 'original')
        allowed, _ = self.recovery.inspect_recovery(self.state)
        self.assertTrue(allowed)
        self.recovery.recover_original_data('TEST001')
        self.assertEqual(self.label(self.live), 'original')
        self.assertEqual((self.live / 'photos' / 'photo.txt').read_text(), 'original')
        self.assertFalse(self.journal.exists())

    def test_replacement_preserved(self):
        self.make_db(self.previous, 'original')
        self.make_db(self.live, 'replacement')
        self.recovery.recover_original_data('TEST001')
        preserved = self.root / 'MycoHelper-interrupted-replacement-TEST001'
        self.assertEqual(self.label(self.live), 'original')
        self.assertEqual(self.label(preserved), 'replacement')
        self.assertEqual((preserved / 'photos' / 'photo.txt').read_text(), 'replacement')
        self.assertFalse(self.journal.exists())

    def test_invalid_original_refused(self):
        (self.previous / 'data').mkdir(parents=True)
        (self.previous / 'data' / 'myco.db').write_bytes(b'not sqlite')
        allowed, _ = self.recovery.inspect_recovery(self.state)
        self.assertFalse(allowed)
        with self.assertRaises(RuntimeError):
            self.recovery.recover_original_data('TEST001')
        self.assertTrue(self.journal.exists())

    def test_unexpected_paths_refused(self):
        self.make_db(self.previous, 'original')
        self.state['previous_root'] = str(self.root / 'another-directory')
        allowed, _ = self.recovery.inspect_recovery(self.state)
        self.assertFalse(allowed)

    def test_existing_preservation_target_refused(self):
        self.make_db(self.previous, 'original')
        self.make_db(self.live, 'replacement')
        (self.root / 'MycoHelper-interrupted-replacement-TEST001').mkdir()
        with self.assertRaises(FileExistsError):
            self.recovery.recover_original_data('TEST001')
        self.assertEqual(self.label(self.live), 'replacement')
        self.assertTrue(self.journal.exists())

    def test_wrong_operation_refused(self):
        self.make_db(self.previous, 'original')
        with self.assertRaises(RuntimeError):
            self.recovery.recover_original_data('WRONG')
        self.assertTrue(self.journal.exists())


if __name__ == '__main__':
    unittest.main()
