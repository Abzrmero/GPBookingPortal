class Patient:
    def __init__(self, first_name, surname, age, mobile, postcode, family_name, symptoms=None):
        self.__family_name = family_name  
        self.__first_name = first_name
        self.__surname = surname
        self.__age = age
        self.__mobile = str(mobile)
        self.__postcode = postcode
        self.__doctor = None
        self.__symptoms = list(symptoms) if symptoms else []

    def full_name(self):
        return f'{self.__first_name} {self.__surname}'

    def add_symptom(self, symptom):
        self.__symptoms.append(symptom)

    def get_symptoms(self):
        return self.__symptoms

    def print_symptoms(self):
        print(f"Symptoms for {self.full_name()}:")
        if self.__symptoms:
            for symptom in self.__symptoms:
                print(f"- {symptom}")
        else:
            print("No symptoms recorded.")

    def link(self, doctor):
        from Doctor import Doctor
        if doctor is not None and not isinstance(doctor, Doctor):
            print("Invalid doctor.")
            return
        # Keep both sides of the assignment in sync, including reassignment.
        if self.__doctor is not None:
            self.__doctor.remove_patient(self)
        self.__doctor = doctor
        if doctor is not None:
            doctor.add_patient(self)

    def get_doctor(self):
        return self.__doctor

    def update_name(self, first_name, surname):
        self.__first_name = first_name
        self.__surname = surname

    def update_symptoms(self, new_symptoms):
        self.__symptoms = new_symptoms

    def update_age(self, new_age):
        self.__age = new_age

    def update_mobile(self, new_mobile):
        self.__mobile = str(new_mobile)

    def update_postcode(self, new_postcode):
        self.__postcode = new_postcode

    def get_age(self):
        return self.__age

    def get_mobile(self):
        return self.__mobile

    def get_postcode(self):
        return self.__postcode

    def get_family_name(self):
        return self.__family_name.lower()

    def to_dict(self):
        return {
            "first_name": self.__first_name,
            "surname": self.__surname,
            "age": self.__age,
            "mobile": self.__mobile,
            "postcode": self.__postcode,
            "family_name": self.__family_name,
            "symptoms": self.__symptoms
        }

    def __str__(self):
        doctor_info = "None" if self.__doctor is None else self.__doctor.full_name()
        symptoms_str = ', '.join(self.__symptoms) if self.__symptoms else "No symptoms"
        return f'{self.full_name():<30}|{doctor_info:<30}|{symptoms_str:<30}|{self.__age:<5}|{self.__mobile:<15}|{self.__postcode:<10}'
