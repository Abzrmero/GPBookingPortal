from pathlib import Path

from Admin import Admin
from Doctor import Doctor


def main():
    admin = Admin('admin', '123', '')
    doctors = [
        Doctor('Demo', 'One', 'Internal Medicine'),
        Doctor('Demo', 'Two', 'Paediatrics'),
        Doctor('Demo', 'Three', 'Cardiology'),
    ]
    discharged_patients = []
    data_file = Path('patients.json')
    sample_file = Path(__file__).resolve().parent / 'patients.example.json'
    try:
        patients = admin.load_patient_data(data_file if data_file.exists() else sample_file)
    except (OSError, ValueError, TypeError) as error:
        print(f'Could not load patient records: {error}')
        print('Existing data was not changed.')
        return

    while not admin.login():
        print('Incorrect username or password.')

    while True:
        print('\n--- Main Menu ---')
        print(' 1 - Manage Doctors Records')
        print(' 2 - Manage Patients Records')
        print(' 3 - Healthcare System Operations')
        print(' 4 - Generate Management Reports')
        print(' 5 - Modify Administrator Profile')
        print(' 6 - Exit System')

        op = input('Select an option: ')
        if op == '1':
            admin.doctor_management(doctors)
        elif op == '2':
            admin.patient_management(patients, discharged_patients)
        elif op == '3':
            admin.system_management(doctors, patients, discharged_patients)
        elif op == '4':
            admin.statistics_menu(doctors, patients)
        elif op == '5':
            admin.update_details()
        elif op == '6':
            answer = input("Save the patients' data before exiting? (Y/N): ").strip().lower()
            if answer not in ('y', 'yes', 'n', 'no'):
                print('Please enter Y or N.')
                continue
            if answer in ('y', 'yes'):
                try:
                    admin.save_patient_data(patients, data_file)
                    print("Patients' data saved.")
                except OSError as error:
                    print(f'Could not save patient data: {error}')
                    continue
            print('Exiting the system.')
            break
        else:
            print('Invalid option. Please try again.')


if __name__ == '__main__':
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print('\nInput ended. Unsaved changes were not saved.')
