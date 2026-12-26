"""CLI regression coverage using only fictional transient records."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from datetime import date, timedelta
from unittest.mock import patch
import io
import contextlib

from Admin import Admin
from Doctor import Doctor
from Patient import Patient


SCRIPT = Path(__file__).resolve().parents[1] / 'Main.py'


class FullCliTests(unittest.TestCase):
    def run_cli(self, folder, lines):
        result = subprocess.run([sys.executable, str(SCRIPT)], cwd=folder,
                                input='\n'.join(lines) + '\n', text=True,
                                capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn('Traceback', result.stderr)
        return result.stdout

    def test_complete_user_journey(self):
        today = date.today().isoformat()
        past = (date.today() - timedelta(days=1)).isoformat()
        with tempfile.TemporaryDirectory() as tmp:
            output = self.run_cli(tmp, [
                'wrong', 'wrong', 'admin', '123',
                '99',
                '1', '1', 'Trial', 'Doctor', 'General Practice',
                '1', '2',
                '1', '3', '4', '3', 'Neurology',
                '2', '1', 'Example', 'Third', '25', '07700900003', 'DEMO', 'Sample', 'cough, cough, COUGH',
                '2', '3', '3', '1', 'Example', 'Updated',
                '2', '3', '3', '3', '26',
                '3', '4', 'Y', '3', '4',
                '3', '2', '4', 'bad-date',
                '3', '2', '4', past,
                '3', '2', '4', today,
                '3', '1', '4',
                '3', '3', '4', '999',
                '3', '3', '4', '1',
                '5', '6',
                '4', '1', '2', '3', '4',
                '1', '4', '4', 'Y',
                '3', '4', 'Y', '3', '1', '1', '3', 'Y', '2', '6',
                '1', '4', '4', 'Y',
                '2', '2',
                '2', '4', '1', 'N',
                '2', '4', '1', 'Y',
                '5', '1', 'newadmin', 'mismatch',
                '5', '2', 'newdemo', 'newdemo',
                '6', 'maybe', '6', 'Y',
            ])
            for expected in ('Incorrect username or password.', 'Invalid option.', 'Doctor registered.',
                             'Data Updated', 'Patient registered.', 'Updated', 'Invalid format.', 'Invalid date.',
                             'Appointment added.', 'Appointment cancelled.', 'Invalid ID.',
                             'has 1 patients.', 'Illness: cough, Number of Patients: 1',
                             'Reassign patients and cancel appointments', 'Patient discharged.',
                             'Doctor Trial Doctor deleted.', 'Patient deleted.',
                             'Details unchanged.', 'Details updated for this session.', 'Please enter Y or N.',
                             "Patients' data saved."):
                self.assertIn(expected, output)
            self.assertIn('Example Updated', output)
            records = json.loads((Path(tmp) / 'patients.json').read_text())
            self.assertEqual(len(records), 1)
            self.assertEqual(records[0]['surname'], 'PatientTwo')
            reopened = self.run_cli(tmp, ['admin', '123', '2', '2', '6', 'N'])
            self.assertIn('Example PatientTwo', reopened)
            self.assertNotIn('Example PatientOne', reopened)
            self.assertNotIn('Example Updated', reopened)

    def test_valid_json_with_invalid_schema_stops_before_login(self):
        sample = dict(first_name='Example', surname='Invalid', age=28, mobile='07700900003',
                      postcode='DEMO', family_name='Sample', symptoms=[])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'patients.json'
            for key, value in [('family_name', 7), ('age', True), ('mobile', 1234), ('symptoms', 'cough'), ('symptoms', [123])]:
                with self.subTest(key=key, value=value):
                    record = dict(sample, **{key: value})
                    before = json.dumps([record])
                    path.write_text(before)
                    output = self.run_cli(tmp, [])
                    self.assertIn('Existing data was not changed.', output)
                    self.assertNotIn('-----Login-----', output)
                    self.assertEqual(path.read_text(), before)

    def test_eof_does_not_create_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run([sys.executable, str(SCRIPT)], cwd=tmp, input='', text=True,
                                    capture_output=True, timeout=10)
            self.assertEqual(result.returncode, 0)
            self.assertIn('Unsaved changes were not saved.', result.stdout)
            self.assertFalse((Path(tmp) / 'patients.json').exists())

    def test_case_insensitive_duplicate_register_and_rename(self):
        admin = Admin('admin', '123')
        doctors = [Doctor('Demo', 'One', 'General'), Doctor('Demo', 'Two', 'General')]
        output = io.StringIO()
        with contextlib.redirect_stdout(output), patch('builtins.input', side_effect=['1', 'demo', 'ONE', 'General', '5']):
            admin.doctor_management(doctors)
        self.assertIn('Name already exists.', output.getvalue())
        self.assertEqual(len(doctors), 2)
        with contextlib.redirect_stdout(output), patch('builtins.input', side_effect=['3', '2', '2', 'one']):
            admin.doctor_management(doctors)
        self.assertEqual(doctors[1].get_surname(), 'Two')

    def test_admin_login_after_profile_changes(self):
        admin = Admin('admin', '123')
        with contextlib.redirect_stdout(io.StringIO()), patch('builtins.input', side_effect=['1', '', '', '2', 'new-demo', 'new-demo']):
            admin.update_details()
            admin.update_details()
        with contextlib.redirect_stdout(io.StringIO()), patch('builtins.input', side_effect=['admin', '123', 'admin', 'new-demo']):
            self.assertFalse(admin.login())
            self.assertTrue(admin.login())


if __name__ == '__main__':
    unittest.main()
