class Doctor:
    def __init__(self, first_name, surname, speciality):
        self.__first_name = first_name
        self.__surname = surname
        self.__speciality = speciality
        self.__patients = []
        self.__appointments = []

    def add_patient(self, patient):
        from Patient import Patient
        if isinstance(patient, Patient):
            if patient not in self.__patients:
                self.__patients.append(patient)
        else:
            print("Invalid patient provided.")

    def remove_patient(self, patient):
        if patient in self.__patients:
            self.__patients.remove(patient)

    def get_patients(self):
        return self.__patients

    def add_appointment(self, date):
        self.__appointments.append(date)

    def get_appointments_monthly(self, year, month):
        return sum(appointment.year == year and appointment.month == month for appointment in self.__appointments)

    def get_appointments(self):
        return self.__appointments

    def cancel_appointment(self, index):
        if index in range(len(self.__appointments)):
            del self.__appointments[index]
        else:
            print("Appointment ID invalid.")

    def full_name(self):
        return f"{self.__first_name} {self.__surname}"

    def get_first_name(self):
        return self.__first_name

    def set_first_name(self, new_first_name):
        if new_first_name.strip():
            self.__first_name = new_first_name
            return True
        else:
            print("First name can't be empty.")

    def get_surname(self):
        return self.__surname

    def set_surname(self, new_surname):
        if new_surname.strip():
            self.__surname = new_surname
            return True
        else:
            print("Surname can't be empty.")

    def get_speciality(self):
        return self.__speciality

    def set_speciality(self, new_speciality):
        if new_speciality.strip():
            self.__speciality = new_speciality
            return True
        else:
            print("Speciality can't be empty.")

    def __str__(self):
        return f'{self.full_name():^30}|{self.__speciality:^15}'
