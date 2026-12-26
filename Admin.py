import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from Doctor import Doctor
from Patient import Patient
from datetime import datetime

class Admin:
    def __init__(self, username, password, address=''):
        self.__username = username
        self.__password = password
        self.__address = address

    def login(self):
        print("-----Login-----")
        username = input('Enter the username: ')
        password = input('Enter the password: ')
        return self.__username == username and self.__password == password
    
    def system_management(self, doctors, patients, discharged_patients):
        while True:
            print("\n--- Healthcare System Operations ---")
            print(" 1 - Discharge Patient")
            print(" 2 - View Discharged Patients")
            print(" 3 - Appointment Management")
            print(" 4 - Doctor-Patient Assign")
            print(" 5 - Patient Symptoms Overview")
            print(" 6 - Return to Main Menu")
            choice = input("Select an option: ")
            if choice == '1':
                self.view_patient(patients)
                self.discharge(patients, discharged_patients)
            elif choice == '2': 
                self.view_discharged_patients(discharged_patients)
            elif choice == '3':
                self.manage_appointments(doctors)
            elif choice == '4':
                    answer = input("Before you allocate a patient to a doctor, have you checked the symptoms? (Y/N): ").lower()
                    if answer in ['y', 'yes']:
                        print("Relocating patients from one doctor to another simply by running this code again.")
                        self.assign_doctor_to_patient(patients, doctors)
                    else:
                       self.view_patient_symptoms(patients)
            elif choice == '5': 
                self.view_patient_symptoms(patients)
            elif choice == '6':
                break
            else:
                print("Invalid option.")

    def doctor_management(self, doctors):
        print("\n--- Manage Doctors Records ---")
        print(' 1 - Register')
        print(' 2 - View')
        print(' 3 - Update')
        print(' 4 - Delete')
        print(' 5 - Return to Main Menu')
        while True:
            op = input('Input: ')
    
            if op == '1':
                print("-----Register-----")
                print('Enter the doctor\'s details:')
                first_name, surname, speciality = self.get_doctor_details()

                name_exists = self.doctor_name_exists(doctors, first_name, surname)

                if name_exists:
                    print('Name already exists.')
                else:
                    new_doctor = Doctor(first_name, surname, speciality)
                    doctors.append(new_doctor)
                    print('Doctor registered.')
                    break
    
            elif op == '2':
                print("-----List of Doctors-----")
                self.view(doctors)
                break
    
            elif op == '3':
                print("-----Update Doctor`s Details-----")
                self.view(doctors)  
                try:
                    index = int(input('Enter the ID of the doctor: ')) - 1  
                    if index >= 0 and index < len(doctors):  
                        doctor = doctors[index]  
                        print('Choose the field to be updated:')
                        print(' 1 First name')
                        print(' 2 Surname')
                        print(' 3 Speciality')
                        field_op = input('Input: ')
                        if field_op == '1':
                            new_first_name = self.validate_string_input('First name: ')
                            if self.doctor_name_exists(doctors, new_first_name, doctor.get_surname(), doctor):
                                print('Name already exists.')
                                return
                            doctor.set_first_name(new_first_name)
                        elif field_op == '2':
                            new_surname = self.validate_string_input('Surname: ')
                            if self.doctor_name_exists(doctors, doctor.get_first_name(), new_surname, doctor):
                                print('Name already exists.')
                                return
                            doctor.set_surname(new_surname)
                        elif field_op == '3':
                            new_speciality = self.validate_string_input('Speciality: ')
                            doctor.set_speciality(new_speciality)
                        else:
                            print("Invalid field.")
                            return
                        print("Data Updated")
                        return  
                    else:
                        print("Invalid ID.")
                except ValueError:
                    print('Invalid input.')

            elif op == '4':
                print("-----Delete Doctor-----")
                print('ID |          Full Name           |  Speciality')
                self.view(doctors)
    
                try:
                    doctor_index = int(input('Enter the ID of the doctor to be deleted: ')) - 1
                    if self.find_doctor_index(doctor_index, doctors):
                        confirmation = input('Are you sure you want to delete this doctor? (Y/N): ')
                        if confirmation.upper() == 'Y':
                            doctor = doctors[doctor_index]
                            if doctor.get_patients() or doctor.get_appointments():
                                print('Reassign patients and cancel appointments before deleting this doctor.')
                                return
                            deleted_doctor = doctors.pop(doctor_index)
                            print(f'Doctor {deleted_doctor.full_name()} deleted.')
                            break
                        else:
                            print('Deletion canceled.')
                            
                    else:
                        print('Invalid ID entered.')
                except ValueError:
                    print('Invalid input. Please enter a numeric ID.')
                    
    
            elif op == '5':
                return
            else:
                print('Invalid operation chosen.')
                break

    def patient_management(self, patients, discharged_patients):
        print("\n--- Manage Patient Records ---")
        print(' 1 - Register')
        print(' 2 - View')
        print(' 3 - Update')
        print(' 4 - Delete')
        op = input('Option: ')

        if op == '1':
            first_name = self.validate_string_input("First name: ")
            surname = self.validate_string_input("Surname: ")
            age = self.validate_numeric_input("Age: ", 0, 120)
            mobile = self.validate_mobile("Mobile: ")
            postcode = input("Postcode: ")
            family_name = self.validate_string_input("Family name: ")
            symptoms = self.read_symptoms("Symptoms (comma-separated): ")
            patients.append(Patient(first_name, surname, age, mobile, postcode, family_name, symptoms))
            print('Patient registered.')
        elif op == '2':
            grouped_families = self.group_patients_by_family(patients)
            for family, members in grouped_families.items():
                print(f"\nFamily: {family}")
                for patient in members:
                    print(f" - {patient.full_name()} | Age: {patient.get_age()} | Mobile: {patient.get_mobile()} | Postcode: {patient.get_postcode()}")
        elif op == '3':
            self.view_patient_symptoms(patients)
            patient_id = self.read_id('Patient ID to update: ', patients)
            if patient_id is None:
                return
            if 0 <= patient_id < len(patients):
                patient = patients[patient_id]
                print('Field to update:')
                print(' 1 - Full name')
                print(' 2 - Symptoms')
                print(' 3 - Age')
                print(' 4 - Mobile')
                print(' 5 - Postcode')
                field_op = input('Option: ')
                if field_op == '1':
                    patient.update_name(self.validate_string_input('New first name: '), self.validate_string_input('New surname: '))
                elif field_op == '2':
                    patient.update_symptoms(self.read_symptoms('New symptoms (comma-separated): '))
                elif field_op == '3':
                    patient.update_age(self.validate_numeric_input('New age: ', 0, 120))
                elif field_op == '4':
                    patient.update_mobile(self.validate_mobile('New mobile: '))
                elif field_op == '5':
                    patient.update_postcode(input('New postcode: '))
                else:
                    print('Invalid field.')
                    return
                print("Updated")
            else:
                print('Invalid ID.')
        elif op == '4':
            self.view_patient(patients)
            patient_id = self.read_id('Patient ID to delete: ', patients)
            if patient_id is not None and input('Confirm deletion (Y/N): ').upper() == 'Y':
                patients[patient_id].link(None)
                patients.pop(patient_id)
                print('Patient deleted.')
        else:
            print('Invalid option.')

    def manage_appointments(self, doctors):
        print("\n--- Appointment Management ---")
        print(' 1 - View Doctor Appointments')
        print(' 2 - Add Doctor Appointment')
        print(' 3 - Cancel Doctor Appointment')
        choice = input('Option: ')
        if choice not in ('1', '2', '3'):
            print('Invalid option.')
            return
        self.view(doctors)
        try:
            doctor_index = int(input("Doctor ID: ")) - 1
            if 0 <= doctor_index < len(doctors):
                doctor = doctors[doctor_index]
                if choice == '1':
                    print(f"Dr. {doctor.get_surname()}'s Appointments")
                    for i, date in enumerate(doctor.get_appointments(), 1):
                        print(f"{i} | {date}")
                elif choice == '2':
                    date_str = input("Appointment date (YYYY-MM-DD): ")
                    try:
                        date = datetime.strptime(date_str, "%Y-%m-%d").date()
                        if date >= datetime.now().date():
                            doctor.add_appointment(date)
                            print("Appointment added.")
                        else:
                            print("Invalid date.")
                    except ValueError:
                        print("Invalid format.")
                elif choice == '3':
                    print(f"Dr. {doctor.get_surname()}'s Appointments")
                    for i, appointment in enumerate(doctor.get_appointments(), 1):
                        print(f"{i}. {appointment}")
                    appointment_index = int(input("Appointment ID to cancel: ")) - 1
                    if 0 <= appointment_index < len(doctor.get_appointments()):
                        doctor.cancel_appointment(appointment_index)
                        print("Appointment cancelled.")
                    else:
                        print("Invalid ID.")
            else:
                print("Invalid ID.")
        except ValueError:
            print("Invalid input.")

    def statistics_menu(self, doctors, patients):
        while True:
            print("\n--- Management Reports ---")
            print(" 1 - Doctor-Patient Ratio")
            print(" 2 - Appointment Overview")
            print(" 3 - Illness Overview")
            print(" 4 - Return to Main Menu")
            choice = input("Select an option: ")
            if choice == '1':
                self.doctor_to_patient_ratio(doctors)
            elif choice == '2':
                self.appointment_statistics(doctors)
            elif choice == '3':
                self.illness_statistics(patients)
            elif choice == '4':
                break
            else:
                print("Invalid option. Please try again.")

    def update_details(self):
        print('\n--- Update Admin Details ---')
        print(' 1 - Username')
        print(' 2 - Password')
        print(' 3 - Address')
        op = input('Option: ')
        fields = {'1': 'username', '2': 'password', '3': 'address'}
        if op not in fields:
            print('Invalid option.')
            return
        field = fields[op]
        value = input(f'New {field}: ')
        confirmation = input(f'Confirm {field}: ')
        if not value.strip() or value != confirmation:
            print('Details unchanged. Entries must match and cannot be blank.')
            return
        if op == '1':
            self.__username = value
        elif op == '2':
            self.__password = value
        else:
            self.__address = value
        print('Details updated for this session.')

    @staticmethod
    def doctor_name_exists(doctors, first_name, surname, current=None):
        return any(doctor is not current
                   and doctor.get_first_name().casefold() == first_name.casefold()
                   and doctor.get_surname().casefold() == surname.casefold()
                   for doctor in doctors)

    def view(self, a_list):
        for index, item in enumerate(a_list):
            print(f'{index+1:3}|{item}')

    def find_doctor_index(self, index, doctors):
        return index in range(len(doctors))

    def get_doctor_details(self):
        first_name = self.validate_string_input('Enter the first name: ')
        surname = self.validate_string_input('Enter the surname: ')
        speciality = self.validate_string_input('Enter the speciality: ')
        return first_name, surname, speciality

    def count_illnesses(self, patients):
        illness_count = {}
        for patient in patients:
            # Each patient contributes at most once per symptom, regardless of case.
            symptoms = {symptom.strip().casefold() for symptom in patient.get_symptoms() if symptom.strip()}
            for illness in sorted(symptoms):
                illness_count[illness] = illness_count.get(illness, 0) + 1
        return illness_count

    def group_patients_by_family(self, patients):
        families = {}
        for patient in patients:
            family_name = patient.get_family_name()
            if family_name not in families:
                families[family_name] = []
            families[family_name].append(patient)
        return families

    def save_patient_data(self, patients, file_name='patients.json'):
        path = Path(file_name)
        temp_path = None
        try:
            # Write the complete file first so a failed save leaves the old file intact.
            with NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent,
                                    delete=False) as file:
                temp_path = Path(file.name)
                json.dump([patient.to_dict() for patient in patients], file, indent=4)
                file.write('\n')
            os.replace(temp_path, path)
        finally:
            if temp_path is not None and temp_path.exists():
                temp_path.unlink()

    def load_patient_data(self, file_name='patients.json'):
        with open(file_name, encoding='utf-8') as file:
            patient_data = json.load(file)
        if not isinstance(patient_data, list):
            raise ValueError('Expected a list of patient records.')
        patients = []
        for index, data in enumerate(patient_data, 1):
            if not isinstance(data, dict):
                raise ValueError(f'Invalid patient record {index}.')
            # Validate before constructing objects so reports cannot fail on malformed saved data.
            text_fields = ('first_name', 'surname', 'family_name', 'postcode')
            if any(not isinstance(data.get(field), str) for field in text_fields):
                raise ValueError(f'Invalid text field in patient record {index}.')
            age = data.get('age')
            if type(age) is not int or not 0 <= age <= 120:
                raise ValueError(f'Invalid age in patient record {index}.')
            mobile = data.get('mobile')
            if not isinstance(mobile, str) or not mobile.isascii() or not mobile.isdecimal() or not 7 <= len(mobile) <= 15:
                raise ValueError(f'Invalid mobile in patient record {index}.')
            symptoms = data.get('symptoms', [])
            if not isinstance(symptoms, list) or any(not isinstance(symptom, str) for symptom in symptoms):
                raise ValueError(f'Invalid symptoms in patient record {index}.')
            patients.append(Patient(**data))
        return patients

    def view_patient(self, patients):
        print("-----View Patients-----")
        print('ID  | Full Name            | Doctor`s Full Name   | Age  | Mobile       | Postcode')
        for index, patient in enumerate(patients, start=1):
            doctor_name = patient.get_doctor().full_name() if patient.get_doctor() else "None"
            print(f'{index:<3} | {patient.full_name():<20} | {doctor_name:<20} | {patient.get_age():<4} | {patient.get_mobile():<12} | {patient.get_postcode()}')

    def assign_doctor_to_patient(self, patients, doctors):
        print("\n--- Assign Doctor to Patient ---")
        self.view_patient(patients)
        try:
            patient_index = int(input('Enter the ID of the patient: ')) - 1
            if patient_index in range(len(patients)):
                self.view(doctors)
                doctor_index = int(input('Enter the ID of the doctor to be assigned: ')) - 1
                if doctor_index in range(len(doctors)):
                    patients[patient_index].link(doctors[doctor_index])
                    print(f"Doctor {doctors[doctor_index].full_name()} assigned to patient {patients[patient_index].full_name()}")
                else:
                    print("Invalid doctor ID entered.")
            else:
                print("Invalid patient ID entered.")
        except ValueError:
            print('Invalid input. Please enter a numeric ID.')

    def discharge(self, patients, discharged_patients):
        print("-----Discharge Patient-----")
        try:
            patient_index = int(input('Please enter the patient ID: ')) - 1
            if self.find_doctor_index(patient_index, patients):
                confirmation = input('Are you sure you want to discharge this patient? (Y/N): ')
                if confirmation.upper() == 'Y':
                    patients[patient_index].link(None)
                    discharged_patients.append(patients.pop(patient_index))
                    print('Patient discharged.')
                else:
                    print('Discharge canceled.')
            else:
                print('Invalid ID entered.')
        except ValueError:
            print('Invalid input. Please enter a numeric ID.')

    def view_discharged_patients(self, discharged_patients):
        print("\n-----Discharged Patients-----")
        if discharged_patients:
            print('ID |          Full Name           | Age |    Mobile     | Postcode ')
            for index, patient in enumerate(discharged_patients, 1):
                print(f'{index:3}| {patient.full_name():<18} | {patient.get_age():<4} | {patient.get_mobile():<12} | {patient.get_postcode()}')
        else:
            print('No discharged patients.')

    def view_patient_symptoms(self, patients):
        print("-----View Patients' Symptoms-----")
        print(f'{"ID":<3} | {"Full Name":<20} | {"Symptoms":<30} | {"Age":<4} | {"Mobile":<12} | {"Postcode":<7}')
        for index, patient in enumerate(patients, start=1):
            symptoms = ', '.join(patient.get_symptoms())
            print(f'{index:<3} | {patient.full_name():<18} | {symptoms:<30} | {patient.get_age():<4} | {patient.get_mobile():<12} | {patient.get_postcode():<7}')
    @staticmethod
    def read_id(prompt, items):
        try:
            index = int(input(prompt)) - 1
            if 0 <= index < len(items):
                return index
            print('Invalid ID.')
        except ValueError:
            print('Invalid input. Please enter a numeric ID.')
        return None

    @staticmethod
    def validate_mobile(prompt):
        while True:
            value = input(prompt).strip()
            if value.isascii() and value.isdecimal() and 7 <= len(value) <= 15:
                return value
            print('Please enter 7 to 15 digits, including any leading zero.')

    @staticmethod
    def read_symptoms(prompt):
        return [symptom.strip() for symptom in input(prompt).split(',') if symptom.strip()]

    @staticmethod
    def validate_numeric_input(prompt, min_value=None, max_value=None):
        while True:
            try:
                value = int(input(prompt))
                if (min_value is not None and value < min_value) or (max_value is not None and value > max_value):
                    print(f"Please enter a number between {min_value} and {max_value}.")
                else:
                    return value
            except ValueError:
                print("Invalid input. Please enter a number.")  

    @staticmethod
    def validate_string_input(prompt, allow_space=True):
        while True:
            value = input(prompt).strip()
            if (value.isalpha() or (allow_space and value.replace(' ', '').isalpha())) and value:
                return value
            else:
                print("Invalid input. Please enter letters only.")  

    def doctor_to_patient_ratio(self, doctors):
        print("\nDoctor to Patient Ratio:")
        print(f"Total number of doctors: {len(doctors)}")
        for doctor in doctors:
            print(f"Doctor {doctor.full_name()} has {len(doctor.get_patients())} patients.")

    def appointment_statistics(self, doctors):
        print("\nAppointment Statistics:")
        today = datetime.now()
        year, month = today.year, today.month
        month_label = today.strftime('%B %Y')
        for doctor in doctors:
            appointments_this_month = doctor.get_appointments_monthly(year, month)
            print(f"Doctor {doctor.full_name()} has {appointments_this_month} appointments in {month_label}.")

    def illness_statistics(self, patients):
        print("\nIllness Statistics:")
        illness_count = self.count_illnesses(patients)
        for illness, count in illness_count.items():
            print(f"Illness: {illness}, Number of Patients: {count}")
