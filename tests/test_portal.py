import contextlib
import io
import json
from datetime import date
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from Admin import Admin
from Doctor import Doctor
from Patient import Patient


class PortalTests(unittest.TestCase):
    def setUp(self):
        self.admin = Admin('demo', 'demo')
        self.doctors = [Doctor('Demo', 'One', 'General'), Doctor('Demo', 'Two', 'General')]
        self.patient = Patient('Example', 'Patient', 25, '07700900001', 'DEMO', 'Sample', [])
        self.patients = [self.patient]

    def mock_input(self, method, inputs, *args):
        with patch('builtins.input', side_effect=inputs), contextlib.redirect_stdout(io.StringIO()) as output:
            method(*args)
        return output.getvalue()

    def test_assign_and_reassign(self):
        self.mock_input(self.admin.assign_doctor_to_patient, ['1', '1'], self.patients, self.doctors)
        self.assertEqual(self.doctors[0].get_patients(), self.patients)
        self.mock_input(self.admin.assign_doctor_to_patient, ['1', '2'], self.patients, self.doctors)
        self.assertEqual(self.doctors[0].get_patients(), [])
        self.assertEqual(self.doctors[1].get_patients(), self.patients)
        self.patient.link(self.doctors[1])
        self.assertEqual(self.doctors[1].get_patients(), self.patients)

    def test_discharge_unlinks_and_invalid_id(self):
        self.patient.link(self.doctors[0])
        discharged = []
        self.mock_input(self.admin.discharge, ['invalid'], self.patients, discharged)
        self.assertEqual(len(self.patients), 1)
        self.mock_input(self.admin.discharge, ['1', 'Y'], self.patients, discharged)
        self.assertEqual(self.patients, [])
        self.assertEqual(self.doctors[0].get_patients(), [])
        self.assertIsNone(discharged[0].get_doctor())

    def test_delete_patient_unlinks(self):
        self.patient.link(self.doctors[0])
        self.mock_input(self.admin.patient_management, ['4', 'oops'], self.patients, [])
        self.mock_input(self.admin.patient_management, ['4', '1', 'Y'], self.patients, [])
        self.assertEqual(self.patients, [])
        self.assertEqual(self.doctors[0].get_patients(), [])

    def test_cannot_delete_doctor_with_assigned_patient(self):
        self.patient.link(self.doctors[0])
        message = self.mock_input(self.admin.doctor_management, ['4', '1', 'Y'], self.doctors)
        self.assertIn('Reassign patients', message)
        self.assertEqual(len(self.doctors), 2)

    def test_patient_creation_validates_age_and_mobile(self):
        self.mock_input(self.admin.patient_management,
                        ['1', 'Example', 'New', '-1', '30', 'bad', '07700900002', 'DEMO', 'Sample', ''],
                        self.patients, [])
        created = self.patients[-1]
        self.assertEqual(created.get_age(), 30)
        self.assertEqual(created.get_mobile(), '07700900002')
        self.assertEqual(created.get_symptoms(), [])

    def test_save_and_reload(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'patients.json'
            self.admin.save_patient_data(self.patients, path)
            result = self.admin.load_patient_data(path)
            self.assertEqual(result[0].to_dict(), self.patient.to_dict())
            self.assertEqual(json.loads(path.read_text())[0]['mobile'], '07700900001')

    def test_current_month_appointment_report(self):
        self.doctors[0].add_appointment(date.today())
        output = self.mock_input(self.admin.appointment_statistics, [], self.doctors)
        self.assertIn('has 1 appointments in ' + date.today().strftime('%B %Y'), output)

    def test_cli_demo_save_and_malformed_data(self):
        script = Path(__file__).resolve().parents[1] / 'Main.py'
        with tempfile.TemporaryDirectory() as tmp:
            run = subprocess.run([sys.executable, str(script)], cwd=tmp,
                                 input='admin\n123\n6\ny\n', text=True,
                                 capture_output=True, timeout=10)
            self.assertEqual(run.returncode, 0)
            self.assertIn("Patients' data saved.", run.stdout)
            path = Path(tmp) / 'patients.json'
            self.assertEqual(len(json.loads(path.read_text())), 2)
            path.write_text('{bad data')
            run = subprocess.run([sys.executable, str(script)], cwd=tmp,
                                 text=True, capture_output=True, timeout=10)
            self.assertIn('Existing data was not changed.', run.stdout)
            self.assertEqual(path.read_text(), '{bad data')


if __name__ == '__main__':
    unittest.main()
