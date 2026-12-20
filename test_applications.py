import csv
import tempfile
import unittest
from pathlib import Path
from applications import add, connect, export, history, list_applications, save_from_csv, set_status

URL = 'https://remotive.com/remote-jobs/example'


class ApplicationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name)
        self.db = connect(self.path / 'tracker.db')

    def tearDown(self):
        self.db.close()
        self.temp.cleanup()

    def test_duplicate_keeps_existing_status(self):
        app_id, created = add(self.db, URL, 'Analyst', 'Example')
        self.assertTrue(created)
        set_status(self.db, app_id, 'applied')
        self.assertEqual(add(self.db, URL, 'Other title', 'Other company'), (app_id, False))
        self.assertEqual(list_applications(self.db)[0]['status'], 'applied')
        self.assertEqual(len(history(self.db, app_id)), 2)

    def test_status_history_and_persistence(self):
        app_id, _ = add(self.db, URL, 'Analyst', 'Example')
        self.assertTrue(set_status(self.db, app_id, 'interview'))
        self.assertFalse(set_status(self.db, app_id, 'interview'))
        self.db.close()
        self.db = connect(self.path / 'tracker.db')
        self.assertEqual([r['status'] for r in history(self.db, app_id)], ['saved', 'interview'])
        self.assertEqual(len(list_applications(self.db, 'interview')), 1)
        self.assertEqual(len(list_applications(self.db, 'applied')), 0)

    def test_invalid_inputs(self):
        for url in ('http://example.com', 'javascript:alert(1)', 'https://user:pass@example.com'):
            with self.assertRaises(ValueError):
                add(self.db, url, 'Analyst', 'Example')
        with self.assertRaises(ValueError):
            add(self.db, URL, ' ', 'Example')
        with self.assertRaises(ValueError):
            set_status(self.db, 999, 'applied')
        with self.assertRaises(ValueError):
            set_status(self.db, 999, 'invalid')
        self.assertEqual(list_applications(self.db), [])

    def test_save_selected_notebook_listing(self):
        file = self.path / 'shortlist.csv'
        file.write_text('listing_url,title,company\n' + URL + ',Analyst,Example\nhttps://example.com/other,Other,Company\n', encoding='utf-8-sig')
        save_from_csv(self.db, file, URL)
        self.assertEqual(len(list_applications(self.db)), 1)
        with self.assertRaises(ValueError):
            save_from_csv(self.db, file, 'https://example.com/missing')

    def test_export_sanitizes_formulas_and_preserves_existing_file(self):
        add(self.db, URL, '=1+1', '@Company')
        file = self.path / 'export.csv'
        export(self.db, file)
        with file.open(encoding='utf-8-sig', newline='') as handle:
            row = next(csv.DictReader(handle))
        self.assertEqual(row['title'], "'=1+1")
        self.assertEqual(row['company'], "'@Company")
        with self.assertRaises(FileExistsError):
            export(self.db, file)


if __name__ == '__main__':
    unittest.main()
