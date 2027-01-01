"""Tests use temporary files and do not access live cultivation records."""
import base64
import tempfile
import unittest
from pathlib import Path
from recovery_photos import verify_recovery_photos

PNG = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGPQWBAFAAIWASMtLj6oAAAAAElFTkSuQmCC')


class RecoveryPhotoTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.photo = self.root / 'photos' / '1' / 'sample.png'
        self.photo.parent.mkdir(parents=True)
        self.photo.write_bytes(PNG)

    def test_valid_photo(self):
        self.assertEqual(verify_recovery_photos(self.root, ['1/sample.png']), 1)

    def test_no_photos(self):
        self.assertEqual(verify_recovery_photos(self.root, []), 0)

    def test_missing_photo(self):
        with self.assertRaises(ValueError):
            verify_recovery_photos(self.root, ['1/missing.png'])

    def test_unreadable_photo(self):
        self.photo.write_bytes(b'broken image')
        with self.assertRaises(ValueError):
            verify_recovery_photos(self.root, ['1/sample.png'])

    def test_unsafe_path(self):
        for name in ('../outside.png', '/tmp/photo.png', '1/../../outside.png', '1/other/file.png'):
            with self.subTest(name=name), self.assertRaises(ValueError):
                verify_recovery_photos(self.root, [name])

    def test_unsupported_extension(self):
        with self.assertRaises(ValueError):
            verify_recovery_photos(self.root, ['1/sample.exe'])


if __name__ == '__main__':
    unittest.main()
