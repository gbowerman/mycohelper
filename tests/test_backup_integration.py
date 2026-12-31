"""Integration checks for MycoHelper's real backup validator.

Run: $env:PYTHONPATH='src'; python -m unittest discover -s tests -p test_backup_integration.py -v
Uses only disposable files; never calls restore_backup or accesses live data.
"""
import base64
from contextlib import closing
import sqlite3
import tempfile
import unittest
import zipfile
from pathlib import Path

from backup import REQUIRED_TABLES, validate_backup, validate_database
from database import SCHEMA_VERSION

# A valid 1x1 PNG. The tests also check that corrupted image bytes are rejected.
PNG = base64.b64decode(
    'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGPQWBAFAAIWASMtLj6oAAAAAElFTkSuQmCC'
)


class BackupIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.db = self.root / 'myco.db'
        with closing(sqlite3.connect(self.db)) as con:
            for table in REQUIRED_TABLES:
                if table == 'photos':
                    con.execute('CREATE TABLE photos (file_path TEXT)')
                else:
                    con.execute(f'CREATE TABLE "{table}" (id INTEGER PRIMARY KEY)')
            con.execute(f'PRAGMA user_version = {int(SCHEMA_VERSION)}')
            con.execute("INSERT INTO photos (file_path) VALUES ('1/sample.png')")
            con.commit()

    def make_zip(self, image=PNG, include_image=True):
        path = self.root / 'test.zip'
        with zipfile.ZipFile(path, 'w') as archive:
            archive.write(self.db, 'myco.db')
            if include_image:
                archive.writestr('photos/1/sample.png', image)
        return path

    def test_database_integrity_and_schema(self):
        summary = validate_database(self.db)
        self.assertEqual(summary['schema_version'], SCHEMA_VERSION)
        self.assertEqual(summary['photos'], 1)

    def test_valid_archive_and_decodable_photo(self):
        self.assertEqual(validate_backup(self.make_zip())['photos'], 1)

    def test_missing_photo_rejected(self):
        with self.assertRaises(ValueError):
            validate_backup(self.make_zip(include_image=False))

    def test_unreadable_photo_rejected(self):
        with self.assertRaises(ValueError):
            validate_backup(self.make_zip(image=b'not a real image'))

    def test_wrong_schema_rejected(self):
        with closing(sqlite3.connect(self.db)) as con:
            con.execute(f'PRAGMA user_version = {int(SCHEMA_VERSION) + 1}')
        with self.assertRaises(ValueError):
            validate_database(self.db)

    def test_unsafe_zip_entry_rejected(self):
        path = self.make_zip()
        with zipfile.ZipFile(path, 'a') as archive:
            archive.writestr('../escape.txt', 'bad')
        with self.assertRaises(ValueError):
            validate_backup(path)


if __name__ == '__main__':
    unittest.main()
