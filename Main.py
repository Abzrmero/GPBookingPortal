from Admin import Admin
from Doctor import Doctor
from Patient import Patient
import os

def main():
    admin = Admin('admin', '123', 'B1 1AB')
    doctors = [
    Doctor('John', 'Smith', 'Internal Med.'),
    Doctor('Jone', 'Smith', 'Paediatrics'),
    Doctor('Jone', 'Smith', 'Paediatrics'),
    Doctor('Jone', 'Carlos', 'Cardiology'),
    Doctor('Sarah', 'Johnson', 'Dermatology'),
    Doctor('Michael', 'Williams', 'Orthopedics'),
    Doctor('Emily', 'Brown', 'Neurology')
]
    discharged_patients = []


    if os.path.exists('patients.json') and os.path.getsize('patients.json') > 0:
        patients = admin.load_patient_data('patients.json')
    else:
        patients = [Patient('Sara', 'Smith', 20, '07012345678', 'B1 234', 'Smith', ['Fever', 'Cough']),
                    Patient('Mike', 'Jones', 37, '07555551234', 'L2 2AB', 'Jones', ['Headache', 'Fatigue']),
                    Patient('David', 'Smith', 15, '07123456789', 'C1 ABC', 'Smith', ['Sore throat', 'Fever'])]


    while True:   
        if admin.login():
            running = True
            break
        else:
            print('Incorrect username or password.')

    while running:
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
                save_choice = input("Do you want to save the patients' data before exiting? (Y/N): ").lower()
                if save_choice == 'y':
                    admin.save_patient_data(patients)
                    print("Patients' data saved.")
                print("Exiting the system.")
                running = False
            else:
                print('Invalid option. Please try again.')

if __name__ == '__main__':
        main()
