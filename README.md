# GP Booking Portal

A Python console project for managing GP practice records. It demonstrates classes, lists, interactive menus, date handling and JSON file storage.

## Run

Requires Python 3.10 or above. No external packages.

```sh
python3 Main.py
```

Demo login: username `admin`, password `123`. This is a classroom demonstration, not production authentication.

## Features

- Register, view, update and delete patient and doctor records.
- Assign a patient to a doctor, change assignments and discharge patients.
- Record and cancel doctor appointments by date.
- View patient counts, current-month appointment counts and recorded symptoms.
- Save active patient records to a local JSON file on exit.

The bundled `patients.example.json` contains only invented demonstration data. On first launch it is loaded if no local `patients.json` exists. The runtime file is ignored by Git. Do not enter actual patient information.

Patient assignments, doctor changes, appointments, discharged records and administrator changes remain in memory for the current session. Only active patient details are persisted. Appointment records are date-only and are not linked to patients. Symptom reports count recorded text, not diagnosed illnesses.

This project is not designed for clinical use or for storing health data.

## Tests

```sh
python3 -m unittest discover -s tests -v
```

The tests use fictional data and temporary files. The original project has been retained; recent fixes, test coverage and documentation were completed with AI assistance for the maintainer to review.
