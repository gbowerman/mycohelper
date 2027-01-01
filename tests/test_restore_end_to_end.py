"""Isolated end-to-end restore tests using MycoHelper's real backup and journal code.

All filesystem locations are inside TemporaryDirectory; never use live AppData.
"""
import base64
import importlib
import json
import sqlite3
import sys
import tempfile
import types
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

PNG = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGPQWBAFAAIWASMtLj6oAAAAAElFTkSuQmCC')
TABLES = ('projects', 'jars', 'boxes', 'events', 'break_and_shake',
          'spawn_to_bulk', 'fruiting_conditions', 'harvests', 'drying', 'photos')


class SimulatedInterruption(BaseException):
    """Models process termination without terminating the test runner."""


class RestoreEndToEndTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.live = self.root / 'MycoHelper'
        self.vault = self.root / 'vault'
        self.vault.mkdir()
        self.config = self.root / 'MycoHelperConfig'
        self.config.mkdir()
        self.db = self.live / 'data' / 'myco.db'
        self.photo = self.live / 'photos' / '1' / 'sample.png'
        self.photo.parent.mkdir(parents=True)
        self.db.parent.mkdir(parents=True)
        self.photo.write_bytes(PNG)
        with closing(sqlite3.connect(self.db)) as con:
            for name in TABLES:
                if name == 'photos':
                    con.execute('CREATE TABLE photos (file_path TEXT)')
                elif name == 'projects':
                    con.execute('CREATE TABLE projects (name TEXT)')
                else:
                    con.execute(f'CREATE TABLE "{name}" (id INTEGER PRIMARY KEY)')
            con.execute('PRAGMA user_version = 1')
            con.execute("INSERT INTO projects VALUES ('A')")
            con.execute("INSERT INTO photos VALUES ('1/sample.png')")
            con.commit()

        dbmod = types.ModuleType('database')
        dbmod.SCHEMA_VERSION = 1
        dbmod.get_database_path = lambda: self.db
        dbmod.get_connection = lambda: sqlite3.connect(self.db)
        photomod = types.ModuleType('photo_repository')
        photomod.get_photos_directory = lambda: self.live / 'photos'
        settings = types.ModuleType('settings')
        settings.get_settings_path = lambda: self.config / 'settings.json'
        settings.get_backup_directory = lambda: self.vault
        settings.get_default_backup_directory = lambda: self.vault
        modules = {'database': dbmod, 'photo_repository': photomod, 'settings': settings}
        self.module_patch = patch.dict(sys.modules, modules)
        self.module_patch.start()
        self.addCleanup(self.module_patch.stop)
        for name in ('backup', 'restore_journal', 'recovery'):
            sys.modules.pop(name, None)
        self.addCleanup(lambda: [sys.modules.pop(n, None) for n in ('backup', 'restore_journal', 'recovery')])
        self.journal = importlib.import_module('restore_journal')
        self.backup = importlib.import_module('backup')
        self.recovery = importlib.import_module('recovery')
        self.archive = self.vault / 'manual.zip'
        self.backup.create_backup(self.archive)
        self.assertEqual(self.backup.validate_backup(self.archive)['photos'], 1)
        with closing(sqlite3.connect(self.db)) as con:
            con.execute("INSERT INTO projects VALUES ('B')")
            con.commit()

    def projects(self):
        with closing(sqlite3.connect(self.db)) as con:
            return [row[0] for row in con.execute('SELECT name FROM projects ORDER BY name')]

    def test_normal_restore(self):
        self.backup.restore_backup(self.archive)
        self.assertEqual(self.projects(), ['A'])
        self.assertEqual(self.photo.read_bytes(), PNG)
        self.assertIsNone(self.journal.read_restore_journal())

    def test_interrupted_after_original_moved(self):
        self._interrupt_and_recover('original_moved')

    def test_interrupted_after_replacement_installed(self):
        self._interrupt_and_recover('replacement_installed')

    def test_interrupted_after_verified(self):
        self._interrupt_and_recover('verified')

    def _interrupt_and_recover(self, phase):
        real_write = self.backup.write_restore_journal
        def interrupt(state, next_phase):
            real_write(state, next_phase)
            if next_phase == phase:
                raise SimulatedInterruption(phase)
        with patch.object(self.backup, 'write_restore_journal', interrupt):
            with self.assertRaises(SimulatedInterruption):
                self.backup.restore_backup(self.archive)
        state = self.journal.read_restore_journal()
        self.assertEqual(state['phase'], phase)
        self.assertTrue(self.recovery.inspect_recovery(state)[0])
        self.recovery.recover_original_data(state['operation_id'])
        self.assertEqual(self.projects(), ['A', 'B'])
        self.assertEqual(self.photo.read_bytes(), PNG)
        self.assertIsNone(self.journal.read_restore_journal())


if __name__ == '__main__':
    unittest.main()
